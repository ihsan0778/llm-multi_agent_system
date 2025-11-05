from __future__ import annotations

from typing import Dict, List

from ..tools.test_runner import run_pytest, run_ruff, run_mypy


def run_checks(project_path, enable_static: bool = True) -> Dict:
	results = {}
	pytest = run_pytest(project_path)
	results["pytest"] = {"success": pytest.success, "output": pytest.output}
	if enable_static:
		ruff = run_ruff(project_path)
		results["ruff"] = {"success": ruff.success, "output": ruff.output}
		mypy = run_mypy(project_path)
		results["mypy"] = {"success": mypy.success, "output": mypy.output}
	return results


