// Bolidex : écran d'ouverture (idée d'Isaac Coffe, dessin et code : Claude, IA, 28/12/2026).
// Un petit écran animé façon console des années 90, inspiré de l'esprit des écrans-titres de jeux de cette
// époque, à chaque ouverture du jeu : le logo tombe, « COLLECTION » s'écrit, la voiture emblème (la Turbo,
// voiture inventée) arrive avec son pilote, puis le jeu apparaît. Environ 2,5 secondes ; un toucher le passe.
// Deux fonds : « jour » (crème, par défaut) et « nuit » (sombre, gardé de côté pour essayer).
// Pour essayer l'autre fond : ajouter ?ouverture=nuit (ou ?ouverture=jour) à l'adresse ; l'appli s'en souvient.
(() => {
  const el = document.getElementById('demarrage');
  if (!el) return;
  // Version admin : chaque onglet du menu (Cartes, Vérification, Messages…) recharge la page. L'écran
  // d'ouverture n'y est joué qu'à l'ouverture, pas à chaque changement d'onglet (Isaac, Claude IA, 28/12/2026).
  if (new URLSearchParams(location.search).has('admin')) {
    let vu = false;
    try { vu = sessionStorage.getItem('bolidex-ouverture-vue') === '1'; sessionStorage.setItem('bolidex-ouverture-vue', '1'); } catch (e) {}
    if (vu) { el.remove(); return; }
  }
  const q = new URLSearchParams(location.search).get('ouverture');
  try { if (q === 'nuit' || q === 'jour') localStorage.setItem('bolidex-fond-ouverture', q); } catch (e) {}
  let fond = 'nuit'; // fond noir choisi par Isaac (le crème reste possible avec ?ouverture=jour)
  try { fond = localStorage.getItem('bolidex-fond-ouverture') || 'nuit'; } catch (e) {}
  el.className = 'demarrage dem-' + fond;

const PAL = {
  car: {K:'#24180a', D:'#7a5418', M:'#d9a83e', L:'#fff1c4', T:'#17171c', R:'#8b8f9a', H:'#e9ecf2', G:'#2c3a4d', g:'#8fb3d9', S:'rgba(0,0,0,.28)'},
  pil: {K:'#2a0f08', D:'#8f2c17', M:'#e0643a', L:'#ffd6b0', C:'#f6efe0', h:'#3a2414', V:'#2c3a4d', v:'#8fb3d9', B:'#2a2a30', y:'#5e3a21', z:'#3d2414', m:'#a3827c', S:'rgba(0,0,0,.28)'}
};
// Dessin vectoriel à petite échelle, puis chaque pixel est rabattu sur la palette : un vrai pixel art, avec un contour.
function sprite(w, h, dessin, pal, contour = 'K') {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  const x = c.getContext('2d'); x.imageSmoothingEnabled = false;
  dessin(x);
  const d = x.getImageData(0, 0, w, h), p = d.data;
  const cols = Object.entries(pal).filter(([k]) => k !== 'S').map(([k, v]) => [k, parseInt(v.slice(1, 3), 16), parseInt(v.slice(3, 5), 16), parseInt(v.slice(5, 7), 16)]);
  const plein = new Uint8Array(w * h);
  for (let i = 0; i < w * h; i++) {
    if (p[i * 4 + 3] < 140) { p[i * 4 + 3] = 0; continue; }
    let best = cols[0], bd = 1e9;
    for (const cc of cols) { const dd = (p[i*4]-cc[1])**2 + (p[i*4+1]-cc[2])**2 + (p[i*4+2]-cc[3])**2; if (dd < bd) { bd = dd; best = cc; } }
    p[i*4] = best[1]; p[i*4+1] = best[2]; p[i*4+2] = best[3]; p[i*4+3] = 255; plein[i] = 1;
  }
  const k = cols.find(cc => cc[0] === contour);
  for (let y = 0; y < h; y++) for (let xx = 0; xx < w; xx++) {
    const i = y * w + xx; if (!plein[i]) continue;
    const bord = [[1,0],[-1,0],[0,1],[0,-1]].some(([a, b]) => { const X = xx + a, Y = y + b; return X < 0 || Y < 0 || X >= w || Y >= h || !plein[Y * w + X]; });
    if (bord) { p[i*4] = k[1]; p[i*4+1] = k[2]; p[i*4+2] = k[3]; }
  }
  x.putImageData(d, 0, 0); return c;
}
const poly = (x, col, pts) => { x.fillStyle = col; x.beginPath(); pts.forEach(([a, b], i) => i ? x.lineTo(a, b) : x.moveTo(a, b)); x.closePath(); x.fill(); };
const rect = (x, col, a, b, w, h) => { x.fillStyle = col; x.fillRect(a, b, w, h); };
const rond = (x, col, a, b, r) => { x.fillStyle = col; x.beginPath(); x.arc(a, b, r, 0, 7); x.fill(); };
// La voiture emblème choisie par Isaac : la Turbo Classique, aileron « D » (trois quarts léger).
// Inventée, aucun modèle réel. Elle regarde vers la droite. (Claude, IA)
const lig = (x, col, x1, y1, x2, y2, e = 1) => { x.strokeStyle = col; x.lineWidth = e; x.beginPath(); x.moveTo(x1, y1); x.lineTo(x2, y2); x.stroke(); };
function roue(x, P, cx, cy, r, style) {
  rond(x, P.T, cx, cy, r);
  if (style === 'fils') { rond(x, P.R, cx, cy, r * .62); for (let a = 0; a < 6; a++) lig(x, P.H, cx, cy, cx + Math.cos(a) * r * .55, cy + Math.sin(a) * r * .55); rond(x, P.H, cx, cy, 1.2); return; }
  if (style === 'moderne') { rond(x, P.H, cx, cy, r * .66); rond(x, P.T, cx, cy, r * .54); for (let a = 0; a < 5; a++) lig(x, P.R, cx, cy, cx + Math.cos(a * 1.257) * r * .55, cy + Math.sin(a * 1.257) * r * .55, 1.6); rond(x, P.H, cx, cy, 1.1); return; }
  rond(x, P.R, cx, cy, r * .6); rect(x, P.T, cx - .6, cy - r * .55, 1.2, r * 1.1); rect(x, P.T, cx - r * .55, cy - .6, r * 1.1, 1.2); rond(x, P.H, cx - 1, cy - 1, 1.4);
}
function caisse(x, P, o = {}) {
  const bas = o.bas || 0; // carrosserie abaissée (piste)
  // aileron
  if (o.aileron !== false) { const ah = o.grandAileron ? 8 : 11; rect(x, P.K, 4, ah, o.grandAileron ? 27 : 24, 4); rect(x, P.D, 5, ah + 1, o.grandAileron ? 25 : 22, 2); rect(x, P.K, 13, ah + 4, 4, 21 - ah - 4 + 1); if (o.grandAileron) { rect(x, P.K, 3, ah - 1, 2, 6); rect(x, P.K, 30, ah - 1, 2, 6); } }
  // caisse
  poly(x, P.M, [[9,34-bas],[9,24],[14,21],[30,20],[40,10],[62,9],[73,17],[94,19.5],[101,23],[104,27],[103,34-bas]]);
  // ombre du bas de caisse et lumière sur les épaules
  poly(x, P.D, [[9,30-bas],[103,30-bas],[103,34-bas],[9,34-bas]]);
  poly(x, P.L, [[14,21.4],[30,20.4],[31,21.8],[14,22.8]]); poly(x, P.L, [[73,17.6],[94,20.1],[95,21.6],[73,19.4]]);
  // ailes élargies (passages de roues gonflés)
  poly(x, P.D, [[13,32-bas],[16,23],[38,22],[42,32-bas]]); poly(x, P.D, [[68,32-bas],[71,23],[95,22],[100,32-bas]]);
  poly(x, P.M, [[16,31-bas],[18,24.5],[36,23.8],[39,31-bas]]); poly(x, P.M, [[71,31-bas],[73,24.5],[93,23.8],[97,31-bas]]);
  // vitres, montant, reflets
  poly(x, P.G, [[41,11.5],[60,10.5],[70,18],[40,18.5]]); rect(x, P.K, 52, 10, 2, 9);
  poly(x, P.g, [[43,12.5],[48,12],[45,17],[42,17]]); poly(x, P.g, [[56,11.5],[59,11.3],[63,16],[60,16]]);
  rect(x, P.H, 41, 9, 20, 1);
  // rétroviseur, ligne de portière, poignée
  rect(x, P.K, 69, 15, 3, 3); rect(x, P.D, 54, 19, 1, 11 - bas); rect(x, P.D, 68, 19, 1, 11 - bas); rect(x, P.K, 56, 21, 3, 1);
  // phares, feux
  rect(x, P.H, 97, 20, 5, 2); rect(x, P.X, 9, 22, 2, 4);
  // calandre et bouclier
  rect(x, P.K, 100, 25, 4, 1);
}
function deco(x, P) {
  poly(x, P.L, [[44,21],[50,21],[46,30],[40,30]]); poly(x, P.L, [[52,21],[55,21],[51,30],[48,30]]);
  rond(x, P.H, 62, 26, 4.4); rect(x, P.K, 61, 23.6, 1, 5); rect(x, P.K, 63, 23.6, 1, 5);
  rond(x, P.H, 98, 27.5, 1.9); rond(x, P.H, 93.5, 27.5, 1.9);
  rect(x, P.K, 6, 31, 4, 2); rect(x, P.F, 4, 31, 2, 2);
  roue(x, P, 28, 33, 8); roue(x, P, 84, 33, 8);
}
function voiture() {
  const P = {...PAL.car, X: '#e0372a', F: '#ff9a3c'};
  return sprite(112, 42, x => {
    caisse(x, P, {aileron: false});
    rect(x, P.K, 12, 14, 1.6, 7); rect(x, P.K, 16.5, 14.6, 1.6, 6.4);
    poly(x, P.D, [[5,11],[21,12.6],[22,15.4],[6,14]]); rect(x, P.L, 7, 12, 13, 1);
    poly(x, P.K, [[4,9.6],[6.6,9.9],[6.8,14.6],[4.2,14.2]]);
    deco(x, P);
  }, P);
}
// Un pilote original : combinaison, casque sous le bras, gants. Pas de casquette, pour ne rappeler personne.
function pilote() {
  const P = PAL.pil;
  return sprite(28, 50, x => {
    // Le pilote d'origine (préféré par Isaac) : cheveux courts bruns, yeux, sourcils, bouche simple.
    rect(x, P.L, 9, 4, 10, 9); rect(x, P.L, 10, 13, 8, 1); rect(x, P.h, 10, 1, 8, 1); rect(x, P.h, 9, 2, 10, 3); rect(x, P.h, 9, 5, 1, 2); rect(x, P.h, 18, 5, 1, 2); // tête, cheveux
    rect(x, P.K, 11, 8, 1, 2); rect(x, P.K, 15, 8, 1, 2);                                          // yeux
    rect(x, P.h, 10, 6, 3, 1); rect(x, P.h, 14, 6, 3, 1);                                            // sourcils
    rect(x, P.D, 12, 11, 3, 1);                                                                      // bouche
    rect(x, P.L, 8, 8, 1, 2); rect(x, P.L, 19, 8, 1, 2);                                             // oreilles
    rect(x, P.L, 11, 12, 4, 2);                                                                      // cou
    poly(x, P.M, [[7,14],[19,14],[20,30],[6,30]]);                                                   // buste
    rect(x, P.C, 12, 14, 2, 16); rect(x, P.D, 6, 26, 14, 2);                                         // fermeture, ceinture
    poly(x, P.M, [[4,15],[7,14],[7,26],[4,26]]); rect(x, P.B, 3.5, 26, 4, 3);                         // bras gauche, gant
    poly(x, P.M, [[19,14],[22,15],[22,22],[19,22]]);                                                 // bras droit
    rond(x, P.C, 22, 24, 5.4); poly(x, P.V, [[18,22],[26,21],[27,25],[18,25]]); rect(x, P.v, 20, 22, 4, 1); // casque
    rect(x, P.D, 18, 27, 9, 1); rect(x, P.B, 19, 21, 4, 3);                                          // bande du casque, gant
    poly(x, P.M, [[7,30],[12.6,30],[12.3,44],[7.5,44]]); poly(x, P.M, [[13.4,30],[19,30],[18.5,44],[13.7,44]]); // jambes
    rect(x, P.D, 7.5, 36, 5, 1); rect(x, P.D, 13.7, 36, 5, 1);
    rect(x, P.B, 6, 44, 7, 4); rect(x, P.B, 13.5, 44, 7, 4);                                         // bottines
  }, P);
}

  // ----- Mise en page : tout est proportionnel à la largeur de l'écran (300 px de référence) -----
  const wm = document.querySelector('.wordmark');
  el.innerHTML = `<div class="dem-cadre"><div class="dem-logo">${wm ? wm.outerHTML : ''}</div><div class="dem-sous"></div>
<div class="dem-scene"></div><div class="dem-sol"></div><div class="dem-charge">CHARGEMENT<span></span></div><div class="dem-copy">© 2026 ISAAC COFFE</div></div>`;
  const cadre = el.querySelector('.dem-cadre'), scene = el.querySelector('.dem-scene');
  const v = voiture(), p = pilote();
  scene.append(v, p);
  function placer() {
    const u = cadre.clientWidth / 300;
    v.style.width = 112 * 2.2 * u + 'px'; v.style.height = 42 * 2.2 * u + 'px'; v.style.left = '0px';
    p.style.width = 28 * 2.6 * u + 'px'; p.style.height = 50 * 2.6 * u + 'px'; p.style.left = 220 * u + 'px';
  }
  placer(); addEventListener('resize', placer);
  const logo = el.querySelector('.dem-logo'), sous = el.querySelector('.dem-sous'), charge = el.querySelector('.dem-charge');
  const sol = el.querySelector('.dem-sol'), copy = el.querySelector('.dem-copy');
  sous.innerHTML = '<span>COLLECTION</span>'; charge.querySelector('span').textContent = '...';

  // Fluidité (retour d'Isaac, téléphone peu puissant) : toutes les animations sont décrites une seule fois et
  // confiées au navigateur (Web Animations), qui les joue sur la puce graphique sans attendre le reste du jeu.
  // Le logo et sa lueur sont dessinés une fois en image. Pendant ce temps, le jeu se prépare derrière.
  async function logoEnImage() {
    const svg = logo.querySelector('svg'); if (!svg || !svg.viewBox) return;
    const vb = svg.viewBox.baseVal, w = logo.clientWidth, dpr = Math.min(devicePixelRatio || 1, 3);
    const W = Math.round(w * dpr), H = Math.round(w * vb.height / vb.width * dpr), pad = Math.round(16 * dpr);
    const clone = svg.cloneNode(true);
    clone.setAttribute('xmlns', 'http://www.w3.org/2000/svg'); clone.setAttribute('width', W); clone.setAttribute('height', H);
    const img = new Image();
    img.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(new XMLSerializer().serializeToString(clone));
    await img.decode();
    const c = document.createElement('canvas'); c.width = W + 2 * pad; c.height = H + 2 * pad;
    const x = c.getContext('2d');
    if (fond === 'nuit') { x.shadowColor = 'rgba(232,198,106,.35)'; x.shadowBlur = 10 * dpr; x.drawImage(img, pad, pad); x.shadowBlur = 0; x.drawImage(img, pad, pad); }
    else {
      // contour brun foncé : le logo teinté, décalé autour, puis le logo par-dessus
      const t = document.createElement('canvas'); t.width = W; t.height = H;
      const tx = t.getContext('2d'); tx.drawImage(img, 0, 0); tx.globalCompositeOperation = 'source-in'; tx.fillStyle = '#3a2a10'; tx.fillRect(0, 0, W, H);
      [[2, 2], [-1, -1], [1, -1], [-1, 1], [2, 0], [0, 2]].forEach(([a, b]) => x.drawImage(t, pad + a * dpr, pad + b * dpr));
      x.drawImage(img, pad, pad);
    }
    c.style.cssText = `display:block;width:${c.width / dpr}px;height:${c.height / dpr}px;margin:${-pad / dpr}px`;
    logo.replaceChildren(c); logo.classList.add('image');
  }

  const REDUIT = matchMedia('(prefers-reduced-motion: reduce)').matches; // sans animation : image finale, 1,2 s
  const FIN = 4100; // « CHARGEMENT… » reste affiché environ 1,5 s : on profite de l'écran (Isaac)
  let fini = false;
  function finir() {
    if (fini) return; fini = true;
    // (l'écran garde les touchers pendant le fondu : le toucher qui le passe n'appuie pas sur un bouton du jeu)
    const f = el.animate ? el.animate([{opacity: 1}, {opacity: 0}], {duration: 400, easing: 'ease-out', fill: 'forwards'}) : null;
    if (f) f.onfinish = () => el.remove(); else el.remove();
  }
  el.addEventListener('pointerdown', finir);

  // Déroulé (retours d'Isaac) : au départ, l'écran est vide. La route se trace tiret après tiret et la
  // signature monte du bas (0 → 0,5 s) ; le logo tombe (0,4 → 1) ; « COLLECTION » s'écrit (1,2 → 1,7) ;
  // la voiture et le pilote partent du bord de l'écran, quelle que soit sa taille, et viennent au centre
  // (1,7 → 2,55) ; « CHARGEMENT » (2,6) ; on laisse l'image complète, les petits points défilent, puis fondu (4,1).
  function lancer() {
    const u = cadre.clientWidth / 300, r = cadre.getBoundingClientRect();
    cadre.classList.add('go');
    if (REDUIT || !el.animate) { cadre.classList.add('fixe'); return setTimeout(finir, 1200); }
    const an = (e, kf, delay, duration, easing = 'linear', o = {}) => e.animate(kf, {delay, duration, easing, fill: 'both', ...o});
    const tirets = Math.max(1, Math.round(sol.clientWidth / 24));
    an(sol, [{clipPath: 'inset(0 100% 0 0)'}, {clipPath: 'inset(0 0% 0 0)'}], 0, 500, `steps(${tirets}, end)`);
    an(copy, [{transform: 'translate3d(0,60px,0)', opacity: 0}, {transform: 'translate3d(0,0,0)', opacity: .55}], 100, 400, 'cubic-bezier(.33,1,.68,1)');
    const h = -140 * u, y = k => `translate3d(0,${k * h}px,0)`;
    an(logo, [{opacity: 0}, {opacity: 1}], 400, 1);
    an(logo, [
      {transform: y(1), easing: 'ease-in'}, {transform: y(0), offset: .5, easing: 'ease-out'},
      {transform: y(.18), offset: .7, easing: 'ease-in'}, {transform: y(0), offset: .86, easing: 'ease-out'},
      {transform: y(.05), offset: .94, easing: 'ease-in'}, {transform: y(0)}], 400, 600);
    an(sous.firstChild, [{clipPath: 'inset(0 100% 0 0)'}, {clipPath: 'inset(0 0% 0 0)'}], 1200, 500, 'steps(10, end)');
    const dv = r.left + v.offsetLeft + v.offsetWidth + 4, dp = innerWidth - r.left - p.offsetLeft + 4;
    an(v, [{transform: `translate3d(${-dv}px,0,0)`}, {transform: 'translate3d(0,0,0)'}], 1700, 800, 'cubic-bezier(.33,1,.68,1)');
    an(p, [{transform: `translate3d(${dp}px,0,0)`}, {transform: 'translate3d(0,0,0)'}], 1850, 700, 'cubic-bezier(.33,1,.68,1)');
    p.animate([{transform: 'translate3d(0,0,0)'}, {transform: `translate3d(0,${-5 * u}px,0)`}, {transform: 'translate3d(0,0,0)'}], {delay: 2700, duration: 150});
    an(charge, [{opacity: 0}, {opacity: 1}], 2600, 1);
    charge.querySelector('span').animate([{clipPath: 'inset(0 66% 0 0)'}, {clipPath: 'inset(0 -1% 0 0)'}], {duration: 1000, iterations: Infinity, easing: 'steps(3, jump-none)'});
    setTimeout(finir, FIN);
  }
  // L'animation démarre une fois la page chargée, après une courte pause sur le fond ; au plus tard après 2 s.
  function demarrer() {
    if (fini || demarrer.fait) return; demarrer.fait = true;
    Promise.race([logoEnImage().catch(() => {}), new Promise(r => setTimeout(r, 600))]).then(() => setTimeout(lancer, 250));
  }
  if (document.readyState === 'complete') demarrer(); else addEventListener('load', demarrer);
  setTimeout(demarrer, 2000);
})();
