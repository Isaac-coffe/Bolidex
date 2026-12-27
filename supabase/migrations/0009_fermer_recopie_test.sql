-- Dés en place (étape 2) : on ferme la recopie des cartes « test » de l'étape 1, qui permettait à un
-- tricheur d'ajouter n'importe quelle carte à son compte. Désormais, une carte n'entre sur un compte
-- que par un paquet vérifié par le serveur (fonction « des »). (Claude, IA, 27/12/2026)
-- Les cartes « test » déjà enregistrées restent jusqu'à ce que le joueur réinitialise, ou jusqu'à la
-- sortie publique.
drop function public.envoyer_collection_test(text[]);
drop function public.synchroniser(text[]);
