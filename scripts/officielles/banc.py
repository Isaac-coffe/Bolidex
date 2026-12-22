#!/usr/bin/env python3
"""Banc d'essai du robot « Bases officielles » (Claude, IA, décembre 2026). Ne modifie aucune carte.

1. Cartes de référence (data/officielles/banc.json, valeurs relevées à la main chez le constructeur) :
   pour chaque base, la puissance maximale, la puissance de base et le poids trouvés sont comparés à la
   référence. Juste = moins de 5 % d'écart pour la puissance, 10 % pour le poids ; faux = plus ;
   raté = la base ne trouve pas la carte.
2. Listes entières, en mode rapport seulement : combien de cartes chaque base trouve, et ce que le robot
   aurait fait (remplir, confirmer, signaler un écart, laisser vide).
Résultat : data/officielles/rapport-banc.md (et affiché dans le journal du robot).

Usage : python scripts/officielles/banc.py [liste ...]
"""
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from officielles.commun import RACINE  # noqa: E402
from officielles.robot import traiter  # noqa: E402

BANC = RACINE / "data" / "officielles" / "banc.json"
SORTIE = RACINE / "data" / "officielles" / "rapport-banc.md"
LISTES = ["porsche", "alpine", "ferrari", "renault"]


def note(trouve, ref, tol, sens=0):
    """sens = +1 pour un maximum, -1 pour un minimum : une base qui couvre moins d'années ou de pays donne un
    maximum plus bas (ou un minimum plus haut) que la référence ; c'est « partiel », pas « faux »."""
    if ref is None:
        return None
    if trouve is None:
        return "raté"
    if abs(trouve - ref) / ref <= tol:
        return "juste"
    if sens and (ref - trouve) * sens > 0:
        return "partiel"
    return "faux"


def main(listes):
    banc = json.loads(BANC.read_text(encoding="utf-8"))["cartes"]
    refs = {b["id"]: b for b in banc}
    cartes, res, journal = traiter("banc", rapport_seul=True, cartes_imposees=set(refs))
    nom = {c["id"]: f"{c['marque']} {c['nom']}" for c in cartes}
    L = ["# Banc d'essai : robot « Bases officielles »", "", "## Bases", "",
         *[f"- **{b}** : {t}" for b, t in journal.items()], "",
         "## 1. Cartes de référence", "",
         "Juste = moins de 5 % d'écart (puissance) ou 10 % (poids) avec la valeur du constructeur.", "",
         "| Carte | Base | Puissance max (réf.) | Puissance de base (réf.) | Poids (réf.) |", "| --- | --- | --- | --- | --- |"]
    score = defaultdict(Counter)
    for i, b in refs.items():
        r = res.get(i, {"bases": {}})
        pref = b.get("puissance") or [None, None]
        kref = b.get("poids") or [None, None]
        for src in sorted({*r["bases"]} | {s for s in journal if "lignes" in journal[s]}):
            d = r["bases"].get(src, {})
            p, k = d.get("puissance"), d.get("poids")
            n_max = note(p[1] if p else None, pref[1], 0.05, +1)
            n_min = note(p[0] if p else None, pref[0], 0.05, -1)
            n_kg = note(k[0] if k else None, kref[0], 0.10) if src in {"ademe", "ademe_archives", "eee", "rdw"} else None
            for n in (n_max, n_min, n_kg):
                if n:
                    score[src][n] += 1
            cell = lambda v, rf, n: "–" if n is None else f"{v if v is not None else '∅'} ({rf}) " + \
                {"juste": "✅", "faux": "❌", "partiel": "◐", "raté": "·"}[n]
            L.append(f"| {nom.get(i, i)} | {src} | {cell(p[1] if p else None, pref[1], n_max)} | "
                     f"{cell(p[0] if p else None, pref[0], n_min)} | {cell(k[0] if k else None, kref[0], n_kg)} |")
    L += ["", "### Score par base", "", "Partiel = plage plus courte que la référence (base qui couvre moins d'années ou de pays).", "",
          "| Base | Juste | Partiel | Faux | Raté |", "| --- | --- | --- | --- | --- |",
          *[f"| {s} | {c['juste']} | {c['partiel']} | {c['faux']} | {c['raté']} |" for s, c in sorted(score.items())], "",
          "### Décision du robot sur ces cartes", "", "| Carte | Puissance | Poids |", "| --- | --- | --- |"]
    for i in refs:
        d = res.get(i, {}).get("decisions", {})
        f = lambda x: (x or {}).get("verdict", "–") + (f" → {x['valeur']}" if x and x.get("valeur") else "") + \
            (f" (écarts {x['ecarts_pct']} %)" if x and x.get("ecarts_pct") else "")
        L.append(f"| {nom.get(i, i)} | {f(d.get('puissance'))} | {f(d.get('poids'))} |")
    L += ["", "## 2. Listes entières (rapport seulement)", ""]
    SORTIE.write_text("\n".join(L), encoding="utf-8")
    print("\n".join(L))
    for liste in listes:
        cartes, res, journal = traiter(liste, rapport_seul=True)
        trouve = Counter(s for r in res.values() for s in r["bases"])
        verdicts = {ch: Counter(r["decisions"][ch]["verdict"] for r in res.values()) for ch in ("puissance", "poids")}
        L += [f"### {liste} ({len(cartes)} cartes)", "",
              "Cartes trouvées par base : " + ", ".join(f"{s} {n}" for s, n in trouve.most_common()) + ".", "",
              *[f"- {ch} : " + ", ".join(f"{v} {n}" for v, n in vs.most_common()) for ch, vs in verdicts.items()], "",
              "Écarts signalés (carte → bases) :", ""]
        for i, r in res.items():
            for ch in ("puissance", "poids"):
                d = r["decisions"][ch]
                if d["verdict"] in ("divergence", "desaccord"):  # les écarts « à vérifier » sont comptés, pas listés
                    nm = next(f"{c['marque']} {c['nom']}" for c in cartes if c["id"] == i)
                    vals = " ; ".join(f"{s} {p[0]}–{p[1]}" for s, p in d.get("valeurs", {}).items())
                    L.append(f"- {nm}, {ch} : carte {d['actuel']} / {vals}")
        L.append("")
        SORTIE.write_text("\n".join(L), encoding="utf-8")  # rapport partiel gardé si le passage est coupé
    texte = "\n".join(L)
    SORTIE.write_text(texte, encoding="utf-8")
    print(texte)


if __name__ == "__main__":
    main(sys.argv[1:] or LISTES)
