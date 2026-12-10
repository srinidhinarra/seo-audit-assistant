# Decisions

## Assumptions
- **Crawl size:** the brief gives no limit, so default is 15 pages (max 50), 0.2 s delay between requests. Keeps the audit fast and polite.
- **Internal link:** same host, ignoring a leading `www.`. Sub-domains and `#fragments` are treated as external / ignored.
- **Static HTML only:** no JavaScript rendering. Sites that build pages in the browser would be under-reported.
- **Alt text:** a missing `alt` attribute fails; `alt=""` is accepted as a decorative image.
- **Structured data:** a page passes if it has valid JSON-LD with at least one `@type`.
- **Link checking:** HEAD first, GET if HEAD fails; capped at 60 non-crawled links per audit. The report shows how many were not checked.
- **SSRF:** localhost and private IPs are rejected because the app fetches user-supplied URLs.

## Unclear in the brief and how I resolved it
- "Top 5 metrics" does not say how to combine them into one score -> weighted average, weights fixed in `scoring.py`.
- "Per page" for title/meta, but no page count -> crawl limit above.
- A page with a missing title: treated as length 0 and failing.
- Whether broken links count once per page or once per link: reported once per (page, link) pair.

## Three choices I would revisit
1. Score weights (25/25/20/15/15) are my judgement, not data-backed.
2. No robots.txt handling and no JavaScript rendering.
3. The 90% / 50% thresholds for H1, alt text and structured data.
