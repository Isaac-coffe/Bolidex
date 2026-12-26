"""Robot Catégories (Claude, IA, 25/12/2026, demande d'Isaac).

La catégorie (Course, Concept, Avant-guerre, Supercar, Grand tourisme, Sportive, SUV, Monospace, Utilitaire,
Citadine, Berline) et la carrosserie de chaque carte ont été écrites de mémoire (anciennes séries) ou devinées
d'après le nom (mise à jour par inventaire). Ce robot cherche ce que disent les sources et le compare à la
carte. Il ne modifie aucune carte.

Sources :
  - Wikidata : nature du modèle (P31) et ses classes (P279), par leur libellé (« voiture de sport »,
    « grand tourer », « SUV », « concept car », « racing automobile »…) ;
  - infobox Wikipédia en français, anglais, italien, espagnol et allemand : classe, segment, carrosserie ;
  - la date de début, pour « Avant-guerre » (avant 1946).
Une table de correspondance traduit ces mots dans nos catégories et carrosseries.

Statuts : confirmé (une source donne la catégorie de la carte), partiel (catégorie voisine : Sportive et
Grand tourisme, Supercar et Sportive, Citadine et Berline), contredit (les sources disent autre chose),
rien trouvé. Isaac a accepté (25/12/2026) qu'une catégorie reste sans source : la carte garde alors celle
choisie par Claude, et le dit dans son doute.

Sortie : data/categories/<liste>.json et data/rapport-categories.md.
Usage : python scripts/categories.py <liste> [id,id…]
"""
import csv
import json
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import avancement as A  # noqa: E402
import fiches as F  # noqa: E402
import recuperer as R  # noqa: E402

SORTIE = R.ROOT / "data" / "categories"
RAPPORT = R.ROOT / "data" / "rapport-categories.md"

# Mots des sources → catégorie, dans l'ordre de priorité (le premier trouvé l'emporte pour la proposition).
CATEGORIES = [
    ("Course", r"racing (car|automobile)|race car|voiture de course|auto da corsa|rennwagen|formula (one|1|2|3)|formule \d|"
               r"sports? prototype|sport-prototype|prototype de course|le mans prototype|rally car|voiture de rallye|"
               r"group [bc5] |gt3|monoplace|single-seater|monoposto|hypercar \(le mans\)|lmh|lmdh|grand prix car"),
    ("Concept", r"concept[- ]?car|concept vehicle|show car|prototype automobile|véhicule concept|konzept|prototipo|dream car"),
    ("Supercar", r"supercar|hypercar|supersportwagen|supersportiva"),
    ("Grand tourisme", r"grand tourer|gran turismo|grand tourisme|\bgt car\b|granturismo"),
    ("Sportive", r"sports? car|voiture de sport|sportwagen|auto sportiva|sportiva|deportivo|roadster|hot hatch|"
                 r"pony car|muscle car|spider|spyder|barchetta"),
    ("SUV", r"\bsuv\b|sport utility|crossover|véhicule utilitaire sport|tout-terrain|off-road|geländewagen|fuoristrada|"
            r"todoterreno|4x4"),
    ("Monospace", r"minivan|\bmpv\b|multi-purpose vehicle|monospace|monovolume|großraum|kompaktvan|people carrier"),
    ("Utilitaire", r"light commercial|commercial vehicle|panel van|\bvan\b|pick-?up|fourgon|utilitaire|nutzfahrzeug|"
                   r"transporter|veicolo commerciale|furgone|camionnette|ludospace|leisure activity vehicle|kastenwagen"),
    ("Citadine", r"city car|kei car|supermini|citadine|segment [ab]\b|segmento [ab]\b|a-segment|b-segment|kleinstwagen|"
                 r"kleinwagen|utilitaria|microcar|subcompact|voiturette"),
    ("Berline", r"family car|compact car|mid-?size|executive car|luxury car|full-size|berline|saloon|sedan|limousine|"
                r"segment [cdef]\b|segmento [cdef]\b|[c-f]-segment|kompaktklasse|mittelklasse|oberklasse|berlina|"
                r"compact executive|automobile de luxe|voiture de luxe"),
]
VOISINES = [{"Sportive", "Grand tourisme"}, {"Supercar", "Sportive"}, {"Supercar", "Grand tourisme"},
            {"Citadine", "Berline"}, {"SUV", "Utilitaire"}, {"Monospace", "Utilitaire"}, {"Concept", "Course"}]
