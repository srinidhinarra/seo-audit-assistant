# Makes a sequence of small commits so the history shows how the project was built.
git add .gitignore .env.example pytest.ini requirements.txt app/__init__.py tests/__init__.py app/main.py tests/test_health.py
git commit -m "Scaffold FastAPI app with health endpoint and test"
git add app/validation.py tests/test_validation.py
git commit -m "Add URL validation with private-address (SSRF) blocking and tests"
git add app/parser.py
git commit -m "Add HTML parser for title, meta, H1, images, JSON-LD and links"
git add app/crawler.py
git commit -m "Add same-site crawler with page limit and internal link status checks"
git add app/metrics.py app/scoring.py tests/test_parser_metrics.py
git commit -m "Add five SEO metrics, weighted score and tests"
git add app/actions.py
git commit -m "Add LLM action list with rule-based fallback"
git add app/main.py static tests/test_crawler_api.py
git commit -m "Add /audit endpoint, web page and API/crawler tests"
git add README.md DECISIONS.md RESULTS.md AI_USAGE.md
git commit -m "Add README, RESULTS, DECISIONS and AI_USAGE"
git add -A
git commit -m "Final touches" 2>$null
