// Test de la fonction « des » avec un faux Supabase : un joueur honnête, puis des tricheurs. (Claude, IA)
// Lancer : deno run -A --import-map=tests/des/import_map.json tests/des/des.test.ts
// deno-lint-ignore-file no-explicit-any
import {BASE} from './faux_supabase.ts';
const cat = JSON.parse(Deno.readTextFileSync(new URL('../../data/cartes.json', import.meta.url)));
Deno.env.set('SUPABASE_URL', 'x'); Deno.env.set('SUPABASE_SERVICE_ROLE_KEY', 'x');
let gestion: any;
(Deno as any).serve = (f: any) => { gestion = f; };
const vraiFetch = globalThis.fetch;
globalThis.fetch = (async (u: string) => u.includes('cartes.json') ? new Response(JSON.stringify(cat)) : vraiFetch(u)) as any;
await import('../../supabase/functions/des/index.ts');
const T = (globalThis as any).TIRAGE;
const EMP = await T.empreinte(cat);
const jeton = (sub: string, sid: string) => 'x.' + btoa(JSON.stringify({sub, session_id: sid})) + '.y';
const appel = async (sub: string, sid: string, corps: any) => {
  const r = await gestion(new Request('http://x', {method: 'POST', headers: {Authorization: 'Bearer ' + jeton(sub, sid)}, body: JSON.stringify(corps)}));
  return {statut: r.status, ...(await r.json())};
};
let ok = 0; const verif = (c: boolean, m: string) => { if (!c) throw new Error('ÉCHEC : ' + m); ok++; console.log('  ✓', m); };
const jour = (t: number) => new Date(t).toISOString().slice(0, 10);

// Un téléphone honnête qui ouvre ses paquets avec les dés reçus (comme le fera l'appli).
function telephone(des: any[], coll: Set<string>, debut: number, combien: number, ecart = 31 * 60e3, premierFait = '') {
  const out: any[] = []; let t = debut;
  for (const d of des.slice(0, combien)) {
    const premier = premierFait !== jour(t);
    const o = T.offre(cat, coll, d.valeur, premier);
    const choix = o.choix[o.choix.length - 1];
    const cartes = T.paquet(cat, coll, d.valeur, choix).map((c: any) => c.id);
    cartes.forEach((id: string) => coll.add(id));
    if (o.type === 'marques' && choix.marque) premierFait = jour(t);
    out.push({numero: d.numero, ouvert_le: t, premier, jour: jour(t), choix, cartes}); t += ecart;
  }
  return out;
}

const A = 'joueur-a', S1 = 'session-1', S2 = 'session-2';
BASE.joueurs[A] = {pseudo: 'Testeur', session_active: S1, paquets_n: 3, paquets_prochain: null, paquets_maj: new Date().toISOString(), jour_choix: null};
BASE.cartes[A] = new Set();

console.log('1. Premier appel : 40 dés');
let r = await appel(A, S1, {paquets: [], maintenant: Date.now()});
verif(r.statut === 200 && r.des.length === 40, '40 dés reçus');

console.log('2. Joueur honnête : 3 paquets tout de suite (réserve pleine), envoyés au retour du réseau');
const coll = new Set<string>();
let p = telephone(r.des, coll, Date.now(), 3, 1000);
let r2 = await appel(A, S1, {paquets: p, empreinte: EMP, maintenant: Date.now() + 5000});
verif(r2.paquets.every((x: any) => x.statut === 'accepte'), '3 paquets acceptés : ' + r2.paquets.map((x: any) => x.statut).join(', '));
verif(BASE.cartes[A].size === coll.size, 'cartes enregistrées sur le compte (' + coll.size + ')');
verif(r2.des.length === 40, 'de nouveau 40 dés d\'avance');

