# Serveur Bolidex (Supabase)

Tout ce qu'il faut pour reconstruire le serveur des comptes, des amis et des échanges.
Aucune clé secrète ici : seulement la structure des listes et les règles d'accès. (Isaac Coffe et Claude)

- `migrations/` : les changements de la base, dans l'ordre. Chacun a été appliqué au projet « Bolidex ».
- `tests/` : les tests pirates. Chacun essaie de tricher puis annule tout (rien ne reste dans la base).

L'appli parle au serveur depuis `js/serveur.js`, avec la clé publique, faite pour être vue de tous.
La clé « service role » ne va jamais dans ce dépôt ni dans une conversation.
