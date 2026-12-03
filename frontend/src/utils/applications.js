import { API_URL } from "../config";
import { apiFetch } from "./api";

export async function applicationRequest(path, options = {}) {
  const response = await apiFetch(`${API_URL}${path}`, options);
  const data = await response.json().catch(() => null);
  if (!response.ok || data === null) {
    const detail = Array.isArray(data?.detail) ? data.detail.map(item => item.msg).join("; ") : data?.detail;
    throw Object.assign(new Error(detail || `Request failed (${response.status})`), { status: response.status });
  }
  return data;
}
export function jsonRequest(method, payload) {
  return { method, headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) };
}
export const statusLabel = { APPLIED:"Applied", SHORTLISTED:"Shortlisted", REJECTED:"Rejected", INTERVIEW:"Interview scheduled", HIRED:"Hired", WITHDRAWN:"Withdrawn" };
export const statusColor = { APPLIED:"primary", SHORTLISTED:"info", REJECTED:"danger", INTERVIEW:"warning", HIRED:"success", WITHDRAWN:"secondary" };
export function displayDate(value) { return value ? new Date(value).toLocaleString() : "—"; }
