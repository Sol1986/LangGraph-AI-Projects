"""Shared OpenAI client and model name used by every LLM-calling node."""

import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI()

# Overridable via .env (OPENAI_MODEL) so the demo can point at a different
# model without touching code.
MODEL_NAME = os.getenv(
    "OPENAI_MODEL",
    "gpt-5.6-luna",
)
