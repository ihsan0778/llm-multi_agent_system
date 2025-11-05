from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Optional

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
	openai_api_key: Optional[str]
	openai_model: str
	google_api_key: Optional[str]
	google_model: str
	ollama_base_url: str
	ollama_model: str
	provider: str  # "openai", "google", or "ollama"
	max_steps: int
	timeout_seconds: int

	@staticmethod
	def load() -> "Settings":
		load_dotenv(override=False)
		# Determine provider: prefer Ollama if OLLAMA_BASE_URL is set, then Google, then OpenAI, finally default to Ollama
		ollama_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
		google_key = os.getenv("GOOGLE_API_KEY")
		openai_key = os.getenv("OPENAI_API_KEY")
		provider_env = os.getenv("MAS_PROVIDER", "").lower()
		
		# Explicit provider setting takes precedence
		if provider_env in ["ollama", "openai", "google"]:
			provider = provider_env
		# Auto-detect: prefer Ollama if explicitly set or no API keys found
		elif ollama_url and ollama_url != "":
			provider = "ollama"
		elif google_key:
			provider = "google"
		elif openai_key:
			provider = "openai"
		else:
			provider = "ollama"  # default to Ollama (local, no API key needed)
		
		return Settings(
			openai_api_key=openai_key,
			openai_model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
			google_api_key=google_key,
			google_model=os.getenv("GOOGLE_MODEL", "gemini-1.5-pro"),
			ollama_base_url=ollama_url,
			ollama_model=os.getenv("OLLAMA_MODEL", "llama3.2"),
			provider=provider,
			max_steps=int(os.getenv("MAS_MAX_STEPS", "4")),  # Reduced from 8 to 4 for faster execution
			timeout_seconds=int(os.getenv("MAS_TIMEOUT_SECONDS", "300")),  # Reduced from 600 to 300 seconds
		)

