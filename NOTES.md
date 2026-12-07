# NOTES
- Broke: `min_years` took the last number ("0-2 yrs" -> 2), `normalize_city` aliases and `dedupe` were case-sensitive; `pytest -q` couldn't import `jobfeed`.
- Fixed: smallest number wins; lowercase alias lookup; dedupe key = lowercased company + title + clean city; empty root `conftest.py` (tests untouched).
- Found: `fresher_feed` deduped before filtering, so a senior copy hid the fresher one (12 jobs lost, 164 -> 176): now filters first.
- Backend: `search()` + FastAPI `GET /jobs?city=&q=` (newest first); city accepts any case, aliases and close typos (60% match, e.g. "banglore").
- Big data: API caches repeated searches and has optional `limit`/`offset`; city name cleaned once per request, not per job.
- Frontend: `index.html`, one mobile-first page: search (multi-word, typos), filter panel (city + experience, from the data), sort, job page.
- Page speed: work done once on load, 30 cards at a time, 150 ms typing pause; 100k jobs search in ~70 ms (was 4.6 s).
- Unsure: dedupe uses company + title + city as specified; URLs can't help (every post has its own), and 28 of 72 groups mix fresher and senior copies.
- Threw away: counting a different experience as a separate post (176 -> 200 jobs); kept the specified rule so expected results stay the same, but worth discussing.
