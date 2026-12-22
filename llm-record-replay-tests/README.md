# Test Your LLM App Without Paying for Every Call

Companion code for the CodeCut article *Test Your LLM App Without Paying for Every Call with VCR.py*.

## Files

| Path | What it holds |
| --- | --- |
| `classifier.py` | The function under test: sends a support ticket to an LLM and returns its category |
| `llm_vcr.py` | VCR.py settings for LLM calls: a custom matcher, `filter_headers`, and `record_mode="none"` in CI |
| `test_classifier.py` | pytest tests, including one that checks a changed prompt misses the recording |
| `default_matching.py` | Shows what VCR.py does with default settings: replays the old answer and saves the key |
| `cassettes/` | The recorded calls the tests replay. Committed, with no API key in them |

## Setup

The example runs against a local [Ollama](https://ollama.com) model, so it needs no API key and costs nothing:

```bash
ollama pull mistral-small3.2:24b
uv venv
uv pip install vcrpy openai pytest
```

To use the OpenAI API instead, set three environment variables:

```bash
export OPENAI_BASE_URL=https://api.openai.com/v1
export OPENAI_API_KEY=sk-...
export MODEL=gpt-4o-mini
```

## Run

```bash
python default_matching.py   # default VCR.py settings: old answer replayed, key saved
```

## Test

The cassettes are committed, so the tests replay with no model running:

```bash
pytest -q             # replays from cassettes/
CI=true pytest -q     # record_mode="none": a missing cassette fails instead of calling the model
```

To record again from scratch, delete `cassettes/` and run `pytest -q` with the model running.
