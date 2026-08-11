# LangGraph Tool-Enabled Chatbot

A simple chatbot built with [LangGraph](https://github.com/langchain-ai/langgraph) and a [Gradio](https://gradio.app) chat UI — no LLM required.

Messages are routed by keyword to one of four nodes:

- **greeter** — sends a one-time welcome message
- **echo** — echoes back what you said
- **fact** — replies with a random fun fact (triggered by "fact")
- **farewell** — says goodbye (triggered by "bye", "goodbye", "exit", "quit")

## Setup

```bash
uv sync
```

Select the project's `.venv` as the Jupyter kernel in VS Code, then run `langGraph_Chatbot.ipynb` top to bottom. The last cell launches the Gradio UI at `http://127.0.0.1:7860`.
