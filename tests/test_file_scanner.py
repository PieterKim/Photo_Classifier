from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from photo_classifier.file_scanner import find_image_files

TEST_TMP_DIR = Path(".tmp_tests")


class FileScannerTest(unittest.TestCase):
    def test_find_image_files_returns_supported_images_only(self):
        TEST_TMP_DIR.mkdir(exist_ok=True)

        with TemporaryDirectory(dir=TEST_TMP_DIR) as temp_dir:
            folder = Path(temp_dir)
            jpg_file = folder / "photo.jpg"
            png_file = folder / "image.PNG"
            text_file = folder / "memo.txt"
            jpg_file.write_bytes(b"jpg")
            png_file.write_bytes(b"png")
            text_file.write_text("not image", encoding="utf-8")

            result = find_image_files(folder)

            self.assertEqual(result, [png_file, jpg_file])


if __name__ == "__main__":
    unittest.main()
