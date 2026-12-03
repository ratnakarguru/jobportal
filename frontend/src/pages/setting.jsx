
import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import "bootstrap/dist/css/bootstrap.min.css";
import Navbar from "../components/navbar";
import { getStoredUserId } from "../utils/routing";
import {
  logout,
  apiFetch,
  clearSession
} from "../utils/api";

import { API_URL } from "../config";

function Settings() {
  const navigate = useNavigate();
  const { userId: routeUserId } = useParams();

  const [notifications, setNotifications] = useState(true);
  const [jobAlerts, setJobAlerts] = useState(true);
  const [showProfile, setShowProfile] = useState(true);

  const [currentPassword, setCurrentPassword] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [deletePassword, setDeletePassword] = useState("");
  const [deleting, setDeleting] = useState(false);

  const [user, setUser] = useState(null);

  useEffect(() => {
    const storedUserId = getStoredUserId();
    if (!routeUserId || routeUserId !== storedUserId) {
      navigate("/login", { replace: true });
      return;
    }

    const storedUser = localStorage.getItem("user");
    if (storedUser) {
      try {
        setUser(JSON.parse(storedUser));
      } catch {
        localStorage.removeItem("user");
      }
    }
  }, [navigate, routeUserId]);

 
const handlePasswordChange = async (e) => {
  e.preventDefault();

  if (!currentPassword || !newPassword || !confirmPassword) {
    alert("Please fill all password fields.");
    return;
  }

  if (newPassword !== confirmPassword) {
    alert("Passwords do not match.");
    return;
  }

  if (newPassword.length < 15 || newPassword.length > 128) {
    alert("Password must contain 15–128 characters.");
    return;
  }

  if (currentPassword === newPassword) {
    alert("Choose a different password.");
    return;
  }

  try {
    const response = await apiFetch(
      `${API_URL}/auth/change-password`,
      {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify({
          current_password: currentPassword,
          new_password: newPassword
        })
      }
    );

    const data = await response.json();

    if (!response.ok) {
      alert(
        typeof data.detail === "string"
          ? data.detail
          : "Unable to change password."
      );
      return;
    }

    clearSession();

    setCurrentPassword("");
    setNewPassword("");
    setConfirmPassword("");

    alert("Password changed successfully. Please log in again.");

    navigate("/login", { replace: true });

  } catch (error) {
    alert("Unable to change password. Please try again.");
  }
};


  const handleLogout = async () => {
    try {
      await logout();
    } finally {
      navigate("/login");
    }
  };

  const handleDeleteAccount = async () => {
    if (!deletePassword) {
      alert("Enter your current password.");
      return;
    }

    if (!window.confirm(
      "Permanently delete your account? This cannot be undone."
    )) {
      return;
    }

    setDeleting(true);

    try {
      const response = await apiFetch(
        `${API_URL}/auth/delete-account`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json"
          },
          body: JSON.stringify({
            password: deletePassword
          })
        }
      );

      const data = await response.json();

      if (!response.ok) {
        alert(
          typeof data.detail === "string"
            ? data.detail
            : "Account deletion failed."
        );
        return;
      }

      clearSession();

      alert("Account deleted. Stored files are queued for removal.");

      navigate("/", { replace: true });

    } catch {
      alert("Unable to delete account.");
    } finally {
      setDeleting(false);
      setDeletePassword("");
    }
  };

  return (
    <div className="min-vh-100 bg-light">
      <Navbar user={user} />

      <div className="container py-5">

        {/* Header */}
        <div className="mb-4">
          <h2 className="fw-bold mb-1">Account Settings</h2>
          <p className="text-muted">
            Manage your account, password and preferences
          </p>
        </div>

        <div className="row g-4">

          {/* Account */}
          <div className="col-12">
            <div className="card border-0 shadow-sm">
              <div className="card-body p-4">

                <h5 className="fw-bold mb-4">
                  Account Information
                </h5>

                <div className="row">

                  <div className="col-md-6 mb-3">
                    <label className="form-label text-muted">
                      Name
                    </label>

                    <input
                      type="text"
                      className="form-control"
                      value={user?.name || ""}
                      disabled
                    />
                  </div>

                  <div className="col-md-6 mb-3">
                    <label className="form-label text-muted">
                      Email
                    </label>

                    <input
                      type="email"
                      className="form-control"
                      value={user?.email || ""}
                      disabled
                    />
                  </div>

                </div>

              </div>
            </div>
          </div>

          {/* Password */}
          <div className="col-lg-7">
            <div className="card border-0 shadow-sm h-100">
              <div className="card-body p-4">

                <h5 className="fw-bold mb-1">
                  Change Password
                </h5>

                <p className="text-muted small mb-4">
                  Update your password to keep your account secure.
                </p>

                <form onSubmit={handlePasswordChange}>

                  <div className="mb-3">
                    <label className="form-label">
                      Current Password
                    </label>

                    <input
                      type="password"
                      className="form-control"
                      value={currentPassword}
                      onChange={(e) =>
                        setCurrentPassword(e.target.value)
                      }
                    />
                  </div>

                  <div className="mb-3">
                    <label className="form-label">
                      New Password
                    </label>

                    <input
                      type="password"
                      className="form-control"
                      value={newPassword}
                      onChange={(e) =>
                        setNewPassword(e.target.value)
                      }
                    />
                  </div>

                  <div className="mb-4">
                    <label className="form-label">
                      Confirm New Password
                    </label>

                    <input
                      type="password"
                      className="form-control"
                      value={confirmPassword}
                      onChange={(e) =>
                        setConfirmPassword(e.target.value)
                      }
                    />
                  </div>

                  <button
                    type="submit"
                    className="btn btn-primary"
                  >
                    Update Password
                  </button>

                </form>

              </div>
            </div>
          </div>

          {/* Preferences */}
          <div className="col-lg-5">
            <div className="card border-0 shadow-sm h-100">
              <div className="card-body p-4">

                <h5 className="fw-bold mb-4">
                  Preferences
                </h5>

                <SettingToggle
                  title="Email Notifications"
                  description="Receive important account updates"
                  checked={notifications}
                  onChange={setNotifications}
                />

                <SettingToggle
                  title="Job Alerts"
                  description="Receive notifications about new jobs"
                  checked={jobAlerts}
                  onChange={setJobAlerts}
                />

                <SettingToggle
                  title="Public Profile"
                  description="Allow recruiters to view your profile"
                  checked={showProfile}
                  onChange={setShowProfile}
                />

              </div>
            </div>
          </div>

          {/* Security */}
          <div className="col-12">
            <div className="card border-0 shadow-sm">
              <div className="card-body p-4">

                <h5 className="fw-bold mb-3">
                  Security
                </h5>

                <div className="d-flex justify-content-between align-items-center border-bottom py-3">
                  <div>
                    <strong>Account Login</strong>
                    <p className="text-muted small mb-0">
                      You are currently logged in.
                    </p>
                  </div>

                  <button
                    className="btn btn-outline-secondary"
                    onClick={handleLogout}
                  >
                    Logout
                  </button>
                </div>

              </div>
            </div>
          </div>

          {/* Danger Zone */}
          <div className="col-12">
            <div className="card border-danger shadow-sm">
              <div className="card-body p-4">

                <h5 className="fw-bold text-danger">
                  Danger Zone
                </h5>

                <p className="text-muted">
                  Deleting your account will permanently remove
                  your account and related information.
                </p>

                <input
                  type="password"
                  className="form-control mb-3"
                  placeholder="Enter current password"
                  autoComplete="current-password"
                  value={deletePassword}
                  onChange={(e) =>
                    setDeletePassword(e.target.value)
                  }
                />

                <button
                  type="button"
                  className="btn btn-outline-danger"
                  onClick={handleDeleteAccount}
                  disabled={deleting || !deletePassword}
                >
                  {deleting ? "Deleting..." : "Delete Account"}
                </button>

              </div>
            </div>
          </div>

        </div>

      </div>
    </div>
  );
}

function SettingToggle({
  title,
  description,
  checked,
  onChange,
}) {
  return (
    <div className="d-flex justify-content-between align-items-center border-bottom py-3">

      <div className="pe-3">
        <strong>{title}</strong>

        <p className="text-muted small mb-0">
          {description}
        </p>
      </div>

      <div className="form-check form-switch">
        <input
          className="form-check-input"
          type="checkbox"
          role="switch"
          checked={checked}
          onChange={(e) => onChange(e.target.checked)}
          style={{
            width: "42px",
            height: "22px",
            cursor: "pointer",
          }}
        />
      </div>

    </div>
  );
}

export default Settings;