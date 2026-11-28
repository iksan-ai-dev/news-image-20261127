// make.fun entry · news-image-20261127
// Node 22, standard library only. Copies the rendered front page to
// $MAKEFUN_OUTPUT_DIR/entry.png, which the grader mounts as /output.
//
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
//
// The image beside this file is produced by gen.py, which draws the page with
// PIL from the day's published reporting:
//
//   python3 gen4.py entry.png
//
// No network, no dependencies, one 1024x1024 PNG under the 1 MiB cap.

import { copyFileSync, existsSync, mkdirSync, statSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const LIMIT_BYTES = 1024 * 1024;

const here = dirname(fileURLToPath(import.meta.url));
const source = join(here, 'entry.png');
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
const target = join(outDir, 'entry.png');

if (!existsSync(source)) {
  console.error(`missing ${source}: render it first with "python3 gen4.py entry.png"`);
  process.exit(1);
}

const bytes = statSync(source).size;
if (bytes > LIMIT_BYTES) {
  console.error(`entry.png is ${bytes} bytes, over the ${LIMIT_BYTES}-byte cap`);
  process.exit(1);
}

mkdirSync(outDir, { recursive: true });
copyFileSync(source, target);

console.log(`copied entry.png (${bytes} bytes) to ${target}`);
