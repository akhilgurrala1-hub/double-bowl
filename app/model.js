// Chance a listing waits more than 100 days. Same inputs as research/wait.py feats().
export function features(p) {
  const f = {
    cat: p.Type === 2, age: Math.log1p(p.Age), baby: p.Age < 3, senior: p.Age >= 60,
    mixed: p.Breed1 === 307 || (p.Breed2 > 0 && p.Breed2 !== p.Breed1), female: p.Gender === 2,
    group: Math.log(Math.max(1, p.Quantity)), size: p.MaturitySize, fur: p.FurLength,
    fee: Math.log1p(p.Fee), free: p.Fee === 0, photos: Math.log1p(p.PhotoAmt), nophoto: p.PhotoAmt === 0,
    video: p.VideoAmt > 0, words: Math.log1p(p.words), unnamed: p.unnamed, unwell: p.Health > 1,
  };
  for (const c of ['Vaccinated', 'Dewormed', 'Sterilized']) { f[c + '_yes'] = p[c] === 1; f[c + '_no'] = p[c] === 2; }
  return f;
}
export function longWait(model, pet) {
  const f = features(pet), x = model.features.map(k => Number(f[k]));
  let s = model.base;
  for (const t of model.trees) { let n = t[0]; while (n.length > 1) n = t[x[n[0]] <= n[1] ? n[2] : n[3]]; s += n[0]; }
  return 1 / (1 + Math.exp(-s));
}
