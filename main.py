#!/usr/bin/env python3
"""Mini AI Ticket Classifier using a local Ollama model."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from llm_client import DEFAULT_MODEL, DEFAULT_OLLAMA_URL, LLMClient, OllamaClient
from ticket_io import Ticket, build_prompt, load_prompt, load_tickets
from validation import (
    ClassificationError,
    extract_json_object,
    validate_classification,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify support tickets with a local Ollama LLM."
    )
    parser.add_argument(
        "--tickets",
        default="tickets.json",
        help="Path to a JSON file containing sample tickets.",
    )
    parser.add_argument(
        "--prompt",
        default="prompt.txt",
        help="Path to the prompt template.",
    )
    parser.add_argument(
        "--model",
        default=DEFAULT_MODEL,
        help=f"Ollama model name. Default: {DEFAULT_MODEL}",
    )
    parser.add_argument(
        "--ollama-url",
        default=DEFAULT_OLLAMA_URL,
        help=f"Ollama generate endpoint. Default: {DEFAULT_OLLAMA_URL}",
    )
    parser.add_argument(
        "--output",
        help="Optional path where the final JSON results should be saved.",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=120,
        help="Request timeout in seconds. Default: 120",
    )
    return parser.parse_args()


def classify_ticket(
    ticket: Ticket,
    prompt_template: str,
    *,
    llm_client: LLMClient,
) -> dict[str, str]:
    """Classify one ticket by calling an LLM adapter and validating its JSON output."""
    prompt = build_prompt(prompt_template, ticket)
    raw_response = llm_client.generate(prompt)
    parsed_response = extract_json_object(raw_response)
    return validate_classification(parsed_response)


def main() -> int:
    args = parse_args()
    base_dir = Path(__file__).resolve().parent
    tickets_path = Path(args.tickets)
    prompt_path = Path(args.prompt)

    if not tickets_path.is_absolute():
        tickets_path = base_dir / tickets_path
    if not prompt_path.is_absolute():
        prompt_path = base_dir / prompt_path

    tickets = load_tickets(tickets_path)
    prompt_template = load_prompt(prompt_path)
    llm_client = OllamaClient(
        model=args.model,
        url=args.ollama_url,
        timeout=args.timeout,
    )
    results: list[dict[str, Any]] = []

    for ticket in tickets:
        try:
            classification = classify_ticket(
                ticket,
                prompt_template,
                llm_client=llm_client,
            )
        except (ClassificationError, RuntimeError) as exc:
            print(
                f"[ERROR] {ticket['id']}: {exc}",
                file=sys.stderr,
            )
            results.append(
                {
                    "ticket_id": ticket["id"],
                    "status": "error",
                    "error": str(exc),
                }
            )
            continue

        result = {
            "ticket_id": ticket["id"],
            "status": "ok",
            "classification": classification,
        }
        results.append(result)
        print(json.dumps(result, indent=2))

    print("\nFinal structured results:")
    print(json.dumps(results, indent=2))

    if args.output:
        output_path = Path(args.output)
        output_path.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
        print(f"\nSaved results to {output_path}")

    return 0


if __name__ == "__main__":
    main()
