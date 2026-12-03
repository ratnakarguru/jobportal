import { useState } from "react";
import { useNavigate } from "react-router-dom";
import "bootstrap/dist/css/bootstrap.min.css";
import { API_URL } from "../config";
import { apiFetch } from "../utils/api";

function RegisterRecruiter() {
  const [companyName, setCompanyName] = useState("");
  const [contactName, setContactName] = useState("");
  const [designation, setDesignation] = useState("");
  const [companyWebsite, setCompanyWebsite] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);

  const navigate = useNavigate();

  async function createRecruiter(e) {
    e.preventDefault();
    if (!companyName || !contactName || !email || !password) {
      alert("Please fill in all required fields.");
      return;
    }

    setLoading(true);
    const recruiterData = {
      company_name: companyName,
      contact_name: contactName,
      designation,
      company_website: companyWebsite,
      email,
      password,
      role: "recruiter",
    };

    try {
      const response = await apiFetch(
        `${API_URL}/recruiters`,
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(recruiterData),
        });

      if (!response.ok) throw new Error("Failed to create recruiter account.");

      alert("Recruiter Account Created Successfully!");
      setCompanyName("");
      setContactName("");
      setDesignation("");
      setCompanyWebsite("");
      setEmail("");
      setPassword("");

      navigate("/login");

    } catch (error) {
      alert("Something went wrong connecting to the server.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="container-fluid min-vh-100 p-0" style={{ fontFamily: "'Inter', sans-serif" }}>
      <div className="row g-0 min-vh-100">

        {/* LEFT PANEL: Branding & Visual Value (Hidden on Mobile) */}
        <div
          className="col-lg-6 d-none d-lg-flex flex-column justify-content-between p-5 text-white"
          style={{
            background: "linear-gradient(135deg, #1f5f4e 0%, #2b5876 100%)",
          }}
        >
          {/* Top Brand Mark */}
          <div className="d-flex align-items-center">
            <span className="fw-bold fs-3 text-white tracking-tight">Work</span>
            <span className="fw-bold fs-3 text-opacity-75" style={{ color: "#38bdf8" }}>line</span>
            <span className="badge bg-white bg-opacity-10 text-white ms-2 px-2 py-1 rounded-pill small fw-semibold">
              For Employers
            </span>
          </div>

          {/* Middle Value Pitch Text */}
          <div className="my-auto" style={{ maxWidth: "500px" }}>
            <span className="badge bg-white bg-opacity-10 text-white mb-3 px-3 py-2 rounded-pill fw-semibold text-uppercase tracking-wider">
              Hire Smarter
            </span>
            <h1 className="display-4 fw-bold mb-3 tracking-tight">
              Find your next great hire.
            </h1>
            <p className="fs-5 text-white-50 lh-base">
              Post openings, screen candidates with our parsing engine, and manage your entire pipeline from one dashboard.
            </p>
          </div>

          {/* Base Brand Footer Annotation */}
          <div className="small opacity-50">
            &copy; {new Date().getFullYear()} Workline Inc. All rights reserved.
          </div>
        </div>

        {/* RIGHT PANEL: Interactive Registration Entry Sheet Form */}
        <div className="col-lg-6 d-flex align-items-center justify-content-center bg-white px-4 py-5">
          <div className="w-100" style={{ maxWidth: "440px" }}>

            {/* Fallback Mobile Header Branding Component */}
            <div className="text-center mb-4 d-block d-lg-none">
              <span className="fw-bold h2 text-dark tracking-tight">Work</span>
              <span className="fw-bold h2 text-primary tracking-tight">line</span>
              <p className="text-muted small mt-1">Create your employer profile</p>
            </div>

            {/* Core Header Elements */}
            <div className="mb-4">
              <h2 className="fw-bold text-dark tracking-tight mb-1">Create Recruiter Account</h2>
              <p className="text-muted small">Set up your company profile to start posting jobs</p>
            </div>

            <form onSubmit={createRecruiter}>

              {/* Company Name Field */}
              <div className="mb-3">
                <label className="form-label small fw-bold text-secondary text-uppercase tracking-wider">
                  Company Name
                </label>
                <input
                  type="text"
                  placeholder="Acme Corp"
                  value={companyName}
                  onChange={(e) => setCompanyName(e.target.value)}
                  className="form-control form-control-lg border-2 bg-light bg-opacity-25 shadow-none rounded-3 fs-6"
                  required
                />
              </div>

              {/* Contact Person Name Field */}
              <div className="mb-3">
                <label className="form-label small fw-bold text-secondary text-uppercase tracking-wider">
                  Contact Person Name
                </label>
                <input
                  type="text"
                  placeholder="Jane Smith"
                  value={contactName}
                  onChange={(e) => setContactName(e.target.value)}
                  className="form-control form-control-lg border-2 bg-light bg-opacity-25 shadow-none rounded-3 fs-6"
                  required
                />
              </div>

              {/* Designation Field */}
              <div className="mb-3">
                <label className="form-label small fw-bold text-secondary text-uppercase tracking-wider">
                  Designation
                </label>
                <input
                  type="text"
                  placeholder="HR Manager"
                  value={designation}
                  onChange={(e) => setDesignation(e.target.value)}
                  className="form-control form-control-lg border-2 bg-light bg-opacity-25 shadow-none rounded-3 fs-6"
                />
              </div>

              {/* Company Website Field */}
              <div className="mb-3">
                <label className="form-label small fw-bold text-secondary text-uppercase tracking-wider">
                  Company Website
                </label>
                <input
                  type="url"
                  placeholder="https://acme.com"
                  value={companyWebsite}
                  onChange={(e) => setCompanyWebsite(e.target.value)}
                  className="form-control form-control-lg border-2 bg-light bg-opacity-25 shadow-none rounded-3 fs-6"
                />
              </div>

              {/* Electronic Mail Parameter Field */}
              <div className="mb-3">
                <label className="form-label small fw-bold text-secondary text-uppercase tracking-wider">
                  Work Email Address
                </label>
                <input
                  type="email"
                  placeholder="jane@acme.com"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  className="form-control form-control-lg border-2 bg-light bg-opacity-25 shadow-none rounded-3 fs-6"
                  required
                />
              </div>

              {/* Security Key Credentials Field */}
              <div className="mb-4">
                <label className="form-label small fw-bold text-secondary text-uppercase tracking-wider">
                  Password
                </label>
                <input
                  type="password"
                  placeholder="••••••••"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  className="form-control form-control-lg border-2 bg-light bg-opacity-25 shadow-none rounded-3 fs-6"
                  required
                />
              </div>

              {/* Operation Process Execution Action Button */}
              <button
                type="submit"
                disabled={loading}
                className={`btn w-100 py-2.5 rounded-3 fw-bold shadow-sm d-flex align-items-center justify-content-center transition-all ${
                  loading ? 'btn-secondary text-white-50' : 'btn-success'
                }`}
              >
                {loading ? (
                  <>
                    <span className="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span>
                    Provisioning Employer Profile...
                  </>
                ) : (
                  <>
                    Register as Recruiter <i className="bi bi-briefcase ms-2"></i>
                  </>
                )}
              </button>
            </form>

            {/* Split Account View Routing Core Navigation Link Elements */}
            <div className="text-center mt-4 pt-4 border-top">
              <p className="text-muted small mb-0">
                Already have an account?{" "}
                <button
                  onClick={() => navigate("/login")}
                  className="btn btn-link text-decoration-none small fw-bold p-0 ms-1 align-baseline"
                >
                  Login here
                </button>
              </p>
              <p className="text-muted small mb-0 mt-2">
                Looking for a job instead?{" "}
                <button
                  onClick={() => navigate("/register")}
                  className="btn btn-link text-decoration-none small fw-bold p-0 ms-1 align-baseline"
                >
                  Candidate signup
                </button>
              </p>
            </div>

          </div>
        </div>

      </div>
    </div>
  );
}

export default RegisterRecruiter;