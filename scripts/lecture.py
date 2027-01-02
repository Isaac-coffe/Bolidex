#!/usr/bin/env python3
"""Robot « Lecture des articles » (Claude, IA, 01/01/2027, demande d'Isaac : presque aucune carte sans production ni
puissance). Pour chaque carte d'une liste à qui il manque une production, une puissance, un moteur ou un texte, relit les
articles Wikipédia dans 11 langues et note les phrases qui parlent du nombre d'exemplaires ou de la puissance.
Il ne modifie AUCUNE carte : Claude lit les phrases et décide.
Avec « textes » dans les pages en plus (ajout du 02/01/2027), toutes les cartes de la liste sont lues et le texte complet
des articles fr, en et de est gardé dans data/lecture/<liste>-textes.json, pour sourcer moteur, position et anecdote.
Ce fichier reste sur la branche du robot, il ne va jamais sur main.
Sortie : data/lecture/<liste>.json. Usage : python scripts/lecture.py <liste> [pages en plus, « de:Delage|fr:Delahaye »]"""
import csv, json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import recuperer as R  # noqa: E402
import fiches as F  # noqa: E402

LANGUES = ("fr", "en", "de", "it", "es", "nl", "pl", "cs", "sv", "pt", "ru")
PROD = re.compile(r"exemplaire|unités|voitures (?:ont été |furent |sont )?(?:produites|construites|fabriquées)|châssis|units|copies|examples|"
                  r"cars (?:were |was )?(?:built|made|produced)|were (?:built|made|produced)|production (?:total|figure|run)|Exemplar|Stück|Fahrzeuge|"
                  r"Fahrgestell|esemplari|unità|unidades|ejemplares|stuks|exemplaren|exempla|egzempl|sztuk|kusů|vozů|exemplares|экземпляр|выпущен|штук", re.I)
PUIS = re.compile(r"\d[\d.,]*\s*(?:ch\b|cv\b|PS\b|kW\b|hp\b|bhp\b|PK\b|KM\b|hk\b|л\. ?с|chevaux|cavalli|caballos|koní)", re.I)
CLE = re.compile(r"^\|\s*(production|produ[a-zé]*|exempl\w*|esemplari|unidades|units|stückzahl|puissance\w*|potenza\w*|potencia\w*|power\w*|"
                 r"leistung\w*|moteur\w*|motor\w*|motore\w*|engine\w*|cylindrée|bauzeitraum|années de production|masse\w*|poids\w*)[^=]*=\s*(.+)", re.I)


def lots(l, n):
    for i in range(0, len(l), n):
        yield l[i:i + n]


def qids_de(titres, langue):
    res = {}
    for lot in lots(titres, 40):
        q = R.get_json(f"https://{langue}.wikipedia.org/w/api.php", {"action": "query", "prop": "pageprops", "ppprop": "wikibase_item",
                       "redirects": 1, "titles": "|".join(lot), "format": "json"}).get("query", {})
        vrai = {t: t for t in lot}
        for cle in ("normalized", "redirects"):
            suite = {x["from"]: x["to"] for x in q.get(cle, [])}
            vrai = {a: suite.get(b, b) for a, b in vrai.items()}
        ids = {p["title"]: p.get("pageprops", {}).get("wikibase_item") for p in q.get("pages", {}).values()}
        res.update({a: ids.get(b) for a, b in vrai.items()})
    return res


def liens(qids):
    res = {}
    for lot in lots(sorted(qids), 50):
        d = R.get_json("https://www.wikidata.org/w/api.php", {"action": "wbgetentities", "ids": "|".join(lot), "props": "sitelinks", "format": "json"})
        for q, e in d.get("entities", {}).items():
            res[q] = {k[:-4]: v["title"] for k, v in e.get("sitelinks", {}).items() if k.endswith("wiki") and k[:-4] in LANGUES}
    return res


def articles(langue, titres):
    res = {}
    for lot in lots(titres, 15):
        q = R.get_json(f"https://{langue}.wikipedia.org/w/api.php", {"action": "query", "prop": "revisions", "rvprop": "content", "rvslots": "main",
                       "redirects": 1, "titles": "|".join(lot), "format": "json"}).get("query", {})
        vrai = {t: t for t in lot}
        for cle in ("normalized", "redirects"):
            suite = {x["from"]: x["to"] for x in q.get(cle, [])}
            vrai = {a: suite.get(b, b) for a, b in vrai.items()}
        txt = {p["title"]: p.get("revisions", [{}])[0].get("slots", {}).get("main", {}).get("*", "") for p in q.get("pages", {}).values()}
        res.update({a: txt.get(b, "") for a, b in vrai.items()})
    return res


