from __future__ import annotations

import os
from pathlib import Path
from typing import Iterable, List, Tuple


class FileSandbox:
	def __init__(self, root: Path) -> None:
		self.root = root.resolve()
		self.root.mkdir(parents=True, exist_ok=True)

	def _resolve(self, path: Path | str) -> Path:
		p = (self.root / Path(path)).resolve()
		if not str(p).startswith(str(self.root)):
			raise ValueError("Attempted to access outside of sandbox root")
		return p

	def read(self, path: str) -> str:
		return self._resolve(path).read_text(encoding="utf-8")

	def write(self, path: str, content: str) -> None:
		p = self._resolve(path)
		p.parent.mkdir(parents=True, exist_ok=True)
		p.write_text(content, encoding="utf-8")

	def delete(self, path: str) -> None:
		p = self._resolve(path)
		if p.exists():
			p.unlink()

	def list(self, subpath: str = ".") -> List[str]:
		p = self._resolve(subpath)
		if not p.exists():
			return []
		return [str(x.relative_to(self.root)) for x in p.rglob("*") if x.is_file()]

	def patch(self, edits: Iterable[Tuple[str, str]]) -> None:
		for path, content in edits:
			self.write(path, content)

