# Email Generation Assistant

An LLM-powered assistant that generates professional emails from structured input (intent, facts, tone). Two prompting strategies are evaluated head-to-head across 10 real-world scenarios using three custom metrics, producing a fully annotated JSON report and a CSV for spreadsheet analysis.

---

## Project Structure

```
email-generation-assistant/
├── app.py                       # Streamlit web interface
├── config.py                    # OpenAI client + shared constants (model, temperature)
├── main.py                      # CLI entry point — runs evaluation, writes results
├── models/
│   ├── model_a.py               # Strategy A: zero-shot with structured base prompt
│   └── model_b.py               # Strategy B: few-shot + role-playing system prompt
├── prompts/
│   ├── base_prompt.txt          # Prompt template used by Model A
│   ├── system_prompt_b.txt      # Role-playing system prompt used by Model B
│   └── few_shot_examples.json   # Two demonstration examples used by Model B
├── evaluation/
│   ├── evaluator.py             # Runs all test cases through a model; handles errors
│   └── metrics.py               # Implements the three custom evaluation metrics
├── data/
│   └── test_cases.json          # 10 scenarios, each with a full human reference email
└── results/                     # Created automatically on first run
    ├── results.json             # Full annotated evaluation report
    └── results.csv              # Flat scores table for spreadsheet analysis
```

---

## Setup

