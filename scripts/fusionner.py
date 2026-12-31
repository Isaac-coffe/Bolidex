#!/usr/bin/env python3
"""Fusionne la recherche de Claude dans les cartes (écrit par Claude, IA).

Pendant que les robots tournent, Claude écrit ses recherches dans un fichier à part,
data/recherche/<marque>.json, pour ne jamais se marcher dessus avec eux. Une fois les robots
terminés, ce script recopie ces valeurs dans data/cartes.json : elles passent toujours devant
ce que les robots ont trouvé, puisqu'elles ont été vérifiées à la main.

Format du fichier, une entrée par carte :
  "fer-f40": {
    "valeurs": {"puissance": [478], "moteur": "V8 2,9 L biturbo", "histo": "…", "info": "…"},
    "sources": {"puissance": "https://…", "histo": "https://…"},
    "notes": "faits relevés pendant la recherche, avec leurs sources",
    "doute": "facultatif : ce que l'utilisateur doit regarder en priorité"
  }
Une valeur vide ([] ou "") efface le champ : c'est ainsi qu'on retire un chiffre faux.
Les cartes marquées « verifie » ne changent jamais.

Usage : python scripts/fusionner.py <marque>
"""
import json
import re
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
CARTES = RACINE / "data" / "cartes.json"
RECHERCHE = RACINE / "data" / "recherche"

# Champs que la recherche a le droit de remplir.
CHAMPS = {"pays", "nom", "modele", "code", "debut", "fin", "cat", "carro", "course", "etiq", "energie", "energies",
          "puissance", "couple", "vmax", "acc", "poids", "prod", "prodApprox", "prodTxt",
          "moteur", "position", "trans", "boite", "histo", "info", "wiki_fr", "wiki_en", "wikidata"}
LISTES = {"puissance", "couple", "vmax", "acc", "poids"}  # toujours des listes, jamais null


def fusionner(marque):
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]*", marque):
        raise SystemExit("Nom de marque invalide")
    chemin = RECHERCHE / f"{marque}.json"
    recherche = json.loads(chemin.read_text(encoding="utf-8"))
    cartes = json.loads(CARTES.read_text(encoding="utf-8"))
    par_id = {c["id"]: c for c in cartes}
    inconnues, changes = [], 0
    for cid, entree in recherche.items():
        if cid.startswith("_"):
            continue
        carte = par_id.get(cid)
        if carte is None:
            inconnues.append(cid)
            continue
        if carte.get("verifie") is True:
            continue
        sources = carte.setdefault("sources", {})
        for champ, valeur in (entree.get("valeurs") or {}).items():
            if champ not in CHAMPS:
                raise SystemExit(f"{cid} : champ inconnu « {champ} »")
            if champ in LISTES and valeur is None:
                valeur = []
            if carte.get(champ) != valeur:
                carte[champ] = valeur
                changes += 1
            if valeur in ("", [], None):
                sources.pop(champ, None)
            elif (entree.get("sources") or {}).get(champ):
                sources[champ] = entree["sources"][champ]
        if entree.get("doute"):
            carte["doute"] = entree["doute"]
        else:
            carte.pop("doute", None)
    if inconnues:
        raise SystemExit(f"Cartes absentes de cartes.json : {', '.join(inconnues)}")
    CARTES.write_text(json.dumps(cartes, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{changes} valeur(s) mises à jour depuis {chemin.relative_to(RACINE)}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage : python scripts/fusionner.py <marque>")
    fusionner(sys.argv[1].strip().lower())
