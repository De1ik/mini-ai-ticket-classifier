"""JSON extraction and schema validation for model responses."""

from __future__ import annotations

import json
from typing import Any


REQUIRED_FIELDS = ("category", "priority", "summary", "recommended_action")
ALLOWED_PRIORITIES = {"low", "medium", "high", "critical"}


class ClassificationError(ValueError):
    """Raised when the model response cannot be used as a valid classification."""


def extract_json_object(raw_response: str) -> dict[str, Any]:
    """Parse a JSON object, falling back to extraction from extra model text."""
    try:
        parsed = json.loads(raw_response)
    except json.JSONDecodeError:
        json_text = _find_first_json_object(raw_response)
        try:
            parsed = json.loads(json_text)
        except json.JSONDecodeError as exc:
            raise ClassificationError(
                f"Extracted JSON object is invalid: {exc}"
            ) from exc

    if not isinstance(parsed, dict):
        raise ClassificationError("Model response must be a JSON object.")

    return parsed


def _find_first_json_object(text: str) -> str:
    start = text.find("{")
    if start == -1:
        raise ClassificationError("No JSON object found in model response.")

    depth = 0
    in_string = False
    escape = False

    for index in range(start, len(text)):
        char = text[index]

        if escape:
            escape = False
            continue

        if char == "\\" and in_string:
            escape = True
            continue

        if char == '"':
            in_string = not in_string
            continue

        if in_string:
            continue

        if char == "{":
            depth += 1
        elif char == "}":
            depth -= 1
            if depth == 0:
                return text[start : index + 1]

    raise ClassificationError("JSON object in model response is incomplete.")


def validate_classification(data: dict[str, Any]) -> dict[str, str]:
    """Validate required fields and normalize priority casing."""
    missing_fields = [field for field in REQUIRED_FIELDS if field not in data]
    if missing_fields:
        raise ClassificationError(
            f"Missing required field(s): {', '.join(missing_fields)}"
        )

    result: dict[str, str] = {}
    for field in REQUIRED_FIELDS:
        value = data[field]
        if not isinstance(value, str) or not value.strip():
            raise ClassificationError(f"Field '{field}' must be a non-empty string.")
        result[field] = value.strip()

    result["priority"] = result["priority"].lower()
    if result["priority"] not in ALLOWED_PRIORITIES:
        allowed = ", ".join(sorted(ALLOWED_PRIORITIES))
        raise ClassificationError(
            f"Invalid priority '{result['priority']}'. Allowed values: {allowed}."
        )

    return result
