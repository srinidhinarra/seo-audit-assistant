# SEO Audit Assistant

Enter a website URL. The app crawls up to N pages of that site, measures five SEO metrics,
computes an overall score (0-100) and produces a short prioritised action list.

**Metric values and the score come only from the crawler code. The LLM (Gemini) only writes the
action list, and a rule-based fallback is used if it is unavailable.**

## Setup (Windows PowerShell)
```
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env      # then put your GEMINI_API_KEY in .env (optional)
```

## Run the app
```
python -m uvicorn app.main:app --reload
```
Open http://127.0.0.1:8000 , enter a URL, click Audit. API docs: http://127.0.0.1:8000/docs

## Run the tests
```
python -m pytest
```

## API
`POST /audit` with `{"url": "https://example.com", "max_pages": 15}` returns JSON:
`url`, `pages_crawled`, `score`, `metrics` (5 metrics), `actions`.
Errors: `400` invalid or private URL, `422` malformed request, `502` site could not be fetched.

## Architecture
```
app/validation.py  URL checks, blocks localhost / private IPs (SSRF protection)
app/crawler.py     same-site BFS crawl, page limit, delay, internal link status checks
app/parser.py      one HTML page -> plain facts (title, meta, H1, images, JSON-LD, links)
app/metrics.py     the five metrics (pure functions)
app/scoring.py     weighted overall score
app/actions.py     LLM action list + rule-based fallback
app/main.py        FastAPI: /, /health, /audit
static/index.html  simple web page
```

## The five metrics
| # | Metric | Pass rule |
|---|--------|-----------|
| 1 | Title and meta description (mandatory) | title 30-60 chars, meta 70-160 chars |
| 2 | Broken internal links (mandatory) | zero links returning 4xx/5xx |
| 3 | Exactly one H1 per page | at least 90% of pages |
| 4 | Image alt-text coverage | at least 90% of images have an alt attribute |
| 5 | Structured data (JSON-LD, an AI-search signal) | at least 50% of pages have valid JSON-LD with a type |

Score weights: title/meta 25, broken links 25, structured data 20, H1 15, alt text 15.

## Known limits
Static HTML only (no JavaScript rendering), robots.txt is not parsed, redirects are not
re-validated against private IPs. See DECISIONS.md.
