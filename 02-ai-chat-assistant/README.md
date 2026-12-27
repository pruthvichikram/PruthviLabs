# AI Chat Assistant

A lightweight command-line assistant with a safe local fallback and optional OpenAI-compatible API mode.

## Features
- Local FAQ mode works without an API key
- Optional remote LLM mode using an OpenAI-compatible endpoint
- Conversation history, `/reset`, `/help`, `/exit`
- API key read from environment variable (never hard-code secrets)
- Basic error handling and unit tests

## Run
```bash
python -m venv .venv
# activate the environment, then:
pip install -r requirements.txt
python main.py
```
For remote mode, set `OPENAI_API_KEY` and optionally `OPENAI_MODEL` / `OPENAI_BASE_URL` in your environment. Remote mode sends prompts to the configured provider; review that provider's privacy terms before use.

This is a portfolio learning project, not a production assistant. Local mode uses simple keyword matching rather than a trained AI model.
