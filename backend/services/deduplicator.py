"""
Job Deduplicator
Uses hash(title + company + location) to remove duplicate listings.
"""
from typing import Any


def deduplicate_jobs(jobs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Remove duplicate jobs based on their hash field."""
    seen = set()
    unique = []
    for job in jobs:
        h = job.get("hash", "")
        if h and h not in seen:
            seen.add(h)
            unique.append(job)
        elif not h:
            unique.append(job)  # no hash, keep it
    return unique
