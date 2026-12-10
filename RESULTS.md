# Results

## Website chosen: Plausible Analytics (https://plausible.io)
I chose it because it is a real product website with marketing pages and a clear structure. It serves
plain HTML, so a simple crawler sees the real content, and anyone can open the same pages and check my numbers.

## SEO report for plausible.io (15 pages crawled, the default limit)
Overall score: **71.8 / 100** (needs work)

| # | Metric | Result | Pass? |
|---|--------|--------|-------|
| 1 | Title and meta description (mandatory) | 0 of 15 pages pass both rules. All 15 titles are longer than 60 characters (62 to 100). 8 meta descriptions are longer than 160 characters. | FAIL |
| 2 | Broken internal links (mandatory) | 0 broken among 75 links checked (the check limit was reached, so links beyond it were not checked) | PASS |
| 3 | Exactly one H1 per page | 15 of 15 pages | PASS |
| 4 | Image alt-text coverage | 56 of 71 images have alt text (78.9%, the target is 90%) | FAIL |
| 5 | Structured data (JSON-LD) | 15 of 15 pages. Types include Organization, WebSite, FAQPage, BlogPosting | PASS |

Score parts: title/meta 0 x 25%, broken links 100 x 25%, structured data 100 x 20%, H1 100 x 15%, alt text 78.9 x 15%.

Action list written by the LLM (Gemini) from the crawler's counts:
1. Fix title lengths across all 15 pages.
2. Update meta descriptions on the 8 pages with bad meta length.
3. Add alt text to the 15 images that have none (out of 71).

## Second site tested: crawler-test.com
I also audited https://crawler-test.com, a site built to test SEO crawlers, to see the broken-links metric fail.
Score **54.7 / 100**. The app found 1 broken internal link:
`https://crawler-test.com/robots_protocol/deepcrawl_ua_disallow/foo` returned HTTP 404 and was found on `https://crawler-test.com/`.
No page had JSON-LD (0 of 15), and the site has no images, so the alt-text metric passed with nothing to check.

## Notes
- The long titles on plausible.io may be a deliberate brand and keyword choice. The report applies the 30-60 character rule from the brief as written.
- Only 15 pages were crawled, so the numbers describe those pages, not the whole site.
