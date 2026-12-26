"""Création des cartes de la mise à jour par inventaire (Claude, IA, 25/12/2026).

Pour chaque modèle « ajouter » de data/inventaire/tri-<pays>.csv :
  - une carte de départ dans data/cartes.json (identifiant, nom, marque, pays, fiche Wikidata, articles,
    catégorie et silhouette provisoires), que les robots complètent ensuite ;
  - une ligne dans data/sources/<liste>-maj.csv : les nouvelles cartes sont dans des listes à part (renault-maj,
    ferrari-maj…), pour lancer les robots sur elles seules sans refaire les anciennes. Une fois la mise à jour
    validée, scripts/fusionner_maj.py les rangera dans leur série (renault, ferrari…).
Les modèles écartés ou regroupés vont dans le registre data/ecartees.csv.

La catégorie et la silhouette sont devinées d'après le nom et l'année : chaque carte le dit dans son doute.
"""
import csv
import json
import re
import unicodedata
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
DATE = "25/12/2026"
PREFIXE = {"porsche": "po", "alpine": "alp", "ferrari": "fer", "renault": "ren", "peugeot": "pg", "citroen": "cit",
           "ds": "ds", "bugatti": "bug", "france": "fr", "simca": "fr", "matra": "fr", "lamborghini": "lb",
           "maserati": "ms", "alfaromeo": "ar", "fiat": "fi", "lancia": "la", "italie": "it"}
PAYS = {"france": "France", "italie": "Italie", "porsche": "Allemagne"}
MARQUE_LISTE = {"porsche": "Porsche", "ferrari": "Ferrari", "lamborghini": "Lamborghini", "maserati": "Maserati",
                "alfaromeo": "Alfa Romeo", "fiat": "Fiat", "lancia": "Lancia", "peugeot": "Peugeot", "renault": "Renault",
                "citroen": "Citroën", "ds": "DS", "simca": "Simca", "bugatti": "Bugatti", "alpine": "Alpine", "matra": "Matra"}

COURSE_F1 = re.compile(r"^(Ferrari (F\d|F1|SF|\d{3} ?F1|156/85|312 ?T|412 ?T|640|641|642|643|639|248|553|625|126C|F300|F310|F399|"
                       r"F92|F93|SF-?\d|SF\d)|Minardi|Toro Rosso|AlphaTauri|Racing Bulls|Benetton|Andrea Moda|Eurobrun|Osella|"
                       r"Renault (R\d{2,3}|RE\d|RS\d{2}|R\.S\.\d)|Alpine A5\d\d|Alfa Romeo (\d{3}T|179|182|177|158|159 \(F1\)|C41)|"
                       r"Lancia D50|Maserati (250F|4CL|8CL|4CM|6CM|8CM|V8RI|8CTF)|Bugatti Type (32|251)|Dallara (\d{3}|GP|F\d|SF|T\d)|"
                       r"De Tomaso F1|Tatuus|Gordini type 16|Ligier JS\d\d$)", re.I)
COURSE = re.compile(r"\b(GT3|GT2|GTE|LMP\d?|LMH|Rally\d?|Rallye|S2000|R5|WRC|Le Mans|LM\b|Dakar|Gruppe|Group [ABC5]|Kit Car|"
                    r"monoplace|biplace (sport|course)|Squadra Corse|Competizione|Corsa|Challenge|Trofeo|Cup|Courage|Pescarolo|"
                    r"Oreca|Brun C|Duqueine|WM P|Spark|Rebellion|Ligier JS P|Hypercar|MM\b|TR\b|TRC\b|Testa Rossa|Monza|"
                    r"Targa Florio|Sport Prototyp|Bergspyder|Porsche (90[4-9]|91[0-9]|93[4-6]|95[6-9]|96[2-3]|787|804|718 RS|WSC|RS Spyder)|"
                    r"Ferrari (166 MM|2\d\d S|3\d\d S|4\d\d S|250 P|275 P|330 P|512 [SM]|312 P|333 SP|P\d)|Maserati (\d{3}S|A6GCS|Tipo \d+|Birdcage))",
                    re.I)
