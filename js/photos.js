// Page de choix des photos : affiche la photo actuelle et les candidates notées par l'IA,
// garde tes choix dans ce navigateur, puis les envoie sous forme de demande (issue) GitHub.
const DEPOT = 'Isaac-coffe/Bolidex';
// Une marque = un fichier de candidates, une demande GitHub et des choix gardés à part.
const slug = m => String(m || 'Porsche').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
const PHOTOS_SITE = 'https://bolidex-photos.pages.dev/'; // même adresse que dans js/app.js (Claude, IA)
const toutes = (await (await fetch('./data/cartes.json', {cache: 'no-store'})).json())
  .map((c, i) => ({...c, num: i + 1, image: c.image?.startsWith('images/voitures/') ? PHOTOS_SITE + c.image : c.image}));
// On trie par liste de marque (Porsche contient aussi Lohner-Porsche, Cisitalia…) : la liste porte le nom de sa marque principale.
const listeDe = c => c.liste || 'porsche'; // les cartes d'avant le champ « liste » sont toutes dans la liste Porsche
// Les listes multi-marques portent le nom de leur pays (Isaac, Claude IA).
const NOMS_LISTE = {france: 'France', italie: 'Italie'};
const nomListe = l => { if (NOMS_LISTE[l]) return NOMS_LISTE[l]; const n = {}; toutes.filter(c => listeDe(c) === l).forEach(c => { n[c.marque] = (n[c.marque] || 0) + 1; }); return Object.entries(n).sort((a, b) => b[1] - a[1])[0][0]; };
const MARQUES = [...new Set(toutes.map(listeDe))].map(l => [l, nomListe(l)]).sort((a, b) => a[1].localeCompare(b[1], 'fr'));
const demandee = (new URLSearchParams(location.search).get('marque') || '').replace(/[^a-z0-9_-]/g, '');
const marque = MARQUES.some(([s]) => s === demandee) ? demandee : MARQUES[0][0];
const CLE = 'bolidex-choix-photos-' + marque;
const menu = document.getElementById('marque');
menu.innerHTML = MARQUES.map(([s, nom]) => `<option value="${s}"${s === marque ? ' selected' : ''}>${nom.replace(/[&<>"']/g, '')} (${toutes.filter(c => listeDe(c) === s).length})</option>`).join('');
menu.addEventListener('change', () => { location.search = '?marque=' + menu.value; });

