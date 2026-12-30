#!/usr/bin/env python3
"""Sonde photos 3 (Claude, IA, 30/12/2026) : ne modifie aucune carte. Dernière recherche avant suppression : images sous licence
libre hors de Commons (Flickr, musées…) avec Openverse."""
import json, re, time
from pathlib import Path
import requests
R = Path(__file__).resolve().parent.parent
S = requests.Session(); S.headers["User-Agent"] = "Bolidex/1.0 (https://github.com/Isaac-coffe/Bolidex; sonde photos)"
res = {}
for l in (R / "sonde/openverse.txt").read_text(encoding="utf-8").splitlines():
    i, marque, nom = l.split("\t"); nom = re.sub(r"[«»()/]", " ", nom)
    q = nom if marque.lower() in nom.lower() else f"{marque} {nom}"
    for e in range(4):
        r = S.get("https://api.openverse.org/v1/images/", params={"q": q, "license": "by,by-sa,cc0,pdm", "page_size": 20}, timeout=60)
        if r.status_code == 200: break
        print(r.status_code, r.text[:120]); time.sleep(20 * (e + 1))
    d = r.json() if r.status_code == 200 else {"erreur": r.status_code}
    res[i] = {"q": q, "total": d.get("result_count"), "photos": [{k: x.get(k) for k in ("title", "creator", "license", "license_version", "source", "foreign_landing_url", "url", "width", "height")} | {"tags": [t["name"] for t in x.get("tags") or []][:12]} for x in d.get("results", [])]}
    print(i, q, d.get("result_count"), flush=True); time.sleep(3.2)
    (R / "sonde/photos3.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
