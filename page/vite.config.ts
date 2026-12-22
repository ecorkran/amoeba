import tailwindcss from "@tailwindcss/vite";
import react from "@vitejs/plugin-react";
import type { PluginOption, ProxyOptions } from "vite";
import { defineConfig } from "vitest/config";

import { fixtureServer } from "./dev/fixture-server.ts";
import { viewProxy } from "./dev/view-proxy.ts";

/** The hub serves the built page here, so every asset URL starts with it (380 D13). */
const PAGE_BASE = "/view/";
/** The wheel's page directory, a path from `page/`. `src/amoeba/hub/page/` is ignored by git. */
const PAGE_OUT_DIR = "../src/amoeba/hub/page";
/** `vite --mode fixtures` is `pnpm dev:fixtures`; `pnpm dev` is Vite's own `development` mode. */
const FIXTURES_MODE = "fixtures";
const DEVELOPMENT_MODE = "development";

export default defineConfig(({ command, mode }) => {
  const plugins: PluginOption[] = [react(), tailwindcss()];
  let proxy: Record<string, ProxyOptions> | undefined;
  if (command === "serve" && mode === FIXTURES_MODE) plugins.push(fixtureServer());
  if (command === "serve" && mode === DEVELOPMENT_MODE) proxy = viewProxy(process.env);
  return {
    base: PAGE_BASE,
    plugins,
    server: { proxy },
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
      include: ["src/**/*.test.{ts,tsx}", "fixtures/**/*.test.ts", "dev/**/*.test.ts"],
    },
  };
});
