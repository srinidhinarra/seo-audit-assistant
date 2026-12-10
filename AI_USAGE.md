# AI usage

## Tools used
- **Claude** (chat): planned the structure, wrote the first version of the code, the tests and the document drafts. I ran the app, read the results, and decided what to change.
- **Gemini** (`gemini-3.5-flash-lite`): used by the running app only, to write the action list from the crawler's facts.

## Cases where the AI was wrong
1. **LLM reported wrong numbers.** The action list said 8 pages had bad titles and 5 had bad meta descriptions, but my results table showed 15 bad titles. I noticed by comparing the list with the table on screen. The code had sent Gemini only the first 8 failing pages as examples, so it counted what it saw. I changed the code to send exact counts from the crawler, told the model to use only those counts, and added a test.
2. **Duplicate page.** The first crawl listed `https://plausible.io` and `https://plausible.io/` as two pages, so "15 pages" was really 14. I noticed it in the table of pages. The crawler treated the two spellings as different URLs. I added URL normalisation and a test for it.
3. **Validator bug.** The first version of the URL check let `http://127.0.0.1` through, because the error I raised was caught by my own `except ValueError`. My test for private addresses failed (3 of 22 tests), which showed it. I split the "is it an IP?" check from the "is it private?" check.
4. **Retired model name.** The AI hard-coded `gemini-2.5-flash`. The app silently fell back to the rule-based list, so I added the error note to the page and saw that Google had retired the model. The model name now comes from the `GEMINI_MODEL` setting.

## One part I wrote or checked without AI
I checked the title length rule by hand. I opened 3 pages of plausible.io, copied the title text from the page source, and counted the characters with an online counter: /simple-web-analytics gave 79 (app: 79), /lightweight-web-analytics gave 79 (app: 79), /privacy-focused-web-analytics gave 100 (app: 100). They matched, so the length measurement can be trusted. I did this by hand because the whole report depends on that rule, and I did not want to trust the tool being tested.

## With one more day
Check links in parallel so audits are faster, read robots.txt, support JavaScript-built sites with a headless browser, re-check redirects against private addresses, and test the score weights against real ranking data.
