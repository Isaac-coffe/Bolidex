#!/usr/bin/env python3
"""Robot « Rareté » : calcule le niveau de rareté de chaque carte, sans intervention.

Trois signaux, chacun ramené entre 0 et 1 :
  1. Production (45 %) : moins d'exemplaires = plus rare, sur une échelle logarithmique
     (1 exemplaire = 1, 1 000 = 0,5, 1 million = 0). Production inconnue : estimation
     prudente selon le type de voiture (concept, course, série…).
  2. Notoriété (35 %) : nombre de langues de Wikipédia qui ont un article, et vues sur
     12 mois. On ne compte que les cartes qui ont leur propre article : si plusieurs cartes
     partagent le même article (une génération et ses versions), ses chiffres ne disent
     rien de chaque version, et on prend une valeur neutre.
  3. Prestige (20 %) : voiture de course, record, supercar, ancienneté.

Les niveaux sont donnés par rang sur tout le catalogue (toutes marques confondues) :
les 6 % meilleurs scores sont légendaires, puis 12 % ultra rares, 20 % rares,
27 % peu communes et 35 % communes. Ajouter des marques garde donc des proportions
stables, sans réglage à la main.
"""
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
CARTES = RACINE / "data" / "cartes.json"

POIDS = {"production": 0.35, "notoriete": 0.25, "performance": 0.20, "prestige": 0.20}
# Parts du catalogue, du plus rare au plus commun.
NIVEAUX = [("leg", 0.06), ("ultra", 0.12), ("rare", 0.20), ("peu", 0.27), ("com", 0.35)]
# Production inconnue : estimation prudente selon le type (0 = très produite, 1 = pièce unique).
PRODUCTION_INCONNUE = {"Concept": 0.55, "Course": 0.60, "Supercar": 0.50, "Curiosité": 0.50}
PRODUCTION_SERIE_SPECIALE = 0.35   # nom de version sportive ou limitée (RS, GT3, Speedster…)
PRODUCTION_INCONNUE_DEFAUT = 0.15  # voiture de série : sans doute produite en grand nombre
SPECIALES = re.compile(r"\b(RS|RSR|GT1|GT2|GT3|GT4|R|S/T|Speedster|Clubsport|Sport Classic|Safari|Dakar|"
                       r"Limited|Edition|Evo|Evoluzione|Stradale|Competizione|Homologation)\b", re.I)


def borne(x):
    return max(0.0, min(1.0, x))


def production(c):
    """1 exemplaire = 1 ; 100 = 0,6 ; 1 000 = 0,4 ; 10 000 = 0,2 ; 100 000 et plus = 0."""
    prod = c.get("prod")
    if isinstance(prod, list):
        prod = prod[-1] if prod else None
    if isinstance(prod, (int, float)) and prod > 0:
        return borne(1 - math.log10(prod) / 5), "production connue"
    if c.get("cat") in PRODUCTION_INCONNUE:
        return PRODUCTION_INCONNUE[c["cat"]], "production estimée (type)"
    if SPECIALES.search(c.get("nom") or ""):
        return PRODUCTION_SERIE_SPECIALE, "production estimée (version spéciale)"
    return PRODUCTION_INCONNUE_DEFAUT, "production estimée (série)"


def rang(valeur, valeurs):
    """Rang centile (0 = plus faible, 1 = plus forte), ex aequo partagés."""
    n = len(valeurs)
    if n < 2:
        return 0.5
    return (sum(1 for v in valeurs if v < valeur) + (valeurs.count(valeur) - 1) / 2) / (n - 1)


def notoriete(cartes):
    """Langues de Wikipédia (principal) et vues (secondaire). Un article partagé par plusieurs cartes
    compte moins pour chacune : il parle surtout de la famille, pas de la version."""
    partages = Counter(c.get("wikidata") for c in cartes if c.get("wikidata"))
    avec = [c for c in cartes if (c.get("scoreRarete") or {}).get("langues")]
    langues = [c["scoreRarete"]["langues"] for c in avec]
    vues = [math.log10(1 + (c["scoreRarete"].get("vues12m") or 0)) for c in avec]
    res = {}
    for c in cartes:
        s = c.get("scoreRarete") or {}
        if not s.get("langues"):
            res[c["id"]] = (0.3, "notoriété inconnue")
            continue
        brut = 0.75 * rang(s["langues"], langues) + 0.25 * rang(math.log10(1 + (s.get("vues12m") or 0)), vues)
        k = partages.get(c.get("wikidata"), 1)
        attenue = 1 / math.sqrt(k)
        res[c["id"]] = (attenue * brut + (1 - attenue) * 0.3,
                        "article propre" if k == 1 else f"article partagé par {k} cartes")
    return res


def puissance_max(c):
    p = c.get("puissance")
    return max(p) if isinstance(p, list) and p else None


SPORTIVES = {"Sportive", "Supercar", "Course", "Grand tourisme"}


def performance(cartes):
    """Puissance comparée aux voitures de la même époque (à 10 ans près), tout le catalogue."""
    res = {}
    for c in cartes:
        pm, an = puissance_max(c), c.get("debut")
        if c.get("cat") not in SPORTIVES:  # la puissance ne fait pas la rareté d'un SUV ou d'une berline
            res[c["id"]] = 0.2
            continue
        if pm is None or an is None:
            res[c["id"]] = 0.4
            continue
        voisines = [puissance_max(v) for v in cartes if puissance_max(v) is not None
                    and v.get("debut") is not None and abs(v["debut"] - an) <= 10]
        res[c["id"]] = rang(pm, voisines)
    return res


def prestige(c):
    p = 0.0
    if c.get("course") or c.get("cat") == "Course":
        p += 0.45
    if "record" in (c.get("etiq") or []):
        p += 0.25
    if c.get("cat") == "Supercar":
        p += 0.45
    debut = c.get("debut") or 2000
    p += 0.35 if debut < 1960 else 0.2 if debut < 1980 else 0.0
    return borne(p)


def calculer(cartes):
    noto, perf = notoriete(cartes), performance(cartes)
    for c in cartes:
        p, p_info = production(c)
        n, n_info = noto[c["id"]]
        score = 100 * (POIDS["production"] * p + POIDS["notoriete"] * n
                       + POIDS["performance"] * perf[c["id"]] + POIDS["prestige"] * prestige(c))
        c.setdefault("scoreRarete", {})
        c["scoreRarete"].update({"score": round(score, 1), "detail": f"{p_info}, {n_info}"})
    ordre = sorted(cartes, key=lambda c: (-c["scoreRarete"]["score"], c["id"]))
    i = 0
    for niveau, part in NIVEAUX:
        nb = round(part * len(cartes)) if niveau != "com" else len(cartes) - i
        for c in ordre[i:i + nb]:
            c["rar"] = niveau
        i += nb
    return cartes


def main():
    cartes = json.loads(CARTES.read_text(encoding="utf-8"))
    avant = {c["id"]: c.get("rar") for c in cartes}
    calculer(cartes)
    if "--essai" in sys.argv:
        return cartes, avant
    CARTES.write_text(json.dumps(cartes, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(Counter(c["rar"] for c in cartes))


if __name__ == "__main__":
    main()
