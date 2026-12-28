// Bolidex : le tirage des paquets, « rejouable ». (Isaac Coffe et Claude, décembre 2026)
//
// Tout le hasard d'un paquet vient d'un seul nombre, le « dé » : les marques du jour, le paquet spécial ou
// légendaire, les cartes et la carte secrète. Avec le même dé, le même catalogue et la même collection,
// on obtient toujours exactement le même paquet. Le serveur s'en sert pour refaire chaque tirage et
// vérifier qu'il n'a pas été truqué (étape 2 du plan « Amis et échanges »).
//
// Ce fichier ne dépend de rien d'autre : il marche dans l'appli (objet global TIRAGE) et sur le serveur
// (Supabase, en JavaScript). Ne pas utiliser Math.random ici : tout doit venir du dé.
'use strict';
(function (racine) {
  const REGLES = {
    cartes: 5,                    // cartes d'un paquet ordinaire
    poids: {com: 1, peu: 0.8, rare: 0.55, ultra: 0.35, leg: 0.2}, // poids PAR CARTE selon le niveau
    rares: ['rare', 'ultra', 'leg'], // au moins une de ces cartes par paquet, tant qu'il en reste
    secret: 1 / 150,              // une carte secrète remplace la moins rare, environ 1 paquet sur 150
    legende: 1 / 40,              // paquet légendaire proposé (1 carte légendaire)
    special: {chance: 1 / 6, cartes: 5, min: 10}, // paquet spécial proposé, 5 cartes d'une catégorie (3 avant le 28/12/2026, Isaac)
    marqueMin: 50                 // marques du jour : seulement les marques d'au moins 50 cartes en jeu
  };
  // Filtres des paquets spéciaux (liste choisie par Isaac). Les noms et les fonds sont dans l'appli.
  const FILTRES = {
    gt: c => c.course === 'GT/Endurance',
    rallye: c => c.course === 'Rallye',
    raid: c => c.course === 'Rallye-raid',
    mono: c => c.course === 'Formule 1' || c.course === 'Formule E',
    supercar: c => c.cat === 'Supercar',
    gtroute: c => c.cat === 'Grand tourisme',
    concept: c => c.cat === 'Concept',
    citadine: c => c.cat === 'Citadine',
    berline: c => c.cat === 'Berline',
    suv: c => c.cat === 'SUV',
    monospace: c => c.cat === 'Monospace',
    utilitaire: c => c.cat === 'Utilitaire',
    curiosite: c => c.cat === 'Curiosité',
    prestige: c => (c.etiq || []).includes('prestige'),
    record: c => (c.etiq || []).includes('record'),
    toutterrain: c => (c.etiq || []).includes('tout-terrain'),
    electrique: c => c.energie === 'Électrique',
    hybride: c => c.energie === 'Hybride',
    cabriolet: c => ['Cabriolet', 'Roadster', 'Targa', 'Barquette'].includes(c.carro),
    ancienne: c => c.debut < 1950,
    allemagne: c => c.pays === 'Allemagne',
    france: c => c.pays === 'France',
    italie: c => c.pays === 'Italie',
    usa: c => c.pays === 'États-Unis',
    japon: c => c.pays === 'Japon',
    chine: c => c.pays === 'Chine',
    ru: c => c.pays === 'Royaume-Uni',
    coree: c => c.pays === 'Corée du Sud',
    suede: c => c.pays === 'Suède',
    legende: c => c.rar === 'leg'
  };
  const nbCartes = theme => theme === 'legende' ? 1 : theme ? REGLES.special.cartes : REGLES.cartes;
  const ORDRE = {com: 0, peu: 1, rare: 2, ultra: 3, leg: 4, secret: 5};

  // Générateur de hasard « mulberry32 » : à partir d'un nombre entier, une suite fixe de nombres entre 0 et 1.
  function hasard(graine) {
    let a = graine >>> 0;
    return () => {
      a = (a + 0x6D2B79F5) >>> 0;
      let t = a;
      t = Math.imul(t ^ (t >>> 15), t | 1);
      t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }
  // Deux suites séparées : l'offre (ce qu'on propose) et les cartes. Le choix du joueur ne décale pas les cartes.
  const flux = de => ({offre: hasard(de ^ 0x5bd1e995), cartes: hasard(de ^ 0x9e3779b9)});

  // Cartes que le joueur peut encore gagner (validées, pas secrètes, pas déjà possédées).
  const reserve = (cartes, possedees, marque = '') =>
    cartes.filter(c => c.validee && c.rar !== 'secret' && !possedees.has(c.id) && (!marque || c.marque === marque));

  function tirer(r, pool, niveaux) {
    const cand = niveaux ? pool.filter(c => niveaux.includes(c.rar)) : pool;
    if (!cand.length) return null;
    let x = r() * cand.reduce((t, c) => t + REGLES.poids[c.rar], 0);
    return cand.find(c => (x -= REGLES.poids[c.rar]) < 0) || cand[cand.length - 1];
  }

  // Ce qu'on propose avant d'ouvrir le paquet n° « de » :
  // - premier paquet du jour : jusqu'à 3 marques (et un paquet surprise s'il y en a moins de 3) ;
  // - sinon, parfois un choix « surprise » ou « paquet spécial / légendaire » ;
  // - sinon, un paquet surprise sans choix.
  // Renvoie {type: 'marques' | 'special' | 'aucun', choix: [{marque, theme}, …]}.
  function offre(cartes, possedees, de, premierDuJour) {
    const r = flux(de).offre;
    const tous = reserve(cartes, possedees);
    // On tire toujours les mêmes nombres, dans le même ordre, quoi qu'il arrive : le tirage reste rejouable.
    const melange = Array.from({length: 64}, () => r());
    const tLeg = r(), tSpe = r(), tTheme = r();
    if (premierDuJour) {
      const n = {};
      cartes.forEach(c => { if (c.validee) n[c.marque] = (n[c.marque] || 0) + 1; });
      const ok = Object.keys(n).sort().filter(m => n[m] >= REGLES.marqueMin && reserve(cartes, possedees, m).length >= REGLES.cartes);
      for (let i = ok.length - 1; i > 0; i--) { const j = Math.floor(melange[i % 64] * (i + 1)); [ok[i], ok[j]] = [ok[j], ok[i]]; }
      const ms = ok.slice(0, 3);
      if (ms.length) {
        const choix = ms.map(m => ({marque: m, theme: ''}));
        if (ms.length < 3 && tous.length >= REGLES.cartes) choix.push({marque: '', theme: ''});
        return {type: 'marques', choix};
      }
    }
    const legOk = tous.some(FILTRES.legende);
    const themes = Object.keys(FILTRES).filter(k => k !== 'legende'
      && cartes.filter(c => c.validee && FILTRES[k](c)).length >= REGLES.special.min
      && tous.filter(FILTRES[k]).length >= REGLES.special.cartes);
    let theme = '';
    if (legOk && tLeg < REGLES.legende) theme = 'legende';
    else if (themes.length && tSpe < REGLES.special.chance) theme = themes[Math.floor(tTheme * themes.length)];
    if (theme) return {type: 'special', choix: [{marque: '', theme: ''}, {marque: '', theme}]};
    return {type: 'aucun', choix: [{marque: '', theme: ''}]};
  }

  // Les cartes du paquet, une fois le choix fait. Renvoie la liste des cartes, la plus rare à la fin.
  function paquet(cartes, possedees, de, choix = {marque: '', theme: ''}) {
    const r = flux(de).cartes;
    const pool = reserve(cartes, possedees, choix.marque).filter(c => !choix.theme || FILTRES[choix.theme](c));
    const out = [], n = nbCartes(choix.theme);
    for (let i = 0; i < n && pool.length; i++) {
      const c = tirer(r, pool); if (!c) break; out.push(c); pool.splice(pool.indexOf(c), 1);
    }
    // Au moins une rare ou mieux par paquet, tant qu'il en reste à découvrir.
    const tRare = r();
    if (out.length && !out.some(c => REGLES.rares.includes(c.rar))) {
      const cand = pool.filter(c => REGLES.rares.includes(c.rar));
      if (cand.length) {
        let x = tRare * cand.reduce((t, c) => t + REGLES.poids[c.rar], 0);
        out[out.length - 1] = cand.find(c => (x -= REGLES.poids[c.rar]) < 0) || cand[cand.length - 1];
      }
    }
    // Carte secrète : remplace la moins rare, environ 1 paquet sur 150.
    const tSec = r(), tLaquelle = r();
    const sec = cartes.filter(c => c.validee && c.rar === 'secret' && !possedees.has(c.id));
    if (out.length && sec.length && tSec < REGLES.secret) {
      out.sort((a, b) => ORDRE[a.rar] - ORDRE[b.rar]);
      out[0] = sec[Math.floor(tLaquelle * sec.length)];
    }
    return out.sort((a, b) => ORDRE[a.rar] - ORDRE[b.rar]);
  }

  // Un dé au hasard (32 bits). Dans l'appli, c'est le serveur qui les fournira (étape 2) ; en attendant
  // et en mode test, le téléphone en lance un lui-même.
  const nouveauDe = () => {
    const t = new Uint32Array(1);
    (racine.crypto || globalThis.crypto).getRandomValues(t);
    return t[0];
  };

  // Le catalogue réduit aux seuls champs dont le tirage a besoin, dans l'ordre du fichier (l'ordre compte).
  // Le serveur garde chaque version vue, pour refaire un tirage fait avec un catalogue un peu ancien.
  const CHAMPS = ['id', 'validee', 'rar', 'marque', 'course', 'cat', 'etiq', 'energie', 'carro', 'debut', 'pays'];
  const alleger = cartes => cartes.map(c => {
    const o = {};
    CHAMPS.forEach(k => { if (c[k] !== undefined && c[k] !== '' && c[k] !== null && c[k] !== false) o[k] = c[k]; });
    return o;
  });
  // Empreinte (SHA-256) du catalogue allégé : deux catalogues qui donnent les mêmes tirages ont la même empreinte.
  async function empreinte(cartes) {
    const texte = JSON.stringify(alleger(cartes).map(c => CHAMPS.map(k => c[k] === undefined ? null : c[k])));
    const h = await (racine.crypto || globalThis.crypto).subtle.digest('SHA-256', new TextEncoder().encode(texte));
    return Array.from(new Uint8Array(h), b => b.toString(16).padStart(2, '0')).join('');
  }

  const TIRAGE = {REGLES, FILTRES, nbCartes, hasard, reserve, offre, paquet, nouveauDe, alleger, empreinte};
  if (typeof module === 'object' && module.exports) module.exports = TIRAGE;
  racine.TIRAGE = TIRAGE;
})(typeof globalThis !== 'undefined' ? globalThis : this);
