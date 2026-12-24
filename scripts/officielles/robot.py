#!/usr/bin/env python3
"""Robot « Bases officielles » : complète et vérifie les cartes avec les bases officielles ouvertes du
monde entier (Claude, IA, décembre 2026, à la demande d'Isaac).

Les bases utilisées et leurs règles sont dans data/officielles/catalogue.json : une fiche par base (pays,
organisme, années couvertes, ce qu'elle donne, licence, adresse). Chaque base a son traducteur dans
scripts/officielles/sources/. Ajouter une base = écrire son traducteur et sa fiche ; rien d'autre à changer.

Le robot ne va pas sur internet : il lit l'ENTREPÔT (scripts/officielles/entrepot.py), notre base épurée
reconstruite chaque mois. Pour chaque carte de route (pas de course ni de concept) :
1. correspondance.py garde les lignes de l'entrepôt qui sont celles de la carte ;
2. pour la puissance (ch) et le poids (kg), chaque base donne une plage [min, max] ;
3. CASE VIDE : remplie seulement si au moins un CATALOGUE officiel (homologation, pas un registre
   d'immatriculations) donne la valeur ; on reprend la réunion des plages des catalogues, avec leurs
   adresses comme source. Deux catalogues qui ne se recouvrent pas du tout = désaccord, case laissée vide ;
4. CASE REMPLIE : jamais remplacée. Une base qui montre une version hors de la plage de la carte (plus de
   10 % au-dessus du maximum ou en dessous du minimum ; pour le poids, un minimum à plus de 10 %) est
   signalée dans le rapport, et Claude tranche ensuite à la main : « confirmé » si deux bases le voient,
   « à vérifier » si une seule. Une base qui couvre moins d'années ou de pays donne une plage plus courte :
   ce n'est pas un écart. Hybrides et électriques : la puissance n'est pas comparée (les bases ne mesurent
   pas la même chose : moteur thermique seul, puissance cumulée, de pointe) ;
5. une carte vérifiée ou publiée n'est jamais modifiée : elle apparaît seulement dans le rapport.
Le détail (lignes reconnues, nombre d'immatriculations par pays) va dans data/officielles/<liste>.json et
le résumé dans data/rapport-officielles.md. Une base en panne n'arrête pas les autres : elle est notée.

Usage : python scripts/officielles/robot.py <liste> [id1,id2,...] [--rapport-seul]
"""
import json
import os
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import avancement as A  # noqa: E402  (suivi dans l'onglet Actions)

from officielles.commun import RACINE, norm  # noqa: E402
from officielles.correspondance import correspond, preparer  # noqa: E402
from officielles.entrepot import lire  # noqa: E402

CARTES = RACINE / "data" / "cartes.json"
CATALOGUE = RACINE / "data" / "officielles" / "catalogue.json"
DOSSIER = RACINE / "data" / "officielles"
RAPPORT = RACINE / "data" / "rapport-officielles.md"
ECART = 0.10
COUVERTURE = 3  # années : un catalogue doit voir la voiture dans ses 3 premières années pour remplir une case
ENTREPOT = Path(os.environ.get("ENTREPOT", RACINE / ".entrepot"))
EXCLUS = {"Course", "Concept"}
CHAMPS = {"puissance": "ch", "poids": "kg"}
ELECTRIFIEES = {"Électrique", "Hybride"}
# Le RDW donne la puissance par le rapport puissance/masse arrondi à 0,01 kW/kg : bon pour le maximum,
# trop bruité pour le minimum (hybrides, arrondis) ; son minimum de puissance n'est pas utilisé.
SANS_MINIMUM = {"rdw"}
# Lignes hybrides ou électriques (ADEME : « 94CH PLUS 24KW ») : leur puissance n'est pas reprise.
HYBRIDE = re.compile(r"\b(PLUS [1-9][0-9]* ?KW|HYBRID|HYBRIDE|E TECH|PHEV|HEV|PLUG IN|ELECTRIC|ELECTRIQUE|ELETTRICA|FOLGORE|EV)\b")  # FOLGORE : Maserati électrique


def catalogue():
    return json.loads(CATALOGUE.read_text(encoding="utf-8"))["bases"]


