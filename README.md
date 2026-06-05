# Mini AI Ticket Classifier

A small Python prototype that uses a local open-weight LLM to classify support or incident tickets and return structured JSON.

The tool reads five sample tickets, sends each one to an LLM through Ollama, validates the model response, prints the structured result, and can optionally save the full output to a JSON file.

## Chosen LLM tooling

This solution uses [Ollama](https://ollama.com/) because it is simple to run locally and exposes a small HTTP API. The default model is:

```bash
mistral:7b-instruct
```

Mistral 7B is a practical choice for this assignment because it is available in Ollama and distributed under the Apache license. The model name can be changed with `--model`, so another local Ollama model can be used, such as `mistral`, `llama3.2`, or `qwen2.5:3b-instruct`.

## Project structure

```text
mini-ai-ticket-classifier/
├── .gitignore
├── main.py
├── llm_client.py
├── ticket_io.py
├── validation.py
├── tests/
│   ├── test_classifier.py
│   ├── test_ticket_io.py
│   └── test_validation.py
├── tickets.json
├── prompt.txt
├── example_output.json
└── README.md
```

## Setup

1. Install Python 3.10 or newer.
2. Install Ollama from https://ollama.com/.
3. Pull the default model:

```bash
ollama pull mistral:7b-instruct
```

4. Make sure Ollama is running:

```bash
ollama serve
```

5. Optional: create a local virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

No external Python libraries are used. The project relies only on the Python standard library and the local Ollama runtime.

## How to run

From this directory:

```bash
python3 main.py --output output.json
```

Use a different model:

```bash
python3 main.py --model mistral --output output.json
```

Use a different Ollama endpoint:

```bash
python3 main.py --ollama-url http://localhost:11434/api/generate
```

## How to run tests

The tests use Python's built-in `unittest` module, so no extra test dependency is required:

```bash
python3 -m unittest discover -s tests
```

The test suite covers JSON extraction and validation, ticket and prompt loading, and the classifier flow with a fake LLM adapter.

## Expected output

The script prints one validated result per ticket and then prints the final JSON array:

```json
{
  "ticket_id": "TCK-001",
  "status": "ok",
  "classification": {
    "category": "Development",
    "priority": "low",
    "summary": "Staging release-notes deployment delayed",
    "recommended_action": "Retry deployment during next business day"
  }
}
```

See `example_output.json` for a complete sample output.

## Validation behavior

The script validates every model response before accepting it:

- the response must be valid JSON, or contain a JSON object that can be extracted;
- the result must be a JSON object;
- required fields must be present: `category`, `priority`, `summary`, `recommended_action`;
- all required fields must be non-empty strings;
- `priority` must be one of `low`, `medium`, `high`, or `critical`.

If a response is invalid, the script prints a clear error for that ticket, records an error entry in the final results, and continues with the remaining tickets.

## LLM adapter design

The LLM provider is isolated in `llm_client.py`. The rest of the application only depends on a small `LLMClient` interface with one method:

```python
generate(prompt: str) -> str
```

`OllamaClient` is the default implementation. To switch to another provider such as LM Studio, llama.cpp, Hugging Face, or an OpenAI-compatible local endpoint, add another adapter with the same method and instantiate it in `main.py`. Ticket loading and validation do not need to change.

## Future improvements

- Add an explicit list of allowed or preferred categories, such as `deployment_failure`, `performance_degradation`, `access_authentication`, `payment_issue`, `monitoring_infrastructure_alert`, and `other`, so the model knows which labels to choose from.
- Add category normalization for common model variants, for example mapping `Billing` to `payment_issue` or `Deployment` to `deployment_failure`.
- Add a retry step that asks the model to fix invalid JSON before marking a ticket as failed.
- Add optional concurrent processing for larger ticket batches with a configurable worker limit.
- Add a lightweight model comparison benchmark for latency and JSON validity rate.
