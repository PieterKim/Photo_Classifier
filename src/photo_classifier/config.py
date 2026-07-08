from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from photo_classifier.errors import ConfigurationError


DEFAULT_LLM_API_BASE_URL = "https://api.openai.com/v1/chat/completions"


@dataclass(frozen=True)
class LlmSettings:
    api_key: str
    model: str
    api_base_url: str = DEFAULT_LLM_API_BASE_URL


def load_dotenv(env_path: Path = Path(".env")) -> None:
    if not env_path.exists():
        return

    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue

        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")

        if key and key not in os.environ:
            os.environ[key] = value


def load_llm_settings() -> LlmSettings:
    load_dotenv()

    api_key = os.getenv("LLM_API_KEY") or os.getenv("OPENAI_API_KEY")
    model = os.getenv("LLM_MODEL")
    api_base_url = os.getenv("LLM_API_BASE_URL", DEFAULT_LLM_API_BASE_URL)

    missing_names = []
    if not api_key:
        missing_names.append("LLM_API_KEY")
    if not model:
        missing_names.append("LLM_MODEL")

    if missing_names:
        joined_names = ", ".join(missing_names)
        raise ConfigurationError(
            f".env에 필요한 설정이 없습니다: {joined_names}. "
            "API 키 값은 코드에 작성하지 말고 .env에 직접 입력하세요."
        )

    return LlmSettings(api_key=api_key, model=model, api_base_url=api_base_url)
