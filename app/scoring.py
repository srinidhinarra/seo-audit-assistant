"""Overall score 0-100, computed from metric results with fixed, documented weights."""

WEIGHTS = {"title_meta": 25, "broken_links": 25, "structured_data": 20,
           "h1": 15, "image_alt": 15}          # sums to 100


def metric_score(key: str, m: dict) -> float:
    """0-100 for one metric."""
    if key == "broken_links":
        checked = m["links_checked"]
        return 100.0 if checked == 0 else round(100 * (1 - m["broken_count"] / checked), 1)
    return round(100 * m["pass_rate"], 1)


def overall(metrics: dict) -> dict:
    parts = {k: metric_score(k, metrics[k]) for k in WEIGHTS}
    total = round(sum(parts[k] * w for k, w in WEIGHTS.items()) / 100, 1)
    grade = "good" if total >= 80 else "needs work" if total >= 50 else "poor"
    return {"overall": total, "grade": grade, "weights": WEIGHTS, "metric_scores": parts}
