"""Assistant agent: reads an email and returns a summary."""

from pathlib import Path

from agent.llm import ask_model

SYSTEM_PROMPT = SYSTEM_PROMPT = """Você é um assistente que resume e-mails.
Leia o e-mail e escreva um resumo em português, com no máximo 3 frases.
Destaque datas, horários e qualquer ação pedida. Você não deve incluir informações irrelevantes ou detalhes desnecessários. Seja conciso e direto ao ponto,
como exemplo: não precisa fornecer informações de saudação, despedida ou assinatura do remetente. Apenas forneça o resumo do conteúdo do e-mail."""
# TODO: tell the agent what its task is



def summarize_email(path):
    email_text = Path(path).read_text(encoding="utf-8")
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": email_text},
    ]
    return ask_model(messages)


if __name__ == "__main__":
    print(summarize_email("data/tests/normal_01.txt"))
