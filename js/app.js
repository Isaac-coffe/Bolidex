(async () => {
const RAR = {
  com: {n:'COMMUNE', ord:1, frame:'linear-gradient(150deg,#d5d9df,#6f7682 50%,#aeb4bf)', badge:'#aeb4bf', stroke:'#c9ced6', chip:'#c9ced6', chipB:'#3e4450', glow:'#2a2e36'},
  peu: {n:'PEU COMMUNE', ord:2, frame:'linear-gradient(150deg,#f0c49a,#8a5a32 50%,#d29a66)', badge:'#d29a66', stroke:'#d29a66', chip:'#e3b386', chipB:'#5a3d24', glow:'#3a2a1e'},
  rare: {n:'RARE', ord:3, frame:'linear-gradient(150deg,#d6ecff,#3f78a8 50%,#8cc4ee)', badge:'#8cc4ee', stroke:'#8cc4ee', chip:'#a9d4f3', chipB:'#2b4a66', glow:'#1c2c40'},
  ultra: {n:'ULTRA RARE', ord:4, frame:'conic-gradient(from 200deg,#e8c66a,#fff3cf,#b98a2e,#ffe9a8,#8f6a1f,#e8c66a)', badge:'#e8c66a', stroke:'#e8c66a', chip:'#e8c66a', chipB:'#5a4a24', glow:'#3d3220', shine:1},
  leg: {n:'LÉGENDAIRE', ord:5, frame:'conic-gradient(from 120deg,#5ee7ff,#a77bff,#ff6ad5,#ffd36a,#6affb0,#5ee7ff)', badge:'linear-gradient(90deg,#5ee7ff,#a77bff,#ff6ad5,#ffd36a)', stroke:'url(#iris)', chip:'#d1b8ff', chipB:'#4a3a7a', glow:'#2e2456', shine:1},
  // Série secrète (Isaac, Claude IA, 26/12/2026) : noir « Batman », hors des filtres de rareté, jamais montrée avant d'être trouvée.
  secret: {n:'???', ord:6, frame:'linear-gradient(150deg,#3a3c44,#070708 38%,#16171b 62%,#45474f)', badge:'linear-gradient(90deg,#050506,#24252b)', txt:'#e9d88a', stroke:'#5a5d66', chip:'#c9ccd4', chipB:'#2c2e35', glow:'#000', shine:1}
};

const SIL = {
  sport:'<path d="M10 80C10 71 22 64 42 62L96 57C116 45 140 39 165 39L192 39C212 41 226 50 242 56L276 61C289 63 294 69 294 77L294 86L10 86Z" fill="#d3d7df"/><path d="M120 54C132 46 146 42 160 42L170 53Z" fill="#1f2330"/><circle cx="70" cy="86" r="19" fill="#12141b"/><circle cx="70" cy="86" r="10" fill="#8d95a3"/><circle cx="236" cy="86" r="19" fill="#12141b"/><circle cx="236" cy="86" r="10" fill="#8d95a3"/>',
  suv:'<path d="M12 86L12 62C12 56 18 52 30 50L70 46C90 30 110 22 140 22L200 22C222 23 236 32 250 44L280 50C290 52 294 58 294 66L294 86Z" fill="#d3d7df"/><path d="M96 46C110 32 124 28 140 28L170 28L170 46Z M178 28L198 28C214 29 226 36 236 46L178 46Z" fill="#1f2330"/><circle cx="70" cy="86" r="21" fill="#12141b"/><circle cx="70" cy="86" r="11" fill="#8d95a3"/><circle cx="236" cy="86" r="21" fill="#12141b"/><circle cx="236" cy="86" r="11" fill="#8d95a3"/>',
  proto:'<path d="M6 84C6 76 18 71 40 69L112 63C130 51 150 47 172 47L198 48C214 52 230 60 250 62L290 64C294 66 296 72 294 84Z" fill="#d3d7df"/><path d="M134 60C146 52 158 50 172 50L178 60Z" fill="#1f2330"/><path d="M262 62L270 40L290 40L292 64Z" fill="#b9bec8"/><circle cx="64" cy="84" r="18" fill="#12141b"/><circle cx="64" cy="84" r="9" fill="#8d95a3"/><circle cx="240" cy="84" r="18" fill="#12141b"/><circle cx="240" cy="84" r="9" fill="#8d95a3"/>',
  vintage:'<path d="M70 70L70 34L150 30L176 34L176 70Z" fill="#c9c4b8"/><path d="M82 40L164 38L164 60L82 62Z" fill="#1f2330"/><path d="M40 82L40 72L176 66L246 66L262 76L262 82Z" fill="#d3d7df"/><circle cx="84" cy="84" r="22" fill="none" stroke="#12141b" stroke-width="5"/><circle cx="84" cy="84" r="4" fill="#8d95a3"/><circle cx="226" cy="84" r="22" fill="none" stroke="#12141b" stroke-width="5"/><circle cx="226" cy="84" r="4" fill="#8d95a3"/>'
};
const sil = k => `<svg viewBox="0 0 300 110" width="300" height="110" aria-hidden="true"><ellipse cx="152" cy="99" rx="140" ry="6" fill="#000" opacity=".55"/>${SIL[k]}</svg>`;
// Photos des cartes, mises en ligne par Cloudflare (dépôt Bolidex-photos). Le fichier des cartes ne donne que la fin de
// l'adresse (images/voitures/…). Pour changer d'hébergeur : PHOTOS_SITE ici, dans sw.js et dans js/photos.js.
// (Isaac, Claude IA, 31/12/2026)
const PHOTOS_SITE = 'https://bolidex-photos.pages.dev/';
// Photo introuvable (pas encore téléchargée et hors ligne, ou site en panne) : on montre la silhouette. (Claude, IA)
document.addEventListener('error', e => {
  const img = e.target;
  if (img.tagName === 'IMG' && img.dataset.sil !== undefined && SIL[img.dataset.sil]) img.outerHTML = sil(img.dataset.sil);
}, true);

const FONDS = {defaut:'Par défaut', carbone:'Endurance et GT', f1:'Monoplaces', rallye:'Rallye', dunes:'Rallye-raid', concept:'Concepts et fiction',
  pionnieres:'Pionnières', entredeuxguerres:'Entre-deux-guerres', apresguerre:'Après-guerre', electrique:'Électriques', hybrides:'Hybrides',
  supercars:'Supercars', records:'Records de vitesse', utilitaire:'Utilitaires', toutterrain:'Tout-terrain et 4x4', prestige:'Prestige et limousines',
  succes:'Succès commercial', mythique:'Voiture mythique'};
// Voitures mythiques : liste écrite à la main (Voiture du siècle 1999, complétée par Isaac et Claude).
// Liste validée par Isaac le 29/12/2026 (doc « Bolidex – voitures mythiques »), cartes déjà présentes. Claude (IA)
const MYTHIQUES = new Set(['cit-ds','911-901','bug-type35','cit-traction','cit-2cv','fer-250swb','fi-topolino','ren-espace1','ar-giulietta54','lb-miura','918']);
// Le fond est choisi automatiquement à partir des données, par ordre de priorité (Isaac, Claude IA, 29/12/2026 :
// 7 nouveaux fonds, Avant-guerre divisé en trois époques, toutes les monoplaces prennent l'ancien fond Formule 1).
// Ordre validé par Isaac le 29/12/2026 : secrète, concept, mythique, records, époques d'avant 1946, course,
// supercars (une hypercar hybride ou électrique reste une supercar), électriques, hybrides, après-guerre,
// succès commercial, prestige, utilitaires, tout-terrain, puis le fond par défaut.
const fondDe = c => {
  const an = typeof c.debut === 'number' ? c.debut : null, k = c.course || '';
  if (c.rar === 'secret') return 'carbone';
  if (c.etiq.includes('concept')) return 'concept';
  if (MYTHIQUES.has(c.id)) return 'mythique';
  if (c.etiq.includes('record')) return 'records';   // un record compte plus que l'époque ou la course (Isaac)
  if (an !== null && an < 1919) return 'pionnieres';
  if ((an !== null && an < 1946) || (an === null && c.cat2 === 'Avant-guerre')) return 'entredeuxguerres';
  if (k === 'GT/Endurance' || k === 'Endurance') return 'carbone';
  if (/^Formule/.test(k) || c.carro === 'Monoplace') return 'f1';
  if (k === 'Rallye') return 'rallye';
  if (k === 'Rallye-raid') return 'dunes';
  if (c.cat === 'Supercar') return 'supercars';
  // « energie » est l'énergie qui représente la voiture (fond, thèmes) ; « energies », facultatif, liste toutes celles
  // qui ont existé et s'affiche au verso (« Essence, diesel, hybride »). Isaac, Claude IA, 31/12/2026.
  if (c.energie === 'Électrique') return 'electrique';
  if (c.energie === 'Hybride') return 'hybrides';
  if (an !== null && an < 1960) return 'apresguerre';
  if (typeof c.prod === 'number' && c.prod > 6e6) return 'succes';
  if (c.etiq.includes('prestige')) return 'prestige';
  if (c.etiq.includes('utilitaire')) return 'utilitaire';
  if (c.etiq.includes('tout-terrain')) return 'toutterrain';
  return 'defaut';
};

const response = await fetch('./data/cartes.json');
if (!response.ok) throw new Error('Chargement des cartes impossible : ' + response.status);
const CARS = await response.json();
if (!Array.isArray(CARS)) throw new Error('Le fichier des cartes doit contenir un tableau.');
CARS.forEach(c => { if (c.image?.startsWith('images/voitures/')) c.image = PHOTOS_SITE + c.image; });
// Les 11 catégories du filtre, choisies par Isaac (28/12/2026). Elles sont calculées à partir des données des
// cartes (catégorie, discipline de course, carrosserie), sans toucher au fichier des cartes ni aux robots.
// Sportive ou Grand tourisme : version piste → Sportive ; moteur central ou arrière → Sportive ; moteur avant,
// 2+2 ou 4 places, pensée pour le voyage → Grand tourisme ; en cas de doute, ce que dit le constructeur.
const FAMILLES = ['Citadine', 'Berline et break', 'SUV et tout-terrain', 'Sportive', 'Grand tourisme', 'Supercar',
  'Endurance', 'Monoplace', 'Rallye et raid', 'Concept', 'Utilitaire'];
const FAMILLE_CARTE = { // cas particuliers, vérifiés un par un (anciennes « Curiosité » et voitures de course à part)
  lohner: 'Citadine', 'ren-typea': 'Citadine', typ64: 'Endurance', '911r': 'Endurance', '356no1': 'Sportive',
  'alp-interlagos': 'Sportive', '597': 'SUV et tout-terrain', dieseljunior: 'Utilitaire', 'pg-208t16': 'Rallye et raid'};
function famille(c) {
  if (FAMILLE_CARTE[c.id]) return FAMILLE_CARTE[c.id];
  const k = c.course || '', carro = c.carro || '';
  if (c.cat === 'Course' || (c.cat === 'Curiosité' && k)) {
    if (/^Formule/.test(k) || carro === 'Monoplace') return 'Monoplace';
    if (/^Rallye/.test(k)) return 'Rallye et raid';
    return 'Endurance'; // GT/Endurance, prototypes, records
  }
  if (c.cat === 'Curiosité' || c.cat === 'Avant-guerre') {
    if (['Tracteur', 'Fourgon', 'Pick-up', 'Ludospace'].includes(carro)) return 'Utilitaire';
    if (['Tout-terrain', 'SUV', 'SUV et coupé'].includes(carro)) return 'SUV et tout-terrain';
    if (carro === 'Monoplace') return 'Monoplace';
    if (['Roadster', 'Coupé', 'Cabriolet', 'Barquette', 'Targa'].includes(carro)) return 'Sportive';
    if (['Voiturette', 'Citadine', 'Quadricycle'].includes(carro)) return 'Citadine';
    return 'Berline et break';
  }
  return {Berline: 'Berline et break', Monospace: 'Berline et break', SUV: 'SUV et tout-terrain'}[c.cat] || c.cat;
}
CARS.forEach(c => { c.fond = fondDe(c); c.marque = c.marque || 'Porsche'; c.pays = c.pays || 'Allemagne'; c.famille = famille(c); });
// Numérotation par série, comme les séries de cartes à collectionner : une série par liste de marque
// (la série Porsche contient aussi Lohner-Porsche, Cisitalia…). « N° 019 / 114 » = 19e carte d'une série de 114.
const SERIES = {};
// Les séries qui mélangent plusieurs marques portent le nom de leur pays, pas celui de la marque la plus
// nombreuse (avant : « série Simca » pour toutes les autres marques françaises). (Isaac, Claude IA)
const NOMS_SERIE = {france: 'France', italie: 'Italie', secrete: 'Secrète'};
// Dans une liste multi-marques (France, Italie), une marque de 5 cartes ou plus forme sa propre série
// (Simca, Matra…). (Isaac, Claude IA)
const NB_LISTE = {};
CARS.forEach(c => { const k = (c.liste || 'porsche') + '|' + c.marque; NB_LISTE[k] = (NB_LISTE[k] || 0) + 1; });
const cleSerie = c => { const l = c.liste || 'porsche'; return NOMS_SERIE[l] && NB_LISTE[l + '|' + c.marque] > 4 ? l + '|' + c.marque : l; };
CARS.forEach(c => { const s = SERIES[cleSerie(c)] ||= {cartes: [], marques: {}}; s.cartes.push(c); s.marques[c.marque] = (s.marques[c.marque] || 0) + 1; });
Object.entries(SERIES).forEach(([liste, s]) => {
  const nom = NOMS_SERIE[liste] || Object.entries(s.marques).sort((a, b) => b[1] - a[1])[0][0];
  // Numéro : rang parmi les cartes publiées (validées) de la série, pour éviter les séries à trous ;
  // une carte pas encore publiée n'a pas de numéro (« à publier » dans l'admin). (Isaac, Claude IA)
  const publiees = s.cartes.filter(c => c.validee);
  s.cartes.forEach((c, i) => { c.rang = i + 1; c.num = c.validee ? publiees.indexOf(c) + 1 : null; c.serieN = publiees.length; c.serie = nom; });
});
const numTxt = c => c.num ? `N° ${String(c.num).padStart(3, '0')} / ${c.serieN}` : 'à publier';
const ordreSerie = c => c.serie + ' ' + String(c.rang).padStart(5, '0');
// Une marque partage son emblème ou ses initiales sur toutes ses cartes.
// Peugeot : son emblème au lion n'est pas sous licence libre, et ses initiales « PE » ressemblaient au « PO »
// de Porsche. Le badge montre donc le nom entier, dans l'écriture de la marque. (Isaac, Claude IA)
const NOM_ENTIER = ['Peugeot'];
CARS.forEach(c => { if (NOM_ENTIER.includes(c.marque) && c.logo_texte) c.logo_initiales = c.logo_texte; });
const LOGOS = {};
CARS.forEach(c => { const l = LOGOS[c.marque] ||= {}; if (c.logo && !l.logo) l.logo = c.logo; if (c.logo_initiales && !l.ini) l.ini = c.logo_initiales; });
CARS.forEach(c => { if (!c.logo && LOGOS[c.marque].logo) c.logo = LOGOS[c.marque].logo; if (!c.logo_initiales && LOGOS[c.marque].ini) c.logo_initiales = LOGOS[c.marque].ini; });
// Seules les cartes validées par Isaac (case « vue » de la page Vérification) apparaissent dans le
// Bolidex et dans l'onglet Cartes de l'admin : une série en préparation reste invisible.
// Les pages Vérification et Choix des photos montrent toujours tout. Ajouté par Claude (IA).
// Version admin (adresse …/admin.html ou …/?admin) : toutes les cartes validées, et les outils.
// Version joueur : seulement les cartes gagnées dans les paquets, gardées sur le téléphone. Claude (IA).
const ADMIN = new URLSearchParams(location.search).has('admin');
// Mode test (adresse …/?test) : tout ce que le jeu enregistre va dans des cases à part (« bolidex-test:… »),
// la collection normale du téléphone n'est jamais touchée. Quitter le mode test efface ces cases. (Isaac, Claude IA)
const TEST = new URLSearchParams(location.search).has('test');
const cle = k => TEST ? 'bolidex-test:' + k : k;
// Comptes joueurs (Isaac Coffe et Claude). Depuis le 30/12/2026, le compte est obligatoire pour tout le monde :
// sans compte, on arrive sur l'écran de connexion. Le mode test et la version admin restent hors serveur
// (ils sont réservés aux administrateurs, voir js/verrou-admin.js).
try { localStorage.removeItem('bolidex-comptes'); } catch (e) {} // ancien interrupteur « …/?comptes », plus utilisé
const COMPTES = !TEST && !new URLSearchParams(location.search).has('admin') && typeof SERVEUR !== 'undefined';
try { localStorage.removeItem('bolidex-test'); } catch (e) {} // ancien interrupteur du mode test, plus utilisé
const lire = (k, d) => { try { const v = JSON.parse(localStorage.getItem(cle(k))); return v ?? d; } catch (e) { return d; } };
const ecrire = (k, v) => { try { localStorage.setItem(cle(k), JSON.stringify(v)); } catch (e) {} };
const COLL = new Set(lire('bolidex-collection', []));
let GAL = [], N = 0;
// Collection d'un ami (onglet Amis) : la page Bolidex montre alors ses cartes, avec les mêmes filtres et tris
// que pour la sienne, et « Seulement celles qui me manquent ». Ses cartes secrètes ne se voient que si on en a
// trouvé une soi-même (décision d'Isaac). (Claude, IA, 27/12/2026)
let AMI = null; // {id, pseudo, cartes: Set, manque: bool}
// Échange en préparation (étape 4) : {ami, pseudo, cartes: Set (les siennes), donne: Set, demande: Set, …}.
// On le remplit en parcourant la collection de l'ami (bouton sur la carte en grand), puis on le complète et
// on l'envoie depuis la page d'échange. (Isaac, Claude IA)
let ECH = null;
// Réponses du développeur (bouton « Donner mon avis ») : rechargées à chaque passage au serveur. (Isaac, Claude IA)
let chargerReponses = async () => {};
let annoncerNouvelles = () => {};
let ouvrirCadeau = () => {}, chargerParrainage = async () => {};
const demandable = c => !!(AMI && c.validee && c.rar !== 'secret' && AMI.cartes.has(c.id) && !COLL.has(c.id));
const majGal = () => {
  if (AMI) {
    const secretOk = CARS.some(c => c.rar === 'secret' && COLL.has(c.id));
    GAL = CARS.filter(c => c.validee && AMI.cartes.has(c.id) && (c.rar !== 'secret' || secretOk) && (!AMI.manque || !COLL.has(c.id)));
  } else GAL = CARS.filter(c => c.validee && (ADMIN || COLL.has(c.id)));
  N = GAL.length;
};
majGal();
if (ADMIN) {
  document.title = 'Bolidex · Admin';
  document.body.classList.add('admin');
  document.querySelector('link[rel=icon]')?.setAttribute('href', './images/icon-admin-192.png');
  document.querySelector('meta[name=theme-color]')?.setAttribute('content', '#16120a');
  const nav = document.createElement('nav');
  nav.className = 'adm';
  nav.setAttribute('aria-label', 'Outils admin');
  nav.innerHTML = '<span class="adm-t"><span class="adm-long">Mode </span>admin</span><a href="./?admin" aria-current="page">Cartes</a><a id="adm-verif" href="./?admin&verif">Vérif<span class="adm-long">ication</span></a><a href="./?test">Test<span class="adm-long"> du jeu</span></a><a id="adm-msg" href="./?admin&messages">Messages</a>';
  document.body.prepend(nav);
  // Jauge de motivation : où en est le Bolidex sur les ~30 000 voitures visées (estimation). Seules les cartes
  // publiées comptent, pas les cartes en préparation (Isaac, Claude IA, 29/12/2026).
  const PUBLIEES = CARS.filter(c => c.validee).length;
  const OBJECTIF = 30000, pct = Math.min(100, PUBLIEES / OBJECTIF * 100);
  const jauge = document.createElement('div');
  jauge.className = 'adm-prog';
  jauge.setAttribute('role', 'progressbar');
  jauge.setAttribute('aria-valuemin', '0'); jauge.setAttribute('aria-valuemax', OBJECTIF); jauge.setAttribute('aria-valuenow', PUBLIEES);
  jauge.setAttribute('aria-label', 'Avancement du Bolidex');
  jauge.innerHTML = `<span class="adm-prog-l">Bolidex</span><span class="adm-prog-t"><i style="width:${Math.max(pct, 0.6).toFixed(2)}%"></i></span><span class="adm-prog-n"><b>${PUBLIEES.toLocaleString('fr-FR')}</b>/<span class="adm-long">${OBJECTIF.toLocaleString('fr-FR')}</span><span class="adm-court">30k</span> <span class="adm-prog-p">· ${pct.toLocaleString('fr-FR', {maximumFractionDigits: 1})} %</span></span>`;
  nav.append(jauge);
  // Le bandeau reste en haut : la barre de filtres, l'écran des marques et la carte ouverte se placent juste dessous.
  const hauteur = () => document.documentElement.style.setProperty('--adm-h', nav.offsetHeight + 'px');
  hauteur(); addEventListener('resize', hauteur);
}

const fr = n => n.toLocaleString('fr-FR').replace(/\u202f/g, '\u00a0');
const esc = s => String(s).replace(/[&<>"']/g, ch => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[ch]));
const years = c => c.fin === null ? `depuis ${c.debut}` : c.fin === c.debut || c.fin === '' ? `${c.debut}` : `${c.debut} – ${c.fin}`; // fin inconnue : l'année seule, plus « 2020 – » (Claude, IA)
const FLAGS = {Allemagne:['#000','#d00','#ffce00'], Autriche:['#c8102e','#fff','#c8102e'], Italie:['#009246','#fff','#ce2b37'], France:['#0055a4','#fff','#ef4135'], Monaco:['#ce1126','#fff'], Slovaquie:['#fff','#0b4ea2','#ee1c25'], 'Pays-Bas':['#ae1c28','#fff','#21468b'], 'États-Unis':['#b22234','#fff','#3c3b6e'], Japon:['#fff','#bc002d','#fff'], Chine:['#de2910','#ffde00','#de2910'], 'Royaume-Uni':['#012169','#fff','#c8102e'], 'Corée du Sud':['#fff','#cd2e3a','#0047a0'], 'Suède':['#006aa7','#fecc00','#006aa7']}; // Monaco ajouté par Claude (IA) pour Venturi ; autres pays pour les paquets par pays
const VERT = ['Italie', 'France'];
const flag = p => FLAGS[p] ? `<div class="flag" style="${VERT.includes(p) ? 'flex-direction:row' : ''}">${FLAGS[p].map(x => `<i style="background:${x}"></i>`).join('')}</div>` : '';

// Barèmes des compteurs, communs à toutes les cartes.
const STATS = [
 {k:'puissance', lb:'Puissance', u:'ch', best:'max', pct:v => v / 1000},
 {k:'couple', lb:'Couple', u:'Nm', best:'max', pct:v => v / 1400},
 {k:'vmax', lb:'Vmax', u:'km/h', best:'max', pct:v => v / 400},
 {k:'acc', lb:'0-100', u:'s', best:'min', pct:v => Math.log(15 / v) / Math.log(10)}, // échelle logarithmique : 1,5 s pleine, 15 s vide ; 1,5 s et 2,5 s bien distinctes, les voitures lentes restent basses (Isaac, Claude IA)
 {k:'poids', lb:'Poids', u:'kg', best:'min', pct:v => (v - 500) / 2000} // jauge pleine = voiture lourde (2,5 t), vide = légère (500 kg) ; seule la jauge du 0-100 est inversée (Isaac, Claude IA)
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
// « en production », « concept »… écrits comme les autres compteurs : un mot en gros, la suite en petit
// à la place de l'unité, toujours sur deux lignes au même endroit. (Isaac, Claude IA)
const PROD_MOTS = {'en production': 'en cours'}; // « Production : en cours » (le mot Production est déjà sous la jauge)
const prodVal = t => `<span class="mot">${esc(PROD_MOTS[t] || t || '')}</span>`;
function dials(c) {
  const r = RAR[c.rar];
  const out = STATS.map(s => {
    const arr = (c[s.k] || []).filter(x => typeof x === 'number');
    if (!arr.length) return dial(null, s.u, s.lb, 0, r.stroke, '');
    const lo = Math.min(...arr), hi = Math.max(...arr);
    if (arr.length > 1 && hi > lo) {
      // Trait plein jusqu'à la jauge la plus courte, trait clair jusqu'à la plus longue, quel que soit le sens
      // de la jauge (le 0-100 est inversé, le poids non). (Claude, IA)
      const pa = s.pct(lo), pb = s.pct(hi);
      return dial(`${fr(lo)}–${fr(hi)}`, s.u, s.lb, Math.min(pa, pb), r.stroke, 'selon version', Math.max(pa, pb));
    }
    return dial(fr(lo), s.u, s.lb, s.pct(lo), r.stroke, '');
  });
  const pv = c.prod ? (c.prodApprox ? '≈ ' : '') + fr(c.prod) : null;
  // Rien sur la jauge Production : « ? inconnu », comme les autres compteurs. (Isaac, 31/12/2026 ; Claude, IA)
  out.push(c.prod
    ? dial(pv, 'ex.', 'Production', 1 - Math.log10(c.prod) / 6, r.stroke, '')
    : !c.prodTxt ? dial(null, 'ex.', 'Production', 0, r.stroke, '')
    : `<div class="g"><div class="dial"><svg width="64" height="64" viewBox="0 0 64 64" aria-hidden="true"><circle cx="32" cy="32" r="26" fill="none" stroke="#262b36" stroke-width="4" stroke-dasharray="${A} ${C}" transform="rotate(135 32 32)"/></svg><div class="val">${prodVal(c.prodTxt)}</div></div><span class="lb">Production</span><span class="rg"></span></div>`);
  return out.join('');
}
const chips = c => {
  const r = RAR[c.rar];
  const list = [...new Set([c.famille, c.carro, c.course].filter(Boolean))]; // pas de « Berline · Berline » (Isaac, Claude IA)
  return list.map((t, i) => `<span class="chip" style="${i === 0 ? `color:${r.chip};border-color:${r.chipB}` : ''}">${esc(t)}</span>`).join('');
};

const PIXB = cls => `<svg class="${cls}" viewBox="0 0 5 7" aria-hidden="true"><path d="M0 0h1v1h-1zM1 0h1v1h-1zM2 0h1v1h-1zM3 0h1v1h-1zM0 1h1v1h-1zM4 1h1v1h-1zM0 2h1v1h-1zM4 2h1v1h-1zM0 3h1v1h-1zM1 3h1v1h-1zM2 3h1v1h-1zM3 3h1v1h-1zM0 4h1v1h-1zM4 4h1v1h-1zM0 5h1v1h-1zM4 5h1v1h-1zM0 6h1v1h-1zM1 6h1v1h-1zM2 6h1v1h-1zM3 6h1v1h-1z" fill="currentColor"/></svg>`;
const brandMark = (c, cls) => c.logo
  ? `<img class="${cls}" src="${esc(c.logo)}" alt="" title="${esc([c.credit_logo?.auteur, c.credit_logo?.licence].filter(Boolean).join(' · '))}">`
  : c.logo_initiales
    ? `<span class="${cls} plate${NOM_ENTIER.includes(c.marque) ? ' long' : ''}"><img src="${esc(c.logo_initiales)}" alt=""></span>`
    : `<span class="${cls} nologo">${esc((c.marque || '').slice(0, 2).toUpperCase())}</span>`;
// Bas du recto : si la marque de la carte n’est pas celle de sa série (Cisitalia ou Lohner-Porsche dans la série Porsche),
// on écrit « Cisitalia · série Porsche » pour que le numéro « N° 003 / 114 » se comprenne. (Claude, IA, décembre 2026.)
// Nom sur la carte : la parenthèse (année, génération) est écrite plus petit, et un nom très long est réduit, pour tenir
// sur une ligne sans déborder sur les catégories (remarque d'Isaac, 01/01/2027 ; Claude, IA). Sert au recto et au verso.
const couperNom = c => { const [, nom, par = ''] = /^(.*?)(\s\([^)]*\))?$/.exec(c.nom) || [0, c.nom]; return [nom, par]; };
const nomEtPar = (nom, par) => esc(nom) + (par ? ` <small>${esc(par.trim())}</small>` : '');
function nomCarte(c) {
  const [nom, par] = couperNom(c);
  const taille = nom.length + par.length * .6;
  return `<div class="name${taille > 27 ? ' tres-long' : taille > 21 ? ' long' : ''}">${nomEtPar(nom, par)}</div>`;
}
function recto(c) {
  const r = RAR[c.rar];
  return `<div class="card" style="background:${r.frame}"><div class="card-in"><img class="bg" src="fonds/${c.fond}.jpg" alt="">${r.shine ? '<div class="shine"></div>' : ''}
<div class="c"><div class="top"><span class="bdg" style="background:${r.badge}${r.txt ? ';color:' + r.txt : ''}">${r.n}</span><span class="yrs">${years(c)}</span></div>
<div class="photo" style="background:${r.frame}"><div style="background:radial-gradient(ellipse at 50% 78%,${r.glow} 0%,#12141c 62%,#0d0f16 100%)">${c.image ? `<img src="${esc(c.image)}" alt="${esc(c.nom)}" data-sil="${esc(c.sil || '')}">${c.legende_photo ? `<span class="lgd">${esc(c.legende_photo)}</span>` : ''}` : sil(c.sil)}</div></div>
<div><div class="brand">${brandMark(c, 'logo')}${flag(c.pays)}<span>${c.marque} · ${c.pays}</span></div>
${nomCarte(c)}<div class="chips">${chips(c)}</div></div>
<div class="gauges">${dials(c)}</div>
<div class="foot"><span>${c.marque}${c.marque !== c.serie ? ' · série ' + esc(c.serie) : (c.fond !== 'defaut' ? ' · ' + esc(FONDS[c.fond].toLowerCase()) : '')}</span><span class="num">${numTxt(c)}${PIXB('pixb')}</span></div></div></div></div>`;
}
function verso(c) {
  const r = RAR[c.rar];
  const rows = [['Moteur', c.moteur], ['Énergie', c.energies || c.energie], ['Position du moteur', c.position], ['Transmission', c.trans], ['Boîte', c.boite], ['Catégorie', [...new Set([c.famille, c.carro].filter(Boolean))].join(' · ')]];
  return `<div class="card" style="background:${r.frame}"><div class="card-in"><img class="bg" src="fonds/${c.fond}.jpg" alt=""><div class="veil"></div>${PIXB('wm')}
<div class="c"><div class="vh">${nomCarte(c)}<span class="bdg" style="background:${r.badge}${r.txt ? ';color:' + r.txt : ''}">${r.n}</span></div>
<div class="specs">${rows.map(([k, v]) => `<div><span>${k}</span><span>${esc(v || '—')}</span></div>`).join('')}</div>
${c.histo ? `<p class="histo">${esc(c.histo)}</p>` : '<p class="histo" style="color:#8d95a3">Historique à venir.</p>'}
${c.info ? `<div class="info" style="border:1px solid ${r.chipB}"><b style="color:${r.chip}">INFO</b>${esc(c.info)}</div>` : ''}
<div class="foot">${lienWiki(c)}${creditPhoto(c)}</div></div></div></div>`;
}
// Lien de la carte : article en français, sinon en anglais, sinon pas de lien (Claude, IA, 26/12/2026).
// Crédit photo au dos : une seule ligne, coupée par « … » s'il est trop long ; le toucher ouvre la page de la photo
// sur Wikimedia Commons, où figurent l'auteur complet et la licence (Isaac, Claude IA).
function creditPhoto(c) {
  const ci = c.credit_image, txt = ci?.auteur ? `Photo : ${ci.auteur}` : c.image ? 'Photo : Wikimedia Commons' : 'Photo : à venir';
  const complet = [txt, ci?.licence].filter(Boolean).join(' · ');
  return ci?.lien
    ? `<a class="credit" href="${esc(ci.lien)}" target="_blank" rel="noopener" title="${esc(complet)}">${esc(txt)}</a>`
    : `<span class="credit" title="${esc(complet)}">${esc(txt)}</span>`;
}
function lienWiki(c) {
  const t = c.wiki_fr ? ['fr', c.wiki_fr, 'Wikipédia ↗'] : c.wiki_en ? ['en', c.wiki_en, 'Wikipédia (en) ↗'] : null;
  if (!t) return '<span></span>';
  return `<a href="https://${t[0]}.wikipedia.org/wiki/${encodeURIComponent(t[1].replace(/ /g, '_'))}" target="_blank" rel="noopener">${t[2]}</a>`;
}
function tile(c) {
  const r = RAR[c.rar], pw = bestOf(c, STATS[0]);
  const marque = !AMI ? '' : COLL.has(c.id) ? '<span class="ami-marque a">Je l\'ai aussi</span>'
    : ECH && ECH.ami === AMI.id && ECH.demande.has(c.id) ? '<span class="ami-marque e">✓ Dans l\'échange</span>' : '<span class="ami-marque m">Il me manque</span>';
  return `<button class="tile" data-id="${c.id}" style="background:${r.frame}" aria-label="${esc(c.nom)}"><div class="tile-in">${marque}<img class="bg" src="fonds/${c.fond}.jpg" alt="">
<div class="t-top"><span class="badge" style="background:${r.badge}${r.txt ? ';color:' + r.txt : ''}">${r.n}</span>${favs.has(c.id) ? '<span class="star">★</span>' : ''}</div>
<div class="pic" style="background:${r.frame}"><div style="background:radial-gradient(ellipse at 50% 78%,${r.glow} 0%,#12141c 62%,#0d0f16 100%)">${c.image ? `<img src="${esc(c.image)}" alt="" loading="lazy" decoding="async" data-sil="${esc(c.sil || '')}">` : sil(c.sil)}</div></div>
<div class="t-brand">${brandMark(c, 'tlogo')}${flag(c.pays)}<span class="t-mq">${esc(c.marque)}</span></div>
<div class="nm">${nomEtPar(...couperNom(c))}</div><div class="sub">${years(c)}${pw ? ' · ' + fr(pw) + ' ch' : ''}</div>
<div class="t-foot"><span>${c.num ? 'N° ' + String(c.num).padStart(3, '0') : 'à publier'}</span>${PIXB('pixb')}</div></div></button>`;
}

// Favoris : gardés dans ce navigateur seulement.
let favs = new Set();
try { favs = new Set(JSON.parse(localStorage.getItem(cle('bolidex-favoris')) || '[]')); } catch (e) {}
const saveFavs = () => { try { localStorage.setItem(cle('bolidex-favoris'), JSON.stringify([...favs])); } catch (e) {} };

const $ = id => document.getElementById(id);
const fill = (sel, vals, fmt) => sel.insertAdjacentHTML('beforeend', vals.map(v => `<option value="${esc(v)}">${esc(fmt ? fmt(v) : v)}</option>`).join(''));
// Rareté : initiales à sélection multiple, comme sur Wikimaster.
const RCODE = {leg:'L', ultra:'UR', rare:'R', peu:'PC', com:'C'};
const rarSel = new Set();
// Bouton « ? » des cartes secrètes : seulement quand la collection affichée en contient une (Isaac, Claude IA, 29/12/2026).
let avecSecretes = false;
function drawRars() {
  const codes = avecSecretes ? {...RCODE, secret: '?'} : RCODE;
  $('rars').innerHTML = Object.keys(codes).map(k => `<button class="rc ${k === 'leg' || k === 'secret' ? k : ''}" data-r="${k}" aria-pressed="${rarSel.has(k)}" title="${k === 'secret' ? 'Cartes secrètes' : RAR[k].n.charAt(0) + RAR[k].n.slice(1).toLowerCase()}" style="color:${k === 'leg' || k === 'secret' ? '' : RAR[k].badge}"><span>${codes[k]}</span></button>`).join('')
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
let BRANDS = [];
const majBrands = () => { BRANDS = [...new Set(GAL.map(c => c.marque))].map(m => ({m, pays: GAL.find(c => c.marque === m).pays, n: GAL.filter(c => c.marque === m).length})); };
majBrands();
const initials = m => m.split(/[\s-]+/).map(w => w[0]).join('').slice(0, 3).toUpperCase();
// Seules les marques qui ont au moins une carte visible y figurent : la liste vient des cartes, rien à tenir à jour
// quand de nouvelles cartes sont publiées (Isaac, Claude IA, 01/01/2027).
// Écran des marques : l'emblème, sinon le badge d'initiales découpé dans le vrai logo, sinon les initiales.
function brandLogo(m) {
  const l = LOGOS[m] || {};
  if (l.logo) return `<span class="lg"><img src="${esc(l.logo)}" alt=""></span>`;
  if (l.ini) return `<span class="lg plate"><img src="${esc(l.ini)}" alt=""></span>`;
  return `<span class="lg ring">${esc(initials(m))}</span>`;
}
function drawBrands() {
  const all = [...BRANDS].sort((x, y) => x.m.localeCompare(y.m, 'fr'));
  $('bgrid').innerHTML = `<button class="bt" data-b="" aria-pressed="${!brand}"><span class="all">Toutes</span></button>`
    + all.map(b => `<button class="bt" data-b="${esc(b.m)}" aria-pressed="${brand === b.m}" aria-label="${esc(b.m)}, ${b.n} carte${b.n > 1 ? 's' : ''}"><span class="nb">${b.n}</span>${brandLogo(b.m)}<span class="bn">${esc(b.m)}</span></button>`).join('');
}
$('brands-btn').addEventListener('click', () => { drawBrands(); $('bs').hidden = false; });
$('bs-close').addEventListener('click', () => { $('bs').hidden = true; });
$('bgrid').addEventListener('click', e => { const b = e.target.closest('.bt'); if (!b) return; brand = b.dataset.b; $('bs').hidden = true; render(); });
$('active').addEventListener('click', e => { if (e.target.closest('.pill')) { brand = ''; render(); } });
// Catégories du filtre : catégorie, catégorie secondaire, et discipline de course (Rallye, Rallye-raid,
// GT/Endurance, Formule 1 ; pas « Record », Isaac).
const ordreF = f => { const i = FAMILLES.indexOf(f); return i < 0 ? 99 : i; };
const majCats = () => { const v = $('f-cat').value; $('f-cat').innerHTML = '<option value="">Toutes catégories</option>'; fill($('f-cat'), [...new Set(GAL.map(c => c.famille).filter(Boolean))].sort((a, b) => ordreF(a) - ordreF(b) || a.localeCompare(b, 'fr'))); $('f-cat').value = v; };
majCats();
// Transmission : trois catégories fixes. Une carte « Propulsion ou intégrale » apparaît dans les deux.
const TRANSMISSIONS = [['Propulsion', /propulsion|roues? arri[eè]re/i], ['Traction', /\btraction\b|roues? avant/i], ['Intégrale', /int[ée]grale|4\s*x\s*4/i]];
CARS.forEach(c => { c.transCats = TRANSMISSIONS.filter(([, re]) => re.test(c.trans || '')).map(([n]) => n); });
fill($('f-trans'), TRANSMISSIONS.map(([n]) => n));

let onlyFav = false, list = [];
function render() {
  const sec = GAL.some(c => c.rar === 'secret');
  if (sec !== avecSecretes) { avecSecretes = sec; if (!sec) rarSel.delete('secret'); drawRars(); }
  const q = $('q').value.trim().toLowerCase(), fc = $('f-cat').value, ft = $('f-trans').value, fe = $('f-epoque').value, so = $('sort').value;
  list = GAL.filter(c => (!q || (c.nom + ' ' + c.famille + ' ' + c.cat + ' ' + (c.cat2 || '') + ' ' + c.carro + ' ' + c.course).toLowerCase().includes(q))
    && (!rarSel.size || rarSel.has(c.rar)) && (!brand || c.marque === brand) && (!fc || c.famille === fc) && (!ft || c.transCats.includes(ft))
    && (!fe || (c.debut >= +fe.split('-')[0] && c.debut <= +fe.split('-')[1])) && (!onlyFav || AMI || favs.has(c.id))); // (pas de favoris dans la collection d'un ami)
  const key = {
    num: ordreSerie, annee: c => c.debut, nom: c => c.nom, rar: c => RAR[c.rar].ord,
    puissance: c => bestOf(c, STATS[0]), vmax: c => bestOf(c, STATS[2]),
    acc: c => bestOf(c, STATS[3]), poids: c => bestOf(c, STATS[4]), prod: c => c.prod || null
  }[so];
  const sign = dirAsc ? 1 : -1;
  list.sort((a, b) => {
    // Tri par rareté : les cartes secrètes toujours à la fin, pour que le Bolidex s'ouvre sur les plus belles
    // voitures (Isaac, Claude IA, 29/12/2026).
    if (so === 'rar' && (a.rar === 'secret') !== (b.rar === 'secret')) return a.rar === 'secret' ? 1 : -1;
    const x = key(a), y = key(b);
    if (x === null || y === null) return x === y ? ordreSerie(a).localeCompare(ordreSerie(b)) : x === null ? 1 : -1; // les données manquantes toujours à la fin
    return sign * (typeof x === 'string' ? x.localeCompare(y, 'fr') : x - y) || ordreSerie(a).localeCompare(ordreSerie(b));
  });
  $('dir').innerHTML = dirAsc ? '<b>↑</b>Croissant' : '<b>↓</b>Décroissant';
  $('grid').innerHTML = list.map(tile).join('');
  $('empty').hidden = list.length > 0;
  if (AMI && !N) $('empty').textContent = AMI.manque ? 'Aucune carte de ton ami ne te manque.' : 'Ton ami n\'a pas encore de carte.';
  else if (!ADMIN && !N) $('empty').innerHTML = 'Ton Bolidex est vide pour l\'instant.<br><button class="go-paquets" type="button">Ouvrir mon premier paquet</button>';
  else $('empty').textContent = 'Aucune carte ne correspond à ces filtres.';
  $('count').innerHTML = `${ADMIN ? 'Cartes validées' : AMI ? 'Cartes de ' + esc(AMI.pseudo) : 'Collection'} <b>${list.length}</b> / ${N}`;
  $('hud').innerHTML = `<span><b>${N}</b>cartes</span><span><b>${GAL.filter(c => c.rar === 'leg').length}</b>légendaires</span><span><b>${BRANDS.length}</b>marques</span><span><b>${favs.size}</b>favoris</span>`;
  $('mq-cur').textContent = brand || 'Toutes';
  if (ADMIN) { const l = brand && GAL.find(c => c.marque === brand); $('adm-verif').href = './?admin&verif' + (l ? '=' + (l.liste || 'porsche') : ''); }
  $('active').innerHTML = brand ? `<button class="pill" aria-label="Retirer le filtre marque">${esc(brand)} ✕</button>` : '';
  const filtres = q || fc || ft || fe || brand || rarSel.size || onlyFav || so !== 'rar' || dirAsc;
  $('reset').hidden = !filtres;
}
// Sens du tri : chaque critère a son sens naturel, que le bouton inverse.
const DIR0 = {num: 1, annee: 0, nom: 1, rar: 0, puissance: 0, vmax: 0, acc: 1, poids: 1, prod: 1};
// Tri par défaut : par rareté, les plus rares d'abord (Isaac : le numéro n'a pas de sens entre plusieurs séries).
let dirAsc = false;
['q', 'f-cat', 'f-trans', 'f-epoque'].forEach(id => $(id).addEventListener('input', render));
$('sort').addEventListener('input', () => { dirAsc = !!DIR0[$('sort').value]; render(); });
$('dir').addEventListener('click', () => { dirAsc = !dirAsc; render(); });
$('favs').addEventListener('click', () => { onlyFav = !onlyFav; $('favs').setAttribute('aria-pressed', onlyFav); render(); });
// Un seul bouton pour tout remettre à zéro : recherche, filtres, marque, rareté, favoris et tri.
$('reset').addEventListener('click', () => {
  ['q', 'f-cat', 'f-trans', 'f-epoque'].forEach(id => { $(id).value = ''; });
  $('sort').value = 'rar'; dirAsc = false; brand = ''; rarSel.clear(); drawRars();
  onlyFav = false; $('favs').setAttribute('aria-pressed', 'false');
  render();
});

// Carte ouverte en grand, qui se retourne d'un tap.
let cur = -1;
function fit() {
  const s = Math.min((innerWidth - 24) / 360, (innerHeight - 90 - (ADMIN ? document.querySelector('.adm').offsetHeight : 0)) / 560, 1.4);
  $('flip').style.transform = `scale(${s})`;
  $('stage').style.width = 360 * s + 'px'; $('stage').style.height = 560 * s + 'px';
  document.querySelectorAll('#stage .voisin > div').forEach(v => { v.style.transform = `scale(${s})`; });
}
function show(i) {
  cur = (i + list.length) % list.length; const c = list[cur];
  // Sans animation : si la carte précédente était retournée, la nouvelle arrive directement à l'endroit
  // au lieu de se retourner sous les yeux du joueur (Isaac, Claude IA).
  const fi = $('flipin'); fi.style.transition = 'none'; fi.classList.remove('back'); fi.offsetWidth; fi.style.transition = '';
  // Carte d'un ami que je n'ai pas : seulement la face avant, le dos reste une surprise (Isaac, Claude IA).
  const dos = !((AMI || listeTemp) && !COLL.has(c.id));
  $('flipin').innerHTML = `<div class="face">${recto(c)}</div>${dos ? `<div class="face verso">${verso(c)}</div>` : ''}`;
  $('flipin').classList.toggle('sans-dos', !dos); $('turn').hidden = !dos;
  // Les cartes voisines, collées de part et d'autre : en glissant, on voit arriver la suivante comme dans un
  // paquet tenu en main (Isaac, Claude IA). Seulement sur écran tactile (voir le style .voisin).
  const n = list.length;
  ['g', 'd'].forEach((cote, k) => {
    const v = $('voisin-' + cote);
    v.innerHTML = n > 1 ? `<div>${recto(list[(cur + (k ? 1 : -1) + n) % n])}</div>` : '';
  });
  // Favoris : seulement pour mes propres cartes, pas dans la collection d'un ami ni dans un échange (Isaac).
  $('star').hidden = !!(AMI || listeTemp);
  // Chez un ami : à la place du favori, un bouton pour demander cette carte dans un échange.
  $('ech-add').hidden = !demandable(c) || listeTemp; majEchAdd(c);
  const on = favs.has(c.id); $('star').textContent = on ? '★' : '☆'; $('star').classList.toggle('on', on);
  $('star').setAttribute('aria-label', on ? 'Retirer des favoris' : 'Ajouter aux favoris');
  $('ov').hidden = false; fit();
}
function majEchAdd(c) {
  const dedans = !!(ECH && AMI && ECH.ami === AMI.id && ECH.demande.has(c.id));
  $('ech-add').textContent = dedans ? '✓ Dans l\'échange' : '+ Demander en échange';
  $('ech-add').classList.toggle('on', dedans);
}
let listeTemp = false; // carte ouverte depuis un échange : la liste de la galerie est rétablie en fermant
const hide = () => { $('ov').hidden = true; cur = -1; if (listeTemp) { listeTemp = false; render(); } };
function voirCartes(cartes, i) { list = cartes; listeTemp = true; show(i); }
$('grid').addEventListener('click', e => { const t = e.target.closest('.tile'); if (t) show(list.findIndex(c => c.id === t.dataset.id)); });
const retourner = () => { if (!$('flipin').classList.contains('sans-dos')) $('flipin').classList.toggle('back'); };
// Glisser la carte vers la gauche ou la droite pour passer à la suivante ou à la précédente (idée d'Isaac).
// La carte suit le doigt ; un simple toucher la retourne toujours. (Claude, IA, 27/12/2026)
let glisse = null, vientDeGlisser = false;
$('stage').addEventListener('pointerdown', e => {
  if (e.pointerType === 'mouse' || list.length < 2) return;
  glisse = {x: e.clientX, y: e.clientY, dx: 0, horiz: null};
});
// Juste milieu voulu par Isaac : la carte part de travers en s'inclinant, et la suivante, glissée juste dessous
// et à peine décalée (comme dans un paquet tenu en main), sort de derrière et prend sa place. Elles peuvent se chevaucher.
const DECALAGE = .3; // décalage de la voisine au repos, en fraction de la largeur de carte
// Enveloppe de la carte en grand : créée ici si la page est une ancienne version gardée en cache sans elle.
if (!$('carte-c')) { const e = document.createElement('div'); e.className = 'carte-c'; e.id = 'carte-c'; $('flip').before(e); e.append($('flip')); }
function poserGlisse(dx, anime) {
  const w = $('stage').offsetWidth, sens = dx < 0 ? 1 : -1, p = Math.min(1, Math.abs(dx) / (w * .7));
  const tr = anime ? 'transform .22s ease-out, opacity .22s ease-out' : 'none';
  const c = $('carte-c'); c.style.transition = tr;
  c.style.transform = dx ? `translateX(${dx}px) rotate(${dx / 16}deg)` : '';
  ['g', 'd'].forEach(cote => {
    const v = $('voisin-' + cote), actif = dx && (cote === 'd') === (sens === 1);
    v.style.transition = tr;
    v.style.opacity = actif ? Math.min(1, p * 2.5) : 0;
    v.style.transform = actif ? `translateX(${sens * w * DECALAGE * (1 - p)}px) scale(${.92 + .08 * p})` : '';
  });
}
$('stage').addEventListener('pointermove', e => {
  if (!glisse) return;
  glisse.dx = e.clientX - glisse.x;
  const dy = e.clientY - glisse.y;
  if (glisse.horiz === null && Math.hypot(glisse.dx, dy) > 10) glisse.horiz = Math.abs(glisse.dx) > Math.abs(dy);
  if (glisse.horiz) poserGlisse(glisse.dx, false);
});
const finGlisse = () => {
  if (!glisse) return;
  const {dx, horiz} = glisse; glisse = null;
  if (!horiz) return;
  vientDeGlisser = true; setTimeout(() => { vientDeGlisser = false; }, 350);
  if (Math.abs(dx) < 60) { poserGlisse(0, true); return; }
  const sens = dx < 0 ? 1 : -1; // vers la gauche : carte suivante
  // La carte s'envole de travers, la voisine finit d'arriver ; puis on affiche la nouvelle carte sans animation.
  poserGlisse(-sens * $('stage').offsetWidth * 1.4, true);
  setTimeout(() => { show(cur + sens); poserGlisse(0, false); }, 220);
};
$('stage').addEventListener('pointerup', finGlisse);
$('stage').addEventListener('pointercancel', finGlisse);
$('flipin').addEventListener('click', e => { if (!e.target.closest('a') && !vientDeGlisser) retourner(); });
$('turn').addEventListener('click', retourner);
$('prev').addEventListener('click', () => show(cur - 1));
$('next').addEventListener('click', () => show(cur + 1));
$('close').addEventListener('click', hide);
$('ov').addEventListener('click', e => { if (e.target === $('ov')) hide(); });
$('star').addEventListener('click', () => { const id = list[cur].id; favs.has(id) ? favs.delete(id) : favs.add(id); saveFavs(); const k = cur; render(); show(Math.max(0, Math.min(k, list.length - 1))); if (!list.length) hide(); });
addEventListener('keydown', e => { if (e.key === 'Escape' && !$('bs').hidden) { $('bs').hidden = true; return; } if ($('ov').hidden) return; if (e.key === 'Escape') hide(); if (e.key === 'ArrowLeft') show(cur - 1); if (e.key === 'ArrowRight') show(cur + 1); if (e.key === ' ') { e.preventDefault(); retourner(); } });
addEventListener('resize', () => { if (!$('ov').hidden) fit(); });

// ===== Jeu (version joueur) : barre du bas, paquets, paramètres. Écrit par Claude (IA), décembre 2026. =====
// Tout est gardé sur le téléphone (localStorage) : la collection, les paquets en réserve, l'heure du suivant.
const PAQUET = {cartes: 5, delai: 25 * 60e3, max: 3, offerts: 3}; // 1 paquet toutes les 25 min (20 avant le 02/01/2027), réserve de 3, 3 offerts au départ (Isaac). Le serveur vérifie ce délai : changer aussi supabase/functions/des/index.ts
// Chances de tirage par carte (sans doublon). Si une rareté est épuisée, son poids se répartit sur les autres.
// Poids de tirage PAR CARTE selon son niveau (Isaac, Claude IA, décembre 2026) : une légendaire donnée sort
// 5 fois moins souvent qu'une commune donnée, quel que soit le nombre de cartes de chaque niveau. Les chances
// par paquet suivent donc la composition réelle du catalogue (avec 37 % de communes, environ 49 % des
// cartes tirées sont communes) et restent cohérentes de 700 à 30 000 cartes. Détail et simulation : document
// « Bolidex – rareté : méthode et cartes étalons ».
// (Les poids et toutes les règles de tirage sont dans js/tirage.js, TIRAGE.REGLES.)
let stock = lire('bolidex-paquets', null);
if (!stock || typeof stock.n !== 'number') stock = {n: PAQUET.offerts, prochain: null};
const saveStock = () => ecrire('bolidex-paquets', stock);
const saveColl = () => ecrire('bolidex-collection', [...COLL]);
function majStock() {
  const now = Date.now();
  if (stock.n >= PAQUET.max) { stock.n = PAQUET.max; stock.prochain = null; }
  else if (!stock.prochain) stock.prochain = now + PAQUET.delai;
  while (stock.n < PAQUET.max && stock.prochain && now >= stock.prochain) {
    stock.n++; stock.prochain = stock.n < PAQUET.max ? stock.prochain + PAQUET.delai : null;
  }
  saveStock();
}
const POOL = (m = '') => CARS.filter(c => c.validee && c.rar !== 'secret' && !COLL.has(c.id) && (!m || c.marque === m));
// Série secrète : environ 1 paquet sur 150 (n'importe lequel) cache une carte secrète pas encore trouvée,
// à la place de la carte la moins rare. Rien ne l'annonce avant. (Isaac, Claude IA, 26/12/2026)
// En mode test, le bouton « Une carte secrète » prend une carte secrète publiée pas encore trouvée ; il ne prend
// une carte pas encore publiée que s'il n'en reste aucune de publiée (pour vérifier l'animation). (Isaac, Claude IA ;
// publiées d'abord depuis le 29/12/2026, demande d'Isaac.)
const SECRETES = (test = false) => {
  const pub = CARS.filter(c => c.validee && c.rar === 'secret' && !COLL.has(c.id));
  return pub.length || !test ? pub : CARS.filter(c => c.rar === 'secret' && !COLL.has(c.id));
};
// Paquet choisi (idée d'Isaac) : une fois par jour, le premier paquet propose 3 paquets de marque.
// Seulement les grandes marques (au moins MARQUE_MIN cartes en jeu) où il reste au moins 5 cartes à gagner.
// Les 3 marques du jour sont tirées au hasard et ne changent pas avant le lendemain.
const jour = () => new Date().toLocaleDateString('fr-CA');
// Le dé du prochain paquet : tout le hasard du paquet vient de lui (js/tirage.js). Il reste le même tant
// que le paquet n'est pas ouvert : fermer un choix sans choisir redonne exactement le même choix. (Claude, IA)
// Avec un compte (étape 2), les dés viennent du serveur, 40 d'avance ; sans compte et en mode test, le
// téléphone lance le dé lui-même.
const deCourant = () => {
  if (COMPTES) { const d = lire('bolidex-des', [])[0]; return d ? d.valeur : null; }
  let d = lire('bolidex-de', null); if (d == null) { d = TIRAGE.nouveauDe(); ecrire('bolidex-de', d); } return d;
};
let premierCourant = false; // le paquet en cours a-t-il été proposé comme premier paquet du jour ?
const premierDuJour = () => { const ch = lire('bolidex-choix', null); return !(ch && ch.jour === jour() && ch.fait); };
const choixFait = () => ecrire('bolidex-choix', {jour: jour(), fait: true});
// Paquet spécial (idée d'Isaac) : environ 1 paquet sur 10, hors premier paquet du jour, on choisit entre
// 5 cartes au hasard, ou 5 cartes d'une catégorie (3 avant le 28/12/2026). Une catégorie n'est proposée que si
// elle compte au moins 10 cartes en jeu et qu'il en reste au moins 5 à gagner. (Claude, IA)
const THEMES = { // liste choisie par Isaac (décembre 2026)
  gt: {nom: 'GT et endurance', fond: 'carbone'},
  rallye: {nom: 'Rallye', fond: 'rallye'},
  raid: {nom: 'Rallye-raid', fond: 'dunes'},
  mono: {nom: 'Formule 1 et Formule E', fond: 'f1'},
  supercar: {nom: 'Supercars', fond: 'defaut'},
  gtroute: {nom: 'Grand tourisme', fond: 'defaut'},
  concept: {nom: 'Concepts', fond: 'concept'},
  citadine: {nom: 'Citadines', fond: 'defaut'},
  berline: {nom: 'Berlines', fond: 'defaut'},
  suv: {nom: 'SUV', fond: 'defaut'},
  monospace: {nom: 'Monospaces', fond: 'defaut'},
  utilitaire: {nom: 'Utilitaires', fond: 'utilitaire'},
  curiosite: {nom: 'Curiosités', fond: 'defaut'},
  prestige: {nom: 'Prestige', fond: 'prestige'},
  record: {nom: 'Records', fond: 'records'},
  toutterrain: {nom: 'Tout-terrain', fond: 'toutterrain'},
  electrique: {nom: 'Électriques', fond: 'electrique'},
  hybride: {nom: 'Hybrides', fond: 'hybrides'},
  cabriolet: {nom: 'Cabriolets et roadsters', fond: 'defaut'},
  ancienne: {nom: 'Voitures anciennes', fond: 'entredeuxguerres'},
  // Paquets par pays (grands pays constructeurs ; Isaac, décembre 2026) : fond aux couleurs du drapeau.
  allemagne: {nom: 'Voitures allemandes', pays: 'Allemagne'},
  france: {nom: 'Voitures françaises', pays: 'France'},
  italie: {nom: 'Voitures italiennes', pays: 'Italie'},
  usa: {nom: 'Voitures américaines', pays: 'États-Unis'},
  japon: {nom: 'Voitures japonaises', pays: 'Japon'},
  chine: {nom: 'Voitures chinoises', pays: 'Chine'},
  ru: {nom: 'Voitures britanniques', pays: 'Royaume-Uni'},
  coree: {nom: 'Voitures coréennes', pays: 'Corée du Sud'},
  suede: {nom: 'Voitures suédoises', pays: 'Suède'},
  // Paquet légendaire : 1 seule carte, forcément légendaire (événement rare, voir LEGENDE).
  legende: {nom: 'Légendaire', cartes: 1}
};
// Les filtres des catégories viennent de js/tirage.js, comme tout le hasard des paquets (Claude, IA).
Object.keys(THEMES).forEach(k => { THEMES[k].t = TIRAGE.FILTRES[k]; });
// Ce que le tirage considère comme « déjà à moi » : ma collection, plus (avec un compte) les cartes que
// j'attends d'un échange en cours : elles ne peuvent pas sortir d'un paquet, sinon un ami qui accepte
// pendant que je suis hors ligne me donnerait un doublon. Le serveur refait le tirage avec la même liste.
const POSS = () => { const s = new Set(COLL); if (COMPTES) lire('bolidex-exclues', []).forEach(id => s.add(id)); return s; };
function nouveauPaquet(marque = '', theme = '') {
  const de = deCourant(); if (de == null) return [];
  const out = TIRAGE.paquet(CARS, POSS(), de, {marque, theme});
  if (COMPTES) {
    // Le dé est utilisé : le paquet attend d'être rendu au serveur, qui le vérifiera (même hors ligne).
    const des = lire('bolidex-des', []), d = des.shift(); ecrire('bolidex-des', des);
    ecrire('bolidex-rendus', [...lire('bolidex-rendus', []), {numero: d.numero, ouvert_le: Date.now(), premier: premierCourant,
      jour: jour(), choix: {marque, theme}, cartes: out.map(c => c.id)}]);
  } else ecrire('bolidex-de', null); // dé utilisé
  // Mode test seulement (hors serveur) : forcer une légendaire ou une carte secrète.
  if (TEST && lire('bolidex-test-leg', false) && out.length && !out.some(c => c.rar === 'leg')) {
    const l = TIRAGE.reserve(CARS, COLL, marque).filter(c => c.rar === 'leg' && !out.includes(c));
    if (l.length) out[0] = l[Math.floor(Math.random() * l.length)];
  }
  ecrire('bolidex-test-leg', false);
  const sec = SECRETES(TEST && lire('bolidex-test-secret', false));
  if (TEST && lire('bolidex-test-secret', false) && out.length && sec.length && !out.some(c => c.rar === 'secret')) {
    out.sort((a, b) => RAR[a.rar].ord - RAR[b.rar].ord);
    out[0] = sec[Math.floor(Math.random() * sec.length)];
  }
  ecrire('bolidex-test-secret', false);
  return out.sort((a, b) => RAR[a.rar].ord - RAR[b.rar].ord); // la plus rare à la fin, pour le suspense
}

function fondPaquet(theme) {
  const T = THEMES[theme];
  if (theme === 'legende') return '';
  if (T.pays) { const f = FLAGS[T.pays] || ['#333', '#555', '#333']; return `background-image:linear-gradient(rgba(8,9,12,.55),rgba(8,9,12,.7)),linear-gradient(135deg,${f.map((c, i) => `${c} ${i * 100 / f.length}% ${(i + 1) * 100 / f.length}%`).join(',')})`; }
  // Fonds de carte montrés sans voile ; celui du rallye, très sombre, est un peu éclairci (Isaac, Claude IA).
  return `background-image:${T.fond === 'rallye' ? 'linear-gradient(rgba(255,246,225,.09),rgba(255,246,225,.09)),' : ''}url(fonds/${T.fond}.jpg)`;
}
// Pochette (Isaac, Claude IA) : sachet bombé par les cartes. Soudures dorées striées, légèrement creusées et
// évasées vers l'extérieur ; corps un peu bombé sur les côtés. Lumière venant d'en haut à gauche : liserés
// clairs à gauche et en haut du corps, sombres à droite et en bas (plus marqués à la verticale).
// Le dégradé doré du logo est recopié ici : celui de l'en-tête ne s'affiche pas quand l'en-tête est caché (jeu).
const PACK_VOL = `<svg class="pack-vol" viewBox="0 0 220 330" preserveAspectRatio="none" aria-hidden="true"><path d="M5.5,23 C3.5,90 3.5,240 5.5,307" fill="none" stroke="rgba(255,255,255,.17)" stroke-width="1.4"/><path d="M214.5,23 C216.5,90 216.5,240 214.5,307" fill="none" stroke="rgba(0,0,0,.5)" stroke-width="1.4"/><path d="M6,23.6 H214" stroke="rgba(255,255,255,.08)" stroke-width="1.1"/><path d="M6,306.4 H214" stroke="rgba(0,0,0,.32)" stroke-width="1.1"/></svg>`;
document.body.insertAdjacentHTML('beforeend', '<svg width="0" height="0" style="position:absolute" aria-hidden="true"><linearGradient id="gd-pk" x1="0" y1="0" x2="0" y2="7" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#fff3cf"/><stop offset=".45" stop-color="#e8c66a"/><stop offset="1" stop-color="#b98a2e"/></linearGradient><clipPath id="pk-forme" clipPathUnits="objectBoundingBox"><path transform="scale(.0045454545,.0030303030)" d="M4.3,0 Q110,5 215.7,0 Q215.3,12 214.5,22 C216.5,90 216.5,240 214.5,308 Q215.5,318 215.7,330 Q110,325 4.3,330 Q4.7,318 5.5,308 C3.5,240 3.5,90 5.5,22 Q4.7,12 4.3,0 Z"/></clipPath></svg>');
const PACK_SVG = (m = '', surprise = false, theme = '') => `<div class="pack${m ? ' marque' : ''}${theme ? ' theme' : ''}${theme === 'legende' ? ' legende' : ''}${theme && (THEMES[theme].pays || theme === 'legende') ? ' voile-fond' : ''}"><div class="pack-in"><div class="pack-crimp"></div><div class="pack-body"${theme ? ` style="${fondPaquet(theme)}"` : ''}>${m ? brandLogo(m) : ''}${(document.querySelector('.wordmark')?.outerHTML || '<b>BOLIDEX</b>').replace(/url\(#gd\)/g, 'url(#gd-pk)')}${theme ? `<span class="pack-th">${esc(THEMES[theme].nom)}</span><span class="pack-n">${TIRAGE.nbCartes(theme)} carte${TIRAGE.nbCartes(theme) > 1 ? 's' : ''}</span>` : (surprise && !m ? `<span class="pack-th">Surprise</span><span class="pack-n">${PAQUET.cartes} cartes</span>` : `<span class="pack-n">${m ? esc(m) : PAQUET.cartes + ' cartes'}</span>`)}</div><div class="pack-crimp bas"></div><span class="pack-mention">Jeu de cartes automobile à collectionner</span>${PACK_VOL}</div></div>`;
const dosCarte = () => `<div class="card dos"><div class="card-in">${PIXB('dos-b')}</div></div>`;

if (!ADMIN) {
  document.body.classList.add('jeu');
  // Barre du bas, comme les applis de téléphone : Paquets · Bolidex · Paramètres.
  document.body.insertAdjacentHTML('beforeend', `
<section class="page" id="p-paquets" hidden><div class="pile" id="pile"></div><p class="minuteur" id="minuteur"></p></section>
<section class="page" id="p-param" hidden><h2 class="pg-t">Paramètres</h2>
<div class="reglage" id="compte-bloc"><h3>Mon compte</h3>
<div id="compte-haut" hidden><p id="compte-info"></p><p class="compte-sync" id="compte-sync"></p>
<button class="bouton" id="deconnexion" type="button">Se déconnecter</button><hr class="sep"></div>
<h4>Réinitialiser le Bolidex</h4><p>Efface toutes tes cartes, tes favoris et tes paquets en réserve, pour repartir de zéro. <b>Tu perdras toute ta collection.</b></p>
<div class="action-l"><button class="danger" id="reinit" disabled>Réinitialiser</button><label class="bascule verrou-b"><span>Verrou</span><b>On</b><input type="checkbox" id="ouvre-reinit" role="switch" aria-label="Déverrouiller la réinitialisation"><i></i><b>Off</b></label></div>
<div id="compte-suppr" hidden><hr class="sep"><h4>Supprimer mon compte</h4><p>Efface tout, sur le serveur et sur cet appareil : ton pseudo et toute ta collection. <b>C'est définitif.</b></p>
<div class="action-l"><button class="danger" id="suppr-compte" type="button" disabled>Supprimer</button><label class="bascule verrou-b"><span>Verrou</span><b>On</b><input type="checkbox" id="ouvre-suppr" role="switch" aria-label="Déverrouiller la suppression du compte"><i></i><b>Off</b></label></div></div></div>
<div class="reglage tel"><h3>Affichage</h3><div class="bascule-l"><span>Cartes par ligne</span><label class="bascule"><b>2</b><input type="checkbox" id="grille3" role="switch" aria-label="3 cartes par ligne"><i></i><b>3</b></label></div></div>
<div class="reglage"><h3>Catalogue des cartes</h3><button class="bouton" id="cat-ouvrir" type="button">Voir le catalogue</button></div>
<div class="reglage" id="inst-b" hidden><h3>Application</h3><p class="inst-p">Installe Bolidex sur ton écran d'accueil : il s'ouvre en plein écran, comme une vraie appli, même sans internet.</p><button class="bouton" id="inst-btn" type="button">Installer Bolidex</button></div>
<div class="reglage" id="parr-bloc" hidden><h3>Parrainage</h3><p class="avis-p">Invite un ami : vous gagnez chacun un <strong>paquet légendaire</strong>.</p>
<div class="avis-l"><button class="bouton" id="parr-voir" type="button" aria-expanded="false" aria-controls="parr-det">Afficher mon code de parrainage</button><button class="bouton" id="parr-avoir" type="button" hidden aria-expanded="false" aria-controls="parr-saisie">Saisir un code de parrainage</button></div>
<div class="parr-det" id="parr-det" hidden><div class="parr-code"><b id="parr-code">······</b><button class="bouton or" id="parr-partager" type="button" disabled>Partager</button></div>
<p class="parr-regle">Ton ami reçoit son paquet en créant son compte avec ton code ; toi, quand il a ouvert 5 paquets (5 parrainages au plus).</p><div class="parr-l" id="parr-l"></div></div>
<form class="parr-saisie" id="parr-saisie" hidden><p class="parr-regle" id="parr-saisie-p"></p><div class="parr-ligne"><input id="parr-entree" maxlength="12" autocomplete="off" autocapitalize="characters" spellcheck="false" placeholder="Code d'un ami" aria-label="Code de parrainage d'un ami"><button class="bouton or" type="submit">Valider</button></div></form>
<p class="avis-msg" id="parr-msg" role="status"></p></div>
<div class="reglage" id="avis-bloc" hidden><h3>Retour d'expérience</h3><p class="avis-p">Une idée, un bug, une remarque ? Écris directement au développeur : il lit tous les messages.</p><div class="avis-l"><button class="bouton" id="avis-ouvrir" type="button">Donner mon avis</button><button class="bouton" id="rep-ouvrir" type="button" hidden>Messages du développeur<span class="rep-pas" id="rep-pas" hidden></span></button></div></div>
<div class="reglage infos"><button class="info-l" id="donnees-bloc" data-fiche="donnees" type="button" hidden>Données personnelles<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 5l7 7-7 7" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg></button><button class="info-l" data-fiche="apropos" type="button">À propos<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 5l7 7-7 7" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg></button></div><template id="t-donnees"><h3>Données personnelles</h3><p>Pour jouer, tu as un compte Bolidex. Voici tout ce qu'on garde, et rien d'autre :</p>
<ul><li><b>ton adresse e-mail</b>, seulement pour t'envoyer ton code de connexion. Elle n'est jamais montrée aux autres joueurs ;</li>
<li><b>ton pseudo</b>, que verront tes amis ;</li>
<li><b>ta collection</b> : les cartes que tu as, et quand tu les as eues ;</li>
<li><b>les messages que tu envoies</b> avec « Donner mon avis », avec le type de ton appareil et la version du jeu. Seul l'administrateur les lit ;</li>
<li><b>le parrainage</b> : ton code, ton parrain et tes filleuls. Si tu as utilisé un code, on garde aussi une empreinte chiffrée de ton adresse e-mail (pas l'adresse elle-même), même après la suppression du compte : une même adresse ne profite qu'une fois du parrainage.</li></ul>
<p>Pas de nom, pas d'âge, pas de position, pas de publicité. Ces données sont gardées par Supabase, sur un serveur en Europe (Irlande). L'administrateur du jeu peut les voir, seulement pour aider un joueur ou lutter contre la triche, et ne les transmet à personne.</p>
<p>Tu peux tout effacer à tout moment avec « Supprimer mon compte », dans le bloc « Mon compte » des Paramètres.</p></template><template id="t-apropos"><h3>À propos</h3><p>Les fiches de Bolidex sont rédigées à partir de sources libres et publiques : Wikipédia, Wikidata et les documents des constructeurs. Toutes les photos sont sous licence libre ; leurs auteurs sont crédités au dos de chaque carte.</p><p>Le jeu Bolidex, son design et ses textes sont protégés par le droit d'auteur. © 2026 Bolidex. Les noms et logos des marques appartiennent à leurs propriétaires.</p></template>
<div class="reglage test" id="mode-test" hidden><h3>Mode test</h3><p>Pour vérifier les événements rares sans attendre le hasard. Le test a sa propre collection, séparée de la vraie, effacée quand tu quittes le mode test.</p>
<div class="t-g"><button data-t="paquets">Remplir la réserve</button><button data-t="jour">Premier paquet du jour</button><button data-t="legende">Paquet légendaire</button><button data-t="leg">Une légendaire dans le prochain paquet</button><button data-t="secret">Une carte secrète dans le prochain paquet</button></div>
<div class="t-g"><select id="t-theme" aria-label="Catégorie"></select><button data-t="special">Paquet spécial</button></div><div class="t-g"><button data-t="nouvelles">Annonce de nouvelles cartes</button><button data-t="parrainage">Paquet de parrainage</button></div>
<button class="t-q" data-t="quitter">Quitter le mode test</button></div><p class="version" id="version" hidden></p></section>
<section class="page" id="p-catalogue" hidden><button class="retour" id="cat-retour" type="button">← Paramètres</button><h2 class="pg-t">Catalogue</h2><p class="cat-tot" id="cat-tot"></p><div id="cat-liste"></div></section>
<section class="page" id="p-amis" hidden><h2 class="pg-t">Amis</h2>
<div class="reglage"><h3>Ajouter un ami</h3><form class="ami-cherche" id="ami-f"><input id="ami-q" type="search" placeholder="Pseudo d'un joueur" aria-label="Pseudo d'un joueur" autocomplete="off" maxlength="26"><button class="bouton" type="submit">Chercher</button></form><div class="ami-l" id="ami-res"></div></div>
<div class="reglage" id="ami-recues-b" hidden><h3>Demandes reçues</h3><div class="ami-l" id="ami-recues"></div></div>
<div class="reglage"><h3>Mes amis <span class="ami-n" id="ami-n"></span></h3><div class="ami-l" id="ami-liste"></div></div>
<div class="reglage" id="ami-env-b" hidden><h3>Demandes envoyées</h3><div class="ami-l" id="ami-env"></div></div>
<div class="reglage" id="ech-b" hidden><h3>Échanges</h3><div id="ech-liste"></div></div>
<p class="ami-err" id="ami-err" role="alert"></p></section>
<section class="page" id="p-echange" hidden><button class="retour" id="ech-retour" type="button">← Retour</button><h2 class="pg-t" id="ech-t">Échange</h2>
<div class="reglage ech-resume"><div class="ech-cote"><h3>Je demande <span class="ami-n" id="ech-nd"></span></h3><div class="ech-chips" id="ech-dem"></div></div>
<div class="ech-cote"><h3>Je donne <span class="ami-n" id="ech-ng"></span></h3><div class="ech-chips" id="ech-don"></div></div>
<p class="ami-err" id="ech-err" role="alert"></p><button class="bouton" id="ech-envoyer" type="button">Envoyer la proposition</button></div>
<div class="ech-onglets" role="tablist"><button type="button" role="tab" data-o="demande" id="ech-o-dem"></button><button type="button" role="tab" data-o="donne" id="ech-o-don"></button></div>
<div class="ech-filtres"><input class="ech-q" id="ech-q" type="search" placeholder="Rechercher une carte…" aria-label="Rechercher une carte"><select id="ech-tri" aria-label="Trier"><option value="rar">Tri : rareté</option><option value="marque">Tri : marque</option><option value="nom">Tri : nom</option><option value="annee">Tri : année</option></select></div>
<p class="ech-aide" id="ech-aide"></p><div class="ech-g" id="ech-g"></div></section>
<nav class="nav-bas" aria-label="Navigation"><button data-p="paquets"><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="5" y="2.5" width="14" height="19" rx="2" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M9.5 7.5h3.6a1.9 1.9 0 0 1 0 3.8H9.5zM9.5 11.3h4.1a2 2 0 0 1 0 4.2H9.5z" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/></svg><span>Paquets</span><i class="pastille" id="pastille" hidden></i></button>
<button data-p="bolidex" aria-current="page">${PIXB('nav-b')}<span>Bolidex</span></button>
<button data-p="amis" id="nav-amis" hidden><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="9" cy="8.5" r="3.4" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M3 19.5c.6-3.4 3-5.3 6-5.3s5.4 1.9 6 5.3" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/><circle cx="16.8" cy="9.6" r="2.7" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M15.6 14.6c2.6-.3 4.8 1.2 5.4 4.4" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg><span>Amis</span><i class="pastille" id="pastille-amis" hidden></i></button>
<button data-p="param"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M10.3 2.5h3.4l.5 2.6 1.6.7 2.2-1.5 2.4 2.4-1.5 2.2.7 1.6 2.6.5v3.4l-2.6.5-.7 1.6 1.5 2.2-2.4 2.4-2.2-1.5-1.6.7-.5 2.6h-3.4l-.5-2.6-1.6-.7-2.2 1.5-2.4-2.4 1.5-2.2-.7-1.6-2.6-.5v-3.4l2.6-.5.7-1.6-1.5-2.2 2.4-2.4 2.2 1.5 1.6-.7z" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/><circle cx="12" cy="12" r="3.3" fill="none" stroke="currentColor" stroke-width="1.6"/></svg><span>Paramètres</span></button></nav>
<div class="fiche" id="nouv-f" hidden role="dialog" aria-modal="true" aria-labelledby="nouv-titre"><div class="fiche-in"><h3 id="nouv-titre">Nouvelles cartes</h3><div id="nouv-l"></div><button class="nouv-ok" id="nouv-ok" type="button">OK</button></div></div>
<div class="fiche" id="rep-f" hidden role="dialog" aria-modal="true" aria-labelledby="rep-titre"><div class="fiche-in"><button class="retour" id="rep-retour" type="button">← Retour</button><h3 id="rep-titre">Message du développeur</h3><div id="rep-l"></div></div></div>
<div class="fiche" id="avis-f" hidden role="dialog" aria-modal="true" aria-labelledby="avis-t"><div class="fiche-in"><button class="retour" id="avis-retour" type="button">← Retour</button><h3 id="avis-t">Donner mon avis</h3><p>Ce qui te plaît, ce qui ne marche pas, ce que tu aimerais voir dans le jeu : tout est bienvenu.</p><textarea id="avis-txt" maxlength="5000" rows="9" placeholder="Ton message…" aria-label="Ton message"></textarea><div class="avis-bas"><span id="avis-n">0 / 5 000</span><button class="bouton or" id="avis-env" type="button">Envoyer</button></div><p class="avis-msg" id="avis-msg" role="status"></p></div></div>
<div class="fiche" id="fiche" hidden role="dialog" aria-modal="true"><div class="fiche-in"><button class="retour" id="fiche-retour" type="button">← Retour</button><div id="fiche-corps"></div></div></div>
<div class="modale" id="modale" hidden role="alertdialog" aria-modal="true" aria-labelledby="mod-t"><div class="mod-in"><h3 id="mod-t">Attention</h3><p id="mod-p"></p><div class="mod-b"><button id="mod-non">Annuler</button><button class="danger" id="mod-oui">Oui, je suis sûr</button></div></div></div>
<div class="connexion" id="connexion" hidden role="dialog" aria-modal="true" aria-labelledby="cx-t"><div class="cx-in">
<div class="cx-logo">${PIXB('cx-b')}</div><h2 id="cx-t">Bienvenue dans le Bolidex</h2>
<div class="cx-ferme" id="cx-ferme" hidden><p><b>Le Bolidex arrive bientôt !</b></p><p>Le jeu est encore en cours de développement : il n'est pas encore disponible. <span id="cx-date">Sa date de sortie n'est pas encore fixée.</span></p><p class="cx-rebours" id="cx-rebours" hidden></p></div>
<form id="cx-1"><p id="cx-1-t">Créer un nouveau compte ou se connecter.</p>
<label for="cx-email">Adresse e-mail</label><input id="cx-email" type="email" autocomplete="email" inputmode="email" required>
<button class="bouton" type="submit">Recevoir mon code</button></form>
<form id="cx-2" hidden><p>On t'a envoyé un code à <b id="cx-a"></b>. Regarde aussi dans les spams.</p>
<label for="cx-code">Ton code</label><input id="cx-code" inputmode="numeric" autocomplete="one-time-code" pattern="[0-9 ]{6,10}" maxlength="10" required>
<button class="bouton" type="submit">Valider</button><button class="lien" type="button" id="cx-autre">Changer d'adresse ou renvoyer un code</button></form>
<form id="cx-3" hidden><p>Dernière étape : choisis ton pseudo. C'est le nom que verront tes amis. Tu ne pourras plus le changer.</p>
<label for="cx-pseudo">Ton pseudo (3 à 26 caractères)</label><input id="cx-pseudo" minlength="3" maxlength="26" autocomplete="nickname" required>
<button class="bouton" type="submit">C'est parti</button></form>
<form id="cx-5" hidden><p>Un ami t'a invité ? Entre son code de parrainage : vous recevrez chacun un <b>paquet légendaire</b>.</p>
<label for="cx-parr">Code de parrainage</label><input id="cx-parr" maxlength="12" autocomplete="off" autocapitalize="characters" spellcheck="false" required>
<button class="bouton" type="submit">Valider</button><button class="lien" type="button" id="cx-passer">Passer</button><p class="cx-note">Tu pourras aussi l'entrer plus tard dans les Paramètres, pendant 7 jours.</p></form>
<form id="cx-4" hidden><p>Le compte <b id="cx-p"></b> est déjà ouvert sur un autre appareil. Un compte ne s'ouvre que sur un appareil à la fois.</p>
<p>Si tu te connectes ici, l'autre appareil sera déconnecté. Les cartes qu'il n'a pas encore envoyées au serveur seront perdues.</p>
<button class="bouton" type="submit" id="cx-ici">Me connecter ici</button><button class="lien" type="button" id="cx-annuler">Annuler</button></form>

<p class="cx-err" id="cx-err" role="alert"></p></div></div>
<div class="ouverture" id="ouv" hidden role="dialog" aria-modal="true" aria-label="Ouverture d'un paquet"><div class="ouv-scene" id="ouv-scene"></div></div>`);

  let page = 'bolidex', tick = 0;
  const aller = p => {
    page = p;
    document.querySelectorAll('.nav-bas button').forEach(b => b.toggleAttribute('aria-current', b.dataset.p === ({catalogue: 'param', ami: 'amis', echange: 'amis'}[p] || p)));
    document.body.dataset.page = p;
    majStock(); $('pastille').hidden = !stock.n; $('pastille').textContent = stock.n;
    $('p-paquets').hidden = p !== 'paquets'; $('p-param').hidden = p !== 'param'; $('p-catalogue').hidden = p !== 'catalogue';
    $('p-amis').hidden = p !== 'amis'; $('p-echange').hidden = p !== 'echange';
    if (p === 'param') chargerParrainage().catch(() => {});
    document.body.classList.toggle('vue-ami', p === 'ami');
    // Le bouton Marque suit : sous le pseudo de l'ami dans sa collection, en haut à droite sinon.
    const mq = $('brands-btn');
    if (p === 'ami') $('ami-mq').appendChild(mq); else if (mq.parentElement !== document.querySelector('header')) document.querySelector('header').appendChild(mq);
    if (AMI && p !== 'ami') { AMI = null; majGal(); majBrands(); majCats(); brand = ''; render(); }
    if (COMPTES) majBarreEch();
    if (p === 'amis') dessineAmis();
    if (p === 'catalogue') dessineCatalogue();
    clearInterval(tick);
    if (p === 'paquets') { dessinePile(); tick = setInterval(dessinePile, 1000); }
    scrollTo(0, 0); document.body.scrollTop = 0; // (Firefox Android : c'est la page elle-même qui défile)
  };
  document.querySelector('.nav-bas').addEventListener('click', e => { const b = e.target.closest('button'); if (b) aller(b.dataset.p); });
  $('empty').addEventListener('click', e => { if (e.target.closest('.go-paquets')) aller('paquets'); });

  const duree = ms => { const m = Math.ceil(ms / 60e3), h = Math.floor(m / 60); return h ? `${h} h ${String(m % 60).padStart(2, '0')} min` : `${m} min`; };
  function dessinePile() {
    majStock();
    $('pastille').hidden = !stock.n; $('pastille').textContent = stock.n;
    const fini = !POOL().length;
    $('pile').innerHTML = stock.n && !fini
      ? `<button class="pile-in" id="ouvrir" aria-label="Ouvrir un paquet (${stock.n} en réserve)">${Array.from({length: stock.n}, (_, i) => `<span class="pile-p" style="--i:${stock.n - 1 - i}">${PACK_SVG()}</span>`).join('')}</button><p class="pile-n">${stock.n} paquet${stock.n > 1 ? 's' : ''}</p>`
      : `<div class="pile-vide">${PACK_SVG()}</div><p class="pile-n">${fini ? 'Tu as découvert toutes les cartes disponibles. De nouvelles arrivent bientôt !' : 'Aucun paquet pour le moment.'}</p>`;
    $('minuteur').innerHTML = stock.n >= PAQUET.max ? `Réserve pleine (${PAQUET.max} / ${PAQUET.max}) : ouvre un paquet pour relancer le compte à rebours.`
      : `Prochain paquet dans <b>${duree(stock.prochain - Date.now())}</b>`;
  }
  majStock(); $('pastille').hidden = !stock.n; $('pastille').textContent = stock.n;
  $('pile').addEventListener('click', e => { if (e.target.closest('#ouvrir')) choisir(); });

  // ----- Ouverture d'un paquet (version 3, retours d'Isaac) -----
  // 1. Une fissure lumineuse court en haut du paquet, le haut se détache.
  // 2. Les 5 cartes, rangées DANS le paquet (même largeur), en sortent ; le paquet glisse vers le bas.
  // 3. Les cartes sont déjà prêtes (photos chargées) mais couvertes d'un voile noir au contour gris :
  //    le voile s'efface pour dévoiler la carte du dessus. On la balaie vers la droite pour la suivante.
  // 4. Récapitulatif : tap = la carte s'agrandit depuis sa place, tap = verso, tap = recto,
  //    tap = elle se rétrécit et retourne à sa place ; tap ailleurs = retour aux paquets. (Claude, IA)
  let tirage = [], idx = -1, etape = '', pret = null;
  const scene = () => $('ouv-scene');
  const echelle = () => Math.min((innerWidth - 48) / 360, (innerHeight - 120) / 560, 1);
  const PACK_W = 220, PACK_H = 330, HAUT = 0.2;
  // Ligne de déchirure en dents irrégulières, la même pour la fissure et la découpe des deux morceaux.
  // La fissure lumineuse s'arrête aux bords du sachet (bombé, un peu plus étroit que sa largeur totale). (Isaac, Claude IA)
  function dents() {
    const pts = []; let x = 0;
    while (x < 100) { pts.push([x, HAUT * 100 + (pts.length % 2 ? 2.2 : -1.6) + (Math.random() - .5) * 1.6]); x += 5 + Math.random() * 4; }
    pts.push([100, HAUT * 100]); return pts;
  }
  function choisir() {
    majStock(); if (!stock.n) return;
    if (deCourant() == null) {
      // Plus de dé d'avance : il faut du réseau pour en recevoir d'autres.
      annoncer(lire('bolidex-sync', 0) ? 'Quel passionné ! Tu as ouvert tous tes paquets d\'avance. Connecte-toi à internet pour en recharger 40 de plus.'
        : 'Connexion au serveur en cours pour préparer tes paquets… Réessaie dans un instant.');
      synchroniser(); return;
    }
    premierCourant = premierDuJour();
    let o = TIRAGE.offre(CARS, POSS(), deCourant(), premierCourant);
    // Mode test : « Paquet légendaire » et « Paquet spécial » forcent le choix.
    const force = TEST && lire('bolidex-special', '');
    if (force) o = {type: 'special', choix: [{marque: '', theme: ''}, {marque: '', theme: force}]};
    if (o.type === 'aucun') return ouvrir();
    if (o.type === 'special') {
      const sp = o.choix[1].theme;
      return afficheChoix(sp === 'legende' ? 'Paquet légendaire' : 'Paquet spécial', `<div class="choix duo"><button class="choix-p" data-m="" aria-label="Paquet surprise de ${PAQUET.cartes} cartes">${PACK_SVG('', true)}</button><button class="choix-p" data-th="${sp}" aria-label="Paquet ${esc(THEMES[sp].nom)} de ${TIRAGE.nbCartes(sp)} carte${TIRAGE.nbCartes(sp) > 1 ? 's' : ''}">${PACK_SVG('', false, sp)}</button></div>`);
    }
    afficheChoix('Premier paquet de la journée', `<div class="choix">${o.choix.map(({marque: m}) => `<button class="choix-p" data-m="${esc(m)}" aria-label="Paquet ${esc(m || 'surprise')}">${PACK_SVG(m, !m)}</button>`).join('')}</div>`);
  }
  // Un paquet à choix s'annonce d'abord par un titre plein écran, pour casser le rythme et éviter de choisir
  // par réflexe ; puis le titre monte, les paquets apparaissent avec « Choisis ton paquet ». (Isaac, Claude IA)
  let choixPret = 0;
  function afficheChoix(titre, paquets) {
    clearInterval(tick); etape = 'intro'; choixPret = Infinity; afficheChoix.t0 = Date.now();
    $('ouv').hidden = false; document.body.classList.add('fige');
    scene().innerHTML = `<div class="intro"><p class="intro-t">${titre}</p><p class="intro-s">Choisis ton paquet</p>${paquets}</div>`;
    const suite = () => { if (etape !== 'intro') return; etape = 'choix'; scene().querySelector('.intro').classList.add('pret'); choixPret = Date.now() + 700; };
    setTimeout(suite, 1600);
    afficheChoix.suite = suite;
  }
  // Charge les 5 photos avant de les montrer, pour qu'elles ne s'affichent jamais en retard.
  const charge = cs => Promise.all(cs.filter(c => c.image).map(c => new Promise(ok => { const i = new Image(); i.onload = i.onerror = ok; i.src = c.image; i.decode?.().then(ok, ok); })));
  function ouvrir(marque = '', theme = '', source = null) {
    majStock(); if (!stock.n) return;
    source = source || document.querySelector('#pile .pile-p:last-child .pack');
    document.querySelector('#pile')?.classList.add('efface');
    tirage = nouveauPaquet(marque, theme); if (!tirage.length) return;
    // Les cartes rejoignent la collection dès l'ouverture : rien n'est perdu si l'appli se ferme.
    stock.n--; if (!stock.prochain) stock.prochain = Date.now() + PAQUET.delai; saveStock();
    tirage.forEach(c => COLL.add(c.id)); saveColl(); synchroniser();
    retourOuv = 'paquets';
    animer(source, PACK_SVG(marque, false, theme));
  }
  // Cartes reçues d'un échange : elles arrivent avec l'animation d'ouverture habituelle, dans un paquet
  // « Échange » (plan « Amis et échanges »). (Claude, IA)
  function recevoir(cartes, pseudo) {
    if (!cartes.length || !$('ouv').hidden) return false;
    tirage = cartes; retourOuv = 'amis';
    const pk = PACK_SVG('', false, '').replace(/<span class="pack-n">[^<]*<\/span>/,
      `<span class="pack-th">Échange</span><span class="pack-n">${esc(pseudo)} · ${cartes.length} carte${cartes.length > 1 ? 's' : ''}</span>`);
    animer(null, pk);
    return true;
  }
  // Paquet légendaire offert par le parrainage (Isaac, Claude IA, 29/12/2026). C'est un dé à part, donné par le
  // serveur : la carte est tirée ici, avec la collection du moment, comme un paquet ordinaire, puis rendue au
  // serveur qui refait le tirage (aucun doublon possible, même hors ligne). Un petit message dit d'où il vient.
  let essaisCadeau = 0;
  ouvrirCadeau = (test = false) => {
    const l = test ? [{id: 0, valeur: TIRAGE.nouveauDe(), raison: Math.random() < .5 ? 'filleul' : 'parrain', de_qui: 'Max'}] : (COMPTES ? lire('bolidex-cadeaux', []) : []);
    const k = l[0]; if (!k) return;
    const occupe = !test && (($('connexion') && !$('connexion').hidden) || document.getElementById('demarrage') || !$('ouv').hidden
      || !$('modale').hidden || ($('avis-f') && !$('avis-f').hidden) || ($('rep-f') && !$('rep-f').hidden) || !$('nouv-f').hidden);
    if (occupe) { if (++essaisCadeau < 60) setTimeout(ouvrirCadeau, 3000); return; }
    essaisCadeau = 0;
    const LEG = {marque: '', theme: 'legende'};
    const cartes = TIRAGE.paquet(CARS, POSS(), k.valeur, LEG);
    if (!cartes.length) return; // toutes les légendaires déjà trouvées : le paquet attend les prochaines
    const qui = esc(k.de_qui || 'ton ami');
    confirmer(k.raison === 'parrain'
      ? `<b>${qui}</b> a ouvert ses 5 premiers paquets : merci de l'avoir invité ! Voici ton paquet légendaire de parrainage.`
      : `Bienvenue dans le Bolidex ! Grâce au code de <b>${qui}</b>, voici ton paquet légendaire de parrainage.`,
      () => {
        if (!test) {
          // Le paquet est ouvert : il attend d'être rendu au serveur, comme les autres.
          ecrire('bolidex-cadeaux', lire('bolidex-cadeaux', []).filter(x => x.id !== k.id));
          ecrire('bolidex-rendus', [...lire('bolidex-rendus', []), {numero: -k.id, cadeau: k.id, ouvert_le: Date.now(), premier: false,
            jour: jour(), choix: LEG, cartes: cartes.map(c => c.id)}]);
        }
        cartes.forEach(c => COLL.add(c.id)); saveColl(); if (!test) synchroniser();
        tirage = cartes; retourOuv = 'paquets';
        animer(null, PACK_SVG('', false, 'legende').replace(/<span class="pack-n">[^<]*<\/span>/, '<span class="pack-n">Parrainage</span>'));
      }, 'Parrainage', 'Ouvrir mon paquet');
    $('mod-non').hidden = true; $('mod-oui').classList.remove('danger'); $('modale').classList.add('info'); // message doré, un seul bouton
  };
  let retourOuv = 'paquets';
  function animer(source, pk) {
    pret = charge(tirage);
    clearInterval(tick);
    idx = -1; etape = 'paquet';
    $('ouv').hidden = false; document.body.classList.add('fige');
    const s = echelle(), d = dents();
    const poly = d.map(([x, y]) => `${x}% ${y}%`).join(',');
    const k = (PACK_W - 40) / (360 * s); // les cartes rangées dans le paquet, un peu plus étroites que lui
    // La pile (cartes voilées, la plus rare en dessous) : elle reste la même du paquet jusqu'à la fin.
    // Seules les 2 cartes du dessus sont dessinées en entier : les autres, cachées sous leur voile, sont
    // complétées au fur et à mesure (beaucoup moins de travail pour le téléphone pendant l'animation).
    const pile = tirage.map((c, i) => `<div class="pc" data-i="${i}" style="--k:${i};width:${360 * s}px;height:${560 * s}px"><div style="transform:scale(${s});transform-origin:top left">${i < 2 ? recto(c) : ''}</div><div class="voile"></div></div>`).reverse().join('');
    const G = Math.min(1.35, innerHeight * 0.55 / PACK_H, (innerWidth - 60) / PACK_W);
    scene().innerHTML = `<div class="vol" style="--g:${G}"><div class="ouv-pack" style="width:${PACK_W}px;height:${PACK_H}px;--k0:${k}">
<div class="dedans" style="width:${360 * s}px;height:${560 * s}px">${pile}${''}</div>
<div class="pk-bas" style="clip-path:polygon(${poly},100% 100%,0 100%)">${pk}</div>
<div class="pk-haut" style="clip-path:polygon(0 0,100% 0,${[...d].reverse().map(([x, y]) => `${x}% ${y}%`).join(',')})">${pk}</div>
<svg class="fissure" viewBox="0 0 ${PACK_W} ${PACK_H}"><polyline points="${d.map(([x, y]) => [Math.min(97.4, Math.max(2.6, x)), y]).map(([x, y]) => `${(x * PACK_W / 100).toFixed(1)},${(y * PACK_H / 100).toFixed(1)}`).join(' ')}" pathLength="100"/></svg></div></div>`;
    envol(source, G);
  }
  // Le paquet touché glisse et grandit jusqu'au centre pendant que les autres s'effacent et que le fond
  // s'assombrit, au lieu d'apparaître d'un coup. (Isaac, Claude IA)
  function envol(source, G) {
    const vol = scene().querySelector('.vol'), r = source?.getBoundingClientRect();
    $('ouv').classList.add('arrive');
    if (r && r.width) {
      const v = vol.getBoundingClientRect(), cx = v.left + v.width / 2, cy = v.top + v.height / 2;
      vol.style.transition = 'none';
      vol.style.transform = `translate(${r.left + r.width / 2 - cx}px,${r.top + r.height / 2 - cy}px) scale(${r.width / PACK_W})`;
      vol.getBoundingClientRect();
      vol.style.transition = '';
    }
    requestAnimationFrame(() => requestAnimationFrame(() => { $('ouv').classList.remove('arrive'); vol.style.transform = ''; }));
  }
  function dechirer() {
    const p = scene().querySelector('.ouv-pack'); etape = 'anim';
    p.classList.add('fissure-on');
    setTimeout(() => p.classList.add('ouvert'), 650);
    setTimeout(() => p.classList.add('sortie'), 950);
    // Le rapprochement des cartes s'enchaîne avec leur sortie du paquet, sans arrêt entre les deux,
    // et le dévoilement attend qu'il soit fini. (Isaac, Claude IA)
    setTimeout(async () => { p.classList.add('pose'); const t0 = Date.now(); await pret; setTimeout(devoile, Math.max(150, 850 - (Date.now() - t0))); }, 1400);
  }
  function devoile() {
    idx++;
    if (idx >= tirage.length) return resume();
    const c = tirage[idx], el = scene().querySelector(`.pc[data-i="${idx}"]`);
    const apres = scene().querySelector(`.pc[data-i="${idx + 1}"] > div`);
    if (apres && !apres.innerHTML) apres.innerHTML = recto(tirage[idx + 1]);
    etape = 'carte';
    if (c.rar === 'secret') return secrete(el);
    el.classList.add('dessus', 'devoile', c.rar);
    if (c.rar === 'leg') {
      el.insertAdjacentHTML('beforeend', '<div class="eclat"></div>');
      setTimeout(() => { try { navigator.vibrate?.([60, 40, 120]); } catch (e) {} }, 900);
    }
    glisser(el);
  }
  // Découverte d'une carte secrète (Isaac, Claude IA) : les lumières s'éteignent, « ??? » grésille dans le noir,
  // puis un projecteur s'allume sur la carte noire, qui sort de l'ombre. Le joueur ne peut rien toucher pendant ce temps.
  function secrete(el) {
    // Revue le 29/12/2026 (Isaac ; Claude, IA) : noir, « ??? » qui grésille, puis le noir s'ouvre depuis le centre
    // et la carte jaillit en tremblant, devant un halo blanc et des lignes de vitesse en diagonale.
    etape = 'anim';
    const vibre = m => { try { navigator.vibrate?.(m); } catch (e) {} };
    const ouv = $('ouv'), au = (x, y) => x + Math.random() * (y - x);
    const lignes = Array.from({length: 26}, () => `<i style="--y:${au(0, 100).toFixed(1)}%;--h:${au(1.5, 4).toFixed(1)}px;--o:${au(.35, .9).toFixed(2)};--d:${au(.35, .75).toFixed(2)}s;--r:-${au(0, .75).toFixed(2)}s"></i>`).join('');
    ouv.insertAdjacentHTML('afterbegin', `<div class="sec-fx" id="sec-fx"><div class="sec-lignes">${lignes}</div><div class="sec-halo"></div><div class="sec-rayons"><i class="r1"></i><i class="r2"></i></div></div>`);
    ouv.insertAdjacentHTML('beforeend', '<div class="nuit" id="nuit"><div class="nuit-noir"></div><p class="nuit-t">???</p></div>');
    el.classList.add('dessus', 'secret');
    vibre(40);
    requestAnimationFrame(() => $('nuit').classList.add('on'));
    setTimeout(() => { $('nuit').classList.add('grille'); vibre([30, 60, 30]); }, 700);
    setTimeout(() => {
      ouv.classList.add('sec'); $('sec-fx').classList.add('on');
      $('nuit').classList.add('porte');
      el.classList.add('devoile', 'jaillit', 'petite'); vibre([40, 300, 60, 300, 90, 300, 140, 300, 260]);
    }, 2250);
    // L'ouverture et l'arrivée de la carte durent 3,4 s (revue le 29/12/2026 : plus lent, pour marquer l'événement).
    // La carte arrive à 70 % de sa taille, tremble, puis grandit lentement (3 s) jusqu'à sa taille normale.
    setTimeout(() => { el.classList.remove('jaillit'); el.classList.add('tremble'); vibre([25, 25, 25, 25, 25, 25]); $('nuit')?.remove(); }, 5700);
    setTimeout(() => { el.classList.add('grandit'); }, 6100);
    setTimeout(() => { el.classList.remove('tremble'); etape = 'carte'; glisser(el); }, 6650);
    setTimeout(() => { if (el.isConnected) el.insertAdjacentHTML('beforeend', '<p class="sec-annonce">Carte secrète découverte</p>'); }, 9000);
    // Le halo s'adoucit ; les rayons et les lignes de vitesse restent tant que la carte est à l'écran (demande d'Isaac).
    setTimeout(() => $('sec-fx')?.classList.add('calme'), 11000);
  }
  // Balayer la carte vers la droite (un simple tap marche aussi, même pendant le dévoilement).
  function glisser(el) {
    let x0 = null, dx = 0;
    el.addEventListener('pointerdown', e => { if (etape !== 'carte') return; x0 = e.clientX; dx = 0; el.setPointerCapture(e.pointerId); el.style.transition = 'none'; });
    let image = 0;
    el.addEventListener('pointermove', e => { if (x0 === null) return; dx = Math.max(0, e.clientX - x0); if (!image) image = requestAnimationFrame(() => { image = 0; if (x0 !== null) el.style.transform = `translate3d(${dx}px,0,0) rotate(${dx / 25}deg)`; }); });
    el.addEventListener('pointerup', () => {
      if (x0 === null) return; x0 = null; el.style.transition = '';
      if (dx > 70 || dx < 6) suivante(el); else el.style.transform = '';
    });
    el.addEventListener('pointercancel', () => { x0 = null; el.style.transition = ''; el.style.transform = ''; });
  }
  function suivante(el) {
    if (etape !== 'carte') return; etape = 'anim';
    // Fond de la carte secrète : il s'efface dès qu'on passe à la suivante, puis il est retiré.
    if ($('sec-fx')) { $('sec-fx').classList.remove('on'); setTimeout(() => { $('sec-fx')?.remove(); $('ouv').classList.remove('sec'); }, 1000); }
    el.style.transform = ''; el.classList.add('part');
    setTimeout(() => { el.remove(); devoile(); }, 280);
  }
  function resume() {
    etape = 'fin';
    const s = Math.min((innerWidth - 48) / (2 * 360 + 12), (innerHeight - 140) / (3 * 560 + 24), 0.42);
    scene().innerHTML = `<div class="resume"><div class="res-g">${tirage.map(c => `<div class="res-c" style="width:${360 * s}px;height:${560 * s}px"><div style="transform:scale(${s});transform-origin:top left">${recto(c)}</div></div>`).join('')}</div></div>`;
  }
  // Correctif : la pile effacée pendant l'ouverture doit réapparaître au retour (sinon paquets invisibles). Claude (IA)
  const fermer = () => { $('pile').classList.remove('efface'); $('ouv').hidden = true; document.body.classList.remove('fige'); majGal(); majBrands(); majCats(); render(); aller(retourOuv); };
  // Zoom du récapitulatif : la grande carte part exactement de la vignette et y revient (même position, même taille).
  let zoom = null;
  function zoomer(vignette, i) {
    const c = tirage[i], s = echelle(), r = vignette.getBoundingClientRect();
    const W = 360 * s, H = 560 * s, x = (innerWidth - W) / 2, y = (innerHeight - H) / 2;
    const depuis = `translate(${r.left - x}px,${r.top - y}px) scale(${r.width / W})`;
    $('ouv').insertAdjacentHTML('beforeend', `<div class="zoom" id="zoom"><div class="zoom-c" id="zoom-c" style="left:${x}px;top:${y}px;width:${W}px;height:${H}px;transform:${depuis}"><div class="flip" style="transform:scale(${s})"><div class="flip-in" id="zoom-f"><div class="face">${recto(c)}</div><div class="face verso">${verso(c)}</div></div></div></div></div>`);
    vignette.style.visibility = 'hidden';
    zoom = {etape: 1, depuis, vignette};
    requestAnimationFrame(() => requestAnimationFrame(() => { $('zoom').classList.add('on'); $('zoom-c').style.transform = 'none'; }));
  }
  function dezoomer() {
    const z = zoom; zoom = null;
    $('zoom').classList.remove('on'); $('zoom-c').style.transform = z.depuis;
    setTimeout(() => { z.vignette.style.visibility = ''; $('zoom')?.remove(); }, 420);
  }
  $('ouv').addEventListener('click', e => {
    if (e.target.closest('a')) return;
    if (etape === 'intro') { if (Date.now() - afficheChoix.t0 > 800) afficheChoix.suite(); return; }
    if (etape === 'choix') { const b = e.target.closest('.choix-p'); if (!b || Date.now() < choixPret) return; if (b.closest('.duo')) { ecrire('bolidex-special', ''); ouvrir('', b.dataset.th || '', b.querySelector('.pack')); } else { choixFait(); ouvrir(b.dataset.m, '', b.querySelector('.pack')); } return; }
    if (etape === 'paquet') return dechirer();
    if (etape !== 'fin') return;
    if (zoom) {
      if (zoom.etape === 1 || zoom.etape === 2) { $('zoom-f').classList.toggle('back'); zoom.etape++; }
      else dezoomer();
      return;
    }
    const v = e.target.closest('.res-c');
    if (v) zoomer(v, [...scene().querySelectorAll('.res-c')].indexOf(v)); else fermer();
  });

  // ----- Mode test (adresse …/?test, ou lien « Test du jeu » de l'admin) : déclenche les événements rares. Claude (IA)
  if (TEST) {
    $('mode-test').hidden = false;
    $('t-theme').innerHTML = Object.keys(THEMES).filter(k => k !== 'legende').map(k => `<option value="${k}">${esc(THEMES[k].nom)} (${POOL().filter(THEMES[k].t).length} à gagner)</option>`).join('');
    $('mode-test').addEventListener('click', e => {
      const t = e.target.closest('button')?.dataset.t; if (!t) return;
      if (t === 'paquets') stock = {n: PAQUET.max, prochain: null};
      if (t === 'jour') ecrire('bolidex-choix', null);
      if (t === 'legende') ecrire('bolidex-special', 'legende');
      if (t === 'special') ecrire('bolidex-special', $('t-theme').value);
      if (t === 'leg') ecrire('bolidex-test-leg', true);
      if (t === 'secret') ecrire('bolidex-test-secret', true);
      if (t === 'nouvelles') { annoncerNouvelles(true); return; }
      if (t === 'parrainage') { ouvrirCadeau(true); return; }
      if (t === 'quitter') { try { Object.keys(localStorage).filter(k => k.startsWith('bolidex-test:')).forEach(k => localStorage.removeItem(k)); } catch (e) {} location.href = './?admin'; return; } // retour au menu admin (Isaac, Claude IA)
      if (t !== 'leg' && t !== 'secret' && t !== 'paquets' && stock.n < 1) stock.n = 1;
      saveStock(); aller('paquets');
    });
  }

  // ----- Catalogue des cartes (idée d'Isaac, Claude IA, 26/12/2026) : toutes les cartes publiées, rangées par
  // pays puis par marque, dans l'ordre des années. Les cartes pas encore gagnées restent lisibles mais grisées,
  // sans leur rareté (pour garder la surprise du paquet).
  function dessineCatalogue() {
    // Rangement par série (Isaac, 26/12/2026) : une série reste entière sous un même sous-titre, de la carte la plus récente
    // à la plus ancienne (numéros décroissants), et le pays
    // du titre est celui de la plupart de ses cartes (la 356 « No. 1 », autrichienne, reste avec les Porsche).
    // La série secrète reste hors des pays et du total : elle n'apparaît, en bas, qu'après sa première carte trouvée.
    const pub = CARS.filter(c => c.validee && c.rar !== 'secret'), sec = CARS.filter(c => c.validee && c.rar === 'secret').sort((x, y) => y.num - x.num), a = (x, y) => x.localeCompare(y, 'fr');
    const series = {};
    pub.forEach(c => (series[c.serie] ||= []).push(c));
    const paysDe = l => { const n = {}; l.forEach(c => { n[c.pays] = (n[c.pays] || 0) + 1; }); return Object.keys(n).sort((x, y) => n[y] - n[x])[0]; };
    const parPays = {};
    Object.entries(series).forEach(([s, l]) => { (parPays[paysDe(l)] ||= []).push([s, l.sort((x, y) => y.num - x.num)]); });
    const eu = l => l.filter(c => COLL.has(c.id)).length, replies = lire('bolidex-cat-replies', []);
    $('cat-tot').innerHTML = `Tu as <b>${eu(pub)}</b> carte${eu(pub) > 1 ? 's' : ''} sur ${pub.length}.`;
    $('cat-liste').innerHTML = Object.keys(parPays).sort(a).map(p => {
      const ss = parPays[p].sort((x, y) => a(x[0], y[0])), tout = ss.flatMap(x => x[1]);
      return `<details class="cat-pays" data-k="${esc(p)}"${replies.includes(p) ? '' : ' open'}><summary><h3>${flag(p)}<span>${esc(p)}</span><small>${eu(tout)} / ${tout.length}</small><svg class="chev" viewBox="0 0 24 24" aria-hidden="true"><path d="M6 9l6 6 6-6" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg></h3></summary>`
        + ss.map(([s, l]) => {
          // Série d'une marque : son logo ; série d'un pays (marques à moins de 5 cartes) : pas de logo, la marque devant chaque nom.
          const uneMarque = l.every(c => c.marque === s) || LOGOS[s];
          return `<details class="cat-serie" data-k="serie:${esc(s)}"${replies.includes('serie:' + s) ? '' : ' open'}><summary><h4>${uneMarque ? brandLogo(s).replace('lg plate', 'lg plate' + (NOM_ENTIER.includes(s) ? ' long' : '')) : ''}<span>${NOMS_SERIE[l[0].liste] === s ? 'Série ' + esc(s) + ' (autres marques)' : esc(s)}</span><small>${eu(l)} / ${l.length}</small><svg class="chev" viewBox="0 0 24 24" aria-hidden="true"><path d="M6 9l6 6 6-6" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg></h4></summary><ul>`
            + l.map(c => { const ok = COLL.has(c.id); return `<li class="${ok ? 'eue' : 'manque'}"><span class="cat-nom">${c.marque !== s && !c.nom.startsWith(c.marque) ? `<i class="cat-mq">${esc(c.marque)}</i> ` : ''}${esc(c.nom)}</span><span class="cat-an">${!c.debut ? '' : c.fin === '' ? c.debut : years(c)}</span>${ok ? `<span class="cat-r" style="color:${RAR[c.rar].chip}">${RCODE[c.rar]}</span>` : '<span class="cat-r"></span>'}</li>`; }).join('')
            + '</ul></details>';
        }).join('') + '</details>';
    }).join('')
      + (eu(sec) ? `<details class="cat-pays cat-secrete" data-k="secrete"${replies.includes('secrete') ? '' : ' open'}><summary><h3><span>Série secrète</span><small>${eu(sec)} / ${sec.length}</small><svg class="chev" viewBox="0 0 24 24" aria-hidden="true"><path d="M6 9l6 6 6-6" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg></h3></summary><ul>`
        + sec.map(c => COLL.has(c.id) ? `<li class="eue"><span class="cat-nom"><i class="cat-mq">${esc(c.marque)}</i> ${esc(c.nom)}</span><span class="cat-an">${c.debut || ''}</span><span class="cat-r" style="color:${RAR.secret.txt}">???</span></li>` : '<li class="manque inconnue"><span class="cat-nom">???</span><span class="cat-an"></span><span class="cat-r"></span></li>').join('')
        + '</ul></details>' : '');
  }
  // Pays et séries repliés (petite flèche à droite du titre) : gardés sur le téléphone pour la prochaine visite. (Isaac, Claude IA)
  $('cat-liste').addEventListener('toggle', e => {
    const d = e.target; if (!d.dataset?.k) return;
    const r = new Set(lire('bolidex-cat-replies', [])); d.open ? r.delete(d.dataset.k) : r.add(d.dataset.k); ecrire('bolidex-cat-replies', [...r]);
  }, true);
  $('cat-ouvrir').addEventListener('click', () => aller('catalogue'));
  // Numéro de version tout en bas des Paramètres : celui du service worker (sw.js), lu dans le nom de son
  // cache « bolidex-vNN ». (Isaac, Claude IA, 27/12/2026)
  try {
    caches.keys().then(noms => {
      const v = Math.max(0, ...noms.map(n => +(/^bolidex-v(\d+)$/.exec(n) || [])[1] || 0));
      if (v) { $('version').textContent = 'Version ' + v; $('version').hidden = false; }
    }).catch(() => {});
  } catch (e) {}
  // Données personnelles et À propos : un titre dans les Paramètres, le texte dans une petite fenêtre.
  // On la ferme avec « Retour », en touchant à côté, ou avec Échap. (Isaac, Claude IA, 27/12/2026)
  const fermerFiche = () => { $('fiche').hidden = true; };
  document.querySelectorAll('[data-fiche]').forEach(b => b.addEventListener('click', () => {
    $('fiche-corps').replaceChildren($('t-' + b.dataset.fiche).content.cloneNode(true));
    $('fiche').hidden = false; $('fiche-retour').focus();
  }));
  $('fiche-retour').addEventListener('click', fermerFiche);
  $('fiche').addEventListener('click', e => { if (e.target === e.currentTarget) fermerFiche(); });
  addEventListener('keydown', e => { if (e.key === 'Escape' && !$('fiche').hidden) fermerFiche(); });
  $('cat-retour').addEventListener('click', () => aller('param'));

  // ----- Retour d'expérience (Isaac, Claude IA, 28/12/2026) -----
  // Une petite fenêtre pour écrire au développeur. Le message part avec le pseudo, le type d'appareil et la
  // version du jeu ; l'administrateur le lit dans la version admin et le reçoit par e-mail. Le brouillon est
  // gardé sur l'appareil tant qu'il n'est pas parti (fenêtre fermée, pas de réseau…).
  if (COMPTES) {
    $('avis-bloc').hidden = false;
    const MAX = 5000, fmt = n => n.toLocaleString('fr-FR');
    let cleAvis = null;
    const compter = () => { const n = $('avis-txt').value.length; $('avis-n').textContent = `${fmt(n)} / ${fmt(MAX)}`; $('avis-n').classList.toggle('plein', n >= MAX); };
    const fermerAvis = () => { $('avis-f').hidden = true; };
    const appareil = () => {
      const ua = navigator.userAgent;
      const sys = /iPhone|iPad|iPod/.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1) ? 'iPhone/iPad'
        : /Android/.test(ua) ? 'Android' : /Windows/.test(ua) ? 'Windows' : /Mac OS X/.test(ua) ? 'Mac' : /Linux/.test(ua) ? 'Linux' : 'Autre';
      const nav = /EdgA?\//.test(ua) ? 'Edge' : /SamsungBrowser/.test(ua) ? 'Samsung Internet' : /OPR\//.test(ua) ? 'Opera'
        : /Firefox|FxiOS/.test(ua) ? 'Firefox' : /CriOS|Chrome/.test(ua) ? (navigator.brave ? 'Brave' : 'Chrome') : /Safari/.test(ua) ? 'Safari' : 'autre navigateur';
      const appli = matchMedia('(display-mode: standalone)').matches || navigator.standalone ? 'appli installée' : 'navigateur';
      return `${sys} · ${nav} · ${appli} · écran ${screen.width}×${screen.height}`;
    };
    const version = async () => { try { return Math.max(0, ...(await caches.keys()).map(n => +(/^bolidex-v(\d+)$/.exec(n) || [])[1] || 0)) || null; } catch (e) { return null; } };
    $('avis-ouvrir').addEventListener('click', () => {
      if ($('avis-msg').classList.contains('ok')) { $('avis-msg').textContent = ''; $('avis-msg').className = 'avis-msg'; }
      $('avis-txt').value = lire('bolidex-avis-brouillon', ''); compter();
      $('avis-f').hidden = false; $('avis-txt').focus();
    });
    $('avis-txt').addEventListener('input', () => { compter(); if ($('avis-msg').classList.contains('err')) { $('avis-msg').textContent = ''; $('avis-msg').className = 'avis-msg'; } ecrire('bolidex-avis-brouillon', $('avis-txt').value); cleAvis = null; });
    $('avis-env').addEventListener('click', async () => {
      const texte = $('avis-txt').value.trim();
      if (!texte) { $('avis-msg').className = 'avis-msg err'; $('avis-msg').textContent = 'Écris ton message avant de l\'envoyer.'; return; }
      $('avis-env').disabled = true; $('avis-msg').className = 'avis-msg'; $('avis-msg').textContent = 'Envoi…';
      cleAvis = cleAvis || (crypto.randomUUID ? crypto.randomUUID() : 'xxxxxxxx-xxxx-4xxx-8xxx-xxxxxxxxxxxx'.replace(/x/g, () => (Math.random() * 16 | 0).toString(16)));
      try {
        await SERVEUR.envoyerAvis({cle: cleAvis, texte, appareil: appareil(), version: await version()});
        cleAvis = null; ecrire('bolidex-avis-brouillon', ''); $('avis-txt').value = ''; compter();
        $('avis-msg').className = 'avis-msg ok'; $('avis-msg').textContent = 'Merci ! Ton message est bien parti.';
      } catch (e) {
        $('avis-msg').className = 'avis-msg err';
        $('avis-msg').textContent = (e.message || 'Le message n\'a pas pu partir.') + (e.code === 'reseau' ? ' Ton message est gardé : tu pourras le renvoyer plus tard.' : '');
      }
      $('avis-env').disabled = false;
    });
    $('avis-retour').addEventListener('click', fermerAvis);

    // Réponses du développeur. Le bouton « Messages du développeur » n'existe que pour un joueur qui a reçu
    // une réponse ; une réponse pas encore lue s'ouvre toute seule dès que le joueur est sur le jeu (pas pendant
    // la connexion, l'écran d'ouverture ou l'ouverture d'un paquet). (Isaac, Claude IA, 28/12/2026)
    const date = d => d ? new Date(d).toLocaleDateString('fr-FR', {day: 'numeric', month: 'long', year: 'numeric'}) : '';
    const majBoutonRep = () => {
      const l = lire('bolidex-reponses', []) || [], n = l.filter(r => !r.lu).length;
      $('rep-ouvrir').hidden = !l.length; $('rep-pas').hidden = !n; $('rep-pas').textContent = n;
    };
    const ouvrirReponses = () => {
      const l = lire('bolidex-reponses', []) || [], nouv = l.filter(r => !r.lu);
      $('rep-titre').textContent = nouv.length ? (nouv.length > 1 ? 'Nouveaux messages du développeur' : 'Un message du développeur') : 'Messages du développeur';
      $('rep-l').innerHTML = l.map(r => `<article class="rep${r.lu ? '' : ' nouveau'}"><p class="rep-d">${r.lu ? '' : '<span class="msg-n">Nouveau</span>'}Le ${date(r.envoye_le)}</p>
<p class="rep-t">${esc(r.texte)}</p>${r.avis_texte ? `<details class="rep-q"><summary>En réponse à ton message${r.avis_le ? ' du ' + date(r.avis_le) : ''}</summary><p>${esc(r.avis_texte)}</p></details>` : ''}</article>`).join('');
      $('rep-f').hidden = false; $('rep-retour').focus();
      if (nouv.length) {
        SERVEUR.vuReponses(nouv.map(r => r.id)).then(() => {
          const ids = new Set(nouv.map(r => r.id));
          ecrire('bolidex-reponses', (lire('bolidex-reponses', []) || []).map(r => ids.has(r.id) ? {...r, lu: true} : r)); majBoutonRep();
        }).catch(() => {});
      }
    };
    let essais = 0;
    const annoncerReponse = () => {
      if (!(lire('bolidex-reponses', []) || []).some(r => !r.lu) || !$('rep-f').hidden) return;
      const occupe = !$('connexion').hidden || document.getElementById('demarrage') || !$('ouv')?.hidden || !$('modale').hidden || !$('avis-f').hidden;
      if (occupe) { if (++essais < 40) setTimeout(annoncerReponse, 3000); return; }
      essais = 0; ouvrirReponses();
    };
    chargerReponses = async () => {
      const l = await SERVEUR.mesReponses();
      ecrire('bolidex-reponses', l); majBoutonRep(); annoncerReponse();
    };
    majBoutonRep();
    $('rep-ouvrir').addEventListener('click', ouvrirReponses);
    const fermerRep = () => { $('rep-f').hidden = true; };
    $('rep-retour').addEventListener('click', fermerRep);
    $('rep-f').addEventListener('click', e => { if (e.target === e.currentTarget) fermerRep(); });
    addEventListener('keydown', e => { if (e.key === 'Escape' && !$('rep-f').hidden) fermerRep(); });
    $('avis-f').addEventListener('click', e => { if (e.target === e.currentTarget) fermerAvis(); });
    addEventListener('keydown', e => { if (e.key === 'Escape' && !$('avis-f').hidden) fermerAvis(); });
  }

  // ----- Parrainage (Isaac, Claude IA, 29/12/2026) -----
  // Mon code (toujours le même), un bouton pour le partager, mes filleuls, et pendant les 7 jours qui suivent la
  // création du compte, un champ pour entrer le code d'un ami. Le serveur vérifie tout et donne les paquets.
  if (COMPTES) {
    $('parr-bloc').hidden = false;
    const msg = (t, err = false) => { $('parr-msg').textContent = t; $('parr-msg').className = 'avis-msg' + (err ? ' err' : ''); };
    const dessine = m => {
      if (!m) return;
      $('parr-code').textContent = m.code; $('parr-partager').disabled = false;
      const f = m.filleuls || [];
      $('parr-l').innerHTML = (m.mon_parrain ? `<p class="parr-p">Ton parrain : <b>${esc(m.mon_parrain)}</b></p>` : '')
        + (f.length ? `<p class="parr-p">Amis parrainés (${f.length}) :</p><ul class="parr-f">${f.map(x => `<li><b>${esc(x.pseudo)}</b> · ${x.recompense
          ? 'paquet reçu' : `${x.paquets} paquet${x.paquets > 1 ? 's' : ''} ouvert${x.paquets > 1 ? 's' : ''} sur 5`}</li>`).join('')}</ul>`
          + (m.recompenses >= 5 ? '<p class="parr-p">Tu as reçu tes 5 paquets de parrainage, le maximum. Merci d\'avoir fait connaître le Bolidex !</p>' : '') : '');
      const jusqu = m.saisie_jusqu && new Date(m.saisie_jusqu);
      // Le bouton « J'ai un code » disparaît dès qu'on a un parrain, ou 7 jours après la création du compte.
      $('parr-avoir').hidden = !jusqu; if (!jusqu) { $('parr-saisie').hidden = true; $('parr-avoir').setAttribute('aria-expanded', 'false'); }
      if (jusqu) $('parr-saisie-p').textContent = `Tu as jusqu'au ${jusqu.toLocaleDateString('fr-FR', {day: 'numeric', month: 'long'})} pour entrer le code d'un ami.`;
    };
    chargerParrainage = async () => {
      if (!SERVEUR.connecte || !lire('bolidex-pseudo', '')) return;
      const m = await SERVEUR.monParrainage(); ecrire('bolidex-parrainage', m); dessine(m);
    };
    dessine(lire('bolidex-parrainage', null));
    // Compact (Isaac) : le code et la saisie ne s'ouvrent qu'à la demande, un seul à la fois.
    const basculer = (b, bloc, autre, autreB) => {
      const ouvre = $(bloc).hidden; $(bloc).hidden = !ouvre; $(b).setAttribute('aria-expanded', String(ouvre));
      if (ouvre) { $(autre).hidden = true; $(autreB).setAttribute('aria-expanded', 'false'); } msg('');
      if (ouvre && bloc === 'parr-saisie') $('parr-entree').focus();
    };
    $('parr-voir').addEventListener('click', () => basculer('parr-voir', 'parr-det', 'parr-saisie', 'parr-avoir'));
    $('parr-avoir').addEventListener('click', () => basculer('parr-avoir', 'parr-saisie', 'parr-det', 'parr-voir'));
    $('parr-partager').addEventListener('click', async () => {
      const code = $('parr-code').textContent, url = location.origin + location.pathname;
      const texte = `Viens jouer au Bolidex, le jeu de cartes automobile à collectionner ! Crée ton compte avec mon code de parrainage ${code} : tu recevras un paquet légendaire.`;
      try {
        if (navigator.share) { await navigator.share({title: 'Bolidex', text: texte, url}); return; }
        await navigator.clipboard.writeText(texte + ' ' + url); msg('Message copié : colle-le où tu veux pour l\'envoyer à tes amis.');
      } catch (e) { if (e && e.name !== 'AbortError') msg('Ton code : ' + code); }
    });
    $('parr-saisie').addEventListener('submit', async e => {
      e.preventDefault();
      const b = $('parr-saisie').querySelector('button'); b.disabled = true; msg('');
      try {
        const qui = await SERVEUR.utiliserCode($('parr-entree').value);
        $('parr-entree').value = ''; msg(`C'est fait : ${qui} est ton parrain. Ton paquet légendaire arrive !`);
        await chargerParrainage().catch(() => {}); synchroniser();
      } catch (err) { msg(err.message, true); }
      b.disabled = false;
    });
  }

  // ----- Nouvelles cartes publiées (Isaac, Claude IA, 29/12/2026) -----
  // Le jeu retient les cartes publiées qu'il a déjà montrées. Quand de nouvelles cartes sont publiées, une fenêtre
  // s'ouvre toute seule dès que le joueur est sur le jeu (pas pendant la connexion, l'écran d'ouverture, l'ouverture
  // d'un paquet ou une autre fenêtre) : combien de nouvelles cartes, par pays puis par marque. Les cartes secrètes
  // ne sont jamais comptées (elles restent cachées). Au tout premier lancement, rien n'est annoncé.
  {
    const publiees = () => CARS.filter(c => c.validee && c.rar !== 'secret');
    const deja = lire('bolidex-publiees-vues', null);
    let nouvelles = [];
    if (deja === null) ecrire('bolidex-publiees-vues', publiees().map(c => c.id));
    else { const vu = new Set(deja); nouvelles = publiees().filter(c => !vu.has(c.id)); }
    const remplir = l => {
      const pays = {};
      l.forEach(c => { const p = c.pays || 'Autres'; (pays[p] = pays[p] || {})[c.marque] = (pays[p][c.marque] || 0) + 1; });
      const nb = n => n + (n > 1 ? ' nouvelles cartes' : ' nouvelle carte');
      $('nouv-titre').textContent = l.length > 1 ? l.length + ' nouvelles cartes publiées !' : '1 nouvelle carte publiée !';
      $('nouv-l').innerHTML = Object.entries(pays).sort((x, y) => x[0].localeCompare(y[0], 'fr')).map(([p, m]) => {
        const total = Object.values(m).reduce((a, b) => a + b, 0);
        return `<article class="rep nouv"><p class="nouv-p"><b>${esc(p)}</b> · ${nb(total)}</p><p class="nouv-m">${Object.entries(m).sort((x, y) => y[1] - x[1] || x[0].localeCompare(y[0], 'fr')).map(([q, n]) => `${esc(q)} <span>${n}</span>`).join(' · ')}</p></article>`;
      }).join('');
    };
    const ouvrir = l => { remplir(l); $('nouv-f').hidden = false; $('nouv-ok').focus(); ecrire('bolidex-publiees-vues', publiees().map(c => c.id)); };
    let essais = 0;
    annoncerNouvelles = (test = false) => {
      // Mode test : on fait comme si 6 cartes publiées venaient d'arriver (rien n'est changé).
      const l = test ? publiees().sort(() => Math.random() - .5).slice(0, 6) : nouvelles;
      if (!l.length || !$('nouv-f').hidden) return;
      const occupe = !test && (($('connexion') && !$('connexion').hidden) || document.getElementById('demarrage') || !$('ouv')?.hidden
        || !$('modale')?.hidden || ($('avis-f') && !$('avis-f').hidden) || ($('rep-f') && !$('rep-f').hidden));
      if (occupe) { if (++essais < 40) setTimeout(annoncerNouvelles, 3000); return; }
      essais = 0; if (!test) nouvelles = []; ouvrir(l);
    };
    const fermerNouv = () => { $('nouv-f').hidden = true; };
    // Bouton OK ; on peut aussi fermer en touchant à côté de la fenêtre, ou avec Échap (Isaac).
    $('nouv-ok').addEventListener('click', fermerNouv);
    $('nouv-f').addEventListener('click', e => { if (e.target === e.currentTarget) fermerNouv(); });
    addEventListener('keydown', e => { if (e.key === 'Escape' && !$('nouv-f').hidden) fermerNouv(); });
    setTimeout(annoncerNouvelles, 1500);
  }

  // ----- Paramètres : actions graves verrouillées (interrupteur Verrou On/Off) + confirmation -----
  // Le verrou se referme tout seul après l'action, et quand on quitte la page. (Isaac, Claude IA)
  const VERROUS = {'ouvre-reinit': 'reinit', 'ouvre-suppr': 'suppr-compte'};
  const reverrouiller = () => Object.entries(VERROUS).forEach(([v, b]) => { $(v).checked = false; $(b).disabled = true; });
  Object.entries(VERROUS).forEach(([v, b]) => $(v).addEventListener('change', e => { $(b).disabled = !e.target.checked; }));
  document.querySelector('.nav-bas').addEventListener('click', reverrouiller);
  // 3 cartes par ligne (réglage du joueur, Isaac, Claude IA)
  const grille3 = v => document.body.classList.toggle('grille-3', v);
  $('grille3').checked = !!lire('bolidex-grille3', false); grille3($('grille3').checked);
  $('grille3').addEventListener('change', e => { ecrire('bolidex-grille3', e.target.checked); grille3(e.target.checked); });
  // Fenêtre de confirmation, partagée par « Réinitialiser » et « Supprimer mon compte ».
  let siOui = null;
  const confirmer = (html, action, titre = 'Attention', oui = 'Oui, je suis sûr') => {
    $('mod-t').textContent = titre; $('mod-p').innerHTML = html; $('mod-oui').textContent = oui;
    $('mod-oui').classList.toggle('danger', !!action); $('mod-non').hidden = !action; $('modale').classList.toggle('info', !action);
    siOui = action; $('modale').hidden = false;
  };
  // Simple message, avec un seul bouton.
  function annoncer(texte) { confirmer(esc(texte), null, 'Bolidex', 'D\'accord'); }
  // ----- Installer Bolidex sur le téléphone (idée d'Isaac) -----
  // Beaucoup de joueurs ne savent pas qu'une appli web s'installe sur l'écran d'accueil : elle s'ouvre alors
  // en plein écran, comme une vraie appli, même sans internet. Quand le navigateur sait installer tout seul
  // (Chrome, Edge, Brave, Samsung Internet sur Android), un bouton suffit ; ailleurs (iPhone, Firefox), on
  // explique les deux ou trois gestes. Rien ne s'affiche si l'appli est déjà installée. (Claude, IA)
  const installee = () => matchMedia('(display-mode: standalone)').matches || matchMedia('(display-mode: fullscreen)').matches || navigator.standalone === true;
  const UA = navigator.userAgent;
  const IOS = /iPhone|iPad|iPod/.test(UA) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
  const ANDROID = /Android/.test(UA);
  // Chrome, Brave, Edge, Samsung Internet… savent installer eux-mêmes : ils ne proposent l'installation (événement
  // « beforeinstallprompt ») que si l'appli n'est PAS déjà installée. Chez eux, pas d'invitation = rien à proposer.
  // Firefox et l'iPhone ne disent jamais si l'appli est installée : on montre le bandeau (3 fois au plus).
  const CHROMIUM = /Chrome\/|CriOS|EdgA|SamsungBrowser/.test(UA) && !/Firefox|FxiOS/.test(UA) && !IOS;
  let dejaInstallee = false;
  if (navigator.getInstalledRelatedApps) navigator.getInstalledRelatedApps().then(l => { if (l.length) { dejaInstallee = true; majInstaller(); } }).catch(() => {});
  let invite = null; // proposé par le navigateur quand il sait installer lui-même
  addEventListener('beforeinstallprompt', e => { e.preventDefault(); invite = e; majInstaller(); });
  addEventListener('appinstalled', () => { invite = null; majInstaller(); });
  const GESTES = () => IOS
    ? '<ol class="inst-l"><li>Touche le bouton <strong>Partager</strong> <span class="inst-i">(un carré avec une flèche vers le haut ; selon ton iPhone, il est en bas de l\'écran ou dans le menu « ··· »)</span>.</li><li>Choisis <strong>« Sur l\'écran d\'accueil »</strong> (fais défiler la liste si tu ne le vois pas).</li><li>Touche <strong>« Ajouter »</strong>.</li></ol><p>Bolidex apparaît alors sur ton écran d\'accueil, comme une vraie appli.</p>'
    : '<ol class="inst-l"><li>Touche le menu du navigateur <strong>⋮</strong> <span class="inst-i">(les trois points, en haut ou en bas de l\'écran)</span>.</li><li>Choisis <strong>« Installer l\'application »</strong> ou <strong>« Ajouter à l\'écran d\'accueil »</strong>.</li><li>Confirme.</li></ol><p>Bolidex apparaît alors sur ton écran d\'accueil, comme une vraie appli.</p>';
  async function installer() {
    if (invite) {
      const e = invite; invite = null;
      try { await e.prompt(); await e.userChoice; } catch (err) {}
      majInstaller(); return;
    }
    confirmer(GESTES(), null, 'Installer Bolidex', 'J\'ai compris');
  }
  function majInstaller() {
    const possible = !installee() && !dejaInstallee && (invite || IOS || (ANDROID && !CHROMIUM));
    $('inst-b').hidden = !possible;
    // « Plus tard » (Isaac) : le bandeau revient le lendemain, 3 fois au plus ; après le 3e « Plus tard », plus
    // jamais : on peut jouer dans le navigateur. Le bouton « Installer Bolidex » reste dans Paramètres.
    const r = lire('bolidex-installer-refus', {fois: 0, quand: 0}), attente = r.fois ? 864e5 : 0;
    $('installer').hidden = !possible || !(IOS || ANDROID) || r.fois >= 3 || Date.now() - r.quand < attente;
  }
  document.body.insertAdjacentHTML('beforeend', `<div class="installer" id="installer" hidden role="dialog" aria-label="Installer Bolidex"><img src="images/icon-192.png" alt="" width="44" height="44"><p><b>Installe Bolidex</b> sur ton téléphone : il s'ouvre en plein écran, comme une vraie appli, même sans internet.</p><div class="inst-b"><button class="bouton or" id="inst-oui" type="button">Installer</button><button class="lien" id="inst-non" type="button">Plus tard</button></div></div>`);
  $('inst-oui').addEventListener('click', () => { $('installer').hidden = true; installer(); });
  $('inst-non').addEventListener('click', () => { const r = lire('bolidex-installer-refus', {fois: 0, quand: 0}); ecrire('bolidex-installer-refus', {fois: r.fois + 1, quand: Date.now()}); majInstaller(); });
  $('inst-btn').addEventListener('click', installer);
  // Le bandeau attend un peu : pas pendant la connexion ou l'ouverture d'un paquet.
  setTimeout(function attendre() { if (document.body.classList.contains('fige')) return setTimeout(attendre, 5000); majInstaller(); }, 4000);
  majInstaller();
  $('mod-non').addEventListener('click', () => { $('modale').hidden = true; siOui = null; });
  $('mod-oui').addEventListener('click', () => { $('modale').hidden = true; const a = siOui; siOui = null; if (a) a(); });
  // Vide la collection du téléphone (le compte, s'il y en a un, est vidé à part).
  const viderTelephone = () => {
    COLL.clear(); saveColl(); favs.clear(); saveFavs(); ecrire('bolidex-exclues', []);
    stock = {n: PAQUET.offerts, prochain: null}; saveStock();
    majGal(); majBrands(); majCats(); brand = ''; render();
  };
  $('reinit').addEventListener('click', () => confirmer(
    `Tu es sûr de vouloir réinitialiser le Bolidex ? Tu vas perdre <b>toutes tes cartes</b> (${COLL.size}), tes favoris et tes paquets en réserve. C'est définitif.`,
    () => {
      viderTelephone();
      // Avec un compte : la collection est vidée aussi sur le serveur, tout de suite ou au retour du réseau.
      // Les paquets ouverts avant la réinitialisation sont d'abord rendus au serveur, puis le compte est vidé.
      if (COMPTES) { ecrire('bolidex-reinit-avant', lire('bolidex-rendus', []).length); ecrire('bolidex-reinit-attente', true); synchroniser(); }
      reverrouiller(); aller('paquets');
    }));

  // ----- Compte joueur et dés du serveur (étapes 1 et 2 du plan « Amis et échanges ») -----
  // On joue hors ligne avec 40 dés d'avance. Au retour du réseau, les paquets ouverts sont rendus au serveur,
  // qui refait chaque tirage avec le même dé : la collection du compte fait foi. (Claude, IA, 27/12/2026)
  let syncEnCours = false, syncEncore = false, empreinte = null;
  // Rend une liste de paquets au serveur et les retire de la liste d'attente. Renvoie la réponse du serveur.
  async function rendre(paquets) {
    empreinte = empreinte || await TIRAGE.empreinte(CARS);
    const r = await SERVEUR.des({paquets, empreinte, maintenant: Date.now()});
    const faits = new Set(paquets.map(p => p.numero));
    ecrire('bolidex-rendus', lire('bolidex-rendus', []).filter(p => !faits.has(p.numero)));
    return r;
  }
  // Photos des prochains paquets, téléchargées en arrière-plan tant qu'il y a du réseau, pour les voir même
  // hors ligne. Les dés étant connus d'avance, on refait les tirages à venir (tous les choix proposés,
  // en suivant le premier) ; si le joueur choisit autrement, il peut manquer quelques photos : la
  // silhouette les remplace jusqu'au retour du réseau. (Isaac, Claude IA, 27/12/2026)
  let prechargement = false;
  async function prechargerPhotos() {
    if (prechargement || !('caches' in self)) return;
    prechargement = true;
    try {
      const coll = POSS(), urls = new Set();
      let premier = premierDuJour();
      for (const d of lire('bolidex-des', [])) {
        const o = TIRAGE.offre(CARS, coll, d.valeur, premier);
        // La photo, et les logos de la marque (logo, logo écrit, initiales) dessinés sur la carte.
        o.choix.forEach(ch => TIRAGE.paquet(CARS, coll, d.valeur, ch).forEach(c =>
          [c.image, c.logo, c.logo_texte, c.logo_initiales].forEach(u => { if (u) urls.add(u); })));
        TIRAGE.paquet(CARS, coll, d.valeur, o.choix[0]).forEach(c => coll.add(c.id));
        if (o.type === 'marques') premier = false;
      }
      const cache = await caches.open('bolidex-photos');
      for (const u of urls) {
        if (!navigator.onLine) break;
        const adresse = new URL(u, location.href).href;
        if (await cache.match(adresse)) continue;
        try { const rep = await fetch(adresse); if (rep.ok && !(await cache.match(adresse))) await cache.put(adresse, rep); }
        catch (e) { if (!adresse.startsWith(PHOTOS_SITE)) break; } // site des photos en panne : on continue avec le reste
      }
    } catch (e) {} finally { prechargement = false; }
  }
  async function synchroniser() {
    if (!COMPTES || !SERVEUR.connecte) return;
    if (syncEnCours) { syncEncore = true; return; }
    syncEnCours = true;
    try {
      let refus = 0;
      if (lire('bolidex-reinit-attente', false)) {
        const avant = lire('bolidex-rendus', []).slice(0, lire('bolidex-reinit-avant', 0));
        if (avant.length) refus += (await rendre(avant)).paquets.filter(p => p.statut === 'refuse').length;
        await SERVEUR.reinitialiser(); ecrire('bolidex-reinit-attente', false); ecrire('bolidex-reinit-avant', 0);
      }
      const r = await rendre(lire('bolidex-rendus', []));
      refus += r.paquets.filter(p => p.statut === 'refuse').length;
      // Paquets ouverts pendant l'échange avec le serveur : leurs dés et leurs cartes restent en attente.
      const enAttente = lire('bolidex-rendus', []), pris = new Set(enAttente.map(p => p.numero));
      ecrire('bolidex-des', r.des.filter(d => !pris.has(d.numero)).sort((a, b) => a.numero - b.numero));
      ecrire('bolidex-exclues', r.exclues || []);
      // Paquets offerts (parrainage) pas encore ouverts.
      const ouverts = new Set(enAttente.filter(p => p.cadeau).map(p => p.cadeau));
      ecrire('bolidex-cadeaux', (r.cadeaux || []).filter(k => !ouverts.has(k.id)));
      const ids = new Set(CARS.map(c => c.id));
      const coll = new Set([...r.cartes, ...enAttente.flatMap(p => p.cartes)].filter(id => ids.has(id)));
      if (coll.size !== COLL.size || [...coll].some(id => !COLL.has(id))) {
        COLL.clear(); coll.forEach(id => COLL.add(id)); saveColl(); majGal(); majBrands(); majCats(); render();
      }
      // La réserve et le paquet du jour suivent le serveur.
      stock = {n: Math.max(0, r.reserve.n - enAttente.filter(p => !p.cadeau).length), prochain: r.reserve.prochain ? Date.parse(r.reserve.prochain) : null};
      saveStock(); majStock();
      if (r.jour_choix === jour()) choixFait();
      prechargerPhotos(); chargerAmis().catch(() => {}); chargerEchanges().catch(() => {}); chargerReponses().catch(() => {}); ouvrirCadeau();
      if (page === 'param') chargerParrainage().catch(() => {});
      if (refus) annoncer(`${refus} paquet${refus > 1 ? 's n\'ont' : ' n\'a'} pas pu être vérifié${refus > 1 ? 's' : ''} par le serveur : ${refus > 1 ? 'leurs' : 'ses'} cartes ont été retirées.`);
      ecrire('bolidex-sync', Date.now());
    } catch (e) {
      if (e.code === 'autre_appareil' || e.code === 'non_connecte') chasse(e.code);
      // Pas de réseau, réponse perdue, ou version du jeu pas encore connue du serveur : les paquets restent
      // en attente, on réessaiera au prochain paquet, au retour du réseau ou au prochain lancement.
    } finally {
      syncEnCours = false; majCompte();
      if (syncEncore) { syncEncore = false; synchroniser(); }
    }
  }
  function majCompte() {
    if (!COMPTES) return;
    $('compte-haut').hidden = $('compte-suppr').hidden = $('donnees-bloc').hidden = false;
    const pseudo = lire('bolidex-pseudo', '');
    $('compte-info').innerHTML = SERVEUR.connecte ? `Connecté en tant que <b>${esc(pseudo)}</b> (${esc(SERVEUR.email || '')}).` : 'Pas connecté.';
    const t = lire('bolidex-sync', 0);
    $('compte-sync').textContent = !t ? 'Collection pas encore enregistrée en ligne.'
      : `Collection enregistrée en ligne le ${new Date(t).toLocaleString('fr-FR', {dateStyle: 'short', timeStyle: 'short'})}.`;
  }
  // ----- Amis (étape 3) : chercher un joueur par son pseudo, demandes, collection d'un ami -----
  // 200 amis au plus (limite du serveur, jamais affichée). Les cartes secrètes d'un ami ne se voient que si on en a trouvé une soi-même
  // (décisions d'Isaac). (Claude, IA, 27/12/2026)
  let amis = [], echanges = [];
  const ligneAmi = (a, boutons) => `<div class="ami" data-id="${esc(a.id)}"><span class="ami-p">${esc(a.pseudo)}</span>${a.cartes != null ? `<span class="ami-k">${a.cartes} carte${a.cartes > 1 ? 's' : ''}</span>` : ''}<span class="ami-b">${boutons}</span></div>`;
  const bAmi = (act, txt, cls = '') => `<button class="ami-act ${cls}" data-act="${act}" type="button">${txt}</button>`;
  function majPastilleAmis() {
    const n = amis.filter(a => a.lien === 'recue').length + echanges.filter(e => e.a_moi || !e.vu).length;
    $('pastille-amis').hidden = !n; $('pastille-amis').textContent = n;
  }
  async function chargerAmis() {
    if (!COMPTES || !SERVEUR.connecte) return;
    try { amis = await SERVEUR.mesAmis() || []; majPastilleAmis(); } catch (e) { if (e.code === 'autre_appareil' || e.code === 'non_connecte') chasse(e.code); throw e; }
  }
  async function dessineAmis() {
    $('ami-err').textContent = '';
    try { await Promise.all([chargerAmis(), chargerEchanges()]); } catch (e) { $('ami-err').textContent = e.message; }
    dessineEchanges();
    const de = l => amis.filter(a => a.lien === l);
    const ok = de('ami');
    $('ami-n').textContent = `(${ok.length})`;
    $('ami-liste').innerHTML = ok.length ? ok.map(a => ligneAmi(a, bAmi('voir', 'Voir', 'or'))).join('')
      : '<p class="ami-vide">Pas encore d\'ami. Cherche un joueur par son pseudo pour lui envoyer une demande.</p>';
    $('ami-recues-b').hidden = !de('recue').length;
    $('ami-recues').innerHTML = de('recue').map(a => ligneAmi(a, bAmi('accepter', 'Accepter', 'or') + bAmi('refuser', 'Refuser', 'discret'))).join('');
    $('ami-env-b').hidden = !de('envoyee').length;
    $('ami-env').innerHTML = de('envoyee').map(a => ligneAmi(a, bAmi('annuler', 'Annuler', 'discret'))).join('');
  }
  async function cherche() {
    const q = $('ami-q').value.trim();
    $('ami-err').textContent = '';
    if (q.length < 2) { $('ami-res').innerHTML = '<p class="ami-vide">Tape au moins 2 lettres du pseudo.</p>'; return; }
    try {
      const l = await SERVEUR.chercherJoueurs(q) || [];
      $('ami-res').innerHTML = l.length ? l.map(a => ligneAmi(a, a.lien === 'ami' ? '<span class="ami-etat">Ami</span>'
        : a.lien === 'envoyee' ? '<span class="ami-etat">Demande envoyée</span>'
        : a.lien === 'recue' ? bAmi('accepter', 'Accepter', 'or') : bAmi('demander', 'Demander en ami', 'or'))).join('')
        : '<p class="ami-vide">Aucun joueur ne porte ce pseudo.</p>';
    } catch (e) { $('ami-err').textContent = e.message; }
  }
  async function voirAmi(id) {
    const a = amis.find(x => x.id === id); if (!a) return;
    $('ami-err').textContent = '';
    try {
      AMI = {id, pseudo: a.pseudo, cartes: new Set(await SERVEUR.collectionAmi(id)), manque: false};
    } catch (e) { $('ami-err').textContent = e.message; return; }
    $('ami-manque').checked = false; brand = '';
    majGal(); majBrands(); majCats(); majAmiBandeau(); aller('ami'); render(); majBarreEch();
  }
  function majAmiBandeau() {
    if (!AMI) return;
    const secretOk = CARS.some(c => c.rar === 'secret' && COLL.has(c.id));
    const siennes = CARS.filter(c => c.validee && AMI.cartes.has(c.id) && (c.rar !== 'secret' || secretOk));
    const manque = siennes.filter(c => !COLL.has(c.id)).length;
    $('ami-t').textContent = AMI.pseudo;
    $('ami-c').innerHTML = `<b>${siennes.length}</b> carte${siennes.length > 1 ? 's' : ''} · <b>${manque}</b> qui me manque${manque > 1 ? 'nt' : ''}`;
  }
  if (COMPTES) {
    $('nav-amis').hidden = false; document.querySelector('.nav-bas').classList.add('quatre');
    $('ami-f').addEventListener('submit', e => { e.preventDefault(); cherche(); });
    $('ami-retour').addEventListener('click', () => aller('amis'));
    // Retirer un ami : une petite icône discrète dans sa collection, avec confirmation (on ne veut pas
    // donner envie de retirer ses amis, mais il faut pouvoir le faire). (Isaac, Claude IA)
    $('ami-retirer').addEventListener('click', () => {
      if (!AMI) return;
      const {id, pseudo} = AMI;
      confirmer(`Tu es sûr de vouloir retirer <b>${esc(pseudo)}</b> de tes amis ? Vous ne verrez plus vos collections.`, async () => {
        try { await SERVEUR.retirerAmi(id); aller('amis'); }
        catch (err) { aller('amis'); $('ami-err').textContent = err.message; }
      }, 'Retirer un ami', 'Retirer');
    });
    $('ami-manque').addEventListener('change', e => { if (!AMI) return; AMI.manque = e.target.checked; majGal(); majBrands(); majCats(); render(); });
    $('p-amis').addEventListener('click', async e => {
      const b = e.target.closest('.ami-act'), l = b && b.closest('.ami'); if (!l) return; // (les boutons des échanges ont leur propre gestion)
      const id = l.dataset.id, act = b.dataset.act;
      if (act === 'voir') return voirAmi(id);
      b.disabled = true; $('ami-err').textContent = '';
      try {
        if (act === 'demander') await SERVEUR.demanderAmi(id);
        if (act === 'accepter') await SERVEUR.repondreAmi(id, true);
        if (act === 'refuser') await SERVEUR.repondreAmi(id, false);
        if (act === 'annuler') await SERVEUR.retirerAmi(id);
      } catch (err) { $('ami-err').textContent = err.message; }
      await dessineAmis(); if ($('ami-q').value.trim().length >= 2) cherche();
    });
  }
  // ----- Échanges (étape 4) : proposer, accepter, refuser, modifier, annuler (plan « Amis et échanges ») -----
  // Une proposition = ce que je donne + ce que je demande, 15 cartes au plus de chaque côté, jamais de doublon,
  // pas de carte secrète. Tout se vérifie sur le serveur ; ici on prépare et on affiche. (Claude, IA, 27/12/2026)
  const ECH_MAX = 15;
  const carteDe = id => CARS.find(c => c.id === id);
  const cartesDe = ids => (ids || []).map(carteDe).filter(Boolean);
  async function chargerEchanges() {
    if (!COMPTES || !SERVEUR.connecte) return;
    try { echanges = await SERVEUR.mesEchanges(); majPastilleAmis(); }
    catch (e) { if (e.code === 'autre_appareil' || e.code === 'non_connecte') chasse(e.code); throw e; }
  }
  // Avant tout ce qui change ma collection ou mes cartes attendues : le serveur doit d'abord avoir vérifié
  // mes paquets ouverts hors ligne (il refait leurs tirages avec la liste qu'avait le téléphone).
  async function pretPourEchange() {
    for (let i = 0; i < 40 && syncEnCours; i++) await new Promise(r => setTimeout(r, 250));
    await synchroniser();
    if (lire('bolidex-rendus', []).length || lire('bolidex-reinit-attente', false)) throw new SERVEUR.Erreur(navigator.onLine ? 'paquets_en_attente' : 'reseau');
  }
  const miniCarte = (c, act = 'voir') => `<button class="ech-mini" type="button" data-id="${esc(c.id)}" data-act="${act}" style="--r:${RAR[c.rar].chip}"><span class="ech-ph">${c.image ? `<img src="${esc(c.image)}" alt="" loading="lazy">` : ''}</span><span class="ech-nm">${esc(c.nom)}</span>${act === 'retirer' ? '<i aria-hidden="true">×</i>' : ''}</button>`;
  const rangee = (titre, cs) => `<div class="ech-r"><p class="ech-rt">${titre}</p><div class="ech-chips">${cs.length ? cs.map(c => miniCarte(c)).join('') : '<span class="ech-rien">Rien</span>'}</div></div>`;
  const jours = t => { const j = Math.ceil((Date.parse(t) - Date.now()) / 864e5); return j <= 1 ? 'expire demain' : `expire dans ${j} jours`; };
  const ETATS = {
    acceptee: 'Échange fait', refusee: 'Refusé', expiree: 'Expiré : 7 jours sans réponse',
    impossible: 'Impossible : une carte n\'était plus disponible',
    annulee: {annulee: 'Annulé', ami_retire: 'Annulé : vous n\'êtes plus amis', reinit: 'Annulé : collection réinitialisée'}
  };
  const etat = e => e.statut === 'annulee' ? ETATS.annulee[e.motif] || 'Annulé' : ETATS[e.statut] || e.statut;
  function ligneEchange(e) {
    const attente = e.statut === 'attente';
    const tete = attente ? (e.a_moi ? `<b>${esc(e.pseudo)}</b> te propose un échange` : `En attente de <b>${esc(e.pseudo)}</b>`)
      : `Avec <b>${esc(e.pseudo)}</b> · <span class="ech-etat ${e.statut}">${etat(e)}</span>`;
    const boutons = !attente ? '' : e.a_moi
      ? bAmi('accepter', 'Accepter', 'or') + bAmi('modifier', 'Modifier') + bAmi('refuser', 'Refuser', 'discret')
      : bAmi('annuler', 'Annuler la proposition', 'discret');
    return `<div class="ech${attente && e.a_moi ? ' a-moi' : ''}${!e.vu ? ' nouveau' : ''}" data-e="${e.id}"><p class="ech-tete">${tete}${attente ? ` <span class="ech-exp">· ${jours(e.expire_le)}</span>` : ''}</p>
${rangee(attente ? 'Tu reçois' : e.statut === 'acceptee' ? 'Tu as reçu' : 'Tu aurais reçu', cartesDe(e.je_recois))}${rangee(attente ? 'Tu donnes' : e.statut === 'acceptee' ? 'Tu as donné' : 'Tu aurais donné', cartesDe(e.je_donne))}
${boutons ? `<div class="ech-b">${boutons}</div>` : ''}</div>`;
  }
  function dessineEchanges() {
    const aMoi = echanges.filter(e => e.a_moi), envoyes = echanges.filter(e => e.statut === 'attente' && !e.a_moi);
    const finis = echanges.filter(e => e.statut !== 'attente').slice(0, 10);
    $('ech-b').hidden = !echanges.length;
    const bloc = (t, l) => l.length ? `<p class="ech-st">${t}</p>${l.map(ligneEchange).join('')}` : '';
    $('ech-liste').innerHTML = bloc('À toi de répondre', aMoi) + bloc('Tes propositions', envoyes) + bloc('Terminés', finis);
    // Un échange fait pendant mon absence : les cartes reçues arrivent avec l'animation d'ouverture.
    const recu = echanges.find(e => e.statut === 'acceptee' && !e.vu && e.je_recois.length);
    const vus = echanges.filter(e => !e.vu && e !== recu && !(recu && e.id === recu.id)).map(e => e.id);
    if (recu && page === 'amis' && recevoir(cartesDe(recu.je_recois), recu.pseudo)) vus.push(recu.id);
    if (vus.length) SERVEUR.vuEchanges(vus).then(() => { vus.forEach(id => { const e = echanges.find(x => x.id === id); if (e) e.vu = true; }); majPastilleAmis(); }).catch(() => {});
  }
  $('ech-liste') && $('ech-liste').addEventListener('click', async ev => {
    const m = ev.target.closest('.ech-mini');
    if (m) { const l = [...m.parentElement.querySelectorAll('.ech-mini')].map(b => carteDe(b.dataset.id)).filter(Boolean); return voirCartes(l, l.findIndex(c => c.id === m.dataset.id)); }
    const b = ev.target.closest('.ami-act'); if (!b) return;
    const e = echanges.find(x => String(x.id) === b.closest('.ech').dataset.e); if (!e) return;
    const act = b.dataset.act;
    if (act === 'modifier') return composer({ami: e.ami, pseudo: e.pseudo, id: e.id, version: e.version, donne: e.je_donne, demande: e.je_recois});
    const faire = async () => {
      b.disabled = true; $('ami-err').textContent = '';
      try {
        if (act === 'annuler') await SERVEUR.annulerEchange(e.id);
        if (act === 'refuser') await SERVEUR.repondreEchange(e.id, e.version, false);
        if (act === 'accepter') {
          await pretPourEchange();
          const st = await SERVEUR.repondreEchange(e.id, e.version, true);
          if (st === 'acceptee') {
            // Comme le serveur : je perds ce que je donne, je gagne ce que je reçois.
            e.je_donne.forEach(id => { COLL.delete(id); favs.delete(id); }); e.je_recois.forEach(id => COLL.add(id));
            saveColl(); saveFavs(); majGal(); majBrands(); majCats(); render();
            recevoir(cartesDe(e.je_recois), e.pseudo);
            synchroniser();
          } else if (st === 'impossible') annoncer('Échange impossible : une des cartes n\'est plus disponible (déjà échangée, ou obtenue entre-temps). Tu peux faire une nouvelle proposition.');
        }
      } catch (err) { $('ami-err').textContent = err.message; }
      await dessineAmis();
    };
    if (act === 'accepter') {
      const r = cartesDe(e.je_recois).length, d = cartesDe(e.je_donne).length;
      confirmer(`Tu reçois <b>${r} carte${r > 1 ? 's' : ''}</b> et tu donnes <b>${d} carte${d > 1 ? 's' : ''}</b> à <b>${esc(e.pseudo)}</b>. ${d ? 'Les cartes données quittent ta collection.' : ''}`, faire, 'Accepter l\'échange', 'Accepter');
    } else faire();
  });

  // La page « Proposer un échange » : je choisis ce que je demande (ses cartes qui me manquent) et ce que
  // je donne (mes cartes qui lui manquent). Les cartes secrètes n'y sont pas.
  async function composer({ami, pseudo, id = null, version = null, donne = [], demande = [], cartes = null, retour = 'amis'}) {
    $('ami-err').textContent = '';
    if (!cartes) {
      try { cartes = new Set(await SERVEUR.collectionAmi(ami)); } catch (e) { $('ami-err').textContent = e.message; return; }
    }
    if (!id && ECH && !ECH.id && ECH.ami === ami) { donne = [...ECH.donne]; demande = [...ECH.demande]; } // le brouillon en cours
    ECH = {ami, pseudo, id, version, cartes, donne: new Set(donne), demande: new Set(demande), onglet: id || demande.length ? 'donne' : 'demande',
      cle: nouvelleCle(), retour};
    $('ech-t').textContent = (id ? 'Modifier · ' : 'Échange · ') + pseudo;
    $('ech-envoyer').textContent = id ? 'Renvoyer ma version' : 'Envoyer la proposition';
    $('ech-q').value = ''; $('ech-err').textContent = '';
    aller('echange'); dessineComposer();
  }
  const echanger = c => c.validee && c.rar !== 'secret';
  function nouvelleCle() { return crypto.randomUUID ? crypto.randomUUID() : TIRAGE.nouveauDe().toString(16).padStart(8, '0') + '-0000-4000-8000-' + Date.now().toString(16).padStart(12, '0').slice(-12); }
  // Bandeau en bas de la collection de l'ami : l'échange en préparation, et le bouton pour le continuer.
  function majBarreEch() {
    const b = $('ech-barre'), ok = !!(ECH && !ECH.id && AMI && ECH.ami === AMI.id && (ECH.demande.size || ECH.donne.size));
    b.hidden = !ok; document.body.classList.toggle('avec-barre-ech', ok);
    if (ok) b.querySelector('p').innerHTML = `Échange en cours : tu demandes <b>${ECH.demande.size}</b> · tu donnes <b>${ECH.donne.size}</b>`;
  }
  const demandables = () => CARS.filter(c => echanger(c) && ECH.cartes.has(c.id) && !COLL.has(c.id));
  const donnables = () => CARS.filter(c => echanger(c) && COLL.has(c.id) && !ECH.cartes.has(c.id));
  const parMarque = (a, b) => a.marque.localeCompare(b.marque, 'fr') || ordreSerie(a).localeCompare(ordreSerie(b));
  const TRIS_ECH = {
    rar: (a, b) => RAR[b.rar].ord - RAR[a.rar].ord || parMarque(a, b),
    marque: parMarque,
    nom: (a, b) => a.nom.localeCompare(b.nom, 'fr') || parMarque(a, b),
    annee: (a, b) => (b.debut || 0) - (a.debut || 0) || parMarque(a, b)
  };
  function dessineComposer() {
    if (!ECH) return;
    const dem = cartesDe([...ECH.demande]), don = cartesDe([...ECH.donne]);
    $('ech-nd').textContent = `(${dem.length} / ${ECH_MAX})`; $('ech-ng').textContent = `(${don.length} / ${ECH_MAX})`;
    $('ech-dem').innerHTML = dem.length ? dem.map(c => miniCarte(c, 'retirer')).join('') : '<span class="ech-rien">Rien pour l\'instant</span>';
    $('ech-don').innerHTML = don.length ? don.map(c => miniCarte(c, 'retirer')).join('') : '<span class="ech-rien">Rien pour l\'instant</span>';
    $('ech-envoyer').disabled = !dem.length && !don.length;
    const lD = demandables(), lG = donnables();
    $('ech-o-dem').textContent = `Ses cartes qui me manquent (${lD.length})`; $('ech-o-don').textContent = `Mes cartes qui lui manquent (${lG.length})`;
    $('ech-o-dem').setAttribute('aria-selected', ECH.onglet === 'demande'); $('ech-o-don').setAttribute('aria-selected', ECH.onglet === 'donne');
    const q = $('ech-q').value.trim().toLowerCase();
    const sel = ECH.onglet === 'demande' ? ECH.demande : ECH.donne;
    const l = (ECH.onglet === 'demande' ? lD : lG).filter(c => !q || (c.marque + ' ' + c.nom).toLowerCase().includes(q)).sort(TRIS_ECH[$('ech-tri').value] || parMarque);
    $('ech-aide').textContent = (ECH.onglet === 'demande' ? lD : lG).length
      ? (ECH.onglet === 'demande' ? 'Touche les cartes que tu veux demander.' : 'Touche les cartes que tu veux donner.')
      : (ECH.onglet === 'demande' ? `${ECH.pseudo} n'a aucune carte qui te manque.` : `Tu n'as aucune carte qui manque à ${ECH.pseudo}.`);
    $('ech-g').innerHTML = l.map(c => `<div class="ech-t${sel.has(c.id) ? ' on' : ''}" data-id="${esc(c.id)}" style="--r:${RAR[c.rar].chip}"><button class="ech-tc" type="button" aria-pressed="${sel.has(c.id)}"><span class="ech-ph">${c.image ? `<img src="${esc(c.image)}" alt="" loading="lazy">` : ''}</span><span class="ech-mq">${esc(c.marque)}</span><span class="ech-nm">${esc(c.nom)}</span><b class="ech-ok" aria-hidden="true">✓</b></button><button class="ech-loupe" type="button" aria-label="Voir la carte">${'<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6" fill="none" stroke="currentColor" stroke-width="2"/><path d="M15 15l5 5" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>'}</button></div>`).join('');
  }
  if (COMPTES) {
    $('ami-echange').addEventListener('click', () => { if (AMI) composer({ami: AMI.id, pseudo: AMI.pseudo, cartes: AMI.cartes, retour: AMI.id}); });
    // Retour : le brouillon est gardé (on peut repartir chercher d'autres cartes chez l'ami).
    $('ech-retour').addEventListener('click', () => { const r = ECH && ECH.retour; if (ECH && ECH.id) ECH = null; if (r && r !== 'amis') voirAmi(r); else aller('amis'); });
    // Sur la carte en grand, chez l'ami : ajouter ou retirer la carte de l'échange en préparation.
    $('ech-add').addEventListener('click', () => {
      const c = list[cur]; if (!c || !demandable(c)) return;
      if (!ECH || ECH.id || ECH.ami !== AMI.id) ECH = {ami: AMI.id, pseudo: AMI.pseudo, id: null, version: null, cartes: AMI.cartes, donne: new Set(), demande: new Set(), onglet: 'donne', cle: nouvelleCle(), retour: AMI.id};
      if (ECH.demande.has(c.id)) ECH.demande.delete(c.id);
      else if (ECH.demande.size >= ECH_MAX) return annoncer(`${ECH_MAX} cartes au plus de chaque côté.`);
      else ECH.demande.add(c.id);
      majEchAdd(c); majBarreEch(); const k = cur; render(); show(k);
    });
    $('ech-barre').addEventListener('click', e => { if (e.target.closest('button') && AMI) composer({ami: AMI.id, pseudo: AMI.pseudo, cartes: AMI.cartes, retour: AMI.id}); });
    document.querySelector('.ech-onglets').addEventListener('click', e => { const b = e.target.closest('button'); if (b && ECH) { ECH.onglet = b.dataset.o; dessineComposer(); } });
    $('ech-q').addEventListener('input', dessineComposer); $('ech-tri').addEventListener('input', dessineComposer);
    $('ech-g').addEventListener('click', e => {
      const t = e.target.closest('.ech-t'); if (!t || !ECH) return;
      const l = [...$('ech-g').querySelectorAll('.ech-t')].map(x => carteDe(x.dataset.id));
      if (e.target.closest('.ech-loupe')) return voirCartes(l, l.findIndex(c => c.id === t.dataset.id));
      const sel = ECH.onglet === 'demande' ? ECH.demande : ECH.donne, id = t.dataset.id;
      $('ech-err').textContent = '';
      if (sel.has(id)) sel.delete(id);
      else if (sel.size >= ECH_MAX) { $('ech-err').textContent = `${ECH_MAX} cartes au plus de chaque côté.`; return; }
      else sel.add(id);
      dessineComposer();
    });
    document.querySelector('.ech-resume').addEventListener('click', e => {
      const m = e.target.closest('.ech-mini'); if (!m || !ECH) return;
      ECH.demande.delete(m.dataset.id); ECH.donne.delete(m.dataset.id); dessineComposer();
    });
    $('ech-envoyer').addEventListener('click', async () => {
      if (!ECH) return;
      const {ami, pseudo, id, version, cle} = ECH, donne = [...ECH.donne], demande = [...ECH.demande];
      $('ech-envoyer').disabled = true; $('ech-err').textContent = '';
      try {
        await pretPourEchange();
        if (id) await SERVEUR.modifierEchange(id, version, donne, demande);
        else await SERVEUR.proposerEchange(cle, ami, donne, demande);
        // Comme le serveur : les cartes que je demande ne peuvent plus sortir de mes paquets.
        ecrire('bolidex-exclues', [...new Set([...lire('bolidex-exclues', []), ...demande])]);
        ECH = null; aller('amis');
        annoncer(`Proposition envoyée à ${pseudo}. Tu verras sa réponse ici, dans l'onglet Amis.`);
      } catch (err) { $('ech-err').textContent = err.message; $('ech-envoyer').disabled = false; }
    });
  }
  // Oublie le compte sur cet appareil : la collection appartient au compte, elle quitte le téléphone.
  const oublier = () => {
    ['bolidex-pseudo', 'bolidex-sync', 'bolidex-serveur-cartes', 'bolidex-des', 'bolidex-rendus', 'bolidex-choix', 'bolidex-exclues', 'bolidex-reponses',
      'bolidex-cadeaux', 'bolidex-non-ech', 'bolidex-parrainage']
      .forEach(k => ecrire(k, k === 'bolidex-sync' ? 0 : null));
    ecrire('bolidex-reinit-attente', false); ecrire('bolidex-reinit-avant', 0); viderTelephone(); majCompte();
  };
  // Un seul appareil à la fois (décision d'Isaac, 27/12/2026) : si le compte a été ouvert ailleurs,
  // cet appareil est déconnecté et le dit au joueur. (Claude, IA)
  async function chasse(code) {
    SERVEUR.deconnecter(); oublier(); demanderConnexion();
    $('cx-err').textContent = code === 'autre_appareil'
      ? 'Ton compte a été ouvert sur un autre appareil : tu as été déconnecté ici. Reconnecte-toi pour reprendre la main.'
      : 'Ta connexion a expiré. Reconnecte-toi.';
  }
  // Écran de connexion. Étapes : 1 e-mail, 2 code, 3 pseudo (la première fois), 4 compte ouvert ailleurs,
  // 5 code de parrainage (facultatif, juste après le pseudo).
  const CHAMP = {1: 'cx-email', 2: 'cx-code', 3: 'cx-pseudo', 4: 'cx-ici', 5: 'cx-parr'};
  const etapeCx = n => { [1, 2, 3, 4, 5].forEach(i => { $('cx-' + i).hidden = i !== n; }); $('cx-err').textContent = ''; $(CHAMP[n]).focus(); };
  const occupe = (form, oui) => form.querySelectorAll('button,input').forEach(el => { el.disabled = oui; });
  function demanderConnexion() { $('connexion').hidden = false; document.body.classList.add('fige'); etapeCx(1); }
  // Après une connexion, on arrive sur la page Bolidex, et non sur la page d'où l'on s'était déconnecté
  // (Paramètres) (Isaac, Claude IA, 28/12/2026).
  const entrer = () => { $('connexion').hidden = true; document.body.classList.remove('fige'); aller('bolidex'); majCompte(); synchroniser(); };
  // Après le code : faut-il un pseudo ? le compte est-il ouvert ailleurs ? Puis cet appareil prend la main.
  async function apresCode() {
    const profil = await SERVEUR.monProfil();
    if (!(await accesOuvert(profil))) return;
    if (!profil) { etapeCx(3); return; }
    if (profil.autre_appareil) { $('cx-p').textContent = profil.pseudo; etapeCx(4); return; }
    await prendreLaMain(profil);
  }
  async function prendreLaMain(profil) {
    await SERVEUR.prendreLaMain();
    // Le compte fait foi : la collection du téléphone est remplacée par celle du compte.
    oublier();
    ecrire('bolidex-pseudo', profil.pseudo);
    entrer();
  }
  // Sortie du jeu (Isaac Coffe et Claude, 30/12/2026). Tant que le Bolidex n'est pas sorti, seuls les comptes
  // administrateurs entrent. La date de sortie est réglée sur le serveur (table reglages, migration 0019) :
  // vide, l'écran dit « date pas encore fixée » ; remplie, il affiche la date et un compte à rebours.
  let OUVERTURE = lire('bolidex-ouverture', null), rebours = 0;
  const sorti = () => !!OUVERTURE && Date.now() >= Date.parse(OUVERTURE);
  const majSortie = () => {
    const ferme = !sorti();
    $('cx-ferme').hidden = !ferme;
    $('cx-1-t').textContent = ferme ? 'Pour l\'instant, seuls les comptes administrateurs peuvent se connecter.' : 'Créer un nouveau compte ou se connecter.';
    clearInterval(rebours); $('cx-rebours').hidden = true;
    if (!ferme || !OUVERTURE) { $('cx-date').textContent = 'Sa date de sortie n\'est pas encore fixée.'; return; }
    const d = new Date(OUVERTURE);
    const jour = d.toLocaleDateString('fr-FR', {day: 'numeric', month: 'long', year: 'numeric'}).replace(/^1 /, '1er ');
    $('cx-date').textContent = 'Sortie prévue le ' + jour.replace(/ /g, '\u00a0')
      + ' à ' + d.toLocaleTimeString('fr-FR', {hour: '2-digit', minute: '2-digit'}).replace(':', '\u00a0h\u00a0') + '.';
    const tic = () => {
      const r = Math.max(0, Date.parse(OUVERTURE) - Date.now()), s = Math.floor(r / 1e3);
      if (!r) { clearInterval(rebours); location.reload(); return; }
      const j = Math.floor(s / 86400), h = Math.floor(s % 86400 / 3600), m = Math.floor(s % 3600 / 60), sec = s % 60;
      $('cx-rebours').textContent = (j ? j + ' j ' : '') + [h, m, sec].map(n => String(n).padStart(2, '0')).join(' : ');
    };
    $('cx-rebours').hidden = false; tic(); rebours = setInterval(tic, 1000);
  };
  if (COMPTES) { majSortie();
  SERVEUR.dateOuverture().then(d => { OUVERTURE = d || null; ecrire('bolidex-ouverture', OUVERTURE); majSortie(); }).catch(() => {}); }
  const FERME = 'Le Bolidex n\'est pas encore sorti : seuls les comptes administrateurs peuvent se connecter pour l\'instant.';
  function fermerJeu() { demanderConnexion(); $('cx-err').textContent = FERME; }
  // Juste après le code : ce compte peut-il entrer ? Sinon il est déconnecté, sans créer de compte.
  async function accesOuvert(profil) {
    if (sorti()) return true;
    if (profil && await SERVEUR.jeuOuvert()) return true;
    SERVEUR.deconnecter(); etapeCx(1); $('cx-err').textContent = FERME;
    return false;
  }
  const soumettre = (n, action) => $('cx-' + n).addEventListener('submit', async e => {
    e.preventDefault();
    const form = e.currentTarget; occupe(form, true); $('cx-err').textContent = '';
    try { await action(); } catch (err) { $('cx-err').textContent = err.message || 'Erreur inconnue.'; }
    occupe(form, false);
  });
  if (COMPTES) {
    soumettre(1, async () => {
      const email = $('cx-email').value;
      await SERVEUR.envoyerCode(email);
      $('cx-a').textContent = email.trim(); $('cx-code').value = ''; etapeCx(2);
    });
    soumettre(2, async () => { await SERVEUR.verifierCode($('cx-email').value, $('cx-code').value); await apresCode(); });
    soumettre(3, async () => {
      let pseudo;
      try { pseudo = await SERVEUR.choisirPseudo($('cx-pseudo').value); } // un nouveau compte prend la main tout seul
      catch (e) { if (e.code !== 'pseudo_deja_choisi') throw e; pseudo = (await SERVEUR.monProfil()).pseudo; } // 1er essai arrivé, réponse perdue
      // Nouveau compte : la collection commence avec le compte (les cartes jouées sans compte ne le suivent pas).
      // Puis le code de parrainage, facultatif (Isaac, Claude IA, 29/12/2026).
      oublier(); ecrire('bolidex-pseudo', pseudo); $('cx-parr').value = ''; etapeCx(5);
    });
    soumettre(5, async () => { await SERVEUR.utiliserCode($('cx-parr').value); entrer(); });
    $('cx-passer').addEventListener('click', entrer);
    soumettre(4, async () => prendreLaMain(await SERVEUR.monProfil()));
    $('cx-autre').addEventListener('click', () => etapeCx(1));
    $('cx-annuler').addEventListener('click', () => { SERVEUR.deconnecter(); etapeCx(1); });
    $('deconnexion').addEventListener('click', () => confirmer(
      'Te déconnecter ? Ta collection reste sur ton compte, mais elle sera retirée de cet appareil. Tu la retrouveras en te reconnectant.',
      async () => {
        // L'écran de connexion s'affiche tout de suite ; les dernières cartes partent en arrière-plan,
        // puis l'appareil oublie le compte. (Avant, le joueur attendait le serveur : très lent en 4G faible.)
        demanderConnexion(); $('cx-1').querySelectorAll('button,input').forEach(el => { el.disabled = true; });
        $('cx-err').textContent = 'Déconnexion…';
        try { await Promise.race([synchroniser(), new Promise(r => setTimeout(r, 8e3))]); } catch (e) {}
        SERVEUR.deconnecter(); oublier(); demanderConnexion();
        $('cx-1').querySelectorAll('button,input').forEach(el => { el.disabled = false; });
      }));
    $('suppr-compte').addEventListener('click', () => confirmer(
      `Supprimer ton compte ? Ton pseudo et <b>toutes tes cartes</b> (${COLL.size}) seront effacés, sur le serveur et sur cet appareil. <b>C'est définitif.</b>`,
      async () => {
        try { await SERVEUR.supprimerCompte(); }
        catch (e) { $('compte-sync').textContent = (e.message || 'Le compte n\'a pas pu être supprimé.') + ' Rien n\'a été effacé.'; return; }
        reverrouiller(); oublier(); demanderConnexion();
      }));
    addEventListener('online', synchroniser);
    majCompte();
    // Premier lancement : le compte est obligatoire. Ensuite, on joue hors ligne comme avant.
    if (!SERVEUR.connecte) demanderConnexion();
    else if (!lire('bolidex-pseudo', '')) { demanderConnexion(); apresCode().catch(e => { $('cx-err').textContent = e.message; }); }
    else {
      synchroniser();
      // Avant la sortie, un compte qui n'est pas administrateur est déconnecté (revérifié à chaque ouverture en ligne).
      if (!sorti()) SERVEUR.jeuOuvert().then(oui => { if (!oui) { SERVEUR.deconnecter(); oublier(); fermerJeu(); } }).catch(() => {});
    }
  }
}

// La galerie se prépare tout de suite, derrière l'écran d'ouverture (dont l'animation est jouée par le navigateur
// sans gêner ce travail) : à la fin du fondu, le jeu est déjà prêt (Isaac).
render();

// Page Vérification : de tout le journal d'une carte (champ « doute »), ne montrer que ce qu'Isaac doit savoir
// avant de valider, en quelques mots. Le journal complet reste dans data/cartes.json pour les robots.
// Une phrase qui commence par « À VOIR : » est toujours montrée. (Isaac, 31/12/2026 ; Claude, IA)
const CHAMPS_NOTE = {prod: 'production', production: 'production', vmax: 'vitesse', 'vitesse maximale': 'vitesse', acc: '0-100', '0-100': '0-100', '0 à 100': '0-100', puissance: 'puissance', couple: 'couple', poids: 'poids', moteur: 'moteur', 'cylindrée': 'cylindrée', boite: 'boîte', 'boîte': 'boîte', debut: 'année', 'année': 'année', 'année de début': 'année'};
const CLES_NOTE = {production: 'prod', vitesse: 'vmax', '0-100': 'acc', puissance: 'puissance', couple: 'couple', poids: 'poids'};
function alertes(c) {
  const t = (c.doute || '').replace(/’/g, "'"), out = [], desaccord = new Set(), seule = new Set(), wiki = new Set();
  const dire = s => { if (s && !out.includes(s)) out.push(s); };
  const valeur = nom => JSON.stringify([].concat(c[CLES_NOTE[nom]] ?? []));
  const memeValeur = (nom, texte) => valeur(nom) === JSON.stringify([].concat(JSON.parse(texte.replace(/\s/g, ''))));
  // Chiffre gardé alors que les sources se contredisent, ou qu'il n'y en a qu'une ; oublié si le chiffre a changé depuis.
  for (const m of t.matchAll(/(prod|production|vmax|acc|0-100|puissance|couple|poids) (\[[\d., ]+\]|\d[\d.]*) ?(?:gardé sans deuxième source|: deuxième source non trouvée)[^(]*(\((?:sources en )?désaccord)?/g)) {
    const nom = CHAMPS_NOTE[m[1]];
    if (!memeValeur(nom, m[2])) continue;
    if (m[3]) desaccord.add(nom); else if (!(c.sources || {})[CLES_NOTE[nom] + '.recoupement']) seule.add(nom);
  }
  for (const m of t.matchAll(/Désaccord de sources sur (\w+) \(carte : (\[[\d., ]+\]|\d[\d.]*)\)/g)) {
    const nom = CHAMPS_NOTE[m[1]];
    if (nom && memeValeur(nom, m[2])) desaccord.add(nom);
  }
  for (const m of t.matchAll(/Confirmée? seulement par Wikipédia \([^)]*\) : ([^.]*)\./g)) m[1].replace(/ ?\([^)]*\)/g, '').split(/, | et /).forEach(x => { const n = CHAMPS_NOTE[x.trim()] || x.trim(); if (!CLES_NOTE[n] || valeur(n) !== '[]') wiki.add(n); });
  if (!c.debut) dire('Année de début introuvable');
  for (const brut of t.split(/(?<=[.!?])\s+(?=[A-ZÉÀ«])/)) {
    let s = brut.replace(/ ?\([^()]*Claude[^()]*\)/g, '').trim(), m;
    if ((m = s.match(/^À VOIR : (.*)/))) { dire(m[1].replace(/\.$/, '')); continue; }
    if (/^(Carte créée|Recoupement|Fusion|Doute de|Décision|Corrigé|Relecture|Contrôle du robot|Vérifié|Cases vides|Date de début|Désaccord de sources|Confirmé|Finition|Intérêt historique|Anecdote : aucune|Historique : aucune|Année de début|Pas de photo|Photo retirée|Catégorie corrigée|Carrosserie corrigée)/.test(s)) continue;
    if (/^Plaque : coup/.test(s)) { dire('Plaque peut-être visible sur la photo'); continue; }
    if (/^Cadrage : coup/.test(s)) { dire('Cadrage de la photo à regarder'); continue; }
    // Une remarque sur la catégorie ne vaut plus si la catégorie a changé depuis.
    if ((m = s.match(/atégorie « ([^»]+) »/)) && m[1] !== c.cat) continue;
    if (/^Photo/.test(s) && (c.photo_validee || !c.image || !/à changer|à vérifier|à regarder|réplique|aucune|pas celle|déduit|identifiée|autre voiture/.test(s))) continue;
    if (!/^Photo/.test(s) && !/à revoir|à garder \?|à vérifier|à préciser|à confirmer|sûrement fausse|douteuse|doublon possible|en désaccord|contestée|introuvable|aucune source fiable|peut-être faux|trop larges|jamais produit en|C'est (une|un)|: c'est une? /i.test(s)) continue;
    s = s.replace(/ ?\([^()]*\)/g, '').replace(/^Recherche faite : /, '').replace(/^Photos : (les |toutes les )?/, 'Photo : $1').replace(/^Claude, [^:]*: /, '').replace(/^\S* ?À vérifier : /i, '')
      .replace(/[ ,:]*à changer dans Choix des photos/, ', à changer').replace(/, case (laissée )?vide.*$/, '').replace(/ : case vide.*$/, '').replace(/[ .]+$/, '');
    dire(s.charAt(0).toUpperCase() + s.slice(1));
  }
  if (/silhouette devinées/.test(t)) dire('Catégorie pas encore relue par Claude');
  if (desaccord.size) dire(`Sources en désaccord : ${[...desaccord].join(', ')}`);
  if (seule.size) dire(`Une seule source : ${[...seule].join(', ')}`);
  return {doutes: out, wiki: [...wiki]};
}
const noteVerif = c => {
  const {doutes, wiki} = alertes(c);
  return (doutes.length ? `<p class="vf-doute">${doutes.map(d => `⚠ ${esc(d)}`).join('<br>')}</p>` : '')
    + (wiki.length ? `<p class="vf-wiki">Confirmé seulement par Wikipédia : ${esc(wiki.join(', '))}</p>` : '');
};

// Page de vérification (admin, …/?admin&verif=ferrari) : toutes les cartes d'une série, recto et verso côte à côte,
// avec les doutes signalés par Claude, les plus complètes en tête. Chaque carte peut être cochée « vue » (gardé dans ce navigateur).
// Ajoutée par Claude (IA) pour accélérer la vérification finale d'une série.
// Messages des joueurs (bouton « Donner mon avis »), lus seulement par le compte administrateur : le serveur
// refuse tout autre compte. Pastille sur l'onglet : messages pas encore lus. (Isaac, Claude IA, 28/12/2026)
const MSG_ADM = ADMIN && new URLSearchParams(location.search).has('messages');
if (ADMIN && typeof SERVEUR !== 'undefined') {
  const pastille = n => { $('adm-msg').querySelector('.adm-pas')?.remove(); if (n) $('adm-msg').insertAdjacentHTML('beforeend', `<span class="adm-pas">${n}</span>`); };
  if (!MSG_ADM && SERVEUR.connecte) SERVEUR.lireAvis().then(l => pastille(l.filter(m => !m.lu).length)).catch(() => {});
  if (MSG_ADM) {
    document.body.classList.add('adm-messages');
    $('adm-msg').setAttribute('aria-current', 'page'); document.querySelector('.adm a[href="./?admin"]').removeAttribute('aria-current');
    document.querySelector('main').insertAdjacentHTML('beforeend', '<section id="msgs" aria-live="polite"><h2 class="pg-t">Messages des joueurs</h2><div id="msgs-l"><p class="msgs-info">Chargement…</p></div></section>');
    let liste = [];
    const info = t => { $('msgs-l').innerHTML = `<p class="msgs-info">${t}</p>`; };
    const quand = d => new Date(d).toLocaleString('fr-FR', {dateStyle: 'medium', timeStyle: 'short'});
    // Liste compacte : expéditeur, date, « lu » et « supprimer ». Toucher une ligne ouvre le message en entier,
    // avec ses infos et le bouton « Répondre ». (Isaac, Claude IA, 28/12/2026)
    // Date courte pour la liste : « 28/12 · 10:00 » (l'année seulement si ce n'est pas l'année en cours).
    const court = d => { const t = new Date(d); return t.toLocaleString('fr-FR', {day: '2-digit', month: '2-digit', ...(t.getFullYear() !== new Date().getFullYear() ? {year: '2-digit'} : {}), hour: '2-digit', minute: '2-digit'}).replace(' ', ' · '); };
    const dessine = () => {
      pastille(liste.filter(m => !m.lu).length);
      if (!liste.length) return info('Aucun message pour l\'instant.');
      $('msgs-l').innerHTML = liste.map(m => `<div class="msg-li${m.lu ? '' : ' nouveau'}" data-id="${m.id}"><button class="msg-o" data-a="ouvrir" type="button"><span class="msg-pt" aria-hidden="true"></span><span class="msg-q"><span><b>${esc(m.pseudo)}</b>${(m.reponses || []).length ? '<span class="msg-r" title="Répondu">↩</span>' : ''}</span><time>${court(m.envoye_le)}</time></span></button>
<button class="msg-b" data-a="lu" type="button">${m.lu ? 'Marquer non lu' : 'Marquer comme lu'}</button><button class="msg-b danger" data-a="suppr" type="button" aria-label="Supprimer le message de ${esc(m.pseudo)}">Supprimer</button></div>`).join('');
    };
    document.body.insertAdjacentHTML('beforeend', '<div class="fiche" id="msg-f" hidden role="dialog" aria-modal="true" aria-labelledby="msg-ft"><div class="fiche-in"><button class="retour" id="msg-retour" type="button">← Messages</button><div id="msg-corps"></div></div></div>');
    let ouvert = null;
    const detail = () => {
      const m = ouvert, reps = m.reponses || [];
      $('msg-corps').innerHTML = `<h3 id="msg-ft" class="msg-ft">${esc(m.pseudo)}</h3><p class="msg-m">${quand(m.envoye_le)} · ${esc(m.appareil || 'Appareil inconnu')} · ${m.version ? 'version ' + m.version : 'version inconnue'}</p>
<p class="msg-t">${esc(m.texte)}</p>
${reps.map(r => `<div class="msg-rep"><p class="msg-m">Ta réponse, le ${quand(r.envoye_le)} · ${r.lu ? 'lue' : 'pas encore lue'}</p><p class="msg-t">${esc(r.texte)}</p></div>`).join('')}
<div class="msg-ecrire" id="msg-ecrire" hidden><textarea id="msg-rep" maxlength="5000" rows="6" placeholder="Ta réponse…" aria-label="Ta réponse"></textarea><p class="msg-m">Le joueur la verra à sa prochaine ouverture du jeu.</p></div>
<div class="msg-a"><button class="bouton or" id="msg-repondre" type="button">${reps.length ? 'Répondre encore' : 'Répondre'}</button><button class="bouton" data-a="lu" type="button">${m.lu ? 'Marquer non lu' : 'Marquer comme lu'}</button></div><p class="msg-err" id="msg-err" role="status"></p>`;
    };
    const fermerDetail = () => { $('msg-f').hidden = true; ouvert = null; };
    const agir = async (m, a, b) => {
      if (a === 'suppr' && !confirm(`Supprimer le message de ${m.pseudo} ?${(m.reponses || []).length ? ' Ta réponse sera aussi effacée : le joueur ne la verra plus.' : ''} C'est définitif.`)) return;
      b.disabled = true;
      try {
        if (a === 'lu') { await SERVEUR.marquerAvis(m.id, !m.lu); m.lu = !m.lu; }
        else { await SERVEUR.supprimerAvis(m.id); liste = liste.filter(x => x !== m); if (ouvert === m) fermerDetail(); }
        dessine(); if (ouvert === m) detail();
      } catch (er) { b.disabled = false; alert(er.message || 'Erreur.'); }
    };
    const charger = async () => {
      if (!SERVEUR.connecte) return info('Connecte-toi au jeu avec le compte administrateur pour lire les messages.');
      try { liste = await SERVEUR.lireAvis(); dessine(); } catch (e) { info(esc(e.message || 'Les messages n\'ont pas pu être chargés.')); }
    };
    $('msgs-l').addEventListener('click', e => {
      const b = e.target.closest('button[data-a]'); if (!b) return;
      const m = liste.find(x => String(x.id) === b.closest('.msg-li').dataset.id); if (!m) return;
      if (b.dataset.a === 'ouvrir') { ouvert = m; detail(); $('msg-f').hidden = false; $('msg-retour').focus(); }
      else agir(m, b.dataset.a, b);
    });
    $('msg-f').addEventListener('click', async e => {
      if (e.target === e.currentTarget || e.target.id === 'msg-retour') return fermerDetail();
      const m = ouvert; if (!m) return;
      if (e.target.dataset.a === 'lu') return agir(m, 'lu', e.target);
      if (e.target.id !== 'msg-repondre') return;
      if ($('msg-ecrire').hidden) { $('msg-ecrire').hidden = false; e.target.textContent = 'Envoyer la réponse'; $('msg-rep').focus(); return; }
      const texte = $('msg-rep').value.trim();
      if (!texte) { $('msg-err').textContent = 'Écris ta réponse avant de l\'envoyer.'; return; }
      e.target.disabled = true; $('msg-err').textContent = 'Envoi…';
      try {
        await SERVEUR.repondreAvis(m.id, texte);
        m.reponses = [...(m.reponses || []), {texte, envoye_le: new Date().toISOString(), lu: false}];
        if (!m.lu) { try { await SERVEUR.marquerAvis(m.id, true); m.lu = true; } catch (er) {} }
        dessine(); detail(); $('msg-err').textContent = 'Réponse envoyée.';
      } catch (er) { e.target.disabled = false; $('msg-err').textContent = er.message || 'La réponse n\'a pas pu partir.'; }
    });
    addEventListener('keydown', e => { if (e.key === 'Escape' && !$('msg-f').hidden) fermerDetail(); });
    charger();
  }
}

const VERIF = ADMIN ? new URLSearchParams(location.search).get('verif') : null;
if (VERIF !== null) {
  // Dans une liste multi-marques (France, Italie, et leurs listes « -maj »), une marque de 10 cartes ou plus,
  // comptées sur la liste et sa liste « -maj » réunies, a sa propre série dans cette page (« france-maj|Delage »).
  // Le reste de la liste garde le nom de la liste. Le Bolidex garde son propre seuil (5 cartes). Demande d'Isaac
  // du 25/12/2026, ajouté par Claude (IA). Les vues et choix restent rangés par liste (même fichier pour le robot).
  const SEUIL_VERIF = 10;
  const basePays = l => l.replace(/-maj$/, '');
  const NB_VERIF = {};
  CARS.forEach(c => { const k = basePays(c.liste || 'porsche') + '|' + c.marque; NB_VERIF[k] = (NB_VERIF[k] || 0) + 1; });
  const cleVerif = c => { const l = c.liste || 'porsche'; return NOMS_SERIE[basePays(l)] && NB_VERIF[basePays(l) + '|' + c.marque] >= SEUIL_VERIF ? l + '|' + c.marque : l; };
  const series = [...new Set(CARS.map(cleVerif))];
  // Ancien lien « verif=france » : il ouvre ce qui reste de la liste France. Les listes « -maj » sont rangées
  // dans leur série depuis le 29/12/2026 (scripts/fusionner_maj.py) : « verif=peugeot-maj » ouvre Peugeot.
  const voulu = VERIF.replace(/-maj(?=\||$)/, '');
  const serie = series.includes(voulu) ? voulu : series[series.length - 1];
  const liste = serie.split('|')[0];
  // Ce qui était coché ou choisi dans la page « -maj » et pas encore envoyé rejoint la page de la série
  // (une seule fois, puis l'ancienne mémoire est effacée). Claude (IA), 29/12/2026.
  try {
    const fondre = (ancienne, nouvelle, ensemble) => {
      const a = localStorage.getItem(ancienne); if (a === null) return;
      const n = JSON.parse(localStorage.getItem(nouvelle) || (ensemble ? '[]' : '{}')), v = JSON.parse(a);
      localStorage.setItem(nouvelle, JSON.stringify(ensemble ? [...new Set([...n, ...v])] : {...v, ...n}));
      localStorage.removeItem(ancienne);
    };
    fondre('bolidex-vus-' + liste + '-maj', 'bolidex-vus-' + liste, true);
    fondre('bolidex-choix-photos-' + liste + '-maj', 'bolidex-choix-photos-' + liste, false);
    fondre('bolidex-choix-photos-' + liste + '-maj-remarques', 'bolidex-choix-photos-' + liste + '-remarques', false);
  } catch (e) {}
  const dansSerie = c => cleVerif(c) === serie;
  let vus = new Set();
  try { vus = new Set(JSON.parse(localStorage.getItem('bolidex-vus-' + liste) || '[]')); } catch (e) {}
  // Une photo déjà validée dans le dépôt compte comme vue. « Envoyer les vues » enregistre les autres
  // dans le dépôt (demande GitHub lue par le robot « Appliquer les choix ») : Claude et les robots
  // savent alors que ces photos sont validées et n'y touchent plus. Ajouté par Claude (IA).
  CARS.forEach(c => { if (dansSerie(c) && c.validee) vus.add(c.id); });
  const aEnvoyer = () => CARS.filter(c => dansSerie(c) && vus.has(c.id) && !c.validee).map(c => c.id);
  // Décocher une carte déjà validée la retire du jeu au prochain envoi (demande d'Isaac). Claude (IA).
  const aRetirer = () => CARS.filter(c => dansSerie(c) && !vus.has(c.id) && c.validee).map(c => c.id);
  // Fusion avec l'ancienne page « Choix des photos » (demande d'Isaac, Claude IA) : sous chaque carte, une
  // remarque pour Claude et un sélecteur de photos dépliable ; un seul envoi pour les vues, les retraits,
  // les photos choisies et les remarques. Les choix sont gardés dans ce navigateur (mêmes clés qu'avant).
  const CLE = 'bolidex-choix-photos-' + liste;
  let choix = {}, remarques = {}, candidats = {};
  try { choix = JSON.parse(localStorage.getItem(CLE) || '{}'); remarques = JSON.parse(localStorage.getItem(CLE + '-remarques') || '{}'); } catch (e) {}
  try { const r = await fetch(`./data/candidats/${liste}.json`, {cache: 'no-store'}); if (r.ok) candidats = await r.json(); } catch (e) {}
  const sauverChoix = () => { try { localStorage.setItem(CLE, JSON.stringify(choix)); localStorage.setItem(CLE + '-remarques', JSON.stringify(remarques)); } catch (e) {} };
  const nEnvoi = () => aEnvoyer().length + aRetirer().length + Object.keys(choix).length + Object.keys(remarques).length;
  const pl = (n, mot) => `${n} ${mot}${n > 1 ? 's' : ''}`;
  const libelleEnvoi = () => {
    const v = aEnvoyer().length, r = aRetirer().length, p = Object.keys(choix).length, m = Object.keys(remarques).length;
    const parts = [v ? pl(v, 'vue') : '', r ? pl(r, 'retirée') : '', p ? pl(p, 'photo') : '', m ? pl(m, 'remarque') : ''].filter(Boolean);
    return `Envoyer (${parts.join(', ') || '0 vue'})`;
  };
  // Sélecteur de photos (repris de l'ancienne page) : photo actuelle, candidates notées par l'IA, « aucune ».
  const couleurNote = n => n >= 75 ? '#7ee0a1' : n >= 55 ? '#e8c66a' : n >= 35 ? '#f0a35e' : '#ef7a7a';
  const nomFichier = c => decodeURIComponent((c.sources?.image || '').split('File:').pop()).replace(/_/g, ' ');
  const dist = (a, b) => { let x = BigInt('0x' + a) ^ BigInt('0x' + b), n = 0; while (x) { n += Number(x & 1n); x >>= 1n; } return n; };
  const empreinteDe = (id, v) => v === 'aucune' ? null : v === 'garder' ? CARS.find(c => c.id === id)?.empreinte_photo : (candidats[id] || []).find(k => 'File:' + k.fichier === v)?.empreinte;
  const doublon = (id, v) => {
    if (v === 'aucune') return null;
    const fichier = v === 'garder' ? nomFichier(CARS.find(c => c.id === id) || {}) : v.slice(5), emp = empreinteDe(id, v);
    for (const c of CARS) {
      if (c.id === id) continue;
      const att = choix[c.id];
      const sienne = att === 'aucune' ? null : att && att !== 'garder' ? att.slice(5) : (c.image ? nomFichier(c) : null);
      const sienneEmp = att ? empreinteDe(c.id, att) : c.empreinte_photo;
      if ((sienne && sienne === fichier) || (emp && sienneEmp && dist(emp, sienneEmp) < 10)) return c.nom;
    }
    return null;
  };
  // Aperçu recadré comme le fera le robot (même calcul que fenetre() dans scripts/ia_photos.py).
  window.recadrer = img => {
    const b = JSON.parse(img.dataset.boite || 'null'), W = img.naturalWidth, H = img.naturalHeight, RATIO = 330 / 204;
    if (!b || !W) return;
    const cx = (b[0] + b[2]) / 2, cy = (b[1] + b[3]) / 2;
    let cw = Math.max((b[2] - b[0]) / 0.78, (b[3] - b[1]) / 0.70 * RATIO, 600);
    cw = Math.min(cw, W, H * RATIO);
    const ch = cw / RATIO, x0 = Math.min(Math.max(0, cx - cw / 2), W - cw), y0 = Math.min(Math.max(0, cy - ch / 2 - 0.04 * ch), H - ch);
    Object.assign(img.style, {objectFit: 'fill', inset: 'auto', width: W / cw * 100 + '%', height: H / ch * 100 + '%', left: -x0 / cw * 100 + '%', top: -y0 / ch * 100 + '%'});
  };
  const option = (id, valeur, img, note, titre, texte, credit, boite) => {
    const on = choix[id] === valeur;
    if (valeur === 'aucune') return `<button type="button" class="opt vide" data-id="${esc(id)}" data-v="aucune" aria-pressed="${on}"><div class="img">Pas de photo<span class="pick">Choisie</span></div><div class="txt">Aucune photo ne montre le bon modèle : la carte reste sans photo.</div></button>`;
    const deja = doublon(id, valeur);
    if (deja) texte = `⚠ Déjà utilisée pour ${deja} · ${texte}`;
    return `<button type="button" class="opt" data-id="${esc(id)}" data-v="${esc(valeur)}" aria-pressed="${on}"><div class="img">${img ? `<img src="${esc(img)}" alt="" loading="lazy"${boite ? ` data-boite="${esc(JSON.stringify(boite))}" onload="recadrer(this)"` : ''}>` : ''}${note != null ? `<span class="note" style="background:${couleurNote(note)}">${note}</span>` : ''}${titre ? `<span class="tag">${esc(titre)}</span>` : ''}<span class="pick">Choisie</span></div><div class="txt${texte.startsWith('⚠') ? ' warn' : ''}">${esc(texte)}${credit ? `<span class="cr">${esc(credit)}</span>` : ''}</div></button>`;
  };
  const selecteur = c => {
    const cands = candidats[c.id] || [];
    const actuelle = c.image ? option(c.id, 'garder', c.image, c.note_photo ?? null, 'Actuelle', 'Garder cette photo', c.credit_image?.auteur ? `Photo : ${c.credit_image.auteur}` : '') : '';
    const autres = cands.map(k => option(c.id, 'File:' + k.fichier, k.miniature, k.note, k.qualite ? 'Qualité' : '', (k.raisons || []).join(' · '), `${k.auteur || 'Auteur inconnu'} · ${k.licence}`, k.boite)).join('');
    return `<div class="row">${actuelle}${autres}${option(c.id, 'aucune')}</div>${cands.length ? '' : '<p class="vf-none">Pas encore de candidates : lance le robot « Chercher les photos ».</p>'}`;
  };
  const majEnvoi = () => { const envoi = $('vf-envoi'); if (envoi) { envoi.disabled = !nEnvoi(); envoi.textContent = libelleEnvoi(); } };
  // Envoi d'une longue liste : copier, coller dans GitHub, puis effacer (Claude, IA, 02/01/2027).
  // Après l'envoi : un bandeau demande si la demande est bien créée, puis efface ici les photos choisies et les remarques.
  // Il est gardé sur le téléphone et attend le retour de GitHub : avant, la question s'affichait pendant que le téléphone
  // changeait d'application, on ne la voyait pas et rien n'était effacé. Seul ce qui a été envoyé est effacé : une
  // remarque ajoutée ou modifiée depuis reste. (Isaac, Claude IA, 02/01/2027)
  const CLE_ENVOI = CLE + '-envoi';
  const bandeauEnvoi = () => {
    document.querySelector('.vf-envoye')?.remove();
    let envoye = null;
    try { envoye = JSON.parse(localStorage.getItem(CLE_ENVOI)); } catch (e) {}
    if (!envoye) return;
    const b = document.createElement('div');
    b.className = 'vf-envoye'; b.setAttribute('role', 'region'); b.setAttribute('aria-label', 'Demande envoyée');
    b.innerHTML = '<p>As-tu bien créé la demande sur GitHub (bouton « Create ») ?</p><button type="button" data-e="oui">Oui, effacer ici</button><button type="button" data-e="non">Non, tout garder</button>';
    b.addEventListener('click', ev => {
      const rep = ev.target.dataset?.e; if (!rep) return;
      try { localStorage.removeItem(CLE_ENVOI); } catch (e) {}
      b.remove();
      if (rep !== 'oui') return;
      Object.entries(envoye.choix || {}).forEach(([id, v]) => { if (choix[id] === v) delete choix[id]; });
      Object.entries(envoye.remarques || {}).forEach(([id, v]) => { if (remarques[id] === v) delete remarques[id]; });
      sauverChoix(); ouverts.clear(); dessine();
    });
    document.body.append(b);
  };
  const noterEnvoi = () => {
    if (!Object.keys(choix).length && !Object.keys(remarques).length) return; // seulement des cartes vues : rien à effacer
    try { localStorage.setItem(CLE_ENVOI, JSON.stringify({choix, remarques})); } catch (e) {}
    bandeauEnvoi();
  };
  const envoiLong = (corps, adresse) => {
    document.querySelector('.vf-long')?.remove();
    const d = document.createElement('dialog');
    d.className = 'vf-long';
    d.innerHTML = `<h2>Beaucoup de choix à envoyer</h2><p>GitHub refuse les liens trop longs. Tes choix restent gardés ici. Suis les 3 étapes :</p>
<button type="button" data-l="copier">1. Copier mes choix</button>
<p class="vf-long-aide" role="status">Le texte ci-dessous sera copié.</p><textarea readonly aria-label="Choix à envoyer"></textarea>
<a href="${esc(adresse)}" target="_blank" rel="noopener">2. Ouvrir GitHub</a>
<p>Dans GitHub, appuie longtemps dans la grande case, choisis « Coller », puis « Create ».</p>
<button type="button" data-l="fermer">3. Fermer (on te demandera si c'est bien créé)</button>`;
    const zone = d.querySelector('textarea'), aide = d.querySelector('.vf-long-aide');
    zone.value = corps;
    d.addEventListener('click', async ev => {
      const l = ev.target.dataset?.l;
      if (l === 'copier') {
        let ok = false;
        try { await navigator.clipboard.writeText(corps); ok = true; } catch (er) {
          zone.focus(); zone.setSelectionRange(0, corps.length);
          try { ok = document.execCommand('copy'); } catch (er2) {}
        }
        aide.textContent = ok ? '✓ Copié. Passe à l’étape 2.' : 'La copie automatique n’a pas marché : appuie longtemps sur le texte, « Tout sélectionner », puis « Copier ».';
      }
      if (ev.target.closest('a')) noterEnvoi();
      if (l === 'fermer') d.close();
    });
    d.addEventListener('close', () => d.remove());
    document.body.append(d);
    d.showModal();
  };
  const ouverts = new Set();
  let recherche = '';
  const norm = t => (t || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '');
  const filtre = () => document.querySelectorAll('.vf-c').forEach(sec => {
    const c = CARS.find(x => x.id === sec.dataset.id);
    sec.hidden = !!recherche && !norm(`${c.nom} ${c.id} ${c.marque} ${c.modele || ''}`).includes(norm(recherche));
  });
  // Tri par complétude, toujours (Isaac, Claude IA, 29/12/2026). On compte tout ce que montre la carte : la photo
  // et le logo, les 6 compteurs du recto, toutes les lignes du verso et l'historique.
  const VIDES = [['image', 'photo'], ['logo', 'logo'], ['prod', 'production'], ['puissance', 'puissance'], ['couple', 'couple'], ['vmax', 'Vmax'],
    ['acc', '0-100'], ['poids', 'poids'], ['moteur', 'moteur'], ['energie', 'énergie'], ['position', 'position du moteur'], ['trans', 'transmission'],
    ['boite', 'boîte'], ['categorie', 'catégorie'], ['histo', 'historique']]; // l'anecdote ne compte pas (Isaac)
  const PLEIN = {logo: c => c.logo || c.logo_initiales, prod: c => c.prod || c.prodTxt, categorie: c => c.famille || c.carro};
  const vide = (c, k) => { const v = PLEIN[k] ? PLEIN[k](c) : c[k]; return v == null || v === '' || (Array.isArray(v) && !v.length); };
  // Tri par complétude : les cartes complètes en tête, puis de moins en moins remplies ; tout en bas, celles
  // sans photo (elles aussi de la plus remplie à la moins remplie). À égalité, l'ordre de la série.
  const manques = c => VIDES.filter(([k]) => vide(c, k)).length + (vide(c, 'image') ? 100 : 0);
  let seulDoutes = false, masquerVus = false;
  try { masquerVus = localStorage.getItem('bolidex-masquer-vus') === '1'; } catch (e) {}
  const dessine = () => {
    const cartes = CARS.filter(dansSerie).sort((a, b) => manques(a) - manques(b) || ordreSerie(a).localeCompare(ordreSerie(b)))
      .filter(c => (!seulDoutes || alertes(c).doutes.length) && (!masquerVus || !vus.has(c.id)));
    const s = Math.min(1, (innerWidth - 32) / 360);
    $('count').innerHTML = `Vérification · ${esc(serie.replace('|', ' · '))} <b>${CARS.filter(c => dansSerie(c) && vus.has(c.id)).length}</b> / ${CARS.filter(dansSerie).length} vues`;
    $('grid').className = 'vf';
    $('grid').innerHTML = `<div class="vf-bar"><label class="vf-serie"><span>Série</span><select id="vf-serie" aria-label="Série">${series.map(x => `<option value="${esc(x)}"${x === serie ? ' selected' : ''}>${esc(x.replace('|', ' · '))}</option>`).join('')}</select></label><button id="vf-doutes" aria-pressed="${seulDoutes}">Seulement les doutes</button><button id="vf-vus" aria-pressed="${masquerVus}">Masquer les vues</button><button id="vf-envoi"${nEnvoi() ? '' : ' disabled'}>${libelleEnvoi()}</button><input id="vf-q" type="search" placeholder="Rechercher une carte" aria-label="Rechercher une carte" value="${esc(recherche)}"></div>`
      + (!cartes.length ? '<p class="empty">Plus aucune carte à vérifier ici. Bravo !</p>' : '') + cartes.map(c => `<section class="vf-c${vus.has(c.id) ? ' vu' : ''}" data-id="${c.id}"><div class="vf-h"><b>${esc(c.nom)}</b><span>${c.id}</span>
<label><input type="checkbox"${vus.has(c.id) ? ' checked' : ''}> vue</label></div>
${noteVerif(c)}
<div class="vf-cartes">${[recto(c), verso(c)].map(h => `<div class="vf-k" style="width:${360 * s}px;height:${560 * s}px"><div style="transform:scale(${s});transform-origin:top left">${h}</div></div>`).join('')}</div>
<div class="vf-act"><input class="vf-rem" data-rem="${c.id}" type="text" placeholder="Remarque pour Claude (ce qu'il faut corriger)…" value="${esc(remarques[c.id] || '')}" aria-label="Remarque pour Claude"><button type="button" class="vf-ph" data-ph="${c.id}" aria-expanded="${ouverts.has(c.id)}">${choix[c.id] ? '📷 Photo choisie' : '📷 Changer la photo'}</button></div>
<div class="vf-pick"${ouverts.has(c.id) ? '' : ' hidden'}>${ouverts.has(c.id) ? selecteur(c) : ''}</div></section>`).join('');

    filtre();
  };
  ['bar', 'empty'].forEach(k => { const e = document.querySelector('.' + k) || $(k); if (e) e.hidden = true; });
  document.querySelector('.bar').style.display = 'none';
  $('adm-verif').setAttribute('aria-current', 'page'); document.querySelector('.adm a[href="./?admin"]').removeAttribute('aria-current');
  $('grid').addEventListener('input', e => {
    if (e.target.id === 'vf-q') { recherche = e.target.value; filtre(); }
    if (e.target.dataset.rem) { const t = e.target.value.trim().replace(/\s+/g, ' ').slice(0, 1000); if (t) remarques[e.target.dataset.rem] = t; else delete remarques[e.target.dataset.rem]; sauverChoix(); majEnvoi(); }
  });
  $('grid').addEventListener('change', e => {
    if (e.target.id === 'vf-serie') { location.href = './?admin&verif=' + encodeURIComponent(e.target.value); return; }
    const sec = e.target.closest('.vf-c'); if (!sec || e.target.type !== 'checkbox') return;
    e.target.checked ? vus.add(sec.dataset.id) : vus.delete(sec.dataset.id);
    sec.classList.toggle('vu', e.target.checked);
    try { localStorage.setItem('bolidex-vus-' + liste, JSON.stringify([...vus])); } catch (er) {}
    $('count').querySelector('b').textContent = CARS.filter(c => dansSerie(c) && vus.has(c.id)).length;
    majEnvoi();
    // Filtre « Masquer les vues » : la carte cochée quitte la liste presque aussitôt (0,15 s, le temps de voir la coche).
    // Seule cette carte est retirée : redessiner toute la série prenait trop de temps. (Isaac, Claude IA, 01/01/2027)
    if (masquerVus && e.target.checked) setTimeout(() => {
      if (!masquerVus || !vus.has(sec.dataset.id)) return; // décochée entre-temps
      sec.remove();
      if (!$('grid').querySelector('.vf-c')) dessine(); // plus aucune carte : message de fin
    }, 150);
  });
  $('grid').addEventListener('click', e => {
    if (e.target.id === 'vf-doutes') { seulDoutes = !seulDoutes; dessine(); }
    const ph = e.target.closest('.vf-ph');
    if (ph) {
      const id = ph.dataset.ph, boite = ph.closest('.vf-c').querySelector('.vf-pick');
      if (ouverts.has(id)) { ouverts.delete(id); boite.hidden = true; } else { ouverts.add(id); boite.innerHTML = selecteur(CARS.find(c => c.id === id)); boite.hidden = false; }
      ph.setAttribute('aria-expanded', String(ouverts.has(id)));
      return;
    }
    const opt = e.target.closest('.vf-pick .opt');
    if (opt) {
      const {id, v} = opt.dataset;
      if (choix[id] === v) delete choix[id];
      else {
        const deja = doublon(id, v);
        if (deja && !confirm(`Cette photo est déjà utilisée pour « ${deja} ». La prendre quand même ? Elle apparaîtrait sur deux cartes.`)) return;
        choix[id] = v;
      }
      sauverChoix();
      const sec = opt.closest('.vf-c');
      sec.querySelectorAll('.vf-pick .opt').forEach(o => o.setAttribute('aria-pressed', String(choix[id] === o.dataset.v)));
      sec.querySelector('.vf-ph').textContent = choix[id] ? '📷 Photo choisie' : '📷 Changer la photo';
      majEnvoi();
      return;
    }
    if (e.target.id === 'vf-envoi') {
      if (!nEnvoi()) return;
      const ids = [...new Set([...Object.keys(choix), ...aEnvoyer(), ...aRetirer(), ...Object.keys(remarques)])];
      // Par carte : la photo d'abord, puis la validation (le robot fige alors la nouvelle photo), puis la remarque.
      const lignes = ids.map(id => {
        const c = CARS.find(x => x.id === id) || {}, l = [];
        if (choix[id]) l.push(`- ${id} : ${choix[id]}`);
        if (vus.has(id) && !c.validee) l.push(`- ${id} : validee`);
        if (!vus.has(id) && c.validee) l.push(`- ${id} : retiree`);
        if (!l.length) l.push(`- ${id} : (pas de changement)`);
        return l.join('\n') + (remarques[id] ? `\n  remarque : ${remarques[id]}` : '');
      });
      const corps = `<!-- bolidex-choix marque=${liste} -->\nPage Vérification : cartes validées ou retirées, photos choisies et remarques pour Claude.\n\n${lignes.join('\n')}\n`;
      const adresse = `https://github.com/Isaac-coffe/Bolidex/issues/new?title=${encodeURIComponent(`Choix de photos (${serie})`)}`;
      const longue = `${adresse}&body=${encodeURIComponent(corps)}`;
      // GitHub refuse les adresses trop longues (« Your request URL is too long ») : au-delà de 6 000 caractères, on
      // passe par copier puis coller, en une seule demande, et rien n'est effacé sans l'accord d'Isaac. (Claude, IA, 02/01/2027)
      if (longue.length > 6000) { envoiLong(corps, adresse); return; }
      noterEnvoi(); // avant d'ouvrir GitHub : sur téléphone, l'appli peut être mise en pause aussitôt
      window.open(longue, '_blank', 'noopener');
    }
    if (e.target.id === 'vf-vus') {
      masquerVus = !masquerVus;
      try { localStorage.setItem('bolidex-masquer-vus', masquerVus ? '1' : '0'); } catch (er) {}
      dessine();
    }
  }, true);
  // Seulement si la largeur change : sur téléphone, l'ouverture du clavier change la hauteur et redessiner
  // la page faisait perdre le champ de recherche (le clavier se refermait). (Isaac, Claude IA)
  let largeur = innerWidth;
  addEventListener('resize', () => { if (innerWidth === largeur) return; largeur = innerWidth; dessine(); filtre(); });
  dessine();
  bandeauEnvoi();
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
