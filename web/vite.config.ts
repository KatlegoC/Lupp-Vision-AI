import path from "node:path";
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

/** Built assets are served by FastAPI from `/` — same origin as `/app`, `/login`, `/api`. */
export default defineConfig({
  base: "/",
  plugins: [react()],
  resolve: {
    alias: {
      "@": path.resolve(__dirname, "./src"),
    },
  },
  build: {
    outDir: path.resolve(__dirname, "../shopsight/web/static/landing"),
    emptyOutDir: true,
  },
});
