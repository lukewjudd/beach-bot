import { defineConfig } from "vite";

// Served from https://lukewjudd.github.io/beach-bot/
export default defineConfig({
  base: "/beach-bot/",
  // three.js (Clovelly's 3D view, loaded only when opened) is just over Vite's 500 KB warning; anything else that
  // size should warn
  build: { chunkSizeWarningLimit: 600 },
});
