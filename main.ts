// The hand-in program for "The World Today" — a one-page front page that
// sums up the world news of Friday 4 December 2026 (make.fun bounty
// news-image-20261204, program/v1, Node 22, standard library only).
//
// The picture itself is entry.png beside this file, drawn ahead of time by
// render.py from the day's verified reports (NOTES.md lists the sources).
// This program's whole job is to hand that file in: copy it to
// /output/entry.png in the grader, or to $MAKEFUN_OUTPUT_DIR anywhere else:
//
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
//
// After copying, it reads the picture's own header back and reports its
// size on stderr when it is past a gate limit (1 MiB, 1024 x 1024), so a
// bad picture is caught by a local run instead of by the gate.

import { copyFileSync, readFileSync } from 'node:fs';
import { join } from 'node:path';

const source = new URL('./entry.png', import.meta.url);
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
copyFileSync(source, join(outDir, 'entry.png'));

const bytes = readFileSync(source);
const size = pictureSize(bytes);
if (size === null) {
  console.error('main.ts: entry.png is neither a PNG nor a JPEG by its first bytes');
} else {
  const over: string[] = [];
  if (bytes.length > 1_048_576) over.push(`${bytes.length} bytes (max 1,048,576)`);
  if (size.width > 1024 || size.height > 1024) over.push(`${size.width}x${size.height} pixels (max 1024x1024)`);
  if (over.length > 0) console.error(`main.ts: the gate would refuse entry.png: ${over.join('; ')}`);
}

/** Width and height from a PNG's IHDR or a JPEG's first frame header, else null. */
function pictureSize(b: Buffer): { width: number; height: number } | null {
  // PNG: 8-byte signature, then the IHDR chunk holds width and height as
  // big-endian uint32 at offsets 16 and 20.
  if (b.length >= 24 && b.readUInt32BE(0) === 0x89504e47 && b.toString('ascii', 12, 16) === 'IHDR') {
    return { width: b.readUInt32BE(16), height: b.readUInt32BE(20) };
  }
  // JPEG: walk the segments after the SOI marker until a start-of-frame
  // marker (C0-CF except C4, C8, CC) turns up; its payload is precision,
  // height, width.
  if (b.length >= 4 && b[0] === 0xff && b[1] === 0xd8) {
    let i = 2;
    while (i + 9 <= b.length) {
      if (b[i] !== 0xff) return null;
      const marker = b[i + 1];
      if (marker >= 0xc0 && marker <= 0xcf && marker !== 0xc4 && marker !== 0xc8 && marker !== 0xcc) {
        return { height: b.readUInt16BE(i + 5), width: b.readUInt16BE(i + 7) };
      }
      i += 2 + b.readUInt16BE(i + 2);
    }
  }
  return null;
}
