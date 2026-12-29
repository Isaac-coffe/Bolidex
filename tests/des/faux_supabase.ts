// Faux Supabase en mémoire pour tester la fonction « des » sans serveur. (Claude, IA)
// deno-lint-ignore-file no-explicit-any
export const BASE: any = {joueurs: {}, des: [], cartes: {}, catalogues: {}, cadeaux: []};
export function createClient() {
  return {
    auth: {getUser: async (jeton: string) => {
      try { const p = JSON.parse(atob(jeton.split('.')[1])); return {data: {user: {id: p.sub}}}; } catch { return {data: null}; }
    }},
    from: (_t: string) => ({select: () => ({eq: (_c: string, v: string) => ({maybeSingle: async () => ({data: BASE.catalogues[v] ? {cartes: BASE.catalogues[v]} : null})})})}),
    rpc: async (nom: string, a: any) => {
      // Ouverture du jeu (migration 0019) : ouvert à tous, sauf si BASE.ferme (alors seulement BASE.admins).
      if (nom === 'jeu_ouvert_pour') return {data: !BASE.ferme || (BASE.admins || []).includes(a.p_joueur)};
      if (nom === 'garder_catalogue') { BASE.catalogues[a.p_empreinte] ??= a.p_cartes; return {}; }
      const j = BASE.joueurs[a.p_joueur];
      if (nom === 'etat_des') {
        if (!j) return {data: null, error: {message: 'x'}};
        const mes = BASE.des.filter((d: any) => d.joueur === a.p_joueur);
        return {data: {...j, cartes: [...(BASE.cartes[a.p_joueur] || [])], vue: j.vue ?? [...(BASE.cartes[a.p_joueur] || [])],
          des: mes.filter((d: any) => !d.statut).map((d: any) => ({numero: d.numero, valeur: d.valeur, session: d.session})),
          dernier: Math.max(0, ...mes.map((d: any) => d.numero)),
          cadeaux: BASE.cadeaux.filter((k: any) => k.joueur === a.p_joueur && !k.statut).map((k: any) => ({id: k.id, valeur: k.valeur}))}};
      }
      if (nom === 'enregistrer_des') {
        if (j.session_active && j.session_active !== a.p_session) return {error: {message: 'autre_appareil'}};
        for (const r of a.p_resultats) {
          if (r.cadeau) { // paquet offert (parrainage, migration 0017)
            const k = BASE.cadeaux.find((k: any) => k.joueur === a.p_joueur && k.id === r.cadeau && !k.statut);
            if (!k) return {error: {message: 'de_deja_utilise'}};
            Object.assign(k, {statut: r.statut, motif: r.motif});
            if (r.statut === 'accepte') r.cartes.forEach((c: string) => BASE.cartes[a.p_joueur].add(c));
            continue;
          }
          const d = BASE.des.find((d: any) => d.joueur === a.p_joueur && d.numero === r.numero && d.session === a.p_session && !d.statut);
          if (!d) return {error: {message: 'de_deja_utilise'}};
          Object.assign(d, {statut: r.statut, motif: r.motif});
          if (r.statut === 'accepte') r.cartes.forEach((c: string) => BASE.cartes[a.p_joueur].add(c));
        }
        Object.assign(j, {paquets_n: a.p_reserve.n, paquets_prochain: a.p_reserve.prochain, paquets_maj: a.p_reserve.maj, jour_choix: a.p_reserve.jour_choix});
        a.p_nouveaux.forEach((d: any) => BASE.des.push({...d, joueur: a.p_joueur, session: a.p_session}));
        return {};
      }
      if (nom === 'vue_apres_des') {
        const c = [...BASE.cartes[a.p_joueur]], x = (j.exclues || []).filter((v: string) => !c.includes(v));
        j.vue = [...c, ...x];
        return {data: {cartes: c, exclues: x, cadeaux: BASE.cadeaux.filter((k: any) => k.joueur === a.p_joueur && !k.statut)
          .map((k: any) => ({id: k.id, valeur: k.valeur, raison: k.raison, de_qui: k.de_qui}))}};
      }
      throw new Error('rpc inconnue ' + nom);
    }
  };
}
