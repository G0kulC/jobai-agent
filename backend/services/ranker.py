"""
Job Ranking Engine
Ranks jobs by: relevance_score (70%) + freshness (30%)
"""
from typing import Any


FRESHNESS_MAP = {
    "today": 1.0,
    "1 day ago": 0.95,
    "2 days ago": 0.9,
    "3 days ago": 0.85,
    "1 week ago": 0.7,
    "2 weeks ago": 0.5,
    "1 month ago": 0.3,
}


def rank_jobs(jobs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Sort jobs by composite score: relevance * 0.7 + freshness * 0.3."""
    for job in jobs:
        relevance = float(job.get("score", 5.0))
        posted = (job.get("posted_date") or "").lower()
        freshness = 10 * next((v for k, v in FRESHNESS_MAP.items() if k in posted), 0.6)
        job["composite_score"] = round((relevance * 0.7) + (freshness * 0.3), 2)

    return sorted(jobs, key=lambda j: j["composite_score"], reverse=True)
