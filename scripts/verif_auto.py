# -*- coding: utf-8 -*-
"""Vérification automatique des anciennes séries (catalogue).

Écrit par Claude (IA) le 25/12/2026, à la demande d'Isaac Coffe.

Applique aux rapports du robot Confirmations (data/confirmations/<liste>.json)
les trois règles validées par Isaac le 25/12/2026 :

  1. Un chiffre confirmé seulement par un registre officiel (statut « registre »)
     compte comme recoupé : le registre est la deuxième source.
  2. Un chiffre « partiel » est gardé quand au moins une autre source tombe
     entièrement dans la fourchette de la carte.
  3. Une case vide est remplie quand deux pistes indépendantes concordent.
     Deux formes du même article (par exemple « wikipedia fr » et
     « tableau fr », même adresse) ne comptent que pour une source.
     Deux pistes concordent quand leurs bornes diffèrent de 3 % au plus.
     Prudence ajoutée par Claude (IA) après un premier essai : les pistes lues
     dans le texte courant (« texte xx ») ne comptent pas, car elles ramassent
     des nombres sans rapport (un « 500 » qui est une série limitée…), et une
     case n'est pas remplie quand un même article rempliraient le même champ
     sur plusieurs cartes (article partagé par des variantes).

Le script ne touche pas cartes.json : il écrit ses décisions dans
data/verification/auto-catalogue.json et la liste de ce qui reste à vérifier
à la main dans data/verification/reste-catalogue.json.
"""
import glob
import json
import os

# Remplissages refusés après relecture par Claude (IA), le 25/12/2026 : la carte
# est une variante et l'une des pistes décrit le modèle de base.
REFUS = {
    ("911gt3r", "puissance"): "l'article allemand décrit la 911 GT3 de route",
    ("911gt3r", "vmax"): "l'article allemand décrit la 911 GT3 de route",
    ("911gt3r", "poids"): "l'article allemand décrit la 911 GT3 de route",
    ("924cgt", "vmax"): "les articles décrivent toute la gamme 924, pas la Carrera GT",
    ("ren-clios1600", "couple"): "chiffres de la Clio II de série, pas de la voiture de rallye",
}

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(ICI)
TOLERANCE = 0.03  # 3 % d'écart au plus entre deux pistes « concordantes »


def article(url):
    """Adresse de l'article sans ancre : deux formes du même article comptent une fois."""
    return (url or "").split("#")[0].rstrip("/").lower()


def dedans(avis, carte):
    """Vrai si la fourchette de la source est entièrement dans celle de la carte."""
    lo, hi = min(carte), max(carte)
    a, b = avis
    return lo - 1e-9 <= a and b <= hi + 1e-9


def proches(x, y):
    return abs(x - y) <= TOLERANCE * max(abs(x), abs(y), 1e-9)


def arrondi(v, champ):
    if champ == "acc":
        return round(v, 1)
    return int(round(v))


def concordance(pistes, champ):
    """Cherche deux pistes d'articles différents qui concordent.

    Rend (valeur, [urls]) ou None. La valeur est la fourchette commune
    (du plus petit minimum au plus grand maximum des pistes retenues).
    """
    chiffrees = [p for p in pistes if isinstance(p.get("valeur"), list) and len(p["valeur"]) == 2
                 and not str(p.get("source", "")).startswith("texte")]
    for i, p in enumerate(chiffrees):
        groupe = [p]
        for q in chiffrees[i + 1:]:
            if article(q["url"]) in {article(g["url"]) for g in groupe}:
                continue
            if proches(p["valeur"][0], q["valeur"][0]) and proches(p["valeur"][1], q["valeur"][1]):
                groupe.append(q)
        if len(groupe) >= 2:
            lo = min(g["valeur"][0] for g in groupe)
            hi = max(g["valeur"][1] for g in groupe)
            valeur = [arrondi(lo, champ)] if proches(lo, hi) else [arrondi(lo, champ), arrondi(hi, champ)]
            return valeur, [g["url"] for g in groupe]
    return None


