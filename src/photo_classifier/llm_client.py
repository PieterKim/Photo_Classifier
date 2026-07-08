from __future__ import annotations

import base64
import json
import mimetypes
from dataclasses import dataclass
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from photo_classifier.config import LlmSettings
from photo_classifier.errors import LlmAnalysisError


@dataclass(frozen=True)
class ImageAnalysis:
    category: str
    photo_feature: str


class LlmImageAnalyzer:
    def __init__(self, settings: LlmSettings):
        self.settings = settings

    def analyze(self, image_path: Path, categories: list[str]) -> ImageAnalysis:
        payload = self._build_payload(image_path, categories)
        response_json = self._post_payload(payload)
        return self._parse_response(response_json, categories)

    def _build_payload(self, image_path: Path, categories: list[str]) -> dict:
        image_url = _build_data_url(image_path)
        category_text = ", ".join(categories)

        return {
            "model": self.settings.model,
            "response_format": {"type": "json_object"},
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "You classify photos and create short file-name labels. "
                        "Return only valid JSON."
                    ),
                },
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": (
                                "Analyze this image. "
                                f"Choose exactly one category from this list: {category_text}. "
                                "Also create a short photo_feature for a file name. "
                                "Use 2 to 5 simple words, no date, no file extension. "
                                'Return JSON like {"category":"...", "photo_feature":"..."}.'
                            ),
                        },
                        {
                            "type": "image_url",
                            "image_url": {"url": image_url},
                        },
                    ],
                },
            ],
        }

    def _post_payload(self, payload: dict) -> dict:
        request = Request(
            self.settings.api_base_url,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {self.settings.api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )

        try:
            with urlopen(request, timeout=60) as response:
                return json.loads(response.read().decode("utf-8"))
        except HTTPError as exc:
            message = exc.read().decode("utf-8", errors="ignore")
            raise LlmAnalysisError(f"LLM API 요청 실패: HTTP {exc.code} {message}") from exc
        except (URLError, TimeoutError, json.JSONDecodeError) as exc:
            raise LlmAnalysisError(f"LLM API 요청 실패: {exc}") from exc

    def _parse_response(self, response_json: dict, categories: list[str]) -> ImageAnalysis:
        try:
            content = response_json["choices"][0]["message"]["content"]
            parsed_content = json.loads(content)
        except (KeyError, IndexError, TypeError, json.JSONDecodeError) as exc:
            raise LlmAnalysisError("LLM API 응답 형식을 해석할 수 없습니다.") from exc

        category = str(parsed_content.get("category", "")).strip()
        photo_feature = str(parsed_content.get("photo_feature", "")).strip()

        if category not in categories:
            category = "uncategorized"

        if not photo_feature:
            photo_feature = "photo"

        return ImageAnalysis(category=category, photo_feature=photo_feature)


def _build_data_url(image_path: Path) -> str:
    mime_type, _encoding = mimetypes.guess_type(image_path.name)
    mime_type = mime_type or "image/jpeg"
    encoded_image = base64.b64encode(image_path.read_bytes()).decode("ascii")

    return f"data:{mime_type};base64,{encoded_image}"
