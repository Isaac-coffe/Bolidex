#!/usr/bin/env python3
"""Rareté version 2 : SIMULATION (ne modifie aucune carte). Écrit par Claude (IA), décembre 2026, d'après le
document « Bolidex – rareté : méthode et cartes étalons » validé par Isaac.

Différences avec la version 1 (scripts/rarete.py) :
- échelles ABSOLUES : la note d'une carte ne dépend plus des autres cartes du catalogue ;
  - notoriété : barème fixe en langues de Wikipédia (log, 70 langues = 1) et en visites par an
    (1 000 = 0, 3 millions = 1) ;
  - performance : puissance comparée à une courbe fixe « voiture moyenne de son année », pour toutes
    les voitures (2 fois la moyenne = 0,33 ; 8 fois = 1) ;
- nouveau signal PALMARÈS (data/rarete/palmares.json, chaque distinction sourcée) ;
- poids et seuils RÉGLÉS AUTOMATIQUEMENT sur les cartes étalons (data/rarete/etalons.json) : le
  robot essaie toutes les combinaisons d'une grille et garde celle qui s'écarte le moins des étalons
  (un niveau d'écart compte 1, deux niveaux comptent 4) ;
- les planchers de la version 1 (voiture culte, valeur historique, standing) et les ajustements écrits
  restent appliqués après la note.
Écrit data/rapport-rarete-v2.md : réglage trouvé, étalons, répartition, et chaque carte qui changerait.

Usage : python scripts/rarete2.py              (simulation)
       python scripts/rarete2.py --appliquer  (écrit la rareté version 2 dans les cartes ; ajouté par Claude, IA, 26/12/2026)
"""
import itertools
import json
import math
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rarete as V1  # noqa: E402

RACINE = Path(__file__).resolve().parent.parent
ETALONS = RACINE / "data" / "rarete" / "etalons.json"
PALMARES = RACINE / "data" / "rarete" / "palmares.json"
RAPPORT = RACINE / "data" / "rapport-rarete-v2.md"
ORDRE = V1.ORDRE  # com, peu, rare, ultra, leg
NOMS = V1.NOMS
# Puissance d'une voiture moyenne neuve selon l'année (repère fixe, en ch) : on interpole entre les points.
REFERENCE_CH = [(1890, 4), (1910, 15), (1930, 35), (1950, 45), (1960, 50), (1980, 85), (2000, 115), (2020, 150)]
PALMARES_POIDS = {"voiture_du_siecle_top5": 1.0, "le_mans": 1.0, "voiture_du_siecle": 0.7, "wrc": 0.8, "f1": 0.8,
                  "dakar": 0.6, "record": 0.6, "wcoty": 0.3, "coty": 0.25}
VISE = {"leg": 0.05, "ultra": 0.10, "rare": 0.20, "peu": 0.25, "com": 0.40}
SIGNAUX = ["production", "notoriete", "performance", "prestige", "palmares"]


def borne(x):
    return max(0.0, min(1.0, x))


def reference(annee):
    pts = REFERENCE_CH
    if annee <= pts[0][0]:
        return pts[0][1]
    for (a0, p0), (a1, p1) in zip(pts, pts[1:]):
        if annee <= a1:
            return p0 + (p1 - p0) * (annee - a0) / (a1 - a0)
    return pts[-1][1]


def notoriete(c, partages):
    s = c.get("scoreRarete") or {}
    langues = s.get("langues")
    if not langues:
        return 0.25
    vues = s.get("vuesAn") if s.get("vuesAn") is not None else (s.get("vues12m") or 0)
    n = 0.6 * borne(math.log(1 + langues) / math.log(71)) + 0.4 * borne((math.log10(1 + vues) - 3) / 3.5)
    k = partages.get(c.get("wikidata"), 1)
    a = 1 / math.sqrt(k)
    return a * n + (1 - a) * 0.25


