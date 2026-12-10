# AI usage

## Tools used
- Claude: planned the structure, wrote the first version of the code, tests and docs.
- Gemini: runtime only, to write the action list.

## Cases where the AI was wrong
1. **Validator bug.** The first version of `validate_url` wrapped the private-IP check in
   `try/except ValueError`, but my own `InvalidURLError` is a subclass of `ValueError`, so it was
   swallowed and `http://127.0.0.1` was accepted. I noticed because my test for private addresses failed
   (3 of 22 tests). Fix: check "is this an IP?" separately from "is it private?".
2. **TODO (write your own, honestly):** e.g. a wrong Gemini model name, a crawl that never ended, a metric
   that gave a wrong number on the real site. Describe what the AI said, how you noticed, what you changed.

## One part I wrote or checked without AI
**TODO:** pick one part (for example the title/meta length rule, or comparing the app's numbers with a
manual check of 3 pages in the browser) and say why.

## With one more day
JavaScript rendering, robots.txt support, re-validating redirects against private IPs, and checking the
score weights against real ranking data.
