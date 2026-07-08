from __future__ import annotations

import shutil
from pathlib import Path
from typing import Protocol

from photo_classifier.errors import InputValidationError, NoImageFilesError
from photo_classifier.file_scanner import find_image_files
from photo_classifier.filename_builder import (
    build_filename,
    get_photo_feature_without_llm,
    resolve_filename_conflict,
)
from photo_classifier.llm_client import ImageAnalysis
from photo_classifier.metadata import get_photo_date
from photo_classifier.result_reporter import FailedPhoto, OrganizeResult, ProcessedPhoto


UNCATEGORIZED_CATEGORY = "uncategorized"


class ImageAnalyzer(Protocol):
    def analyze(self, image_path: Path, categories: list[str]) -> ImageAnalysis:
        pass


def validate_inputs(input_dir: Path, categories: list[str]) -> None:
    if not input_dir.exists():
        raise InputValidationError(f"원본 사진 폴더가 존재하지 않습니다: {input_dir}")

    if not input_dir.is_dir():
        raise InputValidationError(f"원본 사진 경로가 폴더가 아닙니다: {input_dir}")

    if not categories:
        raise InputValidationError("카테고리는 하나 이상 입력해야 합니다.")


def prepare_output_folders(output_dir: Path, categories: list[str]) -> dict[str, Path]:
    output_dir.mkdir(parents=True, exist_ok=True)

    category_names = list(dict.fromkeys([*categories, UNCATEGORIZED_CATEGORY]))
    folders = {}

    for category in category_names:
        folder = output_dir / category
        folder.mkdir(parents=True, exist_ok=True)
        folders[category] = folder

    return folders


def choose_category_without_llm(categories: list[str]) -> str:
    return UNCATEGORIZED_CATEGORY


def analyze_image_without_llm(image_path: Path, categories: list[str]) -> ImageAnalysis:
    return ImageAnalysis(
        category=choose_category_without_llm(categories),
        photo_feature=get_photo_feature_without_llm(image_path),
    )


def organize_photos(
    input_dir: Path,
    output_dir: Path,
    categories: list[str],
    analyzer: ImageAnalyzer | None = None,
) -> OrganizeResult:
    validate_inputs(input_dir, categories)
    category_folders = prepare_output_folders(output_dir, categories)
    image_files = find_image_files(input_dir)

    if not image_files:
        raise NoImageFilesError(f"지원하는 이미지 파일이 없습니다: {input_dir}")

    result = OrganizeResult(total_count=len(image_files))

    for image_path in image_files:
        try:
            photo_date = get_photo_date(image_path)
            analysis = (
                analyzer.analyze(image_path, categories)
                if analyzer is not None
                else analyze_image_without_llm(image_path, categories)
            )
            category = analysis.category
            photo_feature = analysis.photo_feature
            if category not in category_folders:
                category = UNCATEGORIZED_CATEGORY

            filename = build_filename(photo_date, photo_feature, image_path)
            target_path = resolve_filename_conflict(category_folders[category] / filename)

            shutil.copy2(image_path, target_path)
            result.processed.append(
                ProcessedPhoto(
                    source_path=image_path,
                    target_path=target_path,
                    category=category,
                )
            )
        except Exception as exc:
            result.failed.append(FailedPhoto(source_path=image_path, reason=str(exc)))

    return result
