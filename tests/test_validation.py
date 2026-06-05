from __future__ import annotations

import json
import unittest

from validation import (
    ClassificationError,
    extract_json_object,
    validate_classification,
)


VALID_CLASSIFICATION = {
    "category": "payment_issue",
    "priority": "high",
    "summary": "Customer was charged twice for one order.",
    "recommended_action": "Reconcile gateway captures and refund the duplicate charge.",
}


class ValidationTests(unittest.TestCase):
    def test_extracts_plain_json_object(self) -> None:
        result = extract_json_object(json.dumps(VALID_CLASSIFICATION))

        self.assertEqual(result["category"], "payment_issue")

    def test_extracts_json_object_from_extra_text(self) -> None:
        raw_response = f"Here is the result: {json.dumps(VALID_CLASSIFICATION)} Done."

        result = extract_json_object(raw_response)

        self.assertEqual(result["priority"], "high")

    def test_rejects_malformed_extracted_json(self) -> None:
        with self.assertRaises(ClassificationError):
            extract_json_object('prefix {"category": "payment_issue", } suffix')

    def test_rejects_non_object_json(self) -> None:
        with self.assertRaises(ClassificationError):
            extract_json_object('["not", "an", "object"]')

    def test_validates_and_normalizes_priority(self) -> None:
        payload = dict(VALID_CLASSIFICATION)
        payload["priority"] = "HIGH"

        result = validate_classification(payload)

        self.assertEqual(result["priority"], "high")

    def test_rejects_missing_required_field(self) -> None:
        payload = dict(VALID_CLASSIFICATION)
        del payload["recommended_action"]

        with self.assertRaises(ClassificationError):
            validate_classification(payload)

    def test_rejects_invalid_priority(self) -> None:
        payload = dict(VALID_CLASSIFICATION)
        payload["priority"] = "urgent"

        with self.assertRaises(ClassificationError):
            validate_classification(payload)

    def test_rejects_empty_string_field(self) -> None:
        payload = dict(VALID_CLASSIFICATION)
        payload["summary"] = "   "

        with self.assertRaises(ClassificationError):
            validate_classification(payload)


if __name__ == "__main__":
    unittest.main()
