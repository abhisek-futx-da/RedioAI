import base64
import json
import re
import time
from typing import Any

from openai import OpenAI
from openai import RateLimitError, APIStatusError

from app.config import get_settings


def _openai_client() -> OpenAI:
    settings = get_settings()
    api_key = settings.redio_llm_api_key or settings.openai_api_key
    if not api_key:
        raise RuntimeError(
            "No API key: set REDIO_LLM_API_KEY in .env (recommended) or OPENAI_API_KEY."
        )
    kwargs: dict[str, Any] = {
        "api_key": api_key,
        "timeout": 180.0,
    }
    if settings.openai_base_url:
        kwargs["base_url"] = settings.openai_base_url
    if settings.openai_base_url and "openrouter.ai" in settings.openai_base_url:
        kwargs["default_headers"] = {
            "HTTP-Referer": "http://127.0.0.1:8000",
            "X-Title": "RedioAI-ClaimsPipeline",
        }
    return OpenAI(**kwargs)


def _extract_json_block(text: str) -> dict[str, Any]:
    text = text.strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    m = re.search(r"\{[\s\S]*\}", text)
    if m:
        return json.loads(m.group(0))
    raise ValueError("Model did not return valid JSON")


def vision_json_prompt(
    *,
    system_prompt: str,
    user_text: str,
    images: list[bytes],
) -> dict[str, Any]:
    """Vision + JSON via OpenAI-compatible API (OpenAI or OpenRouter)."""
    client = _openai_client()
    settings = get_settings()

    user_content: list[dict[str, Any]] = [{"type": "text", "text": user_text}]
    for img in images:
        b64 = base64.standard_b64encode(img).decode("ascii")
        user_content.append(
            {
                "type": "image_url",
                "image_url": {"url": f"data:image/png;base64,{b64}"},
            }
        )

    # Retry up to 3 times on rate-limit (429) errors with exponential backoff
    max_retries = 3
    wait_seconds = 10
    last_exc: Exception | None = None
    for attempt in range(max_retries):
        try:
            resp = client.chat.completions.create(
                model=settings.openai_model,
                temperature=0,
                max_tokens=settings.llm_max_completion_tokens,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_content},
                ],
            )
            raw = resp.choices[0].message.content
            if not isinstance(raw, str) or not raw.strip():
                raise ValueError(f"Model returned empty/null content (model={settings.openai_model})")
            return _extract_json_block(raw)
        except (RateLimitError, APIStatusError) as e:
            status = getattr(e, 'status_code', None)
            if status == 429 and attempt < max_retries - 1:
                time.sleep(wait_seconds * (attempt + 1))
                last_exc = e
                continue
            raise
        except Exception:
            raise
    raise last_exc  # type: ignore


def text_json_prompt(
    *,
    system_prompt: str,
    user_text: str,
) -> dict[str, Any]:
    """Text-only LLM call — works with ANY model (no vision required).
    Use this for pages where text has been successfully extracted from the PDF.
    """
    client = _openai_client()
    settings = get_settings()

    max_retries = 3
    wait_seconds = 10
    last_exc: Exception | None = None
    for attempt in range(max_retries):
        try:
            resp = client.chat.completions.create(
                model=settings.openai_model,
                temperature=0,
                max_tokens=settings.llm_max_completion_tokens,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_text},
                ],
            )
            raw = resp.choices[0].message.content
            if not isinstance(raw, str) or not raw.strip():
                raise ValueError(f"Model returned empty/null content (model={settings.openai_model})")
            return _extract_json_block(raw)
        except (RateLimitError, APIStatusError) as e:
            status = getattr(e, 'status_code', None)
            if status == 429 and attempt < max_retries - 1:
                time.sleep(wait_seconds * (attempt + 1))
                last_exc = e
                continue
            raise
        except Exception:
            raise
    raise last_exc  # type: ignore

