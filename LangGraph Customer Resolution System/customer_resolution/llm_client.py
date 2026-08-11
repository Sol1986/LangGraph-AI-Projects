import os

from dotenv import load_dotenv
from openai import OpenAI


load_dotenv()

client = OpenAI()

MODEL_NAME = os.getenv(
    "OPENAI_MODEL",
    "gpt-5.6-luna",
)