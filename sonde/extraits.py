#!/usr/bin/env python3
"""Sonde extraits, étape 2 (Claude, IA, 31/12/2026) : ne modifie aucune carte. Début des articles Wikipédia des cartes au texte trop court, pour les réécrire à la main."""
import json, re, time
from pathlib import Path
import requests
R = Path(__file__).resolve().parent
S = requests.Session(); S.headers["User-Agent"] = "Bolidex/1.0 (https://github.com/Isaac-coffe/Bolidex; sonde extraits)"
def api(h, **p):
    for i in range(6):
        try:
            r = S.get(f"https://{h}/w/api.php", params={**p, "format": "json", "redirects": 1}, timeout=60)
            if r.status_code == 200: return r.json()
            time.sleep(int(r.headers.get("retry-after", 0) or 0))
        except (requests.RequestException, ValueError): pass
        time.sleep(3 * (i + 1))
    return {}
def page(d): return next(iter((d.get("query", {}).get("pages") or {}).values()), {})
cs = {c["id"]: c for c in json.loads((R.parent / "data/cartes.json").read_text(encoding="utf-8"))}
out = {}
for i in (R / "cibles.txt").read_text().split():
    c = cs.get(i)
    if not c: continue
    t = {l: c["wiki_" + l] for l in ("fr", "en") if c.get("wiki_" + l)}
    for v in c["sources"].values():
        m = isinstance(v, str) and re.match(r"https://(\w\w)\.wikipedia\.org/wiki/([^#?]+)", v)
        if m: t.setdefault(m[1], requests.utils.unquote(m[2]).replace("_", " "))
    if len(t) < 4:
        for l in list(t)[:1]:
            for x in page(api(l + ".wikipedia.org", action="query", titles=t[l], prop="langlinks", lllimit="max")).get("langlinks", []):
                if x["lang"] in ("en", "fr", "it", "de"): t.setdefault(x["lang"], x["*"])
    r = {}
    for l in ("en", "fr", "it", "de"):
        if l in t:
            p = page(api(l + ".wikipedia.org", action="query", titles=t[l], prop="extracts", explaintext=1)); r[l] = {"titre": p.get("title"), "texte": (p.get("extract") or "")[:4000]}
            time.sleep(.4)
    out[i] = r; print(i, list(r), flush=True)
    (R / "extraits.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
