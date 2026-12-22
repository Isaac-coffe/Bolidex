# Banc d'essai : robot « Bases officielles »

## Bases

- **ademe** : 85 lignes ; entrepôt : à jour, données du 2026-12-22
- **ademe_archives** : 4407 lignes ; entrepôt : à jour, données du 2026-12-22
- **eee** : 0 lignes ; entrepôt : indisponible le 2026-12-22 (https://discodata.eea.europa.eu/sql : en maintenance (503)) : aucune donnée
- **epa** : 0 lignes ; entrepôt : à jour, données du 2026-12-22
- **rdw** : 9459 lignes ; entrepôt : à jour, données du 2026-12-22
- **nz** : 4858 lignes ; entrepôt : à jour, données du 2026-12-22

## 1. Cartes de référence

Juste = moins de 5 % d'écart (puissance) ou 10 % (poids) avec la valeur du constructeur.

| Carte | Base | Puissance max (réf.) | Puissance de base (réf.) | Poids (réf.) |
| --- | --- | --- | --- | --- |
| Alpine A110 | ademe | 300 (300) ✅ | 252 (252) ✅ | 1102 (1082) ✅ |
| Alpine A110 | ademe_archives | ∅ (300) · | ∅ (252) · | ∅ (1082) · |
| Alpine A110 | eee | ∅ (300) · | ∅ (252) · | ∅ (1082) · |
| Alpine A110 | epa | ∅ (300) · | ∅ (252) · | – |
| Alpine A110 | nz | 252 (300) ◐ | 252 (252) ✅ | – |
| Alpine A110 | rdw | 306 (300) ✅ | 253 (252) ✅ | 1061 (1082) ✅ |
| Porsche 911 (992) | ademe | 480 (541) ◐ | 385 (385) ✅ | – |
| Porsche 911 (992) | ademe_archives | ∅ (541) · | ∅ (385) · | – |
| Porsche 911 (992) | eee | ∅ (541) · | ∅ (385) · | – |
| Porsche 911 (992) | epa | ∅ (541) · | ∅ (385) · | – |
| Porsche 911 (992) | nz | 541 (541) ✅ | 385 (385) ✅ | – |
| Porsche 911 (992) | rdw | 491 (541) ◐ | 47 (385) ❌ | – |
| Porsche 718 Cayman (982) | ademe | ∅ (400) · | ∅ (300) · | – |
| Porsche 718 Cayman (982) | ademe_archives | ∅ (400) · | ∅ (300) · | – |
| Porsche 718 Cayman (982) | eee | ∅ (400) · | ∅ (300) · | – |
| Porsche 718 Cayman (982) | epa | ∅ (400) · | ∅ (300) · | – |
| Porsche 718 Cayman (982) | nz | 420 (400) ✅ | 299 (300) ✅ | – |
| Porsche 718 Cayman (982) | rdw | 427 (400) ❌ | 294 (300) ✅ | – |
| Porsche Macan (95B) | ademe | ∅ (440) · | – | – |
| Porsche Macan (95B) | ademe_archives | 400 (440) ◐ | – | – |
| Porsche Macan (95B) | eee | ∅ (440) · | – | – |
| Porsche Macan (95B) | epa | ∅ (440) · | – | – |
| Porsche Macan (95B) | nz | 441 (440) ✅ | – | – |
| Porsche Macan (95B) | rdw | 443 (440) ✅ | – | – |
| Ferrari F355 | ademe | ∅ (380) · | ∅ (380) · | – |
| Ferrari F355 | ademe_archives | ∅ (380) · | ∅ (380) · | – |
| Ferrari F355 | eee | ∅ (380) · | ∅ (380) · | – |
| Ferrari F355 | epa | ∅ (380) · | ∅ (380) · | – |
| Ferrari F355 | nz | 381 (380) ✅ | 381 (380) ✅ | – |
| Ferrari F355 | rdw | 389 (380) ✅ | 371 (380) ✅ | – |
| Ferrari F12berlinetta | ademe | ∅ (740) · | ∅ (740) · | – |
| Ferrari F12berlinetta | ademe_archives | 736 (740) ✅ | 736 (740) ✅ | – |
| Ferrari F12berlinetta | eee | ∅ (740) · | ∅ (740) · | – |
| Ferrari F12berlinetta | epa | ∅ (740) · | ∅ (740) · | – |
| Ferrari F12berlinetta | nz | 741 (740) ✅ | 741 (740) ✅ | – |
| Ferrari F12berlinetta | rdw | 743 (740) ✅ | 731 (740) ✅ | – |
| Renault Clio RS IV | ademe | ∅ (220) · | ∅ (200) · | ∅ (1204) · |
| Renault Clio RS IV | ademe_archives | 200 (220) ◐ | 200 (200) ✅ | 1204 (1204) ✅ |
| Renault Clio RS IV | eee | ∅ (220) · | ∅ (200) · | ∅ (1204) · |
| Renault Clio RS IV | epa | ∅ (220) · | ∅ (200) · | – |
| Renault Clio RS IV | nz | 220 (220) ✅ | 200 (200) ✅ | – |
| Renault Clio RS IV | rdw | 191 (220) ◐ | 191 (200) ✅ | 1179 (1204) ✅ |

### Score par base

Partiel = plage plus courte que la référence (base qui couvre moins d'années ou de pays).

| Base | Juste | Partiel | Faux | Raté |
| --- | --- | --- | --- | --- |
| ademe | 4 | 1 | 0 | 10 |
| ademe_archives | 4 | 2 | 0 | 9 |
| eee | 0 | 0 | 0 | 15 |
| epa | 0 | 0 | 0 | 13 |
| nz | 12 | 1 | 0 | 0 |
| rdw | 11 | 2 | 2 | 0 |

### Décision du robot sur ces cartes

| Carte | Puissance | Poids |
| --- | --- | --- |
| Alpine A110 | confirme (écarts {'ademe': 0, 'rdw': 2, 'nz': 0} %) | confirme (écarts {'ademe': 2, 'rdw': 2} %) |
| Porsche 911 (992) | a verifier (écarts {'ademe': 0, 'rdw': 2, 'nz': 13} %) | confirme (écarts {'ademe': 5, 'rdw': 9} %) |
| Porsche 718 Cayman (982) | confirme (écarts {'rdw': 2, 'nz': 0} %) | confirme (écarts {'rdw': 4} %) |
| Porsche Macan (95B) | confirme (écarts {'ademe_archives': 0, 'rdw': 1, 'nz': 0} %) | confirme (écarts {'ademe_archives': 4, 'rdw': 3} %) |
| Ferrari F355 | confirme (écarts {'rdw': 2, 'nz': 0} %) | confirme (écarts {'rdw': 1} %) |
| Ferrari F12berlinetta | confirme (écarts {'ademe_archives': 1, 'rdw': 0, 'nz': 0} %) | a verifier (écarts {'ademe_archives': 11, 'rdw': 10} %) |
| Renault Clio RS IV | confirme (écarts {'ademe_archives': 0, 'rdw': 0, 'nz': 0} %) | confirme (écarts {'ademe_archives': 0, 'rdw': 2} %) |

## 2. Listes entières (rapport seulement)

### porsche (72 cartes)

Cartes trouvées par base : rdw 63, nz 55, ademe_archives 20, ademe 5.

- puissance : confirme 36, a verifier 19, introuvable 9, non compare (electrifiee) 5, divergence 3
- poids : confirme 45, introuvable 9, registre seul 9, a verifier 6, a remplir 3

Écarts signalés (carte → bases) :

- Porsche 911 (996), puissance : carte [300, 345] / ademe_archives 320–355 ; rdw 277–429 ; nz 286–480
- Porsche Panamera (970), puissance : carte [299, 570] / ademe_archives 250–570 ; rdw 28–563 ; nz 250–570
- Porsche 911 Turbo S (991), puissance : carte [560, 580] / ademe_archives 530–560 ; rdw 569–655 ; nz 560–650

### renault (93 cartes)

Cartes trouvées par base : rdw 81, nz 59, ademe_archives 27, ademe 7.

- puissance : confirme 40, a verifier 19, introuvable 10, non compare (electrifiee) 8, divergence 7, a remplir 6, registre seul 3
- poids : registre seul 35, confirme 25, a remplir 16, introuvable 12, a verifier 5

Écarts signalés (carte → bases) :

- Renault Twingo I, puissance : carte [55, 75] / ademe_archives 57–101 ; rdw 54–100
- Renault Laguna I, puissance : carte [83, 190] / ademe_archives 101–150 ; rdw 88–210 ; nz 113–286
- Renault Kangoo I, puissance : carte [55, 95] / ademe_archives 57–106 ; rdw 59–106 ; nz 65–92
- Renault Clio II, puissance : carte [54, 110] / ademe_archives 57–179 ; rdw 53–166 ; nz 75–197
- Renault Mégane II, puissance : carte [80, 165] / ademe_archives 82–179 ; rdw 89–258 ; nz 107–228
- Renault Clio III, puissance : carte [68, 135] / ademe_archives 58–179 ; rdw 54–139 ; nz 90–197
- Renault Mégane III, puissance : carte [85, 220] / ademe_archives 86–190 ; rdw 90–258 ; nz 132–265
