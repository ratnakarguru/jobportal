import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { getAccessToken } from "../utils/api";
import { applicationRequest, jsonRequest } from "../utils/applications";

export default function ApplyButton({ jobId }) {
  const navigate = useNavigate();
  const [busy,setBusy] = useState(false);
  const [done,setDone] = useState(false);
  const [error,setError] = useState("");
  async function apply() {
    if (!getAccessToken()) { navigate("/login"); return; }
    if (!window.confirm("Apply for this job? The recruiter will be able to review your name, email, location, skills and current uploaded resume. If you replace your resume later, they can view the updated version. You may withdraw an active application.")) return;
    setBusy(true); setError("");
    try {
      await applicationRequest(`/applications/${jobId}`,jsonRequest("POST",{consent:true}));
      setDone(true);
    } catch (err) {
      if (err.status === 401) navigate("/login",{replace:true});
      else setError(err.message);
    } finally { setBusy(false); }
  }
  return <div className="d-flex flex-column align-items-end gap-2">
    <button type="button" className="btn btn-success px-4 rounded-3 fw-bold" disabled={busy || done} onClick={apply}>{busy ? "Submitting…" : done ? "Application submitted" : "Submit Application"}</button>
    {error && <small className="text-danger" role="alert">{error}</small>}
    {done && <button type="button" className="btn btn-link btn-sm" onClick={()=>navigate("/my-applications")}>Track application</button>}
  </div>;
}
