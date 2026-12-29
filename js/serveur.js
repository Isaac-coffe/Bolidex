// Bolidex : le lien avec le serveur Supabase (comptes et collection en ligne).
// Étape 1 du plan « Amis et échanges » (Isaac Coffe et Claude, décembre 2026).
//
// L'adresse du projet et la clé publique sont faites pour être dans l'appli, à la vue de tous :
// la clé publique ne permet que ce que les règles du serveur autorisent (voir supabase/migrations).
// La clé secrète (« service role ») n'est jamais ici.
// Pas de bibliothèque : quelques appels fetch suffisent, et l'appli reste légère. (Claude, IA)
'use strict';
const SERVEUR = (() => {
  const ADRESSE = 'https://thaqewgzqttgnwnwzydc.supabase.co';
  const CLE = 'sb_publishable_OlNaWBunaOvjuvzSHwYacA_8f7lMW76';
  const CLE_SESSION = 'bolidex-session';

  let session = null;
  try { session = JSON.parse(localStorage.getItem(CLE_SESSION)); } catch (e) {}
  const garder = s => {
    session = s;
    try { s ? localStorage.setItem(CLE_SESSION, JSON.stringify(s)) : localStorage.removeItem(CLE_SESSION); } catch (e) {}
  };

  // Messages compréhensibles pour les erreurs connues (le serveur répond par un code).
  const MESSAGES = {
    pseudo_pris: 'Ce pseudo est déjà pris. Essaie un autre.',
    pseudo_invalide: 'Le pseudo doit faire entre 3 et 26 caractères.',
    pseudo_deja_choisi: 'Tu as déjà choisi ton pseudo.',
    non_connecte: 'Ta connexion a expiré. Reconnecte-toi.',
    autre_appareil: 'Ton compte a été ouvert sur un autre appareil.',
    catalogue_inconnu: 'Le serveur ne connaît pas encore cette version du jeu.',
    de_deja_utilise: 'Ce paquet a déjà été compté.',
    trop_amis_moi: 'Tu as déjà 200 amis, le maximum. Retire un ami pour en ajouter un autre.',
    trop_amis_lui: 'Ce joueur a déjà 200 amis, le maximum.',
    trop_demandes: 'Tu as déjà 20 demandes d\'ami en attente. Attends qu\'on te réponde.',
    joueur_inconnu: 'Ce joueur n\'existe plus.',
    demande_introuvable: 'Cette demande n\'existe plus.',
    pas_ami: 'Vous n\'êtes plus amis.',
    // Échanges (étape 4)
    carte_indisponible: 'Une carte de l\'échange n\'est plus disponible : elle a déjà été échangée, ou obtenue entre-temps.',
    carte_secrete: 'Les cartes secrètes ne s\'échangent pas.',
    echange_vide: 'Choisis au moins une carte à donner ou à demander.',
    trop_de_cartes: '15 cartes au plus de chaque côté.',
    echange_invalide: 'Cette proposition n\'est pas valable.',
    echange_introuvable: 'Cette proposition a changé entre-temps (modifiée, annulée ou expirée).',
    trop_echanges: 'Tu as déjà 30 propositions en attente. Attends qu\'on te réponde.',
    paquets_en_attente: 'Tes derniers paquets n\'ont pas encore été vérifiés par le serveur. Réessaie dans un instant.',
    // Retour d'expérience
    avis_vide: 'Écris ton message avant de l\'envoyer.',
    avis_trop_long: 'Ton message est trop long : 5 000 caractères au plus.',
    trop_d_avis: 'Tu as déjà envoyé 10 messages aujourd\'hui. Merci beaucoup ! Réessaie demain.',
    reserve_admin: 'Réservé au compte administrateur.',
    jeu_ferme: 'Le Bolidex n\'est pas encore sorti : seuls les comptes administrateurs peuvent se connecter pour l\'instant.',
    avis_introuvable: 'Ce message n\'existe plus.',
    // Parrainage
    code_inconnu: 'Ce code de parrainage n\'existe pas. Vérifie-le.',
    propre_code: 'Tu ne peux pas utiliser ton propre code.',
    deja_parraine: 'Tu as déjà un parrain.',
    parrainage_trop_tard: 'Le code d\'un parrain s\'entre dans les 7 jours qui suivent la création du compte.',
    parrainage_croise: 'Tu as parrainé ce joueur : il ne peut pas être aussi ton parrain.',
    email_deja_parraine: 'Cette adresse e-mail a déjà profité d\'un parrainage.',
    reseau: 'Le serveur ne répond pas. Vérifie ta connexion internet et réessaie.',
    // (Sur un partage de connexion, certains réseaux perdent les réponses en HTTP/3 : vu chez Isaac le 27/12/2026,
    // réglé en coupant HTTP/3 dans Firefox. Le jeu n'y peut rien : c'est le navigateur qui choisit.)
    trop_vite: 'Trop de demandes d\'un coup. Attends quelques minutes avant de réessayer.',
    code: 'Code incorrect ou expiré. Vérifie-le, ou demande un nouveau code.',
    email: 'Cette adresse e-mail ne semble pas valide.',
    non_autorise: 'Le serveur n\'envoie pas encore d\'e-mail à cette adresse (pendant les tests, seulement aux membres de l\'équipe Bolidex).'
  };
  class Erreur extends Error { constructor(code, detail) { super(MESSAGES[code] || detail || code); this.code = code; } }

  async function appel(chemin, {methode = 'POST', corps, jeton} = {}) {
    // Au bout de 15 secondes sans réponse, on abandonne avec un message, au lieu de laisser l'appli
    // tourner sans fin (cas vu chez Isaac sur PC, 26/12/2026).
    const arret = new AbortController(), minuterie = setTimeout(() => arret.abort(), 15e3);
    let rep, texte;
    try {
      rep = await fetch(ADRESSE + chemin, {
        method: methode, signal: arret.signal, cache: 'no-store',
        headers: {apikey: CLE, 'Content-Type': 'application/json', ...(jeton ? {Authorization: 'Bearer ' + jeton} : {})},
        body: corps === undefined ? undefined : JSON.stringify(corps)
      });
      texte = await rep.text();
    } catch (e) { throw new Erreur('reseau'); } finally { clearTimeout(minuterie); }
    let donnees = null;
    try { donnees = texte ? JSON.parse(texte) : null; } catch (e) {}
    if (!rep.ok) {
      const msg = (donnees && (donnees.message || donnees.msg || donnees.error_description || donnees.error)) || '';
      const code = (donnees && donnees.error_code) || '';
      if (rep.status === 429 || /rate limit/i.test(msg)) throw new Erreur('trop_vite');
      if (/not authorized|not_authorized/i.test(msg + code)) throw new Erreur('non_autorise');
      if (/otp_expired|invalid.*(otp|token)|token.*(expired|invalid)/i.test(msg + code)) throw new Erreur('code');
      if (/email_address_invalid|invalid.*email/i.test(msg + code)) throw new Erreur('email');
      if (MESSAGES[msg]) throw new Erreur(msg);
      throw new Erreur('inconnu', msg || 'Erreur du serveur (' + rep.status + ').');
    }
    return donnees;
  }

  const ouvrir = d => garder({
    access_token: d.access_token, refresh_token: d.refresh_token,
    expire: Date.now() + (d.expires_in || 3600) * 1000, id: d.user && d.user.id, email: d.user && d.user.email
  });

  // Jeton valable au moins une minute de plus ; sinon on le renouvelle (il dure une heure).
  async function jeton() {
    if (!session) throw new Erreur('non_connecte');
    if (Date.now() < session.expire - 60e3) return session.access_token;
    try {
      ouvrir(await appel('/auth/v1/token?grant_type=refresh_token', {corps: {refresh_token: session.refresh_token}}));
    } catch (e) {
      if (e.code !== 'reseau' && e.code !== 'trop_vite') garder(null); // renouvellement refusé : il faut se reconnecter
      throw e.code === 'reseau' ? e : new Erreur('non_connecte');
    }
    return session.access_token;
  }

  // Appel d'une fonction du serveur. Toutes celles de Bolidex peuvent être refaites sans risque : si la
  // réponse se perd (connexion faible, partage de connexion…), on réessaie deux fois avant d'abandonner.
  async function rpc(nom, args = {}) {
    for (let essai = 1; ; essai++) {
      try { return await appel('/rest/v1/rpc/' + nom, {corps: args, jeton: await jeton()}); }
      catch (e) {
        if (e.code !== 'reseau' || essai >= 3) throw e;
        await new Promise(r => setTimeout(r, 1500 * essai));
      }
    }
  }
  // Pas de lecture GET : tout passe par des fonctions appelées en POST (voir migration 0004).

  return {
    Erreur,
    get connecte() { return !!session; },
    get email() { return session && session.email; },
    // 1. On envoie un code à 6 chiffres par e-mail (le compte est créé s'il n'existe pas).
    envoyerCode: email => appel('/auth/v1/otp', {corps: {email: email.trim().toLowerCase(), create_user: true}}),
    // 2. On vérifie le code : la session s'ouvre.
    async verifierCode(email, code) {
      ouvrir(await appel('/auth/v1/verify', {corps: {type: 'email', email: email.trim().toLowerCase(), token: code.replace(/\D/g, '')}}));
    },
    // Le profil du joueur ({pseudo, reinit_le, autre_appareil}), ou null s'il n'a pas encore choisi de pseudo.
    async monProfil() {
      const l = await rpc('mon_profil');
      return l && l[0] ? l[0] : null;
    },
    choisirPseudo: p => rpc('choisir_pseudo', {p}),
    // Cet appareil devient le seul où le compte est ouvert : les autres sont déconnectés.
    prendreLaMain: () => rpc('prendre_la_main'),
    // Amis (étape 3)
    chercherJoueurs: texte => rpc('chercher_joueurs', {texte}),
    demanderAmi: joueur => rpc('demander_ami', {joueur}),
    repondreAmi: (joueur, accepter) => rpc('repondre_ami', {joueur, accepter}),
    retirerAmi: joueur => rpc('retirer_ami', {joueur}),
    mesAmis: () => rpc('mes_amis'),
    collectionAmi: async joueur => (await rpc('collection_ami', {joueur})) || [],
    // Échanges (étape 4). « donne » : les cartes que je donne ; « demande » : celles que je demande.
    proposerEchange: (cle, ami, donne, demande) => rpc('proposer_echange', {cle, ami, donne, demande}),
    modifierEchange: (echange, version, donne, demande) => rpc('modifier_echange', {echange, version, donne, demande}),
    repondreEchange: (echange, version, accepter) => rpc('repondre_echange', {echange, version, accepter}),
    annulerEchange: echange => rpc('annuler_echange', {echange}),
    async mesEchanges() { return (await rpc('mes_echanges')) || []; },
    vuEchanges: ids => rpc('vu_echanges', {ids}),
    async mesCartes() { return (await rpc('mes_cartes')) || []; },
    // Dés tirés d'avance (étape 2) : on rend les paquets ouverts, le serveur les vérifie en refaisant le
    // tirage, et renvoie la collection du compte, la réserve et de quoi avoir 40 dés d'avance.
    async des(corps) {
      for (let essai = 1; ; essai++) {
        try { return await appel('/functions/v1/des', {corps, jeton: await jeton()}); }
        catch (e) { if (e.code !== 'reseau' || essai >= 3) throw e; await new Promise(r => setTimeout(r, 1500 * essai)); }
      }
    },
    // Retour d'expérience (Isaac, Claude IA, 28/12/2026). La « cle » rend l'envoi sans risque à refaire :
    // un message renvoyé après une réponse perdue n'arrive qu'une fois.
    async envoyerAvis(corps) {
      for (let essai = 1; ; essai++) {
        try { return await appel('/functions/v1/avis', {corps, jeton: await jeton()}); }
        catch (e) { if (e.code !== 'reseau' || essai >= 3) throw e; await new Promise(r => setTimeout(r, 1500 * essai)); }
      }
    },
    // Parrainage (29/12/2026)
    monParrainage: () => rpc('mon_parrainage'),
    utiliserCode: code => rpc('utiliser_code_parrainage', {code}),
    estAdmin: () => rpc('est_admin'),
    // Sortie du jeu (migration 0019) : la date se lit sans compte ; l'accès se vérifie avec le compte.
    dateOuverture: () => appel('/rest/v1/rpc/date_ouverture', {corps: {}}),
    jeuOuvert: () => rpc('jeu_ouvert'),
    async lireAvis() { return (await rpc('lire_avis')) || []; },
    marquerAvis: (id, lu) => rpc('marquer_avis', {p_id: id, p_lu: lu}),
    supprimerAvis: id => rpc('supprimer_avis', {p_id: id}),
    repondreAvis: (id, texte) => rpc('repondre_avis', {p_avis: id, p_texte: texte}),
    async mesReponses() { return (await rpc('mes_reponses')) || []; },
    vuReponses: ids => rpc('vu_reponses', {ids}),
    reinitialiser: () => rpc('reinitialiser_collection'),
    async supprimerCompte() { await rpc('supprimer_mon_compte'); garder(null); },
    // Déconnexion immédiate sur l'appareil ; le serveur est prévenu ensuite, sans faire attendre le joueur.
    deconnecter() {
      const s = session; garder(null);
      if (s) appel('/auth/v1/logout?scope=local', {corps: {}, jeton: s.access_token}).catch(() => {});
    }
  };
})();
