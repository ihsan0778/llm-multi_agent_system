from __future__ import annotations

import subprocess
import sys
from pathlib import Path
from typing import List, Tuple


class TestResult:
	def __init__(self, success: bool, output: str) -> None:
		self.success = success
		self.output = output

	def __repr__(self) -> str:
		return f"TestResult(success={self.success})"


def _run_cmd(cmd: List[str], cwd: Path, timeout: int) -> Tuple[int, str]:
	try:
		proc = subprocess.run(
			cmd,
			cwd=str(cwd),
			capture_output=True,
			text=True,
			timeout=timeout,
			shell=False,
		)
		return proc.returncode, proc.stdout + proc.stderr
	except subprocess.TimeoutExpired as e:
		return 124, f"Timeout running: {' '.join(cmd)}\n{e}"


def run_pytest(cwd: Path, timeout: int = 120) -> TestResult:
	code, out = _run_cmd([sys.executable, "-m", "pytest", "-q"], cwd, timeout)
	return TestResult(success=(code == 0), output=out)


def run_ruff(cwd: Path, timeout: int = 60) -> TestResult:
	# Use explicit subcommand for module invocation to avoid parsing '.' as a subcommand
	code, out = _run_cmd([sys.executable, "-m", "ruff", "check", "."], cwd, timeout)
	return TestResult(success=(code == 0), output=out)


def run_mypy(cwd: Path, timeout: int = 120) -> TestResult:
	code, out = _run_cmd([sys.executable, "-m", "mypy", "."], cwd, timeout)
	return TestResult(success=(code == 0), output=out)