UTIL = re.compile(r"Express|Master|Trafic|Kangoo|Jumpy|Jumper|Berlingo|Boxer|Partner|Expert|Ducato|Doblò|Fiorino|Scudo|Talento|"
                  r"Porter|Quargo|\bC35\b|\bC25\b|Acadiane|Type H|Goélette|1 000 kg|1000 kg|Estafette|Fullback|Toro\b|Strada|"
                  r"Hoggar|Landtrek|Alaskan|Ranch|\bJ[579]\b|\bD4\b|Pick-?up|Fourgon|Van\b|\bTUB\b|\bHY\b|FAF|Méhari|Campagnola|"
                  r"Panorama|Viberti|\b241\b|\b242\b|\b6640|Titano|Grizzly|M35|M201|P4\b|Hotchkiss M|Porter|Ape\b", re.I)
SUV = re.compile(r"Koleos|Kadjar|Captur|Kardian|Kiger|Austral|Rafale|Symbioz|Boreal|Arkana|Aircross|\b[2-5]00[78]\b|400[78]|"
                 r"Stelvio|Tonale|Pulse|Fastback|Sedici|Freemont|Urus|Purosangue|Cayenne|Macan|Kubang|Levante|Grecale|"
                 r"X E-Tense|DS 7|Junior\b|Tiguan|Duster|C5 Airscape|Triber", re.I)
MONOSPACE = re.compile(r"Espace|Scénic|Picasso|Évasion|Evasion|Ulysse|Multipla|\bIdea\b|Musa|Phedra|Zeta|\b80[67]\b|\bC8\b|"
                       r"Modus|Traveller|Spacetourer|Lodgy|Jogger|Voyager|Xénia|\bOggi\b", re.I)
SUPER = re.compile(r"^(Ferrari|Lamborghini|Pagani|Bugatti|Maserati MC|Alfa Romeo 33 Stradale|Porsche (959|Carrera GT|918|980))", re.I)
GT = re.compile(r"^(Ferrari|Maserati|Lamborghini|Facel|Iso|Bizzarrini|De Tomaso|Talbot|Delahaye 1[3-8]\d|Bugatti|Hispano|Monica|"
                r"Lancia (Flaminia|Aurelia|Florida))", re.I)
SPORT = re.compile(r"Abarth|Alpine|Gordini|Spider|Spyder|Roadster|Coupé|Coupe|Barchetta|GTI|\bRS\b|Sport|Sprint|Zagato|"
                   r"Speedster|Targa|Boxster|Cayman|\b911\b|\b356\b|\b914\b|\b924\b|\b944\b|\b968\b|Bandini|Siata|OSCA|"
                   r"Stanguellini|Nardi|Ermini|Amilcar|Salmson|Ligier JS\d\b|Venturi|Hommell|PGO|Matra|Pininfarina|Bertone|Ghia|"
                   r"Touring|Vignale|Moretti|Cisitalia|Giannini|Fulvia|Giulia|Giulietta|GTV|GT\b", re.I)


def slug(s):
    s = unicodedata.normalize("NFD", s.lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]+", "", s)[:24] or "modele"


def categorie(nom, debut, concept):
    if concept:
        return "Concept", "", "proto"
    if COURSE_F1.search(nom):
        return "Course", "Formule 1" if not re.search(r"F2|F3|F4|GP2|GP3|SF\d\d|Super ?Formula|junior|T\d|N\.T|FR2000|Dallara 191", nom, re.I) else "", "proto"
    if COURSE.search(nom):
        return "Course", "GT/Endurance" if not re.search(r"Rally|Rallye|WRC|S2000|R5|Kit Car|Dakar|Gruppe B|Group B", nom, re.I) else "Rallye", \
            "vintage" if (debut and debut < 1960) else "proto"
    if debut and debut < 1946:
        return "Avant-guerre", "", "vintage"
    if not debut and re.search(r"\b(Type|type|Tipo|HP\b|\d+ ?CV\b|Typ \d)", nom):
        return "Avant-guerre", "", "vintage"
    if UTIL.search(nom):
        return "Utilitaire", "", "suv"
    if SUV.search(nom):
        return "SUV", "", "suv"
    if MONOSPACE.search(nom):
        return "Monospace", "", "suv"
    if SUPER.search(nom) and (debut or 2000) >= 1985:
        return "Supercar", "", "sport"
    if GT.search(nom):
        return "Grand tourisme", "", "vintage" if (debut and debut < 1965) else "sport"
    if SPORT.search(nom):
        return "Sportive", "", "vintage" if (debut and debut < 1965) else "sport"
    return "Berline", "", "vintage" if (debut and debut < 1965) else "sport"


