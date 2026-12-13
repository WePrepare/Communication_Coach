import { defineConfig } from "vitest/config";

/** @ai/core ships .tsx source that relies on the automatic JSX runtime, as the app's Vite plugin gives it. */
export default defineConfig({ esbuild: { jsx: "automatic" } });
