#!/usr/bin/env python3
"""Sonde photos (Claude, IA, 30/12/2026) : ne modifie aucune carte. Cartes sans photo de toutes les listes :
1. sans aucune proposition : parcourt les catégories Commons (P373, recherche de catégories) et plusieurs recherches ;
2. avec propositions : relève la description et les catégories de chaque photo, pour écarter les mauvaises voitures."""
import json, re, time
from pathlib import Path
import requests
R = Path(__file__).resolve().parent.parent
S = requests.Session(); S.headers["User-Agent"] = "Bolidex/1.0 (https://github.com/Isaac-coffe/Bolidex; sonde photos)"
C = "https://commons.wikimedia.org/w/api.php"
def api(u, **p):
    for i in range(5):
        try:
            r = S.get(u, params={**p, "format": "json"}, timeout=60)
            if r.status_code == 200: return r.json()
        except (requests.RequestException, ValueError): pass
        time.sleep(4 * (i + 1))
    return {}
def infos(noms):
    res = {}
    for i in range(0, len(noms), 40):
        d = api(C, action="query", titles="|".join("File:" + n for n in noms[i:i+40]), prop="imageinfo|categories", cllimit="max",
                clshow="!hidden", iiprop="url|extmetadata|size", iiurlwidth=960)
        for p in (d.get("query", {}).get("pages") or {}).values():
            ii = (p.get("imageinfo") or [{}])[0]; m = ii.get("extmetadata") or {}
            t = lambda k: re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", str((m.get(k) or {}).get("value", ""))))
            res[p.get("title", "").split(":", 1)[-1]] = {"desc": t("ImageDescription")[:220], "date": t("DateTimeOriginal")[:20], "licence": t("LicenseShortName"),
                "auteur": t("Artist")[:80], "l": ii.get("width"), "h": ii.get("height"), "mini": ii.get("thumburl"),
                "cats": [c["title"].split(":", 1)[-1] for c in p.get("categories", [])][:12]}
    return res
def fichiers(cat, prof=1):
    d = api(C, action="query", list="categorymembers", cmtitle="Category:" + cat, cmlimit=100, cmtype="file|subcat")
    f, sous = [], []
    for m in d.get("query", {}).get("categorymembers", []):
        (sous if m["ns"] == 14 else f).append(m["title"].split(":", 1)[-1])
    if prof:
        for s in sous[:8]: f += fichiers(s, prof - 1)
    return f
cards = json.loads((R / "data/cartes.json").read_text(encoding="utf-8")); sortie = {"sans": {}, "avec": {}}
CIBLES = set((R / "sonde/cibles.txt").read_text().split())
for c in cards:
    l = c.get("liste") or "porsche"
    if c["id"] not in CIBLES: continue
    f = R / "data/candidats" / f"{l}.json"; props = (json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}).get(c["id"]) or []
    if False:
        sortie["avec"][c["id"]] = infos([p["fichier"] for p in props]); continue
    cats, trouve = [], {}
    q = c.get("wikidata")
    if q:
        e = (api("https://www.wikidata.org/w/api.php", action="wbgetentities", ids=q, props="claims|sitelinks").get("entities") or {}).get(q) or {}
        for s in (e.get("claims") or {}).get("P373", []):
            v = s.get("mainsnak", {}).get("datavalue", {}).get("value"); v and cats.append(v)
        x = (e.get("sitelinks") or {}).get("commonswiki", {}).get("title", "")
        if x.startswith("Category:"): cats.append(x[9:])
    nom = c["nom"] if c["marque"].lower() in c["nom"].lower() else f"{c['marque']} {c['nom']}"
    for t in {nom, nom.replace("Type ", ""), re.sub(r"\b[Tt]ype\b", "Typ", nom)}:
        d = api(C, action="query", list="search", srnamespace=14, srsearch=t, srlimit=6)
        cats += [r["title"].split(":", 1)[-1] for r in d.get("query", {}).get("search", [])]
    cats = list(dict.fromkeys(cats))
    vus = {}
    for k in cats[:10]:
        for n in fichiers(k)[:60]: vus.setdefault(n, "cat:" + k)
    for t in (f'"{nom}"', nom, f"{nom} {c.get('debut') or ''}"):
        d = api(C, action="query", list="search", srnamespace=6, srsearch=t, srlimit=20)
        for r in d.get("query", {}).get("search", []): vus.setdefault(r["title"].split(":", 1)[-1], "rech:" + t)
    noms = [n for n in vus if re.search(r"\.(jpe?g|png|webp|tiff?)$", n, re.I)][:150]
    i = infos(noms)
    sortie["sans"][c["id"]] = {"nom": nom, "debut": c.get("debut"), "cats": cats, "photos": {n: {**i.get(n, {}), "via": vus[n]} for n in noms}}
    print(c["id"], len(cats), len(noms), flush=True)
(R / "sonde/photos2.json").write_text(json.dumps(sortie, ensure_ascii=False, indent=0), encoding="utf-8")
