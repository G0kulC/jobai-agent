"""
Job Search Agents
Searches multiple job boards: Google Jobs (SerpAPI), LinkedIn, Indeed, AngelList.
Requires valid API keys to function.
"""
import os
import hashlib
import asyncio
import httpx
import logging
from typing import Any

logger = logging.getLogger("job_search")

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
        logger.warning("SERPAPI_KEY not configured. Skipping Google Jobs search.")
        return []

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
        logger.warning("SERPAPI_KEY not configured. Skipping Indeed search.")
        return []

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


# ─── LinkedIn (via Jina AI reader) ──────────────────────────────────────────

async def linkedin_agent(keywords: list[str], location: str) -> list[dict]:
    # LinkedIn blocks direct scraping; requires Jina AI or SerpAPI linkedin engine
    # TODO: Implement LinkedIn scraping via Jina AI or SerpAPI
    logger.warning("LinkedIn agent not yet implemented. Returning empty results.")
    return []


# ─── AngelList / Wellfound ────────────────────────────────────────────────────

async def angellist_agent(keywords: list[str]) -> list[dict]:
    # TODO: Implement AngelList/Wellfound API integration
    logger.warning("AngelList agent not yet implemented. Returning empty results.")
    return []