def performance(c):
    """Voitures de sport ou de marque de luxe : la version la plus puissante. Voitures de tous les jours
    (citadines, familiales, monospaces, SUV…) : la version de base, la plus courante, pour qu'un gros
    moteur rare ne fasse pas passer une familiale pour une sportive (décision d'Isaac, 22 décembre 2026)."""
    pu = c.get("puissance") if isinstance(c.get("puissance"), list) else []
    sport = c.get("cat") in V1.SPORT or c.get("marque") in V1.LUXE
    p, an = (max(pu) if sport else min(pu)) if pu else None, c.get("debut")
    if not p or not an:
        return 0.3
    return borne(math.log2(max(p, 1) / reference(an)) / 3)


def palmares(c, palm):
    return max((PALMARES_POIDS.get(d["type"], 0) for d in palm.get(c["id"], [])), default=0.0)


def signaux(cartes, palm):
    AVEC_PALMARES.update(k for k, v in palm.items() if v)
    partages = Counter(c.get("wikidata") for c in cartes if c.get("wikidata"))
    return {c["id"]: {"production": V1.production(c)[0], "notoriete": notoriete(c, partages),
                      "performance": performance(c), "prestige": V1.prestige(c), "palmares": palmares(c, palm)}
            for c in cartes}


# Concept-cars (décision d'Isaac, 2 janvier 2027, écrite par Claude IA) : c'est surtout la notoriété qui compte
# (80 %), car un concept qui a marqué le design, la technique ou une gamme a des articles et des lecteurs. La
# production est une note basse, la même pour tous (20 %). La puissance ne compte pas. Un concept important mais
# mal noté se corrige à la main, avec sa raison, dans data/rarete/ajustements.json.
POIDS_CONCEPT = {"production": 0.20, "notoriete": 0.80}


def note_carte(c, s, poids):
    """Note sur 100 : poids réglés sur les étalons, sauf les concept-cars qui ont leurs propres poids."""
    if c.get("cat") == "Concept":
        return 100 * sum(w * s[k] for k, w in POIDS_CONCEPT.items())
    return 100 * sum(w * s[k] for w, k in zip(poids, SIGNAUX))


def niveau(score, seuils):
    for n, s in zip(["leg", "ultra", "rare", "peu"], seuils):
        if score >= s:
            return n
    return "com"


# Plafond de grande série (règle d'Isaac, 26/12/2026, écrite par Claude IA) : une voiture produite entre 1 et
# 3,5 millions d'exemplaires ne dépasse pas « peu commune », sauf si elle est connue dans le monde entier
# (article dans 30 langues de Wikipédia ou plus) ou si elle a un palmarès. Au-delà de 3,5 millions, elle a été
# assez produite pour être culte : pas de plafond. Un ajustement écrit à la main passe toujours avant.
GRANDE_SERIE, CULTE_SERIE, LANGUES_MONDE = 1_000_000, 3_500_000, 30
AVEC_PALMARES = set()


def plafond_grande_serie(c):
    p = c.get("prod")
    langues = (c.get("scoreRarete") or {}).get("langues") or 0
    return (isinstance(p, (int, float)) and GRANDE_SERIE <= p < CULTE_SERIE and langues < LANGUES_MONDE
            and c["id"] not in AVEC_PALMARES)


def appliquer(c, score, seuils, mini, ajust):
    """Note → niveau, puis les mêmes corrections que la version 1, dans le même ordre."""
    n = niveau(score, seuils)
    # Icône mondiale (version 2) : article dans 50 langues ou plus = au moins ultra rare (2 CV, Coccinelle,
    # Mini, Ford T…), décision d'Isaac sur les étalons. Première génération seulement, comme les autres planchers.
    if c["id"] in mini and ((c.get("scoreRarete") or {}).get("langues") or 0) >= 50 and ORDRE.index(n) < ORDRE.index("ultra"):
        n = "ultra"
    if c["id"] in mini and ORDRE.index(mini[c["id"]][0]) > ORDRE.index(n):
        n = mini[c["id"]][0]
    if V1.plafond_serie(c) and ORDRE.index(n) > ORDRE.index("peu"):
        n = "peu"
    if plafond_grande_serie(c) and ORDRE.index(n) > ORDRE.index("peu"):
        n = "peu"
    st = V1.plancher_standing(c)
    if st and ORDRE.index(st[0]) > ORDRE.index(n):
        n = st[0]
    aj = ajust.get(c["id"])
    if aj and aj.get("niveau") in NOMS:
        n = aj["niveau"]
        if st and not aj.get("exception") and ORDRE.index(st[0]) > ORDRE.index(n):
            n = st[0]
    return n


