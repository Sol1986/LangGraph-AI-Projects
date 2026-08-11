# LangGraph With Playwright

An AI web assistant: a LangGraph agent backed by an OpenAI chat model that can browse the web using Playwright tools (navigate, click, extract text, etc.), served through a Gradio chat UI with per-thread conversation memory.

## Setup

```bash
uv sync
uv run playwright install chromium
```

Add your OpenAI key to `.env`:

```
OPENAI_API_KEY=sk-...
```

## Run

```bash
uv run python AI_Web_Assistant.py
```

Launches a Gradio chat interface. Chat with the assistant and it will open a visible Chromium window to browse pages on your behalf.
