#!/usr/bin/env python3
"""Sonde textes (Claude, IA, 30/12/2026) : ne modifie aucune carte. Pour chaque carte dont le texte contient une affirmation
marquante, relève dans les Wikipédia (en, fr, it, de, es, nl) les phrases à superlatif, pour recouper à la main."""
import json, re, time, sys
from pathlib import Path
import requests
R = Path(__file__).resolve().parent.parent
S = requests.Session(); S.headers["User-Agent"] = "Bolidex/1.0 (https://github.com/Isaac-coffe/Bolidex; sonde textes)"
L = ["en", "fr", "it", "de", "es", "nl"]
def api(lg, **p):
    for i in range(5):
        try:
            r = S.get(f"https://{lg}.wikipedia.org/w/api.php", params={**p, "format": "json", "redirects": 1}, timeout=60)
            if r.status_code == 200: return r.json()
        except (requests.RequestException, ValueError): pass
        time.sleep(3 * (i + 1))
    return {}
M = re.compile(r"\bfirst\b|\bonly\b|\bnever\b|\brecord|fastest|most \w+|\bworld|premi[eè]re?s?\b|jamais|\bseule?\b|plus (?:rapide|puissant|cher|vendu)|\bmonde\b|\bprim[aoie]\b|\bmai\b|\bunic[ao]\b|\bmondo\b|più (?:veloce|potente|costos|vendut)|\berste[rns]?\b|\bnie\b|schnellste|\bWelt|stärkste|teuerste|\bprimer[ao]?\b|nunca|más (?:rápid|potente|car|vendid)|\bmundo\b|\beerste\b|snelste|\bnooit\b", re.I)
cs = {c["id"]: c for c in json.loads((R / "data/cartes.json").read_text(encoding="utf-8"))}
F = R / "sonde/textes.json"; sortie = {}
for n, i in enumerate((R / "sonde/cibles_textes.txt").read_text().split()):
    c = cs.get(i)
    if not c: continue
    t = {lg: c.get("wiki_" + lg) for lg in ("fr", "en") if c.get("wiki_" + lg)}
    for v in c["sources"].values():
        m = isinstance(v, str) and re.match(r"https://(\w\w)\.wikipedia\.org/wiki/([^#?]+)", v)
        if m: t.setdefault(m[1], requests.utils.unquote(m[2]).replace("_", " "))
    for lg in list(t):
        d = api(lg, action="query", titles=t[lg], prop="langlinks", lllimit="max")
        for p in (d.get("query", {}).get("pages") or {}).values():
            for l in p.get("langlinks", []):
                if l["lang"] in L: t.setdefault(l["lang"], l["*"])
    r = {}
    for lg in L:
        if lg not in t: continue
        d = api(lg, action="query", titles=t[lg], prop="extracts", explaintext=1)
        for p in (d.get("query", {}).get("pages") or {}).values():
            x = re.split(r"(?<=[.!?])\s+|\n+", p.get("extract") or "")
            r[lg] = {"titre": p.get("title"), "phrases": [s.strip()[:330] for s in x if 25 < len(s) and M.search(s)][:45]}
        time.sleep(.15)
    sortie[i] = r; print(n, i, list(r), flush=True)
    F.write_text(json.dumps(sortie, ensure_ascii=False, indent=1), encoding="utf-8")
