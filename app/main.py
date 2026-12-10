from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel, Field

from app import actions, crawler, metrics, scoring
from app.validation import InvalidURLError, validate_url

load_dotenv()
app = FastAPI(title="SEO Audit Assistant")
STATIC = Path(__file__).resolve().parent.parent / "static"


class AuditRequest(BaseModel):
    url: str
    max_pages: int = Field(default=15, ge=1, le=50)


def _error(status: int, message: str) -> JSONResponse:
    return JSONResponse(status_code=status, content={"error": message})


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/")
def home():
    return FileResponse(STATIC / "index.html")


@app.post("/audit")
def audit(req: AuditRequest):
    try:
        url = validate_url(req.url)
    except InvalidURLError as exc:
        return _error(400, str(exc))
    try:
        data = crawler.crawl(url, max_pages=req.max_pages, delay=0.2)
    except crawler.CrawlError as exc:
        return _error(502, str(exc))
    result = metrics.compute_all(data)
    score = scoring.overall(result)
    return {"url": url, "pages_crawled": len(data["pages"]), "score": score,
            "metrics": result, "actions": actions.build_actions(result, score)}
