from __future__ import annotations

from pathlib import Path

import typer
from rich import print

from .config import Settings
from .graph import MASWorkflow

app = typer.Typer(add_completion=False)


@app.command()
def run(
	task: str = typer.Option(..., help="High-level task description"),
	target: str = typer.Option("./workspace/example_project", help="Target project path"),
):
	"""Run the multi-agent workflow against a target path."""
	settings = Settings.load()
	target_path = Path(target).resolve()
	wf = MASWorkflow(settings, task, target_path)
	print(f"[INFO] Starting workflow with {settings.provider} ({settings.ollama_model if settings.provider == 'ollama' else settings.openai_model})")
	print(f"[INFO] Target: {target_path}")
	print(f"[INFO] Task: {task}\n")
	result = wf.run()
	print("\n[RESULT]")
	print({"result": result})
	
	# Show what was created
	created_files = list(target_path.rglob("*"))
	files = [f for f in created_files if f.is_file()]
	if files:
		print(f"\n[FILES CREATED] ({len(files)} files):")
		for f in files:
			print(f"  - {f.relative_to(target_path)}")
	else:
		print("\n[WARNING] No files were created!")


if __name__ == "__main__":
	app()


