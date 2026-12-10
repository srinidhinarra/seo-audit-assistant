"""The five SEO metrics. Pure functions: crawl data in, numbers out. No LLM involved."""

TITLE_MIN, TITLE_MAX = 30, 60
META_MIN, META_MAX = 70, 160
GOOD_RATE = 0.90        # share of pages / images that must pass for "good"
SCHEMA_RATE = 0.50      # at least half of pages should carry structured data


def _rate(passed: int, total: int) -> float:
    return round(passed / total, 4) if total else 0.0


def title_meta(pages: list) -> dict:
    rows, ok = [], 0
    for p in pages:
        t, m = p["title"], p["meta_description"]
        t_len, m_len = len(t) if t else 0, len(m) if m else 0
        t_ok = bool(t) and TITLE_MIN <= t_len <= TITLE_MAX
        m_ok = bool(m) and META_MIN <= m_len <= META_MAX
        ok += t_ok and m_ok
        rows.append({"url": p["url"], "title": t, "title_length": t_len, "title_ok": t_ok,
                     "meta_description": m, "meta_length": m_len, "meta_ok": m_ok})
    return {"name": "Title and meta description", "mandatory": True,
            "pages_passing": ok, "pages_total": len(pages),
            "pass_rate": _rate(ok, len(pages)),
            "passed": bool(pages) and ok == len(pages), "pages": rows}


def broken_links(crawl: dict) -> dict:
    statuses, broken, seen = crawl["statuses"], [], set()
    for found_on, target in crawl["link_pairs"]:
        status = statuses.get(target)
        if status is None or (found_on, target) in seen:
            continue                        # never checked (over the cap) or duplicate
        if status == 0 or status >= 400:
            seen.add((found_on, target))
            broken.append({"link": target, "status": status or "no response",
                           "found_on": found_on})
    checked = len({t for _, t in crawl["link_pairs"] if t in statuses})
    return {"name": "Broken internal links", "mandatory": True,
            "links_checked": checked, "links_not_checked": crawl["links_skipped"],
            "broken_count": len(broken), "passed": len(broken) == 0, "broken": broken}


def h1_check(pages: list) -> dict:
    ok = sum(1 for p in pages if p["h1_count"] == 1)
    bad = [{"url": p["url"], "h1_count": p["h1_count"]} for p in pages if p["h1_count"] != 1]
    rate = _rate(ok, len(pages))
    return {"name": "Exactly one H1 per page", "mandatory": False,
            "pages_passing": ok, "pages_total": len(pages), "pass_rate": rate,
            "passed": bool(pages) and rate >= GOOD_RATE, "failing_pages": bad}


def image_alt(pages: list) -> dict:
    total = sum(p["images_total"] for p in pages)
    missing = sum(p["images_without_alt"] for p in pages)
    rate = _rate(total - missing, total) if total else 1.0     # no images = nothing to fix
    worst = [{"url": p["url"], "images_without_alt": p["images_without_alt"]}
             for p in pages if p["images_without_alt"]]
    return {"name": "Image alt-text coverage", "mandatory": False,
            "images_total": total, "images_without_alt": missing, "pass_rate": rate,
            "passed": rate >= GOOD_RATE, "failing_pages": worst}


def structured_data(pages: list) -> dict:
    with_schema = [p for p in pages if p["schema_types"]]
    rate = _rate(len(with_schema), len(pages))
    types = sorted({t for p in with_schema for t in p["schema_types"]})
    return {"name": "Structured data (JSON-LD)", "mandatory": False,
            "pages_with_schema": len(with_schema), "pages_total": len(pages),
            "pass_rate": rate, "schema_types_found": types,
            "passed": bool(pages) and rate >= SCHEMA_RATE}


def compute_all(crawl: dict) -> dict:
    pages = crawl["pages"]
    return {"title_meta": title_meta(pages), "broken_links": broken_links(crawl),
            "h1": h1_check(pages), "image_alt": image_alt(pages),
            "structured_data": structured_data(pages)}