def charger_lignes(bases, marques, cartes, journal):
    """Lignes de l'entrepôt (aucun accès à internet) pour les marques des cartes traitées."""
    etat_f = ENTREPOT / "etat.json"
    etat = json.loads(etat_f.read_text(encoding="utf-8")) if etat_f.exists() else {}
    lignes = []
    for b in bases:
        if not b.get("actif"):
            continue
        ls = [l for l in lire(ENTREPOT, b["id"]) if norm(l["marque"]) in marques]
        if b.get("traduction"):
            # Base écrite dans une autre langue : seules les lignes dont le nom d'origine est dans la table de
            # traduction (relue à la main) sont utilisées, avec le nom traduit.
            table = json.loads((RACINE / b["traduction"]).read_text(encoding="utf-8")).get("noms", {})
            ls = [{**l, "texte": table[l["origine"]]} for l in ls if l.get("origine") in table]
        for l in ls:
            l["url"] = b["adresse"]
        e = etat.get(b["id"], {})
        journal[b["id"]] = f"{len(ls)} lignes ; entrepôt : {e.get('statut', 'absent')}" + (f", données du {e['date']}" if e.get("date") else "")
        print(f"  {b['id']} : {journal[b['id']]}")
        lignes += ls
    return lignes


def plage(lignes, champ, registre):
    """Plage [min, max] d'un champ sur les lignes reconnues. Registre : les 2 % de véhicules les plus
    extrêmes de chaque côté sont écartés (erreurs de saisie, voitures modifiées), sur toutes les lignes
    de la carte ensemble."""
    ls = [l for l in lignes if l.get(f"{champ}_min")]
    if not ls:
        return None
    if not registre:
        return [round(min(l[f"{champ}_min"] for l in ls)), round(max(l[f"{champ}_max"] for l in ls))]
    poids = sorted([(l[f"{champ}_min"], l["n"] / 2) for l in ls] + [(l[f"{champ}_max"], l["n"] / 2) for l in ls])
    total = sum(n for _, n in poids)
    bas = haut = None
    cumul = 0
    for v, n in poids:
        cumul += n
        if bas is None and cumul / total > 0.02:
            bas = v
        if haut is None and cumul / total >= 0.98:
            haut = v
    return [round(bas), round(haut if haut is not None else poids[-1][0])]


def ecart(a, b):
    return abs(a - b) / max(a, b) if a and b else 0


def epa_confirmee(champ, p, nz):
    return bool(nz) and all(abs(a - b) <= 0.1 * max(a, b) for a, b in zip(p, nz))


