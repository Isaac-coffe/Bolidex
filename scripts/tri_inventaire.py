"""Tri de l'inventaire (Claude, IA, 25/12/2026) : pour chaque modèle « manquant », une décision et sa raison.

Décisions : ajouter (avec la liste où ira la carte), regrouper (couvert par une carte), écarter (avec une
catégorie de raison), à décider (question de périmètre pour Isaac), à vérifier (cas douteux).

Règles (validées avec Isaac le 25/12/2026) :
  - une carte par modèle ou par génération ; une variante seulement si elle a son histoire et de quoi la
    remplir (article dans 3 langues et photo) ;
  - 0 ou 1 article Wikipédia et pas de photo libre : écartée, « données insuffisantes » ;
  - concept avec moins de 5 langues : écarté, « concept peu documenté » ;
  - marque étrangère, ou série d'un autre pays (Dacia, Iran) : écartée ;
  - fiche « famille » quand on a déjà les générations, ou deuxième fiche Wikidata d'une carte : regroupée ;
  - poids lourds et engins : à décider.
Le tri de la catégorie A de la France a été fait à la main (scripts/tri_inventaire_france_A.py) : ses
décisions sont reprises telles quelles.

Usage : python scripts/tri_inventaire.py france italie porsche
(À lancer AVANT de créer les cartes : ensuite, les nouvelles cartes sont reconnues comme doublons.)
Sortie : data/inventaire/tri-<pays>.csv
"""
import csv
import json
import re
import sys
import unicodedata
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
COLS = ["qid", "nom", "marque", "annees", "langues", "image", "niveau", "decision", "liste", "carte", "categorie", "raison", "lien"]

LISTES = {
    "france": {"Peugeot": "peugeot", "Lion-Peugeot": "peugeot", "Renault": "renault", "Renault F1 Team": "renault",
               "Citroën": "citroen", "DS Automobiles": "ds", "Simca": "simca", "Bugatti": "bugatti", "Q2308012": "bugatti",
               "Alpine F1 Team": "alpine", "Alpine": "alpine", "Matra": "matra"},
    "italie": {"Ferrari": "ferrari", "Q124966126": "ferrari", "Scuderia Ferrari": "ferrari", "Lamborghini": "lamborghini",
               "Maserati": "maserati", "Alfa Romeo": "alfaromeo", "Fiat": "fiat", "Fiat Professional": "fiat",
               "Fiat Group": "fiat", "Lancia": "lancia"},
    "porsche": {"Porsche": "porsche"},
}
DEFAUT = {"france": "france", "italie": "italie", "porsche": "porsche"}
ETRANGERES = {
    "france": {"Nissan", "Suzuki", "Toyota", "Opel", "Mitsubishi", "Mercedes-Benz", "Jeep", "Hillman", "Fiat", "Chrysler",
               "Abarth", "Alfa Romeo", "Lancia", "Maserati", "Pininfarina", "Avtotor", "Eagle"},
    "italie": {"Chrysler", "Citroën", "Dodge", "Ford", "SEAT", "Honda", "Hongyan", "Stellantis North America", "Opel"},
    "porsche": set(),
}
AUTRE_SERIE = {"Dacia": "Dacia : marque roumaine, future série Roumanie"}
# Marques étrangères reconnues au début du nom (fiches mal rattachées : Chrysler Valiant sous Fiat…).
PREFIXES_ETRANGERS = re.compile(r"^(Chrysler|Plymouth|Toyota|Nissan|Gonow|Rocar|Arnolt|Dodge|SEAT|Opel|Simca-Chrysler)\b")
# Exemplaire de musée (une voiture précise, pas un modèle) : « s/n 412034 », « type 8C 2,9 B biplace course ».
EXEMPLAIRE = re.compile(r"s/n\s*\d|CnAM|\btype\b.*\b(monoplace|roadster|spider|coach|landaulet|biplace|torpédo|torpèdo|"
                        r"tonneau|phaéton|phaétonnet|vis-à-vis|limousine|cabriolet|berline \d{4}|coupé Lidia|profilée|Dog-Car)\b|"
                        r"\b(van Eric Zwijnenberg|coach 1962|1897)$|Rolls-Royce|Mercedes-Benz type")
