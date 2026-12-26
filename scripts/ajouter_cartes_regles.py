# -*- coding: utf-8 -*-
"""Cartes ajoutées après les nouvelles règles du 25/12/2026 (Claude, IA).

Écrit par Claude (IA) à la demande d'Isaac Coffe. Isaac a décidé ce jour-là :
  - les concepts suivent la règle des autres modèles de niveau A (article dans
    3 langues au moins et photo libre) au lieu du seuil de 5 langues ;
  - les utilitaires légers qu'on conduit avec le permis B sont gardés ;
  - les poids lourds et les véhicules militaires sont écartés.

Le tri du 24/12 (data/inventaire/tri-<pays>.csv) avait été fait avec les
anciennes règles. Les modèles qui changent de décision sont listés dans
data/inventaire/delta-regles-25-12-2026.json :
  - « concepts » et « util » : une carte de départ est créée, comme le fait
    scripts/creer_cartes_inventaire.py (même forme, mêmes listes « -maj ») ;
  - « pl » : le modèle va au registre data/ecartees.csv avec sa raison.
Les concepts qui étaient au registre des écartés en sont retirés, et les
fichiers de tri sont mis à jour pour garder la trace de la nouvelle décision.

À lancer une seule fois. Relancé, il ne crée pas de doublon (il saute les
fiches Wikidata qui ont déjà une carte).
"""
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from creer_cartes_inventaire import DATE, PAYS, PREFIXE, categorie, slug  # noqa: E402

RACINE = Path(__file__).resolve().parent.parent
LISTE_MARQUE = {"Citroën": "citroen", "Renault": "renault", "Peugeot": "peugeot", "DS Automobiles": "ds",
                "DS": "ds", "Alfa Romeo": "alfaromeo", "Fiat": "fiat", "Lancia": "lancia", "Ferrari": "ferrari",
                "Lamborghini": "lamborghini", "Maserati": "maserati", "Bugatti": "bugatti", "Alpine": "alpine",
                "Porsche": "porsche"}
# Corrections de marque relevées à la main (Claude, IA) : Wikidata range ces modèles sous une autre marque.
MARQUE_CORRIGEE = {"Iveco Massif": "Iveco", "Fiat 508F": "Fiat", "DS Automobiles": "DS"}
RAISON_PL = "poids lourd ou véhicule militaire : écarté par la règle d'Isaac du 25/12/2026"


