// Page frame, saved demo state and pet facts shared by the three pages.
import { longWait, pickArm, FUND, RUNNING, GRANT } from './core.js'; import { words } from './words.js';
export const $ = (s, r = document) => r.querySelector(s);
export const el = (tag, props = {}, ...kids) => { const e = Object.assign(document.createElement(tag), props); e.append(...kids); return e; };
export const rm = n => 'RM' + (Number.isInteger(n) ? n : n.toFixed(2));
export const CUTOFF = 0.445;   // top fifth of waiting risk among 14,993 past listings (research/wait.py)
export const POOL = FUND * (1 - RUNNING - GRANT);
const page = location.pathname.split('/').pop().replace(/\.html$/, '') || 'index', logo = '<svg viewBox="0 0 38 20" aria-hidden="true"><path d="M1 5h16l-3 13H4z" fill="#0c5a45"/><path d="M21 5h16l-3 13H24z" fill="#f0b429"/></svg>';
let lang = 'en'; if (page === 'index') { try { lang = localStorage.getItem('double-bowl-lang') === 'ms' ? 'ms' : 'en'; } catch {} }   // only the giving page is in Malay
export const w = words[lang]; document.documentElement.lang = lang;
const link = (h, t) => `<a href="${h}.html"${h === page ? ' aria-current="page"' : ''}>${t}</a>`;
document.body.insertAdjacentHTML('afterbegin', `<a class="skip" href="#main">${lang === 'ms' ? 'Terus ke kandungan' : 'Skip to content'}</a><header><div class="wrap"><b>${logo}Double Bowl</b><nav aria-label="Main">${link('index', w.nav[0])}${link('rescuer', w.nav[1])}${link('sponsor', w.nav[2])}</nav>${page === 'index' ? `<button class="lang" lang="${lang === 'ms' ? 'en' : 'ms'}">${w.other}</button>` : ''}</div></header>`);
document.body.insertAdjacentHTML('beforeend', `<footer><div class="wrap"><p>${w.foot[0]}</p><p>${w.foot[1]}</p></div></footer>`);
if (page === 'index') $('.lang').onclick = () => { try { localStorage.setItem('double-bowl-lang', lang === 'ms' ? 'en' : 'ms'); } catch {} location.reload(); };

const KEY = 'double-bowl-1';
export function load() { let s; try { s = JSON.parse(localStorage.getItem(KEY)); } catch {} return s && Array.isArray(s.gifts) && Array.isArray(s.added) && ['match', 'named', 'none'].includes(s.arm) ? s : { arm: pickArm(), gifts: [], added: [] }; }
export function save(s) { try { localStorage.setItem(KEY, JSON.stringify(s)); return true; } catch { return false; } }
export const getJson = async f => { const r = await fetch(f); if (!r.ok) throw new Error(f + ' did not load'); return r.json(); };

const RENAME = { '014fe943c': 'Tag 70', '007311a1a': 'Maxine', '02a6a8de6': 'Kayle', '029e31937': 'Trip', '018fb14a0': 'Blacky and Becky', '0061e61ce': 'Two house cats', '0162ff4ad': 'Ganasai' };
// Demo bills: the need follows the listing facts, the amounts are made up.
export function bill(p) {
  if (p.Sterilized === 2) return [p.Quantity > 1 ? 'Spay and neuter' : p.Gender === 1 ? 'Neuter' : 'Spay', (p.Gender === 1 ? 150 : 200) * p.Quantity];
  if (p.Vaccinated === 2) return ['Vaccination', 80 * p.Quantity];
  return ['Vet check and food', 100 * p.Quantity];
}
export function prepare(pets, model) {
  return pets.map((p, i) => { const [need, cost] = bill(p), name = RENAME[p.id] || p.name || (p.Type === 1 ? 'Unnamed dog' : 'Unnamed cat'); return { ...p, name, need, cost, seeded: p.photo ? 0 : Math.round(cost * [.3, .1, .45, .2, .6][i % 5] / 10) * 10, risk: longWait(model, p), src: p.photo || `photos/${p.id}.jpg`, kind: p.Type === 1 ? 'dog' : 'cat' }; }).sort((a, b) => b.risk - a.risk);
}
