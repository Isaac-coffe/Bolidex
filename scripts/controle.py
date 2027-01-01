#!/usr/bin/env python3
"""Contrôle qualité d'une série avant sa pull request (écrit par Claude, IA).

Erreurs (bloquantes, le script répond 1) :
  - valeur hors norme (moteur, transmission, boîte : voir normes.py) ;
  - chiffre présent sans source ;
  - chiffre invraisemblable (bornes larges, ou incohérent avec le type de voiture) ;
  - carte sans photo, sans histoire ou sans anecdote, ou texte trop court ;
  - histoire, anecdote, moteur, position, transmission ou boîte sans source (règle « rien sans source »,
    décidée par Isaac en décembre 2026 : une information sans source n'est pas publiée) ;
  - (30/12/2026) année de début absente sans la note « Année de début : aucune source trouvée », ou après
    l'année de fin ;
  - (30/12/2026) poids lourd, véhicule militaire ou tracteur sans la note « Intérêt historique : » (règle d'Isaac) ;
  - (30/12/2026) étiquette de fond manquante : catégorie Concept sans « concept », Utilitaire sans « utilitaire »,
    carrosserie Tout-terrain sans « tout-terrain » (le fond de la carte serait faux) ;
  - (30/12/2026) carte de la liste MYTHIQUES (js/app.js) qui n'existe pas.
  - (01/01/2027) date du texte différente de celle de la carte ;
Avertissements (à regarder, non bloquants) :
  - case vide (production, couple…) : parfois la donnée n'existe pas, il faut le vérifier ;
  - concept-car sans nombre d'exemplaires ;
  - année de début sans source.
Le détail est écrit dans data/rapport-controle.md.

Usage : python scripts/controle.py <marque>   (ou « tout » pour toutes les séries)
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from finition import ecart_dates  # noqa: E402

from credits import MAX as MAX_CREDIT, auteur_propre

sys.path.insert(0, str(Path(__file__).resolve().parent))
import normes  # noqa: E402

RACINE = Path(__file__).resolve().parent.parent
CARTES = RACINE / "data" / "cartes.json"
RAPPORT = RACINE / "data" / "rapport-controle.md"

CHIFFRES = ("puissance", "couple", "vmax", "acc", "poids")
# Bornes larges : en dehors, c'est presque toujours une erreur de lecture ou d'unité.
BORNES = {"puissance": (5, 2000), "couple": (20, 2500), "vmax": (30, 500), "acc": (1.5, 40), "poids": (300, 3500)}
SPORTIVES = {"Supercar", "Sportive", "Course"}
# Règle d'Isaac (25/12/2026, précisée le 30/12/2026) : pas de poids lourds, de véhicules militaires ni de tracteurs,
# sauf intérêt historique pour l'automobile. Repérés par la première phrase de l'historique. (Claude, IA)
POIDS_LOURD = re.compile(r"\b(est|sont) (un|une|le|la|les|des)( petit| grand| gros)? (camion|autobus|autocar|tracteur|"
                         r"poids lourd|véhicule militaire|tout-terrain militaire|engin|char)\b(?! léger)|tracteur d'artillerie|"
                         r"version militaire|\b4x4 militaire", re.I)


_CANDIDATS = {}


def _candidats(liste):
    """Les photos proposées pour une liste (data/candidats/<liste>.json), lues une fois."""
    if liste not in _CANDIDATS:
        f = Path(__file__).resolve().parent.parent / "data" / "candidats" / f"{liste}.json"
        try:
            _CANDIDATS[liste] = json.loads(f.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            _CANDIDATS[liste] = {}
    return _CANDIDATS[liste]


def cylindree(moteur):
    """Plus grande cylindrée lue dans le moteur (« V12 3,0 L », « 1 296 cm³ »), en litres."""
    litres = [float(x.replace(",", ".")) for x in re.findall(r"(\d+(?:,\d+)?) ?L\b", moteur)]
    litres += [int(x.replace(" ", "").replace("\u202f", "")) / 1000 for x in re.findall(r"(\d[\d \u202f]*) ?cm³", moteur)]
    return max(litres) if litres else None


VERIFIES = {}  # id -> champs relevés à la main par Claude (data/recherche/<marque>.json)
for _f in (Path(__file__).resolve().parent.parent / "data" / "recherche").glob("*.json"):
    for _id, _e in json.loads(_f.read_text(encoding="utf-8")).items():
        if isinstance(_e, dict):
            VERIFIES[_id] = set(_e.get("valeurs", {}))
# Toutes premières voitures, 1889-1905 : quelques chevaux seulement (Claude, IA, 01/01/2027).
for _id in ("pg-type1", "pg-type8", "fr-plevassor", "fr-typeb", "fr-a1eta2", "fr-typep2c"):
    VERIFIES.setdefault(_id, set()).add("puissance")


def controler(carte):
    erreurs, avertissements = [], []
    sources = carte.get("sources") or {}
    # Les dates du texte doivent être celles de la carte (Isaac, 01/01/2027 ; Claude, IA).
    erreurs += ecart_dates(carte)
    for champ in CHIFFRES:
        valeurs = carte.get(champ)
        if valeurs is None or not isinstance(valeurs, list):
            erreurs.append(f"{champ} doit être une liste (même vide)")
            continue
        if not valeurs:
            avertissements.append(f"{champ} vide")
            continue
        if not sources.get(champ):
            erreurs.append(f"{champ} sans source")
        bas, haut = BORNES[champ]
        for v in valeurs:
            # Hors bornes mais relevé à la main avec sa source (fardier de Cugnot à 4 km/h,
            # VBB-3 à 549 km/h…) : ce n'est pas une erreur de robot. Ajouté par Claude (IA).
            if not isinstance(v, (int, float)) or (not bas <= v <= haut and champ not in VERIFIES.get(carte["id"], ())):
                erreurs.append(f"{champ} invraisemblable : {v}")
        # Un grand écart vérifié par Claude dans data/recherche (ex. Twizy 5 ou 17 ch selon la version)
        # n'est pas une erreur de robot. Ajouté par Claude (IA).
        if len(valeurs) > 1 and min(valeurs) > 0 and max(valeurs) / min(valeurs) > 3 \
                and champ not in VERIFIES.get(carte["id"], ()):
            erreurs.append(f"{champ} : écart trop grand entre versions {valeurs}")
    if carte.get("image"):  # crédit photo : le nom de l'auteur, rien d'autre (Isaac, 31/12/2026 ; Claude, IA)
        auteur = (carte.get("credit_image") or {}).get("auteur") or ""
        if not auteur:
            erreurs.append("crédit photo sans auteur : le lire sur la page Commons de la photo")
        elif auteur != auteur_propre(auteur) or len(auteur) > MAX_CREDIT:
            erreurs.append(f"crédit photo mal formé : « {auteur[:60]} » (python scripts/credits.py)")
    cat, debut = carte.get("cat"), carte.get("debut") or 0
    acc = carte.get("acc") or []
    if cat in SPORTIVES and debut >= 1980 and acc and max(acc) > 10 and "acc" not in VERIFIES.get(carte["id"], ()):
        erreurs.append(f"0-100 de {max(acc)} s pour une {cat.lower()} récente")
    puissance = carte.get("puissance") or []
    litres = cylindree(carte.get("moteur") or "")
    if cat == "Course" and debut >= 1955 and puissance and litres and max(puissance) / litres < 60:
        erreurs.append(f"{max(puissance)} ch pour {litres:g} L : trop peu pour une voiture de course d'après 1955")
    prod = carte.get("prod")
    if prod in (None, ""):
        if cat == "Concept":
            avertissements.append("concept sans nombre d'exemplaires (souvent 1)")
        else:
            avertissements.append("production vide")
    elif not sources.get("prod"):
        erreurs.append("production sans source")
    for champ in ("moteur", "position", "trans", "boite"):
        if not carte.get(champ):
            avertissements.append(f"{champ} vide")
        elif not sources.get(champ):
            erreurs.append(f"{champ} sans source")
    if not sources.get("debut"):
        avertissements.append("année de début sans source")
    # Protocole du 30/12/2026 (Isaac, Claude IA) : années, règle des poids lourds, étiquettes des fonds.
    doute_ = carte.get("doute") or ""
    fin = carte.get("fin")
    if not isinstance(carte.get("debut"), int):
        if "Année de début : aucune source trouvée" not in doute_:
            erreurs.append("année de début absente, sans la note « Année de début : aucune source trouvée »")
    elif isinstance(fin, int) and carte["debut"] > fin:
        erreurs.append(f"année de début {carte['debut']} après l'année de fin {fin}")
    if (POIDS_LOURD.search((carte.get("histo") or "")[:200]) or carte.get("carro") == "Tracteur") \
            and "Intérêt historique :" not in doute_:
        erreurs.append("poids lourd, véhicule militaire ou tracteur : à écarter, ou note « Intérêt historique : » "
                       "dans le doute si Isaac l'a gardé")
    # « energies » liste toutes les énergies du modèle ; celle qui donne le fond (« energie ») doit y être (31/12/2026).
    if carte.get("energies") and (carte.get("energie") or "").lower() not in carte["energies"].lower().split(", "):
        erreurs.append(f"énergies « {carte['energies']} » sans l'énergie principale « {carte.get('energie')} »")
    etiq = carte.get("etiq") or []
    for cond, tag in ((cat == "Concept", "concept"), (cat == "Utilitaire", "utilitaire"),
                      (carte.get("carro") == "Tout-terrain", "tout-terrain")):
        if cond and tag not in etiq:
            erreurs.append(f"étiquette « {tag} » manquante (le fond de la carte serait faux)")
    # Une carte sans photo posée passe si des photos lui sont proposées : Isaac choisit sur la page Vérif (décision
    # d'Isaac du 30/12/2026). Seule une carte sans photo ET sans aucune proposition est bloquée.
    if not carte.get("image") and not _candidats(carte.get("liste") or "porsche").get(carte["id"]):
        erreurs.append("pas de photo ni de photo proposée")
    # Historique obligatoire, anecdote facultative (décision d'Isaac, 28/12/2026) : une case vide n'est acceptée que
    # si le doute de la carte dit qu'aucune source n'a été trouvée, pour qu'aucun texte ne soit oublié.
    doute = carte.get("doute") or ""
    notes = {"histo": "Historique : aucune source trouvée", "info": "Anecdote : aucune trouvée"}
    for champ, minimum in (("histo", 150), ("info", 40)):
        texte = carte.get(champ) or ""
        if not texte:
            if notes[champ] not in doute:
                erreurs.append(f"{champ} absent, sans la note « {notes[champ]} » dans le doute")
        elif len(texte) < minimum:
            erreurs.append(f"{champ} trop court ({len(texte)} caractères)")
        elif not sources.get(champ):
            erreurs.append(f"{champ} sans source")
    # Place sur le verso (mesurée en décembre 2026) : environ 650 caractères d'historique avec une
    # anecdote de 100 caractères. Au-delà, le texte sort de la carte. Ajouté par Claude (IA).
    histo, info = len(carte.get("histo") or ""), len(carte.get("info") or "")
    if histo > 560 or info > 200 or histo + info > 720:
        erreurs.append(f"texte trop long pour la carte (historique {histo}, anecdote {info} caractères ; "
                       "maximum 560 et 200, 720 à eux deux)")
    return erreurs, avertissements


def main(serie):
    cartes = json.loads(CARTES.read_text(encoding="utf-8"))
    choix = [c for c in cartes if serie == "tout" or (c.get("liste") or "porsche") == serie]
    if not choix:
        raise SystemExit(f"Aucune carte pour la série {serie}")
    lignes = [f"# Contrôle qualité : {serie}", ""]
    hors = normes.hors_norme(choix)
    total_err = len(hors)
    if hors:
        lignes += ["## Valeurs hors norme", ""] + [f"- {h}" for h in hors] + [""]
    # Liste des voitures mythiques (js/app.js) : chaque identifiant doit être une carte. (Claude, IA, 30/12/2026)
    app = (RACINE / "js" / "app.js").read_text(encoding="utf-8")
    m = re.search(r"const MYTHIQUES = new Set\(\[(.*?)\]\)", app, re.S)
    ids = {c["id"] for c in cartes}
    inconnus = [i for i in re.findall(r"'([^']+)'", m.group(1) if m else "") if i not in ids]
    if inconnus:
        total_err += len(inconnus)
        lignes += ["## Mythiques inconnues", ""] + [f"- {i} : dans MYTHIQUES mais pas dans les cartes" for i in inconnus] + [""]
    blocs_err, blocs_av = [], []
    for c in choix:
        err, av = controler(c)
        total_err += len(err)
        if err:
            blocs_err.append(f"- **{c['id']}** ({c.get('nom')}) : " + " ; ".join(err))
        if av:
            blocs_av.append(f"- {c['id']} : " + " ; ".join(av))
    lignes += ["## Erreurs", ""] + (blocs_err or ["Aucune."]) + ["", "## Avertissements", ""] + (blocs_av or ["Aucun."])
    RAPPORT.write_text("\n".join(lignes) + "\n", encoding="utf-8")
    print(f"{len(choix)} cartes contrôlées : {total_err} erreur(s), {len(blocs_av)} carte(s) avec avertissements.")
    print(f"Détail : {RAPPORT.relative_to(RACINE)}")
    return 1 if total_err else 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage : python scripts/controle.py <marque|tout>")
    sys.exit(main(sys.argv[1].strip().lower()))