CARROSSERIES = [
    ("Monoplace", r"single-seater|monoplace|monoposto|open-wheel|formula"),
    ("Barquette", r"barchetta|barquette|sports? prototype"),
    ("Break de chasse", r"shooting brake|break de chasse"),
    ("Break", r"estate|station wagon|\bbreak\b|familiare|kombi|\bsw\b|touring|avant\b"),
    ("Cabriolet", r"convertible|cabriolet|cabrio|décapotable|drophead"),
    ("Roadster", r"roadster|spider|spyder|barchetta"),
    ("Targa", r"\btarga\b"),
    ("Coupé", r"coup[ée]|fastback|berlinetta"),
    ("Monospace", r"minivan|\bmpv\b|monospace|monovolume"),
    ("SUV", r"\bsuv\b|crossover"),
    ("Pick-up", r"pick-?up"),
    ("Fourgon", r"panel van|fourgon|furgone|kastenwagen|\bvan\b"),
    ("Berline", r"sedan|saloon|berline|berlina|limousine|hatchback|bicorps|tricorps|fließheck|stufenheck|liftback"),
]
CLES_CLASSE = ("class", "classe", "catégorie", "segment", "segmento", "tipo", "type", "categoría", "clase", "klasse",
               "body style", "body_style", "carrosserie", "carrozzeria", "carrocería", "karosserieversionen", "layout")
CLES_CARRO = ("body style", "body_style", "carrosserie", "carrozzeria", "carrocería", "karosserieversionen", "altre versioni",
              "versions")


def trouver(table, texte):
    t = texte.lower()
    return [nom for nom, motif in table if re.search(motif, t)]


def libelles(entity):
    """Libellés français et anglais des natures (P31) et classes (P279) du modèle dans Wikidata."""
    res = []
    for prop in ("P31", "P279"):
        for v in R.claim_values(entity, prop):
            q = R.entity_id(v)
            if q:
                res += [R.label_for(q, "fr") or "", R.label_for(q, "en") or ""]
    return [x for x in res if x]


def analyser(card, row):
    vus_cat, vus_carro = [], []
    if card.get("wikidata"):
        entity = R.entity_data(card["wikidata"])
        if entity:
            textes = libelles(entity)
            url = f"https://www.wikidata.org/wiki/{card['wikidata']}"
            for t in textes:
                for c in trouver(CATEGORIES, t):
                    vus_cat.append({"source": "wikidata", "url": url, "mot": t, "valeur": c})
                for c in trouver(CARROSSERIES, t):
                    vus_carro.append({"source": "wikidata", "url": url, "mot": t, "valeur": c})
    liste = F.articles(card, row)
    for langue, titre, _ in ([a for a in liste if a[0] in F.LANGUES_INFOBOX][:F.MAX_ARTICLES] + [a for a in liste if a[0] == "de"][:1]):
        texte = F.wikitexte(titre, langue)
        ib = F.infobox(texte) if texte else {}
        url = R.wikipedia_url(titre, langue)
        for cle, val in ib.items():
            val = F.nettoyer(val)[:300]
            if not val:
                continue
            if cle in CLES_CLASSE:
                for c in trouver(CATEGORIES, val):
                    vus_cat.append({"source": f"wikipedia {langue} ({cle})", "url": url, "mot": val[:80], "valeur": c})
            if cle in CLES_CARRO:
                for c in trouver(CARROSSERIES, val):
                    vus_carro.append({"source": f"wikipedia {langue} ({cle})", "url": url, "mot": val[:80], "valeur": c})
    debut = card.get("debut") if isinstance(card.get("debut"), int) else None
    if debut and debut < 1946:
        vus_cat.append({"source": "date de début", "url": (card.get("sources") or {}).get("debut", ""), "mot": str(debut),
                        "valeur": "Avant-guerre"})
    return vus_cat, vus_carro


