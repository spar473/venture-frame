/// <reference types="vitest/config" />
import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

// In development the Vite server proxies /api to the Python backend (`mcda serve`). The backend
// refuses writes whose Origin is not its own address, so the proxy presents the page's same-origin
// request with the backend's origin.
const backend = process.env.MCDA_BACKEND ?? "http://127.0.0.1:8765";
const backendOrigin = new URL(backend).origin;

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      "/api": {
        target: backend,
        changeOrigin: false,
        configure: (proxy) => {
          proxy.on("proxyReq", (request) => {
            if (request.getHeader("origin") !== undefined) request.setHeader("origin", backendOrigin);
          });
        },
      },
    },
  },
  // The licence file lists every bundled dependency with its text, so the packaged app carries the
  // notices its licences ask for. `scripts/build_release.py` refuses a wheel without it.
  // It does not list Vite's own preload polyfill, which a single-file app never uses.
  build: {
    outDir: "dist",
    sourcemap: false,
    license: { fileName: "THIRD-PARTY-LICENSES.md" },
    modulePreload: { polyfill: false },
  },
  test: {
    environment: "jsdom",
    globals: true,
    setupFiles: ["tests/setup.ts"],
    include: ["tests/**/*.test.{ts,tsx}"],
    css: false,
  },
});
