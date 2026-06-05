from __future__ import annotations

import json
import unittest

from main import classify_ticket


class FakeLLMClient:
    def __init__(self, response: str) -> None:
        self.response = response
        self.prompts: list[str] = []

    def generate(self, prompt: str) -> str:
        self.prompts.append(prompt)
        return self.response


class ClassifierTests(unittest.TestCase):
    def test_classify_ticket_uses_llm_adapter_contract(self) -> None:
        response = {
            "category": "access_authentication",
            "priority": "Medium",
            "summary": "User can authenticate but lacks the required role.",
            "recommended_action": "Assign the application role and verify access.",
        }
        client = FakeLLMClient(json.dumps(response))
        ticket = {
            "id": "TCK-003",
            "title": "Cannot sign in",
            "description": "Okta succeeds but the application returns access denied.",
        }

        result = classify_ticket(
            ticket,
            "Classify this ticket:\n{{ticket}}",
            llm_client=client,
        )

        self.assertEqual(result["category"], "access_authentication")
        self.assertEqual(result["priority"], "medium")
        self.assertEqual(len(client.prompts), 1)
        self.assertIn("Ticket ID: TCK-003", client.prompts[0])


if __name__ == "__main__":
    unittest.main()
