"""
MCP (Model Context Protocol) Server Implementation
Exposes tools that Claude can call: search_jobs, analyze_resume, score_job_match, remove_duplicates
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Any
import json

from services.ai_service import analyze_resume_with_claude, score_job_match
from services.job_search import run_all_job_agents
from services.deduplicator import deduplicate_jobs

router = APIRouter()


# ─── MCP Tool Schemas ─────────────────────────────────────────────────────────

class MCPRequest(BaseModel):
    tool: str
    input: dict[str, Any]


class AnalyzeResumeInput(BaseModel):
    resume_text: str


class SearchJobsInput(BaseModel):
    keywords: list[str]
    location: str = "Remote"
    remote_only: bool = False


class ScoreJobInput(BaseModel):
    resume_text: str
    job_title: str
    company: str
    job_description: str


class DeduplicateInput(BaseModel):
    jobs: list[dict[str, Any]]


# ─── Tool Definitions (exposed to Claude) ─────────────────────────────────────

MCP_TOOLS = [
    {
        "name": "analyze_resume",
        "description": "Parse and deeply analyze a resume. Extracts skills, experience, roles, seniority, and generates job search query keywords.",
        "input_schema": {
            "type": "object",
            "properties": {
                "resume_text": {"type": "string", "description": "Full raw text of the resume"}
            },
            "required": ["resume_text"],
        },
    },
    {
        "name": "search_jobs",
        "description": "Search multiple job boards (Google Jobs, LinkedIn, Indeed, AngelList) for jobs matching given keywords and location.",
        "input_schema": {
            "type": "object",
            "properties": {
                "keywords": {"type": "array", "items": {"type": "string"}, "description": "Job search query strings"},
                "location": {"type": "string", "description": "Target location, e.g. 'Remote', 'Bangalore', 'India'"},
                "remote_only": {"type": "boolean", "description": "Only return remote jobs"},
            },
            "required": ["keywords"],
        },
    },
    {
        "name": "score_job_match",
        "description": "Score how well a job matches a candidate's resume on a scale of 1-10 with a reason.",
        "input_schema": {
            "type": "object",
            "properties": {
                "resume_text": {"type": "string"},
                "job_title": {"type": "string"},
                "company": {"type": "string"},
                "job_description": {"type": "string"},
            },
            "required": ["resume_text", "job_title", "company", "job_description"],
        },
    },
    {
        "name": "remove_duplicates",
        "description": "Remove duplicate jobs from a list using hash-based deduplication (title + company + location).",
        "input_schema": {
            "type": "object",
            "properties": {
                "jobs": {
                    "type": "array",
                    "items": {"type": "object"},
                    "description": "List of job objects",
                }
            },
            "required": ["jobs"],
        },
    },
]


# ─── Endpoints ────────────────────────────────────────────────────────────────

@router.get("/tools")
async def list_tools():
    """List all available MCP tools."""
    return {"tools": MCP_TOOLS}


@router.post("/call")
async def call_tool(req: MCPRequest):
    """Dispatch a tool call by name."""
    tool = req.tool
    inp = req.input

    if tool == "analyze_resume":
        data = AnalyzeResumeInput(**inp)
        result = await analyze_resume_with_claude(data.resume_text)
        return {"tool": tool, "result": result}

    elif tool == "search_jobs":
        data = SearchJobsInput(**inp)
        raw_jobs = await run_all_job_agents(data.keywords, data.location, data.remote_only)
        unique_jobs = deduplicate_jobs(raw_jobs)
        return {"tool": tool, "result": {"total": len(raw_jobs), "unique": len(unique_jobs), "jobs": unique_jobs}}

    elif tool == "score_job_match":
        data = ScoreJobInput(**inp)
        result = await score_job_match(data.resume_text, data.job_title, data.company, data.job_description)
        return {"tool": tool, "result": result}

    elif tool == "remove_duplicates":
        data = DeduplicateInput(**inp)
        unique = deduplicate_jobs(data.jobs)
        return {"tool": tool, "result": {"original": len(data.jobs), "unique": len(unique), "jobs": unique}}

    else:
        raise HTTPException(status_code=404, detail=f"Unknown tool: {tool}")


@router.get("/schema")
async def mcp_schema():
    """Return the full MCP server schema (for Claude integration)."""
    return {
        "server_name": "job-search-agent",
        "server_version": "1.0.0",
        "description": "AI-powered job search tools: resume analysis, multi-board job search, relevance scoring, and deduplication.",
        "tools": MCP_TOOLS,
        "base_url": "http://localhost:8000/api/mcp",
    }
