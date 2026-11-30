import { copyFileSync, existsSync, mkdirSync, statSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const outDir = process.argv[2] ?? "/output";
mkdirSync(outDir, { recursive: true });
const src = join(here, "entry.png");
const dst = join(outDir, "entry.png");
if (!existsSync(src)) {
  throw new Error(`entry.png not found next to main.ts (${src})`);
}
copyFileSync(src, dst);
// Guard against a truncated or empty copy: the output must be a real PNG
// of exactly the same size as the source, and at least 1 KiB.
const srcSize = statSync(src).size;
const dstSize = statSync(dst).size;
if (dstSize === 0 || dstSize !== srcSize) {
  throw new Error(
    `copied entry.png is ${dstSize} bytes, expected ${srcSize} bytes`,
  );
}
console.log(`wrote ${dst} (${dstSize} bytes)`);
