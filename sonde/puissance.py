#!/usr/bin/env python3
"""Sonde puissance (Claude, IA, 01/01/2027, demande d'Isaac : « presque aucune carte sans puissance »). Pour chaque carte
sans puissance, relève dans cinq Wikipédia les lignes de l'encadré, des tableaux et du texte qui donnent des chevaux ou des
kilowatts. Ne modifie aucune carte."""
import json, re, time
from pathlib import Path
import requests
R = Path(__file__).resolve().parent
S = requests.Session(); S.headers["User-Agent"] = "Bolidex/1.0 (https://github.com/Isaac-coffe/Bolidex; sonde puissance)"
LANGUES = ("fr", "en", "it", "de", "es")
U = r"(?:ch|chevaux|CV|cv|hp|bhp|PS|kW|cavalli|caballos|horsepower)"
VAL = re.compile(rf"\d[\d.,]*\s*(?:&nbsp;|\u00a0|\u202f)?\s*(?:[-–/à]\s*\d[\d.,]*\s*)?{U}\b|\{{\{{\s*(?:convert|cvt|conv|unité|nb|Unidad)\s*\|[^}}]*\|\s*{U}\b[^}}]*\}}\}}", re.I)
AUTRE = re.compile(r"\d[\d.,]*\s*(?:km/h|kg)\b", re.I)
PIEUVRE = re.compile(r"^\s*\|\s*[\w \-éèàùç]*(?:vitesse|speed|velocit|höchstgeschw|poids|weight|peso|massa|leergewicht)[\w \-éèàùç]*=\s*(.+)$", re.I | re.M)
CHAMP = re.compile(r"^\s*\|\s*[\w \-éèàùçñáíóúüöä]*(?:puissance|power|potenza|potencia|leistung|moteur|engine|motor[ie]?)[\w \-éèàùçñáíóúüöä]*=\s*(.+)$", re.I | re.M)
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
def net(t):
    t = re.sub(r"<ref[^>]*/>|<ref.*?</ref>|<!--.*?-->", "", t, flags=re.S); t = re.sub(r"\[\[(?:[^|\]]*\|)?([^\]]*)\]\]", r"\1", t)
    return re.sub(r"\s+", " ", re.sub(r"'''?|<br */?>", " ", t)).strip()
cartes = [c for c in json.loads((R.parent / "data/cartes.json").read_text(encoding="utf-8")) if not (c.get("puissance") and c.get("vmax") and c.get("poids")) and c.get("liste") != "secrete"]
ETAPE = ("citroen", "renault", "peugeot", "france", "alpine", None, "porsche")
cartes.sort(key=lambda c: (bool(c.get("puissance")), c.get("liste") in ETAPE))  # d'abord celles sans puissance
out, lus, debut = {}, {}, time.time()
def lire(l, titre):
    if (l, titre) in lus: return lus[l, titre]
    p = page(api(l + ".wikipedia.org", action="query", titles=titre, prop="extracts|revisions", explaintext=1, rvprop="content", rvslots="main"))
    rev = (p.get("revisions") or [{}])[0]; code = (rev.get("slots", {}).get("main", {}) or {}).get("*") or rev.get("*") or ""
    texte = p.get("extract") or ""
    r = {"titre": p.get("title"), "encadre": [net(m[1])[:200] for m in CHAMP.finditer(code) if re.search(r"\d", m[1])][:8],
         "phrases": [s.strip()[:280] for s in re.split(r"(?<=[.!?])\s+|\n+", texte) if VAL.search(s)][:14],
         "autres": [net(m[0])[:160] for m in PIEUVRE.finditer(code) if re.search(r"\d", m[1])][:6] + [s.strip()[:220] for s in re.split(r"(?<=[.!?])\s+|\n+", texte) if AUTRE.search(s)][:8],
         "tableaux": [net(s)[:260] for s in re.split(r"\n\|-", code) if s.lstrip().startswith(("|", "!")) or "\n|" in s[:200] if VAL.search(s)][:12]}
    lus[l, titre] = r; time.sleep(.2); return r
for n, c in enumerate(cartes, 1):
    t = {l: c["wiki_" + l] for l in ("fr", "en") if c.get("wiki_" + l)}
    for v in c["sources"].values():
        m = isinstance(v, str) and re.match(r"https://(\w\w)\.wikipedia\.org/wiki/([^#?]+)", v)
        if m and m[1] in LANGUES: t.setdefault(m[1], requests.utils.unquote(m[2]).replace("_", " "))
    for l in list(t)[:1]:
        for x in page(api(l + ".wikipedia.org", action="query", titles=t[l], prop="langlinks", lllimit="max")).get("langlinks", []):
            if x["lang"] in LANGUES: t.setdefault(x["lang"], x["*"])
    out[c["id"]] = {l: lire(l, x) for l, x in t.items()}
    reste = (time.time() - debut) / n * (len(cartes) - n)
    print(f"{n}/{len(cartes)} ({100 * n // len(cartes)} %) · {c['id']} · " + ("terminé" if n == len(cartes) else f"fin dans environ {max(1, round(reste / 60))} min"), flush=True)
    if n % 20 == 0 or n == len(cartes): (R / "puissance.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
# relance
