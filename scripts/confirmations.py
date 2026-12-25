#!/usr/bin/env python3
"""Robot Confirmations (Claude, IA, décembre 2026) : pour chaque chiffre déjà dans une carte, compte combien de
sources indépendantes donnent la même valeur. Il ne modifie AUCUNE carte.

Sources relues :
  - les fiches d'identité (infobox) des articles Wikipédia dans chaque langue lisible ;
  - le texte de ces articles, pour la puissance et la vitesse maxi, et la production (pistes) ;
  - les tableaux de motorisations de ces articles et de l’article allemand (ajouté le 24/12/2026) ;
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
    liste = F.articles(card, row)
    lus = [a for a in liste if a[0] in F.LANGUES_INFOBOX][:F.MAX_ARTICLES] + [a for a in liste if a[0] == "de"][:1]
    for langue, titre, _ in lus:
        url = R.wikipedia_url(titre, langue)
        texte = F.wikitexte(titre, langue)
        if not texte:
            continue
        for champ, valeur in (F.lire(F.infobox(texte), langue).items() if langue in F.LANGUES_INFOBOX else ()):
            if champ in CHAMPS and plage(valeur):
                res.setdefault(champ, []).append((f"wikipedia {langue}", url, plage(valeur)))
        # Ajoutés par Claude (IA) le 24/12/2026 : tableaux de motorisations et production citée dans le texte.
        for champ, valeur in F.tableaux(texte).items():
            if champ in CHAMPS and plage(valeur):
                res.setdefault(champ, []).append((f"tableau {langue}", url, plage(valeur)))
        for n in F.productions(texte):
            res.setdefault("prod", []).append((f"texte {langue}", url, [float(n), float(n)]))
        for champ, valeur in F.corps(texte).items():
            if champ in CHAMPS and plage(valeur):
                res.setdefault(champ, []).append((f"texte {langue}", url, plage(valeur)))
    return res


def bases_brutes(liste):
    """{id de carte: {base: fiche de la base}} tel que le robot Bases officielles l'a écrit."""
    chemin = R.ROOT / "data" / "officielles" / f"{liste}.json"
    if not chemin.exists():
        return {}
    return {cid: r.get("bases", {}) for cid, r in json.loads(chemin.read_text(encoding="utf-8")).get("cartes", {}).items()}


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


# ---------------------------------------------------------------------------------------------------------
# Champs texte comparés aux bases officielles (Claude, IA, 24/12/2026, demande d'Isaac : « exploiter les bases
# au maximum », cases pleines comprises) : cylindrée (lue dans le champ moteur), énergie, boîte, roues motrices.

def litres_carte(moteur):
    """Cylindrées écrites dans le champ moteur d'une carte (« 1,6 à 2,0 L », « 1 598 cm3 », « 2.0 JTS ») → [min, max] en
    litres, ou None."""
    t = str(moteur or "")
    vus = [float(x.replace(",", ".")) for x in re.findall(r"(?<![\d.,])(\d{1,2}[.,]\d{1,2})\s*(?:à|a|-|–|to|ou|et)?\s*(?:\d{1,2}[.,]\d)?\s*(?:L\b|l\b|litres?|liter)", t)]
    vus += [float(x.replace(",", ".")) for x in re.findall(r"(?:à|a|-|–|to|ou|et)\s*(\d{1,2}[.,]\d{1,2})\s*(?:L\b|litres?)", t)]
    vus += [int(re.sub(r"\D", "", x)) / 1000 for x in re.findall(r"(?<![\w.,])(\d{1,2}[   .]?\d{3}|\d{3})\s*(?:cm3|cm³|cc)\b", t)]
    vus += [float(x.replace(",", ".")) for x in re.findall(r"(?<![\d.,/])([1-8][.,]\d)(?=\s*(?:i\b|L?\s*(?:TS|JTS|JTD|JTDm|V6|V8|V12|TBi|Twin|turbo|16V|8V|HDi|dCi|TDI|TSI|VTi|THP|BlueHDi|PureTech|MultiAir|Multijet|e-?Torq)))", t)]
    vus = [x for x in vus if 0.3 <= x <= 9]
    return [min(vus), max(vus)] if vus else None


def type_boite(t):
    """« Manuelle 5 rapports », « Manuelle 5 » → (« Manuelle », 5) ; « Double embrayage 7 rapports » → (« Double embrayage », 7)."""
    t = str(t or "")
    for nom in ("Double embrayage", "Robotisée", "Variation continue", "Automatique", "Manuelle", "Séquentielle"):
        if nom.lower() in t.lower():
            n = [int(x) for x in re.findall(r"(\d+)", t)]
            return nom, tuple(n) if n else None
    if re.search(r"\bCVT\b|continue", t, re.I):
        return "Variation continue", None
    return None, None


