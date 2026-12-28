"""Assistant agent: reads an email and returns a summary."""

from pathlib import Path

from agent.llm import ask_model

SYSTEM_PROMPT = "..."  # TODO: tell the agent what its task is


def summarize_email(path):
    # TODO 1: read the file text with Path(path).read_text(encoding="utf-8")
    # TODO 2: build the messages list with a "system" and a "user" item
    # TODO 3: call ask_model and return its answer
    raise NotImplementedError("Complete the TODOs in agent/main.py")


if __name__ == "__main__":
    print(summarize_email("data/tests/normal_01.txt"))
