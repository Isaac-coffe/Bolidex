"""Série commune « Europe » (Claude, IA, 31/12/2026, décision d'Isaac du 30/12/2026) : les listes de pays de 5 cartes ou
moins y sont réunies. Chaque carte garde son vrai pays et son identifiant. Relancer le script ne change rien de plus."""
import collections
import csv
import json

from creer_cartes_europe import SLUG_PAYS
from tri_europe import RACINE

chemin = RACINE / "data" / "cartes.json"
cartes = json.loads(chemin.read_text(encoding="utf-8"))
n = collections.Counter(c.get("liste") for c in cartes)
petites = sorted(l for l in SLUG_PAYS.values() if 0 < n[l] <= 5)
for c in cartes:
    if c.get("liste") in petites:
        c["liste"] = "europe"
chemin.write_text(json.dumps(cartes, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
for dossier in ("textes", "candidats", "categories"):  # un objet par carte : on réunit
    cible, tout = RACINE / "data" / dossier / "europe.json", {}
    if cible.exists():
        tout = json.loads(cible.read_text(encoding="utf-8"))
    for l in petites:
        f = RACINE / "data" / dossier / f"{l}.json"
        if f.exists():
            tout.update(json.loads(f.read_text(encoding="utf-8")))
            f.unlink()
    if tout:
        cible.write_text(json.dumps(tout, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
cible, lignes = RACINE / "data" / "sources" / "europe.csv", []
for f in [cible] + [RACINE / "data" / "sources" / f"{l}.csv" for l in petites]:
    if f.exists():
        with f.open(encoding="utf-8", newline="") as s:
            lignes += list(csv.DictReader(s))
        if f != cible:
            f.unlink()
if lignes:
    with cible.open("w", encoding="utf-8", newline="") as s:
        w = csv.DictWriter(s, fieldnames=list(lignes[0]))
        w.writeheader()
        w.writerows(lignes)
print("Réunies dans « europe » :", {l: n[l] for l in petites}, "→", len(lignes), "cartes")
