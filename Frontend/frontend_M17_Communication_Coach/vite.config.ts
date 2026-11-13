import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";

/**
 * M17 — Communication Coach, on its reserved port 5217 (PORTS.txt).
 *
 * This repo holds one module, so this is the app. Platform_Shell mounts the same `src/routes.tsx`
 * (`m17Routes`, at /coach), so what you fix here is what students get.
 */
const API_TARGET = process.env.VITE_API_BASE ?? "http://127.0.0.1:8117";
/** M11, the voice engine (PORTS.txt 8111): the drill room's voice and transcription. */
const VOICE_TARGET = process.env.VITE_VOICE_BASE ?? "http://127.0.0.1:8111";

export default defineConfig({
  plugins: [react(), tailwindcss()],
  optimizeDeps: { exclude: ["@ai/core"] },
  server: {
    port: 5217,
    strictPort: true,
    proxy: {
      "/v1/voice": { target: VOICE_TARGET, changeOrigin: true },
      "/v1": { target: API_TARGET, changeOrigin: true },
      "/health": { target: API_TARGET, changeOrigin: true },
    },
  },
  preview: { port: 5217, strictPort: true },
});
