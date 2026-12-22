"""Traducteur RDW (Pays-Bas) : registre de tous les véhicules immatriculés aux Pays-Bas, anciens compris.

Claude (IA), décembre 2026. Données ouvertes du RDW, licence CC0 (domaine public), service « SODA ».
- Jeu « Gekentekende_voertuigen » (m9d7-ebf2) : merk (marque), handelsbenaming (nom commercial),
  massa_ledig_voertuig (masse à vide, kg), datum_eerste_toelating (première mise en circulation, où que
  ce soit dans le monde), voertuigsoort (on garde « Personenauto », voiture particulière).
- Jeu « Gekentekende_voertuigen_brandstof » (8ys7-d773) : nettomaximumvermogen (puissance nette
  maximale, kW), relié au véhicule par sa plaque.
Un registre est très gros : le traducteur interroge seulement les noms proches de chaque carte
(« %CLIO% ») et regroupe par nom, année et masse ; la puissance est lue sur un échantillon de véhicules.
"""
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor

from ..commun import KW_EN_CH, BaseIndisponible, json_de, nombre, norm

ID = "rdw"
VEHICULES = "https://opendata.rdw.nl/resource/m9d7-ebf2.json"
CARBURANT = "https://opendata.rdw.nl/resource/8ys7-d773.json"
PAGE = "https://opendata.rdw.nl/d/m9d7-ebf2"
PAR_NOM = 8
NOMS_MAX = 30
PARALLELE = 6


def _q(texte):
    return texte.replace("'", "''")


def _mot_cle(carte):
    from ..correspondance import nom_modele
    mots = [m for m in nom_modele(carte).split() if len(m) >= 2 or m.isdigit()]
    return mots[0] if mots else None


def lignes(marques, cartes):
    res = []
    vus = set()
    for c in cartes:
        mot = _mot_cle(c)
        if not mot:
            continue
        mrq = sorted(m for m in marques if m in {norm(x) for x in c["_marques"]})
        cle = (tuple(mrq), mot)
        if cle in vus:
            continue
        vus.add(cle)
        filtre = (f"merk in({','.join(repr(m) for m in mrq)}) AND voertuigsoort = 'Personenauto' "
                  f"AND upper(handelsbenaming) like '%{_q(mot)}%'").replace('"', "'")
        # 1. Masse à vide : regroupée par nom, année de première mise en circulation et masse.
        q = {"$select": "handelsbenaming, date_extract_y(datum_eerste_toelating_dt) AS an, "
                        "massa_ledig_voertuig AS kg, count(*) AS n",
             "$where": filtre, "$group": "handelsbenaming, an, kg", "$limit": 50000}
        try:
            groupes = json_de(VEHICULES, q)
        except BaseIndisponible as e:
            print(f"  rdw {mot} : {e}")
            continue
        url = f"{PAGE} (filtre : {filtre})"
        for g in groupes:
            res.append({"source": ID, "marque": "/".join(mrq), "texte": g.get("handelsbenaming", ""),
                        "annee": int(nombre(g.get("an"))) if nombre(g.get("an")) else None,
                        "ch": None, "kg": nombre(g.get("kg")), "n": int(nombre(g.get("n")) or 1), "url": url})
        # 2. Puissance : quelques véhicules de chaque nom commercial (les 30 noms les plus courants, 8 véhicules chacun),
        #    puis leur fiche carburant (puissance nette en kW).
        compte = defaultdict(int)
        for g in groupes:
            compte[g.get("handelsbenaming", "")] += int(nombre(g.get("n")) or 1)
        noms = sorted(compte, key=compte.get, reverse=True)[:NOMS_MAX]
        with ThreadPoolExecutor(PARALLELE) as ex:
            lots = ex.map(lambda nom: json_de(VEHICULES, {
                "$select": "kenteken, handelsbenaming, date_extract_y(datum_eerste_toelating_dt) AS an",
                "$where": f"{filtre} AND handelsbenaming = '{_q(nom)}'", "$order": "kenteken", "$limit": PAR_NOM}), noms)
            echant = [v for lot in lots for v in lot]
        par_plaque = {v["kenteken"]: v for v in echant}
        puissances = defaultdict(list)
        plaques = list(par_plaque)
        def fiches(lot):
            return json_de(CARBURANT, {"$select": "kenteken, nettomaximumvermogen",
                                       "$where": f"kenteken in({','.join(repr(p) for p in lot)})".replace('"', "'"),
                                       "$limit": 1000})
        with ThreadPoolExecutor(PARALLELE) as ex:
            toutes = [f for lot in ex.map(fiches, [plaques[i:i + 100] for i in range(0, len(plaques), 100)]) for f in lot]
        for f in toutes:
            kw = nombre(f.get("nettomaximumvermogen"))
            if kw:
                puissances[f["kenteken"]].append(kw)
        for p, kws in puissances.items():
            v = par_plaque[p]
            res.append({"source": ID, "marque": "/".join(mrq), "texte": v.get("handelsbenaming", ""),
                        "annee": int(nombre(v.get("an"))) if nombre(v.get("an")) else None,
                        "ch": max(kws) * KW_EN_CH, "kg": None, "n": 1, "url": url})
    return res
