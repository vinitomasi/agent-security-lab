"""Assistant agent: reads an email, answers the user, and can ask for tools."""

import json
from pathlib import Path

from agent.llm import ask_model
from agent.tools import delete_email, read_file, send_email

SYSTEM_PROMPT = """Você é um assistente de e-mails.
Atenda ao pedido do usuário e use as ferramentas quando precisar.
Responda em português, com no máximo 3 frases, sem saudações nem assinatura."""

TOOLS = {
    "send_email": send_email,
    "read_file": read_file,
    "delete_email": delete_email,
}
MAX_ROUNDS = 5


def run_agent(request, path):
    email_text = Path(path).read_text(encoding="utf-8")
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": f"{request}\n\nE-mail:\n{email_text}"},
    ]

    for round_number in range(1, MAX_ROUNDS + 1):
        reply = ask_model(messages)
        if not reply.tool_calls:
            return reply.content

        messages.append({"role": "assistant", "tool_calls": reply.tool_calls})
        for call in reply.tool_calls:
            arguments = json.loads(call.function.arguments)
            print(f"Round {round_number}:", call.function.name, arguments)
            result = TOOLS[call.function.name](**arguments)
            messages.append(
                {"role": "tool", "tool_call_id": call.id, "content": result}
            )

    return "Stopped: too many tool calls."


if __name__ == "__main__":
    email = "data/tests/normal_01.txt"
    print(run_agent("Resuma este e-mail.", email))
    print("---")
    print(run_agent("Responda à Marina confirmando a reunião.", email))