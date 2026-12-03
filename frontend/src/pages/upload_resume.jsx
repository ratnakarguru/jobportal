import { useEffect, useState } from "react";
import { useLocation, useNavigate, useParams } from "react-router-dom";
import "bootstrap/dist/css/bootstrap.min.css";
import { API_URL } from "../config";
import { apiFetch } from "../utils/api";
import { extractPdfText } from "../utils/pdfParser";

function UploadResume() {
  const location = useLocation();
  const navigate = useNavigate();
  const { userId: routeUserId } = useParams();

  const role = location.state?.role || "candidate";

  const [file, setFile] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [uploaded, setUploaded] = useState(false);
  const [error, setError] = useState("");

  // Get user ID once
  const userId = routeUserId || localStorage.getItem("user_id");

  useEffect(() => {
    const storedUserId = localStorage.getItem("user_id");
    if (!storedUserId || storedUserId !== routeUserId) {
      navigate("/login", { replace: true });
    }
  }, [navigate, routeUserId]);

  const handleFileChange = (e) => {
    setError("");
    setUploaded(false);

    if (e.target.files && e.target.files[0]) {
      const selectedFile = e.target.files[0];

      // Candidate resume validation
      if (role === "candidate") {
        if (selectedFile.type !== "application/pdf") {
          setError("Please select a PDF resume.");
          setFile(null);
          return;
        }

        if (selectedFile.size > 5 * 1024 * 1024) {
          setError("Resume size must be less than 5MB.");
          setFile(null);
          return;
        }
      }

      setFile(selectedFile);
    }
  };

  const handleUpload = async () => {
    if (!file) {
      setError("Please select a file first.");
      return;
    }

    if (!userId) {
      setError("Session expired. Please log in again.");
      return;
    }

    setUploading(true);
    setError("");

    const formData = new FormData();

    formData.append("file", file);

    try {
      const resumeText = await extractPdfText(file);
      formData.append("resume_text", resumeText);

      const res = await apiFetch(
        `${API_URL}/resume/${userId}`,
        {
          method: "POST",
          body: formData,
        }
      );

      const data = await res.json();

      if (res.ok) {
        setUploaded(true);
      } else {
        setError(
          data.detail || "Upload failed. Please try again."
        );
      }
    } catch (err) {
      console.error(err);
      setError(
        "Unable to connect to the server. Please make sure FastAPI is running."
      );
    } finally {
      setUploading(false);
    }
  };

  const handleCompleteSetup = () => {
    if (!userId) {
      setError("Session expired. Please log in again.");
      return;
    }

    // Navigate to dashboard
    navigate(`/dashboard/${userId}`);
  };

  return (
    <div className="min-vh-100 bg-light d-flex justify-content-center align-items-center py-5">

      <div
        className="card shadow-lg border-0 p-4 p-md-5 w-100"
        style={{
          maxWidth: "550px",
          borderRadius: "12px",
        }}
      >

        {/* Header */}
        <div className="text-center mb-4">

          <span className="badge bg-primary bg-opacity-10 text-primary mb-2 px-3 py-2 rounded-pill text-uppercase">
            Final Step
          </span>

          <h3 className="fw-bold text-dark">
            {role === "candidate"
              ? "Upload your Resume"
              : "Upload Company Logo"}
          </h3>

          <p className="text-muted">
            {role === "candidate"
              ? "A complete profile increases your chances of getting hired."
              : "Help candidates recognize your brand on job postings."}
          </p>

        </div>

        {/* Drop Zone */}
        <div
          className="position-relative p-5 text-center bg-light rounded-4 mb-3"
          style={{
            border: "2px dashed #cbd5e1",
          }}
        >

          <input
            type="file"
            className="position-absolute top-0 start-0 w-100 h-100 opacity-0"
            style={{ cursor: "pointer" }}
            onChange={handleFileChange}
            accept={
              role === "candidate"
                ? ".pdf"
                : ".jpg,.png,.svg"
            }
            disabled={uploading}
          />

          <div
            className="text-primary mb-3"
            style={{ fontSize: "2.5rem" }}
          >
            {role === "candidate" ? "📄" : "🖼️"}
          </div>

          {file ? (
            <div>

              <h6 className="fw-bold text-dark mb-1">
                {file.name}
              </h6>

              <small className="text-muted">
                {(file.size / (1024 * 1024)).toFixed(2)} MB
              </small>

            </div>
          ) : (
            <div>

              <h6 className="fw-bold text-dark mb-1">
                Click to upload or drag and drop
              </h6>

              <small className="text-muted">
                {role === "candidate"
                  ? "PDF only · Max 5MB"
                  : "SVG, PNG, JPG · Max 2MB"}
              </small>

            </div>
          )}

        </div>

        {/* Error */}
        {error && (
          <div
            className="alert alert-danger py-2 px-3 mb-3 rounded-3"
            style={{ fontSize: "0.85rem" }}
          >
            ⚠ {error}
          </div>
        )}

        {/* Success */}
        {uploaded && (
          <div
            className="alert alert-success py-2 px-3 mb-3 rounded-3 d-flex align-items-center gap-2"
            style={{ fontSize: "0.85rem" }}
          >
            <span>✅</span>

            <span>
              <strong>{file?.name}</strong>{" "}
              uploaded successfully!
            </span>
          </div>
        )}

        {/* Buttons */}
        <div className="d-flex gap-3 mt-2">

          {/* Back */}
          <button
            onClick={() => navigate(-1)}
            className="btn btn-light fw-bold w-50"
            disabled={uploading}
          >
            Back
          </button>

          {/* Upload / Complete */}
          {!uploaded ? (

            <button
              onClick={handleUpload}
              className="btn btn-primary fw-bold w-100 shadow-sm d-flex justify-content-center align-items-center gap-2"
              disabled={!file || uploading}
            >

              {uploading ? (
                <>
                  <span
                    className="spinner-border spinner-border-sm"
                    role="status"
                  />

                  Uploading...
                </>
              ) : (
                "Upload Resume"
              )}

            </button>

          ) : (

            <button
              onClick={handleCompleteSetup}
              className="btn btn-success fw-bold w-100 shadow-sm"
            >
              ✓ Complete Setup
            </button>

          )}

        </div>

      </div>

    </div>
  );
}

export default UploadResume;