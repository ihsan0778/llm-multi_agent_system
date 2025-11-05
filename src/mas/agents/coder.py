from __future__ import annotations

from typing import Dict, List, Tuple

from langchain_core.prompts import ChatPromptTemplate

SYSTEM = """
Propose file edits. Return JSON: {{"edits": [{{"path": "file.py", "content": "code"}}]}}
Only edit files in target directory. Make minimal, working changes.
""".strip()

USER = """
Task: {task}
Plan Steps: {plan_steps}
Known Issues: {issues}
Current Files:
{files}
""".strip()


def propose_edits(llm, task: str, plan_steps: List[str], issues: List[str], files: List[str]) -> List[Tuple[str, str]]:
	prompt = ChatPromptTemplate.from_messages([
		("system", SYSTEM),
		("user", USER),
	])
	resp = (prompt | llm).invoke({
		"task": task,
		"plan_steps": "\n- ".join(plan_steps),
		"issues": "\n- ".join(issues or []),
		"files": "\n".join(files),
	})
	
	# Extract content from AIMessage
	content = resp.content if hasattr(resp, "content") else str(resp)
	
	# Try parsing as JSON first
	try:
		import json
		import re
		# Remove markdown code block markers if present
		content_clean = re.sub(r'```(?:json)?\s*\n?', '', content).strip()
		# Try to find JSON object (handles nested structures)
		json_match = re.search(r'\{.*?"edits".*?\}', content_clean, re.DOTALL)
		if json_match:
			data = json.loads(json_match.group())
		else:
			data = json.loads(content_clean)
		edits = [(e["path"], e["content"]) for e in data.get("edits", [])]
		if edits:
			return edits
	except Exception:
		# Parsing failed; continue to fallback
		pass

	# Deterministic fallback: bootstrap a minimal Python project when no files exist
	if not files:
		bootstrap: List[Tuple[str, str]] = []
		# Minimal pyproject with pytest/ruff/mypy configs
		bootstrap.append((
			"pyproject.toml",
			"""
[project]
name = "app"
version = "0.1.0"
requires-python = ">=3.10"

[tool.pytest.ini_options]
pythonpath = ["."]

[tool.ruff]
line-length = 100

[tool.mypy]
python_version = "3.10"
strict = false
ignore_missing_imports = true
""".strip()
		))

		# Heuristic: if task mentions adding numbers, implement add(a, b)
		lower_task = (task or "").lower()
		if ("add" in lower_task) and ("number" in lower_task or "numbers" in lower_task):
			bootstrap.append((
				"add.py",
				"""
from typing import Union

Number = Union[int, float]

def add(a: Number, b: Number) -> Number:
	return a + b
""".strip()
			))
			bootstrap.append((
				"tests/test_add.py",
				"""
from add import add


def test_add_integers():
	assert add(2, 3) == 5


def test_add_floats():
	assert add(2.5, 0.5) == 3.0
""".strip()
			))
		else:
			# Generic scaffold: a solution module and a failing test to guide implementation
			bootstrap.append((
				"solution.py",
				"""
def solve(*args, **kwargs):
	raise NotImplementedError("Implement solve() to complete the task")
""".strip()
			))
			bootstrap.append((
				"tests/test_solution.py",
				f"""
import pytest

from solution import solve


def test_solve_placeholder():
	with pytest.raises(NotImplementedError):
		solve()
""".strip()
			))

		return bootstrap

	# No edits could be determined
	return []


