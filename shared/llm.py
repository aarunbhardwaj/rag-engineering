"""Shared LLM client helper for notebooks (OpenAI / Anthropic / Ollama)."""

from __future__ import annotations

import os
from typing import Optional

OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_GRANITE_MODEL = "granite4.1:3b"
DEFAULT_EMBEDDING_MODEL = "all-MiniLM-L6-v2"

_NO_PROVIDER_MSG = (
    "No LLM provider available.\n\n"
    "Options:\n"
    "1. Set OPENAI_API_KEY in .env\n"
    "2. Set ANTHROPIC_API_KEY in .env\n"
    "3. Run Ollama locally with Granite model:\n\n"
    "   ollama pull granite4.1:3b\n"
    "   ollama serve\n"
)


def detect_ollama_granite() -> Optional[str]:
    """Return the installed granite4.1:3b model name if Ollama is reachable."""
    try:
        import requests

        response = requests.get(f"{OLLAMA_BASE_URL}/api/tags", timeout=3)
        if response.status_code != 200:
            return None
        models = response.json().get("models", [])
        granite_models = [
            m["name"]
            for m in models
            if OLLAMA_GRANITE_MODEL in m["name"].lower()
        ]
        return granite_models[0] if granite_models else None
    except Exception:
        return None


def get_provider() -> str:
    if os.getenv("OPENAI_API_KEY"):
        return "openai"
    if os.getenv("ANTHROPIC_API_KEY"):
        return "anthropic"
    if detect_ollama_granite():
        return "ollama"
    return ""


def get_model() -> str:
    provider = get_provider()
    if provider == "openai":
        return "gpt-4o-mini"
    if provider == "anthropic":
        return "claude-haiku-3-5"
    if provider == "ollama":
        return detect_ollama_granite() or OLLAMA_GRANITE_MODEL
    return ""


def get_langchain_llm(temperature: float = 0.0):
    """Return a LangChain LLM for RAGAS / DeepEval."""
    provider = get_provider()
    model = get_model()
    if not provider:
        raise RuntimeError(_NO_PROVIDER_MSG)
    if provider == "openai":
        from langchain_openai import ChatOpenAI

        return ChatOpenAI(model=model, temperature=temperature)
    if provider == "anthropic":
        from langchain_community.chat_models import ChatAnthropic

        return ChatAnthropic(model=model, temperature=temperature)
    if provider == "ollama":
        from langchain_community.llms import Ollama

        return Ollama(model=model, base_url=OLLAMA_BASE_URL, temperature=temperature)
    raise ValueError(f"Unsupported LLM provider: {provider}")


def get_langchain_embeddings():
    """Return a LangChain embeddings model for RAGAS / DeepEval."""
    provider = get_provider()
    if not provider:
        raise RuntimeError(_NO_PROVIDER_MSG)
    if provider == "openai":
        from langchain_openai import OpenAIEmbeddings

        return OpenAIEmbeddings(model="text-embedding-3-small")
    os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
    os.environ.setdefault("HF_HUB_DISABLE_PROGRESS_BARS", "1")
    os.environ.setdefault("TRANSFORMERS_NO_ADVISORY_WARNINGS", "1")
    from langchain_community.embeddings import HuggingFaceEmbeddings

    return HuggingFaceEmbeddings(
        model_name=DEFAULT_EMBEDDING_MODEL,
        model_kwargs={"device": "cpu"},
    )


def get_deepeval_model(temperature: float = 0.0):
    """Return a DeepEval judge model for FaithfulnessMetric / AnswerRelevancyMetric."""
    provider = get_provider()
    model = get_model()
    if not provider:
        raise RuntimeError(_NO_PROVIDER_MSG)
    if provider == "openai":
        from deepeval.models import GPTModel

        return GPTModel(model=model, temperature=temperature)
    if provider == "anthropic":
        from deepeval.models import AnthropicModel

        return AnthropicModel(model=model, temperature=temperature)
    if provider == "ollama":
        from deepeval.models import OllamaModel

        return OllamaModel(
            model=model,
            base_url=OLLAMA_BASE_URL,
            temperature=temperature,
        )
    raise ValueError(f"Unsupported LLM provider: {provider}")


def llm_call(
    prompt: str,
    system: str = "You are a helpful assistant.",
    max_tokens: int = 512,
    temperature: float = 0.3,
) -> str:
    """Call configured LLM provider. Raises if no provider is available."""
    provider = get_provider()
    model = get_model()
    if not provider:
        raise RuntimeError(_NO_PROVIDER_MSG)
    try:
        if provider == "openai":
            import openai

            client = openai.OpenAI()
            resp = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": system},
                    {"role": "user", "content": prompt},
                ],
                max_tokens=max_tokens,
                temperature=temperature,
            )
            return resp.choices[0].message.content.strip()

        if provider == "anthropic":
            import anthropic

            client = anthropic.Anthropic()
            resp = client.messages.create(
                model=model,
                max_tokens=max_tokens,
                system=system,
                messages=[{"role": "user", "content": prompt}],
            )
            return resp.content[0].text.strip()

        if provider == "ollama":
            import requests

            response = requests.post(
                f"{OLLAMA_BASE_URL}/api/generate",
                json={
                    "model": model,
                    "prompt": f"{system}\n\nUser: {prompt}\nAssistant:",
                    "stream": False,
                    "options": {"temperature": temperature},
                },
                timeout=120,
            )
            response.raise_for_status()
            return response.json().get("response", "").strip()

        raise ValueError(f"Unsupported LLM provider: {provider}")
    except Exception as e:
        raise RuntimeError(f"LLM call failed ({provider}): {e}") from e
