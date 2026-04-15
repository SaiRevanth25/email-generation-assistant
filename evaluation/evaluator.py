from evaluation.metrics import (
    semantic_fact_score,
    tone_professionalism_score,
    structure_linguistic_score
)


def evaluate_model(model_fn, test_cases):
    results = []
    total = len(test_cases)

    for i, case in enumerate(test_cases, 1):
        print(f"  [{i}/{total}] {case['intent']}")
        reference = case.get("reference")

        try:
            email = model_fn(case["intent"], case["facts"], case["tone"])
        except Exception as e:
            print(f"    ERROR generating email: {e}")
            results.append({
                "intent": case["intent"],
                "tone": case["tone"],
                "reference_email": reference or "",
                "generated_email": None,
                "SFCS": None,
                "TCPS": None,
                "SLQS": None,
                "overall": None,
                "error": str(e)
            })
            continue

        try:
            sfcs = round(semantic_fact_score(email, case["facts"], reference), 4)
        except Exception as e:
            print(f"    ERROR computing SFCS: {e}")
            sfcs = None

        try:
            tcps = round(tone_professionalism_score(email, case["tone"], reference), 4)
        except Exception as e:
            print(f"    ERROR computing TCPS: {e}")
            tcps = None

        try:
            slqs = round(structure_linguistic_score(email, reference), 4)
        except Exception as e:
            print(f"    ERROR computing SLQS: {e}")
            slqs = None

        valid_scores = [s for s in [sfcs, tcps, slqs] if s is not None]
        overall = round(sum(valid_scores) / len(valid_scores), 4) if valid_scores else None

        results.append({
            "intent": case["intent"],
            "tone": case["tone"],
            "reference_email": reference or "",
            "generated_email": email,
            "SFCS": sfcs,
            "TCPS": tcps,
            "SLQS": slqs,
            "overall": overall
        })

    return results
