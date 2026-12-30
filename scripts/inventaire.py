"""Robot Inventaire (Claude, IA, 24/12/2026, demande d'Isaac).

Les premières listes de cartes ont été écrites de mémoire : ce n'était pas exhaustif. Ce robot dresse,
à partir de Wikidata, la liste de TOUS les modèles automobiles d'un pays (voitures de série, de course,
concepts, utilitaires légers), puis la compare aux cartes du Bolidex. Il ne modifie aucune carte.

Un modèle est retenu si :
  - c'est une voiture, d'après Wikidata (nature « automobile », « modèle d'automobile », « voiture de
    course », « concept-car », ou une sous-classe de l'une d'elles) ;
  - et son constructeur ou sa marque est de ce pays, ou Wikidata lui donne ce pays d'origine.

Sortie :
  data/inventaire/<pays>.json  : chaque modèle (QID, nom, marque, années, articles Wikipédia, nombre de
                                  langues, image libre ou non, modèle parent) et son statut :
                                  « carte » (déjà une carte), « variante » (son modèle parent ou une de
                                  ses générations a une carte), « écartée » (dans data/ecartees.csv),
                                  « manquant » ;
  data/rapport-inventaire-<pays>.md : les manquants par marque, du plus connu au moins connu.

Usage : python scripts/inventaire.py france
"""
import csv
import json
import sys
import time
from pathlib import Path

import requests

RACINE = Path(__file__).resolve().parent.parent
SPARQL = "https://query.wikidata.org/sparql"
AGENT = "BolidexInventaire/1.0 (https://github.com/Isaac-coffe/Bolidex; personal collection app) python-requests"
PAYS = {"france": "Q142", "italie": "Q38", "allemagne": "Q183", "royaume-uni": "Q145", "etats-unis": "Q30",
        "japon": "Q17", "espagne": "Q29", "suede": "Q34",
        # Lot Europe (Isaac, Claude IA, 30/12/2026), avec les États disparus dont Wikidata garde les voitures.
        "pays-bas": "Q55", "belgique": "Q31", "autriche": "Q40", "suisse": "Q39", "tchequie": "Q213",
        "slovaquie": "Q214", "pologne": "Q36", "hongrie": "Q28", "roumanie": "Q218", "russie": "Q159",
        "ukraine": "Q212", "bielorussie": "Q184", "serbie": "Q403", "croatie": "Q224", "slovenie": "Q215",
        "bulgarie": "Q219", "grece": "Q41", "portugal": "Q45", "danemark": "Q35", "norvege": "Q20",
        "finlande": "Q33", "irlande": "Q27", "monaco": "Q235", "liechtenstein": "Q347", "lettonie": "Q211",
        "lituanie": "Q37", "estonie": "Q191", "turquie": "Q43",
        "urss": "Q15180", "rda": "Q16957", "tchecoslovaquie": "Q33946", "yougoslavie": "Q83286"}
# Une seule marque au lieu d'un pays (série Porsche) : son QID de constructeur.
MARQUES = {"porsche": "Q40993"}
# Natures « voiture » : automobile, modèle d'automobile, voiture de course, concept-car.
RACINES = ["Q1420", "Q3231690", "Q673687", "Q850270"]

session = requests.Session()
session.headers.update({"User-Agent": AGENT, "Accept": "application/sparql-results+json"})


def requete(q, essais=5):
    for i in range(essais):
        try:
            r = session.post(SPARQL, data={"query": q}, timeout=300)
            if r.status_code == 200:
                return r.json()["results"]["bindings"]
            print(f"  … SPARQL {r.status_code}, nouvel essai", flush=True)
            time.sleep(int(r.headers.get("Retry-After", 0) or 0) or 20 * (i + 1))
        except (requests.RequestException, ValueError) as e:
            print(f"  … SPARQL {e}, nouvel essai", flush=True)
            time.sleep(20 * (i + 1))
    raise SystemExit("Wikidata ne répond pas : inventaire impossible pour l'instant.")


def q(b, cle):
    v = b.get(cle, {}).get("value", "")
    return v.rsplit("/", 1)[-1] if v.startswith("http://www.wikidata.org/entity/") else v


def natures_voiture():
    """Toutes les sous-classes des natures « voiture »."""
    vus = set(RACINES)
    for racine in RACINES:
        for b in requete(f"SELECT ?t WHERE {{ ?t wdt:P279* wd:{racine} }}"):
            vus.add(q(b, "t"))
    print(f"{len(vus)} natures de voiture")
    return vus


