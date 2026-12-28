// Bolidex : la fonction « avis » du serveur (Supabase Edge Function). (Isaac Coffe et Claude, 28/12/2026)
//
// Bouton « Donner mon avis » des Paramètres : le message du joueur est enregistré (règles dans la migration
// 0014_avis.sql : compte obligatoire, 5 000 caractères, 10 par jour), puis un e-mail part vers l'adresse du
// compte administrateur, par la boîte Gmail de Bolidex.
//
// Aucun secret ici. Réglages secrets de la fonction, à entrer dans Supabase (Edge Functions → Secrets) :
//   GMAIL_ADRESSE       l'adresse Gmail de Bolidex
//   GMAIL_MOT_DE_PASSE  son mot de passe d'application (le même que pour les codes de connexion)
// Gmail par le port 465 : Supabase bloque les ports 25 et 587.
import { createClient } from 'jsr:@supabase/supabase-js@2';
import nodemailer from 'npm:nodemailer@6';

const ENTETES = {
  'Access-Control-Allow-Origin': '*',
  'Access-Control-Allow-Headers': 'authorization, apikey, content-type, x-client-info',
  'Access-Control-Allow-Methods': 'POST, OPTIONS',
  'Content-Type': 'application/json'
};
const reponse = (corps: unknown, statut = 200) => new Response(JSON.stringify(corps), {status: statut, headers: ENTETES});
const URL_ = Deno.env.get('SUPABASE_URL')!;
const serveur = createClient(URL_, Deno.env.get('SUPABASE_SERVICE_ROLE_KEY')!, {auth: {persistSession: false}});
const codes = ['avis_vide', 'avis_trop_long', 'trop_d_avis', 'autre_appareil', 'non_connecte'];

async function envoyerMail(id: number) {
  const adresse = Deno.env.get('GMAIL_ADRESSE'), mdp = Deno.env.get('GMAIL_MOT_DE_PASSE');
  if (!adresse || !mdp) throw new Error('réglages Gmail absents');
  const {data, error} = await serveur.rpc('avis_pour_mail', {p_id: id});
  if (error || !data?.[0]) throw new Error('message introuvable');
  const a = data[0];
  if (!a.destinataires?.length) throw new Error('aucun administrateur');
  const une = (s: string) => String(s ?? '').replace(/[\r\n]+/g, ' ').slice(0, 60);
  const quand = new Date(a.envoye_le).toLocaleString('fr-FR', {timeZone: 'Europe/Paris'});
  const transport = nodemailer.createTransport({host: 'smtp.gmail.com', port: 465, secure: true, auth: {user: adresse, pass: mdp}});
  await transport.sendMail({
    from: `Bolidex <${adresse}>`,
    to: a.destinataires.join(', '),
    subject: `Bolidex · nouvel avis de ${une(a.pseudo)}`,
    text: `${a.texte}\n\n—\nDe : ${a.pseudo}\nLe : ${quand}\nAppareil : ${a.appareil || 'inconnu'}\nVersion : ${a.version ?? 'inconnue'}\n\n` +
      `Tous les messages sont dans la version admin, onglet « Messages ».`
  });
}

Deno.serve(async req => {
  if (req.method === 'OPTIONS') return new Response('ok', {headers: ENTETES});
  if (req.method !== 'POST') return reponse({message: 'methode'}, 405);
  const jeton = (req.headers.get('Authorization') || '').replace(/^Bearer\s+/i, '');
  if (!jeton) return reponse({message: 'non_connecte'}, 401);
  // deno-lint-ignore no-explicit-any
  let corps: any;
  try { corps = await req.json(); } catch { return reponse({message: 'requete'}, 400); }
  const texte = typeof corps?.texte === 'string' ? corps.texte : '';
  if (texte.length > 6000) return reponse({message: 'avis_trop_long'}, 400);
  // Le message est enregistré au nom du joueur (son jeton) : la base applique elle-même les règles.
  const joueur = createClient(URL_, Deno.env.get('SUPABASE_ANON_KEY')!, {
    auth: {persistSession: false}, global: {headers: {Authorization: 'Bearer ' + jeton}}
  });
  const {data, error} = await joueur.rpc('envoyer_avis', {
    cle: String(corps?.cle || ''), texte,
    appareil: String(corps?.appareil || '').slice(0, 200),
    version: Number.isInteger(corps?.version) ? corps.version : null
  });
  if (error) {
    const code = codes.find(c => error.message?.includes(c)) || 'erreur';
    return reponse({message: code}, code === 'erreur' ? 500 : 400);
  }
  const r = data?.[0];
  // Un e-mail par message, seulement la première fois qu'il arrive. S'il ne part pas, le message reste lisible
  // dans la version admin.
  let mail = false;
  if (r?.nouveau) {
    try { await envoyerMail(r.id); mail = true; } catch (e) { console.error('e-mail non envoyé :', (e as Error).message); }
  }
  return reponse({ok: true, mail});
});
