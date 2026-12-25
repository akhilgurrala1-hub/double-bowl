import assert from 'node:assert'; import { money, sizes, matchFor, heldRescuers, lift, month, advise, pickArm, fee, PAY, FUND, RUNNING, GRANT, SPLIT } from './core.js';
const g = (giver, pet, rescuer, match, device = giver) => ({ giver, pet, rescuer, match, device }), ask = (amount, o = {}) => ({ amount, giver: 'me', pet: 'p', rescuer: 'r', ...o });
assert.equal(matchFor(ask(10), [], 1000), 10);
assert.equal(matchFor(ask(50), [], 1000), 20, 'giver cap');
assert.equal(matchFor(ask(10), [g('me', 'q', 's', 15)], 1000), 5, 'cap runs across pets');
assert.equal(matchFor(ask(10), [], 4), 4, 'pool runs out');
assert.equal(matchFor(ask(10), [], 0), 0);
assert.equal(matchFor(ask(20), [g('a', 'p', 'r', 145)], 1000), 5, 'pet cap');
assert.equal(matchFor(ask(20), [g('a', 'x', 'r', 150), g('b', 'y', 'r', 150)], 1000), 0, 'rescuer cap');
for (const bad of [0, -5, NaN, Infinity]) assert.throws(() => matchFor(ask(bad), [], 100));
assert.deepEqual(heldRescuers([g('a', 'p', 'r', 1, 'd'), g('b', 'p', 'r', 1, 'd'), g('c', 'p', 'r', 1, 'd'), g('e', 'p', 'ok', 1)]), ['r']);
assert.equal(fee(10, 'E-wallet'), .15); assert.equal(fee(20, 'Online banking'), 1.25);
// The running share covers every payment fee plus 100 clinic transfers (RM1.25 each), whichever method givers pick.
for (const m of Object.keys(PAY)) { const a = Math.max(10, PAY[m].from), gifts = FUND * (1 - RUNNING - GRANT) / a / SPLIT.match; assert(gifts * fee(a, m) + 125 < FUND * RUNNING, m + ' fees exceed the running share'); }
// Real study counts (Karlan & List 2007): 736 of 33,396 with a match, 298 of 16,687 without.
const k = lift(736, 33396, 298, 16687); assert(k.verdict === 'worked' && k.mid > .15 && k.mid < .28, JSON.stringify(k));
// Money in the same study: $32,289.70 from 33,396 letters with a match, $13,571 from 16,687 without (research/donors.py gives +0.15 [-0.003, +0.311] a letter).
const d = money([32289.7, 2714144.69], 33396, [13571, 1126577], 16687); assert.deepEqual([d.mid, d.low, d.high].map(x => x.toFixed(2)), ['15.36', '-0.33', '31.06']);
{ let s = 7, inside = 0; const r = () => (s = s * 48271 % 2147483647) / 2147483647; for (let i = 0; i < 2000; i++) { const m = month(50000, .02, 0, 0, r), x = money(sizes(m.match[0], r), m.match[1], sizes(m.none[0], r), m.none[1]); inside += x.low <= 0 && x.high >= 0; } assert(inside > 1860 && inside < 1940, 'money range holds the truth ' + inside / 20 + '%'); console.log('money range holds the truth', inside / 20 + '%'); }
assert.throws(() => lift(5, 3, 1, 10)); assert.throws(() => lift(1.5, 3, 1, 10));
assert.equal(advise({ match: [736, 33396], none: [298, 16687] }).say, 'works');
assert.deepEqual([0, .59, .6, .79, .8, .999].map(pickArm), ['match', 'match', 'named', 'named', 'none', 'none']);
let seed = 1; const rnd = () => (seed = seed * 48271 % 2147483647) / 2147483647, N = 4000;
// [what is true, match lift, naming lift, statements that would be wrong]
const truth = [['nothing works', 0, 0, r => ['match', 'works', 'hurt', 'name'].includes(r.say)], ['match and naming equal', .23, .23, r => r.say === 'match' || r.say === 'name'], ['match is best', .23, 0, r => r.say === 'name'], ['naming is best', .1, .3, r => r.say === 'match']];
const wrongSay = { 'nothing works': ['match', 'works', 'hurt', 'name'], 'match and naming equal': ['match', 'name', 'hurt'], 'match is best': ['name', 'hurt'], 'naming is best': ['match', 'hurt'] };
for (const [t, a, b, wrong] of truth) for (const v of [20000, 100000, 200000]) {
  const c = {}; let bad = 0; for (let i = 0; i < N; i++) { const r = advise(month(v, .02, a, b, rnd)); c[r.say] = (c[r.say] || 0) + 1; bad += wrong(r); }
  console.log(t.padEnd(23), String(v).padStart(6), 'wrong', (100 * bad / N).toFixed(1) + '%', Object.entries(c).map(([k, x]) => k + ' ' + Math.round(100 * x / N) + '%').join(', ')); for (const [k, x] of Object.entries(c)) if (k !== 'unclear' && wrongSay[t].includes(k)) assert(x / N <= .1, t + ': ' + k); assert(bad / N <= .12, t);
}
const cover = Array.from({ length: N }, () => advise(month(20000, .02, .23, 0, rnd)).vsNone).filter(r => r.low <= .23 && r.high >= .23).length / N; assert(cover > .88, 'coverage ' + cover);
console.log('rules and advice pass; range holds the truth', (100 * cover).toFixed(1) + '%');
