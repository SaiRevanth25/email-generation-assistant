import csv
import json
import os
from models import model_a, model_b
from evaluation.evaluator import evaluate_model

METRIC_DEFINITIONS = {
    "SFCS": {
        "name": "Semantic Fact Coverage Score",
        "description": (
            "Measures whether all key facts provided by the user are accurately "
            "and naturally incorporated into the generated email. An LLM judge "
            "checks for fact completeness, correctness (no hallucination), natural "
            "integration, and — where available — compares coverage against the "
            "human reference email. Score range: 0.0 – 1.0."
        ),
        "method": "LLM-as-a-Judge (with human reference comparison)"
    },
    "TCPS": {
        "name": "Tone Consistency & Professionalism Score",
        "description": (
            "Evaluates how well the generated email matches the requested tone "
            "(e.g. formal, polite, urgent) and maintains overall professionalism "
            "and clarity throughout — including the opening line. An LLM judge "
            "scores tone accuracy, professionalism, clarity, and compares tone "
            "calibration against the human reference email. Score range: 0.0 – 1.0."
        ),
        "method": "LLM-as-a-Judge (with human reference comparison)"
    },
    "SLQS": {
        "name": "Structural & Linguistic Quality Score",
        "description": (
            "Assesses structural completeness and linguistic quality using a hybrid "
            "approach: (1) rule-based checks for Subject line, greeting, closing, "
            "and sufficient length — each worth 0.25, weighted 40% total; "
            "(2) an LLM judge scoring grammar, fluency, coherence, and structural "
            "quality compared against the human reference email, weighted 60%. "
            "Score range: 0.0 – 1.0."
        ),
        "method": "Hybrid (Rule-based 40% + LLM-as-a-Judge with reference 60%)"
    }
}


def compute_avg(results):
    valid = [r for r in results if r.get("overall") is not None]
    if not valid:
        return {"SFCS_avg": None, "TCPS_avg": None, "SLQS_avg": None, "overall_avg": None}
    n = len(valid)
    return {
        "SFCS_avg": round(sum(r["SFCS"] for r in valid if r["SFCS"] is not None) / n, 4),
        "TCPS_avg": round(sum(r["TCPS"] for r in valid if r["TCPS"] is not None) / n, 4),
        "SLQS_avg": round(sum(r["SLQS"] for r in valid if r["SLQS"] is not None) / n, 4),
        "overall_avg": round(sum(r["overall"] for r in valid) / n, 4)
    }


def build_summary(avg_a, avg_b):
    metric_map = {"SFCS": "SFCS_avg", "TCPS": "TCPS_avg", "SLQS": "SLQS_avg", "overall": "overall_avg"}

    winner_by_metric = {}
    delta = {}
    for m, key in metric_map.items():
        a = avg_a.get(key) or 0
        b = avg_b.get(key) or 0
        d = round(b - a, 4)
        delta[m] = d
        winner_by_metric[m] = "model_b" if d > 0 else ("model_a" if d < 0 else "tie")

    overall_winner = winner_by_metric["overall"]

    sub_metrics = ["SFCS", "TCPS", "SLQS"]
    if overall_winner == "model_b":
        worst_metric = max(sub_metrics, key=lambda m: delta[m])
        loser_gap = delta[worst_metric]
    elif overall_winner == "model_a":
        worst_metric = min(sub_metrics, key=lambda m: delta[m])
        loser_gap = -delta[worst_metric]
    else:
        worst_metric = sub_metrics[0]
        loser_gap = 0.0

    metric_descriptions = {
        "SFCS": "accurately including all provided facts without hallucination",
        "TCPS": "matching the requested tone and maintaining professionalism",
        "SLQS": "producing well-structured, fluent emails with proper Subject lines"
    }
    winner_label = "Model B (few-shot + role-playing)" if overall_winner == "model_b" else "Model A (zero-shot)"
    loser_label = "Model A (zero-shot)" if overall_winner == "model_b" else "Model B (few-shot + role-playing)"

    recommendation = (
        f"{winner_label} is recommended for production. "
        f"It outperformed {loser_label} on overall score by {abs(delta['overall']):.4f} points "
        f"(Model A: {avg_a['overall_avg']}, Model B: {avg_b['overall_avg']}). "
        f"The biggest failure mode of {loser_label} was in {worst_metric} "
        f"(gap: {loser_gap:.4f}), indicating it struggles most with "
        f"{metric_descriptions[worst_metric]}."
    )

    return {
        "overall_winner": overall_winner,
        "winner_by_metric": winner_by_metric,
        "score_delta_b_minus_a": delta,
        "recommendation": recommendation
    }


def write_csv(results_a, results_b):
    fieldnames = ["model", "intent", "tone", "SFCS", "TCPS", "SLQS", "overall"]
    with open("results/results.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for r in results_a:
            writer.writerow({
                "model": "model_a", "intent": r["intent"], "tone": r["tone"],
                "SFCS": r["SFCS"], "TCPS": r["TCPS"], "SLQS": r["SLQS"], "overall": r["overall"]
            })
        for r in results_b:
            writer.writerow({
                "model": "model_b", "intent": r["intent"], "tone": r["tone"],
                "SFCS": r["SFCS"], "TCPS": r["TCPS"], "SLQS": r["SLQS"], "overall": r["overall"]
            })


def run():
    with open("data/test_cases.json") as f:
        test_cases = json.load(f)

    print("Running Model A (zero-shot, base prompt)...")
    results_a = evaluate_model(model_a.generate_email, test_cases)
    avg_a = compute_avg(results_a)
    print(f"  Model A overall avg: {avg_a['overall_avg']}\n")

    print("Running Model B (few-shot + role-playing)...")
    results_b = evaluate_model(model_b.generate_email, test_cases)
    avg_b = compute_avg(results_b)
    print(f"  Model B overall avg: {avg_b['overall_avg']}\n")

    summary = build_summary(avg_a, avg_b)

    final_results = {
        "metric_definitions": METRIC_DEFINITIONS,
        "summary": summary,
        "model_a": {
            "strategy": "Zero-shot prompting using a structured base prompt template (prompts/base_prompt.txt).",
            "results": results_a,
            "averages": avg_a
        },
        "model_b": {
            "strategy": "Few-shot prompting with role-playing system prompt (prompts/system_prompt_b.txt) and two demonstration examples (prompts/few_shot_examples.json).",
            "results": results_b,
            "averages": avg_b
        }
    }

    os.makedirs("results", exist_ok=True)
    with open("results/results.json", "w") as f:
        json.dump(final_results, f, indent=4)

    write_csv(results_a, results_b)

    print("Evaluation complete.")
    print(f"  Winner: {summary['overall_winner']}")
    print(f"  {summary['recommendation']}")
    print("  Results saved to results/results.json and results/results.csv")


if __name__ == "__main__":
    run()