def modeles(pays, natures, marque=None):
    """{QID: {"natures": set, "orgs": set}} des voitures dont le constructeur, la marque ou l'origine est du pays.
    Nature lue dans « nature de l'élément » (P31) ET « sous-classe de » (P279) : beaucoup de modèles sont décrits
    comme une sous-classe d'automobile (correction du 24/12/2026, la Renault 8 et la Clio I manquaient)."""
    res = {}
    # Constructeur (P176) ou marque (P1716) établis dans le pays (ou cette marque seulement).
    org = f"VALUES ?org {{ wd:{marque} }}" if marque else f"?org wdt:P17 wd:{pays} ."
    for prop in ("P176", "P1716"):
        for b in requete(f"SELECT ?m ?t ?org WHERE {{ {org} ?m wdt:{prop} ?org ; wdt:P31|wdt:P279 ?t . }}"):
            if q(b, "t") in natures:
                d = res.setdefault(q(b, "m"), {"natures": set(), "orgs": set()})
                d["natures"].add(q(b, "t"))
                d["orgs"].add(q(b, "org"))
    # Pays d'origine (P495), pour les voitures sans constructeur renseigné.
    for b in ([] if marque else requete(f"SELECT ?m ?t WHERE {{ ?m wdt:P495 wd:{pays} ; wdt:P31|wdt:P279 ?t . ?t wdt:P279* wd:Q1420 . }}")):
        res.setdefault(q(b, "m"), {"natures": set(), "orgs": set()})["natures"].add(q(b, "t"))
    print(f"{len(res)} modèles trouvés en une requête")
    return res


def completer_par_marque(res, natures, cartes_qids, pays, marque=None):
    """Deuxième passage, marque par marque (Claude, IA, 24/12/2026) : la grande requête par pays laissait de
    côté des modèles pourtant bien décrits (Renault 8, Alpine A110…). Les constructeurs et marques viennent du
    premier passage et des cartes de la série ; chaque petite requête est fiable."""
    orgs = {o for d in res.values() for o in d["orgs"]}
    # Constructeurs des cartes : seulement ceux du pays (ou la marque elle-même), sinon la Peugeot 4007 faite par
    # Mitsubishi faisait entrer tout Mitsubishi dans l'inventaire français, et la 914 tout Volkswagen chez Porsche.
    filtre = f"VALUES ?org {{ wd:{marque} }}" if marque else f"?org wdt:P17 wd:{pays} ."
    for i in range(0, len(cartes_qids), 150):
        valeurs = " ".join(f"wd:{x}" for x in cartes_qids[i:i + 150])
        for b in requete(f"SELECT ?org WHERE {{ VALUES ?m {{ {valeurs} }} ?m wdt:P176|wdt:P1716 ?org . {filtre} }}"):
            orgs.add(q(b, "org"))
    avant = len(res)
    for n, org in enumerate(sorted(orgs), 1):
        for b in requete(f"SELECT ?m ?t WHERE {{ ?m wdt:P176|wdt:P1716 wd:{org} ; wdt:P31|wdt:P279 ?t . }}"):
            if q(b, "t") in natures:
                d = res.setdefault(q(b, "m"), {"natures": set(), "orgs": set()})
                d["natures"].add(q(b, "t"))
                d["orgs"].add(org)
        if n % 25 == 0:
            print(f"  marques : {n}/{len(orgs)}", flush=True)
    # Les cartes de la série elles-mêmes, même si Wikidata les décrit mal : elles doivent apparaître.
    for x in cartes_qids:
        res.setdefault(x, {"natures": set(), "orgs": set()})
    print(f"{len(res)} modèles après le passage par marque ({len(res) - avant} de plus, {len(orgs)} marques)")
    return res