console.log('3. Tricheur : un 4e paquet tout de suite (réserve vide)');
p = telephone(r2.des, new Set(coll), Date.now() + 6000, 1);
let r3 = await appel(A, S1, {paquets: p, empreinte: EMP, maintenant: Date.now() + 7000});
verif(r3.paquets[0].statut === 'refuse' && r3.paquets[0].motif === 'trop_tot', 'refusé : trop tôt');

console.log('4. Tricheur : cartes inventées');
const d4 = r3.des[0];
const triche = telephone([d4], new Set(coll), Date.now(), 1)[0];
triche.premier = false; triche.choix = {marque: '', theme: ''};
triche.cartes = cat.filter((c: any) => c.rar === 'leg' && c.validee).slice(0, 5).map((c: any) => c.id);
BASE.joueurs[A].paquets_n = 3; BASE.joueurs[A].paquets_prochain = null; // réserve pleine pour ce test
let r4 = await appel(A, S1, {paquets: [triche], empreinte: EMP, maintenant: Date.now()});
verif(r4.paquets[0].motif === 'cartes', 'refusé : ' + r4.paquets[0].motif);

console.log('5. Tricheur : un choix qui n\'était pas proposé');
const d5 = r4.des[0];
const t5 = telephone([d5], new Set(coll), Date.now(), 1)[0];
t5.choix = {marque: '', theme: 'legende'}; t5.premier = false;
t5.cartes = T.paquet(cat, coll, d5.valeur, t5.choix).map((c: any) => c.id);
const offre5 = T.offre(cat, coll, d5.valeur, false);
let r5 = await appel(A, S1, {paquets: [t5], empreinte: EMP, maintenant: Date.now()});
verif(offre5.type === 'special' ? true : r5.paquets[0].motif === 'choix', 'refusé : choix non proposé (' + (r5.paquets[0].motif || r5.paquets[0].statut) + ')');

console.log('6. Tricheur : réutiliser un dé déjà rendu');
let r6 = await appel(A, S1, {paquets: [p[0]], empreinte: EMP, maintenant: Date.now()});
verif(r6.paquets.length === 0, 'dé déjà rendu : ignoré');

console.log('7. Tricheur : avancer l\'horloge pour ouvrir 10 paquets d\'un coup');
BASE.joueurs[A].paquets_n = 3; BASE.joueurs[A].paquets_prochain = null; BASE.joueurs[A].paquets_maj = new Date().toISOString();
const avant = BASE.cartes[A].size;
p = telephone(r6.des, new Set(BASE.cartes[A]), Date.now() + 1000, 10, 31 * 60e3); // le téléphone prétend 5 h 10 plus tard
let r7 = await appel(A, S1, {paquets: p, empreinte: EMP, maintenant: Date.now() + 10 * 31 * 60e3}); // et ment aussi sur « maintenant »
const acc7 = r7.paquets.filter((x: any) => x.statut === 'accepte').length;
verif(acc7 <= 3, `seulement ${acc7} paquets acceptés sur 10 (la réserve de 3), les autres refusés : ` + [...new Set(r7.paquets.filter((x: any) => x.statut === 'refuse').map((x: any) => x.motif))].join(', '));

console.log('8. Autre appareil (session non active)');
let r8 = await appel(A, S2, {paquets: [], maintenant: Date.now()});
verif(r8.statut === 409 && r8.message === 'autre_appareil', 'refusé : autre_appareil');

console.log('9. Catalogue inconnu');
let r9 = await appel(A, S1, {paquets: [{numero: r7.des[0].numero, ouvert_le: Date.now(), cartes: []}], empreinte: 'inconnue', maintenant: Date.now()});
verif(r9.statut === 409 && r9.message === 'catalogue_inconnu', 'mis de côté : catalogue_inconnu (le téléphone réessaiera)');

