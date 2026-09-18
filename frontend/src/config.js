const defaultApiUrl = import.meta.env.DEV
  ? "http://localhost:8000"
  : "https://jobportal-i2c5.onrender.com";

export const API_URL = (import.meta.env.VITE_API_URL || defaultApiUrl).replace(/\/$/, "");