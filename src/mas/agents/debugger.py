from __future__ import annotations

from typing import Dict, List

from langchain_core.prompts import ChatPromptTemplate

SYSTEM = """
Analyze failures. Return JSON: {{"issues": ["issue1"], "suggestions": ["fix1"]}}
Be concise. Focus on actionable fixes.
""".strip()

USER = """
Task: {task}
Latest Results:
{results}
""".strip()


def analyze(llm, task: str, results: Dict) -> Dict:
	prompt = ChatPromptTemplate.from_messages([
		("system", SYSTEM),
		("user", USER),
	])
	resp = (prompt | llm).invoke({"task": task, "results": results})
	
	# Extract content from AIMessage
	content = resp.content if hasattr(resp, "content") else str(resp)
	
	try:
		import json
		import re
		# Remove markdown code block markers if present
		content_clean = re.sub(r'```(?:json)?\s*\n?', '', content).strip()
		# Try to find JSON object (handles nested structures)
		json_match = re.search(r'\{.*?"issues".*?\}', content_clean, re.DOTALL)
		if json_match:
			return json.loads(json_match.group())
		else:
			return json.loads(content_clean)
	except Exception:
		# If parsing fails, extract issues from test results
		issues = []
		if isinstance(results, dict):
			test_results = results.get("pytest", {})
			if test_results.get("failed", 0) > 0:
				errors = test_results.get("errors", [])
				issues.append(f"Tests failed: {len(errors)} error(s) found")
				if errors:
					issues.append(f"First error: {str(errors[0])[:100]}")
		
		return {
			"issues": issues if issues else ["Could not parse debug analysis"],
			"suggestions": ["Review test failures and fix the identified issues"]
		}


