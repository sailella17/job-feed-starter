"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, os, re
from difflib import get_close_matches

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}
DATA_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "jobs.json")

def load(path=DATA_PATH):
    with open(path, encoding="utf-8") as f:
        return json.load(f)

def normalize_city(city):
    c = (city or "").strip()
    return CITY_ALIASES.get(c.lower(), c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = (experience or "").lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(int(n) for n in nums) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job.get("experience"))
    return y is not None and y <= 1

def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city, ignoring case and city aliases)."""
    seen, out = set(), []
    for j in jobs:
        k = ((j.get("company") or "").strip().lower(), (j.get("title") or "").strip().lower(), normalize_city(j.get("city")).lower())
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out

def fresher_feed(jobs):
    # Filter first, then dedupe: otherwise a senior copy listed first hides the fresher copy of the same job.
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe([j for j in jobs if is_fresher(j)])]

FUZZY_CITY = 0.6  # a typed city 60%+ similar to a known spelling counts as that city

def resolve_city(city, jobs):
    """Typed city -> clean city name. Exact name/alias in any case ("PUNE ", "bangalore") as before;
    otherwise the closest spelling in the data if 60%+ similar ("banglore", "hyderbad"), 4+ letters only,
    and never when two different cities are typed ("mumbai pune"). No match -> matches no jobs."""
    want, typed = normalize_city(city), (city or "").strip().lower()
    spell = {(j.get("city") or "").strip().lower(): normalize_city(j.get("city")) for j in jobs}
    spell.update({c.lower(): c for c in set(spell.values())})       # every spelling -> clean city
    if want in spell.values() or len(typed) < 4 or len({spell[w] for w in typed.split() if w in spell}) > 1:
        return want
    best = get_close_matches(typed, spell, n=1, cutoff=FUZZY_CITY)
    return spell[best[0]] if best else want

def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Clean feed filtered by city (alias/case-insensitive, close typos allowed) and title substring, newest first."""
    feed = fresher_feed(jobs) if fresher_only else [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs)]
    if city and city.strip():
        want = resolve_city(city, jobs)  # once, not once per job
        feed = [j for j in feed if j["city"] == want]
    if role_contains and role_contains.strip():
        q = role_contains.strip().lower()
        feed = [j for j in feed if q in (j.get("title") or "").lower()]
    return sorted(feed, key=lambda j: j.get("posted_on") or "", reverse=True)
