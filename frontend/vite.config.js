
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig(({ command }) => {
  const testKey = (process.env.AUTH_TEST_KEY || "").trim();

  if (command === "serve" && testKey.length !== 64) {
    throw new Error("AUTH_TEST_KEY is missing or invalid");
  }

  return {
    plugins: [react()],

    server: {
      host: "127.0.0.1",
      port: 5173,
      strictPort: true,

      proxy: {
        "/api": {
          target: "https://workline-backend.ratnakarguru16.workers.dev",

          changeOrigin: true,
          secure: true,

          rewrite: (path) => path.replace(/^\/api/, ""),

          headers: {
            "x-test-key": testKey,
            "User-Agent": "Workline-Development/1.0"
          }
        }
      }
    }
  };
});