def regler(cartes, sig, etalons, mini):
    """Cherche poids (pas de 0,05) et seuils qui collent le mieux aux étalons du catalogue."""
    par_id = {c["id"]: c for c in cartes}
    cibles = [(par_id[e["id"]], e["niveau"]) for e in etalons if e.get("id") in par_id]
    pas = [x / 20 for x in range(1, 11)]  # 0,05 à 0,50
    meilleur = None
    tous = [(c, sig[c["id"]]) for c in cartes]
    for w in itertools.product(pas, repeat=len(SIGNAUX)):
        if abs(sum(w) - 1) > 1e-6 or w[0] < 0.15 or w[1] < 0.15:
            continue  # production et notoriété gardent un vrai poids : ce sont les deux signaux de base
        notes = [(100 * sum(wi * sig[c["id"]][k] for wi, k in zip(w, SIGNAUX)), cible, c) for c, cible in cibles]
        # Seuils : pour chaque frontière, la valeur qui sépare le mieux les étalons des deux côtés.
        seuils = []
        for i, niv in enumerate(["leg", "ultra", "rare", "peu"]):
            haut = [s for s, cible, _ in notes if ORDRE.index(cible) >= ORDRE.index(niv)]
            bas = [s for s, cible, _ in notes if ORDRE.index(cible) < ORDRE.index(niv)]
            candidats = sorted(set(round(s, 1) for s, _, _ in notes))
            best = min(candidats, key=lambda t: sum(1 for s in haut if s < t) + sum(1 for s in bas if s >= t)) if candidats else 50
            seuils.append(min(best, seuils[-1]) if seuils else best)
        cout = sum((ORDRE.index(appliquer(c, s, seuils, mini, {})) - ORDRE.index(cible)) ** 2 for s, cible, c in notes)
        # Les étalons du catalogue sont peu nombreux : on évite qu'ils tirent tout le catalogue vers le haut
        # en pénalisant l'écart à la répartition visée (20 points de coût pour 100 % d'écart cumulé).
        rep = Counter(appliquer(c, note_carte(c, sg, w), seuils, mini, {}) for c, sg in tous)
        cout += 20 * sum(abs(rep[n] / len(tous) - VISE[n]) for n in ORDRE)
        if meilleur is None or cout < meilleur[0]:
            meilleur = (cout, w, seuils)
    return meilleur, cibles


