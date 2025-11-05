from __future__ import annotations

from typing import Optional, Union

from langchain_core.language_models import BaseChatModel
from langchain_openai import ChatOpenAI

from .config import Settings

try:
	from langchain_google_genai import ChatGoogleGenerativeAI
except ImportError:
	ChatGoogleGenerativeAI = None  # type: ignore

try:
	from langchain_ollama import ChatOllama
except ImportError:
	ChatOllama = None  # type: ignore


def build_llm(settings: Settings) -> BaseChatModel:
	"""Build the appropriate LLM based on the provider in settings."""
	if settings.provider == "ollama":
		if ChatOllama is None:
			raise RuntimeError(
				"langchain-ollama is not installed. Install it with: pip install langchain-ollama"
			)
		return ChatOllama(
			model=settings.ollama_model,
			base_url=settings.ollama_base_url,
			temperature=0,
			timeout=60,  # 60 second timeout per LLM call
		)
	elif settings.provider == "google":
		if ChatGoogleGenerativeAI is None:
			raise RuntimeError(
				"langchain-google-genai is not installed. Install it with: pip install langchain-google-genai"
			)
		api_key: Optional[str] = settings.google_api_key
		if not api_key:
			raise RuntimeError(
				"GOOGLE_API_KEY is not set. Please set env var or .env before running."
			)
		return ChatGoogleGenerativeAI(
			model=settings.google_model,
			temperature=0,
			google_api_key=api_key,
		)
	else:  # OpenAI
		api_key: Optional[str] = settings.openai_api_key
		if not api_key:
			raise RuntimeError(
				"OPENAI_API_KEY is not set. Please set env var or .env before running."
			)
		return ChatOpenAI(
			model=settings.openai_model,
			temperature=0,
			openai_api_key=api_key,
		)

