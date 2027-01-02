// Bolidex : la fonction « des » du serveur (Supabase Edge Function). (Isaac Coffe et Claude, 27/12/2026)
// Paquets offerts du parrainage ajoutés le 29/12/2026 (migration 0017).
//
// L'appli l'appelle à chaque retour du réseau avec les paquets ouverts depuis la dernière fois.
// Pour chaque paquet, elle refait le tirage avec le même dé grâce à js/tirage.js (copié ici tel quel au
// déploiement : supabase/functions/des/tirage.js doit rester identique à js/tirage.js), vérifie le rythme
// des paquets avec l'horloge du serveur, puis enregistre les cartes acceptées. Elle renvoie aussi de quoi
// avoir 40 dés d'avance, et l'état de la réserve.
//
// La clé « service role » n'apparaît nulle part : Supabase la fournit à la fonction elle-même.
import { createClient } from 'jsr:@supabase/supabase-js@2';
import './tirage.js';

// deno-lint-ignore no-explicit-any
const T = (globalThis as any).TIRAGE;
const PAQUET = {delai: 30 * 60e3, max: 3};   // 1 paquet toutes les 30 minutes, réserve de 3 (comme l'appli)
const AVANCE = 40;                            // dés donnés d'avance (décision d'Isaac)
const MARGE = 5 * 60e3;                       // tolérance sur les horloges (5 minutes)
const CATALOGUE_EN_LIGNE = 'https://isaac-coffe.github.io/Bolidex/data/cartes.json';

const ENTETES = {
  'Access-Control-Allow-Origin': '*',
  'Access-Control-Allow-Headers': 'authorization, apikey, content-type, x-client-info',
  'Access-Control-Allow-Methods': 'POST, OPTIONS',
  'Content-Type': 'application/json'
};
const reponse = (corps: unknown, statut = 200) => new Response(JSON.stringify(corps), {status: statut, headers: ENTETES});
const erreur = (code: string, statut = 400) => reponse({message: code}, statut);

const admin = createClient(Deno.env.get('SUPABASE_URL')!, Deno.env.get('SUPABASE_SERVICE_ROLE_KEY')!, {auth: {persistSession: false}});

// Session de l'appareil (dans le jeton de connexion, déjà vérifié par Supabase avant d'arriver ici).
function sessionDuJeton(jeton: string): string | null {
  try { return JSON.parse(atob(jeton.split('.')[1].replace(/-/g, '+').replace(/_/g, '/'))).session_id || null; }
  catch { return null; }
}

// La réserve de paquets, comme majStock() dans l'appli.
type Reserve = {n: number, prochain: number | null};
function remplir(r: Reserve, t: number) {
  if (r.n >= PAQUET.max) { r.n = PAQUET.max; r.prochain = null; }
  else if (!r.prochain) r.prochain = t + PAQUET.delai;
  while (r.n < PAQUET.max && r.prochain && t >= r.prochain) {
    r.n++; r.prochain = r.n < PAQUET.max ? r.prochain + PAQUET.delai : null;
  }
}

// Catalogue utilisé par le téléphone : déjà connu, ou la version en ligne si c'est elle.
// deno-lint-ignore no-explicit-any
async function catalogue(empreinte: string): Promise<any[] | null> {
  const {data} = await admin.from('catalogues').select('cartes').eq('empreinte', empreinte).maybeSingle();
  if (data) return data.cartes;
  const rep = await fetch(CATALOGUE_EN_LIGNE, {cache: 'no-store'});
  if (!rep.ok) return null;
  const cartes = T.alleger(await rep.json());
  const e = await T.empreinte(cartes);
  await admin.rpc('garder_catalogue', {p_empreinte: e, p_cartes: cartes});
  return e === empreinte ? cartes : null;
}

const memeListe = (a: string[], b: string[]) => a.length === b.length && [...a].sort().join('|') === [...b].sort().join('|');
// Le jour (date du téléphone) doit être plausible pour cette heure, quel que soit le fuseau (−12 h à +14 h).
function jourPlausible(jour: string, t: number) {
  const j = Date.parse(jour + 'T00:00:00Z');
  return !isNaN(j) && t >= j - 14 * 3600e3 && t < j + 36 * 3600e3;
}

