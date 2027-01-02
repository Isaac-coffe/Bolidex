#!/usr/bin/env python3
"""Robot « Rareté » : calcule le niveau de rareté de chaque carte, sans intervention.

Trois signaux, chacun ramené entre 0 et 1 :
  1. Production (45 %) : moins d'exemplaires = plus rare, sur une échelle logarithmique
     (1 exemplaire = 1, 1 000 = 0,5, 1 million = 0). Production inconnue : estimation
     prudente selon le type de voiture (concept, course, série…).
  2. Notoriété : nombre de langues de Wikipédia qui ont un article (60 %) et visites
     moyennes par an sur 3 ans, toutes grandes langues additionnées (40 %). On ne compte que les cartes qui ont leur propre article : si plusieurs cartes
     partagent le même article (une génération et ses versions), ses chiffres ne disent
     rien de chaque version, et on prend une valeur neutre.
  3. Prestige (20 %) : voiture de course, record, supercar, ancienneté.

Le score donne un niveau par seuils fixes, réglés sur les 114 Porsche pour obtenir environ
6 % de légendaires, 12 % d'ultra rares, 20 % de rares, 27 % de peu communes et 35 % de communes.
Ces parts sont un repère, pas une obligation : une marque de supercars aura naturellement
plus de cartes rares, une marque populaire plus de communes.

Planchers automatiques, appliqués après la note :
  - voiture culte : une voiture très connue (article dans au moins 35 langues de Wikipédia) ne
    descend jamais sous « peu commune », et sous « rare » à partir de 55 langues, même produite à
    des millions d'exemplaires (2 CV, Coccinelle, Twingo, Lada Niva…) ;
  - valeur historique : une voiture d'avant 1960 connue dans au moins 25 langues ne descend
    jamais sous « rare » (Citroën Traction, Volkswagen Coccinelle…).
Quand plusieurs cartes partagent le même article (les générations d'un modèle), seule la
première génération reçoit ces planchers : c'est elle qui a fait la réputation du modèle.
Ces planchers ne font jamais monter une carte en « ultra rare » ou « légendaire ».

Deuxième temps : Claude relit le classement et ajuste les cartes mal classées (icônes
sous-notées, voitures surnotées), avec une raison écrite, dans data/rarete/ajustements.json.
Le robot applique ces ajustements à chaque passage et les liste dans data/rapport-rarete.md.
Les cartes marquées « verifie » ne changent jamais.

Rareté figée : une fois la série d'une marque validée, sa rareté est figée (« rar_fige ») et ne
change plus jamais, même si le robot est relancé des années plus tard : les joueurs qui possèdent
une carte gardent la même carte. Le robot continue de calculer « rar_algo » pour information.
Figer une série : python scripts/rarete.py --figer <liste> (par exemple porsche).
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
NIVEAUX = [("leg", 0.06), ("ultra", 0.12), ("rare", 0.20), ("peu", 0.27), ("com", 0.35)]  # repère
SEUILS = [("leg", 59.0), ("ultra", 52.5), ("rare", 36.0), ("peu", 27.5), ("com", 0.0)]  # score minimal
NOMS = {"leg": "légendaire", "ultra": "ultra rare", "rare": "rare", "peu": "peu commune", "com": "commune"}
AJUSTEMENTS = RACINE / "data" / "rarete" / "ajustements.json"
RAPPORT = RACINE / "data" / "rapport-rarete.md"
# Production inconnue : estimation prudente selon le type (0 = très produite, 1 = pièce unique).
PRODUCTION_INCONNUE = {"Course": 0.60, "Supercar": 0.50, "Curiosité": 0.50}
# Concept-cars (décision d'Isaac, 2 janvier 2027, écrite par Claude IA) : être construit à 1, 2 ou 3 exemplaires est
# normal pour un concept, ce n'est pas une rareté. Même note basse pour tous, quel que soit le nombre construit.
PRODUCTION_CONCEPT = 0.20
PRODUCTION_SERIE_SPECIALE = 0.35   # nom de version sportive ou limitée (RS, GT3, Speedster…)
PRODUCTION_INCONNUE_DEFAUT = 0.15  # voiture de série : sans doute produite en grand nombre
SPECIALES = re.compile(r"\b(RS|RSR|GT1|GT2|GT3|GT4|R|S/T|Speedster|Clubsport|Sport Classic|Safari|Dakar|"
                       r"Limited|Edition|Evo|Evoluzione|Stradale|Competizione|Homologation)\b", re.I)


def borne(x):
    return max(0.0, min(1.0, x))


def production(c):
    """1 exemplaire = 1 ; 100 = 0,6 ; 1 000 = 0,4 ; 10 000 = 0,2 ; 100 000 et plus = 0."""
    if c.get("cat") == "Concept":
        return PRODUCTION_CONCEPT, "concept : surtout la notoriété"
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
    # Visites : nouveau chiffre (toutes langues, moyenne sur 3 ans) dès qu'il existe. Chaque carte est
    # comparée aux cartes mesurées de la même façon (les anciennes séries, figées, gardent l'ancien chiffre).
    def nb_vues(sc):
        return sc.get("vuesAn") if sc.get("vuesAn") is not None else (sc.get("vues12m") or 0)

    def mesure(sc):
        return "an" if sc.get("vuesAn") is not None else "12m"
    vues = {m: [math.log10(1 + nb_vues(c["scoreRarete"])) for c in avec if mesure(c["scoreRarete"]) == m]
            for m in ("an", "12m")}
    res = {}
    for c in cartes:
        s = c.get("scoreRarete") or {}
        if not s.get("langues"):
            res[c["id"]] = (0.3, "notoriété inconnue")
            continue
        brut = 0.6 * rang(s["langues"], langues) + 0.4 * rang(math.log10(1 + nb_vues(s)), vues[mesure(s)])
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
        pm, an = puissance_max(c), c.get("debut") or None  # une date vide ("") compte comme inconnue
        if c.get("cat") not in SPORTIVES:  # la puissance ne fait pas la rareté d'un SUV ou d'une berline
            res[c["id"]] = 0.2
            continue
        if pm is None or an is None:
            res[c["id"]] = 0.4
            continue
        voisines = [puissance_max(v) for v in cartes if puissance_max(v) is not None
                    and isinstance(v.get("debut"), int) and abs(v["debut"] - an) <= 10]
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


def niveau(score):
    return next(n for n, seuil in SEUILS if score >= seuil)


ORDRE = ["com", "peu", "rare", "ultra", "leg"]
CULTE_PEU, CULTE_RARE = 35, 55      # langues de Wikipédia
HISTORIQUE_AVANT, HISTORIQUE_LANGUES = 1960, 25


def planchers(cartes):
    """Niveau minimal de chaque carte (voiture culte, valeur historique), avec sa raison."""
    familles = {}
    for c in cartes:
        if c.get("wikidata"):
            familles.setdefault(c["wikidata"], []).append(c)
    res = {}
    for c in cartes:
        langues = (c.get("scoreRarete") or {}).get("langues") or 0
        famille = familles.get(c.get("wikidata"), [c])
        premiere = min(famille, key=lambda x: (x.get("debut") or 9999, x["id"])) is c
        if not premiere or not langues:
            continue
        if langues >= CULTE_RARE:
            res[c["id"]] = ("rare", f"voiture culte ({langues} langues)")
        elif langues >= CULTE_PEU:
            res[c["id"]] = ("peu", f"voiture culte ({langues} langues)")
        if (c.get("debut") or 9999) < HISTORIQUE_AVANT and langues >= HISTORIQUE_LANGUES:
            res[c["id"]] = ("rare", f"valeur historique ({c['debut']}, {langues} langues)")
    return res


# Standing (règles d'Isaac, décembre 2026, écrites par Claude IA) : une voiture de sport ou de luxe
# n'est jamais « commune », même produite en nombre ; « commune » reste pour les voitures qu'on croise
# tous les jours dans la rue. Ces planchers passent avant le plafond des voitures de série et avant les
# ajustements de Claude, sauf ajustement marqué « exception » (cas particulier écrit et justifié).
SPORT = {"Sportive", "Supercar", "Grand tourisme", "Course"}
LUXE = {"Ferrari", "Lamborghini", "Maserati", "Bugatti", "Pagani", "McLaren", "Aston Martin",
        "Rolls-Royce", "Bentley", "Koenigsegg", "Facel Vega"}


def plancher_standing(c):
    """Niveau minimal lié au standing de la voiture, avec sa raison (ou None)."""
    res = None
    if c.get("cat") in SPORT:
        res = ("peu", "voiture de sport")
        if (puissance_max(c) or 0) >= 600:
            res = ("rare", f"voiture de sport de {puissance_max(c)} ch")
    if c.get("marque") in LUXE and (c.get("debut") or 0) >= 1950 and c.get("cat") != "Concept":
        res = ("rare", f"marque de luxe ({c['marque']})")
    return res


def plafond_serie(c):
    """Voiture de route récente (1970 et après) dont on ne connaît pas la production : c'est presque
    toujours une voiture de série produite à des milliers d'exemplaires (les séries limitées annoncent
    leur nombre). Elle ne monte pas au-dessus de « peu commune », sauf ajustement écrit de Claude.
    Ajouté par Claude (IA) après la série Ferrari, où ce cas faisait passer 30 cartes de série en « rare »."""
    prod = c.get("prod")
    inconnue = prod in (None, "", []) or prod == 0
    return (inconnue and c.get("cat") not in ("Course", "Concept", "Curiosité")
            and (c.get("debut") or 0) >= 1970 and not SPECIALES.search(c.get("nom") or ""))


def calculer(cartes, ajustements):
    noto, perf, mini = notoriete(cartes), performance(cartes), planchers(cartes)
    for c in cartes:
        p, p_info = production(c)
        n, n_info = noto[c["id"]]
        score = 100 * (POIDS["production"] * p + POIDS["notoriete"] * n
                       + POIDS["performance"] * perf[c["id"]] + POIDS["prestige"] * prestige(c))
        c.setdefault("scoreRarete", {})
        c["scoreRarete"].update({"score": round(score, 1), "detail": f"{p_info}, {n_info}"})
        c["rar_algo"] = niveau(score)
        if c["id"] in mini and ORDRE.index(mini[c["id"]][0]) > ORDRE.index(c["rar_algo"]):
            c["rar_algo"] = mini[c["id"]][0]
            c["scoreRarete"]["detail"] += f", plancher : {mini[c['id']][1]}"
        if plafond_serie(c) and ORDRE.index(c["rar_algo"]) > ORDRE.index("peu"):
            c["rar_algo"] = "peu"
            c["scoreRarete"]["detail"] += ", plafond : voiture de série à production inconnue"
        st = plancher_standing(c)
        if st and ORDRE.index(st[0]) > ORDRE.index(c["rar_algo"]):
            c["rar_algo"] = st[0]
            c["scoreRarete"]["detail"] += f", plancher : {st[1]}"
        if c.get("verifie") is True or c.get("rar_fige") is True:
            continue  # rareté figée : elle ne change plus jamais
        aj = ajustements.get(c["id"])
        c["rar"] = aj["niveau"] if aj and aj.get("niveau") in NOMS else c["rar_algo"]
        if st and not (aj and aj.get("exception")) and ORDRE.index(st[0]) > ORDRE.index(c["rar"]):
            c["rar"] = st[0]
    return cartes


def rapport(cartes, ajustements):
    total = Counter(c["rar"] for c in cartes)
    lignes = ["# Rapport du robot Rareté", "",
              "| Niveau | Cartes | Part | Repère |", "| --- | --- | --- | --- |"]
    for n, part in NIVEAUX:
        lignes.append(f"| {NOMS[n]} | {total[n]} | {round(100 * total[n] / len(cartes))} % | {round(100 * part)} % |")
    series = Counter(c.get("liste") or "porsche" for c in cartes)
    lignes += ["", "## Par série", "", "| Série | " + " | ".join(NOMS[n] for n, _ in NIVEAUX) + " |",
               "| --- |" + " --- |" * len(NIVEAUX)]
    for serie in sorted(series):
        cpt = Counter(c["rar"] for c in cartes if (c.get("liste") or "porsche") == serie)
        lignes.append(f"| {serie} | " + " | ".join(str(cpt[n]) for n, _ in NIVEAUX) + " |")
    lignes += ["", "## Ajustements de Claude", "", "| Carte | Algorithme | Retenu | Raison |", "| --- | --- | --- | --- |"]
    par_id = {c["id"]: c for c in cartes}
    for cid, aj in sorted(ajustements.items()):
        c = par_id.get(cid)
        if c:
            lignes.append(f"| {c['nom']} | {NOMS[c['rar_algo']]} | {NOMS[c['rar']]} | {aj.get('raison', '')} |")
    lignes += ["", "## À relire en priorité", "",
               "Production inconnue et article partagé : l'algorithme a peu d'informations sur ces cartes.", ""]
    lignes += [f"- {c['nom']} : {NOMS[c['rar']]} (score {c['scoreRarete']['score']})" for c in cartes
               if c["id"] not in ajustements and "estimée" in c["scoreRarete"]["detail"] and "partagé" in c["scoreRarete"]["detail"]]
    RAPPORT.write_text("\n".join(lignes) + "\n", encoding="utf-8")


def main():
    cartes = json.loads(CARTES.read_text(encoding="utf-8"))
    # Série secrète (voitures volantes) : rareté « secret » à part, jamais calculée (Isaac, Claude IA, 26/12/2026).
    secretes = [c for c in cartes if c.get("liste") == "secrete"]
    cartes = [c for c in cartes if c.get("liste") != "secrete"]
    avant = {c["id"]: c.get("rar") for c in cartes}
    ajustements = json.loads(AJUSTEMENTS.read_text(encoding="utf-8")) if AJUSTEMENTS.exists() else {}
    ajustements = {k: v for k, v in ajustements.items() if not k.startswith("_")}
    # Une série figée ne bouge plus du tout, même sa note interne : sinon chaque nouvelle série
    # réécrit les scores de tout le catalogue et crée des conflits (vu avec Renault). Ajouté par Claude (IA).
    figees_avant = {c["id"]: json.loads(json.dumps(c)) for c in cartes if c.get("rar_fige")}
    calculer(cartes, ajustements)
    cartes[:] = [figees_avant.get(c["id"], c) for c in cartes]
    if "--figer" in sys.argv:
        liste = sys.argv[sys.argv.index("--figer") + 1]
        figees = [c for c in cartes if (c.get("liste") or "porsche") == liste]
        for c in figees:
            c["rar_fige"] = True
        print(f"Rareté figée pour {len(figees)} cartes de la série {liste}")
    if "--essai" in sys.argv:
        return cartes, avant
    CARTES.write_text(json.dumps(cartes + secretes, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    rapport(cartes, ajustements)
    print(Counter(c["rar"] for c in cartes))


if __name__ == "__main__":
    main()
    # Depuis le 26/12/2026 (choix d'Isaac, écrit par Claude IA), la rareté des cartes est celle de la version 2
    # (scripts/rarete2.py). Le robot lance toujours ce script : la version 1 calcule les notes, puis la
    # version 2 écrit le niveau de chaque carte.
    if "--essai" not in sys.argv:
        import subprocess
        subprocess.run([sys.executable, str(Path(__file__).with_name("rarete2.py")), "--appliquer"], check=True)
