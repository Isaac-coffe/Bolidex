#!/usr/bin/env python3
"""Robot « Bases officielles » : complète et vérifie les cartes avec les bases officielles ouvertes du
monde entier (Claude, IA, décembre 2026, à la demande d'Isaac).

Les bases utilisées et leurs règles sont dans data/officielles/catalogue.json : une fiche par base (pays,
organisme, années couvertes, ce qu'elle donne, licence, adresse). Chaque base a son traducteur dans
scripts/officielles/sources/. Ajouter une base = écrire son traducteur et sa fiche ; rien d'autre à changer.

Pour chaque carte de route (pas de course ni de concept) :
1. chaque base rend les lignes de la marque ; correspondance.py garde celles de la carte ;
2. pour la puissance (ch) et le poids (kg), chaque base donne une plage [min, max] ;
3. les bases sont comparées entre elles : elles « s'accordent » si leurs maximums sont à moins de 10 % ;
4. CASE VIDE : remplie seulement si au moins un CATALOGUE officiel (homologation, pas un registre
   d'immatriculations) donne la valeur et qu'aucune base ne la contredit ; la plage du catalogue le plus
   fiable est reprise, avec son adresse comme source ;
5. CASE REMPLIE : jamais remplacée. Un écart de plus de 10 % avec les bases est signalé dans le rapport,
   Claude le tranche ensuite à la main ;
6. une carte vérifiée ou publiée n'est jamais modifiée : elle apparaît seulement dans le rapport.
Le détail (lignes reconnues, nombre d'immatriculations par pays) va dans data/officielles/<liste>.json et
le résumé dans data/rapport-officielles.md. Une base en panne n'arrête pas les autres : elle est notée.

Usage : python scripts/officielles/robot.py <liste> [id1,id2,...] [--rapport-seul]
"""
import importlib
import inspect
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from officielles.commun import RACINE, BaseIndisponible, norm  # noqa: E402
from officielles.correspondance import correspond, preparer  # noqa: E402

CARTES = RACINE / "data" / "cartes.json"
CATALOGUE = RACINE / "data" / "officielles" / "catalogue.json"
DOSSIER = RACINE / "data" / "officielles"
RAPPORT = RACINE / "data" / "rapport-officielles.md"
ECART = 0.10
EXCLUS = {"Course", "Concept"}
CHAMPS = {"puissance": "ch", "poids": "kg"}


def catalogue():
    return json.loads(CATALOGUE.read_text(encoding="utf-8"))["bases"]


def charger_lignes(bases, marques, cartes, journal):
    """Toutes les lignes de toutes les bases actives ; une base en panne est notée et sautée."""
    lignes = []
    for b in bases:
        if not b.get("actif"):
            continue
        try:
            mod = importlib.import_module(f"officielles.sources.{b['id']}")
            args = (marques, cartes) if len(inspect.signature(mod.lignes).parameters) == 2 else (marques,)
            l = mod.lignes(*args)
            journal[b["id"]] = f"{len(l)} lignes"
            lignes += l
        except BaseIndisponible as e:
            journal[b["id"]] = f"indisponible : {e}"
        except Exception as e:  # un traducteur cassé ne doit pas bloquer les autres : on le note
            journal[b["id"]] = f"ERREUR {type(e).__name__} : {e}"
        print(f"  {b['id']} : {journal[b['id']]}")
    return lignes


def plage(valeurs):
    """[(valeur, nombre)] → [min, max]. Pour un registre (nombres > 1), les 2 % extrêmes de chaque côté
    sont écartés : erreurs de saisie, voitures modifiées."""
    valeurs = sorted((v, n) for v, n in valeurs if v)
    if not valeurs:
        return None
    total = sum(n for _, n in valeurs)
    if total >= 30:
        bas, haut, cumul = None, None, 0
        for v, n in valeurs:
            cumul += n
            if bas is None and cumul / total > 0.02:
                bas = v
            if cumul / total >= 0.98 and haut is None:
                haut = v
        return [round(bas), round(haut)]
    return [round(valeurs[0][0]), round(valeurs[-1][0])]


def ecart(a, b):
    return abs(a - b) / max(a, b) if a and b else 0


