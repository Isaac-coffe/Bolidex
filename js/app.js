(async () => {
const RAR = {
  com: {n:'COMMUNE', ord:1, frame:'linear-gradient(150deg,#d5d9df,#6f7682 50%,#aeb4bf)', badge:'#aeb4bf', stroke:'#c9ced6', chip:'#c9ced6', chipB:'#3e4450', glow:'#2a2e36'},
  peu: {n:'PEU COMMUNE', ord:2, frame:'linear-gradient(150deg,#f0c49a,#8a5a32 50%,#d29a66)', badge:'#d29a66', stroke:'#d29a66', chip:'#e3b386', chipB:'#5a3d24', glow:'#3a2a1e'},
  rare: {n:'RARE', ord:3, frame:'linear-gradient(150deg,#d6ecff,#3f78a8 50%,#8cc4ee)', badge:'#8cc4ee', stroke:'#8cc4ee', chip:'#a9d4f3', chipB:'#2b4a66', glow:'#1c2c40'},
  ultra: {n:'ULTRA RARE', ord:4, frame:'conic-gradient(from 200deg,#e8c66a,#fff3cf,#b98a2e,#ffe9a8,#8f6a1f,#e8c66a)', badge:'#e8c66a', stroke:'#e8c66a', chip:'#e8c66a', chipB:'#5a4a24', glow:'#3d3220', shine:1},
  leg: {n:'LÉGENDAIRE', ord:5, frame:'conic-gradient(from 120deg,#5ee7ff,#a77bff,#ff6ad5,#ffd36a,#6affb0,#5ee7ff)', badge:'linear-gradient(90deg,#5ee7ff,#a77bff,#ff6ad5,#ffd36a)', stroke:'url(#iris)', chip:'#d1b8ff', chipB:'#4a3a7a', glow:'#2e2456', shine:1}
};

const SIL = {
  sport:'<path d="M10 80C10 71 22 64 42 62L96 57C116 45 140 39 165 39L192 39C212 41 226 50 242 56L276 61C289 63 294 69 294 77L294 86L10 86Z" fill="#d3d7df"/><path d="M120 54C132 46 146 42 160 42L170 53Z" fill="#1f2330"/><circle cx="70" cy="86" r="19" fill="#12141b"/><circle cx="70" cy="86" r="10" fill="#8d95a3"/><circle cx="236" cy="86" r="19" fill="#12141b"/><circle cx="236" cy="86" r="10" fill="#8d95a3"/>',
  suv:'<path d="M12 86L12 62C12 56 18 52 30 50L70 46C90 30 110 22 140 22L200 22C222 23 236 32 250 44L280 50C290 52 294 58 294 66L294 86Z" fill="#d3d7df"/><path d="M96 46C110 32 124 28 140 28L170 28L170 46Z M178 28L198 28C214 29 226 36 236 46L178 46Z" fill="#1f2330"/><circle cx="70" cy="86" r="21" fill="#12141b"/><circle cx="70" cy="86" r="11" fill="#8d95a3"/><circle cx="236" cy="86" r="21" fill="#12141b"/><circle cx="236" cy="86" r="11" fill="#8d95a3"/>',
  proto:'<path d="M6 84C6 76 18 71 40 69L112 63C130 51 150 47 172 47L198 48C214 52 230 60 250 62L290 64C294 66 296 72 294 84Z" fill="#d3d7df"/><path d="M134 60C146 52 158 50 172 50L178 60Z" fill="#1f2330"/><path d="M262 62L270 40L290 40L292 64Z" fill="#b9bec8"/><circle cx="64" cy="84" r="18" fill="#12141b"/><circle cx="64" cy="84" r="9" fill="#8d95a3"/><circle cx="240" cy="84" r="18" fill="#12141b"/><circle cx="240" cy="84" r="9" fill="#8d95a3"/>',
  vintage:'<path d="M70 70L70 34L150 30L176 34L176 70Z" fill="#c9c4b8"/><path d="M82 40L164 38L164 60L82 62Z" fill="#1f2330"/><path d="M40 82L40 72L176 66L246 66L262 76L262 82Z" fill="#d3d7df"/><circle cx="84" cy="84" r="22" fill="none" stroke="#12141b" stroke-width="5"/><circle cx="84" cy="84" r="4" fill="#8d95a3"/><circle cx="226" cy="84" r="22" fill="none" stroke="#12141b" stroke-width="5"/><circle cx="226" cy="84" r="4" fill="#8d95a3"/>'
};
const sil = k => `<svg viewBox="0 0 300 110" width="300" height="110" aria-hidden="true"><ellipse cx="152" cy="99" rx="140" ry="6" fill="#000" opacity=".55"/>${SIL[k]}</svg>`;

const FONDS = {defaut:'Par défaut', carbone:'Endurance et GT', f1:'Formule 1', rallye:'Rallye', dunes:'Rallye-raid', concept:'Concepts et fiction', avantguerre:'Avant-guerre', electrique:'Électriques', records:'Records de vitesse', utilitaire:'Utilitaires', toutterrain:'Tout-terrain et 4x4', prestige:'Prestige et limousines'};
// Le fond est choisi automatiquement à partir des données, par ordre de priorité.
const fondDe = c => c.etiq.includes('concept') ? 'concept'
  : c.debut < 1940 ? 'avantguerre'
  : c.course === 'GT/Endurance' || c.course === 'Endurance' ? 'carbone' : c.course === 'Formule 1' || c.course === 'Formule E' ? 'f1' : c.course === 'Rallye' ? 'rallye' : c.course === 'Rallye-raid' ? 'dunes'
  : c.energie === 'Électrique' ? 'electrique'
  : c.etiq.includes('record') ? 'records' : c.etiq.includes('prestige') ? 'prestige' : c.etiq.includes('utilitaire') ? 'utilitaire' : c.etiq.includes('tout-terrain') ? 'toutterrain'
  : 'defaut';

const response = await fetch('./data/cartes.json');
if (!response.ok) throw new Error('Chargement des cartes impossible : ' + response.status);
const CARS = await response.json();
if (!Array.isArray(CARS)) throw new Error('Le fichier des cartes doit contenir un tableau.');
CARS.forEach(c => { c.fond = fondDe(c); c.marque = c.marque || 'Porsche'; c.pays = c.pays || 'Allemagne'; });
// Numérotation par série, comme les séries de cartes à collectionner : une série par liste de marque
// (la série Porsche contient aussi Lohner-Porsche, Cisitalia…). « N° 019 / 114 » = 19e carte d'une série de 114.
const SERIES = {};
CARS.forEach(c => { const s = SERIES[c.liste || 'porsche'] ||= {cartes: [], marques: {}}; s.cartes.push(c); s.marques[c.marque] = (s.marques[c.marque] || 0) + 1; });
Object.values(SERIES).forEach(s => {
  const nom = Object.entries(s.marques).sort((a, b) => b[1] - a[1])[0][0];
  s.cartes.forEach((c, i) => { c.num = i + 1; c.serieN = s.cartes.length; c.serie = nom; });
});
const ordreSerie = c => c.serie + ' ' + String(c.num).padStart(5, '0');
// Une marque partage son emblème ou ses initiales sur toutes ses cartes.
const LOGOS = {};
CARS.forEach(c => { const l = LOGOS[c.marque] ||= {}; if (c.logo && !l.logo) l.logo = c.logo; if (c.logo_initiales && !l.ini) l.ini = c.logo_initiales; });
CARS.forEach(c => { if (!c.logo && LOGOS[c.marque].logo) c.logo = LOGOS[c.marque].logo; if (!c.logo_initiales && LOGOS[c.marque].ini) c.logo_initiales = LOGOS[c.marque].ini; });
// Seules les cartes validées par Isaac (case « vue » de la page Vérification) apparaissent dans le
// Bolidex et dans l'onglet Cartes de l'admin : une série en préparation reste invisible.
// Les pages Vérification et Choix des photos montrent toujours tout. Ajouté par Claude (IA).
const GAL = CARS.filter(c => c.validee);
const N = GAL.length;
// Version admin (adresse …/admin.html ou …/?admin) : toutes les cartes, sans rien de caché, et les outils.
// Quand la collection à débloquer existera, la version normale masquera des cartes ; celle-ci jamais.
const ADMIN = new URLSearchParams(location.search).has('admin');
if (ADMIN) {
  document.title = 'Bolidex · Admin';
  document.body.classList.add('admin');
  document.querySelector('link[rel=icon]')?.setAttribute('href', './images/icon-admin-192.png');
  document.querySelector('meta[name=theme-color]')?.setAttribute('content', '#16120a');
  const nav = document.createElement('nav');
  nav.className = 'adm';
  nav.setAttribute('aria-label', 'Outils admin');
  nav.innerHTML = '<span class="adm-t"><span class="adm-long">Mode </span>admin</span><a href="./?admin" aria-current="page">Cartes</a><a id="adm-photos" href="./photos.html"><span class="adm-long">Choix des p</span><span class="adm-court">P</span>hotos</a><a id="adm-verif" href="./?admin&verif">Vérif<span class="adm-long">ication</span></a>';
  document.body.prepend(nav);
  // Jauge de motivation : où en est le Bolidex sur les ~30 000 voitures visées (estimation).
  const OBJECTIF = 30000, pct = Math.min(100, CARS.length / OBJECTIF * 100);
  const jauge = document.createElement('div');
  jauge.className = 'adm-prog';
  jauge.setAttribute('role', 'progressbar');
  jauge.setAttribute('aria-valuemin', '0'); jauge.setAttribute('aria-valuemax', OBJECTIF); jauge.setAttribute('aria-valuenow', CARS.length);
  jauge.setAttribute('aria-label', 'Avancement du Bolidex');
  jauge.innerHTML = `<span class="adm-prog-l">Bolidex</span><span class="adm-prog-t"><i style="width:${Math.max(pct, 0.6).toFixed(2)}%"></i></span><span class="adm-prog-n"><b>${CARS.length.toLocaleString('fr-FR')}</b>/<span class="adm-long">${OBJECTIF.toLocaleString('fr-FR')}</span><span class="adm-court">30k</span> <span class="adm-prog-p">· ${pct.toLocaleString('fr-FR', {maximumFractionDigits: 1})} %</span></span>`;
  nav.append(jauge);
  // Le bandeau reste en haut : la barre de filtres, l'écran des marques et la carte ouverte se placent juste dessous.
  const hauteur = () => document.documentElement.style.setProperty('--adm-h', nav.offsetHeight + 'px');
  hauteur(); addEventListener('resize', hauteur);
}

const fr = n => n.toLocaleString('fr-FR').replace(/\u202f/g, '\u00a0');
const esc = s => String(s).replace(/[&<>"']/g, ch => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[ch]));
const years = c => c.fin === null ? `depuis ${c.debut}` : c.fin === c.debut ? `${c.debut}` : `${c.debut} – ${c.fin}`;
const FLAGS = {Allemagne:['#000','#d00','#ffce00'], Autriche:['#c8102e','#fff','#c8102e'], Italie:['#009246','#fff','#ce2b37'], France:['#0055a4','#fff','#ef4135'], Monaco:['#ce1126','#fff']}; // Monaco ajouté par Claude (IA) pour Venturi
const VERT = ['Italie', 'France'];
const flag = p => FLAGS[p] ? `<div class="flag" style="${VERT.includes(p) ? 'flex-direction:row' : ''}">${FLAGS[p].map(x => `<i style="background:${x}"></i>`).join('')}</div>` : '';

// Barèmes des compteurs, communs à toutes les cartes.
const STATS = [
 {k:'puissance', lb:'Puissance', u:'ch', best:'max', pct:v => v / 1000},
 {k:'couple', lb:'Couple', u:'Nm', best:'max', pct:v => v / 1400},
 {k:'vmax', lb:'Vmax', u:'km/h', best:'max', pct:v => v / 400},
 {k:'acc', lb:'0-100', u:'s', best:'min', pct:v => (15 - v) / 13},
 {k:'poids', lb:'Poids', u:'kg', best:'min', pct:v => (2500 - v) / 2000}
];
const bestOf = (c, s) => (c[s.k] || []).length ? (s.best === 'max' ? Math.max(...c[s.k]) : Math.min(...c[s.k])) : null;
const A = 122.5, C = 163.4;
// Jauge à deux niveaux pour une carte qui couvre plusieurs versions (idée d'Isaac, décembre 2026) :
// trait plein jusqu'à la version la plus modeste, puis trait plus clair jusqu'à la plus forte,
// et « 40–150 » écrit au centre. Écrit par Claude (IA).
function dial(val, unit, label, pct, stroke, range, pctMax) {
  const p = val === null ? 0 : Math.max(0.03, Math.min(1, pct));
  const q = pctMax === undefined ? p : Math.max(p, Math.min(1, pctMax));
  const delta = q > p + 0.005
    ? `<circle cx="32" cy="32" r="26" fill="none" stroke="${stroke}" stroke-width="4" stroke-linecap="round" stroke-opacity=".45" stroke-dasharray="${(A * q).toFixed(1)} ${C}" transform="rotate(135 32 32)"/>`
    : '';
  const long = String(val).length > 6;
  return `<div class="g"><div class="dial"><svg width="64" height="64" viewBox="0 0 64 64" aria-hidden="true">
<circle cx="32" cy="32" r="26" fill="none" stroke="#262b36" stroke-width="4" stroke-dasharray="${A} ${C}" transform="rotate(135 32 32)"/>
${delta}
${val === null ? '' : `<circle cx="32" cy="32" r="26" fill="none" stroke="${stroke}" stroke-width="4" stroke-linecap="round" stroke-dasharray="${(A * p).toFixed(1)} ${C}" transform="rotate(135 32 32)"/>`}
</svg><div class="val"><b${long ? ' class="plage"' : ''}>${val === null ? '?' : esc(val)}</b><small>${val === null ? 'inconnu' : unit}</small></div></div>
<span class="lb">${label}</span><span class="rg">${range || ''}</span></div>`;
}
function dials(c) {
  const r = RAR[c.rar];
  const out = STATS.map(s => {
    const arr = (c[s.k] || []).filter(x => typeof x === 'number');
    if (!arr.length) return dial(null, s.u, s.lb, 0, r.stroke, '');
    const lo = Math.min(...arr), hi = Math.max(...arr);
    if (arr.length > 1 && hi > lo) {
      const modeste = s.best === 'max' ? lo : hi, fort = s.best === 'max' ? hi : lo;
      return dial(`${fr(lo)}–${fr(hi)}`, s.u, s.lb, s.pct(modeste), r.stroke, 'selon version', s.pct(fort));
    }
    return dial(fr(lo), s.u, s.lb, s.pct(lo), r.stroke, '');
  });
  const pv = c.prod ? (c.prodApprox ? '≈ ' : '') + fr(c.prod) : null;
  out.push(c.prod
    ? dial(pv, 'ex.', 'Production', 1 - Math.log10(c.prod) / 6, r.stroke, '')
    : `<div class="g"><div class="dial"><svg width="64" height="64" viewBox="0 0 64 64" aria-hidden="true"><circle cx="32" cy="32" r="26" fill="none" stroke="#262b36" stroke-width="4" stroke-dasharray="${A} ${C}" transform="rotate(135 32 32)"/></svg><div class="val"><b style="font-size:11px">${esc(c.prodTxt)}</b></div></div><span class="lb">Production</span><span class="rg"></span></div>`);
  return out.join('');
}
const chips = c => {
  const r = RAR[c.rar];
  const list = [c.cat, c.carro, c.course].filter(Boolean);
  return list.map((t, i) => `<span class="chip" style="${i === 0 ? `color:${r.chip};border-color:${r.chipB}` : ''}">${esc(t)}</span>`).join('');
};

const PIXB = cls => `<svg class="${cls}" viewBox="0 0 5 7" aria-hidden="true"><path d="M0 0h1v1h-1zM1 0h1v1h-1zM2 0h1v1h-1zM3 0h1v1h-1zM0 1h1v1h-1zM4 1h1v1h-1zM0 2h1v1h-1zM4 2h1v1h-1zM0 3h1v1h-1zM1 3h1v1h-1zM2 3h1v1h-1zM3 3h1v1h-1zM0 4h1v1h-1zM4 4h1v1h-1zM0 5h1v1h-1zM4 5h1v1h-1zM0 6h1v1h-1zM1 6h1v1h-1zM2 6h1v1h-1zM3 6h1v1h-1z" fill="currentColor"/></svg>`;
const brandMark = (c, cls) => c.logo
  ? `<img class="${cls}" src="${esc(c.logo)}" alt="" title="${esc([c.credit_logo?.auteur, c.credit_logo?.licence].filter(Boolean).join(' · '))}">`
  : c.logo_initiales
    ? `<span class="${cls} plate"><img src="${esc(c.logo_initiales)}" alt=""></span>`
    : `<span class="${cls} nologo">${esc((c.marque || '').slice(0, 2).toUpperCase())}</span>`;
// Bas du recto : si la marque de la carte n’est pas celle de sa série (Cisitalia ou Lohner-Porsche dans la série Porsche),
// on écrit « Cisitalia · série Porsche » pour que le numéro « N° 003 / 114 » se comprenne. (Claude, IA, décembre 2026.)
function recto(c) {
  const r = RAR[c.rar];
  return `<div class="card" style="background:${r.frame}"><div class="card-in"><img class="bg" src="fonds/${c.fond}.jpg" alt="">${r.shine ? '<div class="shine"></div>' : ''}
<div class="c"><div class="top"><span class="bdg" style="background:${r.badge}">${r.n}</span><span class="yrs">${years(c)}</span></div>
<div class="photo" style="background:${r.frame}"><div style="background:radial-gradient(ellipse at 50% 78%,${r.glow} 0%,#12141c 62%,#0d0f16 100%)">${c.image ? `<img src="${esc(c.image)}" alt="${esc(c.nom)}">` : sil(c.sil)}</div></div>
<div><div class="brand">${brandMark(c, 'logo')}${flag(c.pays)}<span>${c.marque} · ${c.pays}</span></div>
<div class="name">${esc(c.nom)}</div><div class="chips">${chips(c)}</div></div>
<div class="gauges">${dials(c)}</div>
<div class="foot"><span>${c.marque}${c.marque !== c.serie ? ' · série ' + esc(c.serie) : (c.fond !== 'defaut' ? ' · ' + esc(FONDS[c.fond].toLowerCase()) : '')}</span><span class="num">N° ${String(c.num).padStart(3, '0')} / ${c.serieN}${PIXB('pixb')}</span></div></div></div></div>`;
}
function verso(c) {
  const r = RAR[c.rar];
  const rows = [['Moteur', c.moteur], ['Énergie', c.energie], ['Position du moteur', c.position], ['Transmission', c.trans], ['Boîte', c.boite], ['Catégorie', [c.cat, c.carro].join(' · ')]];
  return `<div class="card" style="background:${r.frame}"><div class="card-in"><img class="bg" src="fonds/${c.fond}.jpg" alt=""><div class="veil"></div>${PIXB('wm')}
<div class="c"><div class="vh"><span class="name">${esc(c.nom)}</span><span class="bdg" style="background:${r.badge}">${r.n}</span></div>
<div class="specs">${rows.map(([k, v]) => `<div><span>${k}</span><span>${esc(v || '—')}</span></div>`).join('')}</div>
${c.histo ? `<p class="histo">${esc(c.histo)}</p>` : '<p class="histo" style="color:#8d95a3">Historique à venir.</p>'}
${c.info ? `<div class="info" style="border:1px solid ${r.chipB}"><b style="color:${r.chip}">INFO</b>${esc(c.info)}</div>` : ''}
<div class="foot"><a href="https://fr.wikipedia.org/w/index.php?search=${encodeURIComponent(c.wiki_fr || c.nom)}">Wikipédia ↗</a><span>${c.credit_image?.auteur ? `Photo : ${esc(c.credit_image.auteur)}` : c.image ? 'Photo : Wikimedia Commons' : 'Photo : à venir'}</span></div></div></div></div>`;
}
function tile(c) {
  const r = RAR[c.rar], pw = bestOf(c, STATS[0]);
  return `<button class="tile" data-id="${c.id}" style="background:${r.frame}" aria-label="${esc(c.nom)}"><div class="tile-in"><img class="bg" src="fonds/${c.fond}.jpg" alt="">
<div class="t-top"><span class="badge" style="background:${r.badge}">${r.n}</span>${favs.has(c.id) ? '<span class="star">★</span>' : ''}</div>
<div class="pic" style="background:${r.frame}"><div style="background:radial-gradient(ellipse at 50% 78%,${r.glow} 0%,#12141c 62%,#0d0f16 100%)">${c.image ? `<img src="${esc(c.image)}" alt="" loading="lazy" decoding="async">` : sil(c.sil)}</div></div>
<div class="t-brand">${brandMark(c, 'tlogo')}${flag(c.pays)}<span class="t-mq">${esc(c.marque)}</span></div>
<div class="nm">${esc(c.nom)}</div><div class="sub">${years(c)}${pw ? ' · ' + fr(pw) + ' ch' : ''}</div>
<div class="t-foot"><span>N° ${String(c.num).padStart(3, '0')}</span>${PIXB('pixb')}</div></div></button>`;
}

// Favoris : gardés dans ce navigateur seulement.
let favs = new Set();
try { favs = new Set(JSON.parse(localStorage.getItem('bolidex-favoris') || '[]')); } catch (e) {}
const saveFavs = () => { try { localStorage.setItem('bolidex-favoris', JSON.stringify([...favs])); } catch (e) {} };

const $ = id => document.getElementById(id);
const fill = (sel, vals, fmt) => sel.insertAdjacentHTML('beforeend', vals.map(v => `<option value="${esc(v)}">${esc(fmt ? fmt(v) : v)}</option>`).join(''));
// Rareté : initiales à sélection multiple, comme sur Wikimaster.
const RCODE = {leg:'L', ultra:'UR', rare:'R', peu:'PC', com:'C'};
const rarSel = new Set();
function drawRars() {
  $('rars').innerHTML = Object.keys(RCODE).map(k => `<button class="rc ${k === 'leg' ? 'leg' : ''}" data-r="${k}" aria-pressed="${rarSel.has(k)}" title="${RAR[k].n.charAt(0) + RAR[k].n.slice(1).toLowerCase()}" style="color:${k === 'leg' ? '' : RAR[k].badge}"><span>${RCODE[k]}</span></button>`).join('')
    + (rarSel.size ? '<button class="rst" id="rst">✕ Réinitialiser rareté</button>' : '');
}
$('rars').addEventListener('click', e => {
  if (e.target.closest('#rst')) { rarSel.clear(); } else { const b = e.target.closest('.rc'); if (!b) return; rarSel.has(b.dataset.r) ? rarSel.delete(b.dataset.r) : rarSel.add(b.dataset.r); }
  drawRars(); render();
});
drawRars();
// Époques par décennie ; les débuts de l'automobile sont regroupés.
const EPOQUES = [['1885-1919', 'Les pionnières (avant 1920)'], ['1920-1939', 'Entre-deux-guerres (1920 – 1939)'], ...[1940, 1950, 1960, 1970, 1980, 1990, 2000, 2010, 2020].map(d => [`${d}-${d + 9}`, `Années ${d}`])];
fill($('f-epoque'), EPOQUES.map(e => e[0]).reverse(), v => EPOQUES.find(e => e[0] === v)[1]);
// Marques : écran de sélection façon jeu de course.
let brand = '';
const BRANDS = [...new Set(GAL.map(c => c.marque))].map(m => ({m, pays: GAL.find(c => c.marque === m).pays, n: GAL.filter(c => c.marque === m).length}));
const initials = m => m.split(/[\s-]+/).map(w => w[0]).join('').slice(0, 3).toUpperCase();
const SOON = ['Alpine', 'BMW', 'Citroën', 'Ferrari', 'Lamborghini', 'Mercedes-Benz', 'Peugeot', 'Renault'];
// Écran des marques : l'emblème, sinon le badge d'initiales découpé dans le vrai logo, sinon les initiales.
function brandLogo(m) {
  const l = LOGOS[m] || {};
  if (l.logo) return `<span class="lg"><img src="${esc(l.logo)}" alt=""></span>`;
  if (l.ini) return `<span class="lg plate"><img src="${esc(l.ini)}" alt=""></span>`;
  return `<span class="lg ring">${esc(initials(m))}</span>`;
}
function drawBrands() {
  const all = [...BRANDS.map(b => ({...b, on: 1})), ...SOON.filter(m => !BRANDS.some(b => b.m === m)).map(m => ({m, n: 0}))].sort((x, y) => x.m.localeCompare(y.m, 'fr'));
  $('bgrid').innerHTML = `<button class="bt" data-b="" aria-pressed="${!brand}"><span class="all">Toutes</span></button>`
    + all.map(b => `<button class="bt" data-b="${esc(b.m)}" aria-pressed="${brand === b.m}" ${b.on ? '' : 'disabled'} aria-label="${esc(b.m)}${b.on ? ', ' + b.n + ' cartes' : ', à venir'}">${b.on ? `<span class="nb">${b.n}</span>` : ''}${brandLogo(b.m)}<span class="bn">${esc(b.m)}</span></button>`).join('');
}
$('brands-btn').addEventListener('click', () => { drawBrands(); $('bs').hidden = false; });
$('bs-close').addEventListener('click', () => { $('bs').hidden = true; });
$('bgrid').addEventListener('click', e => { const b = e.target.closest('.bt'); if (!b || b.disabled) return; brand = b.dataset.b; $('bs').hidden = true; render(); });
$('active').addEventListener('click', e => { if (e.target.closest('.pill')) { brand = ''; render(); } });
fill($('f-cat'), [...new Set(GAL.map(c => c.cat))].sort());
// Transmission : trois catégories fixes. Une carte « Propulsion ou intégrale » apparaît dans les deux.
const TRANSMISSIONS = [['Propulsion', /propulsion|roues? arri[eè]re/i], ['Traction', /\btraction\b|roues? avant/i], ['Intégrale', /int[ée]grale|4\s*x\s*4/i]];
CARS.forEach(c => { c.transCats = TRANSMISSIONS.filter(([, re]) => re.test(c.trans || '')).map(([n]) => n); });
fill($('f-trans'), TRANSMISSIONS.map(([n]) => n));

let onlyFav = false, list = [];
function render() {
  const q = $('q').value.trim().toLowerCase(), fc = $('f-cat').value, ft = $('f-trans').value, fe = $('f-epoque').value, so = $('sort').value;
  list = GAL.filter(c => (!q || (c.nom + ' ' + c.cat + ' ' + c.carro + ' ' + c.course).toLowerCase().includes(q))
    && (!rarSel.size || rarSel.has(c.rar)) && (!brand || c.marque === brand) && (!fc || c.cat === fc) && (!ft || c.transCats.includes(ft))
    && (!fe || (c.debut >= +fe.split('-')[0] && c.debut <= +fe.split('-')[1])) && (!onlyFav || favs.has(c.id)));
  const key = {
    num: ordreSerie, annee: c => c.debut, nom: c => c.nom, rar: c => RAR[c.rar].ord,
    puissance: c => bestOf(c, STATS[0]), vmax: c => bestOf(c, STATS[2]),
    acc: c => bestOf(c, STATS[3]), poids: c => bestOf(c, STATS[4]), prod: c => c.prod || null
  }[so];
  const sign = dirAsc ? 1 : -1;
  list.sort((a, b) => {
    const x = key(a), y = key(b);
    if (x === null || y === null) return x === y ? ordreSerie(a).localeCompare(ordreSerie(b)) : x === null ? 1 : -1; // les données manquantes toujours à la fin
    return sign * (typeof x === 'string' ? x.localeCompare(y, 'fr') : x - y) || ordreSerie(a).localeCompare(ordreSerie(b));
  });
  $('dir').innerHTML = dirAsc ? '<b>↑</b>Croissant' : '<b>↓</b>Décroissant';
  $('grid').innerHTML = list.map(tile).join('');
  $('empty').hidden = list.length > 0;
  $('count').innerHTML = `${ADMIN ? 'Cartes validées' : 'Collection'} <b>${list.length}</b> / ${N}`;
  $('hud').innerHTML = `<span><b>${N}</b>cartes</span><span><b>${GAL.filter(c => c.rar === 'leg').length}</b>légendaires</span><span><b>${BRANDS.length}</b>marques</span><span><b>${favs.size}</b>favoris</span>`;
  $('mq-cur').textContent = brand || 'Toutes';
  if (ADMIN) { const l = brand && GAL.find(c => c.marque === brand); $('adm-photos').href = './photos.html' + (l ? '?marque=' + (l.liste || 'porsche') : ''); $('adm-verif').href = './?admin&verif' + (l ? '=' + (l.liste || 'porsche') : ''); }
  $('active').innerHTML = brand ? `<button class="pill" aria-label="Retirer le filtre marque">${esc(brand)} ✕</button>` : '';
  const filtres = q || fc || ft || fe || brand || rarSel.size || onlyFav || so !== 'num' || !dirAsc;
  $('reset').hidden = !filtres;
}
// Sens du tri : chaque critère a son sens naturel, que le bouton inverse.
const DIR0 = {num: 1, annee: 0, nom: 1, rar: 0, puissance: 0, vmax: 0, acc: 1, poids: 1, prod: 1};
let dirAsc = true;
['q', 'f-cat', 'f-trans', 'f-epoque'].forEach(id => $(id).addEventListener('input', render));
$('sort').addEventListener('input', () => { dirAsc = !!DIR0[$('sort').value]; render(); });
$('dir').addEventListener('click', () => { dirAsc = !dirAsc; render(); });
$('favs').addEventListener('click', () => { onlyFav = !onlyFav; $('favs').setAttribute('aria-pressed', onlyFav); render(); });
// Un seul bouton pour tout remettre à zéro : recherche, filtres, marque, rareté, favoris et tri.
$('reset').addEventListener('click', () => {
  ['q', 'f-cat', 'f-trans', 'f-epoque'].forEach(id => { $(id).value = ''; });
  $('sort').value = 'num'; dirAsc = true; brand = ''; rarSel.clear(); drawRars();
  onlyFav = false; $('favs').setAttribute('aria-pressed', 'false');
  render();
});

// Carte ouverte en grand, qui se retourne d'un tap.
let cur = -1;
function fit() {
  const s = Math.min((innerWidth - 24) / 360, (innerHeight - 90 - (ADMIN ? document.querySelector('.adm').offsetHeight : 0)) / 560, 1.4);
  $('flip').style.transform = `scale(${s})`;
  $('stage').style.width = 360 * s + 'px'; $('stage').style.height = 560 * s + 'px';
}
function show(i) {
  cur = (i + list.length) % list.length; const c = list[cur];
  $('flipin').classList.remove('back');
  $('flipin').innerHTML = `<div class="face">${recto(c)}</div><div class="face verso">${verso(c)}</div>`;
  const on = favs.has(c.id); $('star').textContent = on ? '★' : '☆'; $('star').classList.toggle('on', on);
  $('star').setAttribute('aria-label', on ? 'Retirer des favoris' : 'Ajouter aux favoris');
  $('ov').hidden = false; fit();
}
const hide = () => { $('ov').hidden = true; cur = -1; };
$('grid').addEventListener('click', e => { const t = e.target.closest('.tile'); if (t) show(list.findIndex(c => c.id === t.dataset.id)); });
$('flipin').addEventListener('click', e => { if (!e.target.closest('a')) $('flipin').classList.toggle('back'); });
$('turn').addEventListener('click', () => $('flipin').classList.toggle('back'));
$('prev').addEventListener('click', () => show(cur - 1));
$('next').addEventListener('click', () => show(cur + 1));
$('close').addEventListener('click', hide);
$('ov').addEventListener('click', e => { if (e.target === $('ov')) hide(); });
$('star').addEventListener('click', () => { const id = list[cur].id; favs.has(id) ? favs.delete(id) : favs.add(id); saveFavs(); const k = cur; render(); show(Math.max(0, Math.min(k, list.length - 1))); if (!list.length) hide(); });
addEventListener('keydown', e => { if (e.key === 'Escape' && !$('bs').hidden) { $('bs').hidden = true; return; } if ($('ov').hidden) return; if (e.key === 'Escape') hide(); if (e.key === 'ArrowLeft') show(cur - 1); if (e.key === 'ArrowRight') show(cur + 1); if (e.key === ' ') { e.preventDefault(); $('flipin').classList.toggle('back'); } });
addEventListener('resize', () => { if (!$('ov').hidden) fit(); });

render();

// Page de vérification (admin, …/?admin&verif=ferrari) : toutes les cartes d'une série, recto et verso côte à côte,
// avec les doutes signalés par Claude et les cases vides. Chaque carte peut être cochée « vue » (gardé dans ce navigateur).
// Ajoutée par Claude (IA) pour accélérer la vérification finale d'une série.
const VERIF = ADMIN ? new URLSearchParams(location.search).get('verif') : null;
if (VERIF !== null) {
  const series = [...new Set(CARS.map(c => c.liste || 'porsche'))];
  const serie = series.includes(VERIF) ? VERIF : series[series.length - 1];
  let vus = new Set();
  try { vus = new Set(JSON.parse(localStorage.getItem('bolidex-vus-' + serie) || '[]')); } catch (e) {}
  // Une photo déjà validée dans le dépôt compte comme vue. « Envoyer les vues » enregistre les autres
  // dans le dépôt (demande GitHub lue par le robot « Appliquer les choix ») : Claude et les robots
  // savent alors que ces photos sont validées et n'y touchent plus. Ajouté par Claude (IA).
  CARS.forEach(c => { if ((c.liste || 'porsche') === serie && c.validee) vus.add(c.id); });
  const aEnvoyer = () => CARS.filter(c => (c.liste || 'porsche') === serie && vus.has(c.id) && !c.validee).map(c => c.id);
  // Décocher une carte déjà validée la retire du jeu au prochain envoi (demande d'Isaac). Claude (IA).
  const aRetirer = () => CARS.filter(c => (c.liste || 'porsche') === serie && !vus.has(c.id) && c.validee).map(c => c.id);
  const nEnvoi = () => aEnvoyer().length + aRetirer().length;
  const libelleEnvoi = () => { const v = aEnvoyer().length, r = aRetirer().length; return `Envoyer (${[v || !r ? `${v} vue${v > 1 ? 's' : ''}` : '', r ? `${r} retirée${r > 1 ? 's' : ''}` : ''].filter(Boolean).join(', ')})`; };
  let recherche = '';
  const norm = t => (t || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '');
  const filtre = () => document.querySelectorAll('.vf-c').forEach(sec => {
    const c = CARS.find(x => x.id === sec.dataset.id);
    sec.hidden = !!recherche && !norm(`${c.nom} ${c.id} ${c.marque} ${c.modele || ''}`).includes(norm(recherche));
  });
  const VIDES = [['prod', 'production'], ['puissance', 'puissance'], ['couple', 'couple'], ['vmax', 'Vmax'], ['acc', '0-100'], ['poids', 'poids'], ['moteur', 'moteur'], ['boite', 'boîte']];
  const vides = c => VIDES.filter(([k]) => c[k] == null || c[k] === '' || (Array.isArray(c[k]) && !c[k].length)).map(([, n]) => n);
  let seulDoutes = false, masquerVus = false;
  try { masquerVus = localStorage.getItem('bolidex-masquer-vus') === '1'; } catch (e) {}
  const dessine = () => {
    const cartes = CARS.filter(c => (c.liste || 'porsche') === serie).sort((a, b) => ordreSerie(a).localeCompare(ordreSerie(b)))
      .filter(c => (!seulDoutes || c.doute) && (!masquerVus || !vus.has(c.id)));
    const s = Math.min(1, (innerWidth - 32) / 360);
    $('count').innerHTML = `Vérification · ${esc(serie)} <b>${vus.size}</b> / ${CARS.filter(c => (c.liste || 'porsche') === serie).length} vues`;
    $('grid').className = 'vf';
    $('grid').innerHTML = `<div class="vf-bar"><label class="vf-serie"><span>Série</span><select id="vf-serie" aria-label="Série">${series.map(x => `<option value="${esc(x)}"${x === serie ? ' selected' : ''}>${esc(x)}</option>`).join('')}</select></label><button id="vf-doutes" aria-pressed="${seulDoutes}">Seulement les doutes</button><button id="vf-vus" aria-pressed="${masquerVus}">Masquer les vues</button><button id="vf-envoi"${nEnvoi() ? '' : ' disabled'}>${libelleEnvoi()}</button><input id="vf-q" type="search" placeholder="Rechercher une carte" aria-label="Rechercher une carte" value="${esc(recherche)}"></div>`
      + (!cartes.length ? '<p class="empty">Plus aucune carte à vérifier ici. Bravo !</p>' : '') + cartes.map(c => `<section class="vf-c${vus.has(c.id) ? ' vu' : ''}" data-id="${c.id}"><div class="vf-h"><b>${esc(c.nom)}</b><span>${c.id}</span>
<label><input type="checkbox"${vus.has(c.id) ? ' checked' : ''}> vue</label></div>
${c.doute ? `<p class="vf-doute">⚠ ${esc(c.doute)}</p>` : ''}${vides(c).length ? `<p class="vf-vide">Vide : ${vides(c).join(', ')}</p>` : ''}
<div class="vf-cartes">${[recto(c), verso(c)].map(h => `<div class="vf-k" style="width:${360 * s}px;height:${560 * s}px"><div style="transform:scale(${s});transform-origin:top left">${h}</div></div>`).join('')}</div></section>`).join('');

    filtre();
  };
  ['bar', 'empty'].forEach(k => { const e = document.querySelector('.' + k) || $(k); if (e) e.hidden = true; });
  document.querySelector('.bar').style.display = 'none';
  $('adm-verif').setAttribute('aria-current', 'page'); document.querySelector('.adm a[href="./?admin"]').removeAttribute('aria-current');
  $('grid').addEventListener('input', e => { if (e.target.id === 'vf-q') { recherche = e.target.value; filtre(); } });
  $('grid').addEventListener('change', e => {
    if (e.target.id === 'vf-serie') { location.href = './?admin&verif=' + encodeURIComponent(e.target.value); return; }
    const sec = e.target.closest('.vf-c'); if (!sec) return;
    e.target.checked ? vus.add(sec.dataset.id) : vus.delete(sec.dataset.id);
    sec.classList.toggle('vu', e.target.checked);
    try { localStorage.setItem('bolidex-vus-' + serie, JSON.stringify([...vus])); } catch (er) {}
    $('count').querySelector('b').textContent = vus.size;
    const envoi = $('vf-envoi'); if (envoi) { envoi.disabled = !nEnvoi(); envoi.textContent = libelleEnvoi(); }
    // Filtre « Masquer les vues » : la carte cochée quitte la liste après un court instant.
    if (masquerVus && e.target.checked) setTimeout(dessine, 600);
  });
  $('grid').addEventListener('click', e => {
    if (e.target.id === 'vf-doutes') { seulDoutes = !seulDoutes; dessine(); }
    if (e.target.id === 'vf-envoi') {
      const ids = aEnvoyer(), retraits = aRetirer(); if (!ids.length && !retraits.length) return;
      const corps = `<!-- bolidex-choix marque=${serie} -->\nPage Vérification : cartes cochées « vue » (validées) et cartes décochées (retirées du jeu).\n\n${[...ids.map(id => `- ${id} : validee`), ...retraits.map(id => `- ${id} : retiree`)].join('\n')}\n`;
      window.open(`https://github.com/Isaac-coffe/Bolidex/issues/new?title=${encodeURIComponent(`Choix de photos (${serie})`)}&body=${encodeURIComponent(corps)}`, '_blank', 'noopener');
    }
    if (e.target.id === 'vf-vus') {
      masquerVus = !masquerVus;
      try { localStorage.setItem('bolidex-masquer-vus', masquerVus ? '1' : '0'); } catch (er) {}
      dessine();
    }
  }, true);
  addEventListener('resize', () => { dessine(); filtre(); });
  dessine();
}
if ('serviceWorker' in navigator) {
  navigator.serviceWorker.register('./sw.js').catch(error => console.error('Installation hors ligne indisponible', error));
}
})().catch(error => {
  console.error('Erreur au démarrage de Bolidex', error);
  const message = document.getElementById('load-error');
  if (message) {
    message.hidden = false;
    message.textContent = 'Impossible de charger les cartes. Vérifiez votre connexion puis rechargez la page.';
  }
});
