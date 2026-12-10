"""Turns one HTML page into the plain facts the metrics need. No scoring here."""
import json
import re
from urllib.parse import urldefrag, urljoin

from bs4 import BeautifulSoup


def _collect_types(node, found: set):
    if isinstance(node, list):
        for item in node:
            _collect_types(item, found)
    elif isinstance(node, dict):
        t = node.get("@type")
        if isinstance(t, str):
            found.add(t)
        elif isinstance(t, list):
            found.update(x for x in t if isinstance(x, str))
        for value in node.values():
            if isinstance(value, (list, dict)):
                _collect_types(value, found)


def parse_page(html: str, page_url: str) -> dict:
    soup = BeautifulSoup(html, "lxml")

    title = soup.title.get_text(strip=True) if soup.title else None
    meta = soup.find("meta", attrs={"name": re.compile(r"^description$", re.I)})
    description = (meta.get("content") or "").strip() if meta else None

    images = soup.find_all("img")
    # alt="" is allowed (decorative image). A MISSING alt attribute is the failure.
    images_without_alt = sum(1 for img in images if img.get("alt") is None)

    types: set = set()
    for tag in soup.find_all("script", attrs={"type": "application/ld+json"}):
        try:
            _collect_types(json.loads(tag.string or ""), types)
        except (ValueError, TypeError):
            continue                      # invalid JSON-LD is ignored, counts as none

    links = []
    for a in soup.find_all("a", href=True):
        absolute = urldefrag(urljoin(page_url, a["href"].strip()))[0]
        if absolute.startswith(("http://", "https://")):
            links.append(absolute)

    return {
        "url": page_url,
        "title": title or None,
        "meta_description": description or None,
        "h1_count": len(soup.find_all("h1")),
        "images_total": len(images),
        "images_without_alt": images_without_alt,
        "schema_types": sorted(types),
        "links": links,
    }
