from __future__ import annotations

from typing import Dict, List

from langchain_core.prompts import ChatPromptTemplate

SYSTEM = """
Review if task is complete. Return JSON: {{"done": true/false, "rationale": "brief", "missing": []}}
Be lenient: if tests pass, mark done.
""".strip()

USER = """
Task: {task}
Acceptance Criteria:
{criteria}
Test Results:
{results}
""".strip()


def review(llm, task: str, criteria: List[str], results: Dict) -> Dict:
	prompt = ChatPromptTemplate.from_messages([
		("system", SYSTEM),
		("user", USER),
	])
	resp = (prompt | llm).invoke({
		"task": task,
		"criteria": "\n- ".join(criteria or []),
		"results": results,
	})
	
	# Extract content from AIMessage
	content = resp.content if hasattr(resp, "content") else str(resp)
	
	try:
		import json
		import re
		# Remove markdown code block markers if present
		content_clean = re.sub(r'```(?:json)?\s*\n?', '', content).strip()
		# Try to find JSON object (handles nested structures)
		json_match = re.search(r'\{.*?"done".*?\}', content_clean, re.DOTALL)
		if json_match:
			return json.loads(json_match.group())
		else:
			return json.loads(content_clean)
	except Exception:
		# If parsing fails, check if tests passed as a heuristic
		test_results = results.get("pytest", {}) if isinstance(results, dict) else {}
		all_passed = test_results.get("failed", 1) == 0 and test_results.get("passed", 0) > 0
		return {
			"done": all_passed and len(criteria or []) > 0,
			"rationale": "Could not parse review response; using test results as heuristic",
			"missing": [] if all_passed else ["Tests did not all pass"]
		}


