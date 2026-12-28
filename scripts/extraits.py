#!/usr/bin/env python3
"""Extraits d'articles pour rédiger l'historique et l'anecdote des cartes (écrit par Claude, IA, 28/12/2026).

Pour chaque carte demandée : l'article Wikipédia de la carte (wiki_fr, wiki_en), et sinon ceux que Wikidata
relie à la carte (fr, en, it, de, es). Garde le texte brut des articles, coupé à une longueur raisonnable.
Ne modifie aucune carte : le résultat va dans un fichier à part, lu par Claude pour rédiger (chaque texte
écrit cite l'article d'où il vient). Rien n'est publié dans le dépôt.

Usage : python scripts/extraits.py <sortie.json> [listes séparées par des virgules] [ids séparés par des virgules]
"""
import json
import sys
import time
import urllib.parse
from pathlib import Path

import requests

RACINE = Path(__file__).resolve().parent.parent
session = requests.Session()
session.headers.update({"User-Agent": "BolidexBot/1.0 (https://github.com/Isaac-coffe/Bolidex; jeu de cartes)"})
LANGUES = ["fr", "en", "it", "de", "es"]
MAX = 9000


def get(url, params):
    for essai in range(5):
        try:
            r = session.get(url, params=params, timeout=30)
            if r.status_code == 429 or r.status_code >= 500:
                time.sleep(3 * (essai + 1)); continue
            r.raise_for_status()
            return r.json()
        except requests.RequestException:
            time.sleep(3 * (essai + 1))
    return None


def titre(url):
    return urllib.parse.unquote(url.rsplit("/wiki/", 1)[1]).replace("_", " ")


def texte(langue, t):
    d = get(f"https://{langue}.wikipedia.org/w/api.php", {
        "action": "query", "prop": "extracts", "explaintext": 1, "redirects": 1, "titles": t,
        "format": "json", "formatversion": 2})
    try:
        p = d["query"]["pages"][0]
        return p.get("title"), (p.get("extract") or "")[:MAX]
    except (TypeError, KeyError, IndexError):
        return None, ""


def liens_wikidata(qid):
    d = get("https://www.wikidata.org/w/api.php", {"action": "wbgetentities", "ids": qid, "props": "sitelinks",
                                                    "format": "json"})
    try:
        sl = d["entities"][qid].get("sitelinks", {})
    except (TypeError, KeyError):
        return {}
    return {l: sl[l + "wiki"]["title"] for l in LANGUES if l + "wiki" in sl}


def main():
    sortie = Path(sys.argv[1])
    listes = set(filter(None, (sys.argv[2] if len(sys.argv) > 2 else "").split(",")))
    ids = set(filter(None, (sys.argv[3] if len(sys.argv) > 3 else "").split(",")))
    cartes = json.loads((RACINE / "data" / "cartes.json").read_text(encoding="utf-8"))
    choix = [c for c in cartes if (c.get("liste") or "porsche") in listes or c["id"] in ids]
    res = {}
    for i, c in enumerate(choix, 1):
        arts = {}
        for champ, l in (("wiki_fr", "fr"), ("wiki_en", "en")):
            if c.get(champ) and "/wiki/" in c[champ]:
                arts[l] = titre(c[champ])
        if len(arts) < 2 and c.get("wikidata"):
            q = c["wikidata"].rstrip("/").rsplit("/", 1)[-1].split("#")[0]
            for l, t in liens_wikidata(q).items():
                if l not in arts and len(arts) < 2:
                    arts[l] = t
        textes = {}
        for l, t in arts.items():
            vrai, x = texte(l, t)
            if x:
                textes[l] = {"url": f"https://{l}.wikipedia.org/wiki/" + urllib.parse.quote((vrai or t).replace(" ", "_")), "texte": x}
        res[c["id"]] = {"nom": f"{c.get('marque', '')} {c.get('nom', '')}".strip(), "liste": c.get("liste"),
                        "debut": c.get("debut"), "articles": textes}
        if i % 50 == 0:
            print(f"{i}/{len(choix)}", flush=True)
    sortie.write_text(json.dumps(res, ensure_ascii=False, indent=0), encoding="utf-8")
    print(len(res), "cartes ;", sum(1 for v in res.values() if not v["articles"]), "sans article")


if __name__ == "__main__":
    main()