def details(qids):
    """Nom, marque, années, articles, nombre de langues, image, parent, par paquets de 150."""
    res = {}
    qids = sorted(qids)
    for i in range(0, len(qids), 150):
        valeurs = " ".join(f"wd:{x}" for x in qids[i:i + 150])
        for b in requete(f"""
SELECT ?m ?fr ?en ?n ?img ?debut ?fin ?parent ?marque ?marqueLabel ?constr ?constrLabel ?frwiki ?enwiki WHERE {{
  VALUES ?m {{ {valeurs} }}
  OPTIONAL {{ ?m rdfs:label ?fr FILTER(LANG(?fr) = "fr") }}
  OPTIONAL {{ ?m rdfs:label ?en FILTER(LANG(?en) = "en") }}
  OPTIONAL {{ ?m wikibase:sitelinks ?n }}
  OPTIONAL {{ ?m wdt:P18 ?img }}
  OPTIONAL {{ ?m wdt:P571|wdt:P580|wdt:P2031 ?debut }}
  OPTIONAL {{ ?m wdt:P582|wdt:P2032|wdt:P576 ?fin }}
  OPTIONAL {{ ?m wdt:P279|wdt:P361 ?parent }}
  OPTIONAL {{ ?m wdt:P1716 ?marque }}
  OPTIONAL {{ ?m wdt:P176 ?constr }}
  OPTIONAL {{ ?frwiki schema:about ?m ; schema:isPartOf <https://fr.wikipedia.org/> }}
  OPTIONAL {{ ?enwiki schema:about ?m ; schema:isPartOf <https://en.wikipedia.org/> }}
  SERVICE wikibase:label {{ bd:serviceParam wikibase:language "fr,en". }}
}}"""):
            m = q(b, "m")
            d = res.setdefault(m, {"qid": m, "nom": "", "marque": "", "constructeur": "", "debut": None, "fin": None,
                                   "langues": 0, "image": False, "parents": set(), "wiki_fr": "", "wiki_en": ""})
            d["nom"] = d["nom"] or q(b, "fr") or q(b, "en")
            d["marque"] = d["marque"] or q(b, "marqueLabel")
            d["constructeur"] = d["constructeur"] or q(b, "constrLabel")
            d["langues"] = max(d["langues"], int(q(b, "n") or 0))
            d["image"] = d["image"] or bool(q(b, "img"))
            for cle in ("debut", "fin"):
                an = q(b, cle)[:4]
                if an.isdigit():
                    d[cle] = min(d[cle] or 9999, int(an)) if cle == "debut" else max(d[cle] or 0, int(an))
            if q(b, "parent").startswith("Q"):
                d["parents"].add(q(b, "parent"))
            for cle in ("frwiki", "enwiki"):
                if q(b, cle):
                    d["wiki_" + cle[:2]] = requests.utils.unquote(b[cle]["value"].rsplit("/wiki/", 1)[-1]).replace("_", " ")
        print(f"  détails : {min(i + 150, len(qids))}/{len(qids)}", flush=True)
    return res


