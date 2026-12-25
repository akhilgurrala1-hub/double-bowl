// Shared rules: who gets matched, how much, and what the sponsor report may claim. No page code here.
export { longWait, features } from './model.js';
export const CAPS = { giver: 20, pet: 150, rescuer: 300 };   // RM of match money per month
export const SPLIT = { match: 0.6, named: 0.2, none: 0.2 };   // what visitors see, picked at random
export const FUND = 5000, RUNNING = 0.1, GRANT = 0.2;         // sponsor's monthly fund; shares kept for fees and paid to bills outright
// Billplz free-plan prices, checked Dec 25 2026 (main.billplz.com/pricing). 'from' keeps a flat fee off tiny gifts.
export const PAY = { 'E-wallet': { rate: 0.015, from: 0 }, 'Card': { rate: 0.018, from: 0 }, 'Online banking': { flat: 1.25, from: 20 } };
export const fee = (amount, method) => Math.round(((PAY[method].flat || 0) + amount * (PAY[method].rate || 0)) * 100) / 100;
const sum = (g, k, v) => g.filter(x => x[k] === v).reduce((s, x) => s + x.match, 0);

// Match money for one gift. gifts = this month's earlier gifts [{giver, pet, rescuer, match}].
export function matchFor(gift, gifts, pool) {
  if (!(Number.isFinite(gift.amount) && gift.amount > 0)) throw new RangeError('A gift must be more than RM0');
  const left = [gift.amount, pool, CAPS.giver - sum(gifts, 'giver', gift.giver), CAPS.pet - sum(gifts, 'pet', gift.pet), CAPS.rescuer - sum(gifts, 'rescuer', gift.rescuer)];
  return Math.round(Math.max(0, Math.min(...left)) * 100) / 100;
}
// Rescuers whose match money waits for a person to look: three or more givers on one device.
export function heldRescuers(gifts) {
  const m = {};
  for (const g of gifts) ((m[g.rescuer] ??= {})[g.device] ??= new Set()).add(g.giver);
  return Object.keys(m).filter(r => Object.values(m[r]).some(s => s.size >= 3));
}
// Lift = how much more often matched visitors gave. Starts from half the published effect, held loosely
// (research/lift.py), then lets this month's visitors move it. Returns fractions: 0.23 means +23%.
export const PRIOR = { mean: Math.log(0.022 / 0.0179) / 2, sd: 0.25 };
export const STUDY = { mean: Math.log(0.022 / 0.0179), sd: 0.0665 };  // trusting the published study outright: shown only as a warning
export function lift(gaveM, sawM, gaveN, sawN, prior = PRIOR) {
  for (const [a, n] of [[gaveM, sawM], [gaveN, sawN]]) if (!(Number.isInteger(a) && Number.isInteger(n) && a >= 0 && n > 0 && a <= n)) throw new RangeError('Counts must be whole numbers, with givers no more than visitors');
  const a = gaveM + .5, b = gaveN + .5, n = sawM + 1, m = sawN + 1;
  const e = Math.log(a / n) - Math.log(b / m), v = 1 / a - 1 / n + 1 / b - 1 / m, w = 1 / v + 1 / prior.sd ** 2;
  const c = (e / v + prior.mean / prior.sd ** 2) / w, s = 1.645 / Math.sqrt(w);
  const [low, mid, high] = [c - s, c, c + s].map(Math.expm1);
  return { low, mid, high, verdict: low > 0 ? 'worked' : high < 0 ? 'hurt' : 'unclear' };
}
// Number of givers among n visitors at rate p. Normal draw is close enough above ~10 expected givers.
export function draw(n, p, rnd = Math.random) {
  if (n * p < 10) { let k = 0; for (let i = 0; i < n; i++) k += rnd() < p; return k; }
  const z = Math.sqrt(-2 * Math.log(1 - rnd())) * Math.cos(2 * Math.PI * rnd());
  return Math.min(n, Math.max(0, Math.round(n * p + z * Math.sqrt(n * p * (1 - p)))));
}
export const pickArm = (r = Math.random()) => r < SPLIT.match ? 'match' : r < SPLIT.match + SPLIT.named ? 'named' : 'none';
// One made-up month: [gave, saw] for each group.
export function month(visitors, base, matchLift, namedLift, rnd = Math.random) {
  const g = (share, l) => { const saw = Math.round(visitors * share); return [draw(saw, base * (1 + l), rnd), saw]; };
  return { match: g(SPLIT.match, matchLift), named: g(SPLIT.named, namedLift), none: g(SPLIT.none, 0) };
}
// Made-up gift sizes for test months: [total, total of squares].
export function sizes(gave, rnd = Math.random) { let t = 0, q = 0; for (let i = 0; i < gave; i++) { const r = rnd(), a = r < .25 ? 5 : r < .65 ? 10 : r < .9 ? 20 : 50; t += a; q += a * a; } return [t, q]; }
// Extra money given per 100 visitors, not counting the match, with a 95% range. More givers can still mean less money, so both are shown.
export function money([totalM, squareM], sawM, [totalN, squareN], sawN) {
  const a = totalM / sawM, b = totalN / sawN, s = 1.96 * Math.sqrt((squareM / sawM - a * a) / (sawM - 1) + (squareN / sawN - b * b) / (sawN - 1));
  return { match: 100 * a, none: 100 * b, low: 100 * (a - b - s), mid: 100 * (a - b), high: 100 * (a - b + s) };
}
// What the sponsor may be told. The studies disagree on match v naming, so that comparison starts from no difference.
export function advise(m) {
  const vsNone = lift(...m.match, ...m.none), vsNamed = m.named && lift(...m.match, ...m.named, { mean: 0, sd: 0.25 });
  // Naming is only advised when it also beats showing no sponsor at all.
  const say = vsNamed?.verdict === 'hurt' && lift(...m.named, ...m.none).verdict === 'worked' ? 'name' : vsNone.verdict === 'worked' ? (vsNamed?.verdict === 'worked' ? 'match' : 'works') : vsNone.verdict;
  return { vsNone, vsNamed, say };
}
