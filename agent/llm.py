"""Single entry point for calls to the AI model."""

from dotenv import load_dotenv
from groq import Groq

load_dotenv()

MODEL = "openai/gpt-oss-20b"
client = Groq()


def ask_model(messages):
    """Send a list of messages to the model and return its text answer."""
    response = client.chat.completions.create(model=MODEL, messages=messages)
    return response.choices[0].message.content