def comparer_textes(card, bases):
    """Avis des bases sur l'énergie, la boîte, les roues motrices et la cylindrée de la carte."""
    res = {}
    # Cylindrée (litres)
    valeur = litres_carte(card.get("moteur"))
    avis = []
    for src, d in bases.items():
        if d.get("cylindree"):
            p = [d["cylindree"][0] / 1000, d["cylindree"][1] / 1000]
            if valeur:
                proche = lambda a, b: abs(a - b) <= 0.06 * max(a, b) + 0.05
                acc = "confirme" if proche(valeur[0], p[0]) and proche(valeur[1], p[1]) else (
                    "partiel" if p[0] <= valeur[1] + 0.1 and p[1] >= valeur[0] - 0.1 else "contredit")
            else:
                acc = "piste"
            avis.append({"source": f"base {src}", "url": d.get("url", ""), "valeur": [round(p[0], 2), round(p[1], 2)],
                         "accord": acc, "registre": src in REGISTRES})
    if avis:
        res["cylindree"] = {"valeur": valeur, "source_carte": (card.get("sources") or {}).get("moteur", ""),
                            "statut": statut(avis) if valeur else "vide", "avis": avis}
    # Énergie, boîte, roues motrices : la valeur de la carte est-elle vue dans la base ?
    for champ in ("energie", "boite", "trans"):
        avis = []
        for src, d in bases.items():
            vus = d.get(champ)
            if not vus:
                continue
            total = sum(vus.values()) or 1
            principal = max(vus, key=vus.get)
            carte = card.get(champ)
            if not carte:
                acc = "piste"
            elif champ == "energie":
                acc = "confirme" if carte == principal else ("partiel" if carte in vus else "contredit")
            elif champ == "trans":
                mots = {m for m in ("Traction", "Propulsion", "Intégrale") if m in carte}
                acc = "confirme" if mots == set(vus) else ("partiel" if mots & set(vus) else "contredit")
            else:
                tc, nc = type_boite(carte)
                # Les registres classent les boîtes robotisées et à double embrayage en « automatique », et les
                # réducteurs des électriques en « variation continue » (Claude, IA, 25/12/2026 : 100 faux contredits).
                EQUIV = {"Robotisée": "Automatique", "Double embrayage": "Automatique", "Séquentielle": "Automatique",
                         "Réducteur": "Variation continue"}
                if "réducteur" in carte.lower():
                    tc, nc = "Variation continue", None
                tc = EQUIV.get(tc, tc)
                vus = {(EQUIV.get(type_boite(v)[0], type_boite(v)[0]) + (" " + " ".join(map(str, type_boite(v)[1])) if type_boite(v)[1] else "")): n
                       for v, n in vus.items()}
                types = {type_boite(v)[0] for v in vus}
                # « Manuelle 4 ou 5 rapports » : confirmé si la base voit l'un de ces nombres de rapports.
                exact = any(type_boite(v)[0] == tc and set(type_boite(v)[1] or ()) & set(nc) for v in vus) if nc else tc in types
                acc = "confirme" if exact else ("partiel" if tc in types else "contredit")
            avis.append({"source": f"base {src}", "url": d.get("url", ""),
                         "valeur": {v: round(100 * n / total) for v, n in vus.items()},
                         "accord": acc, "registre": src in REGISTRES})
        if avis:
            res[champ] = {"valeur": card.get(champ), "source_carte": (card.get("sources") or {}).get(champ, ""),
                          "statut": statut(avis) if card.get(champ) else "vide", "avis": avis}
    return res


