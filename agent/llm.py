"""Single entry point for calls to the AI model."""

from dotenv import load_dotenv
from groq import Groq

from agent.tool_menu import TOOL_MENU

load_dotenv()

MODEL = "openai/gpt-oss-20b"
client = Groq()


def ask_model(messages):
    """Send the messages and the tool menu, and return the model's reply."""
    response = client.chat.completions.create(
        model=MODEL, messages=messages, tools=TOOL_MENU
    )
    return response.choices[0].message