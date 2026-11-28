// news-image-20261127 — a make.fun entry for Friday 27 November 2026.
// The finished picture ships in this repository as entry.png, and this
// program only carries that shipped file to the grader's output folder.
// It runs no build step, fetches nothing, and writes nowhere else.

import { copyFileSync, existsSync, mkdirSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const repoRoot = dirname(fileURLToPath(import.meta.url));
const shippedImage = join(repoRoot, 'entry.png');
const outputDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';

// Fail loudly instead of writing a partial output if the image is missing.
if (!existsSync(shippedImage)) {
  throw new Error(`shipped entry image not found: ${shippedImage}`);
}

mkdirSync(outputDir, { recursive: true });
copyFileSync(shippedImage, join(outputDir, 'entry.png'));
// Done: the output is a byte-identical copy of the shipped entry image.