console.log('10. Joueur honnête hors ligne une journée : 40 paquets, un toutes les 31 minutes');
const des10 = (await appel(A, S1, {paquets: [], maintenant: Date.now()})).des;
// Les dés ont été reçus il y a 22 heures, puis plus de réseau.
BASE.joueurs[A].paquets_n = 3; BASE.joueurs[A].paquets_prochain = null; BASE.joueurs[A].paquets_maj = new Date(Date.now() - 22 * 3600e3).toISOString(); BASE.joueurs[A].jour_choix = null;
p = telephone(des10, new Set(BASE.cartes[A]), Date.now() - 21 * 3600e3, 40, 31 * 60e3);
let r10 = await appel(A, S1, {paquets: p, empreinte: EMP, maintenant: Date.now()});
const acc10 = r10.paquets.filter((x: any) => x.statut === 'accepte').length;
verif(acc10 === 40, `${acc10} paquets sur 40 acceptés` + (acc10 < 40 ? ' : ' + JSON.stringify(r10.paquets.find((x: any) => x.statut !== 'accepte')) : ''));

console.log('11. Échange accepté par un ami pendant que le téléphone est hors ligne (étape 4)');
// J'ai proposé : je donne G, je demande X. Au passage du téléphone, X est dans la liste « exclues ».
const G = [...BASE.cartes[A]][0];
// X est choisie parmi les cartes que le prochain paquet donnerait sans cette règle : le test a du sens.
const r11z = await appel(A, S1, {paquets: [], maintenant: Date.now()});
const X = telephone(r11z.des, new Set(BASE.cartes[A]), Date.now(), 1)[0].cartes[0];
BASE.joueurs[A].exclues = [X];
const r11a = await appel(A, S1, {paquets: [], maintenant: Date.now()});
verif(r11a.exclues.length === 1 && r11a.exclues[0] === X, 'le téléphone reçoit la carte attendue : ' + X);
// Le téléphone tire avec sa collection + X ; pendant ce temps l'ami accepte : X arrive, G part.
BASE.joueurs[A].paquets_n = 3; BASE.joueurs[A].paquets_prochain = null; BASE.joueurs[A].paquets_maj = new Date(Date.now() - 3 * 3600e3).toISOString(); BASE.joueurs[A].jour_choix = null;
const vueTel = new Set<string>([...r11a.cartes, ...r11a.exclues]);
p = telephone(r11a.des, vueTel, Date.now() - 3 * 3600e3, 5, 31 * 60e3);
BASE.cartes[A].add(X); BASE.cartes[A].delete(G); BASE.joueurs[A].exclues = [];
const sansRegle = telephone(r11a.des, new Set(BASE.cartes[A]), Date.now() - 3 * 3600e3, 5, 31 * 60e3);
verif(JSON.stringify(sansRegle.map((x: any) => x.cartes)) !== JSON.stringify(p.map((x: any) => x.cartes)), 'sans la liste du téléphone, le serveur aurait trouvé d\'autres cartes (paquets refusés)');
const r11 = await appel(A, S1, {paquets: p, empreinte: EMP, maintenant: Date.now()});
verif(r11.paquets.every((x: any) => x.statut === 'accepte'), '5 paquets acceptés malgré l\'échange : ' + r11.paquets.map((x: any) => x.motif || x.statut).join(', '));
verif(!p.some((x: any) => x.cartes.includes(X) || x.cartes.includes(G)), 'ni X ni G ne sont sortis des paquets');
verif(r11.cartes.includes(X) && !r11.cartes.includes(G) && r11.exclues.length === 0, 'collection renvoyée : X reçue, G donnée, plus rien d\'attendu');
console.log('12. Paquet légendaire offert (parrainage), ouvert hors ligne entre deux paquets ordinaires');
BASE.cadeaux.push({id: 7, joueur: A, valeur: 123456789, raison: 'filleul', de_qui: 'Parrain'});
const r12a = await appel(A, S1, {paquets: [], maintenant: Date.now()});
verif(r12a.cadeaux.length === 1 && r12a.cadeaux[0].id === 7 && r12a.cadeaux[0].de_qui === 'Parrain', 'le téléphone reçoit le paquet offert');
BASE.joueurs[A].paquets_n = 3; BASE.joueurs[A].paquets_prochain = null; BASE.joueurs[A].paquets_maj = new Date(Date.now() - 3 * 3600e3).toISOString(); BASE.joueurs[A].jour_choix = null;
const tel12 = new Set<string>([...r12a.cartes, ...r12a.exclues]);
const t12 = Date.now() - 2 * 3600e3;
const avant12 = telephone(r12a.des, tel12, t12, 1, 31 * 60e3);
const leg = T.paquet(cat, tel12, 123456789, {marque: '', theme: 'legende'}).map((c: any) => c.id);
leg.forEach((id: string) => tel12.add(id));
const cad12 = {numero: -7, cadeau: 7, ouvert_le: t12 + 60e3, premier: false, jour: jour(t12), choix: {marque: '', theme: 'legende'}, cartes: leg};
const dejaJour = avant12[0].premier && avant12[0].choix.marque ? jour(t12) : '';
const apres12 = telephone(r12a.des.slice(1), tel12, t12 + 31 * 60e3, 2, 31 * 60e3, dejaJour);
verif(leg.length === 1 && ['leg', 'secret'].includes(cat.find((c: any) => c.id === leg[0]).rar), 'le paquet offert donne une légendaire : ' + leg[0]);
const r12 = await appel(A, S1, {paquets: [...avant12, cad12, ...apres12], empreinte: EMP, maintenant: Date.now()});
verif(r12.paquets.length === 4 && r12.paquets.every((x: any) => x.statut === 'accepte'), '4 paquets acceptés, dans l\'ordre du téléphone : ' + r12.paquets.map((x: any) => x.motif || x.statut).join(', '));
verif(r12.cartes.includes(leg[0]) && r12.cadeaux.length === 0 && BASE.joueurs[A].paquets_n === r12.reserve.n, 'la légendaire est sur le compte, plus de paquet offert en attente');
const r12b = await appel(A, S1, {paquets: [cad12], empreinte: EMP, maintenant: Date.now()});
verif(r12b.paquets.length === 0, 'le même paquet offert renvoyé une 2e fois : ignoré');
console.log('13. Tricheur : paquet offert avec une autre carte, ou inventé');
BASE.cadeaux.push({id: 8, joueur: A, valeur: 987654321, raison: 'parrain', de_qui: 'Filleul'});
const autre = cat.find((c: any) => c.validee && c.rar === 'leg' && !BASE.cartes[A].has(c.id) && c.id !== T.paquet(cat, new Set(BASE.cartes[A]), 987654321, {marque: '', theme: 'legende'})[0]?.id).id;
const r13 = await appel(A, S1, {paquets: [{numero: -8, cadeau: 8, ouvert_le: Date.now(), choix: {marque: '', theme: 'legende'}, cartes: [autre]},
  {numero: -99, cadeau: 99, ouvert_le: Date.now(), choix: {marque: '', theme: 'legende'}, cartes: [autre]}], empreinte: EMP, maintenant: Date.now()});
verif(r13.paquets.length === 1 && r13.paquets[0].statut === 'refuse' && r13.paquets[0].motif === 'cartes' && !r13.cartes.includes(autre), 'carte choisie refusée, paquet inventé ignoré');
console.log('14. Jeu pas encore sorti : seul un administrateur enregistre ses paquets (migration 0019)');
BASE.ferme = true; BASE.admins = [];
const r14 = await appel(A, S1, {paquets: [], maintenant: Date.now()});
verif(r14.message === 'jeu_ferme', 'joueur non administrateur refusé : ' + r14.message);
BASE.admins = [A];
const r14b = await appel(A, S1, {paquets: [], maintenant: Date.now()});
verif(Array.isArray(r14b.des), 'administrateur accepté');
BASE.ferme = false;
console.log(`\n${ok} vérifications réussies.`);
