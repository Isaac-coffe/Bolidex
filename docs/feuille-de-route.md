# Feuille de route de Bolidex

Idées d'Isaac notées par Claude (IA). Mise à jour le 30/12/2026.

## Fait
- **Fonds de cartes** : 18 fonds, dont Succès commercial et Voiture mythique, avec leur ordre de priorité (décembre 2026).
- **Amis et échanges de cartes** : comptes sur le serveur, page Amis, échanges, parrainage. Testés et en service.
- **Compte obligatoire** pour jouer (30/12/2026) ; jusqu'à la sortie, seuls les administrateurs entrent.

## Priorités avant la sortie
- Vérifier et publier les cartes déjà créées, puis ajouter les séries des autres pays (objectif : environ 30 000 cartes).
- Choisir une date de sortie : elle se règle sur le serveur et s'affiche avec un compte à rebours (voir supabase/README.md).

## Idées pour plus tard (après la sortie)
Décision d'Isaac (30/12/2026) : le Bolidex sort tel quel, centré sur la collection et les échanges. Ces idées seront
reconsidérées quelques mois après la sortie, selon ce que les joueurs aiment.

### Barre de navigation à 5 icônes
1. Paquets à ouvrir
2. Trophées : circuits, succès et moteurs (icône : un tracé de circuit)
3. Ma collection (Bolidex)
4. Amis et échanges de cartes
5. Paramètres

### Page 2 : trois onglets débloqués au fil du jeu
- Onglets sans titre au début, seulement un logo et « verrouillé pour l'instant », sans dire quand ils s'ouvrent.
- Circuits et Succès s'ouvrent entre 30 et 50 voitures dans la collection ; Moteurs entre 60 et 100.
- Une pastille sur l'icône de la page 2 (et sur l'onglet) signale un déblocage ; une petite animation le montre à l'ouverture.

#### Onglet Circuits
- Cartes circuits inspirées des cartes voitures (peut-être plus grandes) : nom, pays, tracé, photo, longueur, catégorie FIA (spéciale de rallye, Grand Prix de F1…), année de création, histoire, palmarès, anecdotes.
- Tracés homogènes : une source libre complète de tracés, ou les données géographiques du circuit retracées avec un même modèle.
- Tri par longueur ; filtres par pays et par catégorie.

#### Onglet Succès
- Liste de succès présentée « en vrac » mais stylisée ; ils font le lien entre voitures et circuits.
- Un succès ne donne pas un circuit précis : il a des chances pondérées (30 F1 → forte chance de Monaco ; 20 voitures de rallye → une spéciale ; 10 voitures d'endurance → les 24 Heures du Mans…).
- Régler le nombre de succès sur le nombre de circuits de chaque catégorie : ni trop rapide, ni blocage.
- Donner de la valeur à toutes les collections : centres d'homologation, lieux automobiles, succès par pays débloquant des lieux typiques du pays. À creuser.

#### Onglet Moteurs
- Liste des moteurs notables : photo, informations, liste des voitures qui l'ont porté.
- Un moteur se débloque quand le joueur possède un certain nombre de voitures qui l'ont porté ; ce nombre dépend du nombre de voitures concernées (un moteur rare reste accessible).
- Si plusieurs moteurs se débloquent ensemble, le jeu les donne un par un, espacés (par exemple 10 voitures plus tard), sans le dire au joueur.
- Animation : « Tu possèdes 6 voitures équipées du moteur XXX, tu débloques : » puis la carte moteur.
- Collection de moteurs : tri par année, filtres par pays et par architecture (4 à plat, 4 en ligne, V6…).
