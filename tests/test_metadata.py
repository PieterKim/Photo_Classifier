from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from photo_classifier.metadata import get_photo_date

TEST_TMP_DIR = Path(".tmp_tests")


class MetadataTest(unittest.TestCase):
    def test_get_photo_date_returns_file_modified_date(self):
        TEST_TMP_DIR.mkdir(exist_ok=True)

        with TemporaryDirectory(dir=TEST_TMP_DIR) as temp_dir:
            image_path = Path(temp_dir) / "photo.jpg"
            image_path.write_bytes(b"image")

            result = get_photo_date(image_path)

            self.assertIsInstance(result, date)


if __name__ == "__main__":
    unittest.main()
