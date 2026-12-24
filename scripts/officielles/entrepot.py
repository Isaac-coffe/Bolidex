#!/usr/bin/env python3
"""Entrepôt des bases officielles : notre propre base, épurée (Claude, IA, décembre 2026, demande d'Isaac).

Construit une fois par mois par le robot « Entrepôt des bases officielles », puis lu par le robot de
recherche (robot.py) sans retourner sur internet. Pour chaque base active du catalogue
(data/officielles/catalogue.json) :
1. le traducteur extrait toutes les lignes des marques suivies (data/officielles/marques.json + marques
   du catalogue de cartes) ;
2. ÉPURATION : on ne garde que marque, nom commercial (avec version), année, puissance (ch), masse à vide
   (kg), cylindrée, cylindres, énergie, boîte, roues motrices (depuis le 24/12/2026), nombre de véhicules et, pour une base qui n'écrit pas en lettres latines, le nom d'origine ; tout le reste (consommation, CO2, plaques, adresses…) est jeté ;
3. regroupement par marque × nom × année : plage de puissance et de masse [min, max] et nombre total.
   Pour un registre (beaucoup de véhicules), les 2 % extrêmes de chaque côté sont écartés (erreurs de
   saisie, voitures modifiées) ;
4. écriture de <dossier>/<base>.csv (texte non compressé : d'un mois à l'autre, Git ne garde que les
   lignes qui changent, la branche grossit peu) et de <dossier>/etat.json (date, nombre de lignes, licence, adresse).
Une base en panne garde sa version précédente : l'état le dit.

Usage : python scripts/officielles/entrepot.py <dossier> [base ...]
"""
import csv
import datetime
import importlib
import json
import sys
import time
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import avancement as A  # noqa: E402  (suivi dans l'onglet Actions)

from officielles.commun import RACINE, BaseIndisponible, marques_possibles  # noqa: E402
from officielles import commun  # noqa: E402

CATALOGUE = RACINE / "data" / "officielles" / "catalogue.json"
MARQUES = RACINE / "data" / "officielles" / "marques.json"
CARTES = RACINE / "data" / "cartes.json"
COLONNES = ["marque", "texte", "annee", "ch_min", "ch_max", "kg_min", "kg_max", "n", "origine",
            # Ajoutées par Claude (IA) le 24/12/2026 : cylindrée (cm3), nombre de cylindres, et pour l'énergie,
            # la boîte et les roues motrices, chaque valeur vue avec son nombre de véhicules (« Essence:120|Diesel:4 »).
            "cm3_min", "cm3_max", "cyl_min", "cyl_max", "energie", "boite", "trans"]
TEXTES = ("energie", "boite", "trans")


def marques_suivies():
    noms = json.loads(MARQUES.read_text(encoding="utf-8"))["marques"]
    noms += [c["marque"] for c in json.loads(CARTES.read_text(encoding="utf-8")) if c.get("marque")]
    return set().union(*(marques_possibles(m) for m in noms))


def bornes(valeurs, registre):
    """[(valeur, nombre)] → (min, max), en écartant 2 % de chaque côté pour un registre bien fourni."""
    valeurs = sorted((v, n) for v, n in valeurs if v)
    if not valeurs:
        return None, None
    total = sum(n for _, n in valeurs)
    if not registre or total < 30:
        return round(valeurs[0][0]), round(valeurs[-1][0])
    bas = haut = None
    cumul = 0
    for v, n in valeurs:
        cumul += n
        if bas is None and cumul / total > 0.02:
            bas = v
        if haut is None and cumul / total >= 0.98:
            haut = v
    return round(bas), round(haut)


def compter(lignes, cle):
    """« Essence:120|Diesel:4 » : chaque valeur vue et son nombre de véhicules (vide si aucune)."""
    vus = defaultdict(int)
    for l in lignes:
        if l.get(cle):
            vus[l[cle]] += l["n"]
    return "|".join(f"{v}:{n}" for v, n in sorted(vus.items(), key=lambda x: -x[1]))


