// Page de choix des photos : affiche la photo actuelle et les candidates notées par l'IA,
// garde tes choix dans ce navigateur, puis les envoie sous forme de demande (issue) GitHub.
const DEPOT = 'Isaac-coffe/Bolidex';
const marque = (new URLSearchParams(location.search).get('marque') || 'porsche').replace(/[^a-z0-9_-]/g, '');
const CLE = 'bolidex-choix-photos-' + marque;

const esc = s => String(s ?? '').replace(/[&<>"']/g, ch => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[ch]));
const couleur = n => n >= 75 ? '#7ee0a1' : n >= 55 ? '#e8c66a' : n >= 35 ? '#f0a35e' : '#ef7a7a';

const cartes = await (await fetch('./data/cartes.json', {cache: 'no-store'})).json();
let candidats = {};
try {
  const r = await fetch(`./data/candidats/${marque}.json`, {cache: 'no-store'});
  if (r.ok) candidats = await r.json();
} catch (e) { /* pas encore de candidates : on affiche les photos actuelles */ }

let choix = {};
try { choix = JSON.parse(localStorage.getItem(CLE) || '{}'); } catch (e) {}
const sauver = () => { try { localStorage.setItem(CLE, JSON.stringify(choix)); } catch (e) {} };

let filtre = 'verifier';
const liste = document.getElementById('list');
const envoyer = document.getElementById('send');

function option(id, valeur, img, note, titre, texte, credit) {
  const on = choix[id] === valeur;
  return `<button type="button" class="opt" data-id="${esc(id)}" data-v="${esc(valeur)}" aria-pressed="${on}">
<div class="img">${img ? `<img src="${esc(img)}" alt="" loading="lazy">` : ''}${note != null ? `<span class="note" style="background:${couleur(note)}">${note}</span>` : ''}${titre ? `<span class="tag">${esc(titre)}</span>` : ''}<span class="pick">Choisie</span></div>
<div class="txt">${esc(texte)}${credit ? `<span class="cr">${esc(credit)}</span>` : ''}</div></button>`;
}

function rendre() {
  const vues = cartes.map((c, i) => ({...c, num: i + 1})).filter(c =>
    filtre === 'toutes' ? true : filtre === 'sans' ? !c.image : (!c.image || c.image_a_verifier));
  liste.innerHTML = vues.length ? vues.map(c => {
    const cands = (candidats[c.id] || []);
    const actuelle = c.image ? option(c.id, 'garder', c.image, c.note_photo ?? null, 'Actuelle',
      'Garder cette photo', c.credit_image?.auteur ? `Photo : ${c.credit_image.auteur}` : '') : '';
    const autres = cands.map(k => option(c.id, 'File:' + k.fichier, k.miniature, k.note, k.qualite ? 'Qualité' : '',
      (k.raisons || []).join(' · '), `${k.auteur || 'Auteur inconnu'} · ${k.licence}`)).join('');
    return `<section class="car"><h2>${esc(c.nom)} <small>N° ${String(c.num).padStart(3, '0')} · ${esc(c.marque || '')} · ${c.debut ?? ''}</small></h2>
<div class="row">${actuelle}${autres || (c.image ? '' : '')}</div>
${!cands.length ? '<p class="none">Pas encore de candidates : lance le robot « Chercher les photos ».</p>' : ''}</section>`;
  }).join('') : '<p class="none">Rien à vérifier ici.</p>';
  const n = Object.keys(choix).length;
  envoyer.disabled = !n;
  envoyer.textContent = n ? `Envoyer mes choix (${n})` : 'Envoyer mes choix';
}

liste.addEventListener('click', e => {
  const b = e.target.closest('.opt');
  if (!b) return;
  const {id, v} = b.dataset;
  if (choix[id] === v) delete choix[id]; else choix[id] = v;
  sauver(); rendre();
});
document.querySelectorAll('.filters button').forEach(b => b.addEventListener('click', () => {
  filtre = b.dataset.f;
  document.querySelectorAll('.filters button').forEach(x => x.setAttribute('aria-pressed', String(x === b)));
  rendre();
}));
document.getElementById('clear').addEventListener('click', () => {
  if (!Object.keys(choix).length || confirm('Effacer tous tes choix en attente ?')) { choix = {}; sauver(); rendre(); }
});
envoyer.addEventListener('click', () => {
  const lignes = Object.entries(choix).map(([id, v]) => `- ${id} : ${v}`);
  const corps = `<!-- bolidex-choix marque=${marque} -->\nChoix faits dans la page de choix des photos.\n\n${lignes.join('\n')}\n`;
  const url = `https://github.com/${DEPOT}/issues/new?title=${encodeURIComponent(`Choix de photos (${marque})`)}&body=${encodeURIComponent(corps)}`;
  window.open(url, '_blank', 'noopener');
  if (confirm('La demande GitHub est ouverte dans un nouvel onglet. Une fois que tu l\'as créée (bouton « Create »), effacer les choix ici ?')) {
    choix = {}; sauver(); rendre();
  }
});
rendre();
