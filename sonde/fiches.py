#!/usr/bin/env python3
"""Sonde fiches (Claude, IA, 30/12/2026) : ne modifie aucune carte. Relève, dans les Wikipédia (en, fr, it, de, es, nl), la fiche
technique de l'encadré et les phrases qui parlent du moteur, de la boîte et de la transmission, pour remplir les cases vides à la main."""
import json, re, time
from pathlib import Path
import requests
R = Path(__file__).resolve().parent.parent
S = requests.Session(); S.headers["User-Agent"] = "Bolidex/1.0 (https://github.com/Isaac-coffe/Bolidex; sonde fiches)"
L = ["en", "fr", "it", "de", "es", "nl"]
def api(lg, **p):
    for i in range(5):
        try:
            r = S.get(f"https://{lg}.wikipedia.org/w/api.php", params={**p, "format": "json", "redirects": 1}, timeout=60)
            if r.status_code == 200: return r.json()
        except (requests.RequestException, ValueError): pass
        time.sleep(3 * (i + 1))
    return {}
def page(d): return next(iter((d.get("query", {}).get("pages") or {}).values()), {})
CLE = re.compile(r"engine|motor|moteur|cylind|zylinder|layout|disposi|position|transmi|gear|boite|boîte|cambio|getriebe|trazione|traction|antrieb|body|carross|karosserie|class|configur|energ|énerg|carbur|fuel|potenza|power|puiss|leistung|weight|poids|vmax|vitesse|velocit|chassis|châssis|telaio|marce|versnell|drive|config", re.I)
M = re.compile(r"gearbox|transmission|-speed|rear-wheel|front-wheel|all-wheel|four-wheel|mid-engine|rear-engine|front-engine|mounted|rapports|vitesses|propulsion|traction|quatre roues|moteur (?:avant|arri|central|en position)|cylindr|cylinder|litre|liter|cambio|marce|trazione|posteriore|cilindri|Getriebe|Gang|Hinterrad|Frontantrieb|Allrad|Zylinder|Mittelmotor|Frontmotor|cambios|tracci|cilindros|versnelling|roadster|saloon|sedan|coup[ée]|torpedo", re.I)
def net(x):
    x = re.sub(r"<ref[^>/]*/>|<ref.*?</ref>|<!--.*?-->", "", x, flags=re.S)
    x = re.sub(r"<br ?/?>", " ; ", x); x = re.sub(r"\[\[(?:[^|\]]*\|)?([^\]]*)\]\]", r"\1", x)
    for _ in range(3): x = re.sub(r"\{\{(?:convert|cvt|unité|unity|nombre|auto \w+)?\|?([^{}]*)\}\}", r"\1", x, flags=re.I)
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>|'''?", "", x)).strip()
def encadre(w):
    i = re.search(r"\{\{\s*(?:infobox|auto|automobile|scheda|ficha|taxobox)[^|}]*", w, re.I)
    if not i: return {}
    p = 0; j = i.start()
    while j < len(w):
        if w.startswith("{{", j): p += 1; j += 2; continue
        if w.startswith("}}", j):
            p -= 1; j += 2
            if not p: break
            continue
        j += 1
    b = re.sub(r"<ref[^>/]*/>|<ref.*?</ref>", "", w[i.start():j], flags=re.S); r = {}
    for m in re.finditer(r"\n\s*\|\s*([^=\n|]{2,40}?)\s*=\s*(.*?)(?=\n\s*\||\n?\}\}$|\Z)", b, re.S):
        v = net(m[2])
        if v and CLE.search(m[1]): r[m[1]] = v[:320]
    return r
cs = {c["id"]: c for c in json.loads((R / "data/cartes.json").read_text(encoding="utf-8"))}
F = R / "sonde/fiches.json"; sortie = {}
for n, i in enumerate((R / "sonde/cibles_fiches.txt").read_text().split()):
    c = cs.get(i)
    if not c: continue
    t = {lg: c.get("wiki_" + lg) for lg in ("fr", "en") if c.get("wiki_" + lg)}
    for v in c["sources"].values():
        m = isinstance(v, str) and re.match(r"https://(\w\w)\.wikipedia\.org/wiki/([^#?]+)", v)
        if m: t.setdefault(m[1], requests.utils.unquote(m[2]).replace("_", " "))
    for lg in list(t):
        for l in page(api(lg, action="query", titles=t[lg], prop="langlinks", lllimit="max")).get("langlinks", []):
            if l["lang"] in L: t.setdefault(l["lang"], l["*"])
    r = {}
    for lg in L:
        if lg not in t: continue
        p = page(api(lg, action="query", titles=t[lg], prop="extracts|revisions", explaintext=1, rvprop="content", rvslots="main"))
        try: w = p["revisions"][0]["slots"]["main"]["*"]
        except (KeyError, IndexError): w = ""
        x = re.split(r"(?<=[.!?])\s+|\n+", p.get("extract") or "")
        r[lg] = {"titre": p.get("title"), "encadre": encadre(w), "phrases": [s.strip()[:300] for s in x if len(s) > 25 and M.search(s)][:25]}
        time.sleep(.1)
    sortie[i] = r; print(n, i, {k: len(v["encadre"]) for k, v in r.items()}, flush=True)
    F.write_text(json.dumps(sortie, ensure_ascii=False, indent=1), encoding="utf-8")
