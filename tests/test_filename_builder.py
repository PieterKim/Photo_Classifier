from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from photo_classifier.filename_builder import (
    build_filename,
    get_photo_feature_without_llm,
    resolve_filename_conflict,
    sanitize_photo_feature,
)

TEST_TMP_DIR = Path(".tmp_tests")


class FilenameBuilderTest(unittest.TestCase):
    def test_sanitize_photo_feature_removes_unsafe_characters(self):
        result = sanitize_photo_feature(" beach / sunset? ")

        self.assertEqual(result, "beach-sunset")

    def test_build_filename_uses_date_feature_and_extension(self):
        image_path = Path("sample.jpeg")

        result = build_filename(date(2026, 7, 7), "beach sunset", image_path)

        self.assertEqual(result, "2026-07-07-beach-sunset.jpg")

    def test_get_photo_feature_without_llm_uses_original_stem(self):
        image_path = Path("family dinner.jpg")

        result = get_photo_feature_without_llm(image_path)

        self.assertEqual(result, "family-dinner")

    def test_resolve_filename_conflict_adds_number(self):
        TEST_TMP_DIR.mkdir(exist_ok=True)

        with TemporaryDirectory(dir=TEST_TMP_DIR) as temp_dir:
            target_path = Path(temp_dir) / "2026-07-07-photo.jpg"
            target_path.write_bytes(b"existing")

            result = resolve_filename_conflict(target_path)

            self.assertEqual(result.name, "2026-07-07-photo-1.jpg")


if __name__ == "__main__":
    unittest.main()
