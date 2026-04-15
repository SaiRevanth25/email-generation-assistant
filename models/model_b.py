import json
from pathlib import Path

from config import client, MODEL_NAME, TEMPERATURE

_PROMPTS_DIR = Path(__file__).parent.parent / "prompts"

with open(_PROMPTS_DIR / "few_shot_examples.json") as f:
    _FEW_SHOT_EXAMPLES = json.load(f)

_SYSTEM_PROMPT = (_PROMPTS_DIR / "system_prompt_b.txt").read_text().strip()


def generate_email(intent, facts, tone):
    facts_str = "\n".join(f"- {f}" for f in facts) if isinstance(facts, list) else facts

    messages = [{"role": "system", "content": _SYSTEM_PROMPT}]

    for ex in _FEW_SHOT_EXAMPLES:
        ex_facts = ex["facts"]
        if isinstance(ex_facts, list):
            ex_facts = "\n".join(f"- {f}" for f in ex_facts)
        messages.append({
            "role": "user",
            "content": f"Intent: {ex['intent']}\nFacts:\n{ex_facts}\nTone: {ex['tone']}"
        })
        messages.append({
            "role": "assistant",
            "content": ex["email"]
        })

    messages.append({
        "role": "user",
        "content": f"Intent: {intent}\nFacts:\n{facts_str}\nTone: {tone}"
    })

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=messages,
        temperature=TEMPERATURE
    )

    return response.choices[0].message.content
