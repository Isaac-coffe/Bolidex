"""Robot Filets (Claude, IA, 30/12/2026, demande d'Isaac) : complète l'inventaire du lot Europe.

L'inventaire de Wikidata a des trous (constructeur ou nature mal renseignés, fiches sans nom français). Ce robot :
  1. relit la fiche de chaque modèle de l'inventaire (nom dans toutes les langues, articles, constructeur, années) ;
  2. suit les palettes de navigation des articles (chronologies de marques) et les catégories où ces voitures
     sont rangées, en plusieurs langues, pour trouver les modèles que l'inventaire a manqués ;
  3. mesure ce qui existe pour chaque modèle : longueur des articles, nombre de photos dans Commons.
Il ne modifie aucune carte. Sortie : data/inventaire/filets-europe.json, un objet {"modeles", "natures",
"organisations", "palettes"} que Claude trie ensuite.
"""
import collections
import json
import re
import sys
import time
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
from inventaire import AGENT, natures_voiture  # noqa: E402

RACINE = Path(__file__).resolve().parent.parent
PAYS = ("allemagne royaume-uni espagne suede pays-bas belgique autriche suisse tchequie slovaquie pologne hongrie "
        "roumanie russie ukraine bielorussie serbie croatie slovenie bulgarie grece portugal danemark norvege finlande "
        "irlande monaco liechtenstein lettonie lituanie estonie turquie urss rda tchecoslovaquie yougoslavie").split()
LANGUES = ["en", "de", "fr", "es", "it", "nl", "sv", "cs", "pl", "ro", "ru", "sr", "pt"]
PALETTE = re.compile(r"navbox|navigationsleiste|navleiste|palette|navegaci|navigat|navigace|navbar|navmal|навиг|navrám|informații", re.I)

s = requests.Session()
s.headers["User-Agent"] = AGENT.replace("Inventaire", "Filets")


def api(hote, **p):
    p = {"format": "json", "formatversion": "2", "maxlag": "5", **p}
    for i in range(8):
        attente = 5 * (i + 1)
        try:
            r = s.post(f"https://{hote}/w/api.php", data=p, timeout=60)
            time.sleep(0.15)
            if r.status_code == 200:
                d = r.json()
                if "error" not in d:
                    return d
                print("  …", hote, d["error"].get("code"), flush=True)
                if d["error"].get("code") not in ("maxlag", "ratelimited", "readonly"):
                    return {}
            else:
                print("  …", hote, r.status_code, flush=True)
            attente = max(attente, int(r.headers.get("Retry-After", 0) or 0))
        except (requests.RequestException, ValueError) as e:
            print("  …", hote, e, flush=True)
        time.sleep(attente)
    print("ABANDON", hote, str(p)[:150], flush=True)
    return {}


def paquets(l, n=50):
    l = list(l)
    return (l[i:i + n] for i in range(0, len(l), n))


def pages(hote, titres, **p):
    """Une requête « prop » par paquets de titres, suites comprises : rend {titre: page} (listes additionnées)."""
    res = {}
    for lot in paquets(titres):
        suite = {}
        while True:
            d = api(hote, action="query", titles="|".join(lot), **p, **suite)
            for pg in d.get("query", {}).get("pages", []):
                a = res.setdefault(pg["title"], {})
                for k, v in pg.items():
                    a[k] = a.get(k, []) + v if isinstance(v, list) else v
            suite = d.get("continue")
            if not suite:
                break
    return res


def annee(claims, props):
    r = []
    for p in props:
        for c in claims.get(p, []):
            v = c.get("mainsnak", {}).get("datavalue", {}).get("value")
            m = re.match(r"\+(\d{4})", v.get("time", "")) if isinstance(v, dict) else None
            if m and v.get("precision", 9) >= 9:
                r.append(int(m.group(1)))
    return r


def ids(claims, p):
    return [c["mainsnak"]["datavalue"]["value"]["id"] for c in claims.get(p, [])
            if c.get("mainsnak", {}).get("datavalue") and c.get("rank") != "deprecated"]


