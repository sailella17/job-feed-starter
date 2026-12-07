from fastapi.testclient import TestClient
from app import app
from jobfeed.feed import load, search, fresher_feed

JOBS = load()

def test_search_city_alias_and_case():
    assert search(JOBS, city="bangalore") == search(JOBS, city="Bengaluru")
    assert all(j["city"] == "Pune" for j in search(JOBS, city="PUNE"))

def test_search_role_and_newest_first():
    res = search(JOBS, role_contains="ANALYST")
    assert res and all("analyst" in j["title"].lower() for j in res)
    dates = [j["posted_on"] for j in res]
    assert dates == sorted(dates, reverse=True)

def test_search_fresher_only_flag():
    assert len(search(JOBS)) == len(fresher_feed(JOBS))
    assert len(search(JOBS, fresher_only=False)) > len(search(JOBS))

def test_api_jobs():
    r = TestClient(app).get("/jobs", params={"city": "Pune", "q": "analyst"})
    assert r.status_code == 200
    assert r.json() == search(JOBS, city="Pune", role_contains="analyst")

def test_api_paging_and_cache():
    c = TestClient(app)
    full = c.get("/jobs").json()
    assert c.get("/jobs", params={"limit": 5}).json() == full[:5]
    assert c.get("/jobs", params={"limit": 5, "offset": 5}).json() == full[5:10]
    # same search with different spelling/case hits the same cached answer and matches search()
    assert c.get("/jobs", params={"city": " PUNE ", "q": "Analyst"}).json() == search(JOBS, city="Pune", role_contains="analyst")
    assert c.get("/jobs", params={"limit": 0}).status_code == 422


# --- City matching: any case/spaces, aliases, and close typos (60%+ similar) ---------------------------
import pytest
from jobfeed.feed import resolve_city

CITY_CASES = {
    "Bengaluru": ["Bengaluru", "bengaluru", "BENGALURU", " bengaluru ", "bangalore", "Bangalore", "BANGALORE",
                  "banglore", "bengluru", "bnglore"],
    "New Delhi": ["New Delhi", "new delhi", "NEW DELHI", "delhi", "Delhi", "DELHI", "newdelhi", "new dehli", "dehli"],
    "Gurugram": ["Gurugram", "gurugram", "gurgaon", "GURGAON", "gurgoan", "gurugrm"],
    "Mumbai": ["Mumbai", "mumbai", "navi mumbai", "Navi Mumbai", "mumbay"],
    "Pune": ["Pune", "pune", "PUNE", "Pune "],
    "Hyderabad": ["Hyderabad", "hyderabad", "hyderbad", "Hydrabad"],
    "Remote": ["Remote", "REMOTE", "remot"],
}

@pytest.mark.parametrize("want,typed", [(w, t) for w, ts in CITY_CASES.items() for t in ts])
def test_city_any_spelling_gives_same_jobs(want, typed):
    assert resolve_city(typed, JOBS) == want
    assert search(JOBS, city=typed) == search(JOBS, city=want)
    assert search(JOBS, city=typed) and all(j["city"] == want for j in search(JOBS, city=typed))

@pytest.mark.parametrize("typed", ["chennai", "kolkata", "xyz", "pun", "mumbai pune", "noida"])
def test_city_unknown_or_unclear_matches_nothing(typed):
    assert search(JOBS, city=typed) == []

def test_api_city_typo_and_case():
    c = TestClient(app)
    want = c.get("/jobs", params={"city": "Bengaluru"}).json()
    assert want
    for typed in ["bangalore", "BANGLORE", " bengaluru ", "bengluru"]:
        assert c.get("/jobs", params={"city": typed}).json() == want
    assert c.get("/jobs", params={"city": "dehli", "q": "ANALYST"}).json() == search(JOBS, city="New Delhi", role_contains="analyst")
