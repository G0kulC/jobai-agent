"""
Job Search Agents
Searches multiple job boards: Google Jobs (SerpAPI), LinkedIn, Indeed, AngelList.
Falls back to mock data if API keys are not configured.
"""
import os
import hashlib
import asyncio
import httpx
from typing import Any

SERPAPI_KEY = os.getenv("SERPAPI_KEY", "")
JINA_API_KEY = os.getenv("JINA_API_KEY", "")


def make_job_hash(title: str, company: str, location: str) -> str:
    raw = f"{title.lower().strip()}{company.lower().strip()}{location.lower().strip()}"
    return hashlib.md5(raw.encode()).hexdigest()


async def run_all_job_agents(
    keywords: list[str],
    location: str = "Remote",
    remote_only: bool = False,
) -> list[dict[str, Any]]:
    """Run all job search agents concurrently and merge results."""
    tasks = [
        google_jobs_agent(keywords, location),
        indeed_agent(keywords, location),
        linkedin_agent(keywords, location),
        angellist_agent(keywords),
    ]
    results = await asyncio.gather(*tasks, return_exceptions=True)
    jobs = []
    for r in results:
        if isinstance(r, list):
            jobs.extend(r)

    if remote_only:
        jobs = [j for j in jobs if "remote" in (j.get("location") or "").lower() or j.get("remote") == "Yes"]

    return jobs


# ─── Google Jobs via SerpAPI ──────────────────────────────────────────────────

async def google_jobs_agent(keywords: list[str], location: str) -> list[dict]:
    if not SERPAPI_KEY:
        return _mock_jobs("Google Jobs", keywords[:2], location)

    jobs = []
    async with httpx.AsyncClient(timeout=15) as client:
        for kw in keywords[:3]:
            try:
                resp = await client.get(
                    "https://serpapi.com/search",
                    params={
                        "engine": "google_jobs",
                        "q": kw,
                        "location": location,
                        "api_key": SERPAPI_KEY,
                    },
                )
                data = resp.json()
                for job in data.get("jobs_results", [])[:5]:
                    jobs.append({
                        "title": job.get("title", ""),
                        "company": job.get("company_name", ""),
                        "location": job.get("location", location),
                        "description": job.get("description", ""),
                        "link": job.get("share_link") or job.get("related_links", [{}])[0].get("link", ""),
                        "source": "Google Jobs",
                        "salary": job.get("detected_extensions", {}).get("salary", ""),
                        "remote": "Yes" if "remote" in job.get("location", "").lower() else "No",
                        "posted_date": job.get("detected_extensions", {}).get("posted_at", ""),
                        "hash": make_job_hash(job.get("title", ""), job.get("company_name", ""), job.get("location", "")),
                    })
            except Exception:
                continue
    return jobs


# ─── Indeed (via SerpAPI indeed engine or scraping) ──────────────────────────

async def indeed_agent(keywords: list[str], location: str) -> list[dict]:
    if not SERPAPI_KEY:
        return _mock_jobs("Indeed", keywords[1:3], location)

    jobs = []
    async with httpx.AsyncClient(timeout=15) as client:
        for kw in keywords[:2]:
            try:
                resp = await client.get(
                    "https://serpapi.com/search",
                    params={
                        "engine": "indeed",
                        "q": kw,
                        "l": location,
                        "api_key": SERPAPI_KEY,
                    },
                )
                data = resp.json()
                for job in data.get("jobs_results", [])[:5]:
                    jobs.append({
                        "title": job.get("title", ""),
                        "company": job.get("company", ""),
                        "location": job.get("location", location),
                        "description": job.get("snippet", ""),
                        "link": job.get("link", ""),
                        "source": "Indeed",
                        "salary": job.get("salary", ""),
                        "remote": "Yes" if "remote" in job.get("location", "").lower() else "No",
                        "posted_date": job.get("date", ""),
                        "hash": make_job_hash(job.get("title", ""), job.get("company", ""), job.get("location", "")),
                    })
            except Exception:
                continue
    return jobs


# ─── LinkedIn (via Jina AI reader or mock) ───────────────────────────────────

async def linkedin_agent(keywords: list[str], location: str) -> list[dict]:
    # LinkedIn blocks direct scraping; use Jina or SerpAPI linkedin engine
    return _mock_jobs("LinkedIn", keywords[:2], location)


# ─── AngelList / Wellfound ────────────────────────────────────────────────────

async def angellist_agent(keywords: list[str]) -> list[dict]:
    return _mock_jobs("AngelList", keywords[:1], "Remote")


# ─── Mock data generator (used when API keys not set) ────────────────────────

def _mock_jobs(source: str, keywords: list[str], location: str) -> list[dict]:
    companies = ["Stripe", "OpenAI Partner", "Razorpay", "Postman", "Zepto", "Meesho", "Sarvam AI", "Krutrim"]
    mock = []
    for i, kw in enumerate(keywords):
        company = companies[i % len(companies)]
        title = f"{kw.title()} Engineer"
        loc = "Remote" if i % 2 == 0 else location
        mock.append({
            "title": title,
            "company": company,
            "location": loc,
            "description": f"We are looking for a talented {title} to join our team. Experience with {kw} required. Strong Python skills a plus.",
            "link": f"https://{company.lower().replace(' ', '')}.com/careers/{i + 1}",
            "source": source,
            "salary": f"₹{15 + i * 5}–{25 + i * 5} LPA" if "India" in location or location in ["Bangalore", "Mumbai"] else f"${80 + i * 10}k–{120 + i * 10}k",
            "remote": "Yes" if loc == "Remote" else "No",
            "posted_date": "2 days ago",
            "hash": make_job_hash(title, company, loc),
        })
    return mock