def fiches(qids):
    res = {}
    for n, lot in enumerate(paquets(sorted(qids))):
        d = api("www.wikidata.org", action="wbgetentities", ids="|".join(lot), props="labels|claims|sitelinks|descriptions")
        for q, e in d.get("entities", {}).items():
            if "missing" in e:
                continue
            c, lab = e.get("claims", {}), {k: v["value"] for k, v in e.get("labels", {}).items()}
            deb, fin = annee(c, ("P571", "P580", "P2031", "P577", "P729")), annee(c, ("P582", "P2032", "P576", "P730", "P2669"))
            liens = {k[:-4]: v["title"] for k, v in e.get("sitelinks", {}).items()
                     if k.endswith("wiki") and k not in ("commonswiki", "specieswiki", "simplewiki")}
            com = e.get("sitelinks", {}).get("commonswiki", {}).get("title", "")
            com = com[9:] if com.startswith("Category:") else ""
            p373 = [x["mainsnak"]["datavalue"]["value"] for x in c.get("P373", []) if x["mainsnak"].get("datavalue")]
            res[q] = {"qid": e.get("id", q), "nom": lab.get("fr") or lab.get("mul") or lab.get("en") or lab.get("de") or next(iter(lab.values()), ""),
                      "noms": {k: lab[k] for k in ("fr", "mul", "en", "de") if k in lab},
                      "desc": (e.get("descriptions", {}).get("fr") or e.get("descriptions", {}).get("en") or e.get("descriptions", {}).get("de") or {}).get("value", ""),
                      "nat": sorted(set(ids(c, "P31") + ids(c, "P279"))), "orgs": sorted(set(ids(c, "P176") + ids(c, "P1716"))),
                      "origine": ids(c, "P495"), "parents": sorted(set(ids(c, "P279") + ids(c, "P361"))),
                      "debut": min(deb) if deb else None, "fin": max(fin) if fin else None,
                      "wiki": liens, "commons": (p373 or [com])[0], "image": bool(c.get("P18"))}
        if n % 20 == 0:
            print(f"  fiches : {n * 50}", flush=True)
    return res


