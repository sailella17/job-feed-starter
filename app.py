"""HTTP API: GET /jobs?city=Pune&q=analyst  ->  JSON list, newest first.
Optional paging for big data: &limit=20&offset=40 (default: all results).
Run locally: uvicorn app:app --reload
"""
from functools import lru_cache
from fastapi import FastAPI, Query
from jobfeed.feed import load, normalize_city, search

app = FastAPI(title="Fresher Job Feed")
JOBS = load()  # loaded once at startup


@lru_cache(maxsize=256)
def cached_search(city, q, fresher_only):
    """The data never changes while the server runs, so each distinct search is worked out once.
    Key is cleaned first, so "pune", "PUNE " and "Pune" share one cache entry."""
    return search(JOBS, city=city, role_contains=q, fresher_only=fresher_only)


@app.get("/jobs")
def get_jobs(
    city: str | None = None,
    q: str | None = None,
    fresher_only: bool = True,
    limit: int | None = Query(None, ge=1, le=1000),
    offset: int = Query(0, ge=0),
):
    key_city = normalize_city(city) if city and city.strip() else None
    key_q = q.strip().lower() if q and q.strip() else None
    res = cached_search(key_city, key_q, fresher_only)
    return res[offset:offset + limit] if limit else res[offset:]