def main():
    nom_pays = (sys.argv[1] if len(sys.argv) > 1 else "france").lower()
    marque = MARQUES.get(nom_pays)
    pays = PAYS.get(nom_pays, nom_pays)
    cartes = json.loads((RACINE / "data" / "cartes.json").read_text(encoding="utf-8"))
    par_qid = {}
    for c in cartes:
        if c.get("wikidata"):
            par_qid[c["wikidata"]] = ", ".join(x for x in (par_qid.get(c["wikidata"]), c["id"]) if x)
    par_titre = {c[k]: c["id"] for c in cartes for k in ("wiki_fr", "wiki_en") if c.get(k)}
    ecartees = {}
    chemin_ec = RACINE / "data" / "ecartees.csv"
    if chemin_ec.exists():
        for l in csv.DictReader(chemin_ec.open(encoding="utf-8")):
            ecartees[l["qid"]] = l

    series = {"france": {"peugeot", "renault", "citroen", "alpine", "ds", "matra", "simca", "bugatti", "france"},
              "italie": {"ferrari", "lamborghini", "maserati", "alfaromeo", "fiat", "lancia", "italie"},
              "porsche": {"porsche"}}.get(nom_pays, set())
    natures = natures_voiture()
    trouves = modeles(pays, natures, marque)
    trouves = completer_par_marque(trouves, natures, sorted({c["wikidata"] for c in cartes
                                                              if (c.get("liste") or "porsche") in series and c.get("wikidata")}),
                                   pays, marque)
    infos = details(trouves.keys())
    for m, d in infos.items():
        carte = par_qid.get(m) or par_titre.get(d["wiki_fr"]) or par_titre.get(d["wiki_en"])
        parent_carte = next((par_qid[p] for p in d["parents"] if p in par_qid), None)
        enfant_carte = next((par_qid[x] for x, e in infos.items() if m in e["parents"] and x in par_qid), None)
        if carte:
            d["statut"], d["carte"] = "carte", carte
        elif m in ecartees:
            d["statut"], d["raison"] = "écartée", ecartees[m].get("raison", "")
        elif parent_carte or enfant_carte:
            d["statut"], d["carte"] = "variante", parent_carte or enfant_carte
        else:
            d["statut"] = "manquant"
        d["parents"] = sorted(d["parents"])

    sortie = RACINE / "data" / "inventaire"
    sortie.mkdir(exist_ok=True)
    liste = sorted(infos.values(), key=lambda d: (d["marque"] or d["constructeur"] or "~", -d["langues"]))
    (sortie / f"{nom_pays}.json").write_text(json.dumps(liste, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    compte = {}
    for d in liste:
        compte[d["statut"]] = compte.get(d["statut"], 0) + 1
    lignes = [f"# Inventaire : {nom_pays}", "",
              "Tous les modèles automobiles de ce pays connus de Wikidata, comparés aux cartes (robot Inventaire, "
              "scripts/inventaire.py). Aucune carte n'est modifiée.", "",
              "| Statut | Modèles |", "| --- | --- |"]
    lignes += [f"| {s} | {n} |" for s, n in sorted(compte.items())]
    lignes += ["", "## Manquants, par marque (langues = nombre de Wikipédia qui ont un article)", "",
               "| Marque | Modèle | QID | Années | Langues | Image | Article fr |", "| --- | --- | --- | --- | --- | --- | --- |"]
    for d in liste:
        if d["statut"] == "manquant":
            annees = f"{d['debut'] or '?'}–{d['fin'] or ''}"
            lignes.append(f"| {d['marque'] or d['constructeur'] or '?'} | {d['nom']} | {d['qid']} | {annees} | "
                          f"{d['langues']} | {'oui' if d['image'] else 'non'} | {d['wiki_fr'] or '—'} |")
    lignes += ["", "## Variantes d'une carte existante (à regrouper ou à ajouter)", "",
               "| Modèle | QID | Langues | Carte liée |", "| --- | --- | --- | --- |"]
    lignes += [f"| {d['nom']} | {d['qid']} | {d['langues']} | {d['carte']} |" for d in liste if d["statut"] == "variante"]
    # Diagnostic : pour les cartes de cette série que l'inventaire n'a pas retrouvées, ce que dit Wikidata
    # (nature, constructeur, marque, pays du constructeur), pour corriger le robot ou la fiche Wikidata.
    vues = {x.strip() for d in liste for x in (d.get("carte") or "").split(",")}
    oubliees = [c for c in cartes if (c.get("liste") or "porsche") in series and c["id"] not in vues]
    lignes += ["", f"## Cartes de la série non retrouvées ({len(oubliees)}) : ce que dit Wikidata", "",
               "| Carte | QID | Nature (P31/P279) | Constructeur → pays | Marque → pays |", "| --- | --- | --- | --- | --- |"]
    avec_qid = [c for c in oubliees if c.get("wikidata")]
    diag = {}
    for i in range(0, len(avec_qid), 100):
        valeurs = " ".join(f"wd:{c['wikidata']}" for c in avec_qid[i:i + 100])
        for b in requete(f"""SELECT ?m ?tLabel ?cLabel ?cpLabel ?bLabel ?bpLabel WHERE {{ VALUES ?m {{ {valeurs} }}
  OPTIONAL {{ ?m wdt:P31|wdt:P279 ?t }} OPTIONAL {{ ?m wdt:P176 ?c . OPTIONAL {{ ?c wdt:P17 ?cp }} }}
  OPTIONAL {{ ?m wdt:P1716 ?b . OPTIONAL {{ ?b wdt:P17 ?bp }} }}
  SERVICE wikibase:label {{ bd:serviceParam wikibase:language "fr,en". }} }}"""):
            d = diag.setdefault(q(b, "m"), [set(), set(), set()])
            d[0].add(q(b, "tLabel")); d[1].add(f"{q(b, 'cLabel')} → {q(b, 'cpLabel')}"); d[2].add(f"{q(b, 'bLabel')} → {q(b, 'bpLabel')}")
    for c in oubliees:
        d = diag.get(c.get("wikidata"), [set(), set(), set()])
        lignes.append(f"| {c['id']} | {c.get('wikidata') or '—'} | {', '.join(sorted(x for x in d[0] if x))} | "
                      f"{', '.join(sorted(d[1]))} | {', '.join(sorted(d[2]))} |")
    (RACINE / "data" / f"rapport-inventaire-{nom_pays}.md").write_text("\n".join(lignes) + "\n", encoding="utf-8")
    print(f"{nom_pays} : " + ", ".join(f"{s} {n}" for s, n in sorted(compte.items())))


if __name__ == "__main__":
    main()
