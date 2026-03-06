from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import json
import hashlib
import io
from typing import Optional

from database import get_db, Resume
from services.parser import parse_resume_file
from services.ai_service import analyze_resume_with_claude

router = APIRouter()


@router.post("/upload")
async def upload_resume(
    file: UploadFile = File(...),
    user_id: str = "default_user",
    db: AsyncSession = Depends(get_db),
):
    """Upload and parse a resume (PDF, DOCX, TXT)."""
    allowed = {"application/pdf", "application/vnd.openxmlformats-officedocument.wordprocessingml.document", "text/plain"}
    if file.content_type not in allowed:
        raise HTTPException(status_code=400, detail=f"Unsupported file type: {file.content_type}")

    content = await file.read()

    # Parse raw text from file
    resume_text = parse_resume_file(content, file.content_type, file.filename)

    # Use Claude to deeply analyze the resume
    try:
        analysis = await analyze_resume_with_claude(resume_text)
    except Exception as e:
        # AI service failure - return clear error message
        error_msg = str(e)
        if "credit balance is too low" in error_msg.lower():
            raise HTTPException(
                status_code=402,
                detail="AI API credits exhausted. Please add credits to your Anthropic account or switch to OpenAI in .env"
            )
        elif "quota" in error_msg.lower() or "rate limit" in error_msg.lower():
            raise HTTPException(
                status_code=429,
                detail="AI API rate limit exceeded. Please try again later or check your API quota."
            )
        elif "api key" in error_msg.lower() or "authentication" in error_msg.lower():
            raise HTTPException(
                status_code=401,
                detail="AI API authentication failed. Please check your API keys in .env"
            )
        else:
            raise HTTPException(
                status_code=503,
                detail=f"AI service unavailable: {error_msg}"
            )

    # Save to DB
    resume = Resume(
        user_id=user_id,
        filename=file.filename,
        resume_text=resume_text,
        skills=json.dumps(analysis.get("skills", [])),
        experience_years=analysis.get("experience_years", 0),
        roles=json.dumps(analysis.get("roles", [])),
        location=analysis.get("location", ""),
        keywords=json.dumps(analysis.get("search_queries", [])),
    )
    db.add(resume)
    await db.commit()
    await db.refresh(resume)

    return {
        "resume_id": resume.id,
        "filename": file.filename,
        "analysis": analysis,
    }


@router.get("/{resume_id}")
async def get_resume(resume_id: int, db: AsyncSession = Depends(get_db)):
    """Retrieve a parsed resume by ID."""
    result = await db.execute(select(Resume).where(Resume.id == resume_id))
    resume = result.scalar_one_or_none()
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")

    return {
        "id": resume.id,
        "filename": resume.filename,
        "skills": json.loads(resume.skills or "[]"),
        "experience_years": resume.experience_years,
        "roles": json.loads(resume.roles or "[]"),
        "location": resume.location,
        "keywords": json.loads(resume.keywords or "[]"),
        "created_at": resume.created_at,
    }
