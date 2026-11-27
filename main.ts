// The Daily World — 26 November 2026 (make.fun news-image-20261126 entry).
// The whole edition lives in the sibling entry.png; this entrypoint's one
// job is to deliver that image to the run's output directory, creating the
// directory first so a fresh output path cannot fail with ENOENT.

import { copyFileSync, mkdirSync, statSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const source = join(here, "entry.png");

const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
mkdirSync(outDir, { recursive: true });

const destination = join(outDir, "entry.png");
copyFileSync(source, destination);

const copiedSize = statSync(destination).size;
const sourceSize = statSync(source).size;
if (copiedSize !== sourceSize) {
  throw new Error(
    `entry.png copy mismatch: source is ${sourceSize} bytes, destination is ${copiedSize} bytes`,
  );
}
console.log(`The Daily World 26 Nov 2026: wrote ${destination} (${copiedSize} bytes, verified)`);
