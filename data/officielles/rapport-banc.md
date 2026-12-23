# Banc d'essai : robot « Bases officielles »

## Bases

- **ademe** : 85 lignes ; entrepôt : à jour, données du 2026-12-22
- **ademe_archives** : 4407 lignes ; entrepôt : à jour, données du 2026-12-22
- **eee** : 0 lignes ; entrepôt : indisponible le 2026-12-22 (https://discodata.eea.europa.eu/sql : en maintenance (503)) : aucune donnée
- **epa** : 944 lignes ; entrepôt : à jour, données du 2026-12-22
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
| Porsche 911 (992) | epa | 485 (541) ◐ | 384 (385) ✅ | – |
| Porsche 911 (992) | nz | 541 (541) ✅ | 385 (385) ✅ | – |
| Porsche 911 (992) | rdw | 491 (541) ◐ | 45 (385) ❌ | – |
| Porsche 718 Cayman (982) | ademe | ∅ (400) · | ∅ (300) · | – |
| Porsche 718 Cayman (982) | ademe_archives | ∅ (400) · | ∅ (300) · | – |
| Porsche 718 Cayman (982) | eee | ∅ (400) · | ∅ (300) · | – |
| Porsche 718 Cayman (982) | epa | 420 (400) ✅ | 399 (300) ◐ | – |
| Porsche 718 Cayman (982) | nz | 420 (400) ✅ | 299 (300) ✅ | – |
| Porsche 718 Cayman (982) | rdw | 427 (400) ❌ | 294 (300) ✅ | – |
| Porsche Macan (95B) | ademe | ∅ (440) · | – | – |
| Porsche Macan (95B) | ademe_archives | 400 (440) ◐ | – | – |
| Porsche Macan (95B) | eee | ∅ (440) · | – | – |
| Porsche Macan (95B) | epa | 446 (440) ✅ | – | – |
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
| Ferrari F12berlinetta | epa | 735 (740) ✅ | 735 (740) ✅ | – |
| Ferrari F12berlinetta | nz | 741 (740) ✅ | 741 (740) ✅ | – |
| Ferrari F12berlinetta | rdw | 743 (740) ✅ | 731 (740) ✅ | – |
| Renault Clio RS IV | ademe | ∅ (220) · | ∅ (200) · | ∅ (1204) · |
| Renault Clio RS IV | ademe_archives | 200 (220) ◐ | 200 (200) ✅ | 1204 (1204) ✅ |
| Renault Clio RS IV | eee | ∅ (220) · | ∅ (200) · | ∅ (1204) · |
| Renault Clio RS IV | epa | ∅ (220) · | ∅ (200) · | – |
| Renault Clio RS IV | nz | 220 (220) ✅ | 200 (200) ✅ | – |
| Renault Clio RS IV | rdw | ∅ (220) · | ∅ (200) · | ∅ (1204) · |

### Score par base

Partiel = plage plus courte que la référence (base qui couvre moins d'années ou de pays).

| Base | Juste | Partiel | Faux | Raté |
| --- | --- | --- | --- | --- |
| ademe | 4 | 1 | 0 | 10 |
| ademe_archives | 4 | 2 | 0 | 9 |
| eee | 0 | 0 | 0 | 15 |
| epa | 5 | 2 | 0 | 6 |
| nz | 12 | 1 | 0 | 0 |
| rdw | 9 | 1 | 2 | 3 |

### Décision du robot sur ces cartes

| Carte | Puissance | Poids |
| --- | --- | --- |
| Alpine A110 | confirme (écarts {'ademe': 0, 'rdw': 2, 'nz': 0} %) | confirme (écarts {'ademe': 2, 'rdw': 2} %) |
| Porsche 911 (992) | a verifier (écarts {'ademe': 0, 'epa': 1, 'rdw': 2, 'nz': 13} %) | confirme (écarts {'ademe': 5, 'rdw': 6} %) |
| Porsche 718 Cayman (982) | confirme (écarts {'epa': 0, 'rdw': 2, 'nz': 0} %) | confirme (écarts {'rdw': 4} %) |
| Porsche Macan (95B) | confirme (écarts {'ademe_archives': 0, 'epa': 1, 'rdw': 1, 'nz': 0} %) | confirme (écarts {'ademe_archives': 4, 'rdw': 3} %) |
| Ferrari F355 | confirme (écarts {'rdw': 2, 'nz': 0} %) | confirme (écarts {'rdw': 1} %) |
| Ferrari F12berlinetta | confirme (écarts {'ademe_archives': 1, 'epa': 1, 'rdw': 0, 'nz': 0} %) | a verifier (écarts {'ademe_archives': 11, 'rdw': 10} %) |
| Renault Clio RS IV | confirme (écarts {'ademe_archives': 0, 'nz': 0} %) | confirme (écarts {'ademe_archives': 0} %) |

## 2. Listes entières (rapport seulement)

### porsche (72 cartes)

Cartes trouvées par base : rdw 63, nz 55, epa 35, ademe_archives 20, ademe 5.

- puissance : confirme 39, a verifier 17, introuvable 10, non compare (electrifiee) 4, divergence 2
- poids : confirme 44, registre seul 10, introuvable 9, a verifier 6, a remplir 2, divergence 1

Écarts signalés (carte → bases) :

- Porsche 911 (996), puissance : carte [300, 345] / ademe_archives 320–345 ; epa 300–421 ; rdw 290–468 ; nz 300–320
- Porsche Panamera (970), puissance : carte [299, 570] / ademe_archives 250–570 ; epa 304–527 ; rdw 213–563 ; nz 250–551
- Porsche Panamera (3e génération), poids : carte [1960, 2535] / ademe 2210–2365 ; rdw 2205–2435

### alpine (14 cartes)

Cartes trouvées par base : rdw 9, nz 2, ademe 1.

- puissance : confirme 5, introuvable 5, a verifier 2, non compare (electrifiee) 2
- poids : confirme 6, introuvable 5, registre seul 2, a verifier 1

Écarts signalés (carte → bases) :


### ferrari (61 cartes)

Cartes trouvées par base : rdw 51, nz 44, epa 23, ademe_archives 12.

- puissance : confirme 41, introuvable 12, non compare (electrifiee) 5, a verifier 3
- poids : confirme 36, introuvable 10, registre seul 7, a verifier 6, a remplir 2

Écarts signalés (carte → bases) :


### renault (93 cartes)

Cartes trouvées par base : rdw 76, nz 56, ademe_archives 26, ademe 5.

- puissance : confirme 44, introuvable 17, a verifier 17, non compare (electrifiee) 5, a remplir 4, registre seul 3, divergence 3
- poids : registre seul 35, confirme 25, introuvable 16, a remplir 12, a verifier 5

Écarts signalés (carte → bases) :

- Renault Kangoo I, puissance : carte [55, 95] / ademe_archives 57–106 ; rdw 59–106 ; nz 65–92
- Renault Clio II, puissance : carte [54, 110] / ademe_archives 57–169 ; rdw 53–181 ; nz 75–98
- Renault Mégane II, puissance : carte [80, 165] / ademe_archives 82–163 ; rdw 94–233 ; nz 113–228

### peugeot (88 cartes)

Cartes trouvées par base : rdw 67, nz 55, ademe_archives 33, ademe 5.

- puissance : confirme 47, a verifier 23, introuvable 14, non compare (electrifiee) 3, divergence 1
- poids : registre seul 31, a remplir 19, introuvable 18, confirme 13, a verifier 7

Écarts signalés (carte → bases) :

- Peugeot Expert I, puissance : carte [69, 109] / ademe_archives 69–136 ; rdw 63–142

### citroen (77 cartes)

Cartes trouvées par base : rdw 66, nz 45, ademe_archives 29, ademe 5.

- puissance : confirme 43, a verifier 21, introuvable 10, non compare (electrifiee) 2, divergence 1
- poids : registre seul 22, a remplir 19, a verifier 14, confirme 12, introuvable 10

Écarts signalés (carte → bases) :

- Citroën Jumpy I, puissance : carte [69, 109] / ademe_archives 69–136 ; rdw 62–145