def analyser(c, lignes, bases, voisines=()):
    """Plages de chaque base pour cette carte, et décision pour chaque champ.
    Une ligne qui correspond AUSSI à une autre carte (même nom, années qui se chevauchent : « CLIO » en 2012
    pour la Clio II Campus et la Clio IV) est ambiguë : elle n'est pas utilisée."""
    rang = {b["id"]: i for i, b in enumerate(bases)}
    genre = {b["id"]: b["genre"] for b in bases}
    trouvees = [l for l in lignes if correspond(c, l) and not any(correspond(v, l) for v in voisines)]
    for l in trouvees:
        if HYBRIDE.search(norm(l["texte"])):
            l["ch_min"] = l["ch_max"] = None  # puissance d'une ligne hybride : thermique seule, non comparable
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
            p = plage(ls, cle, genre.get(src) == "registre")
            if p:
                d[champ] = p
        # Champs en plus, ajoutés par Claude (IA) le 24/12/2026 : jamais écrits sur la carte par ce robot, ils
        # servent au robot Confirmations (cartes pleines) et au recoupement à la main (cases vides).
        for champ, cle in (("cylindree", "cm3"), ("cylindres", "cyl")):
            p = plage(ls, cle, genre.get(src) == "registre")
            if p:
                d[champ] = p
        for cle in ("energie", "boite", "trans"):
            vus = {}
            for l in ls:
                for v, n in (l.get(cle) or {}).items():
                    vus[v] = vus.get(v, 0) + n
            total = sum(vus.values())
            # Registre : une valeur portée par moins de 5 % des véhicules est écartée (erreurs, transformations).
            garde = {v: n for v, n in vus.items() if genre.get(src) != "registre" or n >= 0.05 * total}
            if garde:
                d[cle] = dict(sorted(garde.items(), key=lambda x: -x[1]))
        if genre.get(src) == "registre" or src == "eee":
            d["vehicules"] = sum(l["n"] for l in ls)
        res["bases"][src] = d
    for champ in CHAMPS:
        avec = [(s, d[champ]) for s, d in res["bases"].items() if champ in d]
        actuel = c.get(champ) if isinstance(c.get(champ), list) and c.get(champ) else None
        dec = {"actuel": actuel}
        cats = [(s, p) for s, p in avec if genre.get(s) == "catalogue"]
        if not avec:
            dec["verdict"] = "introuvable"
        elif actuel and champ == "puissance" and c.get("energie") in ELECTRIFIEES:
            # Hybrides et électriques : les bases ne donnent pas toutes la même puissance (moteur thermique
            # seul, puissance cumulée, puissance de pointe) : pas de comparaison, seulement les valeurs.
            dec.update({"valeurs": dict(avec), "verdict": "non compare (electrifiee)"})
        elif actuel:
            # Une base qui couvre moins d'années ou de pays donne une plage plus courte : c'est normal.
            # Écart = la base montre une version HORS de la plage de la carte (plus de 10 % au-dessus du
            # maximum ou en dessous du minimum) ; pour le poids, minimum à plus de 10 % de celui de la carte.
            # Écart CONFIRMÉ = vu par au moins deux bases dans le même sens ; sinon « à vérifier ».
            hors, sens = {}, {}
            for s, p in avec:
                if champ == "poids":
                    e = ecart(min(actuel), p[0])
                    sens[s] = "bas" if p[0] < min(actuel) else "haut"
                else:
                    haut_ = (p[1] - max(actuel)) / max(actuel)
                    bas_ = (min(actuel) - p[0]) / min(actuel) if s not in SANS_MINIMUM else 0
                    e = max(haut_, bas_, 0)
                    sens[s] = "haut" if haut_ >= bas_ else "bas"
                hors[s] = round(100 * e)
            dec.update({"valeurs": dict(avec), "ecarts_pct": hors})
            depasse = [s for s in hors if hors[s] > 100 * ECART]
            confirme = any(sum(1 for t in depasse if sens[t] == d) >= 2 for d in ("haut", "bas"))
            dec["verdict"] = "divergence" if confirme else ("a verifier" if depasse else "confirme")
        elif champ == "puissance" and c.get("energie") in ELECTRIFIEES:
            dec.update({"valeurs": dict(avec), "verdict": "non compare (electrifiee)"})
        elif not cats:
            dec.update({"valeurs": dict(avec), "verdict": "registre seul"})
        else:
            # Case vide : réunion des plages des catalogues officiels ; refus si deux catalogues ne se
            # recouvrent pas du tout (signe d'une mauvaise reconnaissance).
            bas, haut = min(p[0] for _, p in cats), max(p[1] for _, p in cats)
            disjoints = any(p[1] < 0.9 * q[0] for _, p in cats for _, q in cats)
            dec.update({"valeurs": dict(avec), "reference": [s for s, _ in cats]})
            premiere = min((res["bases"][s]["annees"][0] for s, _ in cats if res["bases"][s]["annees"][0]), default=None)
            debut = c.get("debut") if isinstance(c.get("debut"), int) else None
            if disjoints:
                dec["verdict"] = "desaccord"
            elif [x for x, _ in cats] == ["epa"] and not epa_confirmee(champ, dict(cats)["epa"], dict(avec).get("nz")):
                # L'EPA décrit les versions américaines, parfois d'autres moteurs (Fiat 500X : 162-182 ch aux
                # États-Unis, 95 à 170 ch en Europe). Seule, elle ne remplit une case que si le registre
                # néo-zélandais montre la même plage à 10 % près. Ajouté par Claude (IA), série Italie.
                dec["verdict"] = "desaccord"
            elif debut and premiere and premiere > debut + COUVERTURE:
                # Les catalogues ne commencent que des années après le lancement (archives ADEME depuis 2001,
                # EPA depuis 2000) : ils ne voient que les dernières versions, la plage serait fausse.
                # Ajouté par Claude (IA) après la série Italie (Diablo 1990 rempli à 547 ch seulement).
                dec["verdict"] = "couverture partielle"
            else:
                dec.update({"verdict": "a remplir", "valeur": [bas, haut],
                            "source": " ; ".join(res["bases"][s]["url"] for s, _ in cats)})
                dec["registres_au_dessus"] = [s for s, p in avec if genre.get(s) == "registre" and p[1] > 1.1 * haut]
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
    par_marque = {}
    for c in toutes:
        if c.get("cat") not in EXCLUS:
            for m in c["_marques"]:
                par_marque.setdefault(m, []).append(c)
    debut_suivi = time.time()
    for numero, c in enumerate(cibles, 1):
        A.avancement(numero, len(cibles), debut_suivi, f"{c.get('marque')} {c.get('nom')}")
        voisines = [v for m in c["_marques"] for v in par_marque.get(m, []) if v is not c]
        r = analyser(c, lignes, bases, voisines)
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
            for k in ("_marques", "_mots", "_autres", "_gen", "_fin"):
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
                               ("divergence", f"{champ.capitalize()} : écarts de plus de 10 % confirmés par au moins deux bases"),
                               ("a verifier", f"{champ.capitalize()} : écarts vus par une seule base (moins sûrs)"),
                               ("desaccord", f"{champ.capitalize()} : bases en désaccord, case laissée vide"),
                               ("couverture partielle", f"{champ.capitalize()} : bases qui ne couvrent pas les premières années, case laissée vide"),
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