def verdict(valeur, vus, ordre):
    trouves = {v["valeur"] for v in vus}
    if not trouves:
        return "rien trouvé", None
    proposee = next(n for n in ordre if n in trouves)
    valeurs = {x.strip() for x in re.split(r" et |,|/", valeur or "") if x.strip()}
    if valeurs & trouves:
        return "confirmé", proposee
    if any(({v, t} in VOISINES) for v in valeurs for t in trouves):
        return "partiel", proposee
    return "contredit", proposee


def main(liste, cibles=None):
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]*", liste):
        raise SystemExit("Nom de liste invalide")
    cards = {c["id"]: c for c in json.loads(R.CARDS_PATH.read_text(encoding="utf-8"))}
    with (R.SOURCES_DIR / f"{liste}.csv").open(encoding="utf-8-sig", newline="") as f:
        rows = [r for r in csv.DictReader(f) if (r.get("id") or "").strip() in cards]
    if cibles:
        rows = [r for r in rows if r["id"].strip() in cibles]
    SORTIE.mkdir(parents=True, exist_ok=True)
    chemin = SORTIE / f"{liste}.json"
    resultat = json.loads(chemin.read_text(encoding="utf-8")) if chemin.exists() and cibles else {}
    ordre_cat = [n for n, _ in CATEGORIES] + ["Avant-guerre"]
    ordre_cat = ["Course", "Concept", "Avant-guerre"] + [n for n in ordre_cat if n not in ("Course", "Concept", "Avant-guerre")]
    ordre_carro = [n for n, _ in CARROSSERIES]
    debut = time.time()
    for numero, row in enumerate(rows, 1):
        card = cards[row["id"].strip()]
        A.avancement(numero, len(rows), debut, card.get("nom") or card["id"])
        try:
            vus_cat, vus_carro = analyser(card, row)
        except R.requests.RequestException as e:
            print(f"{card['id']} : erreur réseau ({e})", file=sys.stderr)
            continue
        s_cat, p_cat = verdict(card.get("cat"), vus_cat, ordre_cat)
        s_carro, p_carro = verdict(card.get("carro"), vus_carro, ordre_carro)
        resultat[card["id"]] = {
            "nom": card.get("nom"), "nouvelle": bool(card.get("maj_inventaire")),
            "cat": {"valeur": card.get("cat"), "statut": s_cat, "proposee": p_cat, "sources": vus_cat[:12]},
            "carro": {"valeur": card.get("carro"), "statut": s_carro, "proposee": p_carro, "sources": vus_carro[:12]},
        }
    chemin.write_text(json.dumps(resultat, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    compte = {}
    for r in resultat.values():
        for champ in ("cat", "carro"):
            k = (champ, r[champ]["statut"])
            compte[k] = compte.get(k, 0) + 1
    lignes = [f"# Catégories : {liste}", "", "Catégorie et carrosserie de chaque carte comparées à Wikidata, aux infobox Wikipédia "
              "et à la date (robot Catégories, scripts/categories.py). Aucune carte n'est modifiée.", "",
              "| Champ | Confirmé | Partiel | Contredit | Rien trouvé |", "| --- | --- | --- | --- | --- |"]
    for champ in ("cat", "carro"):
        lignes.append(f"| {champ} | " + " | ".join(str(compte.get((champ, s), 0)) for s in ("confirmé", "partiel", "contredit", "rien trouvé")) + " |")
    lignes += ["", "## Contredits et partiels (à trancher à la main)", "", "| Carte | Champ | Carte dit | Sources disent | Mots trouvés |",
               "| --- | --- | --- | --- | --- |"]
    for cid, r in resultat.items():
        for champ in ("cat", "carro"):
            f = r[champ]
            if f["statut"] in ("contredit", "partiel"):
                mots = " ; ".join(f"{s['source']} « {s['mot'][:40]} »" for s in f["sources"][:3])
                lignes.append(f"| {cid} | {champ} | {f['valeur']} | {f['proposee']} ({f['statut']}) | {mots} |")
    RAPPORT.write_text("\n".join(lignes) + "\n", encoding="utf-8")
    print(f"{liste} : " + ", ".join(f"{c} {s} {n}" for (c, s), n in sorted(compte.items())))


if __name__ == "__main__":
    main(sys.argv[1], set(sys.argv[2].split(",")) if len(sys.argv) > 2 and sys.argv[2] else None)
