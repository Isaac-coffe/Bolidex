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

## Les échanges (étape 4)

- `migrations/0013_echanges.sql` : la liste des propositions et les seules opérations permises : proposer,
  modifier, accepter ou refuser, annuler, lister. Le serveur revérifie tout à l'acceptation et déplace les
  cartes d'un seul coup.
- Hors ligne, le téléphone tire ses paquets avec sa collection **plus les cartes qu'il attend d'un échange en
  cours** ; le serveur garde la même liste (`joueurs.vue`) et la fonction « des » refait les tirages avec elle.
  Ainsi un ami qui accepte pendant que je suis hors ligne ne peut jamais me faire avoir un doublon.
- Test pirate : `tests/0013_test_echanges.sql` (25 vérifications, toutes réussies le 27/12/2026).
