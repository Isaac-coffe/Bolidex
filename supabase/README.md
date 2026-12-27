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
