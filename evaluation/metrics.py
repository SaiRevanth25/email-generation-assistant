import re

from config import client, MODEL_NAME


def call_llm(prompt):
    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[{"role": "user", "content": prompt}],
        temperature=0
    )
    return response.choices[0].message.content.strip()


def semantic_fact_score(email, facts, reference=None):
    facts_str = "\n".join(f"- {f}" for f in facts) if isinstance(facts, list) else facts
    reference_block = f"\nHuman Reference Email:\n{reference}\n" if reference else ""

    prompt = f"""You are a strict expert evaluator assessing an AI-generated email.

Facts that MUST be included in the email:
{facts_str}
{reference_block}
Generated Email:
{email}

Evaluate strictly:
- Are ALL facts included? Deduct significantly for any missing fact.
- Are they accurate (no hallucination or distortion)?
- Are they naturally integrated into the email body?
{"- Compare coverage depth and accuracy against the human reference." if reference else ""}

Be strict. Reserve scores above 0.9 only for emails that fully and naturally cover every fact.
Score from 0 to 1. Return ONLY a number."""

    try:
        return float(call_llm(prompt))
    except ValueError:
        return 0.5


def tone_professionalism_score(email, tone, reference=None):
    reference_block = f"\nHuman Reference Email:\n{reference}\n" if reference else ""

    prompt = f"""You are a strict expert evaluator assessing an AI-generated email.

Expected Tone: {tone}
{reference_block}
Generated Email:
{email}

Evaluate strictly:
1. Does the email consistently match the expected tone ({tone}) throughout — including the opening line?
2. Is the language professional and appropriate for the context?
3. Is the message clear and well-expressed?
{"4. Compare tone calibration against the human reference. How closely does the generated email match the reference's register and emotional calibration?" if reference else ""}

Be strict. A formal email that opens casually, or an urgent email that opens with pleasantries, should score below 0.8.
Score from 0 to 1. Return ONLY a number."""

    try:
        return float(call_llm(prompt))
    except ValueError:
        return 0.5


def structure_linguistic_score(email, reference=None):
    # Rule-based check (40% weight)
    rule_score = 0
    email_lower = email.lower()

    if re.search(r"subject\s*:", email_lower):
        rule_score += 0.25
    if re.search(r"(dear|hello|hi|greetings)", email_lower):
        rule_score += 0.25
    if re.search(r"(regards|sincerely|thank you|thanks|warm regards|best regards)", email_lower):
        rule_score += 0.25
    if len(email.split()) > 30:
        rule_score += 0.25

    reference_block = f"\nHuman Reference Email:\n{reference}\n" if reference else ""

    prompt = f"""You are a strict expert evaluator assessing an AI-generated email.
{reference_block}
Generated Email:
{email}

Evaluate strictly:
- Grammar and spelling correctness
- Fluency and natural flow
- Coherence and logical structure
- Paragraph organisation and email length appropriateness
{"- Compare structural quality against the human reference. Note differences in Subject line quality, paragraph depth, and closing effectiveness." if reference else ""}

Be strict. Reserve scores above 0.9 only for emails that are polished, well-organised, and comparable in quality to a human-written professional email.
Score from 0 to 1. Return ONLY a number."""

    try:
        llm_score = float(call_llm(prompt))
    except ValueError:
        llm_score = 0.5

    return (0.4 * rule_score) + (0.6 * llm_score)
