from __future__ import annotations

from datetime import date, datetime
from pathlib import Path

_JPEG_START_MARKER = b"\xff\xd8"
_APP1_MARKER = b"\xff\xe1"
_EXIF_PREFIX = b"Exif\x00\x00"
_TAG_DATETIME = 0x0132
_TAG_EXIF_IFD_POINTER = 0x8769
_TAG_DATETIME_ORIGINAL = 0x9003


def get_photo_date(image_path: Path) -> date:
    taken_date = get_taken_date(image_path)
    if taken_date is not None:
        return taken_date

    modified_timestamp = image_path.stat().st_mtime
    return datetime.fromtimestamp(modified_timestamp).date()


def get_taken_date(image_path: Path) -> date | None:
    if image_path.suffix.lower() not in {".jpg", ".jpeg"}:
        return None

    try:
        return _read_jpeg_exif_date(image_path)
    except (OSError, ValueError, IndexError):
        return None


def _read_jpeg_exif_date(image_path: Path) -> date | None:
    data = image_path.read_bytes()
    if not data.startswith(_JPEG_START_MARKER):
        return None

    offset = 2
    while offset + 4 <= len(data):
        if data[offset] != 0xFF:
            return None

        marker = data[offset:offset + 2]
        segment_length = int.from_bytes(data[offset + 2:offset + 4], "big")
        segment_start = offset + 4
        segment_end = segment_start + segment_length - 2
        segment = data[segment_start:segment_end]

        if marker == _APP1_MARKER and segment.startswith(_EXIF_PREFIX):
            return _parse_tiff_exif_date(segment[len(_EXIF_PREFIX):])

        offset = segment_end

    return None


def _parse_tiff_exif_date(tiff_data: bytes) -> date | None:
    endian_marker = tiff_data[:2]
    if endian_marker == b"II":
        byte_order = "little"
    elif endian_marker == b"MM":
        byte_order = "big"
    else:
        return None

    if _read_int(tiff_data, 2, 2, byte_order) != 42:
        return None

    first_ifd_offset = _read_int(tiff_data, 4, 4, byte_order)
    first_ifd = _read_ifd_entries(tiff_data, first_ifd_offset, byte_order)

    date_text = _read_ascii_tag(tiff_data, first_ifd, _TAG_DATETIME, byte_order)
    exif_ifd_offset = _read_int_tag(first_ifd, _TAG_EXIF_IFD_POINTER, byte_order)

    if exif_ifd_offset is not None:
        exif_ifd = _read_ifd_entries(tiff_data, exif_ifd_offset, byte_order)
        date_text = (
            _read_ascii_tag(tiff_data, exif_ifd, _TAG_DATETIME_ORIGINAL, byte_order)
            or date_text
        )

    if date_text is None:
        return None

    return datetime.strptime(date_text[:19], "%Y:%m:%d %H:%M:%S").date()


def _read_ifd_entries(tiff_data: bytes, offset: int, byte_order: str) -> dict[int, tuple[int, int, bytes]]:
    entry_count = _read_int(tiff_data, offset, 2, byte_order)
    entries = {}

    for index in range(entry_count):
        entry_offset = offset + 2 + (index * 12)
        tag = _read_int(tiff_data, entry_offset, 2, byte_order)
        field_type = _read_int(tiff_data, entry_offset + 2, 2, byte_order)
        count = _read_int(tiff_data, entry_offset + 4, 4, byte_order)
        value_or_offset = tiff_data[entry_offset + 8:entry_offset + 12]
        entries[tag] = (field_type, count, value_or_offset)

    return entries


def _read_ascii_tag(
    tiff_data: bytes,
    entries: dict[int, tuple[int, int, bytes]],
    tag: int,
    byte_order: str,
) -> str | None:
    entry = entries.get(tag)
    if entry is None:
        return None

    field_type, count, value_or_offset = entry
    if field_type != 2:
        return None

    if count <= 4:
        raw_value = value_or_offset[:count]
    else:
        value_offset = int.from_bytes(value_or_offset, byte_order)
        raw_value = tiff_data[value_offset:value_offset + count]

    return raw_value.rstrip(b"\x00").decode("ascii", errors="ignore")


def _read_int_tag(
    entries: dict[int, tuple[int, int, bytes]],
    tag: int,
    byte_order: str,
) -> int | None:
    entry = entries.get(tag)
    if entry is None:
        return None

    field_type, _count, value_or_offset = entry
    if field_type not in {3, 4}:
        return None

    return int.from_bytes(value_or_offset, byte_order)


def _read_int(data: bytes, offset: int, size: int, byte_order: str) -> int:
    return int.from_bytes(data[offset:offset + size], byte_order)
