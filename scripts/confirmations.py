#!/usr/bin/env python3
"""Robot Confirmations (Claude, IA, décembre 2026) : pour chaque chiffre déjà dans une carte, compte combien de
sources indépendantes donnent la même valeur. Il ne modifie AUCUNE carte.

Sources relues :
  - les fiches d'identité (infobox) des articles Wikipédia dans chaque langue lisible ;
  - le texte de ces articles, pour la puissance et la vitesse maxi ;
  - les bases officielles, déjà comparées par le robot Bases officielles (data/officielles/<liste>.json).
La source d'où vient le chiffre de la carte (son lien dans « sources ») ne compte pas : elle ne peut pas
se confirmer elle-même.

Pour chaque chiffre, un statut :
  confirmé       au moins une autre source donne la même plage (aux tolérances près)
  registre       seul un registre d'immatriculation (Pays-Bas, Nouvelle-Zélande) est d'accord
  partiel        d'autres sources se recoupent en partie (une version de plus ou de moins)
  contredit      d'autres sources donnent autre chose, aucune n'est d'accord
  source unique  aucune autre source n'en parle
Claude ne vérifie à la main que les chiffres qui ne sont pas « confirmé ».

Sortie : data/confirmations/<liste>.json et data/rapport-confirmations.md.
Usage : python scripts/confirmations.py <liste> [id1,id2,...]
"""
import csv
import json
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import recuperer as R  # noqa: E402
import fiches as F  # noqa: E402
import avancement as A  # noqa: E402

CHAMPS = ("puissance", "couple", "vmax", "acc", "poids", "prod")
TOLERANCE = {"puissance": 0.03, "couple": 0.05, "vmax": 0.03, "acc": 0.07, "poids": 0.05, "prod": 0.05}
REGISTRES = {"rdw", "nz"}
SORTIE = R.ROOT / "data" / "confirmations"
RAPPORT = R.ROOT / "data" / "rapport-confirmations.md"


def plage(v):
    """[min, max] d'une valeur de carte ou de source ; None si vide."""
    if v in (None, "", []):
        return None
    if isinstance(v, (int, float)):
        return [float(v), float(v)]
    try:
        nombres = [float(x) for x in v if isinstance(x, (int, float))]
    except TypeError:
        return None
    return [min(nombres), max(nombres)] if nombres else None


def accord(champ, carte, source):
    """« confirme » si les deux bouts sont proches, « partiel » si les plages se touchent, sinon « contredit »."""
    t = TOLERANCE[champ]
    proche = lambda a, b: abs(a - b) <= t * max(abs(a), abs(b), 1)
    if proche(carte[0], source[0]) and proche(carte[1], source[1]):
        return "confirme"
    if source[0] <= carte[1] * (1 + t) and source[1] >= carte[0] * (1 - t):
        return "partiel"
    return "contredit"


def sources_wikipedia(card, row):
    """{champ: [(étiquette, url, plage)]} lus dans les infobox et le texte des articles de la carte."""
    res = {}
    for langue, titre, _ in [a for a in F.articles(card, row) if a[0] in F.LANGUES_INFOBOX][:F.MAX_ARTICLES]:
        url = R.wikipedia_url(titre, langue)
        texte = F.wikitexte(titre, langue)
        if not texte:
            continue
        for champ, valeur in F.lire(F.infobox(texte), langue).items():
            if champ in CHAMPS and plage(valeur):
                res.setdefault(champ, []).append((f"wikipedia {langue}", url, plage(valeur)))
        for champ, valeur in F.corps(texte).items():
            if champ in CHAMPS and plage(valeur):
                res.setdefault(champ, []).append((f"texte {langue}", url, plage(valeur)))
    return res


def sources_officielles(liste):
    chemin = R.ROOT / "data" / "officielles" / f"{liste}.json"
    if not chemin.exists():
        return {}
    res = {}
    for cid, r in json.loads(chemin.read_text(encoding="utf-8")).get("cartes", {}).items():
        for base, b in r.get("bases", {}).items():
            for champ in ("puissance", "poids"):
                if plage(b.get(champ)):
                    res.setdefault(cid, {}).setdefault(champ, []).append((f"base {base}", b.get("url", ""), plage(b[champ])))
    return res


def statut(avis):
    vus = {a["accord"] for a in avis}
    if any(a["accord"] == "confirme" and not a["registre"] for a in avis):
        return "confirmé"
    if "confirme" in vus:
        return "registre"
    if "partiel" in vus:
        return "partiel"
    if "contredit" in vus:
        return "contredit"
    return "source unique"


