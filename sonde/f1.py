#!/usr/bin/env python3
"""Sonde F1 (Claude, IA, 30/12/2026) : ne modifie aucune carte. Relève dans Wikipédia (en, fr, it, de) les courses, victoires et titres de chaque monoplace."""
import json, re, time
from pathlib import Path
import requests
R = Path(__file__).resolve().parent
S = requests.Session(); S.headers["User-Agent"] = "Bolidex/1.0 (https://github.com/Isaac-coffe/Bolidex; sonde F1)"
def api(h, **p):
    for i in range(5):
        try:
            r = S.get(f"https://{h}/w/api.php", params={**p, "format": "json", "redirects": 1}, timeout=60)
            if r.status_code == 200: return r.json()
        except (requests.RequestException, ValueError): pass
        time.sleep(3 * (i + 1))
    return {}
def page(d): return next(iter((d.get("query", {}).get("pages") or {}).values()), {})
K = re.compile(r"wins|races|podium|poles|champ|victoires|titres|courses|palmar|engages|first_win|debut|team_name|vittorie|gare|siege|rennen|predecess|successor", re.I)
P = re.compile(r"\bwon\b|\bwins?\b|victor|champion|\bfirst\b|premi[eè]re?|remport|gagn|vittori|vinse|vinto|Sieg|gewann|innov|only|histor|never|jamais", re.I)
out = {}
for i, c in json.loads((R / "f1_cibles.json").read_text(encoding="utf-8")).items():
    t = {l: c[l] for l in ("en", "fr") if c.get(l)}
    if c.get("qid"):
        d = S.get(f"https://www.wikidata.org/w/api.php", params={"action": "wbgetentities", "ids": c["qid"], "props": "sitelinks", "format": "json"}, timeout=60).json()
        for l in ("en", "fr", "it", "de"):
            s = (d.get("entities", {}).get(c["qid"], {}).get("sitelinks") or {}).get(l + "wiki")
            if s: t[l] = s["title"]
    for l in list(t):
        for x in page(api(l + ".wikipedia.org", action="query", titles=t[l], prop="langlinks", lllimit="max")).get("langlinks", []):
            if x["lang"] in ("en", "fr", "it", "de"): t.setdefault(x["lang"], x["*"])
    r = {}
    for l in ("en", "fr", "it", "de"):
        if l not in t: continue
        p = page(api(l + ".wikipedia.org", action="query", titles=t[l], prop="extracts|revisions|langlinks", lllimit="max", explaintext=1, rvprop="content", rvslots="main"))
        if "missing" in p: continue
        try: w = p["revisions"][0]["slots"]["main"]["*"]
        except (KeyError, IndexError): w = ""
        e = {}
        for m in re.finditer(r"\n\s*\|\s*([^=\n|]{2,40}?)\s*=\s*([^\n]*)", w[:9000]):
            if K.search(m[1]) and m[2].strip(): e[m[1]] = m[2].strip()[:160]
        x = re.split(r"(?<=[.!?])\s+|\n+", p.get("extract") or "")
        r[l] = {"titre": p.get("title"), "taille": len(p.get("extract") or ""), "langues": len(p.get("langlinks", [])) + 1, "encadre": e, "phrases": [s.strip()[:260] for s in x if len(s) > 25 and P.search(s)][:14]}
    out[i] = r; print(i, {l: v["encadre"].get("Wins", v["encadre"].get("wins")) for l, v in r.items()}, flush=True)
    (R / "f1.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
