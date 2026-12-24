"""Traducteur NZTA Waka Kotahi (Nouvelle-Zélande) : registre de tous les véhicules en circulation, anciens
compris.

Claude (IA), décembre 2026. Données ouvertes de la NZTA, licence CC BY 4.0 (citer « NZ Transport Agency
Waka Kotahi »). Service ArcGIS « Motor Vehicle Register », republié chaque mois sous un nouveau nom
(MVR_Mar26…) : le traducteur le retrouve par la recherche ArcGIS Hub. Champs : MAKE, MODEL, SUBMODEL,
année de fabrication (VEHICLE_YEAR), POWER_RATING (puissance en kW). La masse donnée (GROSS_VEHICLE_MASS)
est la masse maximale autorisée, pas la masse à vide : elle n'est pas reprise.
Pour l'entrepôt : comptes regroupés par marque, modèle, version, année et puissance, lus par pages.
"""
from ..commun import KW_EN_CH, BaseIndisponible, boite_de, energie_de, json_de, nombre, norm

ID = "nz"
RECHERCHE = "https://hub.arcgis.com/api/search/v1/collections/all/items"
PAGE = "https://www.nzta.govt.nz/resources/new-zealand-motor-vehicle-register-statistics/new-zealand-vehicle-fleet-open-data-sets/"
STATS = '[{"statisticType":"count","onStatisticField":"OBJECTID","outStatisticFieldName":"n"}]'


def _couche():
    r = json_de(RECHERCHE, {"q": "Motor Vehicle Register", "filter": "owner = 'Open.Data_NZTA'", "limit": 20}, garder=False)
    for f in r.get("features", []):
        p = f["properties"]
        if p.get("type") == "Feature Service" and p.get("title") == "Motor Vehicle Register" and p.get("url"):
            return p["url"].rstrip("/") + "/0"
    raise BaseIndisponible("service « Motor Vehicle Register » introuvable")


def _marques_nz(couche):
    r = json_de(couche + "/query", {"where": "1=1", "groupByFieldsForStatistics": "MAKE", "outStatistics": STATS,
                                    "f": "json"})
    return {norm(f["attributes"]["MAKE"]): f["attributes"]["MAKE"] for f in r.get("features", []) if f["attributes"].get("MAKE")}


def extraire(marques):
    couche = _couche()
    champs = [c["name"] for c in json_de(couche, {"f": "json"}).get("fields", [])]
    an = next((c for c in ("VEHICLE_YEAR", "YEAR_OF_MANUFACTURE", "MANUFACTURE_YEAR") if c in champs), None)
    if not an or "POWER_RATING" not in champs:
        raise BaseIndisponible(f"champs attendus absents : {champs}")
    # Cylindrée, énergie et boîte ajoutées par Claude (IA) le 24/12/2026 (si la couche les a).
    plus = [c for c in ("CC_RATING", "MOTIVE_POWER", "TRANSMISSION_TYPE") if c in champs]
    noms = _marques_nz(couche)
    res = []
    for m in sorted(marques):
        make = noms.get(m)
        if not make:
            continue
        debut, avant = 0, len(res)
        while True:
            r = json_de(couche + "/query", {"where": f"MAKE = '{make.replace(chr(39), chr(39) * 2)}'",
                                            "groupByFieldsForStatistics": ",".join(["MODEL", "SUBMODEL", an, "POWER_RATING", *plus]),
                                            "outStatistics": STATS, "f": "json", "resultOffset": debut,
                                            "resultRecordCount": 2000, "orderByFields": f"MODEL,SUBMODEL,{an},POWER_RATING"})
            if "error" in r:
                print(f"  nz {make} : {r['error']}")
                break
            feats = r.get("features", [])
            for f in feats:
                a = f["attributes"]
                kw = nombre(a.get("POWER_RATING"))
                res.append({"source": ID, "marque": make, "texte": f"{a.get('MODEL') or ''} {a.get('SUBMODEL') or ''}",
                            "annee": int(nombre(a.get(an))) if nombre(a.get(an)) else None,
                            "ch": kw * KW_EN_CH if kw and kw > 5 else None, "kg": None,
                            "n": int(nombre(a.get("n")) or 1), "url": PAGE,
                            "cm3": nombre(a.get("CC_RATING")) or None, "energie": energie_de(a.get("MOTIVE_POWER")),
                            "boite": boite_de(a.get("TRANSMISSION_TYPE"))})
            if not feats or (not r.get("exceededTransferLimit") and len(feats) < 2000):
                break
            debut += len(feats)
        print(f"  nz {make} : {len(res) - avant} groupes")
    return res