def main():
    auto, reste = {}, {}
    compte = {"registre": 0, "partiel gardé": 0, "case remplie": 0,
              "source unique": 0, "partiel qui déborde": 0, "case vide": 0}
    for chemin in sorted(glob.glob(os.path.join(RACINE, "data/confirmations/*.json"))):
        if os.path.basename(chemin).startswith("manuel"):
            continue
        liste = os.path.basename(chemin)[:-5]
        for cid, carte in json.load(open(chemin, encoding="utf-8")).items():
            for champ, x in carte.get("chiffres", {}).items():
                statut, valeur = x.get("statut"), x.get("valeur")
                decision = None
                if statut == "registre":
                    decision = {"regle": 1, "decision": "ok",
                                "note": "confirmé par un registre officiel"}
                    compte["registre"] += 1
                elif statut == "partiel" and isinstance(valeur, list) and all(
                        isinstance(v, (int, float)) for v in valeur):
                    dans = [a for a in x.get("avis", []) if a.get("valeur") and dedans(a["valeur"], valeur)]
                    if dans:
                        decision = {"regle": 2, "decision": "ok",
                                    "note": "une source tombe dans la fourchette : " + dans[0]["source"],
                                    "url": dans[0]["url"]}
                        compte["partiel gardé"] += 1
                    else:
                        compte["partiel qui déborde"] += 1
                elif statut == "vide":
                    # La production n'est jamais remplie d'office : chiffre trop fragile
                    # (total d'une famille, prototype, série limitée…).
                    trouve = None if champ == "prod" else concordance(x.get("pistes", []), champ)
                    if trouve and (cid, champ) in REFUS:
                        trouve = None
                    if trouve:
                        decision = {"regle": 3, "decision": "remplir", "valeur": trouve[0],
                                    "url": trouve[1][0], "sources": trouve[1],
                                    "note": "deux sources indépendantes concordent"}
                        compte["case remplie"] += 1
                    elif x.get("pistes"):
                        compte["case vide"] += 1
                elif statut == "source unique":
                    compte["source unique"] += 1
                if decision:
                    auto.setdefault(cid, {"liste": liste, "nom": carte.get("nom")})[champ] = decision
                elif statut in ("source unique", "partiel") or (statut == "vide" and x.get("pistes")):
                    reste.setdefault(cid, {"liste": liste, "nom": carte.get("nom")})[champ] = {
                        "statut": statut, "valeur": valeur, "source_carte": x.get("source_carte"),
                        "avis": x.get("avis", []), "pistes": x.get("pistes", [])}
    # Garde-fou « article partagé » : mêmes articles, même champ, plusieurs cartes.
    usages = {}
    for cid, champs in auto.items():
        for champ, d in champs.items():
            if isinstance(d, dict) and d.get("regle") == 3:
                for u in d["sources"]:
                    usages.setdefault((champ, article(u)), set()).add(cid)
    # Même champ, même valeur sur plusieurs cartes : souvent un article redirigé.
    for cid, champs in auto.items():
        for champ, d in champs.items():
            if isinstance(d, dict) and d.get("regle") == 3:
                usages.setdefault((champ, json.dumps(d["valeur"])), set()).add(cid)
    for (champ, _), cartes in usages.items():
        if len(cartes) < 2:
            continue
        for cid in cartes:
            d = auto[cid].pop(champ, None)
            if d is None:
                continue
            compte["case remplie"] -= 1
            compte["case vide"] += 1
            reste.setdefault(cid, {"liste": auto[cid]["liste"], "nom": auto[cid]["nom"]})[champ] = {
                "statut": "vide", "valeur": None, "pistes": [{"url": u} for u in d["sources"]],
                "note": "article partagé avec " + ", ".join(c for c in cartes if c != cid)}
    dossier = os.path.join(RACINE, "data/verification")
    os.makedirs(dossier, exist_ok=True)
    json.dump(auto, open(os.path.join(dossier, "auto-catalogue.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    json.dump(reste, open(os.path.join(dossier, "reste-catalogue.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print(json.dumps(compte, ensure_ascii=False))


if __name__ == "__main__":
    main()
