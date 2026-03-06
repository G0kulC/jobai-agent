# 🤖 AI Job Search Agent — MCP + Claude + FastAPI

Upload your resume → Claude analyzes it → AI searches 4 job boards → Scores & ranks matches.

---

## 📁 Project Structure

```
job_search_agent/
├── backend/
│   ├── main.py                    # FastAPI app entry point
│   ├── database.py                # SQLAlchemy async DB + models
│   ├── requirements.txt
│   ├── .env.example
│   ├── routers/
│   │   ├── resume.py              # POST /api/resume/upload
│   │   ├── jobs.py                # POST /api/jobs/search/{id}
│   │   └── mcp.py                 # GET /api/mcp/tools, POST /api/mcp/call
│   └── services/
│       ├── claude_service.py      # Claude AI — resume analysis + job scoring
│       ├── job_search.py          # Multi-board agents (Google, LinkedIn, Indeed, AngelList)
│       ├── parser.py              # PDF/DOCX/TXT resume parser
│       ├── deduplicator.py        # Hash-based duplicate removal
│       └── ranker.py              # Composite ranking (relevance + freshness)
└── frontend/
    └── JobSearchAgent.jsx         # React UI (Vite/CRA compatible)
```

---

## ⚡ Backend Setup

### 1. Install dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 2. Configure environment

```bash
cp .env.example .env
# Edit .env and fill in:
# ANTHROPIC_API_KEY=sk-ant-...
# SERPAPI_KEY=...  (optional — mock data used if missing)
# DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/job_search
```

### 3. Start PostgreSQL (Docker)

```bash
docker run -d \
  --name job_search_db \
  -e POSTGRES_PASSWORD=postgres \
  -e POSTGRES_DB=job_search \
  -p 5432:5432 \
  postgres:16
```

### 4. Run the API

```bash
uvicorn main:app --reload --port 8000
```

API docs: http://localhost:8000/docs

---

## 🧠 MCP Server

The MCP server is exposed at `/api/mcp/` and provides 4 tools for Claude:

| Tool | Description |
|------|-------------|
| `analyze_resume` | Deep resume parsing — skills, roles, seniority, search queries |
| `search_jobs` | Multi-board job search (Google Jobs, LinkedIn, Indeed, AngelList) |
| `score_job_match` | Resume vs job scoring (1–10) with reasons |
| `remove_duplicates` | Hash-based deduplication |

### Tool discovery

```bash
GET http://localhost:8000/api/mcp/tools     # List all tools
GET http://localhost:8000/api/mcp/schema    # Full MCP schema for Claude
POST http://localhost:8000/api/mcp/call     # Execute a tool
```

### Example tool call

```json
POST /api/mcp/call
{
  "tool": "search_jobs",
  "input": {
    "keywords": ["Python FastAPI engineer", "AI engineer LLM"],
    "location": "India",
    "remote_only": false
  }
}
```

---

## 🎨 Frontend Setup

The React component works standalone (with mock data) or connected to the backend.

### With Vite

```bash
cd frontend
npm create vite@latest . -- --template react
npm install
# Copy JobSearchAgent.jsx to src/App.jsx
npm run dev
```

### API URL

In `JobSearchAgent.jsx`, update:

```js
const API = "http://localhost:8000/api";  // your backend URL
```

---

## 🔄 Full Flow

```
1. User uploads resume (PDF/DOCX/TXT)
2. Parser extracts raw text
3. Claude analyzes resume → skills, roles, search_queries
4. All 4 job agents run concurrently (asyncio.gather)
5. Duplicate removal via hash(title + company + location)
6. Claude scores each job vs resume (1–10 + reason)
7. Ranker: composite_score = relevance*0.7 + freshness*0.3
8. Top jobs returned with apply links
```

---

## 🔑 API Keys Needed

| Key | Where to get | Required? |
|-----|-------------|-----------|
| `ANTHROPIC_API_KEY` | console.anthropic.com | ✅ Yes |
| `SERPAPI_KEY` | serpapi.com | Optional (mock data without it) |
| `DATABASE_URL` | Local PostgreSQL | ✅ Yes |

---

## 🚀 Phase Roadmap

- [x] Phase 1 — Resume parser (PDF/DOCX/TXT)
- [x] Phase 2 — Claude AI analysis
- [x] Phase 3 — Multi-board job agents
- [x] Phase 4 — Duplicate removal
- [x] Phase 5 — Claude job scoring + ranking
- [x] Phase 6 — MCP server (4 tools)
- [ ] Phase 7 — Daily email alerts
- [ ] Phase 8 — Auto-apply agent
- [ ] Phase 9 — AI resume improver