# Cas tranchés à la main (Claude, IA, 25/12/2026, relecture des listes)
MAIN = {
    "Samsung SM3 (first generation)": ("écarter", "autre marque", "Samsung (Corée), dérivée de la Nissan Bluebird"),
    "Renault Alpine A443": ("regrouper", "alp-a443", "deuxième fiche de la carte alp-a443"),
    "Alpine-Renault A110 1600": ("regrouper", "alp-a110", "version de la carte A110"),
    "Renault RE40/04": ("regrouper", "", "évolution de la Renault RE40"), "Renault RE40/02": ("regrouper", "", "évolution de la Renault RE40"),
    "Citroën Xanthia": ("regrouper", "cit-xantia", "deuxième fiche de la carte Xantia"),
    "Citroën Berlingo électrique": ("regrouper", "", "version électrique du Berlingo"),
    "Peugeot e-2008 II": ("regrouper", "pg-20082", "version électrique de la carte 2008 II"),
    "Electric Renault 5": ("regrouper", "ren-r5etech", "deuxième fiche de la Renault 5 E-Tech"),
    "Navya Autonom Cab": ("écarter", "hors périmètre", "taxi autonome, pas une automobile au sens du Bolidex"),
    "Hotchkiss Automitrailleuse": ("à décider", "", "véhicule blindé : périmètre"),
    "Renault type D phaéton": ("regrouper", "", "exemplaire de musée"), "Renault type D (or C) tonneau": ("regrouper", "", "exemplaire de musée"),
    "Bugatti Type 22 + Type 23": ("regrouper", "", "fiche commune aux Types 22 et 23, qui ont chacun leur fiche"),
    "Bugatti Type 30-49": ("regrouper", "", "fiche commune à plusieurs Types qui ont chacun leur fiche"),
    "Panhard & Levassor 15CV": ("ajouter", "", ""),
}
MARQUE_LISTE = {"porsche": "Porsche", "ferrari": "Ferrari", "lamborghini": "Lamborghini", "maserati": "Maserati",
                "alfaromeo": "Alfa Romeo", "fiat": "Fiat", "lancia": "Lancia", "peugeot": "Peugeot", "renault": "Renault",
                "citroen": "Citroën", "ds": "DS", "simca": "Simca", "bugatti": "Bugatti", "alpine": "Alpine", "matra": "Matra"}
PAS_VOITURE = re.compile(r"\bgamme\b|véhicules utilitaires|^Group |catégorie|famille de moteurs|\bmoteur\b|engine", re.I)
CONCEPT = re.compile(r"concept|prototype|show ?car|\bstudy\b|studie|\bvision\b", re.I)
POIDS_LOURD = re.compile(r"Saviem|Berliet V[A-Z]*\b|Iveco Vision|Fiat 619|Fiat-OM|Magirus|mini-bus|autobus|Laffly|Automitrailleuse|\bIveco\b|camion|truck|autobus|\bbus\b|Super Goélette|Laffly|"
                         r"Peugeot DMA|Fiat V\.I\.|OM \d|Lancia (Esa|Eso|Ro\b|3Ro|Jota)", re.I)


def norm(s):
    s = unicodedata.normalize("NFD", (s or "").lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]+", " ", re.sub(r"\(.*?\)", "", s)).strip()


def niveau(d):
    if d["langues"] >= 3 and d["image"]:
        return "A"
    if d["langues"] >= 2 or (d["langues"] >= 1 and d["image"]):
        return "B"
    return "C"


