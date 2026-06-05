from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from ticket_io import build_prompt, load_prompt, load_tickets, render_ticket


class TicketIOTests(unittest.TestCase):
    def test_loads_valid_tickets(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "tickets.json"
            path.write_text(
                json.dumps(
                    [
                        {
                            "id": "TCK-001",
                            "title": "Login failed",
                            "description": "User cannot sign in with SSO.",
                        }
                    ]
                ),
                encoding="utf-8",
            )

            tickets = load_tickets(path)

        self.assertEqual(tickets[0]["id"], "TCK-001")
        self.assertEqual(tickets[0]["title"], "Login failed")

    def test_rejects_ticket_file_that_is_not_array(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "tickets.json"
            path.write_text(json.dumps({"id": "TCK-001"}), encoding="utf-8")

            with self.assertRaises(SystemExit):
                load_tickets(path)

    def test_rejects_ticket_missing_required_text_fields(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "tickets.json"
            path.write_text(
                json.dumps([{"id": "TCK-001", "title": "Missing description"}]),
                encoding="utf-8",
            )

            with self.assertRaises(SystemExit):
                load_tickets(path)

    def test_load_prompt_requires_ticket_placeholder(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "prompt.txt"
            path.write_text("Classify this ticket.", encoding="utf-8")

            with self.assertRaises(SystemExit):
                load_prompt(path)

    def test_build_prompt_renders_ticket(self) -> None:
        ticket = {
            "id": "TCK-002",
            "title": "Slow dashboard",
            "description": "Dashboard takes 10 seconds to load.",
        }

        prompt = build_prompt("Ticket:\n{{ticket}}", ticket)

        self.assertIn("Ticket ID: TCK-002", prompt)
        self.assertIn("Title: Slow dashboard", prompt)
        self.assertIn(render_ticket(ticket), prompt)


if __name__ == "__main__":
    unittest.main()
