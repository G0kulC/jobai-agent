import { useState, useRef, useCallback } from "react";

const API = "http://localhost:8000/api";

// ── Palette & Fonts ──────────────────────────────────────────────────────────
const style = `
  @import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;700;800&family=DM+Mono:wght@300;400;500&display=swap');

  *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

  :root {
    --bg: #0a0a0f;
    --surface: #12121a;
    --border: #1e1e2e;
    --accent: #e8ff47;
    --accent2: #47c8ff;
    --accent3: #ff6b47;
    --text: #f0f0f8;
    --muted: #6b6b88;
    --card: #16161f;
    --glow: rgba(232,255,71,0.15);
  }

  body { background: var(--bg); color: var(--text); font-family: 'DM Mono', monospace; }

  .app {
    min-height: 100vh;
    background: var(--bg);
    background-image:
      radial-gradient(ellipse 80% 50% at 20% -10%, rgba(232,255,71,0.07) 0%, transparent 60%),
      radial-gradient(ellipse 60% 40% at 80% 110%, rgba(71,200,255,0.06) 0%, transparent 60%);
  }

  /* Header */
  .header {
    padding: 2rem 3rem;
    display: flex;
    align-items: center;
    justify-content: space-between;
    border-bottom: 1px solid var(--border);
    backdrop-filter: blur(12px);
    position: sticky;
    top: 0;
    z-index: 100;
    background: rgba(10,10,15,0.85);
  }
  .logo {
    font-family: 'Syne', sans-serif;
    font-size: 1.4rem;
    font-weight: 800;
    letter-spacing: -0.5px;
  }
  .logo span { color: var(--accent); }
  .badge {
    font-size: 0.65rem;
    letter-spacing: 2px;
    text-transform: uppercase;
    color: var(--muted);
    border: 1px solid var(--border);
    padding: 4px 10px;
    border-radius: 2px;
  }

  /* Steps nav */
  .steps {
    display: flex;
    gap: 0;
    padding: 1.5rem 3rem;
    border-bottom: 1px solid var(--border);
    overflow-x: auto;
  }
  .step-item {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 0 1.5rem 0 0;
    cursor: default;
    white-space: nowrap;
  }
  .step-num {
    width: 26px; height: 26px;
    border-radius: 50%;
    border: 1px solid var(--border);
    display: flex; align-items: center; justify-content: center;
    font-size: 0.7rem;
    color: var(--muted);
    transition: all 0.3s;
  }
  .step-item.active .step-num {
    background: var(--accent);
    color: #000;
    border-color: var(--accent);
    box-shadow: 0 0 12px var(--glow);
  }
  .step-item.done .step-num {
    background: var(--border);
    color: var(--accent);
    border-color: var(--accent);
  }
  .step-label { font-size: 0.75rem; color: var(--muted); }
  .step-item.active .step-label { color: var(--text); }
  .step-arrow { color: var(--border); margin-right: 1rem; font-size: 0.8rem; }

  /* Main layout */
  .main { padding: 3rem; max-width: 1200px; margin: 0 auto; }

  /* Upload zone */
  .upload-zone {
    border: 1.5px dashed var(--border);
    border-radius: 4px;
    padding: 4rem 2rem;
    text-align: center;
    cursor: pointer;
    transition: all 0.3s;
    position: relative;
    background: var(--surface);
  }
  .upload-zone:hover, .upload-zone.drag { border-color: var(--accent); background: rgba(232,255,71,0.03); }
  .upload-icon { font-size: 2.5rem; margin-bottom: 1rem; }
  .upload-title { font-family: 'Syne', sans-serif; font-size: 1.5rem; font-weight: 700; margin-bottom: 0.5rem; }
  .upload-sub { color: var(--muted); font-size: 0.8rem; }
  .upload-types { margin-top: 1rem; display: flex; gap: 8px; justify-content: center; }
  .type-tag {
    font-size: 0.65rem;
    letter-spacing: 1px;
    text-transform: uppercase;
    border: 1px solid var(--border);
    padding: 3px 8px;
    border-radius: 2px;
    color: var(--muted);
  }

  /* Section titles */
  .section-title {
    font-family: 'Syne', sans-serif;
    font-size: 1.2rem;
    font-weight: 700;
    margin-bottom: 1.5rem;
    display: flex;
    align-items: center;
    gap: 10px;
  }
  .section-title::after {
    content: '';
    flex: 1;
    height: 1px;
    background: var(--border);
  }

  /* Skills display */
  .skills-grid { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 2rem; }
  .skill-tag {
    font-size: 0.72rem;
    padding: 5px 12px;
    border-radius: 2px;
    border: 1px solid var(--border);
    color: var(--accent2);
    background: rgba(71,200,255,0.04);
    letter-spacing: 0.5px;
  }

  /* Stats row */
  .stats-row { display: grid; grid-template-columns: repeat(auto-fit, minmax(140px, 1fr)); gap: 1rem; margin-bottom: 2rem; }
  .stat-card {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 4px;
    padding: 1.25rem;
  }
  .stat-val { font-family: 'Syne', sans-serif; font-size: 2rem; font-weight: 800; color: var(--accent); line-height: 1; }
  .stat-label { font-size: 0.65rem; text-transform: uppercase; letter-spacing: 1px; color: var(--muted); margin-top: 4px; }

  /* Button */
  .btn {
    font-family: 'DM Mono', monospace;
    font-size: 0.8rem;
    letter-spacing: 1px;
    text-transform: uppercase;
    padding: 12px 28px;
    border: none;
    cursor: pointer;
    border-radius: 2px;
    transition: all 0.2s;
  }
  .btn-primary {
    background: var(--accent);
    color: #000;
    font-weight: 500;
  }
  .btn-primary:hover { box-shadow: 0 0 20px var(--glow); transform: translateY(-1px); }
  .btn-primary:disabled { opacity: 0.4; cursor: not-allowed; transform: none; box-shadow: none; }
  .btn-outline {
    background: transparent;
    color: var(--text);
    border: 1px solid var(--border);
  }
  .btn-outline:hover { border-color: var(--accent); color: var(--accent); }

  /* Search config */
  .search-config {
    display: grid;
    grid-template-columns: 1fr 1fr auto;
    gap: 1rem;
    margin-bottom: 2rem;
    align-items: end;
  }
  .field label { display: block; font-size: 0.65rem; text-transform: uppercase; letter-spacing: 1px; color: var(--muted); margin-bottom: 6px; }
  .field input, .field select {
    width: 100%;
    background: var(--surface);
    border: 1px solid var(--border);
    color: var(--text);
    font-family: 'DM Mono', monospace;
    font-size: 0.82rem;
    padding: 10px 14px;
    border-radius: 2px;
    outline: none;
    transition: border-color 0.2s;
  }
  .field input:focus, .field select:focus { border-color: var(--accent); }
  .toggle-wrap { display: flex; align-items: center; gap: 8px; padding-bottom: 10px; }
  .toggle {
    width: 40px; height: 22px;
    background: var(--border);
    border-radius: 11px;
    cursor: pointer;
    position: relative;
    transition: background 0.2s;
    border: none;
  }
  .toggle.on { background: var(--accent); }
  .toggle::after {
    content: '';
    position: absolute;
    width: 16px; height: 16px;
    background: white;
    border-radius: 50%;
    top: 3px; left: 3px;
    transition: left 0.2s;
  }
  .toggle.on::after { left: 21px; }

  /* Job cards */
  .jobs-list { display: flex; flex-direction: column; gap: 1rem; }
  .job-card {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 4px;
    padding: 1.5rem;
    display: grid;
    grid-template-columns: 1fr auto;
    gap: 1rem;
    transition: all 0.2s;
    position: relative;
    overflow: hidden;
  }
  .job-card::before {
    content: '';
    position: absolute;
    left: 0; top: 0; bottom: 0;
    width: 3px;
    background: transparent;
    transition: background 0.2s;
  }
  .job-card:hover { border-color: rgba(232,255,71,0.3); }
  .job-card:hover::before { background: var(--accent); }
  .job-card.top::before { background: var(--accent); }

  .job-title { font-family: 'Syne', sans-serif; font-size: 1.05rem; font-weight: 700; margin-bottom: 4px; }
  .job-company { font-size: 0.8rem; color: var(--accent2); margin-bottom: 8px; }
  .job-meta { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 10px; }
  .meta-tag {
    font-size: 0.65rem;
    padding: 3px 8px;
    border-radius: 2px;
    background: var(--surface);
    border: 1px solid var(--border);
    color: var(--muted);
    text-transform: uppercase;
    letter-spacing: 0.5px;
  }
  .meta-tag.remote { color: var(--accent); border-color: rgba(232,255,71,0.3); }
  .job-reason { font-size: 0.75rem; color: var(--muted); line-height: 1.5; max-width: 600px; }

  .score-block { text-align: right; }
  .score-num {
    font-family: 'Syne', sans-serif;
    font-size: 2.5rem;
    font-weight: 800;
    line-height: 1;
  }
  .score-label { font-size: 0.6rem; text-transform: uppercase; letter-spacing: 1px; color: var(--muted); margin-top: 2px; }

  .apply-btn {
    display: inline-block;
    margin-top: 12px;
    font-family: 'DM Mono', monospace;
    font-size: 0.68rem;
    letter-spacing: 1px;
    text-transform: uppercase;
    padding: 7px 16px;
    background: transparent;
    border: 1px solid var(--accent);
    color: var(--accent);
    border-radius: 2px;
    text-decoration: none;
    cursor: pointer;
    transition: all 0.2s;
  }
  .apply-btn:hover { background: var(--accent); color: #000; }

  /* Source badge */
  .source-badge {
    font-size: 0.6rem;
    letter-spacing: 1px;
    text-transform: uppercase;
    padding: 2px 7px;
    border-radius: 2px;
  }
  .src-google { background: rgba(71,200,255,0.1); color: var(--accent2); }
  .src-linkedin { background: rgba(71,120,255,0.1); color: #7b9fff; }
  .src-indeed { background: rgba(255,107,71,0.1); color: var(--accent3); }
  .src-angellist { background: rgba(200,71,255,0.1); color: #c847ff; }
  .src-default { background: var(--surface); color: var(--muted); }

  /* Progress bar */
  .progress-bar {
    height: 2px;
    background: var(--border);
    border-radius: 1px;
    overflow: hidden;
    margin: 1rem 0;
  }
  .progress-fill {
    height: 100%;
    background: var(--accent);
    border-radius: 1px;
    transition: width 0.4s ease;
    box-shadow: 0 0 8px var(--glow);
  }

  /* Log console */
  .log-console {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 4px;
    padding: 1rem 1.25rem;
    font-size: 0.72rem;
    color: var(--muted);
    line-height: 1.8;
    max-height: 140px;
    overflow-y: auto;
    margin-bottom: 1.5rem;
  }
  .log-line { display: flex; gap: 10px; }
  .log-time { color: var(--accent); opacity: 0.6; flex-shrink: 0; }
  .log-ok { color: var(--accent); }
  .log-info { color: var(--accent2); }
  .log-warn { color: var(--accent3); }

  /* Empty state */
  .empty { text-align: center; padding: 4rem 2rem; color: var(--muted); }
  .empty-icon { font-size: 3rem; margin-bottom: 1rem; opacity: 0.4; }
  .empty-text { font-family: 'Syne', sans-serif; font-size: 1rem; }

  /* Loader dots */
  .dots span {
    display: inline-block;
    animation: blink 1.2s infinite;
  }
  .dots span:nth-child(2) { animation-delay: 0.2s; }
  .dots span:nth-child(3) { animation-delay: 0.4s; }
  @keyframes blink { 0%,80%,100% { opacity: 0; } 40% { opacity: 1; } }

  /* Score color */
  .score-high { color: var(--accent); }
  .score-mid { color: var(--accent2); }
  .score-low { color: var(--accent3); }

  @media (max-width: 768px) {
    .header { padding: 1rem 1.5rem; }
    .main { padding: 1.5rem; }
    .search-config { grid-template-columns: 1fr; }
    .job-card { grid-template-columns: 1fr; }
    .score-block { display: flex; align-items: center; gap: 1rem; }
  }
`;

