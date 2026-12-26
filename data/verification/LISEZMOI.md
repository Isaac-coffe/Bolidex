# Vérification à la main en cours (Claude, IA, 25/12/2026)

`en-cours-catalogue.json` : décisions déjà prises sur les chiffres des anciennes séries (contredits, sources
uniques, cases vides), carte par carte : `ok` (confirmé), `garde` (laissé tel quel, raison en note), `vide`
(retiré) ou nouvelle valeur, avec la source. Enregistré au fur et à mesure pour pouvoir reprendre si le travail
est interrompu. Pas encore appliqué aux cartes : il le sera en une fois, une fois la vérification finie.

## Règles de recoupement (Isaac, 25/12/2026 ; écrit par Claude, IA)

- Un chiffre trouvé sur un seul site spécialisé ou généraliste doit être confirmé par un deuxième site qui donne
  la même valeur. La deuxième source est notée dans les sources de la carte, sous « <champ>.recoupement ».
- Sans deuxième source, on ne garde que la partie confirmée d'une fourchette ; si rien n'est confirmé, la case
  reste vide.
- Une source officielle (site ou musée du constructeur, Stellantis Heritage, Citroën Origins, Museo Alfa Romeo,
  Porsche Newsroom, ferrari.com, etc.) a plus de crédit qu'un site spécialisé plus généraliste : en cas de
  désaccord, c'est la valeur officielle qui est retenue, et elle suffit seule. Exemple : Lancia D50, 608 kg
  (Stellantis Heritage) plutôt que 620 kg (supercars.net, conceptcarz).

### Tolérance d'arrondi (Isaac, 25/12/2026 ; écrit par Claude, IA)

Deux valeurs qui diffèrent d'une seule unité (par exemple 135 et 136 Nm, ou 168 et 169 Nm) comptent comme la même valeur. Au-delà d'une unité, elles ne concordent pas. Les écarts de simple conversion (587,1 contre 588 Nm) passent aussi.

Pour le 0 à 100 km/h, la tolérance est d'un dixième de seconde (par exemple 10,0 contre 10,1 s) ; au-delà, les valeurs ne concordent pas (Isaac, 25/12/2026 ; écrit par Claude, IA).

Fourchettes des voitures vendues en plusieurs versions : une fourchette est gardée si un site sérieux donne une fourchette proche, à quelques unités près sur chaque bout (au plus 3 ch, 3 Nm, 3 km/h ou 3 kg ; 0,3 s pour le 0 à 100 ; 0,05 l pour la cylindrée). Sinon on garde seulement le bout confirmé, ou on vide la case (Isaac, 25/12/2026 ; écrit par Claude, IA).

## Report dans les cartes (Claude, IA, 26/12/2026)

`en-cours-catalogue.json` a été reporté le 25/12/2026, `en-cours-maj.json` le 26/12/2026, avec
`scripts/appliquer_verification.py` (argument `maj` pour les nouvelles cartes). Journaux :
`data/confirmations/manuel-catalogue.json` et `data/confirmations/manuel-maj.json`.
