import { useCallback, useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import Navbar from "../components/navbar";
import { applicationRequest, statusLabel, statusColor, displayDate } from "../utils/applications";

export default function MyApplications() {
  const navigate=useNavigate();
  const [rows,setRows]=useState([]), [user,setUser]=useState(null), [offset,setOffset]=useState(0);
  const [loading,setLoading]=useState(true), [busy,setBusy]=useState(false), [error,setError]=useState("");
  const load=useCallback(async(page=0,signal)=>{
    setLoading(true);setError("");
    try {
      const me=await applicationRequest("/auth/me",{signal});
      if(me.role!=="candidate") {navigate(`/recruiter/dashboard/${me.user_id}`,{replace:true});return;}
      const items=await applicationRequest(`/applications/me?offset=${page}`,{signal});
      if(!signal?.aborted){setUser(me);setRows(items);setOffset(page);}
    }catch(e){if(signal?.aborted)return;if(e.status===401)navigate("/login",{replace:true});else {setRows([]);setError(e.message);}}
    finally{if(!signal?.aborted)setLoading(false);}
  },[navigate]);
  useEffect(()=>{const c=new AbortController();load(0,c.signal);return()=>c.abort();},[load]);
  async function withdraw(id){
    if(!window.confirm("Withdraw this application? You cannot apply to this same listing again."))return;
    setBusy(true);setError("");try{await applicationRequest(`/applications/me/${id}/withdraw`,{method:"PUT"});await load(offset);}catch(e){if(e.status===401)navigate("/login");else setError(e.message);}finally{setBusy(false);}
  }
  return <div className="bg-light min-vh-100"><Navbar user={user}/><main className="container py-5">
    <div className="d-flex justify-content-between flex-wrap align-items-center mb-4"><div><h1 className="fw-bold">My Applications</h1><p className="text-muted mb-0">Track your applications and interview invitations.</p></div><Link className="btn btn-primary" to="/jobs">Explore jobs</Link></div>
    {error && <div className="alert alert-danger" role="alert">{error}</div>}
    <button className="btn btn-outline-secondary mb-3" disabled={loading||busy} onClick={()=>load(offset)}>Refresh</button>
    {loading ? <p role="status">Loading applications…</p> : !error && !rows.length ? <div className="card p-5 text-center">No applications on this page.</div> : <div className="row g-3">{rows.map(a=><div className="col-md-6" key={a.id}><article className="card border-0 shadow-sm rounded-4 p-4 h-100"><div className="d-flex justify-content-between gap-2"><div><h5 className="fw-bold">{a.title}</h5><p className="text-muted">{a.company} · {a.location}</p></div><span className={`badge text-bg-${statusColor[a.status]||"secondary"} align-self-start`}>{statusLabel[a.status]||a.status}</span></div><p className="small">Applied: {displayDate(a.applied_at)}</p>{a.interview_at && <div className="alert alert-info"><strong>Interview: {displayDate(a.interview_at)}</strong><div style={{whiteSpace:"pre-wrap",overflowWrap:"anywhere"}}>{a.interview_details}</div></div>}{["APPLIED","SHORTLISTED","INTERVIEW"].includes(a.status)&&<button disabled={busy} className="btn btn-outline-danger btn-sm align-self-start" onClick={()=>withdraw(a.id)}>Withdraw application</button>}</article></div>)}</div>}
    <div className="d-flex gap-2 mt-4"><button className="btn btn-outline-secondary" disabled={offset===0||loading||busy} onClick={()=>load(Math.max(0,offset-50))}>Previous</button><button className="btn btn-outline-secondary" disabled={rows.length<50||loading||busy} onClick={()=>load(offset+50)}>Next</button></div>
  </main></div>;
}
