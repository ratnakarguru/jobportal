
import { API_URL } from "../config";

export function getAccessToken() {
  return sessionStorage.getItem("access_token");
}

export function saveAccessToken(token) {
  sessionStorage.setItem("access_token", token);
}

export function clearSession() {
  sessionStorage.removeItem("access_token");

  localStorage.removeItem("user_id");
  localStorage.removeItem("user");
  localStorage.removeItem("role");
}

export async function apiFetch(url, options = {}) {
  if (!url.startsWith(`${API_URL}/`)) {
    throw new Error("Invalid API destination");
  }

  const headers = new Headers(options.headers || {});
  const token = getAccessToken();

  if (token) {
    headers.set("Authorization", `Bearer ${token}`);
  }

  const response = await fetch(url, {
    ...options,
    headers
  });

  if (response.status === 401 && token) {
    clearSession();
  }

  return response;
}

export async function logout() {
  try {
    if (getAccessToken()) {
      await apiFetch(`${API_URL}/auth/logout`, {
        method: "POST"
      });
    }
  } finally {
    clearSession();
  }
}

export async function downloadResume(userId) {
  const response = await apiFetch(
    `${API_URL}/resume/${userId}/download`
  );

  if (!response.ok) {
    const data = await response.json().catch(() => ({}));

    throw new Error(
      data.detail || "Unable to download resume."
    );
  }

  const blob = await response.blob();
  const url = URL.createObjectURL(blob);

  const link = document.createElement("a");

  link.href = url;
  link.download = "resume.pdf";

  document.body.appendChild(link);

  link.click();
  link.remove();

  setTimeout(() => URL.revokeObjectURL(url), 1000);
}
