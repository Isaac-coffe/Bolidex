#!/usr/bin/env python3
"""Sonde production (Claude, IA, 31/12/2026, demande d'Isaac) : pour chaque carte sans production, relève dans cinq
Wikipédia la ligne « production » de l'encadré et les phrases qui donnent un nombre d'exemplaires. Ne modifie aucune carte."""
import json, re, time
from pathlib import Path
import requests
R = Path(__file__).resolve().parent
S = requests.Session(); S.headers["User-Agent"] = "Bolidex/1.0 (https://github.com/Isaac-coffe/Bolidex; sonde production)"
LANGUES = ("fr", "en", "it", "de", "es")
MOTS = re.compile(r"exemplaire|unités|produced|were built|was built|were made|units|examples|esemplari|unità|costruit|prodott|Exemplar|Stück|gebaut|"
                  r"hergestellt|gefertigt|unidades|ejemplares|construid|fabricad|construit|produit|fabriqu", re.I)
NOMBRE = re.compile(r"\d|\b(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|single|unique|seul|due|tre|quattro|cinque|sei|sette|otto|dieci|"
                    r"unico|zwei|drei|vier|fünf|sechs|sieben|acht|neun|zehn|zwölf|einzige|dos|tres|cuatro|cinco|seis|deux|trois|quatre|cinq|sept|huit|neuf|dix|douze)\b", re.I)
ENCADRE = re.compile(r"^\s*\|\s*(production|esemplari|producción|unidades|stückzahl|numero_built|number[_ ]built|total[_ ]production|chassis[_ ]numbers?|quantité)\s*=\s*(.+)$", re.I | re.M)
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
cartes = [c for c in json.loads((R.parent / "data/cartes.json").read_text(encoding="utf-8"))
          if not c.get("prod") and not c.get("prodTxt") and c.get("liste") != "secrete"]
FAITES = ("citroen", "renault", "peugeot", "france", "alpine", None, "porsche")
cartes.sort(key=lambda c: c.get("liste") in FAITES)  # d'abord les séries qu'Isaac vérifie en ce moment
out, debut = {}, time.time()
for n, c in enumerate(cartes, 1):
    t = {l: c["wiki_" + l] for l in ("fr", "en") if c.get("wiki_" + l)}
    for v in c["sources"].values():
        m = isinstance(v, str) and re.match(r"https://(\w\w)\.wikipedia\.org/wiki/([^#?]+)", v)
        if m and m[1] in LANGUES: t.setdefault(m[1], requests.utils.unquote(m[2]).replace("_", " "))
    for l in list(t)[:1]:
        for x in page(api(l + ".wikipedia.org", action="query", titles=t[l], prop="langlinks", lllimit="max")).get("langlinks", []):
            if x["lang"] in LANGUES: t.setdefault(x["lang"], x["*"])
    r = {}
    for l, titre in t.items():
        p = page(api(l + ".wikipedia.org", action="query", titles=titre, prop="extracts|revisions", explaintext=1, rvprop="content", rvslots="main"))
        rev = (p.get("revisions") or [{}])[0]; code = (rev.get("slots", {}).get("main", {}) or {}).get("*") or rev.get("*") or ""
        phrases = [s.strip()[:260] for s in re.split(r"(?<=[.!?])\s+|\n+", p.get("extract") or "") if MOTS.search(s) and NOMBRE.search(s)]
        r[l] = {"titre": p.get("title"), "encadre": [m[1].strip() + " = " + m[2].strip()[:160] for m in ENCADRE.finditer(code)][:6], "phrases": phrases[:8]}
        time.sleep(.2)
    out[c["id"]] = r
    reste = (time.time() - debut) / n * (len(cartes) - n)
    print(f"{n}/{len(cartes)} ({100 * n // len(cartes)} %) · {c['id']} · " + ("terminé" if n == len(cartes) else f"fin dans environ {max(1, round(reste / 60))} min"), flush=True)
    if n % 20 == 0 or n == len(cartes): (R / "production.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
