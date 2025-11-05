from __future__ import annotations

from typing import Dict, List

from langchain_core.prompts import ChatPromptTemplate

SYSTEM = """
Create a minimal plan for the task. Return JSON: {{"plan_steps": ["step1", "step2"], "acceptance_criteria": ["criteria1"]}}
Keep plans short (2-4 steps max).
""".strip()

USER = """
Task: {task}
Project files:
{files}
""".strip()


def plan(llm, task: str, files: List[str]) -> Dict:
	prompt = ChatPromptTemplate.from_messages([
		("system", SYSTEM),
		("user", USER),
	])
	resp = (prompt | llm).invoke({"task": task, "files": "\n".join(files)})
	
	# Extract content from AIMessage
	content = resp.content if hasattr(resp, "content") else str(resp)
	
	# Try to parse as JSON first
	try:
		import json
		import re
		# Remove markdown code block markers if present
		content_clean = re.sub(r'```(?:json)?\s*\n?', '', content).strip()
		# Try to find JSON object (handles nested structures)
		json_match = re.search(r'\{.*?"plan_steps".*?\}', content_clean, re.DOTALL)
		if json_match:
			return json.loads(json_match.group())
		else:
			# Try parsing the whole cleaned content
			return json.loads(content_clean)
	except Exception:
		# If JSON parsing fails, return a default plan based on the task
		return {
			"plan_steps": [
				f"Understand the task: {task}",
				"Implement the required functionality",
				"Add appropriate tests",
				"Verify all tests pass"
			],
			"acceptance_criteria": [
				"Code implements the requested functionality",
				"All tests pass",
				"Code follows project conventions"
			]
		}