const esc = s => String(s ?? '').replace(/[&<>"']/g, ch => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[ch]));
const couleur = n => n >= 75 ? '#7ee0a1' : n >= 55 ? '#e8c66a' : n >= 35 ? '#f0a35e' : '#ef7a7a';

const cartes = toutes.filter(c => listeDe(c) === marque);
let candidats = {};
try {
  const r = await fetch(`./data/candidats/${marque}.json`, {cache: 'no-store'});
  if (r.ok) candidats = await r.json();
} catch (e) { /* pas encore de candidates : on affiche les photos actuelles */ }

let choix = {}, remarques = {};
try { choix = JSON.parse(localStorage.getItem(CLE) || '{}'); } catch (e) {}
try { remarques = JSON.parse(localStorage.getItem(CLE + '-remarques') || '{}'); } catch (e) {}
// Case « vue », la même que dans la page Vérification (mêmes cases enregistrées dans le navigateur) :
// cochée, la carte part avec l'envoi comme validée (publiée dans le jeu, photo figée) ; décochée alors
// qu'elle était validée, elle sort du jeu. Une photo choisie et la case cochée partent dans le même envoi.
// Les cartes déjà validées dans le dépôt sont cochées d'office. (Isaac, Claude IA)
let vus = new Set();
try { vus = new Set(JSON.parse(localStorage.getItem('bolidex-vus-' + marque) || '[]')); } catch (e) {}
cartes.forEach(c => { if (c.validee) vus.add(c.id); });
const sauverVus = () => { try { localStorage.setItem('bolidex-vus-' + marque, JSON.stringify([...vus])); } catch (e) {} };
let masquerVus = false;
try { masquerVus = localStorage.getItem('bolidex-masquer-vus') === '1'; } catch (e) {}
// Vues pas encore enregistrées dans le dépôt : elles partent avec le prochain envoi.
const aValider = () => cartes.filter(c => vus.has(c.id) && !c.validee).map(c => c.id);
const aRetirer = () => cartes.filter(c => !vus.has(c.id) && c.validee).map(c => c.id);
const sauver = () => { try { localStorage.setItem(CLE, JSON.stringify(choix)); localStorage.setItem(CLE + '-remarques', JSON.stringify(remarques)); } catch (e) {} };
const nbEnvois = () => new Set([...Object.keys(choix), ...Object.keys(remarques), ...aValider(), ...aRetirer()]).size;

// Doublons : même fichier, ou photo presque identique (empreinte visuelle proche).
const nomFichier = c => decodeURIComponent((c.sources?.image || '').split('File:').pop()).replace(/_/g, ' ');
const dist = (a, b) => { let x = BigInt('0x' + a) ^ BigInt('0x' + b), n = 0; while (x) { n += Number(x & 1n); x >>= 1n; } return n; };
const empreinteDe = (id, v) => v === 'aucune' ? null : v === 'garder' ? toutes.find(c => c.id === id)?.empreinte_photo
  : (candidats[id] || []).find(k => 'File:' + k.fichier === v)?.empreinte;
function doublon(id, v) {
  if (v === 'aucune') return null;
  const fichier = v === 'garder' ? nomFichier(toutes.find(c => c.id === id) || {}) : v.slice(5);
  const emp = empreinteDe(id, v);
  for (const c of toutes) {
    if (c.id === id) continue;
    const enAttente = choix[c.id];
    const sienne = enAttente === 'aucune' ? null : enAttente && enAttente !== 'garder' ? enAttente.slice(5) : (c.image ? nomFichier(c) : null);
    const sienneEmp = enAttente ? empreinteDe(c.id, enAttente) : c.empreinte_photo;
    if ((sienne && sienne === fichier) || (emp && sienneEmp && dist(emp, sienneEmp) < 10)) return c.nom;
  }
  return null;
}

let filtre = 'verifier';
const champRecherche = document.getElementById('recherche');
const sansAccents = t => String(t || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
champRecherche.addEventListener('input', () => rendre());
const liste = document.getElementById('list');
const envoyer = document.getElementById('send');

// Aperçu au format de la carte : la photo est montrée recadrée exactement comme le robot le fera
// (même calcul que fenetre() dans scripts/ia_photos.py). Ajouté par Claude (IA) : sur la 375 F1,
// la miniature entière semblait bonne mais le recadrage se centrait sur un camion du fond.
const RATIO = 330 / 204;
function recadrer(img) {
  const b = JSON.parse(img.dataset.boite || 'null'), W = img.naturalWidth, H = img.naturalHeight;
  if (!b || !W) return;
  const cx = (b[0] + b[2]) / 2, cy = (b[1] + b[3]) / 2;
  let cw = Math.max((b[2] - b[0]) / 0.78, (b[3] - b[1]) / 0.70 * RATIO, 600);
  cw = Math.min(cw, W, H * RATIO);
  const ch = cw / RATIO;
  const x0 = Math.min(Math.max(0, cx - cw / 2), W - cw), y0 = Math.min(Math.max(0, cy - ch / 2 - 0.04 * ch), H - ch);
  Object.assign(img.style, {objectFit: 'fill', inset: 'auto', width: W / cw * 100 + '%', height: H / ch * 100 + '%',
    left: -x0 / cw * 100 + '%', top: -y0 / ch * 100 + '%'});
}
window.recadrer = recadrer;
function option(id, valeur, img, note, titre, texte, credit, boite) {
  const on = choix[id] === valeur;
  if (valeur === 'aucune') return `<button type="button" class="opt vide" data-id="${esc(id)}" data-v="aucune" aria-pressed="${on}">
<div class="img">Pas de photo<span class="pick">Choisi</span></div>
<div class="txt">Aucune photo ne montre le bon modèle : la carte reste sans photo.</div></button>`;
  const deja = doublon(id, valeur);
  if (deja) texte = `⚠ Déjà utilisée pour ${deja} · ${texte}`;
  return `<button type="button" class="opt" data-id="${esc(id)}" data-v="${esc(valeur)}" aria-pressed="${on}">
<div class="img">${img ? `<img src="${esc(img)}" alt="" loading="lazy"${boite ? ` data-boite="${esc(JSON.stringify(boite))}" onload="recadrer(this)"` : ''}>` : ''}${note != null ? `<span class="note" style="background:${couleur(note)}">${note}</span>` : ''}${titre ? `<span class="tag">${esc(titre)}</span>` : ''}<span class="pick">Choisie</span></div>
<div class="txt${texte.startsWith('⚠') ? ' warn' : ''}">${esc(texte)}${credit ? `<span class="cr">${esc(credit)}</span>` : ''}</div></button>`;
}

function rendre() {
  // Une recherche cherche dans toutes les cartes de la marque, quel que soit le filtre : pratique pour revenir sur un choix.
  const q = sansAccents(champRecherche.value.trim());
  const vues = cartes.filter(c => q ? sansAccents([c.nom, c.modele, c.code, c.id, String(c.num).padStart(3, '0')].join(' ')).includes(q)
    : (masquerVus && vus.has(c.id)) ? false
    : filtre === 'toutes' ? true : filtre === 'sans' ? !c.image : ((!c.image && c.image_choix !== 'aucune') || c.image_a_verifier));
  liste.innerHTML = vues.length ? vues.map(c => {
    const cands = (candidats[c.id] || []);
    const actuelle = c.image ? option(c.id, 'garder', c.image, c.note_photo ?? null, 'Actuelle',
      'Garder cette photo', c.credit_image?.auteur ? `Photo : ${c.credit_image.auteur}` : '') : '';
    const autres = cands.map(k => option(c.id, 'File:' + k.fichier, k.miniature, k.note, k.qualite ? 'Qualité' : '',
      (k.raisons || []).join(' · '), `${k.auteur || 'Auteur inconnu'} · ${k.licence}`, k.boite)).join('');
    return `<section class="car"><h2>${esc(c.nom)} <label class="vue-c"><input type="checkbox" data-vu="${esc(c.id)}"${vus.has(c.id) ? ' checked' : ''}> vue</label> <small>N° ${String(c.num).padStart(3, '0')} · ${esc(c.marque || '')} · ${c.debut ?? ''}</small></h2>
<div class="row">${actuelle}${autres}${option(c.id, 'aucune')}</div>
${!cands.length ? '<p class="none">Pas encore de candidates : lance le robot « Chercher les photos ».</p>' : ''}
<label class="rem"><span>Remarque pour Claude (facultatif)</span><input type="text" data-rem="${esc(c.id)}" value="${esc(remarques[c.id] || '')}" placeholder="ex. mauvaise génération, recadrer plus large…"></label></section>`;
  }).join('') : (champRecherche.value.trim() ? '<p class="none">Aucune voiture ne correspond à cette recherche.</p>' : '<p class="none">Rien à vérifier pour cette marque.</p>');
  const n = nbEnvois();
  envoyer.disabled = !n;
  envoyer.textContent = n ? `Envoyer mes choix (${n})` : 'Envoyer mes choix';
}

liste.addEventListener('click', e => {
  const b = e.target.closest('.opt');
  if (!b) return;
  const {id, v} = b.dataset;
  if (choix[id] === v) delete choix[id];
  else {
    const deja = doublon(id, v);
    if (deja && !confirm(`Cette photo est déjà utilisée pour « ${deja} ». La prendre quand même ? Elle apparaîtrait sur deux cartes.`)) return;
    choix[id] = v;
  }
  sauver(); rendre();
});
liste.addEventListener('change', e => {
  const vu = e.target.closest('input[data-vu]');
  if (vu) { if (vu.checked) vus.add(vu.dataset.vu); else vus.delete(vu.dataset.vu); sauverVus(); rendre(); return; }
  const champ = e.target.closest('input[data-rem]');
  if (!champ) return;
  const t = champ.value.trim().replace(/\s+/g, ' ').slice(0, 1000);
  if (t) remarques[champ.dataset.rem] = t; else delete remarques[champ.dataset.rem];
  sauver(); rendre();
});
document.querySelectorAll('.filters button[data-f]').forEach(b => b.addEventListener('click', () => {
  filtre = b.dataset.f;
  document.querySelectorAll('.filters button[data-f]').forEach(x => x.setAttribute('aria-pressed', String(x === b)));
  rendre();
}));
const boutonVus = document.getElementById('masquer-vus');
boutonVus.setAttribute('aria-pressed', String(masquerVus));
boutonVus.addEventListener('click', () => {
  masquerVus = !masquerVus;
  boutonVus.setAttribute('aria-pressed', String(masquerVus));
  try { localStorage.setItem('bolidex-masquer-vus', masquerVus ? '1' : '0'); } catch (e) {}
  rendre();
});
document.getElementById('clear').addEventListener('click', () => {
  if (!nbEnvois() || confirm('Effacer tous tes choix et remarques en attente ?')) { choix = {}; remarques = {}; sauver(); rendre(); }
});
envoyer.addEventListener('click', () => {
  const ids = [...new Set([...Object.keys(choix), ...Object.keys(remarques), ...aValider(), ...aRetirer()])];
  // La photo d'abord, puis la validation : le robot fige alors la nouvelle photo.
  const lignes = ids.map(id => {
    const c = cartes.find(x => x.id === id) || {}, l = [];
    if (choix[id]) l.push(`- ${id} : ${choix[id]}`);
    if (vus.has(id) && !c.validee) l.push(`- ${id} : validee`);
    if (!vus.has(id) && c.validee) l.push(`- ${id} : retiree`);
    if (!l.length) l.push(`- ${id} : (pas de changement)`);
    return l.join('\n') + (remarques[id] ? `\n  remarque : ${remarques[id]}` : '');
  });
  const corps = `<!-- bolidex-choix marque=${marque} -->\nChoix faits dans la page de choix des photos.\n\n${lignes.join('\n')}\n`;
  const url = `https://github.com/${DEPOT}/issues/new?title=${encodeURIComponent(`Choix de photos (${marque})`)}&body=${encodeURIComponent(corps)}`;
  window.open(url, '_blank', 'noopener');
  if (confirm('La demande GitHub est ouverte dans un nouvel onglet. Une fois que tu l\'as créée (bouton « Create »), effacer les choix ici ?')) {
    choix = {}; remarques = {}; sauver(); rendre();
  }
});
rendre();
