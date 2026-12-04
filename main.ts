// News-image entry for Friday 4 December 2026 (Node 22, standard library
// only). The picture sits beside this file as entry.png: a dense one-page
// newspaper summary of the day's world news, drawn by generate.py in this
// repository. Edmundo González returns to Venezuela after two years in exile;
// more than 200 migrants are feared dead off Senegal; a 500-strong force is
// eyed for Gaza; a Myanmar airstrike kills 23 at a wedding; Hormuz shipping
// attacks surge; Trump signs the permitting overhaul; France opens a sarin
// probe — plus a schematic world map with numbered pins and a ticker of four
// more stories. This program copies that picture to the output directory.
//
// Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for /output:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync } from 'node:fs';
import { join } from 'node:path';

const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
copyFileSync(new URL('./entry.png', import.meta.url), join(outDir, 'entry.png'));
