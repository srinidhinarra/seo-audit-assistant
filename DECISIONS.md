# Decisions

## Assumptions
- **Crawl size:** the brief gives no limit, so the default is 15 pages (maximum 50) with a 0.2 s delay between requests. This keeps an audit to about a minute and polite to the site.
- **Internal link:** same host, ignoring a leading `www.`. Sub-domains count as external. `#fragments` are removed, and `site.com` and `site.com/` are treated as the same page.
- **Static HTML only:** no JavaScript rendering. Sites that build their pages in the browser will be under-reported.
- **Alt text:** a missing `alt` attribute fails. `alt=""` is accepted as a decorative image.
- **No images:** a site with no images passes the alt-text metric, because there is nothing to fix. This can hide the fact that a site has no images.
- **Structured data:** a page passes if it has valid JSON-LD with at least one `@type`. Invalid JSON-LD counts as none.
- **Link checks:** HEAD first, GET if HEAD fails. At most 60 links that were not crawled are checked per audit, and the page shows how many were not checked.
- **Security:** localhost and private IP addresses are rejected, because the app fetches URLs typed by users.
- **robots.txt:** not read. The tool should only be used on sites the user is allowed to crawl.

## Unclear in the brief, and how I resolved it
- "Top 5 metrics" does not say how to combine them into one score. I used a weighted average with fixed weights in `scoring.py` (title/meta 25, broken links 25, structured data 20, H1 15, alt text 15).
- "Per page" for title and meta, but no page count: solved with the crawl limit above.
- A missing title or description is treated as length 0 and fails.
- It does not say whether a broken link counts once per page or once per link. I report each (page, link) pair.
- It says numbers must come from the crawler, but the LLM needs facts to write advice. I send the LLM exact counts computed by the crawler and tell it not to count.

## Three choices I would revisit
1. The score weights are my judgement, not based on data.
2. No robots.txt handling and no JavaScript rendering.
3. The thresholds (90% for H1 and alt text, 50% for structured data) and the cap on link checks.
