export function getStoredUserId() {
  const storedUserId = localStorage.getItem("user_id");
  if (storedUserId) return storedUserId;

  try {
    const storedUser = JSON.parse(localStorage.getItem("user") || "null");
    return storedUser?.id || storedUser?.user_id || null;
  } catch {
    return null;
  }
}

export function dashboardPath(userId = getStoredUserId()) {
  return userId ? `/dashboard/${userId}` : "/login";
}

export function onboardingPath(status, userId) {
  if (!userId) return "/login";
  if (!status?.role_completed) return `/select-role/${userId}`;
  if (!status.profile_completed) return `/profile-setup/${userId}`;
  if (!status.resume_completed) return `/upload-resume/${userId}`;
  return dashboardPath(userId);
}
