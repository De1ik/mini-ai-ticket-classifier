"""Ticket and prompt file helpers."""

from __future__ import annotations

import json
from pathlib import Path


Ticket = dict[str, str]


def load_tickets(path: Path) -> list[Ticket]:
    """Load ticket objects from JSON and fail fast with CLI-friendly errors."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise SystemExit(f"Tickets file not found: {path}") from exc
    except json.JSONDecodeError as exc:
        raise SystemExit(f"Tickets file is not valid JSON: {path}: {exc}") from exc

    if not isinstance(data, list):
        raise SystemExit("Tickets file must contain a JSON array.")

    tickets: list[Ticket] = []
    for index, item in enumerate(data, start=1):
        if not isinstance(item, dict):
            raise SystemExit(f"Ticket #{index} must be a JSON object.")

        ticket_id = item.get("id", f"TICKET-{index:03d}")
        title = item.get("title")
        description = item.get("description")

        if (
            not isinstance(ticket_id, str)
            or not isinstance(title, str)
            or not isinstance(description, str)
        ):
            raise SystemExit(
                f"Ticket #{index} must include string fields: id, title, description."
            )

        tickets.append(
            {
                "id": ticket_id,
                "title": title,
                "description": description,
            }
        )

    return tickets


def load_prompt(path: Path) -> str:
    """Load a prompt template and ensure it contains the ticket placeholder."""
    try:
        prompt = path.read_text(encoding="utf-8")
    except FileNotFoundError as exc:
        raise SystemExit(f"Prompt file not found: {path}") from exc

    if "{{ticket}}" not in prompt:
        raise SystemExit("Prompt template must contain the {{ticket}} placeholder.")

    return prompt


def render_ticket(ticket: Ticket) -> str:
    """Render one ticket into the plain-text block inserted into the prompt."""
    return (
        f"Ticket ID: {ticket['id']}\n"
        f"Title: {ticket['title']}\n"
        f"Description: {ticket['description']}"
    )


def build_prompt(prompt_template: str, ticket: Ticket) -> str:
    """Insert a rendered ticket into the prompt template."""
    return prompt_template.replace("{{ticket}}", render_ticket(ticket))
