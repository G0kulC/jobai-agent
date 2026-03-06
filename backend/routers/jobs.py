from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import json

from database import get_db, Resume, Job, JobMatch
from services.job_search import run_all_job_agents
from services.deduplicator import deduplicate_jobs
from services.ai_service import score_job_match
from services.ranker import rank_jobs

router = APIRouter()


@router.post("/search/{resume_id}")
async def search_jobs(
    resume_id: int,
    background_tasks: BackgroundTasks,
    location: str = "",
    remote_only: bool = False,
    db: AsyncSession = Depends(get_db),
):
    """Trigger job search based on resume. Returns job_search_id for polling."""
    result = await db.execute(select(Resume).where(Resume.id == resume_id))
    resume = result.scalar_one_or_none()
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")

    keywords = json.loads(resume.keywords or "[]")
    if not keywords:
        raise HTTPException(status_code=400, detail="No keywords extracted from resume. Re-upload resume first.")

    loc = location or resume.location or "Remote"

    # Run job search agents
    raw_jobs = await run_all_job_agents(keywords, loc, remote_only)

    # Deduplicate
    unique_jobs = deduplicate_jobs(raw_jobs)

    # Save jobs to DB (skip duplicates via hash)
    saved_jobs = []
    for job_data in unique_jobs:
        existing = await db.execute(select(Job).where(Job.hash == job_data["hash"]))
        if existing.scalar_one_or_none():
            continue
        job = Job(**{k: v for k, v in job_data.items() if k != "description_preview"})
        db.add(job)
        await db.flush()
        saved_jobs.append(job)

    await db.commit()

    # Score jobs with Claude
    matches = []
    resume_text = resume.resume_text
    scoring_failed = False
    scoring_error = None
    
    for job in saved_jobs[:20]:  # Score top 20 to limit API calls
        try:
            score_data = await score_job_match(resume_text, job.title, job.company, job.description or "")
            match = JobMatch(
                resume_id=resume.id,
                job_id=job.id,
                score=score_data["score"],
                reason=score_data["reason"],
            )
            db.add(match)
            matches.append({
                "job_id": job.id,
                "title": job.title,
                "company": job.company,
                "location": job.location,
                "link": job.link,
                "source": job.source,
                "salary": job.salary,
                "remote": job.remote,
                "score": score_data["score"],
                "reason": score_data["reason"],
            })
        except Exception as e:
            scoring_failed = True
            scoring_error = str(e)
            # Continue to next job if scoring fails for one
            continue

    await db.commit()

    # If scoring failed for all jobs, raise error
    if scoring_failed and not matches:
        error_msg = scoring_error or "Unknown error"
        if "credit balance is too low" in error_msg.lower():
            raise HTTPException(
                status_code=402,
                detail="AI API credits exhausted. Jobs found but cannot be scored. Please add credits to your Anthropic account or switch to OpenAI in .env"
            )
        elif "quota" in error_msg.lower() or "rate limit" in error_msg.lower():
            raise HTTPException(
                status_code=429,
                detail="AI API rate limit exceeded. Jobs found but cannot be scored. Please try again later."
            )
        elif "api key" in error_msg.lower() or "authentication" in error_msg.lower():
            raise HTTPException(
                status_code=401,
                detail="AI API authentication failed. Please check your API keys in .env"
            )
        else:
            raise HTTPException(
                status_code=503,
                detail=f"AI scoring service unavailable: {error_msg}. Jobs found but cannot be scored."
            )

    # Rank final list
    ranked = rank_jobs(matches)

    response = {
        "resume_id": resume_id,
        "total_found": len(raw_jobs),
        "after_dedup": len(unique_jobs),
        "scored": len(ranked),
        "jobs": ranked,
    }
    
    # Add warning if some scoring failed but we have partial results
    if scoring_failed and matches:
        response["warning"] = f"AI API error: Some jobs could not be scored. {len(matches)} of {len(saved_jobs[:20])} jobs successfully scored."
    
    return response


@router.get("/matches/{resume_id}")
async def get_matches(resume_id: int, db: AsyncSession = Depends(get_db)):
    """Get previously scored job matches for a resume."""
    result = await db.execute(
        select(JobMatch, Job)
        .join(Job, JobMatch.job_id == Job.id)
        .where(JobMatch.resume_id == resume_id)
        .order_by(JobMatch.score.desc())
    )
    rows = result.all()

    jobs = []
    for match, job in rows:
        jobs.append({
            "job_id": job.id,
            "title": job.title,
            "company": job.company,
            "location": job.location,
            "link": job.link,
            "source": job.source,
            "salary": job.salary,
            "score": match.score,
            "reason": match.reason,
        })

    return {"resume_id": resume_id, "jobs": jobs}
