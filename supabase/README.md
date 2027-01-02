# Serveur Bolidex (Supabase)

Tout ce qu'il faut pour reconstruire le serveur des comptes, des amis et des échanges.
Aucune clé secrète ici : seulement la structure des listes et les règles d'accès. (Isaac Coffe et Claude)

- `migrations/` : les changements de la base, dans l'ordre. Chacun a été appliqué au projet « Bolidex ».
- `tests/` : les tests pirates. Chacun essaie de tricher puis annule tout (rien ne reste dans la base).

L'appli parle au serveur depuis `js/serveur.js`, avec la clé publique, faite pour être vue de tous.
La clé « service role » ne va jamais dans ce dépôt ni dans une conversation.

## La fonction « des » (étape 2 : dés tirés d'avance)

- `functions/des/index.ts` : refait chaque tirage avec le même dé, vérifie le rythme des paquets avec l'horloge
  du serveur, enregistre les cartes acceptées et redonne 40 dés d'avance.
- `functions/des/tirage.js` : **copie exacte de `js/tirage.js`**, à recopier et redéployer à chaque changement
  du tirage (sinon le serveur refuserait des paquets honnêtes).
- Test sans serveur, avec un joueur honnête et des tricheurs :
  `deno run -A --import-map=tests/des/import_map.json tests/des/des.test.ts`

### Limite acceptée : l'horloge du téléphone (décision d'Isaac, 29/12/2026)

Le serveur recale l'heure de chaque paquet sur sa propre horloge (écart mesuré à la reconnexion), refuse les paquets
« dans le futur » ou d'avant la dernière connexion, et rejoue la règle « réserve de 3, puis 1 toutes les 25 minutes ».
Un joueur hors ligne qui avance l'horloge de son téléphone peut donc seulement **rattraper** les paquets qu'il n'a pas
ouverts à temps (contourner le plafond de 3 en réserve) : jamais plus qu'un joueur présent à chaque recharge depuis
sa dernière connexion, et 40 paquets au plus (les dés d'avance). Pour le serveur, c'est le même historique qu'un joueur
honnête qui joue hors ligne toute la journée (en avion) : le bloquer obligerait à être en ligne pour ouvrir un paquet.
Si un jour c'est un problème : chaque paquet est gardé avec son heure (liste `des`), on pourrait repérer ces comptes.

## Les échanges (étape 4)

- `migrations/0013_echanges.sql` : la liste des propositions et les seules opérations permises : proposer,
  modifier, accepter ou refuser, annuler, lister. Le serveur revérifie tout à l'acceptation et déplace les
  cartes d'un seul coup.
- Hors ligne, le téléphone tire ses paquets avec sa collection **plus les cartes qu'il attend d'un échange en
  cours** ; le serveur garde la même liste (`joueurs.vue`) et la fonction « des » refait les tirages avec elle.
  Ainsi un ami qui accepte pendant que je suis hors ligne ne peut jamais me faire avoir un doublon.
- Test pirate : `tests/0013_test_echanges.sql` (25 vérifications, toutes réussies le 27/12/2026).

## Retour d'expérience (« Donner mon avis ») et compte administrateur

- `migrations/0014_avis.sql` : la liste des messages des joueurs (5 000 caractères au plus, 10 par jour et par
  joueur, effacés avec le compte), et la liste des comptes administrateurs. Seul un administrateur peut lire,
  marquer comme lu ou supprimer les messages ; lui seul ouvre aussi la version admin (`js/verrou-admin.js`).
- `functions/avis/index.ts` : enregistre le message au nom du joueur, puis envoie un e-mail à l'adresse du compte
  administrateur par la boîte Gmail de Bolidex (port 465). Réglages secrets à entrer dans Supabase
  (Edge Functions → Secrets), jamais dans ce dépôt : `GMAIL_ADRESSE` et `GMAIL_MOT_DE_PASSE`.
- Noter un compte administrateur (dans l'éditeur SQL de Supabase, avec son pseudo) :
  `insert into public.admins (joueur) select id from public.joueurs where pseudo = 'Le pseudo';`
- Test : `tests/0014_test_avis.sql` (dans une transaction annulée à la fin).
- `migrations/0015_reponses.sql` : les réponses de l'administrateur. Le joueur les voit à sa prochaine ouverture
  du jeu ; le texte de son message est recopié avec la réponse. Test : `tests/0015_test_reponses.sql`.
- `migrations/0016_reponses_effacees_avec_le_message.sql` : supprimer un message efface aussi ses réponses.

## Le parrainage (29/12/2026)

- `migrations/0017_parrainage.sql` : un code permanent par joueur, un parrain par compte (code entré juste après
  le pseudo, ou dans les Paramètres pendant 7 jours). Le filleul reçoit tout de suite un paquet légendaire ; le
  parrain reçoit le sien quand le filleul a ouvert 5 paquets, pour 5 filleuls au plus. Une même adresse e-mail ne
  profite qu'une fois du parrainage, même après suppression du compte (on garde une empreinte SHA-256 de
  l'adresse, jamais l'adresse ; « nom+1@… » et les points de Gmail comptent pour la même boîte). Pas de
  parrainage croisé. Les cartes gagnées par parrainage s'échangent comme les autres (migration 0018).
- Le paquet offert est un « cadeau » (liste `cadeaux`) : un dé à part que la fonction « des » envoie au téléphone,
  qui tire la légendaire avec sa collection du moment, puis le rend comme un paquet ordinaire. Le serveur refait le
  tirage : pas de doublon, même hors ligne.
- Tests : `tests/0017_test_parrainage.sql` (16 vérifications, toutes réussies le 29/12/2026) et les étapes 12-13
  de `tests/des/des.test.ts` (paquet offert ouvert entre deux paquets ordinaires, tricheurs).

## Sortie du jeu (migration 0019, 30/12/2026)

Le compte est obligatoire pour jouer. Tant que le jeu n'est pas sorti, seuls les comptes de la table `admins` entrent :
un autre joueur ne peut ni créer de compte (`choisir_pseudo` répond `jeu_ferme`) ni faire compter ses paquets
(la fonction « des » répond `jeu_ferme`). L'appli affiche « Le Bolidex arrive bientôt ».

Fixer la date de sortie (l'appli affiche alors la date et un compte à rebours, sans nouvelle version) :
`update public.reglages set ouverture = '2027-06-01 18:00+02';` — `ouverture = null` referme le jeu.
Un nouvel administrateur ne peut pas créer son compte tant que le jeu est fermé : créer son compte à la main.
