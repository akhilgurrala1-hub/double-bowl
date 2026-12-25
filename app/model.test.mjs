import { readFileSync } from 'node:fs'; import assert from 'node:assert'; import { longWait } from './model.js';
const j = f => JSON.parse(readFileSync(new URL(f, import.meta.url))), m = j('model.json'), t = j('../data-private/parity.json');
const gap = Math.max(...t.rows.map((r, i) => Math.abs(longWait(m, r) - t.p[i])));
assert(gap < 0.001, 'browser and Python disagree by ' + gap); console.log(t.rows.length, 'pets agree, largest gap', gap.toExponential(1));
const s = performance.now(); for (const r of t.rows) longWait(m, r); console.log(((performance.now() - s) / t.rows.length).toFixed(3), 'ms per pet');
