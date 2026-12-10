import httpx
from fastapi.testclient import TestClient

from app import crawler
from app.main import app

PAGES = {
    "/": '<html><head><title>Home page of the example product site</title></head><body><h1>Hi</h1>'
         '<a href="/about">About</a><a href="/missing">Gone</a><a href="https://other.com/x">Ext</a>'
         '<a href="mailto:a@b.com">mail</a></body></html>',
    "/about": '<html><head><title>About</title></head><body><h1>About</h1><a href="/">Home</a></body></html>',
}


def handler(request: httpx.Request) -> httpx.Response:
    body = PAGES.get(request.url.path)
    if body is None:
        return httpx.Response(404, text="nope")
    return httpx.Response(200, text=body, headers={"content-type": "text/html"})


def make_client():
    return httpx.Client(transport=httpx.MockTransport(handler), follow_redirects=True)


def test_crawler_follows_internal_links_only_and_finds_broken_link():
    data = crawler.crawl("https://example.com/", client=make_client())
    assert {p["url"] for p in data["pages"]} == {"https://example.com/", "https://example.com/about"}
    assert data["statuses"]["https://example.com/missing"] == 404
    assert "https://other.com/x" not in data["statuses"]


def test_edge_case_root_with_and_without_slash_is_one_page():
    data = crawler.crawl("https://example.com", client=make_client())     # no trailing slash
    urls = [p["url"] for p in data["pages"]]
    assert len(urls) == len(set(urls)) == 2


def test_crawler_respects_page_limit():
    data = crawler.crawl("https://example.com/", max_pages=1, client=make_client())
    assert len(data["pages"]) == 1


def test_crawler_raises_when_start_page_is_404():
    import pytest
    with pytest.raises(crawler.CrawlError):
        crawler.crawl("https://example.com/missing", client=make_client())


client = TestClient(app)


def test_api_rejects_private_url_with_400():
    r = client.post("/audit", json={"url": "http://localhost:8000"})
    assert r.status_code == 400 and "error" in r.json()


def test_api_rejects_missing_url_with_422():
    assert client.post("/audit", json={}).status_code == 422


def test_api_valid_audit_returns_structured_json(monkeypatch):
    monkeypatch.setattr("app.main.validate_url", lambda u: u)
    real = crawler.crawl
    monkeypatch.setattr("app.main.crawler.crawl",
                        lambda url, **kw: real(url, client=make_client(), **{k: v for k, v in kw.items() if k != "delay"}))
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    r = client.post("/audit", json={"url": "https://example.com/"})
    body = r.json()
    assert r.status_code == 200
    assert set(body["metrics"]) == {"title_meta", "broken_links", "h1", "image_alt", "structured_data"}
    assert body["metrics"]["broken_links"]["broken_count"] == 1
    assert 0 <= body["score"]["overall"] <= 100
    assert body["actions"]["source"] == "rule-based fallback"
