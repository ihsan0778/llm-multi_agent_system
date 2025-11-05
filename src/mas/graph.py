from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional

from langgraph.graph import END, StateGraph

from .config import Settings
from .models import build_llm
from .tools.file_ops import FileSandbox
from .agents import planner as planner_agent
from .agents import coder as coder_agent
from .agents import tester as tester_agent
from .agents import debugger as debugger_agent
from .agents import reviewer as reviewer_agent


@dataclass
class MASState:
	task: str
	target_path: str
	plan_steps: List[str] = field(default_factory=list)
	acceptance_criteria: List[str] = field(default_factory=list)
	issues: List[str] = field(default_factory=list)
	results: Dict = field(default_factory=dict)
	step: int = 0
	max_steps: int = 8


class MASWorkflow:
	def __init__(self, settings: Settings, task: str, target_path: Path) -> None:
		self.settings = settings
		self.llm = build_llm(settings)
		self.sandbox = FileSandbox(target_path)
		self.state = MASState(
			task=task,
			target_path=str(target_path),
			max_steps=settings.max_steps,
		)
		self.graph = self._build_graph()

	def _state_get(self, state, name: str, default=None):
		"""Safely get a state field from an object or dict."""
		if isinstance(state, dict):
			return state.get(name, default)
		return getattr(state, name, default)

	def _build_graph(self):
		workflow = StateGraph(MASState)

		def node_plan(state: MASState):
			try:
				files = self.sandbox.list(".")
				print(f"[PLANNER] Planning for task: {state.task}")
				print(f"[PLANNER] Found {len(files)} files in project")
				p = planner_agent.plan(self.llm, state.task, files)
				print(f"[PLANNER] Got response: {type(p)}")
				# Ensure p is a dict
				if not isinstance(p, dict):
					print(f"[PLANNER] Response is not dict, using default plan")
					p = {"plan_steps": [], "acceptance_criteria": []}
				state.plan_steps = p.get("plan_steps", state.plan_steps) or []
				state.acceptance_criteria = p.get("acceptance_criteria", state.acceptance_criteria) or []
				print(f"[PLANNER] Plan created: {len(state.plan_steps)} steps")
			except Exception as e:
				print(f"[PLANNER] Error: {e}")
				# If planning fails, use default plan
				state.plan_steps = [f"Implement: {state.task}"]
				state.acceptance_criteria = ["Task completed"]
			return state

		def node_code(state: MASState):
			try:
				files = self.sandbox.list(".")
				print(f"[CODER] Generating code edits...")
				print(f"[CODER] Plan steps: {len(state.plan_steps)}")
				edits = coder_agent.propose_edits(
					self.llm, state.task, state.plan_steps, state.issues, files
				)
				print(f"[CODER] Proposed {len(edits)} file edits")
				if edits:
					self.sandbox.patch(edits)
					print(f"[CODER] Applied {len(edits)} edits")
				else:
					print(f"[CODER] No edits proposed")
			except Exception as e:
				print(f"[CODER] Error: {e}")
				# If coding fails, continue (might be a timeout or error)
			return state

		def node_test(state: MASState):
			state.results = tester_agent.run_checks(Path(self.sandbox.root))
			return state

		def node_debug(state: MASState):
			analysis = debugger_agent.analyze(self.llm, state.task, state.results)
			# Ensure analysis is a dict
			if not isinstance(analysis, dict):
				analysis = {"issues": [], "suggestions": []}
			state.issues = analysis.get("issues", []) or []
			return state

		def node_review(state: MASState):
			# Increment step counter for each iteration
			state.step += 1
			
			# Early exit: if tests passed and no issues, we're done
			test_results = state.results.get("pytest", {}) if isinstance(state.results, dict) else {}
			if test_results.get("failed", 1) == 0 and test_results.get("passed", 0) > 0 and not state.issues:
				state.step = state.max_steps
				return state
			
			rev = reviewer_agent.review(
				self.llm, state.task, state.acceptance_criteria, state.results
			)
			# Ensure rev is a dict
			if not isinstance(rev, dict):
				rev = {"done": False, "rationale": "", "missing": []}
			if rev.get("done"):
				state.step = state.max_steps
			return state

		def should_continue(state: MASState) -> str:
			"""Conditional routing: exit if done, debug if failures, continue if no results yet"""
			# Exit if max steps reached
			if state.step >= state.max_steps:
				return END
			
			test_results = state.results.get("pytest", {}) if isinstance(state.results, dict) else {}
			has_test_results = test_results and (test_results.get("passed", 0) > 0 or test_results.get("failed", 0) > 0)
			
			# If we have no test results yet, continue to code/debug cycle
			if not has_test_results:
				# Check if we have any files created (meaning code ran)
				files = self.sandbox.list(".")
				if not files or len(files) == 0:
					# No files yet - go back to code to create them
					return "code"
				else:
					# Files exist but no tests - go to debug to figure out why
					return "debug"
			
			has_failures = test_results.get("failed", 0) > 0 or (test_results.get("errors", []) and len(test_results.get("errors", [])) > 0)
			
			# If tests passed and no issues, we're done!
			if not has_failures and test_results.get("passed", 0) > 0 and not state.issues:
				return END
			
			# If there are failures or issues, go to debug
			if has_failures or state.issues:
				return "debug"
			
			# Default: exit (don't loop forever)
			return END

		workflow.add_node("plan", node_plan)
		workflow.add_node("code", node_code)
		workflow.add_node("test", node_test)
		workflow.add_node("debug", node_debug)
		workflow.add_node("review", node_review)

		workflow.set_entry_point("plan")
		workflow.add_edge("plan", "code")
		workflow.add_edge("code", "test")
		workflow.add_edge("test", "review")
		# Conditional: debug if needed, otherwise go back to code, or END if done
		workflow.add_conditional_edges("review", should_continue, {
			"debug": "debug",
			"code": "code",
			END: END
		})
		workflow.add_edge("debug", "code")

		return workflow.compile()

	def run(self) -> Dict:
		import time
		start_time = time.time()
		state = self.state
		
		print(f"[WORKFLOW] Starting execution...")
		try:
			# LangGraph's invoke() runs the entire graph until END
			# We use the internal routing (should_continue) to control iterations
			state = self.graph.invoke(state)
			print(f"[WORKFLOW] Execution completed. Final step: {self._state_get(state, 'step')}")
		except Exception as e:
			print(f"[WORKFLOW] Error during execution: {e}")
			import traceback
			traceback.print_exc()
		
		return {
			"plan_steps": self._state_get(state, "plan_steps", []),
			"acceptance_criteria": self._state_get(state, "acceptance_criteria", []),
			"issues": self._state_get(state, "issues", []),
			"results": self._state_get(state, "results", {}),
		}


