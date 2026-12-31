#!/usr/bin/env python3
"""Sonde vues, étape 3 (Claude, IA, 31/12/2026) : ne modifie aucune carte. Assemble les photos proposées en planches, pour que Claude les regarde une par une."""
import io, json, re, time
from pathlib import Path
import requests
from PIL import Image, ImageDraw
R = Path(__file__).resolve().parent
S = requests.Session(); S.headers["User-Agent"] = "Bolidex/1.0 (https://github.com/Isaac-coffe/Bolidex; sonde vues)"
def get(u, **p):
    for i in range(5):
        try:
            r = S.get(u, params=p or None, timeout=60)
            if r.status_code == 200: return r
        except requests.RequestException: pass
        time.sleep(3 * (i + 1))
D = json.loads((R / "vues.json").read_text(encoding="utf-8")); index = {}
LIB = re.compile(r"^(cc[ -]by|cc0|public domain|pd|attribution|gfdl|fal)", re.I)
lignes = []
for num, (i, c) in enumerate(D.items(), 1):
    vus = {x[0] for x in c["cand"]}; l = [[f, u, lic, None] for f, u, lic in c["cand"]][: 6 if c["rech"] else 10]
    for q in c["rech"]:
        r = get("https://commons.wikimedia.org/w/api.php", action="query", generator="search", gsrnamespace=6, gsrlimit=12, gsrsearch=q, prop="imageinfo", iiprop="url|size|extmetadata", iiurlwidth=960, format="json")
        for p in sorted(((r.json() if r else {}).get("query", {}).get("pages") or {}).values(), key=lambda p: p.get("index", 99)):
            f = p["title"].split(":", 1)[-1]; ii = (p.get("imageinfo") or [{}])[0]; m = ii.get("extmetadata") or {}
            t = lambda k: re.sub(r"<[^>]+>", "", str((m.get(k) or {}).get("value", ""))).strip()
            if f in vus or not re.search(r"\.(jpe?g|png)$", f, re.I) or not LIB.match(t("LicenseShortName")): continue
            vus.add(f); l.append([f, ii.get("thumburl"), t("LicenseShortName"), {"largeur": ii.get("width"), "hauteur": ii.get("height"), "auteur": t("Artist")[:90]}])
    l = l[:20]; index[i] = l; print(f"{num}/{len(D)} ({100 * num // len(D)} %) · {i} : {len(l)} photo(s)", flush=True)
    for a in range(0, len(l), 10): lignes.append((i, c["nom"], a, l[a:a + 10]))
n = 0
for a in range(0, len(lignes), 8):
    s = Image.new("RGB", (1600, 8 * 175), "white"); d = ImageDraw.Draw(s)
    for y, (i, nom, z, l) in enumerate(lignes[a:a + 8]):
        d.text((4, y * 175 + 2), f"{i} - {nom}", fill="red", font_size=15)
        for x, (f, u, *_ ) in enumerate(l):
            r = get(u.split("?")[0].replace("/960px-", "/330px-")) or get(u); time.sleep(.15)
            try: im = Image.open(io.BytesIO(r.content)).convert("RGB"); im.thumbnail((156, 135)); s.paste(im, (x * 160 + 2, y * 175 + 36))
            except Exception: pass
            d.text((x * 160 + 4, y * 175 + 20), f"{z + x + 1}", fill="black", font_size=13)
    s.save(R / f"vue{n}.jpg", quality=82); n += 1; print(n, flush=True)
(R / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=1), encoding="utf-8")
