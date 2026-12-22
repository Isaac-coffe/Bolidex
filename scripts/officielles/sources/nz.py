"""Traducteur NZTA Waka Kotahi (Nouvelle-Zélande) : registre de tous les véhicules en circulation, anciens
compris.

Claude (IA), décembre 2026. Données ouvertes de la NZTA, licence CC BY 4.0 (citer « NZ Transport Agency
Waka Kotahi »). Service ArcGIS « Motor Vehicle Register », republié chaque mois sous un nouveau nom
(MVR_Mar26…) : le traducteur le retrouve par la recherche ArcGIS Hub. Champs : MAKE, MODEL, SUBMODEL,
année de fabrication (VEHICLE_YEAR), POWER_RATING (puissance en kW). La masse donnée (GROSS_VEHICLE_MASS)
est la masse maximale autorisée, pas la masse à vide : elle n'est pas reprise.
"""
from ..commun import KW_EN_CH, BaseIndisponible, json_de, nombre, norm

ID = "nz"
RECHERCHE = "https://hub.arcgis.com/api/search/v1/collections/all/items"
PAGE = "https://www.nzta.govt.nz/resources/new-zealand-motor-vehicle-register-statistics/new-zealand-vehicle-fleet-open-data-sets/"


def _couche():
    r = json_de(RECHERCHE, {"q": "Motor Vehicle Register", "filter": "owner = 'Open.Data_NZTA'", "limit": 20}, garder=False)
    for f in r.get("features", []):
        p = f["properties"]
        if p.get("type") == "Feature Service" and p.get("title") == "Motor Vehicle Register" and p.get("url"):
            return p["url"].rstrip("/") + "/0"
    raise BaseIndisponible("service « Motor Vehicle Register » introuvable")


def _q(t):
    return t.replace("'", "''")


def lignes(marques, cartes):
    from ..correspondance import nom_modele
    couche = _couche()
    champs = [c["name"] for c in json_de(couche, {"f": "json"}).get("fields", [])]
    an = next((c for c in ("VEHICLE_YEAR", "YEAR_OF_MANUFACTURE", "MANUFACTURE_YEAR") if c in champs), None)
    if not an or "POWER_RATING" not in champs:
        raise BaseIndisponible(f"champs attendus absents : {champs}")
    res, vus = [], set()
    for c in cartes:
        mots = [m for m in nom_modele(c).split() if len(m) >= 2 or m.isdigit()]
        if not mots:
            continue
        mrq = sorted(m for m in marques if m in {norm(x) for x in c["_marques"]})
        cle = (tuple(mrq), mots[0])
        if cle in vus:
            continue
        vus.add(cle)
        where = (f"MAKE IN ({','.join(repr(m) for m in mrq)}) AND "
                 f"(UPPER(MODEL) LIKE '%{_q(mots[0])}%' OR UPPER(SUBMODEL) LIKE '%{_q(mots[0])}%')").replace('"', "'")
        stats = '[{"statisticType":"count","onStatisticField":"OBJECTID","outStatisticFieldName":"n"}]'
        debut = 0
        while True:
            r = json_de(couche + "/query", {"where": where, "groupByFieldsForStatistics": f"MODEL,SUBMODEL,{an},POWER_RATING",
                                            "outStatistics": stats, "f": "json", "resultOffset": debut,
                                            "resultRecordCount": 2000})
            if "error" in r:
                print(f"  nz {mots[0]} : {r['error']}")
                break
            feats = r.get("features", [])
            for f in feats:
                a = f["attributes"]
                kw = nombre(a.get("POWER_RATING"))
                res.append({"source": ID, "marque": "/".join(mrq), "texte": f"{a.get('MODEL') or ''} {a.get('SUBMODEL') or ''}",
                            "annee": int(nombre(a.get(an))) if nombre(a.get(an)) else None,
                            "ch": kw * KW_EN_CH if kw and kw > 5 else None, "kg": None,
                            "n": int(nombre(a.get("n")) or 1), "url": f"{PAGE} (service {couche}, filtre : {where})"})
            if not r.get("exceededTransferLimit") or not feats:
                break
            debut += len(feats)
    return res