def main():
    cartes = json.loads((RACINE / "data" / "cartes.json").read_text(encoding="utf-8"))
    ids = {c["id"] for c in cartes}
    nouvelles, lignes_sources, registre = [], {}, []
    for pays in ("france", "italie", "porsche"):
        inv = {d["qid"]: d for d in json.loads((RACINE / "data" / "inventaire" / f"{pays}.json").read_text(encoding="utf-8"))}
        for r in csv.DictReader((RACINE / "data" / "inventaire" / f"tri-{pays}.csv").open(encoding="utf-8")):
            d = inv.get(r["qid"], {})
            if r["decision"] in ("écarter", "regrouper"):
                registre.append({"qid": r["qid"], "nom": r["nom"], "marque": r["marque"], "annees": r["annees"],
                                 "raison": r["raison"], "langues_wikipedia": r["langues"], "image_libre": r["image"],
                                 "lien": r["lien"], "date": DATE, "decide_par": "Claude (IA), règles validées par Isaac",
                                 "categorie_raison": r["categorie"] or (f"regroupé avec {r['carte']}" if r["carte"] else "regroupé")})
                continue
            if r["decision"] != "ajouter":
                continue
            liste = r["liste"]
            marque = MARQUE_LISTE.get(liste) or r["marque"] or ""
            if marque.startswith("Q"):
                marque = ""
            nom_complet = r["nom"]
            nom = nom_complet
            for m in {marque, r["marque"]}:
                if m and nom.lower().startswith(m.lower() + " "):
                    nom = nom[len(m) + 1:]
            if liste in ("france", "italie") and not marque:
                marque = r["marque"] if not r["marque"].startswith("Q") else ""
            base = f"{PREFIXE.get(liste, 'x')}-{slug(nom)}"
            cid, n = base, 2
            while cid in ids:
                cid, n = f"{base}{n}", n + 1
            ids.add(cid)
            debut = d.get("debut")
            cat, course, sil = categorie(nom_complet, debut, r["categorie"] == "Concept")
            carte = {
                "id": cid, "nom": nom, "marque": marque, "modele": nom, "pays": PAYS[pays],
                "debut": debut or "", "fin": d.get("fin") or "", "cat": cat, "carro": "", "course": course,
                "energie": "", "etiq": ["concept"] if cat == "Concept" else [], "sil": sil,
                "wikidata": r["qid"], "wiki_fr": d.get("wiki_fr", ""), "wiki_en": d.get("wiki_en", ""),
                "liste": f"{liste}-maj", "maj_inventaire": DATE,
                "doute": f"Carte créée le {DATE} depuis l'inventaire Wikidata (Claude, IA) : catégorie et silhouette "
                         f"devinées d'après le nom et l'année, à vérifier.",
                "sources": {"wikidata": f"https://www.wikidata.org/wiki/{r['qid']}"},
            }
            nouvelles.append(carte)
            lignes_sources.setdefault(f"{liste}-maj", []).append(
                {"id": cid, "nom": nom, "wiki_fr": d.get("wiki_fr", ""), "wiki_en": d.get("wiki_en", ""),
                 "wikidata": r["qid"], "image_commons": "", "commons_categorie": ""})
    cartes.extend(nouvelles)
    (RACINE / "data" / "cartes.json").write_text(json.dumps(cartes, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for liste, lignes in lignes_sources.items():
        with (RACINE / "data" / "sources" / f"{liste}.csv").open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["id", "nom", "wiki_fr", "wiki_en", "wikidata", "image_commons", "commons_categorie"])
            w.writeheader()
            w.writerows(lignes)
    cols = ["qid", "nom", "marque", "annees", "raison", "categorie_raison", "langues_wikipedia", "image_libre", "lien", "date", "decide_par"]
    chemin = RACINE / "data" / "ecartees.csv"
    anciens = list(csv.DictReader(chemin.open(encoding="utf-8"))) if chemin.exists() else []
    deja = {l["qid"] for l in anciens}
    with chemin.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows({k: l.get(k, "") for k in cols} for l in anciens + [l for l in registre if l["qid"] not in deja])
    from collections import Counter
    print(len(nouvelles), "cartes créées ;", Counter(c["liste"] for c in nouvelles))
    print(Counter(c["cat"] for c in nouvelles))
    print(len(registre), "lignes au registre")


if __name__ == "__main__":
    main()