def main():
    delta = json.loads((RACINE / "data/inventaire/delta-regles-25-12-2026.json").read_text(encoding="utf-8"))
    cartes = json.loads((RACINE / "data/cartes.json").read_text(encoding="utf-8"))
    ids = {c["id"] for c in cartes}
    qids = {c.get("wikidata") for c in cartes}
    inv = {}
    for pays in ("france", "italie", "porsche"):
        for d in json.loads((RACINE / f"data/inventaire/{pays}.json").read_text(encoding="utf-8")):
            inv[d["qid"]] = d
    nouvelles, nouveaux_ecartes, decisions = [], [], {}
    for groupe in ("concepts", "util"):
        for pays, r in delta[groupe]:
            if r["qid"] in qids:
                continue
            d = inv.get(r["qid"], {})
            marque = MARQUE_CORRIGEE.get(r["nom"]) or MARQUE_CORRIGEE.get(r["marque"]) or r["marque"]
            liste = LISTE_MARQUE.get(r["marque"]) or LISTE_MARQUE.get(marque) or pays
            nom = r["nom"]
            for m in {marque, r["marque"]}:
                if m and nom.lower().startswith(m.lower() + " "):
                    nom = nom[len(m) + 1:]
            base = f"{PREFIXE.get(liste, 'x')}-{slug(nom)}"
            cid, n = base, 2
            while cid in ids:
                cid, n = f"{base}{n}", n + 1
            ids.add(cid)
            debut = d.get("debut")
            cat, course, sil = categorie(r["nom"], debut, groupe == "concepts")
            if groupe == "util":
                cat, sil = "Utilitaire", "suv"
            raison = ("concept de niveau A (3 langues et photo) : gardé par la règle d'Isaac du 25/12/2026"
                      if groupe == "concepts" else
                      "utilitaire léger (permis B) : gardé par la règle d'Isaac du 25/12/2026")
            nouvelles.append({
                "id": cid, "nom": nom, "marque": marque, "modele": nom, "pays": PAYS[pays],
                "debut": debut or "", "fin": d.get("fin") or "", "cat": cat, "carro": "", "course": course,
                "energie": "", "etiq": ["concept"] if cat == "Concept" else [], "sil": sil,
                "wikidata": r["qid"], "wiki_fr": d.get("wiki_fr", ""), "wiki_en": d.get("wiki_en", ""),
                "liste": f"{liste}-maj", "maj_inventaire": DATE,
                "doute": f"Carte créée le {DATE} depuis l'inventaire Wikidata (Claude, IA), {raison} ; "
                         f"catégorie et silhouette devinées d'après le nom et l'année, à vérifier.",
                "sources": {"wikidata": f"https://www.wikidata.org/wiki/{r['qid']}"},
            })
            decisions[r["qid"]] = ("ajouter", f"{liste}", raison)
    for pays, r in delta["pl"]:
        nouveaux_ecartes.append({"qid": r["qid"], "nom": r["nom"], "marque": r["marque"], "annees": r["annees"],
                                 "raison": RAISON_PL, "categorie_raison": "poids lourd ou militaire",
                                 "langues_wikipedia": r["langues"], "image_libre": r["image"], "lien": r["lien"],
                                 "date": DATE, "decide_par": "Isaac (règle), appliquée par Claude (IA)"})
        decisions[r["qid"]] = ("écarter", "", RAISON_PL)

    cartes.extend(nouvelles)
    (RACINE / "data/cartes.json").write_text(json.dumps(cartes, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Listes « -maj » des robots : une ligne par nouvelle carte.
    for c in nouvelles:
        chemin = RACINE / "data/sources" / f"{c['liste']}.csv"
        champs = ["id", "nom", "wiki_fr", "wiki_en", "wikidata", "image_commons", "commons_categorie"]
        lignes = list(csv.DictReader(chemin.open(encoding="utf-8"))) if chemin.exists() else []
        lignes.append({"id": c["id"], "nom": c["nom"], "wiki_fr": c["wiki_fr"], "wiki_en": c["wiki_en"],
                       "wikidata": c["wikidata"], "image_commons": "", "commons_categorie": ""})
        with chemin.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=champs)
            w.writeheader()
            w.writerows({k: l.get(k, "") for k in champs} for l in lignes)

    # Registre des écartés : on retire ceux qui ont maintenant une carte, on ajoute les poids lourds.
    chemin = RACINE / "data/ecartees.csv"
    anciens = list(csv.DictReader(chemin.open(encoding="utf-8")))
    cols = list(anciens[0].keys())
    gardes = {q for q, (dec, _, _) in decisions.items() if dec == "ajouter"}
    lignes = [l for l in anciens if l["qid"] not in gardes]
    deja = {l["qid"] for l in lignes}
    lignes += [l for l in nouveaux_ecartes if l["qid"] not in deja]
    with chemin.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows({k: l.get(k, "") for k in cols} for l in lignes)

    # Fichiers de tri : nouvelle décision, pour la traçabilité.
    for pays in ("france", "italie", "porsche"):
        chemin = RACINE / f"data/inventaire/tri-{pays}.csv"
        lignes = list(csv.DictReader(chemin.open(encoding="utf-8")))
        cols = list(lignes[0].keys())
        for l in lignes:
            if l["qid"] in decisions:
                dec, liste, raison = decisions[l["qid"]]
                l["decision"], l["raison"] = dec, raison
                if liste:
                    l["liste"] = liste
        with chemin.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=cols)
            w.writeheader()
            w.writerows(lignes)

    from collections import Counter
    print(len(nouvelles), "cartes créées :", Counter(c["liste"] for c in nouvelles))
    print(len(nouveaux_ecartes), "poids lourds ou militaires au registre ;", len(gardes), "retirés du registre")


if __name__ == "__main__":
    main()