def trier(pays, cartes):
    L = json.loads((RACINE / "data" / "inventaire" / f"{pays}.json").read_text(encoding="utf-8"))
    manquants = [d for d in L if d["statut"] == "manquant"]
    manuel = {}
    if pays == "france":  # tri à la main de la catégorie A
        chemin = RACINE / "data" / "inventaire" / "tri-france-A.csv"
        if chemin.exists():
            manuel = {r["qid"]: r for r in csv.DictReader(chemin.open(encoding="utf-8"))}
    # Index des cartes par nom (avec et sans marque) et par article, avec leur année, pour les doublons Wikidata.
    index = {}
    for c in cartes:
        an = c.get("debut") if isinstance(c.get("debut"), int) else None
        marque_l = MARQUE_LISTE.get(c.get("liste") or "porsche", "")
        # « Boxster (986) » se cherche aussi comme « Porsche 986 » et « Porsche Boxster 986 ».
        dedans = " ".join(re.findall(r"\((.*?)\)", c["nom"]))
        cles = {norm(f"{c.get('marque') or ''} {c['nom']}"), norm(f"{marque_l} {c['nom']}"), norm(c.get("wiki_fr")),
                norm(c.get("wiki_en")), norm(f"{marque_l} {dedans}") if dedans else "",
                norm(f"{marque_l} {c['nom'].replace('(', '').replace(')', '')}")}
        for k in cles:
            if k:
                index.setdefault(k, []).append((c["id"], an))
    # Fiches « famille » : un nom dont d'autres fiches de l'inventaire sont les générations (« X I », « X (2016) »).
    noms = [d["nom"] or "" for d in L]
    familles = {n for n in noms if n and any(o != n and o.startswith(n + " ") and re.match(r"(I|II|III|IV|V|VI|VII)\b|\(\d{4}", o[len(n) + 1:]) for o in noms)}
    lignes = []
    for d in manquants:
        n, m = d["nom"] or "", d["marque"] or d["constructeur"] or ""
        base = {"qid": d["qid"], "nom": n, "marque": m, "annees": f"{d['debut'] or ''}–{d['fin'] or ''}",
                "langues": d["langues"], "image": "oui" if d["image"] else "non", "niveau": niveau(d),
                "lien": f"https://fr.wikipedia.org/wiki/{d['wiki_fr'].replace(' ', '_')}" if d["wiki_fr"]
                else (f"https://en.wikipedia.org/wiki/{d['wiki_en'].replace(' ', '_')}" if d["wiki_en"] else f"https://www.wikidata.org/wiki/{d['qid']}")}
        liste = LISTES[pays].get(m, DEFAUT[pays])
        if d["qid"] in manuel:
            r = manuel[d["qid"]]
            lignes.append({**base, **{k: r.get(k, "") for k in ("decision", "liste", "carte", "categorie", "raison")}})
            continue
        if base["niveau"] == "C":
            lignes.append({**base, "decision": "écarter", "categorie": "données insuffisantes",
                           "raison": f"{d['langues']} article(s) Wikipédia et pas de photo libre"})
            continue
        if not n:
            lignes.append({**base, "decision": "à vérifier", "liste": liste, "raison": "fiche Wikidata sans nom"})
            continue
        if n in MAIN:
            dec, carte, raison = MAIN[n]
            lignes.append({**base, "decision": dec, "liste": liste if dec != "regrouper" and dec != "écarter" else "",
                           "carte": carte if dec == "regrouper" else "", "categorie": carte if dec == "écarter" else "", "raison": raison})
            continue
        if EXEMPLAIRE.search(n):
            lignes.append({**base, "decision": "écarter", "categorie": "pas un modèle",
                           "raison": "fiche d'un exemplaire précis (voiture de musée), pas d'un modèle"})
            continue
        if PREFIXES_ETRANGERS.search(n):
            lignes.append({**base, "decision": "écarter", "categorie": "autre marque", "raison": f"modèle {n.split()[0]}, pas de ce pays"})
            continue
        if m in ETRANGERES[pays]:
            lignes.append({**base, "decision": "écarter", "categorie": "autre marque", "raison": f"marque {m}, pas de ce pays"})
            continue
        if m in AUTRE_SERIE or n.split(" ")[0] in AUTRE_SERIE:
            lignes.append({**base, "decision": "écarter", "categorie": "autre série", "raison": AUTRE_SERIE.get(m) or AUTRE_SERIE[n.split(" ")[0]]})
            continue
        if PAS_VOITURE.search(n):
            lignes.append({**base, "decision": "écarter", "categorie": "pas une voiture", "raison": "gamme, catégorie ou moteur, pas un modèle"})
            continue
        if POIDS_LOURD.search(f"{m} {n}"):
            # Décision d'Isaac (25/12/2026) : poids lourds et véhicules militaires écartés ; on garde ce qui se
            # conduit avec le permis voiture (utilitaires légers, quadricycles).
            lignes.append({**base, "decision": "écarter", "categorie": "hors périmètre",
                           "raison": "poids lourd, autobus ou véhicule militaire (hors permis voiture)"})
            continue
        # Même nom qu'une carte : doublon Wikidata si les années concordent (ou si l'une est inconnue : à vérifier).
        dup = index.get(norm(n))
        if dup:
            cid, an = dup[0]
            if an and d["debut"] and abs(an - d["debut"]) > 3:
                pass  # même nom, autre époque : un autre modèle
            elif an and d["debut"]:
                lignes.append({**base, "decision": "regrouper", "carte": cid, "raison": f"deuxième fiche Wikidata de la carte {cid}"})
                continue
            else:  # années inconnues : presque toujours une deuxième fiche du même modèle
                lignes.append({**base, "decision": "regrouper", "carte": cid,
                               "raison": f"même nom que la carte {cid} (années inconnues) : à revoir si c'est un autre modèle"})
                continue
        # Variante d'une carte (« Lamborghini Gallardo LP560-4 Spyder » pour la carte Gallardo) : carte à part seulement
        # si elle est bien documentée (6 langues et une photo), sinon regroupée. Fiche « famille » (« Ferrari 250 »
        # alors qu'on a les 250 GTO, 250 LM…) : regroupée.
        nn = norm(n)
        parent = max((k for k in index if k and nn.startswith(k + " ") and len(k.split()) >= 2), key=len, default=None)
        if parent:
            cid = index[parent][0][0]
            carte_nom = next((norm(f"{c['nom']} {c.get('modele') or ''}") for c in cartes if c["id"] == cid), "")
            reste = set(nn[len(parent):].split())
            if reste <= set(carte_nom.split()):  # « Porsche 986 Boxster » pour la carte « Boxster (986) » : même modèle
                lignes.append({**base, "decision": "regrouper", "carte": cid, "raison": f"deuxième fiche Wikidata de la carte {cid}"})
            elif d["langues"] >= 6 and d["image"]:
                lignes.append({**base, "decision": "ajouter", "liste": liste, "carte": cid,
                               "raison": f"variante bien documentée de la carte {cid}"})
            else:
                lignes.append({**base, "decision": "regrouper", "carte": cid, "raison": f"variante de la carte {cid}"})
            continue
        if any(k.startswith(nn + " ") for k in index if k) and len(nn.split()) >= 2:
            lignes.append({**base, "decision": "regrouper", "raison": "fiche de famille : les versions ont leurs cartes"})
            continue
        if n in familles:
            lignes.append({**base, "decision": "regrouper", "raison": "fiche de famille : une carte par génération"})
            continue
        # Concepts (règle revue le 25/12/2026 avec Isaac) : même exigence que la catégorie A, soit 3 langues et une
        # photo. Une voiture de série peut entrer avec moins (sa production, ses chiffres la documentent) ; un
        # concept n'a que sa présentation, il lui faut plusieurs sources indépendantes.
        if CONCEPT.search(n) and not (d["langues"] >= 3 and d["image"]):
            lignes.append({**base, "decision": "écarter", "categorie": "concept anecdotique",
                           "raison": f"concept peu documenté ({d['langues']} langue(s), {'avec' if d['image'] else 'sans'} photo)"})
            continue
        lignes.append({**base, "decision": "ajouter", "liste": liste,
                       "categorie": "Concept" if CONCEPT.search(n) else ""})
    # Même nom deux fois dans l'inventaire : on garde la fiche la plus connue.
    vus = {}
    for l in sorted(lignes, key=lambda l: -l["langues"]):
        if l["decision"] == "ajouter":
            k = norm(l["nom"])
            if k in vus:
                l.update(decision="regrouper", raison=f"deuxième fiche Wikidata du même modèle ({vus[k]})", liste="")
            else:
                vus[k] = l["qid"]
    return lignes


def main():
    cartes = json.loads((RACINE / "data" / "cartes.json").read_text(encoding="utf-8"))
    for pays in sys.argv[1:] or ["france", "italie", "porsche"]:
        lignes = trier(pays, cartes)
        lignes.sort(key=lambda l: (l["decision"], l.get("liste") or "", l["marque"], -int(l["langues"])))
        with (RACINE / "data" / "inventaire" / f"tri-{pays}.csv").open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=COLS)
            w.writeheader()
            w.writerows({k: l.get(k, "") for k in COLS} for l in lignes)
        compte = {}
        for l in lignes:
            compte[l["decision"]] = compte.get(l["decision"], 0) + 1
        print(pays, compte)


if __name__ == "__main__":
    main()