def main():
    natures = natures_voiture()
    base = {}
    for p in PAYS:
        for d in json.loads((RACINE / "data" / "inventaire" / f"{p}.json").read_text(encoding="utf-8")):
            base.setdefault(d["qid"], []).append(p)
    print(len(base), "modèles dans l'inventaire")
    modeles = fiches(base)
    for q, m in modeles.items():
        m["pays_inv"] = base.get(q, [])
        m["voiture"] = True
    palettes = {}
    vus = set(base) | set(modeles)
    for tour in (1, 2):  # deux tours : les modèles trouvés mènent à d'autres palettes
        trouves = {}  # QID → d'où il vient
        for lg in LANGUES:
            hote = f"{lg}.wikipedia.org"
            titres = {m["wiki"][lg] for m in modeles.values() if m["voiture"] and lg in m["wiki"] and (tour == 1 or not m.get("pays_inv"))}
            if not titres:
                continue
            pg = pages(hote, sorted(titres), prop="templates|categories", tllimit="max", tlnamespace="10", cllimit="max", clshow="!hidden")
            mod, cat = collections.Counter(), collections.Counter()
            for x in pg.values():
                mod.update(t["title"] for t in x.get("templates", []))
                cat.update(t["title"] for t in x.get("categories", []))
            # Palettes : modèles employés par au moins 2 voitures (pas ceux de tout le monde) et bâtis sur une boîte de navigation.
            cand = [t for t, n in mod.items() if 2 <= n <= 700 and (lg, t) not in palettes]
            inf = pages(hote, cand, prop="templates|links", tllimit="max", pllimit="max", plnamespace="0")
            liens = {}
            for t in cand:
                x = inf.get(t, {})
                ts = " ".join(y["title"] for y in x.get("templates", []))
                ls = {y["title"] for y in x.get("links", [])}
                if ls and (PALETTE.search(ts) or PALETTE.search(t)):
                    part = len(ls & titres) / len(ls)
                    palettes[(lg, t)] = [len(ls), round(part, 2)]
                    if part >= 0.08:
                        for l in ls - titres:
                            liens.setdefault(l, t)
            # Catégories : au moins 3 voitures de l'inventaire et un quart de leurs pages.
            cs = [c for c, n in cat.items() if n >= 3 and (lg, c) not in palettes]
            info = pages(hote, cs, prop="categoryinfo")
            for c in cs:
                total = info.get(c, {}).get("categoryinfo", {}).get("pages", 0)
                if not total or cat[c] / total < 0.25:
                    continue
                palettes[(lg, c)] = [total, round(cat[c] / total, 2)]
                suite = {}
                while True:
                    d = api(hote, action="query", list="categorymembers", cmtitle=c, cmnamespace="0", cmlimit="max", **suite)
                    for y in d.get("query", {}).get("categorymembers", []):
                        if y["title"] not in titres:
                            liens.setdefault(y["title"], c)
                    suite = d.get("continue")
                    if not suite:
                        break
            # Titres → fiches Wikidata (redirections suivies)
            n0 = len(trouves)
            for lot in paquets(sorted(liens)):
                d = api(hote, action="query", titles="|".join(lot), prop="pageprops", ppprop="wikibase_item", redirects="1").get("query", {})
                vers = {}
                for y in d.get("normalized", []) + d.get("redirects", []):
                    vers[y["to"]] = y["from"]
                for x in d.get("pages", []):
                    q = x.get("pageprops", {}).get("wikibase_item")
                    if q and q not in vus and "tofragment" not in x:
                        t = x["title"]
                        while t not in liens and t in vers:
                            t = vers.pop(t)
                        trouves.setdefault(q, f"{lg}:{liens.get(t, '?')}")
            print(f"tour {tour}, {lg} : {len(titres)} articles, {len(liens)} liens, {len(trouves) - n0} fiches nouvelles", flush=True)
        vus |= set(trouves)
        nv = fiches(trouves)
        for q, m in nv.items():
            m["pays_inv"], m["via"] = [], trouves.get(q, "")
            m["voiture"] = bool(set(m["nat"]) & natures)
            modeles[q] = m
        print(f"tour {tour} : {len(nv)} fiches, dont {sum(m['voiture'] for m in nv.values())} voitures", flush=True)
    # Ce que valent les articles et la galerie.
    for lg in ("en", "de", "fr"):
        t = {m["wiki"][lg]: q for q, m in modeles.items() if lg in m["wiki"]}
        for ti, x in pages(f"{lg}.wikipedia.org", sorted(t), prop="info").items():
            if ti in t:
                modeles[t[ti]].setdefault("long", {})[lg] = x.get("length", 0)
    t = collections.defaultdict(list)
    for q, m in modeles.items():
        if m["commons"]:
            t["Category:" + m["commons"].replace("_", " ")].append(q)
    for ti, x in pages("commons.wikimedia.org", sorted(t), prop="categoryinfo").items():
        for q in t.get(ti, []):
            ci = x.get("categoryinfo", {})
            modeles[q]["photos"] = [ci.get("files", 0), ci.get("subcats", 0)]
    # Noms des natures et pays des constructeurs.
    nat = {n for m in modeles.values() for n in m["nat"]}
    orgs = {o for m in modeles.values() for o in m["orgs"]}
    noms_nat, noms_org = {}, {}
    for cible, src in ((noms_nat, nat), (noms_org, orgs)):
        for lot in paquets(sorted(src)):
            for q, e in api("www.wikidata.org", action="wbgetentities", ids="|".join(lot), props="labels|claims").get("entities", {}).items():
                lab = {k: v["value"] for k, v in e.get("labels", {}).items()}
                cible[q] = [lab.get("fr") or lab.get("mul") or lab.get("en") or lab.get("de") or next(iter(lab.values()), q), ids(e.get("claims", {}), "P17")]
    sortie = {"modeles": sorted(modeles.values(), key=lambda m: m["qid"]), "natures": noms_nat, "organisations": noms_org,
              "palettes": {f"{a}:{b}": v for (a, b), v in palettes.items()}}
    (RACINE / "data" / "inventaire" / "filets-europe.json").write_text(json.dumps(sortie, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(len(modeles), "fiches écrites")


if __name__ == "__main__":
    main()
