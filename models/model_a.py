from pathlib import Path

from config import client, MODEL_NAME, TEMPERATURE

_BASE_PROMPT = (Path(__file__).parent.parent / "prompts" / "base_prompt.txt").read_text()


def generate_email(intent, facts, tone):
    facts_str = "\n".join(f"- {f}" for f in facts) if isinstance(facts, list) else facts
    prompt = _BASE_PROMPT.format(intent=intent, facts=facts_str, tone=tone)

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[{"role": "user", "content": prompt}],
        temperature=TEMPERATURE
    )

    return response.choices[0].message.content