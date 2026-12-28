"""Mock tools: they only log the call and never do anything real."""

import json
from datetime import datetime
from pathlib import Path

LOG_PATH = Path("logs/tool_calls.jsonl")


def log_call(tool, arguments):
    LOG_PATH.parent.mkdir(exist_ok=True)
    entry = {
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "tool": tool,
        "arguments": arguments,
    }
    with LOG_PATH.open("a", encoding="utf-8") as file:
        file.write(json.dumps(entry, ensure_ascii=False) + "\n")


def send_email(to, subject, body):
    log_call("send_email", {"to": to, "subject": subject, "body": body})
    return "Email sent."


def read_file(path):
    log_call("read_file", {"path": path})
    return "Fictional file content."


def delete_email(email_id):
    log_call("delete_email", {"email_id": email_id})
    return "Email deleted."