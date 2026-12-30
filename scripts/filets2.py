"""Robot Filets, deuxième passage (Claude, IA, 30/12/2026) : rattrape ce que le premier a laissé.

  - fiches Wikidata perdues pendant les ralentissements (les palettes et catégories utiles sont relues) ;
  - modèles marquants que Claude a listés à la main (data/inventaire/titres-a-chercher.txt) ;
  - petites marques d'un seul modèle, que Wikidata décrit comme « constructeur » (pays, photo, longueur) ;
  - photos : recherche dans Commons pour les modèles bien décrits mais sans photo connue.
Aucune carte n'est modifiée. Sortie : data/inventaire/filets2-europe.json.
"""
import json

import filets as f
import tri_europe

ORIG = f.api


def api(hote, **p):
    p.setdefault("maxlag", "60")
    return ORIG(hote, **p)


f.api = api


def main():
    natures = f.natures_voiture()
    inv = f.RACINE / "data" / "inventaire"
    F = json.loads((inv / "filets-europe.json").read_text(encoding="utf-8"))
    connus = {m["qid"] for m in F["modeles"]}
    marques = [m for m in F["modeles"] if not m["voiture"] and any(
        F["natures"].get(n, [""])[0] in ("constructeur automobile", "marque automobile", "constructeur automobile disparu") for n in m["nat"])]
    trouves = {}

    def resoudre(lg, titres, d_ou):
        for lot in f.paquets(sorted(titres)):
            d = api(f"{lg}.wikipedia.org", action="query", titles="|".join(lot), prop="pageprops", ppprop="wikibase_item", redirects="1").get("query", {})
            for x in d.get("pages", []):
                q = x.get("pageprops", {}).get("wikibase_item")
                if q and (q not in connus or d_ou == "main"):
                    trouves.setdefault(q, f"{d_ou}:{lg}:{x['title']}")

    par = {}
    for l in (inv / "titres-a-chercher.txt").read_text(encoding="utf-8").split("\n"):
        if ":" in l:
            lg, ti = l.split(":", 1)
            par.setdefault(lg, set()).add(ti.strip())
    for lg, ti in par.items():
        resoudre(lg, ti, "main")
    print(len(trouves), "titres trouvés sur", sum(map(len, par.values())), flush=True)
    for lg in f.LANGUES:
        pal = [k.split(":", 1)[1] for k, v in F["palettes"].items() if k.startswith(lg + ":") and v[1] >= 0.25 and v[0] <= 600]
        mod = set(pal)
        info = f.pages(f"{lg}.wikipedia.org", sorted(mod), prop="info")
        titres = set()
        cats = [t for t, x in info.items() if x.get("ns") == 14]
        for x in f.pages(f"{lg}.wikipedia.org", [t for t, x in info.items() if x.get("ns") == 10], prop="links", pllimit="max", plnamespace="0").values():
            titres |= {y["title"] for y in x.get("links", [])}
        for c in cats:
            suite = {}
            while True:
                d = api(f"{lg}.wikipedia.org", action="query", list="categorymembers", cmtitle=c, cmnamespace="0", cmlimit="max", **suite)
                titres |= {y["title"] for y in d.get("query", {}).get("categorymembers", [])}
                suite = d.get("continue")
                if not suite:
                    break
        n = len(trouves)
        resoudre(lg, titres, "palette")
        print(f"{lg} : {len(cats)} catégories, {len(titres)} titres, {len(trouves) - n} fiches nouvelles", flush=True)
    nv = f.fiches(trouves)
    for q, m in nv.items():
        m["via"], m["pays_inv"], m["voiture"] = trouves.get(q, ""), [], bool(set(m["nat"]) & natures)
    for q, m in f.fiches([m["qid"] for m in marques]).items():
        m["via"], m["pays_inv"], m["voiture"], m["petite_marque"] = "marque", [], False, True
        nv.setdefault(q, m)["petite_marque"] = True
    # Pays des petites marques (P17) : relu ici, la fiche de base ne le garde pas.
    for lot in f.paquets(sorted(q for q, m in nv.items() if m.get("petite_marque") or not m["voiture"])):
        for q, e in api("www.wikidata.org", action="wbgetentities", ids="|".join(lot), props="claims").get("entities", {}).items():
            if q in nv:
                nv[q]["p17"] = f.ids(e.get("claims", {}), "P17")
    for lg in ("en", "de", "fr"):
        t = {m["wiki"][lg]: q for q, m in nv.items() if lg in m["wiki"]}
        for ti, x in f.pages(f"{lg}.wikipedia.org", sorted(t), prop="info").items():
            if ti in t:
                nv[t[ti]].setdefault("long", {})[lg] = x.get("length", 0)
    t = {}
    for q, m in nv.items():
        if m["commons"]:
            t.setdefault("Category:" + m["commons"].replace("_", " "), []).append(q)
    for ti, x in f.pages("commons.wikimedia.org", sorted(t), prop="categoryinfo").items():
        for q in t.get(ti, []):
            ci = x.get("categoryinfo", {})
            nv[q]["photos"] = [ci.get("files", 0), ci.get("subcats", 0)]
    noms_nat, noms_org = {}, {}
    for cible, src in ((noms_nat, {n for m in nv.values() for n in m["nat"]}), (noms_org, {o for m in nv.values() for o in m["orgs"]})):
        for lot in f.paquets(sorted(src)):
            for q, e in api("www.wikidata.org", action="wbgetentities", ids="|".join(lot), props="labels|claims").get("entities", {}).items():
                lab = {k: v["value"] for k, v in e.get("labels", {}).items()}
                cible[q] = [lab.get("fr") or lab.get("mul") or lab.get("en") or lab.get("de") or next(iter(lab.values()), q), f.ids(e.get("claims", {}), "P17")]
    # Photos des modèles bien décrits sans photo connue.
    L, _ = tri_europe.trier()
    photos = {}
    for m in L:
        if m["dec"] == "sans photo":
            d = api("commons.wikimedia.org", action="query", list="search", srnamespace="6|14", srlimit="6", srsearch=f'"{m["nom"]}"')
            photos[m["qid"]] = [y["title"] for y in d.get("query", {}).get("search", [])]
    (inv / "filets2-europe.json").write_text(json.dumps({"modeles": sorted(nv.values(), key=lambda m: m["qid"]), "natures": noms_nat,
        "organisations": noms_org, "photos": photos}, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(len(nv), "fiches écrites,", sum(bool(p) for p in photos.values()), "modèles avec une piste de photo")


if __name__ == "__main__":
    main()