def analyser(c, lignes, bases):
    """Plages de chaque base pour cette carte, et décision pour chaque champ."""
    rang = {b["id"]: i for i, b in enumerate(bases)}
    genre = {b["id"]: b["genre"] for b in bases}
    trouvees = [l for l in lignes if correspond(c, l)]
    par_base = {}
    for l in trouvees:
        par_base.setdefault(l["source"], []).append(l)
    res = {"bases": {}, "decisions": {}}
    for src, ls in sorted(par_base.items(), key=lambda x: rang.get(x[0], 99)):
        d = {"lignes": len(ls), "noms": sorted({norm(l["texte"])[:60] for l in ls})[:12],
             "annees": [min((l["annee"] for l in ls if l["annee"]), default=None),
                        max((l["annee"] for l in ls if l["annee"]), default=None)],
             "url": ls[0]["url"]}
        for champ, cle in CHAMPS.items():
            p = plage([(l[cle], l["n"]) for l in ls if l[cle]])
            if p:
                d[champ] = p
        if genre.get(src) == "registre" or src == "eee":
            d["vehicules"] = sum(l["n"] for l in ls if l["kg"] or src != "rdw")
        res["bases"][src] = d
    for champ in CHAMPS:
        avec = [(s, d[champ]) for s, d in res["bases"].items() if champ in d]
        actuel = c.get(champ) if isinstance(c.get(champ), list) and c.get(champ) else None
        dec = {"actuel": actuel}
        if not avec:
            dec["verdict"] = "introuvable"
        else:
            ref_src, ref = next(((s, p) for s, p in avec if genre.get(s) == "catalogue"), (None, None))
            contre = [s for s, p in avec if ref and ecart(p[1], ref[1]) > ECART]
            dec.update({"valeurs": dict(avec), "reference": ref_src, "contre": contre})
            if actuel:
                ecarts = {s: round(100 * ecart(max(actuel), p[1])) for s, p in avec}
                dec["verdict"] = "divergence" if any(e > 100 * ECART for e in ecarts.values()) else "confirme"
                dec["ecarts_pct"] = ecarts
            elif not ref:
                dec["verdict"] = "registre seul"
            elif contre:
                dec["verdict"] = "desaccord"
            else:
                dec["verdict"] = "a remplir"
                dec["valeur"] = ref
                dec["source"] = res["bases"][ref_src]["url"]
        res["decisions"][champ] = dec
    return res


def traiter(liste, ids=None, rapport_seul=False, cartes_imposees=None):
    toutes = json.loads(CARTES.read_text(encoding="utf-8"))
    bases = catalogue()
    preparer(toutes)
    if cartes_imposees is not None:
        cibles = [c for c in toutes if c["id"] in cartes_imposees]
    else:
        cibles = [c for c in toutes if (c.get("liste") or "porsche") == liste and (not ids or c["id"] in ids)
                  and c.get("cat") not in EXCLUS]
    marques = set().union(*(c["_marques"] for c in cibles)) if cibles else set()
    print(f"{len(cibles)} cartes, marques : {sorted(marques)}")
    journal = {}
    lignes = charger_lignes(bases, marques, cibles, journal)
    resultats = {}
    for c in cibles:
        r = analyser(c, lignes, bases)
        resultats[c["id"]] = r
        if rapport_seul or c.get("verifie") or c.get("validee"):
            continue
        for champ, dec in r["decisions"].items():
            if dec["verdict"] == "a remplir":
                c[champ] = dec["valeur"] if dec["valeur"][0] != dec["valeur"][1] else [dec["valeur"][0]]
                c.setdefault("sources", {})[champ] = dec["source"]
                dec["rempli"] = True
    if not rapport_seul:
        for c in toutes:
            for k in ("_marques", "_mots", "_autres"):
                c.pop(k, None)
        CARTES.write_text(json.dumps(toutes, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        DOSSIER.mkdir(parents=True, exist_ok=True)
        (DOSSIER / f"{liste}.json").write_text(json.dumps({"bases": journal, "cartes": resultats}, ensure_ascii=False,
                                                          indent=1) + "\n", encoding="utf-8")
        RAPPORT.write_text(rapport(liste, cibles, resultats, journal), encoding="utf-8")
    return cibles, resultats, journal


def rapport(liste, cibles, resultats, journal):
    nom = {c["id"]: f"{c['marque']} {c['nom']}" for c in cibles}
    L = [f"# Bases officielles : {liste}", "",
         "Robot « Bases officielles » (scripts/officielles/robot.py). Rien n'est remplacé : les cases vides sont remplies "
         "seulement quand un catalogue officiel donne la valeur sans être contredit ; les écarts sont à trancher par Claude.", "",
         "## Bases interrogées", "", *[f"- **{b}** : {t}" for b, t in journal.items()], ""]
    for champ in CHAMPS:
        unite = "ch" if champ == "puissance" else "kg"
        for verdict, titre in (("a remplir", f"{champ.capitalize()} : cases vides remplies"),
                               ("divergence", f"{champ.capitalize()} : écarts de plus de 10 % avec la carte"),
                               ("desaccord", f"{champ.capitalize()} : bases en désaccord, case laissée vide"),
                               ("registre seul", f"{champ.capitalize()} : seulement dans un registre, case laissée vide")):
            lignes = [(i, r["decisions"][champ]) for i, r in resultats.items() if r["decisions"][champ]["verdict"] == verdict]
            if not lignes:
                continue
            L += [f"## {titre} ({len(lignes)})", "", f"| Carte | Carte ({unite}) | Bases ({unite}) |", "| --- | --- | --- |"]
            for i, d in lignes:
                vals = " ; ".join(f"{s} {p[0]}–{p[1]}" for s, p in d.get("valeurs", {}).items())
                act = "–".join(map(str, d["actuel"])) if d["actuel"] else ("vide" if verdict != "a remplir" else f"→ {d['valeur'][0]}–{d['valeur'][1]}")
                L.append(f"| {nom[i]} | {act} | {vals} |")
            L.append("")
    introuvables = [nom[i] for i, r in resultats.items() if not r["bases"]]
    L += [f"## Cartes trouvées dans aucune base ({len(introuvables)})", "", ", ".join(introuvables) or "aucune", ""]
    return "\n".join(L)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    traiter(args[0], set(filter(None, (args[1] if len(args) > 1 else "").split(","))), "--rapport-seul" in sys.argv)
