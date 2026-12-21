import tailwindcss from "@tailwindcss/vite";
import react from "@vitejs/plugin-react";
import { defineConfig } from "vitest/config";

/** The hub serves the built page here, so every asset URL starts with it (380 D13). */
const PAGE_BASE = "/view/";
/** The wheel's page directory, a path from `page/`. `src/amoeba/hub/page/` is ignored by git. */
const PAGE_OUT_DIR = "../src/amoeba/hub/page";

export default defineConfig({
  base: PAGE_BASE,
  plugins: [react(), tailwindcss()],
  build: {
    outDir: PAGE_OUT_DIR,
    // The directory is outside the root, so Vite will not empty it unless told to.
    emptyOutDir: true,
    assetsDir: "assets",
    rollupOptions: {
      output: {
        entryFileNames: "assets/[name]-[hash].js",
        chunkFileNames: "assets/[name]-[hash].js",
        assetFileNames: "assets/[name]-[hash][extname]",
      },
    },
  },
  test: {
    environment: "jsdom",
    setupFiles: ["./src/test-setup.ts"],
    include: ["src/**/*.test.{ts,tsx}", "fixtures/**/*.test.ts"],
  },
});
