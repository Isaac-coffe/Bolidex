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

// E-mail mis en page aux couleurs de Bolidex (fond sombre, or). Tout ce qu'écrit le joueur est échappé :
// son message s'affiche tel quel, sans pouvoir changer la mise en page. (Isaac, Claude IA, 28/12/2026)
const ADMIN_MESSAGES = 'https://isaac-coffe.github.io/Bolidex/?admin&messages';
const h = (t: unknown) => String(t ?? '').replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]!));
// deno-lint-ignore no-explicit-any
function mailHtml(a: any, quand: string) {
  const ligne = (k: string, v: string) => `<tr><td style="padding:3px 14px 3px 0;color:#7f8897;white-space:nowrap">${k}</td><td style="padding:3px 0;color:#c9ced8">${h(v)}</td></tr>`;
  return `<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="dark light"></head>
<body style="margin:0;padding:0;background:#0c0d11">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#0c0d11"><tr><td align="center" style="padding:24px 12px">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:560px;font-family:Inter,Segoe UI,Roboto,Helvetica,Arial,sans-serif">
<tr><td style="padding:4px 4px 18px">
  <div style="font:italic 900 30px/1 Inter,Segoe UI,Arial,sans-serif;letter-spacing:2px;color:#e8c66a">BOLIDEX</div>
  <div style="margin-top:6px;font-size:13px;letter-spacing:3px;color:#8a7440">RETOUR D'EXPÉRIENCE</div>
</td></tr>
<tr><td style="background:#15171f;border:1px solid #5a4a24;border-radius:16px;padding:22px 22px 18px">
  <div style="font-size:15px;color:#a3abb9;margin-bottom:4px">Nouveau message de</div>
  <div style="font-size:22px;font-weight:700;color:#eef0f4;margin-bottom:16px">${h(a.pseudo)}</div>
  <div style="background:#0e1016;border-left:3px solid #e8c66a;border-radius:8px;padding:14px 16px;font-size:16px;line-height:1.55;color:#eef0f4;white-space:pre-wrap;word-break:break-word">${h(a.texte)}</div>
  <table role="presentation" cellpadding="0" cellspacing="0" style="margin-top:16px;font-size:13px">
    ${ligne('Envoyé le', quand)}${ligne('Appareil', a.appareil || 'inconnu')}${ligne('Version du jeu', a.version != null ? String(a.version) : 'inconnue')}
  </table>
  <table role="presentation" cellpadding="0" cellspacing="0" style="margin-top:20px"><tr><td style="background:#e8c66a;border-radius:10px">
    <a href="${ADMIN_MESSAGES}" style="display:inline-block;padding:11px 20px;font-weight:700;font-size:14px;color:#15171f;text-decoration:none">Voir tous les messages</a>
  </td></tr></table>
</td></tr>
<tr><td style="padding:16px 4px;font-size:12px;color:#5d6472;text-align:center">Envoyé par Bolidex à l'administrateur du jeu. L'adresse e-mail du joueur n'est pas transmise.</td></tr>
</table></td></tr></table></body></html>`;
}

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
    // Version texte (pour les messageries sans mise en page) et version mise en page aux couleurs du jeu.
    text: `${a.texte}\n\n—\nDe : ${a.pseudo}\nLe : ${quand}\nAppareil : ${a.appareil || 'inconnu'}\nVersion : ${a.version ?? 'inconnue'}\n\n` +
      `Tous les messages sont dans la version admin, onglet « Messages » : ${ADMIN_MESSAGES}`,
    html: mailHtml(a, quand)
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
