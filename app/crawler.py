"""Polite, limited, same-site crawler. Facts only; scoring happens elsewhere."""
import time
from urllib.parse import urlparse

import httpx

from app.parser import parse_page

USER_AGENT = "SEOAuditBot/1.0 (student project)"


class CrawlError(Exception):
    """Raised when the start page cannot be fetched."""


def site_key(url: str) -> str:
    """Host without 'www.' so www.x.com and x.com count as the same site."""
    host = (urlparse(url).hostname or "").lower()
    return host[4:] if host.startswith("www.") else host


def normalize(url: str) -> str:
    """One spelling per page: 'https://x.com' and 'https://x.com/' are the same page."""
    parts = urlparse(url)
    return parts._replace(path=parts.path or "/").geturl()


def _status_of(client: httpx.Client, url: str) -> int:
    """HTTP status of a URL. HEAD first (cheap), GET if HEAD is refused. 0 = no response."""
    try:
        status = client.head(url).status_code
        if status >= 400:
            status = client.get(url).status_code
        return status
    except httpx.HTTPError:
        return 0


def crawl(start_url: str, max_pages: int = 20, max_link_checks: int = 60,
          delay: float = 0.0, client: httpx.Client | None = None) -> dict:
    own_client = client is None
    if own_client:
        client = httpx.Client(timeout=10, follow_redirects=True,
                              headers={"User-Agent": USER_AGENT})
    try:
        pages, statuses, link_pairs = [], {}, []
        start_url = normalize(start_url)
        queue, queued, crawled = [start_url], {start_url}, set()
        site = site_key(start_url)

        while queue and len(pages) < max_pages:
            url = queue.pop(0)
            try:
                resp = client.get(url)
            except httpx.HTTPError as exc:
                if not pages:
                    raise CrawlError(f"Could not reach {url}: {exc.__class__.__name__}")
                statuses[url] = 0
                continue
            statuses[url] = resp.status_code
            final = normalize(str(resp.url))
            if final in crawled:                       # redirect to a page we already have
                continue
            if not pages:                              # first page decides the site name
                site = site_key(str(resp.url))
            if delay:
                time.sleep(delay)
            if resp.status_code >= 400:
                if not pages:
                    raise CrawlError(f"Start page returned HTTP {resp.status_code}.")
                continue
            if "html" not in resp.headers.get("content-type", ""):
                continue
            crawled.add(final)
            page = parse_page(resp.text, final)
            pages.append(page)
            for link in map(normalize, page["links"]):
                if site_key(link) == site:
                    link_pairs.append((page["url"], link))
                    if link not in queued:
                        queued.add(link)
                        queue.append(link)

        # Check internal links we did not already fetch (capped, so a big site cannot run forever).
        to_check = []
        for _, link in link_pairs:
            if link not in statuses and link not in to_check:
                to_check.append(link)
        skipped = max(0, len(to_check) - max_link_checks)
        for link in to_check[:max_link_checks]:
            statuses[link] = _status_of(client, link)

        return {"pages": pages, "statuses": statuses, "link_pairs": link_pairs,
                "links_skipped": skipped, "site": site}
    finally:
        if own_client:
            client.close()