def main(liste, cibles=None):
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]*", liste):
        raise SystemExit("Nom de liste invalide")
    cards = {c["id"]: c for c in json.loads(R.CARDS_PATH.read_text(encoding="utf-8"))}
    with (R.SOURCES_DIR / f"{liste}.csv").open(encoding="utf-8-sig", newline="") as f:
        rows = [r for r in csv.DictReader(f) if (r.get("id") or "").strip() in cards]
    if cibles:
        rows = [r for r in rows if r["id"].strip() in cibles]
    officielles = sources_officielles(liste)
    SORTIE.mkdir(parents=True, exist_ok=True)
    chemin = SORTIE / f"{liste}.json"
    resultat = json.loads(chemin.read_text(encoding="utf-8")) if chemin.exists() and cibles else {}
    debut = time.time()
    for numero, row in enumerate(rows, 1):
        card = cards[row["id"].strip()]
        A.avancement(numero, len(rows), debut, card.get("nom") or card["id"])
        try:
            trouves = sources_wikipedia(card, row)
        except R.requests.RequestException as e:
            print(f"  {card['id']} : Wikipédia injoignable ({type(e).__name__}), carte sautée")
            continue
        for champ, lst in officielles.get(card["id"], {}).items():
            trouves.setdefault(champ, []).extend(lst)
        fiche = {}
        for champ in CHAMPS:
            valeur = plage(card.get(champ))
            if not valeur:
                continue
            origine = (card.get("sources") or {}).get(champ, "")
            avis = []
            for etiquette, url, p in trouves.get(champ, []):
                if url and origine and url.split("#")[0] == origine.split("#")[0] and etiquette.startswith("wikipedia"):
                    continue  # la source de la carte ne se confirme pas elle-même
                avis.append({"source": etiquette, "url": url, "valeur": p, "accord": accord(champ, valeur, p),
                             "registre": etiquette.split()[-1] in REGISTRES})
            fiche[champ] = {"valeur": card.get(champ), "source_carte": origine, "statut": statut(avis), "avis": avis}
        resultat[card["id"]] = {"nom": f"{card.get('marque', '')} {card.get('nom', '')}".strip(),
                                "verifie_par_isaac": card.get("verifie") is True, "chiffres": fiche}
    chemin.write_text(json.dumps(resultat, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    ecrire_rapport(liste, resultat)


def ecrire_rapport(liste, resultat):
    compte = {}
    for r in resultat.values():
        for f in r["chiffres"].values():
            compte[f["statut"]] = compte.get(f["statut"], 0) + 1
    total = sum(compte.values()) or 1
    lignes = [f"# Confirmations : {liste}", "",
              "Pour chaque chiffre des cartes, combien de sources indépendantes donnent la même valeur "
              "(robot Confirmations, scripts/confirmations.py). Aucune carte n'est modifiée.", "",
              "| Statut | Chiffres | Part |", "| --- | --- | --- |"]
    for s in ("confirmé", "registre", "partiel", "contredit", "source unique"):
        lignes.append(f"| {s} | {compte.get(s, 0)} | {round(100 * compte.get(s, 0) / total)} % |")
    lignes += ["", "## À vérifier à la main (contredit, source unique, partiel)", "",
               "| Carte | Chiffre | Valeur de la carte | Statut | Autres sources |", "| --- | --- | --- | --- | --- |"]
    ordre = {"contredit": 0, "source unique": 1, "partiel": 2}
    a_voir = [(cid, champ, f) for cid, r in resultat.items() if not r["verifie_par_isaac"]
              for champ, f in r["chiffres"].items() if f["statut"] in ordre]
    for cid, champ, f in sorted(a_voir, key=lambda x: (ordre[x[2]["statut"]], x[0])):
        autres = " ; ".join(f"{a['source']} {a['valeur'][0]:g}–{a['valeur'][1]:g}" for a in f["avis"]) or "—"
        lignes.append(f"| {cid} | {champ} | {f['valeur']} | {f['statut']} | {autres} |")
    RAPPORT.write_text("\n".join(lignes) + "\n", encoding="utf-8")
    print(f"{liste} : " + ", ".join(f"{s} {n}" for s, n in sorted(compte.items())))


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    main(sys.argv[1].lower(), [c.strip() for c in sys.argv[2].split(",") if c.strip()] if len(sys.argv) > 2 else None)
