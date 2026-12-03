import { useCallback, useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { FiGrid, FiBriefcase, FiPlus, FiUsers, FiSettings, FiLogOut, FiCheckCircle, FiArchive, FiEdit2, FiRefreshCw } from "react-icons/fi";
import { API_URL } from "../config";
import { apiFetch, logout } from "../utils/api";
import "./rec_dashboard.css";

const fields = [
  ["title", "Job title", 150, true], ["location", "Location", 150, true],
  ["salary", "Salary range", 100], ["experience", "Experience", 100],
  ["qualification", "Qualification", 200], ["skills", "Skills (comma-separated)", 2000],
  ["description", "Job description", 10000, true, true],
  ["responsibilities", "Responsibilities (comma-separated)", 4000, false, true],
  ["benefits", "Benefits (comma-separated)", 2000, false, true],
  ["company_about", "About the company", 4000, false, true],
];
const emptyJob = () => Object.fromEntries(fields.map(([key]) => [key, ""]));

async function request(path, options = {}) {
  const response = await apiFetch(`${API_URL}${path}`, options);
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    const message = Array.isArray(data.detail)
      ? data.detail.map(item => item.msg).join("; ")
      : data.detail || `Request failed (${response.status})`;
    throw Object.assign(new Error(message), { status: response.status });
  }
  return data;
}

