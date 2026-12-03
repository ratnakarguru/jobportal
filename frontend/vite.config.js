import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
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
          "User-Agent": "Workline-Development/1.0"
        }
      }
    }
  }
});
