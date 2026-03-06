"""
AI Service — supports Claude (Anthropic) and OpenAI.
Switch provider via AI_PROVIDER env var ("claude" or "openai").
- analyze_resume_with_claude: deep resume parsing
- score_job_match: resume vs job description relevance scoring
"""
import json
import os
import re
import logging

logger = logging.getLogger("ai_service")

# ─── Provider config ──────────────────────────────────────────────────────────

AI_PROVIDER = os.getenv("AI_PROVIDER", "claude").lower()  # "claude" or "openai"

# Claude
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
CLAUDE_MODEL = os.getenv("CLAUDE_MODEL", "claude-sonnet-4-20250514")

# OpenAI
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_ORGANIZATION = os.getenv("OPENAI_ORGANIZATION", "")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o")

# Lazy-init clients so missing keys don't crash at import
_claude_client = None
_openai_client = None


def _get_claude_client():
    global _claude_client
    if _claude_client is None:
        import anthropic
        _claude_client = anthropic.AsyncAnthropic(api_key=ANTHROPIC_API_KEY)
    return _claude_client


def _get_openai_client():
    global _openai_client
    if _openai_client is None:
        from openai import AsyncOpenAI
        client_kwargs = {"api_key": OPENAI_API_KEY}
        if OPENAI_ORGANIZATION:
            client_kwargs["organization"] = OPENAI_ORGANIZATION
        _openai_client = AsyncOpenAI(**client_kwargs)
    return _openai_client


# ─── Unified chat completion ──────────────────────────────────────────────────

async def _chat(prompt: str, max_tokens: int = 1024) -> str:
    """Send a prompt and return the raw text response from the configured provider."""
    
    # Check API keys before attempting connection
    if AI_PROVIDER == "openai" and not OPENAI_API_KEY:
        raise ValueError(f"OPENAI_API_KEY not configured. Set it in .env file.")
    if AI_PROVIDER == "claude" and not ANTHROPIC_API_KEY:
        raise ValueError(f"ANTHROPIC_API_KEY not configured. Set it in .env file.")
    
    try:
        if AI_PROVIDER == "openai":
            client = _get_openai_client()
            resp = await client.chat.completions.create(
                model=OPENAI_MODEL,
                max_tokens=max_tokens,
                messages=[{"role": "user", "content": prompt}],
            )
            return resp.choices[0].message.content.strip()
        else:
            client = _get_claude_client()
            message = await client.messages.create(
                model=CLAUDE_MODEL,
                max_tokens=max_tokens,
                messages=[{"role": "user", "content": prompt}],
            )
            return message.content[0].text.strip()
    except Exception as e:
        logger.error(f"AI API error with {AI_PROVIDER}: {e}")
        raise  # Re-raise to propagate the error


def _parse_json(raw: str) -> dict:
    """Strip markdown fences and parse JSON. Raises JSONDecodeError on failure."""
    raw = re.sub(r"```json|```", "", raw).strip()
    return json.loads(raw)


# ─── Public API (unchanged signatures) ────────────────────────────────────────

async def analyze_resume_with_claude(resume_text: str) -> dict:
    """Extract structured data from a resume using the configured AI provider.
    
    Raises:
        ValueError: If API keys are not configured
        Exception: If AI API fails or returns invalid JSON
    """
    
    prompt = f"""You are an expert resume analyst. Analyze the following resume and return ONLY valid JSON with no extra text.

Extract:
1. skills - list of technical and soft skills
2. experience_years - integer, total years of experience
3. roles - list of job titles/roles the person is suited for
4. location - preferred location (city/country, or "Remote")
5. seniority - one of: "junior", "mid", "senior", "lead", "manager"
6. search_queries - list of 5-8 specific job search queries to find matching jobs (e.g. "Python FastAPI backend engineer remote", "AI engineer LLM RAG India")

Resume:
{resume_text}

Return JSON only, no markdown, no explanation:
{{
  "skills": [],
  "experience_years": 0,
  "roles": [],
  "location": "",
  "seniority": "",
  "search_queries": []
}}"""

    raw = await _chat(prompt, max_tokens=1024)
    return _parse_json(raw)


async def score_job_match(
    resume_text: str,
    job_title: str,
    company: str,
    job_description: str,
) -> dict:
    """Score how well a job matches a resume using the configured AI provider.
    
    Raises:
        ValueError: If API keys are not configured
        Exception: If AI API fails or returns invalid JSON
    """
    
    prompt = f"""You are an expert job-resume matcher. Compare the resume with the job and return ONLY valid JSON.

Score from 1.0 to 10.0 (one decimal place).

Resume:
{resume_text[:2000]}

Job Title: {job_title}
Company: {company}
Job Description:
{job_description[:1500]}

Return JSON only:
{{
  "score": 8.5,
  "reason": "Brief reason explaining the match quality (max 2 sentences)",
  "matching_skills": ["skill1", "skill2"],
  "missing_skills": ["skill3"]
}}"""

    raw = await _chat(prompt, max_tokens=512)
    return _parse_json(raw)