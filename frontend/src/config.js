const defaultApiUrl = import.meta.env.DEV
  ? "/api"
  : "https://workline-backend.ratnakarguru16.workers.dev";

export const API_URL = (
  import.meta.env.VITE_API_URL || defaultApiUrl
).replace(/\/$/, "");