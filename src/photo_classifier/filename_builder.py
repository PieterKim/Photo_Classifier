from __future__ import annotations

import re
from datetime import date
from pathlib import Path


DEFAULT_PHOTO_FEATURE = "photo"
_UNSAFE_CHARS_PATTERN = re.compile(r'[<>:"/\\|?*\x00-\x1f]')
_WHITESPACE_PATTERN = re.compile(r"\s+")


def sanitize_photo_feature(value: str) -> str:
    safe_value = _UNSAFE_CHARS_PATTERN.sub("", value)
    safe_value = _WHITESPACE_PATTERN.sub("-", safe_value.strip())
    safe_value = safe_value.strip(".-_")

    return safe_value or DEFAULT_PHOTO_FEATURE


def get_photo_feature_without_llm(image_path: Path) -> str:
    return sanitize_photo_feature(image_path.stem)


def normalize_extension(image_path: Path) -> str:
    extension = image_path.suffix.lower()

    if extension == ".jpeg":
        return ".jpg"

    return extension


def build_filename(photo_date: date, photo_feature: str, image_path: Path) -> str:
    safe_feature = sanitize_photo_feature(photo_feature)
    extension = normalize_extension(image_path)

    return f"{photo_date.isoformat()}-{safe_feature}{extension}"


def resolve_filename_conflict(target_path: Path) -> Path:
    if not target_path.exists():
        return target_path

    stem = target_path.stem
    suffix = target_path.suffix
    parent = target_path.parent
    counter = 1

    while True:
        candidate = parent / f"{stem}-{counter}{suffix}"
        if not candidate.exists():
            return candidate
        counter += 1
