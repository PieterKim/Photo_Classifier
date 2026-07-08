from pathlib import Path
import unittest

from photo_classifier.cli import parse_args, parse_categories


class CliParsingTest(unittest.TestCase):
    def test_parse_args_returns_cli_options(self):
        options = parse_args(
            [
                "run",
                "--input",
                "./sample_photos",
                "--output",
                "./output",
                "--categories",
                "travel,family,food",
            ]
        )

        self.assertEqual(options.input_dir, Path("./sample_photos"))
        self.assertEqual(options.output_dir, Path("./output"))
        self.assertEqual(options.categories, ["travel", "family", "food"])

    def test_parse_categories_trims_spaces(self):
        categories = parse_categories(" travel, family , food ")

        self.assertEqual(categories, ["travel", "family", "food"])

    def test_parse_categories_rejects_empty_value(self):
        with self.assertRaises(Exception):
            parse_categories(" , ")


if __name__ == "__main__":
    unittest.main()
