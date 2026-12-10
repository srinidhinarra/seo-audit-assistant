from app import metrics, scoring
from app.parser import parse_page

GOOD = """<html><head><title>A perfectly sized product page title here</title>
<meta name="description" content="This description is long enough to pass the seventy character minimum rule for sure.">
<script type="application/ld+json">{"@context":"https://schema.org","@graph":[{"@type":"Organization"},{"@type":["Product","Thing"]}]}</script>
</head><body><h1>Hello</h1><img src="a.png" alt="logo"><img src="b.png" alt=""></body></html>"""


def test_parser_reads_good_page():
    p = parse_page(GOOD, "https://example.com/")
    assert p["h1_count"] == 1 and p["images_total"] == 2 and p["images_without_alt"] == 0
    assert p["schema_types"] == ["Organization", "Product", "Thing"]


def test_edge_case_empty_page_and_bad_json_ld():
    html = '<html><body><script type="application/ld+json">{broken</script><img src="x.png"></body></html>'
    p = parse_page(html, "https://example.com/x")
    assert p["title"] is None and p["meta_description"] is None
    assert p["schema_types"] == [] and p["images_without_alt"] == 1
    row = metrics.title_meta([p])["pages"][0]
    assert row["title_ok"] is False and row["meta_ok"] is False


def test_title_length_boundaries():
    def page(t):
        return {"url": "u", "title": t, "meta_description": "m" * 70}
    assert metrics.title_meta([page("a" * 30)])["pages"][0]["title_ok"] is True
    assert metrics.title_meta([page("a" * 29)])["pages"][0]["title_ok"] is False
    assert metrics.title_meta([page("a" * 60)])["pages"][0]["title_ok"] is True
    assert metrics.title_meta([page("a" * 61)])["pages"][0]["title_ok"] is False


def test_broken_links_reports_page_found_on():
    crawl = {"statuses": {"https://e.com/ok": 200, "https://e.com/gone": 404, "https://e.com/err": 500},
             "link_pairs": [("https://e.com/", "https://e.com/ok"), ("https://e.com/", "https://e.com/gone"),
                            ("https://e.com/about", "https://e.com/err")], "links_skipped": 0}
    result = metrics.broken_links(crawl)
    assert result["broken_count"] == 2 and result["passed"] is False
    assert {b["found_on"] for b in result["broken"]} == {"https://e.com/", "https://e.com/about"}


def test_score_is_100_when_everything_passes_and_lower_otherwise():
    p = parse_page(GOOD, "https://example.com/")
    crawl = {"pages": [p], "statuses": {}, "link_pairs": [], "links_skipped": 0}
    assert scoring.overall(metrics.compute_all(crawl))["overall"] == 100.0
    bad = dict(p, title=None, h1_count=0)
    crawl["pages"] = [bad]
    assert scoring.overall(metrics.compute_all(crawl))["overall"] < 100