def extrait(t):
    """Infobox utile, phrases sur la production, phrases sur la puissance, début du texte."""
    t = re.sub(r"<ref[^>/]*/>|<ref.*?</ref>|<!--.*?-->", "", t, flags=re.S)
    box, prod, puis, intro = [], [], [], ""
    for ligne in t.split("\n"):
        m = CLE.match(ligne.strip())
        if m:
            box.append(f"{m.group(1)}={F.nettoyer(m.group(2))[:160]}")
        nu = F.nettoyer(ligne).strip()
        if not intro and len(nu) > 80 and not ligne.startswith(("|", "{", "!", "[[F", "[[D")):
            intro = nu[:500]
        for ph in re.split(r"(?<=[.;!?])\s+(?=[A-ZÉÀИВ])", nu):
            if re.search(r"\d", ph) and PROD.search(ph) and len(prod) < 14:
                prod.append(ph[:330])
            elif PUIS.search(ph) and len(puis) < 6:
                puis.append(ph[:260])
    return {"box": box[:14], "prod": prod, "puis": puis, "intro": intro}


def main(liste, plus=""):
    cartes = [c for c in json.loads((R.ROOT / "data/cartes.json").read_text(encoding="utf-8")) if c.get("liste") == liste]
    complet = "textes" in plus.split("|")
    cartes = [c for c in cartes if complet or not (c.get("prod") or c.get("prodTxt")) or not c.get("puissance") or not c.get("moteur") or len(c.get("histo") or "") < 200]
    rangs = {r["id"]: r for r in csv.DictReader(open(R.ROOT / f"data/sources/{liste}.csv", encoding="utf-8"))}
    titres = {c["id"]: {l: t for l in ("fr", "en") if (t := R.article_title(rangs.get(c["id"], {}).get(f"wiki_{l}") or c.get(f"wiki_{l}")))} for c in cartes}
    q = {c["id"]: c.get("wikidata") or rangs.get(c["id"], {}).get("wikidata") for c in cartes}
    for l in ("fr", "en"):
        d = qids_de(sorted({t[l] for i, t in titres.items() if l in t and not q[i]}), l)
        for i, t in titres.items():
            if l in t and not q[i]:
                q[i] = d.get(t[l])
    s = liens({x for x in q.values() if x})
    for i in titres:
        titres[i] = {**s.get(q[i], {}), **titres[i]}
    extra = [x.split(":", 1) for x in plus.split("|") if ":" in x]
    textes = {}
    for l in LANGUES:
        textes[l] = articles(l, sorted({t[l] for t in titres.values() if l in t} | {t for a, t in extra if a == l}))
        print(l, len(textes[l]), flush=True)
    res = {i: {l: {"titre": t, **extrait(textes[l].get(t, ""))} for l, t in ts.items()} for i, ts in titres.items()}
    for l, t in extra:
        brut = re.sub(r"<ref[^>/]*/>|<ref.*?</ref>", "", textes[l].get(t, ""), flags=re.S)
        res[f"page {l}:{t}"] = {"lignes": [n[:400] for x in brut.split("\n") if (n := F.nettoyer(x)) and re.search(r"\d", n) and (PROD.search(n) or PUIS.search(n))][:150]}
    d = R.ROOT / "data/lecture"; d.mkdir(exist_ok=True)
    if complet:
        def propre(t):
            t = re.sub(r"<ref[^>/]*/>|<ref.*?</ref>|<!--.*?-->", "", t, flags=re.S)
            return "\n".join(n for x in t.split("\n") if (n := F.nettoyer(x).strip()))[:40000]
        pages = {l: {t for ts in titres.values() if (t := ts.get(l))} for l in ("fr", "en", "de")}
        (d / f"{liste}-textes.json").write_text(json.dumps({"cartes": titres, "pages": {l: {t: propre(textes[l].get(t, "")) for t in sorted(p)}
                                                for l, p in pages.items()}}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (d / f"{liste}.json").write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(liste, len(cartes), "cartes lues")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "")
