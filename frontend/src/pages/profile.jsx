import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import "bootstrap/dist/css/bootstrap.min.css";
import Navbar from "../components/navbar";
import { API_URL } from "../config";
import { apiFetch } from "../utils/api";

function Profile() {
  const [user, setUser] = useState(null);
  const [profile, setProfile] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const storedUser = localStorage.getItem("user");

    if (!storedUser) {
      setLoading(false);
      return;
    }

    try {
      const userData = JSON.parse(storedUser);
      setUser(userData);

      const userId = userData.id || userData.user_id;

      if (!userId) {
        setLoading(false);
        return;
      }

      Promise.all([
        apiFetch(`${API_URL}/users/${userId}`),
        apiFetch(`${API_URL}/profiles/${userId}`),
      ])
        .then(async ([userResponse, profileResponse]) => {
          const userData = userResponse.ok
            ? await userResponse.json()
            : null;

          const profileData = profileResponse.ok
            ? await profileResponse.json()
            : null;

          setUser(userData || userData);
          setProfile(profileData);
        })
        .catch((error) => {
          console.error("Error loading profile:", error);
        })
        .finally(() => {
          setLoading(false);
        });
    } catch (error) {
      console.error("Invalid user data:", error);
      setLoading(false);
    }
  }, []);

  const displayUser = user || {};
  const displayProfile = profile || {};

  const getInitial = (name) => {
    return name ? name.charAt(0).toUpperCase() : "U";
  };

  if (loading) {
    return (
      <>
        <Navbar user={user} />

        <div className="container py-5 text-center">
          <div className="spinner-border text-primary"></div>
          <p className="mt-3">Loading profile...</p>
        </div>
      </>
    );
  }

  return (
    <div className="min-vh-100 bg-light">
      <Navbar user={user} />

      <div className="container py-5">

        {/* Header */}
        <div className="d-flex justify-content-between align-items-center mb-4">
          <div>
            <h2 className="fw-bold mb-1">My Profile</h2>
            <p className="text-muted mb-0">
              Manage your personal and professional information
            </p>
          </div>

          <Link
            to="/profile-setup"
            className="btn btn-primary"
          >
            Edit Profile
          </Link>
        </div>

        {/* Profile Header Card */}
        <div className="card border-0 shadow-sm mb-4">
          <div className="card-body p-4">
            <div className="d-flex align-items-center">

              <div
                className="rounded-circle bg-primary text-white d-flex align-items-center justify-content-center me-4"
                style={{
                  width: "90px",
                  height: "90px",
                  fontSize: "36px",
                  fontWeight: "600",
                }}
              >
                {getInitial(displayUser.name)}
              </div>

              <div>
                <h3 className="fw-bold mb-1">
                  {displayUser.name || "Your Name"}
                </h3>

                <p className="text-muted mb-1">
                  {displayUser.email || "Email not available"}
                </p>

                <span className="badge bg-primary">
                  {displayProfile.role || displayUser.role || "Candidate"}
                </span>
              </div>

            </div>
          </div>
        </div>

        <div className="row g-4">

          {/* Personal Information */}
          <div className="col-lg-6">
            <div className="card border-0 shadow-sm h-100">
              <div className="card-body p-4">

                <h5 className="fw-bold mb-4">
                  <i className="bi bi-person me-2"></i>
                  Personal Information
                </h5>

                <InfoRow
                  label="Full Name"
                  value={displayUser.name}
                />

                <InfoRow
                  label="Email"
                  value={displayUser.email}
                />

                <InfoRow
                  label="Phone"
                  value={
                    displayProfile.phone ||
                    displayUser.phone ||
                    "Not provided"
                  }
                />

                <InfoRow
                  label="Location"
                  value={
                    displayProfile.location ||
                    displayUser.location ||
                    "Not provided"
                  }
                />

              </div>
            </div>
          </div>

          {/* Professional Information */}
          <div className="col-lg-6">
            <div className="card border-0 shadow-sm h-100">
              <div className="card-body p-4">

                <h5 className="fw-bold mb-4">
                  Professional Information
                </h5>

                <InfoRow
                  label="Experience"
                  value={
                    displayProfile.experience ||
                    "Not provided"
                  }
                />

                <InfoRow
                  label="Education"
                  value={
                    displayProfile.education ||
                    "Not provided"
                  }
                />

                <InfoRow
                  label="Skills"
                  value={
                    displayProfile.skills
                      ? Array.isArray(displayProfile.skills)
                        ? displayProfile.skills.join(", ")
                        : displayProfile.skills
                      : "Not provided"
                  }
                />

                <InfoRow
                  label="Job Preference"
                  value={
                    displayProfile.job_preference ||
                    "Not provided"
                  }
                />

              </div>
            </div>
          </div>

          {/* Resume */}
          <div className="col-12">
            <div className="card border-0 shadow-sm">
              <div className="card-body p-4">

                <div className="d-flex justify-content-between align-items-center">

                  <div>
                    <h5 className="fw-bold mb-1">
                      Resume
                    </h5>

                    <p className="text-muted mb-0">
                      Your uploaded resume
                    </p>
                  </div>

                  {displayProfile.resume_file ? (
                    <a
                      href={`${API_URL}/${displayProfile.resume_file}`}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="btn btn-outline-primary"
                    >
                      View Resume
                    </a>
                  ) : (
                    <Link
                      to="/upload-resume"
                      className="btn btn-primary"
                    >
                      Upload Resume
                    </Link>
                  )}

                </div>

              </div>
            </div>
          </div>

        </div>

      </div>
    </div>
  );
}

function InfoRow({ label, value }) {
  return (
    <div className="mb-3">
      <small className="text-muted d-block">
        {label}
      </small>

      <div className="fw-semibold">
        {value || "Not provided"}
      </div>
    </div>
  );
}

export default Profile;