Deno.serve(async (req) => {
  if (req.method === 'OPTIONS') return new Response('ok', {headers: ENTETES});
  if (req.method !== 'POST') return erreur('methode', 405);
  const jeton = (req.headers.get('Authorization') || '').replace(/^Bearer /, '');
  const {data: u} = await admin.auth.getUser(jeton);
  const joueur = u?.user?.id, session = sessionDuJeton(jeton);
  if (!joueur || !session) return erreur('non_connecte', 401);
  // Avant la sortie du jeu, seuls les comptes administrateurs jouent (migration 0019). Claude (IA), 30/12/2026.
  const {data: ouvert} = await admin.rpc('jeu_ouvert_pour', {p_joueur: joueur});
  if (ouvert !== true) return erreur('jeu_ferme', 403);

  // deno-lint-ignore no-explicit-any
  let corps: any;
  try { corps = await req.json(); } catch { return erreur('demande_illisible'); }
  const maintenant = Date.now();
  const decalage = Number.isFinite(corps.maintenant) ? maintenant - corps.maintenant : 0; // horloge du téléphone → serveur
  // deno-lint-ignore no-explicit-any
  const liste: any[] = (Array.isArray(corps.paquets) ? corps.paquets : []).slice(0, AVANCE);
  // Les paquets sont refaits dans l'ordre où le téléphone les a ouverts. Sans paquet offert, c'est l'ordre des
  // numéros de dés (comme avant) ; un paquet offert (parrainage) garde sa place dans la liste du téléphone.
  // deno-lint-ignore no-explicit-any
  const rapports = liste.some((p: any) => p && p.cadeau) ? liste : liste.sort((a: any, b: any) => a.numero - b.numero);

  const {data: etat, error} = await admin.rpc('etat_des', {p_joueur: joueur});
  if (error || !etat) return erreur('pas_de_pseudo');
  if (etat.session_active && etat.session_active !== session) return erreur('autre_appareil', 409);

  const reserve: Reserve = {n: etat.paquets_n, prochain: etat.paquets_prochain ? Date.parse(etat.paquets_prochain) : null};
  let tPrec = Date.parse(etat.paquets_maj) - MARGE, jourChoix: string | null = etat.jour_choix;
  // Les tirages sont refaits avec la liste du téléphone : sa collection au dernier passage, plus les cartes
  // qu'il attend d'un échange en cours (étape 4). Un échange accepté par un ami pendant que le téléphone
  // était hors ligne ne change donc pas le tirage, et aucun doublon n'est possible.
  const possedees = new Set<string>(etat.vue ?? etat.cartes);
  // deno-lint-ignore no-explicit-any
  const libres = new Map<number, any>(etat.des.filter((d: any) => d.session === session).map((d: any) => [d.numero, d]));
  // deno-lint-ignore no-explicit-any
  const resultats: any[] = [];
  let cartesCat: unknown[] | null = null;
  if (rapports.length) {
    cartesCat = await catalogue(String(corps.empreinte || ''));
    if (!cartesCat) return erreur('catalogue_inconnu', 409); // le téléphone réessaiera après sa mise à jour
  }

  // Paquets offerts pas encore ouverts (parrainage) : un dé à part, qui tire une carte légendaire.
  // deno-lint-ignore no-explicit-any
  const cadeaux = new Map<number, any>((etat.cadeaux ?? []).map((k: any) => [Number(k.id), k]));
  const LEGENDE = {marque: '', theme: 'legende'};

  for (const p of rapports) {
    if (p.cadeau) {
      const k = cadeaux.get(Number(p.cadeau));
      if (!k) continue; // inconnu ou déjà ouvert : ignoré
      cadeaux.delete(Number(p.cadeau));
      const t = Number(p.ouvert_le) + decalage;
      const res = {cadeau: Number(p.cadeau), numero: p.numero, statut: 'refuse', motif: '',
        ouvert_le: new Date(Math.min(Number.isFinite(t) ? t : maintenant, maintenant)).toISOString(), cartes: [] as string[]};
      if (!Number.isFinite(t) || t > maintenant + MARGE) res.motif = 'heure';
      else {
        // deno-lint-ignore no-explicit-any
        const attendues = T.paquet(cartesCat, possedees, k.valeur, LEGENDE).map((c: any) => c.id);
        if (!attendues.length || !memeListe(attendues, (p.cartes || []).map(String))) res.motif = 'cartes';
        else { res.statut = 'accepte'; res.cartes = attendues; attendues.forEach((id: string) => possedees.add(id)); }
      }
      resultats.push(res);
      continue;
    }
    const de = libres.get(p.numero);
    if (!de) continue; // dé inconnu, déjà rendu ou d'un autre appareil : ignoré
    libres.delete(p.numero);
    const t = Number(p.ouvert_le) + decalage;
    const choix = {marque: String(p.choix?.marque || ''), theme: String(p.choix?.theme || '')};
    const jour = String(p.jour || '');
    const premier = !!p.premier;
    const res = {numero: p.numero, statut: 'refuse', motif: '', ouvert_le: new Date(Math.min(t, maintenant)).toISOString(),
      choix: {...choix, premier, jour}, cartes: [] as string[]};
    // 1. L'heure : ni dans le futur, ni avant le paquet précédent.
    if (!Number.isFinite(t) || t > maintenant + MARGE || t < tPrec) res.motif = 'heure';
    // 2. Le rythme : il faut un paquet dans la réserve à ce moment-là.
    if (!res.motif) { remplir(reserve, t); if (reserve.n < 1) res.motif = 'trop_tot'; }
    // 3. Le paquet à marques : une fois par jour.
    if (!res.motif && premier && (!jourPlausible(jour, t) || jour === jourChoix)) res.motif = 'jour';
    // 4. Le tirage, refait avec le même dé : le choix doit avoir été proposé, et les cartes être les mêmes.
    if (!res.motif) {
      // Les paquets spéciaux sont passés de 3 à 5 cartes le 28/12/2026 (Isaac) : un paquet ouvert avant la
      // mise à jour de l'appli est vérifié avec l'ancienne règle s'il ne correspond pas à la nouvelle.
      const ancienne = <R>(f: () => R): R => { const n = T.REGLES.special.cartes; T.REGLES.special.cartes = 3; try { return f(); } finally { T.REGLES.special.cartes = n; } };
      // deno-lint-ignore no-explicit-any
      const propose = (o: any) => o.choix.some((c: any) => c.marque === choix.marque && c.theme === choix.theme);
      const o = T.offre(cartesCat, possedees, de.valeur, premier);
      if (!propose(o) && !(choix.theme && propose(ancienne(() => T.offre(cartesCat, possedees, de.valeur, premier))))) res.motif = 'choix';
      else {
        // deno-lint-ignore no-explicit-any
        let attendues = T.paquet(cartesCat, possedees, de.valeur, choix).map((c: any) => c.id);
        if (!memeListe(attendues, (p.cartes || []).map(String)) && choix.theme && choix.theme !== 'legende')
          // deno-lint-ignore no-explicit-any
          attendues = ancienne(() => T.paquet(cartesCat, possedees, de.valeur, choix).map((c: any) => c.id));
        if (!memeListe(attendues, (p.cartes || []).map(String))) res.motif = 'cartes';
        else {
          res.statut = 'accepte'; res.cartes = attendues;
          attendues.forEach((id: string) => possedees.add(id));
          reserve.n--; remplir(reserve, t);
          if (o.type === 'marques' && premier) jourChoix = jour; // comme l'appli : tout choix du paquet du jour compte
          tPrec = t;
        }
      }
    }
    resultats.push(res);
  }

  // De quoi avoir de nouveau 40 dés d'avance sur cet appareil.
  const manque = Math.max(0, AVANCE - libres.size);
  const nouveaux = Array.from({length: manque}, (_, i) => ({numero: etat.dernier + 1 + i, valeur: T.nouveauDe()}));
  remplir(reserve, maintenant);
  const reserveFinale = {n: reserve.n, prochain: reserve.prochain ? new Date(reserve.prochain).toISOString() : null,
    maj: new Date(maintenant).toISOString(), jour_choix: jourChoix};
  const {error: e2} = await admin.rpc('enregistrer_des', {p_joueur: joueur, p_session: session,
    p_resultats: resultats, p_reserve: reserveFinale, p_nouveaux: nouveaux});
  if (e2) return erreur(/de_deja_utilise|autre_appareil|pas_de_pseudo/.exec(e2.message)?.[0] || 'enregistrement', 409);
  // La collection qui fait foi, et les cartes attendues d'un échange (la nouvelle liste du téléphone).
  const {data: vue, error: e3} = await admin.rpc('vue_apres_des', {p_joueur: joueur});
  if (e3 || !vue) return erreur('enregistrement', 409);

  return reponse({
    paquets: resultats.map(r => ({numero: r.numero, statut: r.statut, motif: r.motif || undefined, cartes: r.cartes})),
    des: [...[...libres.values()].map(d => ({numero: d.numero, valeur: d.valeur})), ...nouveaux],
    reserve: {n: reserveFinale.n, prochain: reserveFinale.prochain},
    jour_choix: jourChoix,
    cartes: vue.cartes,   // la collection du compte, qui fait foi
    exclues: vue.exclues, // cartes attendues d'un échange en cours : elles ne sortent pas des paquets
    cadeaux: vue.cadeaux ?? [],      // paquets offerts pas encore ouverts (parrainage)
    parrainage: vue.parrainage ?? [] // cartes gagnées par parrainage : elles ne s'échangent pas
  });
});
