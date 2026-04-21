from typing import Optional

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    openai_api_key: Optional[str] = None
    # When the shell/Cursor injects OPENAI_API_KEY, it overrides .env. Set this in .env for this app.
    redio_llm_api_key: Optional[str] = None
    # Set for OpenRouter or other OpenAI-compatible APIs (e.g. https://openrouter.ai/api/v1)
    openai_base_url: Optional[str] = None
    openai_model: str = "gpt-4o-mini"
    pdf_render_dpi: int = 120
    max_image_side: int = 1280
    # Caps completion size for OpenRouter/credit limits (vision defaults can be very high).
    llm_max_completion_tokens: int = 4096


def get_settings() -> Settings:
    """Always read fresh from .env — no cache, so restarts aren't needed for key/model changes."""
    return Settings()
