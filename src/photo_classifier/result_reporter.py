from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path


@dataclass(frozen=True)
class ProcessedPhoto:
    source_path: Path
    target_path: Path
    category: str


@dataclass(frozen=True)
class FailedPhoto:
    source_path: Path
    reason: str


@dataclass
class OrganizeResult:
    total_count: int = 0
    processed: list[ProcessedPhoto] = field(default_factory=list)
    failed: list[FailedPhoto] = field(default_factory=list)

    @property
    def success_count(self) -> int:
        return len(self.processed)

    @property
    def failure_count(self) -> int:
        return len(self.failed)


def format_summary(result: OrganizeResult) -> str:
    lines = [
        "사진 정리 결과",
        f"- 전체 파일 수: {result.total_count}",
        f"- 성공: {result.success_count}",
        f"- 실패: {result.failure_count}",
    ]

    if result.failed:
        lines.append("- 실패 목록:")
        for failed_photo in result.failed:
            lines.append(f"  - {failed_photo.source_path}: {failed_photo.reason}")

    return "\n".join(lines)


def print_summary(result: OrganizeResult) -> None:
    print(format_summary(result))
