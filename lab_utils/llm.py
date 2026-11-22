"""Single place to create chat models so examples never hard-code a provider."""
from langchain.chat_models import init_chat_model

from lab_utils.config import get_env


def get_chat_model(
    model: str | None = None,
    provider: str | None = None,
    temperature: float = 0.0,
):
    """Return a LangChain chat model.

    Defaults come from LLM_MODEL and LLM_PROVIDER in `.env`, so switching
    between Gemini, OpenAI or Anthropic needs no code change.
    """
    model = model or get_env("LLM_MODEL", "gemini-2.5-flash")
    provider = provider or get_env("LLM_PROVIDER", "google_genai")
    return init_chat_model(model, model_provider=provider, temperature=temperature)