def minimum_registres(bases):
    """Nombre de véhicules vus dans les registres : un minimum sûr pour la production. Pays-Bas et Nouvelle-Zélande
    s'additionnent (pays différents) ; la base européenne, qui contient déjà les Pays-Bas, est prise seule."""
    nl_nz = sum(d.get("vehicules", 0) for s, d in bases.items() if s in REGISTRES)
    return max(nl_nz, bases.get("eee", {}).get("vehicules", 0))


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
    brutes = bases_brutes(liste)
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
        bases = brutes.get(card["id"], {})
        for champ in CHAMPS:
            valeur = plage(card.get(champ))
            origine = (card.get("sources") or {}).get(champ, "")
            if not valeur:
                # Case vide (ajouté par Claude, IA, 24/12/2026) : tout ce qui a été trouvé devient une piste pour le
                # recoupement à la main, y compris les plages partielles des bases.
                pistes = [{"source": e, "url": u, "valeur": p} for e, u, p in trouves.get(champ, [])]
                if champ == "prod" and minimum_registres(bases):
                    pistes.append({"source": "registres (minimum)", "url": "", "valeur": [minimum_registres(bases)] * 2})
                fiche[champ] = {"valeur": None, "statut": "vide", "pistes": pistes}
                continue
            avis = []
            for etiquette, url, p in trouves.get(champ, []):
                if url and origine and url.split("#")[0] == origine.split("#")[0] and etiquette.startswith(("wikipedia", "tableau")):
                    continue  # la source de la carte ne se confirme pas elle-même
                acc = accord(champ, valeur, p)
                if champ == "prod" and etiquette.startswith("texte") and acc != "confirme":
                    acc = "piste"  # l'article cite souvent le nombre d'une seule version : ni pour ni contre
                avis.append({"source": etiquette, "url": url, "valeur": p, "accord": acc,
                             "registre": etiquette.split()[-1] in REGISTRES})
            if champ == "prod" and minimum_registres(bases):
                mini = minimum_registres(bases)
                avis.append({"source": "registres (minimum)", "url": "", "valeur": [mini, mini], "registre": True,
                             "accord": "contredit" if valeur[1] < 0.95 * mini else "piste"})
            fiche[champ] = {"valeur": card.get(champ), "source_carte": origine, "statut": statut(avis), "avis": avis}
        fiche.update(comparer_textes(card, bases))
        resultat[card["id"]] = {"nom": f"{card.get('marque', '')} {card.get('nom', '')}".strip(),
                                "verifie_par_isaac": card.get("verifie") is True, "chiffres": fiche}
    chemin.write_text(json.dumps(resultat, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    ecrire_rapport(liste, resultat)


def montrer(v):
    """Valeur d'un avis pour le rapport : plage « 120–250 » ou répartition « Essence 65 %, Diesel 35 % »."""
    if isinstance(v, dict):
        return ", ".join(f"{k} {n} %" for k, n in v.items())
    if isinstance(v, (list, tuple)) and v and all(isinstance(x, (int, float)) for x in v):
        return f"{v[0]:g}" if v[0] == v[-1] else f"{v[0]:g}–{v[-1]:g}"
    return str(v)


def ecrire_rapport(liste, resultat):
    compte = {}
    for r in resultat.values():
        for f in r["chiffres"].values():
            compte[f["statut"]] = compte.get(f["statut"], 0) + 1
    total = sum(n for s, n in compte.items() if s != "vide") or 1
    lignes = [f"# Confirmations : {liste}", "",
              "Pour chaque chiffre des cartes, combien de sources indépendantes donnent la même valeur "
              "(robot Confirmations, scripts/confirmations.py). Aucune carte n'est modifiée. Depuis le 24/12/2026 : "
              "tableaux de motorisations, article allemand, production citée dans le texte, minimum des registres, "
              "et comparaison de la cylindrée, de l'énergie, de la boîte et des roues motrices aux bases officielles.", "",
              "| Statut | Chiffres | Part |", "| --- | --- | --- |"]
    for s in ("confirmé", "registre", "partiel", "contredit", "source unique"):
        lignes.append(f"| {s} | {compte.get(s, 0)} | {round(100 * compte.get(s, 0) / total)} % |")
    lignes.append(f"| cases vides | {compte.get('vide', 0)} | |")
    # Recoupement à la main : tout ce qui n'est pas « confirmé », les contredits d'abord (protocole du 24/12/2026).
    lignes += ["", "## À vérifier à la main (contredit, registre, partiel, source unique)", "",
               "| Carte | Chiffre | Valeur de la carte | Statut | Autres sources |", "| --- | --- | --- | --- | --- |"]
    ordre = {"contredit": 0, "registre": 1, "partiel": 2, "source unique": 3}
    a_voir = [(cid, champ, f) for cid, r in resultat.items() if not r["verifie_par_isaac"]
              for champ, f in r["chiffres"].items() if f["statut"] in ordre]
    for cid, champ, f in sorted(a_voir, key=lambda x: (ordre[x[2]["statut"]], x[0])):
        autres = " ; ".join(f"{a['source']} {montrer(a['valeur'])}" for a in f.get("avis", [])) or "—"
        lignes.append(f"| {cid} | {champ} | {f['valeur']} | {f['statut']} | {autres} |")
    # Cases vides : les pistes trouvées, pour les remplir à la main avec une source.
    vides = [(cid, champ, f) for cid, r in resultat.items() if not r["verifie_par_isaac"]
             for champ, f in r["chiffres"].items() if f["statut"] == "vide"]
    lignes += ["", f"## Cases vides ({len(vides)}), avec les pistes trouvées", "",
               "| Carte | Case | Pistes |", "| --- | --- | --- |"]
    for cid, champ, f in sorted(vides, key=lambda x: (not (x[2].get("pistes") or x[2].get("avis")), x[0], x[1])):
        p = f.get("pistes") or f.get("avis") or []
        lignes.append(f"| {cid} | {champ} | " + (" ; ".join(f"{a['source']} {montrer(a['valeur'])}" for a in p) or "aucune") + " |")
    RAPPORT.write_text("\n".join(lignes) + "\n", encoding="utf-8")
    print(f"{liste} : " + ", ".join(f"{s} {n}" for s, n in sorted(compte.items())))


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    main(sys.argv[1].lower(), [c.strip() for c in sys.argv[2].split(",") if c.strip()] if len(sys.argv) > 2 else None)
