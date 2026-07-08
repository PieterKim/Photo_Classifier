import json
from pathlib import Path
import unittest

from photo_classifier.config import LlmSettings
from photo_classifier.llm_client import LlmImageAnalyzer


class LlmClientTest(unittest.TestCase):
    def test_parse_response_returns_allowed_category_and_feature(self):
        analyzer = LlmImageAnalyzer(
            LlmSettings(
                api_key="test-key",
                model="test-model",
            )
        )
        response = {
            "choices": [
                {
                    "message": {
                        "content": json.dumps(
                            {
                                "category": "food",
                                "photo_feature": "pasta dinner",
                            }
                        )
                    }
                }
            ]
        }

        result = analyzer._parse_response(response, ["food", "travel"])

        self.assertEqual(result.category, "food")
        self.assertEqual(result.photo_feature, "pasta dinner")

    def test_parse_response_uses_uncategorized_for_unknown_category(self):
        analyzer = LlmImageAnalyzer(
            LlmSettings(
                api_key="test-key",
                model="test-model",
            )
        )
        response = {
            "choices": [
                {
                    "message": {
                        "content": json.dumps(
                            {
                                "category": "unknown",
                                "photo_feature": "quiet street",
                            }
                        )
                    }
                }
            ]
        }

        result = analyzer._parse_response(response, ["food", "travel"])

        self.assertEqual(result.category, "uncategorized")

    def test_build_payload_contains_model_categories_and_image(self):
        analyzer = LlmImageAnalyzer(
            LlmSettings(
                api_key="test-key",
                model="test-model",
            )
        )
        image_path = Path("sample.jpg")

        original_build_data_url = __import__(
            "photo_classifier.llm_client",
            fromlist=["_build_data_url"],
        )._build_data_url

        try:
            import photo_classifier.llm_client as llm_client

            llm_client._build_data_url = lambda _path: "data:image/jpeg;base64,test"
            payload = analyzer._build_payload(image_path, ["food", "travel"])
        finally:
            llm_client._build_data_url = original_build_data_url

        self.assertEqual(payload["model"], "test-model")
        self.assertIn("food, travel", payload["messages"][1]["content"][0]["text"])
        self.assertEqual(
            payload["messages"][1]["content"][1]["image_url"]["url"],
            "data:image/jpeg;base64,test",
        )


if __name__ == "__main__":
    unittest.main()
