"""Prioritised action list. The LLM only WRITES advice from facts; it never produces numbers."""
import json
import os
import time


def rule_based_actions(metrics: dict) -> list:
    items = []
    bl = metrics["broken_links"]
    if not bl["passed"]:
        items.append(f"Fix or redirect {bl['broken_count']} broken internal link(s); start with "
                     f"'{bl['broken'][0]['link']}' found on {bl['broken'][0]['found_on']}.")
    tm = metrics["title_meta"]
    if not tm["passed"]:
        bad = tm["pages_total"] - tm["pages_passing"]
        items.append(f"Rewrite titles (30-60 chars) and meta descriptions (70-160 chars) on "
                     f"{bad} page(s) that fail the length rules.")
    sd = metrics["structured_data"]
    if not sd["passed"]:
        items.append("Add JSON-LD structured data (Organization, Product, FAQ) so search and "
                     "AI engines can understand and cite your pages.")
    h1 = metrics["h1"]
    if not h1["passed"]:
        items.append(f"Give each page exactly one H1; {len(h1['failing_pages'])} page(s) have none or several.")
    alt = metrics["image_alt"]
    if not alt["passed"]:
        items.append(f"Add alt text to {alt['images_without_alt']} image(s) that have no alt attribute.")
    return items or ["All five checks pass. Re-run the audit after each site release."]


def _summary_for_llm(metrics: dict, score: dict) -> str:
    """Only crawler facts go to the LLM. Exact counts are included so it never has to count."""
    rows = metrics["title_meta"]["pages"]
    return json.dumps({
        "overall_score": score["overall"],
        "pages_total": metrics["title_meta"]["pages_total"],
        "pages_with_bad_title_length": sum(1 for r in rows if not r["title_ok"]),
        "pages_with_bad_meta_length": sum(1 for r in rows if not r["meta_ok"]),
        "example_pages_failing_title_or_meta": [r for r in rows
                                                if not (r["title_ok"] and r["meta_ok"])][:5],
        "broken_links_count": metrics["broken_links"]["broken_count"],
        "broken_link_examples": metrics["broken_links"]["broken"][:5],
        "pages_without_exactly_one_h1": len(metrics["h1"]["failing_pages"]),
        "images_without_alt": metrics["image_alt"]["images_without_alt"],
        "images_total": metrics["image_alt"]["images_total"],
        "pages_with_structured_data": metrics["structured_data"]["pages_with_schema"],
        "schema_types_found": metrics["structured_data"]["schema_types_found"],
    }, ensure_ascii=False)


def _ask_gemini(facts: str) -> list:
    from google import genai            # lazy import: no API key needed just to import the app
    from google.genai import types
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"],
                          http_options=types.HttpOptions(timeout=20000))
    prompt = ("You are an SEO consultant. Using ONLY the facts below, write 3 to 5 actions a "
              "marketer can do this week, most important first. Do not invent numbers or "
              "pages. Lists named *_examples are only samples: for any total, use the *_count / pages_* fields exactly. Reply with a JSON array of short strings, nothing else.\n\n" + facts)
    resp = client.models.generate_content(
        model=os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite"), contents=prompt,
        config=types.GenerateContentConfig(response_mime_type="application/json"))
    items = json.loads(resp.text)
    if not isinstance(items, list) or not all(isinstance(i, str) for i in items):
        raise ValueError("LLM did not return a list of strings")
    return items[:5]


def build_actions(metrics: dict, score: dict, use_llm: bool = True, attempts: int = 3) -> dict:
    if not (use_llm and os.getenv("GEMINI_API_KEY")):
        return {"source": "rule-based fallback", "note": "No GEMINI_API_KEY set.",
                "items": rule_based_actions(metrics)}
    facts = _summary_for_llm(metrics, score)
    last_error = None
    for attempt in range(attempts):          # Gemini often returns 503 for a few seconds: retry
        try:
            return {"source": "llm", "items": _ask_gemini(facts)}
        except Exception as exc:
            last_error = exc
            if attempt < attempts - 1:
                time.sleep(2 * (attempt + 1))
    return {"source": "rule-based fallback",
            "note": f"LLM unavailable after {attempts} tries: {last_error.__class__.__name__}: {str(last_error)[:200]}",
            "items": rule_based_actions(metrics)}