export default function RecruiterDashboard() {
  const navigate = useNavigate();
  const [data, setData] = useState(null);
  const [jobs, setJobs] = useState([]);
  const [offset, setOffset] = useState(0);
  const [tab, setTab] = useState("overview");
  const [form, setForm] = useState(emptyJob);
  const [editId, setEditId] = useState(null);
  const [busy, setBusy] = useState(false);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  const load = useCallback(async (page = 0, signal) => {
    setLoading(true);
    setError("");
    try {
      const [summary, listings] = await Promise.all([
        request("/recruiter/dashboard", { signal }),
        request(`/recruiter/jobs?offset=${page}`, { signal }),
      ]);
      if (signal?.aborted) return;
      setData(summary); setJobs(listings); setOffset(page);
    } catch (err) {
      if (signal?.aborted || err.name === "AbortError") return;
      if (err.status === 401) navigate("/login", { replace: true });
      else { setData(null); setJobs([]); setError(err.message); }
    } finally { if (!signal?.aborted) setLoading(false); }
  }, [navigate]);

  useEffect(() => {
    const controller = new AbortController();
    load(0, controller.signal);
    return () => controller.abort();
  }, [load]);

  function openForm(job = null) {
    setEditId(job?.id ?? null);
    setForm(job ? Object.fromEntries(fields.map(([key]) => [key, job[key] ?? ""])) : emptyJob());
    setError(""); setNotice(""); setTab("form");
  }

  async function saveJob(event) {
    event.preventDefault(); setBusy(true); setError(""); setNotice("");
    try {
      const payload = Object.fromEntries(Object.entries(form).map(([key, value]) => [key, value.trim()]));
      const result = await request(editId ? `/recruiter/jobs/${editId}` : "/recruiter/jobs", {
        method: editId ? "PUT" : "POST",
        headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload),
      });
      setNotice(result.message); setTab("jobs"); await load(0);
    } catch (err) {
      if (err.status === 401) navigate("/login", { replace: true });
      else setError(err.message);
    } finally { setBusy(false); }
  }

  async function toggleJob(job) {
    const status = job.status === "OPEN" ? "CLOSED" : "OPEN";
    if (!window.confirm(`${status === "CLOSED" ? "Close" : "Reopen"} ${job.title}?`)) return;
    setBusy(true); setError(""); setNotice("");
    try {
      const result = await request(`/recruiter/jobs/${job.id}/status`, {
        method: "PUT", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ status }),
      });
      setNotice(result.message); await load(offset);
    } catch (err) {
      if (err.status === 401) navigate("/login", { replace: true });
      else setError(err.message);
    } finally { setBusy(false); }
  }

  async function signOut() {
    try { await logout(); } finally { navigate("/login", { replace: true }); }
  }

  const nav = [["overview", "Overview", FiGrid], ["jobs", "My jobs", FiBriefcase], ["applicants", "Applicants", FiUsers], ["company", "Company profile", FiSettings]];
  const profile = data?.profile;
  const stats = data?.stats;

  return (
    <div className="rd-shell">
      <aside className="rd-sidebar">
        <div className="rd-brand">Work<span>line</span><small>EMPLOYER CONSOLE</small></div>
        <button className="rd-post btn" onClick={() => openForm()} disabled={!data || busy}><FiPlus /> Post a job</button>
        <nav aria-label="Recruiter navigation">
          {nav.map(([key, title, Icon]) => <button key={key} disabled={busy} className={`rd-nav ${tab === key ? "active" : ""}`} onClick={() => {setTab(key); setError(""); setNotice("");}}><Icon /> {title}</button>)}
        </nav>
        <div className="rd-sidebar-bottom">
          {profile && <Link className="rd-nav" to={`/settings/${profile.user_id}`}><FiSettings /> Account settings</Link>}
          <button className="rd-nav" onClick={signOut}><FiLogOut /> Sign out</button>
        </div>
      </aside>
      <main className="rd-main">
        <header className="rd-header"><div><div className="rd-eyebrow">HIRING WORKSPACE</div><h1>Recruiter dashboard</h1></div><div className="rd-account"><div className="rd-avatar">{profile?.company_name?.slice(0, 2).toUpperCase() || "WL"}</div><div><strong>{profile?.company_name || "Workline"}</strong><small>{profile?.contact_name || "Recruiter"}</small></div></div></header>
        {error && <div role="alert" className="alert alert-danger">{error}</div>}
        {notice && <div role="status" className="alert alert-success">{notice}</div>}
        {loading && <div className="rd-panel" role="status">Loading dashboard…</div>}
        {!loading && !data && <div className="rd-panel"><h2>Dashboard unavailable</h2><p>Unable to load your recruiter account.</p><button className="btn btn-outline-secondary" onClick={() => load(0)}>Retry</button> <Link to="/login" className="btn btn-link">Sign in</Link></div>}
        {!loading && data && <>
          {tab === "overview" && <>
            <section className="rd-hero"><div><div className="rd-eyebrow">YOUR RECRUITING HUB</div><h2>Welcome, {profile.contact_name}.</h2><p>Find the right talent and manage your hiring in one place.</p></div><button className="btn btn-light" onClick={() => openForm()}><FiPlus /> Create job</button></section>
            <section className="rd-stats" aria-label="Job statistics">
              {[["Total posted jobs", stats.total, FiBriefcase], ["Active jobs", stats.active, FiCheckCircle], ["Closed jobs", stats.closed, FiArchive]].map(([label, value, Icon]) => <article className="rd-panel rd-stat" key={label}><div className="rd-stat-icon"><Icon /></div><div><small>{label}</small><strong>{value}</strong></div></article>)}
            </section>
          </>}
          {(tab === "overview" || tab === "jobs") && <section className="rd-panel"><div className="rd-section-head"><div><h2>{tab === "overview" ? "Recent job postings" : "My job postings"}</h2><p>Manage the vacancies owned by your account.</p></div><button className="btn btn-outline-secondary" disabled={busy} onClick={() => load(offset)}><FiRefreshCw /> Refresh</button></div>
            {jobs.length === 0 ? <div className="rd-empty"><FiBriefcase size={32}/><h3>No jobs on this page</h3><p>Publish your first vacancy to start hiring.</p><button className="btn btn-primary" onClick={() => openForm()}>Post a job</button></div> : <div className="table-responsive"><table className="table align-middle rd-table"><thead><tr><th>Job title</th><th>Location</th><th>Status</th><th>Actions</th></tr></thead><tbody>{jobs.map(job => <tr key={job.id}><td><strong>{job.title}</strong><small>{job.company}</small></td><td>{job.location}</td><td><span className={`rd-status ${job.status === "OPEN" ? "open" : "closed"}`}>{job.status === "OPEN" ? "Active" : "Closed"}</span></td><td><div className="d-flex gap-2 flex-wrap"><button className="btn btn-sm btn-outline-secondary" disabled={busy} onClick={() => openForm(job)}><FiEdit2 /> Edit</button><button className="btn btn-sm btn-outline-secondary" disabled={busy} onClick={() => toggleJob(job)}>{job.status === "OPEN" ? "Close" : "Reopen"}</button></div></td></tr>)}</tbody></table></div>}
            <div className="d-flex justify-content-between align-items-center"><small className="text-muted">{stats.total} total jobs</small><div className="d-flex gap-2"><button className="btn btn-sm btn-outline-secondary" disabled={offset === 0 || busy} onClick={() => load(Math.max(0, offset - 50))}>Previous</button><button className="btn btn-sm btn-outline-secondary" disabled={offset + 50 >= stats.total || busy} onClick={() => load(offset + 50)}>Next</button></div></div>
          </section>}
          {tab === "form" && <section className="rd-panel"><div className="rd-section-head"><div><h2>{editId ? "Edit job" : "Post a new job"}</h2><p>Company: {profile.company_name}</p></div></div><form onSubmit={saveJob}><div className="row g-3">{fields.map(([key, label, maxLength, required, multiline]) => <div className={multiline ? "col-12" : "col-md-6"} key={key}><label className="form-label" htmlFor={`rd-${key}`}>{label}{required ? " *" : ""}</label>{multiline ? <textarea id={`rd-${key}`} className="form-control" rows={4} maxLength={maxLength} required={required} value={form[key]} onChange={e => setForm(old => ({...old, [key]: e.target.value}))} /> : <input id={`rd-${key}`} className="form-control" maxLength={maxLength} required={required} value={form[key]} onChange={e => setForm(old => ({...old, [key]: e.target.value}))} />}</div>)}</div><div className="mt-4 d-flex gap-2"><button className="btn btn-primary" disabled={busy} type="submit">{busy ? "Saving…" : editId ? "Save changes" : "Publish job"}</button><button type="button" disabled={busy} className="btn btn-outline-secondary" onClick={() => setTab("jobs")}>Cancel</button></div></form></section>}
          {tab === "company" && <section className="rd-panel"><h2>Company profile</h2><p className="text-muted">Information from your recruiter registration.</p><dl className="row mb-0">{[["Company", profile.company_name], ["Contact person", profile.contact_name], ["Designation", profile.designation], ["Website", profile.company_website], ["Email", profile.email]].map(([label, value]) => <div className="col-md-6 mb-3" key={label}><dt>{label}</dt><dd>{value || "Not provided"}</dd></div>)}</dl><small className="text-muted">Company profile editing is not yet available.</small></section>}
          {tab === "applicants" && <section className="rd-panel rd-empty"><FiUsers size={32}/><h2>Applicant management</h2><p>This module is not yet connected. Candidate applications and interview scheduling will be added in the next phase.</p></section>}
        </>}
      </main>
    </div>
  );
}