**Requirements:** Python 3.9+, [uv](https://github.com/astral-sh/uv) (or pip)

### 1. Clone the repository

```bash
git clone <repo-url>
cd email-generation-assistant
```

### 2. Install dependencies

```bash
uv sync
```

Or with pip:

```bash
pip install openai python-dotenv streamlit
```

### 3. Configure your API key

Create a `.env` file in the project root:

```
OPENAI_API_KEY=sk-...
```

---

## Running the App

### Web interface (Streamlit)

```bash
streamlit run app.py
```

Opens at `http://localhost:8501`. Enter an intent, facts, and tone in the sidebar, choose a model or compare both, and optionally run the evaluation metrics.

### CLI evaluation

```bash
python main.py
```

This will:
1. Load all 10 test scenarios from `data/test_cases.json`
2. Generate emails using **Model A** and **Model B**, printing progress per case
3. Score each email on three custom metrics
4. Auto-generate a comparative summary with a production recommendation
5. Save full results to `results/results.json` and `results/results.csv`

---

## Models & Prompting Strategies

### Model A — Zero-Shot (Structured Base Prompt)

Defined in `prompts/base_prompt.txt`. A concise, instruction-rich template that constrains the model to:
- Open with a `Subject:` line
- Include all provided facts naturally in the body
- Match the requested tone strictly
- Follow proper email structure (greeting → body → closing)

No examples are provided. The model must follow instructions alone.

### Model B — Few-Shot + Role-Playing

Combines two advanced techniques:

1. **Role-playing system prompt** (`prompts/system_prompt_b.txt`): Frames the model as a senior executive email communication expert, explicitly requiring Subject lines, proper structure, and tone calibration.

2. **Two-shot examples** (`prompts/few_shot_examples.json`): A formal follow-up and a polite extension request are prepended as conversation history, anchoring the model's output style and format before the real request.

Facts are formatted as bullet points in both models for clean, unambiguous injection into the prompt.

---

## Custom Evaluation Metrics

All three metrics are implemented in `evaluation/metrics.py`. The evaluator handles per-case and per-metric exceptions gracefully — a single failure does not abort the run.

### 1. SFCS — Semantic Fact Coverage Score

**What it measures:** Whether all user-provided facts are accurately and naturally incorporated into the email, with no hallucinations or distortions.

**Method:** LLM-as-a-Judge. The judge receives the facts list, the generated email, and the human reference email. It evaluates completeness, accuracy, natural integration, and — where a reference exists — how coverage compares to the gold standard.

**Range:** 0.0 (facts missing or wrong) → 1.0 (all facts correctly and naturally integrated)

---

### 2. TCPS — Tone Consistency & Professionalism Score

**What it measures:** How well the email matches the requested tone (formal, polite, urgent, empathetic, etc.) and maintains overall professionalism and clarity.

**Method:** LLM-as-a-Judge. The judge receives the expected tone and the generated email, scoring across three dimensions: tone accuracy, professionalism, and clarity.

**Range:** 0.0 (wrong tone, unprofessional) → 1.0 (perfect tone, highly professional)

---

### 3. SLQS — Structural & Linguistic Quality Score

**What it measures:** Whether the email is well-structured and linguistically sound.

**Method:** Hybrid — 40% rule-based + 60% LLM-as-a-Judge.

| Component | Weight | Checks |
|---|---|---|
| Rule-based | 40% | Subject line (+0.25), greeting (+0.25), closing (+0.25), length >30 words (+0.25) |
| LLM judge | 60% | Grammar, fluency, and coherence scored 0–1 |

**Range:** 0.0 (poor structure, bad grammar) → 1.0 (perfect structure and fluency)

---

**Overall score** per scenario = mean of SFCS + TCPS + SLQS.

---

## Comparative Analysis

### Which model performed better?

**Model A (Zero-shot) outperformed Model B (Few-shot + Role-playing) across all three metrics.**

| Metric | Model A | Model B | Winner |
|---|---|---|---|
| SFCS — Semantic Fact Coverage | 0.9100 | 0.8650 | **Model A** |
| TCPS — Tone & Professionalism | 0.8250 | 0.8050 | **Model A** |
| SLQS — Structure & Linguistics | 0.9100 | 0.9010 | **Model A** |
| **Overall** | **0.8817** | **0.8570** | **Model A** |

Model A leads by **0.0247 overall**, with the largest gap on SFCS (0.045), followed by TCPS (0.020) and SLQS (0.009).

---

### Biggest failure mode of Model B

Model B's most significant weakness was **SFCS — Semantic Fact Coverage** (gap: 0.045). The few-shot demonstration examples appear to anchor the model toward a more concise email style, which causes it to omit or only superficially reference provided facts.

This was most evident in two scenarios:

- **Reminder email** (urgent tone): Model B scored SFCS 0.80 and TCPS 0.60. Its opening line — *"I hope this message finds you well"* — is a polished pleasantry that directly conflicts with an urgent tone. The few-shot examples likely anchored a courteous opening style that the model applied even when urgency required skipping pleasantries. Overall: **0.76** (lowest score in the entire evaluation).
- **Job application** (formal tone): Model B scored SFCS 0.80 and overall **0.7833**. It compressed the Python and deep learning facts into a single vague sentence rather than grounding them in specifics, losing coverage depth.

In both cases, Model B's role-playing system prompt and demonstration examples pushed it toward a safe, polished register at the cost of completeness and tone accuracy in edge cases.

---

### Production recommendation

**Model A (Zero-shot) is recommended for production.**

It achieved a higher overall score (0.8817 vs. 0.857) and proved more reliable across diverse tones and intents — including edge cases like urgent and empathetic emails where tone accuracy is critical. Its structured base prompt directly constrains the model to include all facts and match the requested tone, producing more complete and contextually appropriate outputs without over-generalising from demonstration examples.

Model B's few-shot approach adds complexity without consistent benefit at this scale (2 examples, 10 scenarios). It should be revisited if more diverse, tone-matched demonstrations can be provided — particularly for urgent, empathetic, and formal tones where the current examples appear to cause regression.

### Why few-shot should have won — and why it didn't

In theory, few-shot + role-playing should outperform zero-shot. Concrete examples reduce output ambiguity, and a role-playing system prompt improves tone consistency by grounding the model in a specific persona. More context generally leads to better calibration.

The fact that Model A won is itself a meaningful finding. Several factors explain the reversal:

1. **Too few examples for the range of tones.** Only 2 demonstrations were provided, likely anchoring a polite/professional register that hurt edge cases like urgent and empathetic emails — tones that require actively suppressing pleasantries. Model B opened the urgent reminder email with *"I hope this message finds you well"*, a direct consequence of this anchoring.

2. **GPT-4o-mini is already a strong instruction follower.** On capable models, a well-structured zero-shot prompt with explicit constraints (Subject line, tone, facts) is often sufficient. Few-shot adds less marginal value than it would on weaker models.

3. **The demonstrations compressed output style.** Model B consistently produced shorter emails, which reduced fact coverage depth — directly hurting its SFCS scores.

4. **Prompt design quality outweighed technique choice.** Model A's base prompt explicitly required every fact to be included and the tone to be matched throughout. Model B relied on the examples to implicitly convey this, which proved less reliable across diverse scenarios.

The takeaway: few-shot prompting is only as good as the examples provided. With more demonstrations — covering urgent, empathetic, and formal tones explicitly — Model B would likely recover and surpass Model A.

---

## Output Format

### `results/results.json`

```json
{
  "metric_definitions": {
    "SFCS": { "name": "...", "description": "...", "method": "..." },
    "TCPS": { ... },
    "SLQS": { ... }
  },
  "summary": {
    "overall_winner": "model_a",
    "winner_by_metric": { "SFCS": "model_a", "TCPS": "model_a", "SLQS": "model_a", "overall": "model_a" },
    "score_delta_b_minus_a": { "SFCS": -0.045, "TCPS": -0.02, "SLQS": -0.009, "overall": -0.0247 },
    "recommendation": "Model A (zero-shot) is recommended for production..."
  },
  "model_a": {
    "strategy": "Zero-shot prompting ...",
    "results": [
      {
        "intent": "Follow up after interview",
        "tone": "formal",
        "reference_email": "Subject: ...\n\nDear ...",
        "generated_email": "Subject: ...\n\nDear ...",
        "SFCS": 0.90,
        "TCPS": 0.85,
        "SLQS": 0.91,
        "overall": 0.8867
      }
    ],
    "averages": { "SFCS_avg": 0.91, "TCPS_avg": 0.825, "SLQS_avg": 0.91, "overall_avg": 0.8817 }
  },
  "model_b": { ... }
}
```

### `results/results.csv`

| model | intent | tone | SFCS | TCPS | SLQS | overall |
|---|---|---|---|---|---|---|
| model_a | Follow up after interview | formal | 0.90 | 0.85 | 0.91 | 0.887 |
| model_b | Follow up after interview | formal | 0.85 | 0.85 | 0.91 | 0.870 |
| ... | | | | | | |
