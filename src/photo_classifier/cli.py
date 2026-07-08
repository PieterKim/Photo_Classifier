from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence

from photo_classifier.config import load_llm_settings
from photo_classifier.errors import PhotoClassifierError
from photo_classifier.llm_client import LlmImageAnalyzer
from photo_classifier.organizer import organize_photos
from photo_classifier.result_reporter import print_summary


@dataclass(frozen=True)
class CliOptions:
    input_dir: Path
    output_dir: Path
    categories: list[str]


def parse_categories(value: str) -> list[str]:
    categories = [category.strip() for category in value.split(",")]
    categories = [category for category in categories if category]

    if not categories:
        raise argparse.ArgumentTypeError(
            "카테고리는 하나 이상 입력해야 합니다. 예: travel,family,food"
        )

    return categories


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="photo-classifier",
        description="사진 폴더를 카테고리별로 정리하는 로컬 CLI 프로그램입니다.",
    )

    subparsers = parser.add_subparsers(dest="command", required=True)
    run_parser = subparsers.add_parser(
        "run",
        help="사진 정리 작업을 실행하기 위한 입력값을 받습니다.",
    )
    run_parser.add_argument(
        "--input",
        required=True,
        dest="input_dir",
        type=Path,
        help="정리할 원본 사진 폴더 경로",
    )
    run_parser.add_argument(
        "--output",
        required=True,
        dest="output_dir",
        type=Path,
        help="정리된 사진을 저장할 결과 폴더 경로",
    )
    run_parser.add_argument(
        "--categories",
        required=True,
        type=parse_categories,
        help="쉼표로 구분한 1차 카테고리 목록. 예: travel,family,food",
    )

    return parser


def parse_args(args: Sequence[str] | None = None) -> CliOptions:
    namespace = build_parser().parse_args(args)

    return CliOptions(
        input_dir=namespace.input_dir,
        output_dir=namespace.output_dir,
        categories=namespace.categories,
    )


def main(args: Sequence[str] | None = None) -> int:
    options = parse_args(args)

    try:
        analyzer = LlmImageAnalyzer(load_llm_settings())
        result = organize_photos(
            input_dir=options.input_dir,
            output_dir=options.output_dir,
            categories=options.categories,
            analyzer=analyzer,
        )
    except PhotoClassifierError as exc:
        print(f"오류: {exc}")
        return 1

    print_summary(result)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
