import { readdirSync, readFileSync } from "node:fs";
import { join, relative, sep } from "node:path";

import { expect, test } from "vitest";

const SOURCE_ROOT = join(import.meta.dirname, "..");
/** The one file that may hold a color (380 D12). */
const TOKENS_FILE = join("look", "tokens.css");
const THIS_FILE = join("look", "no-color-literals.test.ts");

/** A hex color, or a color function. */
const COLOR_LITERAL = /#[0-9a-fA-F]{3,8}\b|\b(?:rgba?|hsla?|hwb|lab|lch|oklab|oklch|color|color-mix)\(/;
/** A color utility from Tailwind's own palette, which index.css clears. */
const PALETTE_UTILITY =
  /\b(?:bg|text|border|ring|fill|stroke|from|to|via|divide|outline)-(?:red|orange|amber|yellow|lime|green|emerald|teal|cyan|sky|blue|indigo|violet|purple|fuchsia|pink|rose|slate|gray|zinc|neutral|stone|black|white)\b/;

function sourceFiles(directory: string): string[] {
  return readdirSync(directory, { withFileTypes: true }).flatMap((entry) => {
    const path = join(directory, entry.name);
    return entry.isDirectory() ? sourceFiles(path) : [path];
  });
}

test("no file under page/src holds a color outside tokens.css", () => {
  const offenders = sourceFiles(SOURCE_ROOT)
    .map((path) => relative(SOURCE_ROOT, path))
    .filter((path) => path !== TOKENS_FILE && path !== THIS_FILE)
    .filter((path) => {
      const text = readFileSync(join(SOURCE_ROOT, path), "utf8");
      return COLOR_LITERAL.test(text) || PALETTE_UTILITY.test(text);
    });
  expect(offenders.map((path) => path.split(sep).join("/"))).toEqual([]);
});

test("the search sees a color it should refuse", () => {
  expect(COLOR_LITERAL.test("color: #0d9488;")).toBe(true);
  expect(COLOR_LITERAL.test("background: oklch(0.5 0.1 174)")).toBe(true);
  expect(PALETTE_UTILITY.test("bg-red-500")).toBe(true);
  expect(PALETTE_UTILITY.test("bg-surface text-muted")).toBe(false);
});
