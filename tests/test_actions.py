import pytest

from app import actions

METRICS = {
    "broken_links": {"passed": True, "broken": [], "broken_count": 0},
    "title_meta": {"passed": False, "pages_total": 3, "pages_passing": 1, "pages": []},
    "structured_data": {"passed": True, "schema_types_found": [], "pages_with_schema": 3, "pages_total": 3},
    "h1": {"passed": True, "failing_pages": []},
    "image_alt": {"passed": True, "images_without_alt": 0, "images_total": 0},
}
SCORE = {"overall": 60}


def test_llm_is_retried_after_a_temporary_failure(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "x")
    monkeypatch.setattr(actions.time, "sleep", lambda s: None)
    calls = []

    def flaky(facts):
        calls.append(1)
        if len(calls) < 3:
            raise RuntimeError("503 UNAVAILABLE")
        return ["Do the thing"]
    monkeypatch.setattr(actions, "_ask_gemini", flaky)
    result = actions.build_actions(METRICS, SCORE)
    assert result == {"source": "llm", "items": ["Do the thing"]} and len(calls) == 3


def test_falls_back_to_rules_when_llm_keeps_failing(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "x")
    monkeypatch.setattr(actions.time, "sleep", lambda s: None)
    monkeypatch.setattr(actions, "_ask_gemini", lambda f: (_ for _ in ()).throw(RuntimeError("503")))
    result = actions.build_actions(METRICS, SCORE)
    assert result["source"] == "rule-based fallback" and result["items"]


def test_llm_facts_contain_exact_totals_not_just_samples():
    import json
    rows = [{"url": f"u{i}", "title_ok": False, "meta_ok": i % 2 == 0} for i in range(15)]
    m = dict(METRICS, title_meta={"pages_total": 15, "pages": rows},
             image_alt={"images_total": 71, "images_without_alt": 15})
    facts = json.loads(actions._summary_for_llm(m, SCORE))
    assert facts["pages_with_bad_title_length"] == 15      # all 15, not the 5 shown as examples
    assert facts["pages_with_bad_meta_length"] == 7
    assert len(facts["example_pages_failing_title_or_meta"]) == 5