def main():
    cartes = json.loads(V1.CARTES.read_text(encoding="utf-8"))
    # Série secrète : rareté « secret » à part, hors calcul (Isaac, Claude IA, 26/12/2026).
    secretes = [c for c in cartes if c.get("liste") == "secrete"]
    cartes = [c for c in cartes if c.get("liste") != "secrete"]
    etalons = json.loads(ETALONS.read_text(encoding="utf-8"))["etalons"]
    palm = json.loads(PALMARES.read_text(encoding="utf-8"))["palmares"]
    ajust = json.loads(V1.AJUSTEMENTS.read_text(encoding="utf-8")) if V1.AJUSTEMENTS.exists() else {}
    sig, mini = signaux(cartes, palm), V1.planchers(cartes)
    (cout, poids, seuils), cibles = regler(cartes, sig, etalons, mini)
    note = {c["id"]: note_carte(c, sig[c["id"]], poids) for c in cartes}
    v2 = {c["id"]: appliquer(c, note[c["id"]], seuils, mini, ajust) for c in cartes}
    L = ["# Rareté version 2 : simulation", "",
         "Aucune carte n'est modifiée. Calcul : scripts/rarete2.py ; méthode : document « Bolidex – rareté : méthode et cartes étalons ».", "",
         "## Réglage trouvé sur les étalons", "",
         "| Signal | Poids |", "| --- | --- |", *[f"| {k} | {round(100 * w)} % |" for k, w in zip(SIGNAUX, poids)], "",
         "Seuils de note : " + ", ".join(f"{NOMS[n]} ≥ {s}" for n, s in zip(["leg", "ultra", "rare", "peu"], seuils)) + ".", "",
         f"## Étalons du catalogue ({len(cibles)} sur {len(etalons)} ; les autres attendent leurs données)", "",
         "| Étalon | Niveau voulu | Version 1 | Version 2 | Note | Production | Notoriété | Performance | Prestige | Palmarès |",
         "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    noms_et = {e.get("id"): e["nom"] for e in etalons}
    ok = 0
    for c, cible in cibles:
        s = sig[c["id"]]
        ok += v2[c["id"]] == cible
        L.append(f"| {noms_et[c['id']]} | {NOMS[cible]} | {NOMS.get(c.get('rar'), 'aucune')} | {NOMS[v2[c['id']]]}{'' if v2[c['id']] == cible else ' ⚠'} | {note[c['id']]:.0f} | "
                 + " | ".join(f"{s[k]:.2f}" for k in SIGNAUX) + " |")
    L += ["", f"Étalons respectés : {ok} sur {len(cibles)} (version 1 : {sum(c.get('rar') == cible for c, cible in cibles)}).", "",
          "## Répartition", "", "| Niveau | Visé | Version 1 | Version 2 |", "| --- | --- | --- | --- |"]
    n1, n2, tot = Counter(c.get("rar") for c in cartes), Counter(v2.values()), len(cartes)
    vise = {"leg": 5, "ultra": 10, "rare": 20, "peu": 25, "com": 40}
    for n in reversed(ORDRE):
        L.append(f"| {NOMS[n]} | {vise[n]} % | {100 * n1[n] / tot:.0f} % | {100 * n2[n] / tot:.0f} % |")
    ch = [c for c in cartes if v2[c["id"]] != c.get("rar")]
    mont = sum(c.get("rar") in ORDRE and ORDRE.index(v2[c["id"]]) > ORDRE.index(c["rar"]) for c in ch)
    L += ["", f"## Cartes qui changeraient : {len(ch)} ({mont} montent, {len(ch) - mont} descendent)", "",
          "| Carte | Série | Version 1 | Version 2 | Note |", "| --- | --- | --- | --- | --- |",
          *[f"| {c['marque']} {c['nom']} | {c.get('liste') or 'porsche'} | {NOMS.get(c.get('rar'), 'aucune')} | {NOMS[v2[c['id']]]} | {note[c['id']]:.0f} |"
            for c in sorted(ch, key=lambda c: (c.get('liste') or 'porsche', c['id']))], ""]
    RAPPORT.write_text("\n".join(L), encoding="utf-8")
    if "--appliquer" in sys.argv:
        # Rareté version 2 écrite dans les cartes (choix d'Isaac, 26/12/2026). Les cartes à rareté figée ne bougent pas.
        n = 0
        for c in cartes:
            if c.get("rar_fige") is True or c.get("verifie") is True:
                continue
            c.setdefault("scoreRarete", {})["note_v2"] = round(note[c["id"]], 1)
            if c.get("rar") != v2[c["id"]]:
                c["rar"] = v2[c["id"]]
                n += 1
        V1.CARTES.write_text(json.dumps(cartes + secretes, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"Rareté version 2 appliquée : {n} cartes changent de niveau.")
    print(f"Poids {dict(zip(SIGNAUX, poids))}, seuils {seuils}, étalons respectés {ok}/{len(cibles)}, {len(ch)} cartes changeraient.")


if __name__ == "__main__":
    main()
