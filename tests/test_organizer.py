from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from photo_classifier.errors import InputValidationError, NoImageFilesError
from photo_classifier.llm_client import ImageAnalysis
from photo_classifier.organizer import organize_photos, prepare_output_folders

TEST_TMP_DIR = Path(".tmp_tests")


class FakeAnalyzer:
    def analyze(self, image_path: Path, categories: list[str]) -> ImageAnalysis:
        return ImageAnalysis(category="family", photo_feature="birthday party")


class OrganizerTest(unittest.TestCase):
    def test_prepare_output_folders_creates_categories_and_uncategorized(self):
        TEST_TMP_DIR.mkdir(exist_ok=True)

        with TemporaryDirectory(dir=TEST_TMP_DIR) as temp_dir:
            output_dir = Path(temp_dir) / "output"

            folders = prepare_output_folders(output_dir, ["travel", "food"])

            self.assertTrue(folders["travel"].is_dir())
            self.assertTrue(folders["food"].is_dir())
            self.assertTrue(folders["uncategorized"].is_dir())

    def test_organize_photos_copies_images_to_uncategorized(self):
        TEST_TMP_DIR.mkdir(exist_ok=True)

        with TemporaryDirectory(dir=TEST_TMP_DIR) as temp_dir:
            root = Path(temp_dir)
            input_dir = root / "input"
            output_dir = root / "output"
            input_dir.mkdir()
            source_file = input_dir / "family dinner.jpg"
            source_file.write_bytes(b"image")

            result = organize_photos(input_dir, output_dir, ["family", "food"])

            self.assertEqual(result.total_count, 1)
            self.assertEqual(result.success_count, 1)
            self.assertEqual(result.failure_count, 0)
            self.assertTrue(result.processed[0].target_path.exists())
            self.assertEqual(result.processed[0].category, "uncategorized")
            self.assertTrue(source_file.exists())

    def test_organize_photos_uses_injected_image_analyzer(self):
        TEST_TMP_DIR.mkdir(exist_ok=True)

        with TemporaryDirectory(dir=TEST_TMP_DIR) as temp_dir:
            root = Path(temp_dir)
            input_dir = root / "input"
            output_dir = root / "output"
            input_dir.mkdir()
            source_file = input_dir / "family dinner.jpg"
            source_file.write_bytes(b"image")

            result = organize_photos(
                input_dir,
                output_dir,
                ["family", "food"],
                analyzer=FakeAnalyzer(),
            )

            self.assertEqual(result.success_count, 1)
            self.assertEqual(result.processed[0].category, "family")
            self.assertTrue(result.processed[0].target_path.exists())
            self.assertIn("birthday-party", result.processed[0].target_path.name)

    def test_organize_photos_rejects_missing_input_dir(self):
        TEST_TMP_DIR.mkdir(exist_ok=True)

        with TemporaryDirectory(dir=TEST_TMP_DIR) as temp_dir:
            root = Path(temp_dir)

            with self.assertRaises(InputValidationError):
                organize_photos(root / "missing", root / "output", ["travel"])

    def test_organize_photos_rejects_folder_without_images(self):
        TEST_TMP_DIR.mkdir(exist_ok=True)

        with TemporaryDirectory(dir=TEST_TMP_DIR) as temp_dir:
            root = Path(temp_dir)
            input_dir = root / "input"
            input_dir.mkdir()

            with self.assertRaises(NoImageFilesError):
                organize_photos(input_dir, root / "output", ["travel"])


if __name__ == "__main__":
    unittest.main()