def epurer(lignes, registre):
    groupes = defaultdict(list)
    for l in lignes:
        texte = " ".join(str(l.get("texte") or "").split())
        if not texte:
            continue
        groupes[(str(l["marque"]).strip().upper(), texte.upper(), l.get("annee"))].append(l)
    res = []
    for (marque, texte, annee), ls in groupes.items():
        ch = bornes([(l["ch"], l["n"]) for l in ls], registre)
        kg = bornes([(l["kg"], l["n"]) for l in ls], registre)
        res.append({"marque": marque, "texte": texte, "annee": annee or "", "ch_min": ch[0] or "", "ch_max": ch[1] or "",
                    "kg_min": kg[0] or "", "kg_max": kg[1] or "", "n": sum(l["n"] for l in ls),
                    "origine": next((l["origine"] for l in ls if l.get("origine")), ""),
                    **dict(zip(("cm3_min", "cm3_max"), (x or "" for x in bornes([(l.get("cm3"), l["n"]) for l in ls], registre)))),
                    **dict(zip(("cyl_min", "cyl_max"), (x or "" for x in bornes([(l.get("cyl"), l["n"]) for l in ls], registre)))),
                    **{k: compter(ls, k) for k in TEXTES}})
    return sorted(res, key=lambda r: (r["marque"], r["texte"], str(r["annee"])))


def construire(dossier, seulement=None):
    dossier = Path(dossier)
    dossier.mkdir(parents=True, exist_ok=True)
    etat_f = dossier / "etat.json"
    etat = json.loads(etat_f.read_text(encoding="utf-8")) if etat_f.exists() else {}
    marques = marques_suivies()
    print(f"{len(marques)} écritures de marques suivies")
    liste_bases = json.loads(CATALOGUE.read_text(encoding="utf-8"))["bases"]
    debut_suivi = time.time()
    for numero, b in enumerate(liste_bases, 1):
        A.avancement(numero, len(liste_bases), debut_suivi, b["id"], unite="Base")
        if not b.get("actif") or (seulement and b["id"] not in seulement):
            continue
        print(f"== {b['id']} ==")
        debut = datetime.datetime.now(datetime.timezone.utc)
        try:
            brut = importlib.import_module(f"officielles.sources.{b['id']}").extraire(marques)
            propres = epurer(brut, b["genre"] == "registre")
            with open(dossier / f"{b['id']}.csv", "w", encoding="utf-8", newline="") as f:
                w = csv.DictWriter(f, fieldnames=COLONNES)
                w.writeheader()
                w.writerows(propres)
            etat[b["id"]] = {"statut": "à jour", "date": debut.date().isoformat(), "lignes_brutes": len(brut),
                             "lignes": len(propres), "licence": b["licence"], "adresse": b["adresse"],
                             "duree_s": round((datetime.datetime.now(datetime.timezone.utc) - debut).total_seconds())}
        except BaseIndisponible as e:
            ancien = etat.get(b["id"], {})
            etat[b["id"]] = {**ancien, "statut": f"indisponible le {debut.date().isoformat()} ({e}) : "
                             + ("version précédente gardée" if ancien.get("date") else "aucune donnée"),
                             "licence": b["licence"], "adresse": b["adresse"]}
        except Exception as e:  # un traducteur cassé n'arrête pas les autres ; l'erreur est notée pour Claude
            ancien = etat.get(b["id"], {})
            etat[b["id"]] = {**ancien, "statut": f"ERREUR le {debut.date().isoformat()} : {type(e).__name__} : {e}",
                             "licence": b["licence"], "adresse": b["adresse"]}
        print(f"  {b['id']} : {etat[b['id']].get('statut')} ({etat[b['id']].get('lignes', 0)} lignes)")
        # Valeurs d'énergie, de boîte ou de roues motrices non traduites (Claude, IA, 24/12/2026).
        for champ, vus in commun.INCONNUES.items():
            if vus:
                print(f"  {b['id']} : {champ} non traduit : " + ", ".join(f"{v!r} ({n})" for v, n in sorted(vus.items(), key=lambda x: -x[1])[:15]))
            vus.clear()
        etat_f.write_text(json.dumps(etat, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def lire(dossier, base):
    """Lignes d'une base de l'entrepôt, au format du robot (ch et kg en plages)."""
    f = Path(dossier) / f"{base}.csv"
    if not f.exists():
        return []
    res = []
    with open(f, encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            num = lambda k: float(r[k]) if r.get(k) not in (None, "") else None
            res.append({"source": base, "marque": r["marque"], "texte": r["texte"],
                        "annee": int(r["annee"]) if r.get("annee") else None,
                        "ch_min": num("ch_min"), "ch_max": num("ch_max"), "kg_min": num("kg_min"),
                        "kg_max": num("kg_max"), "n": int(r["n"] or 1), "origine": r.get("origine") or "",
                        "cm3_min": num("cm3_min"), "cm3_max": num("cm3_max"), "cyl_min": num("cyl_min"),
                        "cyl_max": num("cyl_max"),
                        **{k: {v: int(n) for v, _, n in (x.rpartition(":") for x in (r.get(k) or "").split("|") if x)}
                           for k in TEXTES}})
    return res


if __name__ == "__main__":
    construire(sys.argv[1], set(sys.argv[2:]) or None)
