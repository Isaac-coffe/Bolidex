// Tests du tirage rejouable (js/tirage.js). Lancer : node tests/tirage.test.js  (Claude, IA)
// 1. Même dé, même collection → exactement le même paquet (c'est ce que le serveur refera).
// 2. Les chances restent celles du jeu d'avant (comparaison avec l'ancien tirage, sur 20 000 paquets).
'use strict';
const assert = require('assert');
const fs = require('fs');
const T = require('../js/tirage.js');
const cartes = JSON.parse(fs.readFileSync(__dirname + '/../data/cartes.json', 'utf8'));
const vide = new Set();

// 1. Rejouable
for (let de = 1; de < 2000; de += 37) {
  for (const premier of [true, false]) {
    const o1 = T.offre(cartes, vide, de, premier), o2 = T.offre(cartes, vide, de, premier);
    assert.deepStrictEqual(o1, o2);
    for (const ch of o1.choix) {
      const a = T.paquet(cartes, vide, de, ch).map(c => c.id), b = T.paquet(cartes, vide, de, ch).map(c => c.id);
      assert.deepStrictEqual(a, b);
      assert.strictEqual(new Set(a).size, a.length, 'pas de doublon dans un paquet');
    }
  }
}
// Avec une collection : jamais une carte déjà possédée.
const poss = new Set(cartes.filter((c, i) => c.validee && i % 3 === 0).map(c => c.id));
for (let de = 0; de < 3000; de++) T.paquet(cartes, poss, de).forEach(c => assert(!poss.has(c.id)));
console.log('rejouable : OK');

// 2. Statistiques comparées à l'ancien tirage (copie fidèle de l'ancien code de js/app.js, avec Math.random).
const POIDS = T.REGLES.poids, RARES = T.REGLES.rares;
function ancienTirer(pool, niveaux = Object.keys(POIDS)) {
  const cand = pool.filter(c => niveaux.includes(c.rar)); if (!cand.length) return null;
  let x = Math.random() * cand.reduce((t, c) => t + POIDS[c.rar], 0);
  return cand.find(c => (x -= POIDS[c.rar]) < 0) || cand[cand.length - 1];
}
function ancien() {
  const pool = T.reserve(cartes, vide), out = [];
  for (let i = 0; i < 5 && pool.length; i++) { const c = ancienTirer(pool); out.push(c); pool.splice(pool.indexOf(c), 1); }
  if (!out.some(c => RARES.includes(c.rar))) { const c = ancienTirer(pool, RARES); if (c) out[out.length - 1] = c; }
  return out;
}
const N = 20000, compte = f => { const n = {}; for (let i = 0; i < N; i++) f(i).forEach(c => { n[c.rar] = (n[c.rar] || 0) + 1; }); return n; };
const nA = compte(() => ancien()), nN = compte(i => T.paquet(cartes, vide, (i * 2654435761) >>> 0));
for (const r of Object.keys(POIDS)) {
  const a = nA[r] / (5 * N), b = nN[r] / (5 * N);
  console.log(r.padEnd(6), 'ancien', (a * 100).toFixed(2) + ' %', ' nouveau', (b * 100).toFixed(2) + ' %');
  assert(Math.abs(a - b) < 0.006, 'écart trop grand pour ' + r);
}
let spe = 0, leg = 0, marques = 0;
for (let i = 0; i < N; i++) {
  const o = T.offre(cartes, vide, (i * 2654435761) >>> 0, false);
  if (o.type === 'special') (o.choix[1].theme === 'legende' ? leg++ : spe++);
  if (T.offre(cartes, vide, i, true).type === 'marques') marques++;
}
console.log('paquet légendaire proposé', (leg / N * 100).toFixed(2), '% (attendu 2,50 %) ; paquet spécial', (spe / N * 100).toFixed(2), '% (attendu', ((1 - 1 / 40) / 6 * 100).toFixed(2), '%)');
assert(Math.abs(leg / N - 1 / 40) < 0.004 && Math.abs(spe / N - (1 - 1 / 40) / 6) < 0.01);
assert(marques === N, 'premier paquet du jour : toujours un choix de marques');
console.log('statistiques : OK');
