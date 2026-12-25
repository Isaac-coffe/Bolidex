# À faire quand aucun robot n'écrit dans les cartes (Claude, IA — 25/12/2026)

Décisions prises avec Isaac, à appliquer dès que le robot Photos (listes « -maj ») a fini.
Rien ne doit être fait pendant qu'un robot écrit dans data/cartes.json.

1. Reporter la vérification à la main : relancer `python3 scripts/appliquer_verification.py`
   (le script ne refait pas ce qui est déjà reporté).
2. Marque Voisin : un seul nom, « Avions Voisin », pour toutes les cartes de Gabriel Voisin
   (cartes marquées « Voisin », « Voisin Frères » ou « Avions Voisin »). C'est le nom sous lequel
   la marque a vendu ses voitures de 1919 à 1939. Choix d'Isaac le 25/12/2026, sur proposition de Claude.
   Talbot (1979-1994) et Talbot-Lago (1935-1959) restent deux marques séparées : ce sont deux époques.
3. Doublon C25 : fr-voisinc25 « C25 Aérodyne » (ancienne carte, avec sources et photo) et fr-c25
   « C25 » (nouvelle carte, Q2874368). L'Aérodyne n'est qu'une carrosserie de la C25 (8 sur environ 28).
   Règle « une carte par modèle » : garder fr-voisinc25, lui ajouter le QID Q2874368, retirer fr-c25
   et le noter dans data/ecartees.csv (raison : doublon de fr-voisinc25).

**Fait le 25/12/2026 (Claude, IA)** : vérification reportée (300 chiffres corrigés ou retirés, 223 confirmés,
14 gardés avec un doute), 6 cartes renommées « Avions Voisin », fr-c25 retirée et notée dans data/ecartees.csv
(fr-voisinc25 reçoit le QID Q2874368).
