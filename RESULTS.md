# Results

## Website chosen: Plausible Analytics (https://plausible.io)
I chose it because it is a real product website with marketing pages, plain server-rendered
HTML (so a simple crawler sees the real content) and a clear structure. Anyone can open the
pages and check my numbers by hand.

## SEO report (crawl of 15 pages, limit 15)
Overall score: **71.8 / 100** (needs work)

| # | Metric | Result | Pass? |
|---|--------|--------|-------|
| 1 | Title and meta description | 0 of 15 pages pass both rules. All 15 titles are over 60 characters (62 to 100). 8 meta descriptions are over 160 characters. | FAIL |
| 2 | Broken internal links | 75 links checked, 0 broken | PASS |
| 3 | Exactly one H1 per page | 15 of 15 pages | PASS |
| 4 | Image alt-text coverage | 56 of 71 images have alt (78.9%, needs 90%) | FAIL |
| 5 | Structured data (JSON-LD) | 15 of 15 pages, types: Organization, WebSite, FAQPage, BlogPosting and others | PASS |

Score parts: title/meta 0 x 25%, broken links 100 x 25%, structured data 100 x 20%,
H1 100 x 15%, alt text 78.9 x 15%.

## Action list written by the LLM (Gemini)
1. Fix title lengths across all 15 pages.
2. Update meta descriptions across the 8 pages with bad meta length.
3. Add alt text to the 15 images that have none (out of 71).

## Notes
- The long titles may be a deliberate brand and keyword choice by the site. The report applies
  the 30-60 character rule from the brief as written.
- Only 15 pages were crawled, so the numbers describe those pages, not the whole site.