// ── Helpers ───────────────────────────────────────────────────────────────────
function scoreColor(s) {
  if (s >= 8) return "score-high";
  if (s >= 6) return "score-mid";
  return "score-low";
}
function sourceCls(src) {
  const m = { "Google Jobs": "src-google", LinkedIn: "src-linkedin", Indeed: "src-indeed", AngelList: "src-angellist" };
  return m[src] || "src-default";
}
function now() {
  return new Date().toLocaleTimeString("en-GB", { hour: "2-digit", minute: "2-digit", second: "2-digit" });
}

// ── Main App ──────────────────────────────────────────────────────────────────
export default function App() {
  const [step, setStep] = useState(0); // 0=upload 1=analyze 2=search 3=results
  const [drag, setDrag] = useState(false);
  const [file, setFile] = useState(null);
  const [resumeId, setResumeId] = useState(null);
  const [analysis, setAnalysis] = useState(null);
  const [jobs, setJobs] = useState([]);
  const [location, setLocation] = useState("India");
  const [remoteOnly, setRemoteOnly] = useState(false);
  const [loading, setLoading] = useState(false);
  const [progress, setProgress] = useState(0);
  const [logs, setLogs] = useState([]);
  const [summary, setSummary] = useState(null);
  const fileRef = useRef();

  const log = useCallback((msg, type = "info") => {
    setLogs(l => [...l.slice(-30), { time: now(), msg, type }]);
  }, []);

  const handleFile = useCallback(async (f) => {
    if (!f) return;
    setFile(f);
    setLoading(true);
    setProgress(10);
    log(`Loaded: ${f.name} (${(f.size / 1024).toFixed(1)} KB)`, "info");
    setStep(1);

    try {
      // Simulate upload + parse (replace with real API call)
      setProgress(30);
      log("Uploading to parser...", "info");
      await sleep(500);

      // ── Real API call ──
      const form = new FormData();
      form.append("file", f);
      form.append("user_id", "demo_user");

      let res, data;
      try {
        setProgress(50);
        log("Sending to Claude for deep analysis...", "info");
        res = await fetch(`${API}/resume/upload`, { method: "POST", body: form });
        data = await res.json();
      } catch {
        // Fallback mock if backend not running
        log("Backend not reachable — using demo data.", "warn");
        await sleep(800);
        data = mockAnalysis(f.name);
      }

      setProgress(90);
      setResumeId(data.resume_id || 1);
      setAnalysis(data.analysis);
      log(`✓ ${(data.analysis?.skills || []).length} skills extracted`, "ok");
      log(`✓ ${(data.analysis?.roles || []).length} roles identified`, "ok");
      log(`✓ ${(data.analysis?.search_queries || []).length} search queries generated`, "ok");
      setProgress(100);
      setStep(1);
    } catch (e) {
      log(`Error: ${e.message}`, "warn");
    } finally {
      setLoading(false);
    }
  }, [log]);

  const handleDrop = useCallback((e) => {
    e.preventDefault();
    setDrag(false);
    const f = e.dataTransfer.files[0];
    if (f) handleFile(f);
  }, [handleFile]);

  const handleSearch = useCallback(async () => {
    if (!resumeId) return;
    setLoading(true);
    setProgress(0);
    setStep(2);
    setJobs([]);
    log("Starting multi-board job search...", "info");

    try {
      const agents = ["Google Jobs", "LinkedIn", "Indeed", "AngelList"];
      for (let i = 0; i < agents.length; i++) {
        await sleep(400);
        log(`Searching ${agents[i]}...`, "info");
        setProgress(Math.round(((i + 1) / agents.length) * 50));
      }

      let jobData;
      try {
        log("Calling job search API...", "info");
        const res = await fetch(`${API}/jobs/search/${resumeId}?location=${encodeURIComponent(location)}&remote_only=${remoteOnly}`, {
          method: "POST",
        });
        jobData = await res.json();
      } catch {
        log("Backend not reachable — using demo jobs.", "warn");
        await sleep(600);
        jobData = mockJobResults(analysis);
      }

      setProgress(70);
      log(`✓ ${jobData.total_found || 0} raw jobs found`, "ok");
      log(`✓ Removed ${(jobData.total_found || 0) - (jobData.after_dedup || 0)} duplicates`, "ok");
      log("Scoring with Claude AI...", "info");
      await sleep(600);
      setProgress(100);
      log(`✓ ${jobData.scored || jobData.jobs?.length || 0} jobs ranked`, "ok");

      setSummary({
        total: jobData.total_found || jobData.jobs?.length || 0,
        dedup: jobData.after_dedup || jobData.jobs?.length || 0,
        scored: jobData.scored || jobData.jobs?.length || 0,
      });
      setJobs(jobData.jobs || []);
      setStep(3);
    } catch (e) {
      log(`Error: ${e.message}`, "warn");
    } finally {
      setLoading(false);
    }
  }, [resumeId, location, remoteOnly, analysis, log]);

  const steps = [
    { label: "Upload Resume" },
    { label: "AI Analysis" },
    { label: "Job Search" },
    { label: "Results" },
  ];

  return (
    <>
      <style>{style}</style>
      <div className="app">
        {/* Header */}
        <header className="header">
          <div className="logo">Job<span>Hunt</span>.ai</div>
          <div style={{ display: "flex", gap: "1rem", alignItems: "center" }}>
            <span className="badge">MCP + Claude</span>
            <span className="badge" style={{ borderColor: "rgba(232,255,71,0.3)", color: "var(--accent)" }}>Beta</span>
          </div>
        </header>

        {/* Steps */}
        <nav className="steps">
          {steps.map((s, i) => (
            <div key={i} style={{ display: "flex", alignItems: "center" }}>
              <div className={`step-item ${step === i ? "active" : step > i ? "done" : ""}`}>
                <div className="step-num">{step > i ? "✓" : i + 1}</div>
                <span className="step-label">{s.label}</span>
              </div>
              {i < steps.length - 1 && <span className="step-arrow">›</span>}
            </div>
          ))}
        </nav>

        <main className="main">
          {/* ── Step 0: Upload ── */}
          {step === 0 && (
            <div
              className={`upload-zone ${drag ? "drag" : ""}`}
              onDragOver={e => { e.preventDefault(); setDrag(true); }}
              onDragLeave={() => setDrag(false)}
              onDrop={handleDrop}
              onClick={() => fileRef.current.click()}
            >
              <input ref={fileRef} type="file" accept=".pdf,.docx,.txt" style={{ display: "none" }}
                onChange={e => handleFile(e.target.files[0])} />
              <div className="upload-icon">📄</div>
              <div className="upload-title">Drop your resume here</div>
              <div className="upload-sub">or click to browse files</div>
              <div className="upload-types">
                {["PDF", "DOCX", "TXT"].map(t => <span key={t} className="type-tag">{t}</span>)}
              </div>
            </div>
          )}

          {/* ── Step 1: Analysis ── */}
          {step >= 1 && analysis && (
            <div>
              <div className="section-title">Resume Analysis</div>

              <div className="stats-row">
                <div className="stat-card">
                  <div className="stat-val">{analysis.experience_years ?? "—"}</div>
                  <div className="stat-label">Years Exp.</div>
                </div>
                <div className="stat-card">
                  <div className="stat-val">{(analysis.skills || []).length}</div>
                  <div className="stat-label">Skills Found</div>
                </div>
                <div className="stat-card">
                  <div className="stat-val">{(analysis.search_queries || []).length}</div>
                  <div className="stat-label">Search Queries</div>
                </div>
                <div className="stat-card">
                  <div className="stat-val" style={{ fontSize: "1.2rem", textTransform: "capitalize" }}>{analysis.seniority || "—"}</div>
                  <div className="stat-label">Seniority</div>
                </div>
              </div>

              <div className="section-title">Skills Extracted</div>
              <div className="skills-grid">
                {(analysis.skills || []).map((s, i) => <span key={i} className="skill-tag">{s}</span>)}
              </div>

              <div className="section-title">Roles</div>
              <div className="skills-grid">
                {(analysis.roles || []).map((r, i) => (
                  <span key={i} className="skill-tag" style={{ color: "var(--accent3)", borderColor: "rgba(255,107,71,0.3)" }}>{r}</span>
                ))}
              </div>

              <div className="section-title">Search Queries Generated</div>
              <div style={{ marginBottom: "2rem" }}>
                {(analysis.search_queries || []).map((q, i) => (
                  <div key={i} style={{ display: "flex", alignItems: "center", gap: "8px", padding: "8px 0", borderBottom: "1px solid var(--border)" }}>
                    <span style={{ color: "var(--accent)", fontSize: "0.7rem" }}>›</span>
                    <span style={{ fontSize: "0.8rem" }}>{q}</span>
                  </div>
                ))}
              </div>

              {/* Search config */}
              <div className="section-title">Search Configuration</div>
              <div className="search-config">
                <div className="field">
                  <label>Location</label>
                  <input value={location} onChange={e => setLocation(e.target.value)} placeholder="e.g. India, Bangalore, Remote" />
                </div>
                <div className="field">
                  <label>Job Type</label>
                  <select style={{ background: "var(--surface)", border: "1px solid var(--border)", color: "var(--text)", padding: "10px 14px", borderRadius: "2px", fontFamily: "DM Mono, monospace", fontSize: "0.82rem", width: "100%" }}>
                    <option>Full-time</option>
                    <option>Contract</option>
                    <option>Part-time</option>
                  </select>
                </div>
                <div className="field">
                  <label>Remote Only</label>
                  <div className="toggle-wrap">
                    <button className={`toggle ${remoteOnly ? "on" : ""}`} onClick={() => setRemoteOnly(v => !v)} />
                    <span style={{ fontSize: "0.75rem", color: remoteOnly ? "var(--accent)" : "var(--muted)" }}>
                      {remoteOnly ? "Yes" : "No"}
                    </span>
                  </div>
                </div>
              </div>

              {/* Log console */}
              {logs.length > 0 && (
                <div className="log-console">
                  {logs.map((l, i) => (
                    <div key={i} className="log-line">
                      <span className="log-time">{l.time}</span>
                      <span className={`log-${l.type}`}>{l.msg}</span>
                    </div>
                  ))}
                </div>
              )}

              {progress > 0 && progress < 100 && (
                <div className="progress-bar">
                  <div className="progress-fill" style={{ width: `${progress}%` }} />
                </div>
              )}

              {step < 2 && (
                <button className="btn btn-primary" onClick={handleSearch} disabled={loading}>
                  {loading ? <span>Analyzing <span className="dots"><span>.</span><span>.</span><span>.</span></span></span> : "→ Search Jobs"}
                </button>
              )}
            </div>
          )}

          {/* ── Step 2: Searching ── */}
          {step === 2 && loading && (
            <div>
              <div className="section-title">Searching Job Boards</div>
              <div className="log-console">
                {logs.slice(-12).map((l, i) => (
                  <div key={i} className="log-line">
                    <span className="log-time">{l.time}</span>
                    <span className={`log-${l.type}`}>{l.msg}</span>
                  </div>
                ))}
              </div>
              <div className="progress-bar">
                <div className="progress-fill" style={{ width: `${progress}%` }} />
              </div>
              <div style={{ color: "var(--muted)", fontSize: "0.8rem", marginTop: "1rem" }}>
                Scanning Google Jobs, LinkedIn, Indeed, AngelList
                <span className="dots"><span>.</span><span>.</span><span>.</span></span>
              </div>
            </div>
          )}

          {/* ── Step 3: Results ── */}
          {step === 3 && jobs.length > 0 && (
            <div>
              {summary && (
                <div className="stats-row" style={{ marginBottom: "2rem" }}>
                  <div className="stat-card">
                    <div className="stat-val">{summary.total}</div>
                    <div className="stat-label">Total Found</div>
                  </div>
                  <div className="stat-card">
                    <div className="stat-val">{summary.dedup}</div>
                    <div className="stat-label">After Dedup</div>
                  </div>
                  <div className="stat-card">
                    <div className="stat-val">{summary.scored}</div>
                    <div className="stat-label">AI Scored</div>
                  </div>
                  <div className="stat-card">
                    <div className="stat-val">{jobs.filter(j => (j.score || 0) >= 8).length}</div>
                    <div className="stat-label">Top Matches</div>
                  </div>
                </div>
              )}

              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "1.5rem" }}>
                <div className="section-title" style={{ margin: 0, flex: 1 }}>Top Matching Jobs</div>
                <button className="btn btn-outline" style={{ fontSize: "0.7rem" }} onClick={() => { setStep(0); setJobs([]); setAnalysis(null); setFile(null); setLogs([]); setSummary(null); setProgress(0); }}>
                  ↺ New Search
                </button>
              </div>

              <div className="jobs-list">
                {jobs.map((job, i) => {
                  const score = job.score || job.composite_score || 0;
                  return (
                    <div key={i} className={`job-card ${score >= 8.5 ? "top" : ""}`}>
                      <div>
                        <div style={{ display: "flex", alignItems: "center", gap: "8px", marginBottom: "6px" }}>
                          <span className={`source-badge ${sourceCls(job.source)}`}>{job.source}</span>
                          {job.remote === "Yes" && <span className="meta-tag remote">Remote</span>}
                          {i === 0 && <span className="meta-tag" style={{ color: "var(--accent)", borderColor: "rgba(232,255,71,0.4)" }}>🏆 Best Match</span>}
                        </div>
                        <div className="job-title">{job.title}</div>
                        <div className="job-company">{job.company}</div>
                        <div className="job-meta">
                          {job.location && <span className="meta-tag">📍 {job.location}</span>}
                          {job.salary && <span className="meta-tag">💰 {job.salary}</span>}
                          {job.posted_date && <span className="meta-tag">🕐 {job.posted_date}</span>}
                        </div>
                        {job.reason && <div className="job-reason">{job.reason}</div>}
                        {job.matching_skills && job.matching_skills.length > 0 && (
                          <div style={{ marginTop: "8px", display: "flex", flexWrap: "wrap", gap: "6px" }}>
                            {job.matching_skills.slice(0, 5).map((s, si) => (
                              <span key={si} className="skill-tag" style={{ fontSize: "0.62rem", padding: "2px 8px" }}>{s}</span>
                            ))}
                          </div>
                        )}
                      </div>
                      <div className="score-block">
                        <div className={`score-num ${scoreColor(score)}`}>{score.toFixed(1)}</div>
                        <div className="score-label">Match Score</div>
                        <a href={job.link} target="_blank" rel="noopener noreferrer" className="apply-btn">Apply →</a>
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>
          )}
        </main>
      </div>
    </>
  );
}

// ── Utilities ─────────────────────────────────────────────────────────────────
function sleep(ms) { return new Promise(r => setTimeout(r, ms)); }

function mockAnalysis(filename) {
  return {
    resume_id: 1,
    analysis: {
      skills: ["Python", "FastAPI", "Docker", "AWS", "PostgreSQL", "Claude API", "LangChain", "RAG", "Redis", "TypeScript", "React", "Git"],
      experience_years: 3,
      roles: ["Backend Engineer", "AI Engineer", "Generative AI Developer", "Full Stack Engineer"],
      location: "India",
      seniority: "mid",
      search_queries: [
        "Python FastAPI backend engineer India",
        "AI engineer LLM RAG remote",
        "Generative AI developer India",
        "Claude API engineer backend",
        "FastAPI PostgreSQL developer Bangalore",
        "LLM engineer startup India",
      ],
    },
  };
}

function mockJobResults(analysis) {
  const jobs = [
    { title: "Senior AI Engineer", company: "Sarvam AI", location: "Bangalore", source: "LinkedIn", salary: "₹30–45 LPA", remote: "No", posted_date: "1 day ago", score: 9.3, reason: "Excellent match — Python, FastAPI, and LLM experience align perfectly with the role.", matching_skills: ["Python", "LLM", "FastAPI", "RAG"], link: "#" },
    { title: "Backend Engineer – AI Products", company: "Razorpay", location: "Remote", source: "Google Jobs", salary: "₹25–35 LPA", remote: "Yes", posted_date: "2 days ago", score: 8.7, reason: "Strong backend skills match; Claude API experience is a bonus.", matching_skills: ["Python", "FastAPI", "Docker", "AWS"], link: "#" },
    { title: "Generative AI Developer", company: "OpenAI Partner (India)", location: "Remote", source: "AngelList", salary: "₹20–30 LPA", remote: "Yes", posted_date: "today", score: 8.4, reason: "RAG and LangChain experience directly relevant.", matching_skills: ["RAG", "LangChain", "Claude API"], link: "#" },
    { title: "Python Backend + LLM", company: "Zepto", location: "Mumbai", source: "Indeed", salary: "₹18–28 LPA", remote: "No", posted_date: "3 days ago", score: 7.9, reason: "Good Python and PostgreSQL match; LLM not primary focus.", matching_skills: ["Python", "PostgreSQL", "Redis"], link: "#" },
    { title: "Full Stack Engineer", company: "Postman", location: "Bangalore", source: "LinkedIn", salary: "₹22–32 LPA", remote: "No", posted_date: "1 week ago", score: 7.2, reason: "React + FastAPI experience matches, AI skills underutilized.", matching_skills: ["React", "TypeScript", "FastAPI"], link: "#" },
  ];

  return {
    total_found: 38,
    after_dedup: 31,
    scored: jobs.length,
    jobs,
  };
}
