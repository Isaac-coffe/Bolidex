"""Traducteur Agence européenne de l'environnement (AEE, Union européenne) : voitures neuves
immatriculées dans l'UE depuis 2010 (règlement (UE) 2019/631).

Claude (IA), décembre 2026. Service SQL public « Discodata » ; une table par année et par version
(ex. co2cars_2023Fv28 définitive, co2cars_2025Pv31 provisoire) : le traducteur lit la liste des tables,
garde la plus récente version de chaque année, et regroupe par nom commercial, année et puissance.
Colonnes : Mk (marque), Cn (nom commercial), year, ep (KW) (puissance), m (kg) (masse en ordre de marche,
75 kg de conducteur retirés), r (nombre d'immatriculations). Données réutilisables en citant l'AEE.
"""
import re

from ..commun import KW_EN_CH, BaseIndisponible, json_de, norm

ID = "eee"
API = "https://discodata.eea.europa.eu/sql"
PAGE = "https://www.eea.europa.eu/en/datahub/datahubitem-view/fa8b1229-3db6-495d-b18e-9c9b3267c02b"
CONDUCTEUR_KG = 75


def _sql(q, garder=True):
    return json_de(API, {"query": q, "p": 1, "nrOfHits": 20000}, garder).get("results", [])


def _tables():
    noms = [l["TABLE_NAME"] for l in _sql("SELECT TABLE_NAME FROM [CO2Emission].INFORMATION_SCHEMA.TABLES "
                                          "WHERE TABLE_SCHEMA = 'latest' AND TABLE_NAME LIKE 'co2cars[_]20%'", False)]
    par_an = {}
    for n in noms:
        m = re.fullmatch(r"co2cars_(\d{4})([FP])v(\d+)", n)
        if m:
            cle = (m[2] == "F", int(m[3]))
            if m[1] not in par_an or cle > par_an[m[1]][0]:
                par_an[m[1]] = (cle, n)
    if not par_an:
        raise BaseIndisponible("aucune table co2cars trouvée")
    return [n for _, (_, n) in sorted(par_an.items())]


def _col(ligne, *motifs):
    for k in ligne:
        if any(re.fullmatch(m, k, re.I) for m in motifs):
            return k
    raise BaseIndisponible(f"colonne {motifs} introuvable parmi {list(ligne)}")


def lignes(marques):
    res = []
    for t in _tables():
        table = f"[CO2Emission].[latest].[{t}]"
        ex = _sql(f"SELECT TOP 1 * FROM {table}")[0]
        mk, cn, an = _col(ex, r"mk"), _col(ex, r"cn"), _col(ex, r"year")
        kw, kg, r = _col(ex, r"ep.*kw.*", r"ep"), _col(ex, r"m \(kg\)", r"m"), _col(ex, r"r")
        for marque in marques:
            q = (f"SELECT [{cn}] AS cn, [{an}] AS an, [{kw}] AS kw, [{kg}] AS kg, SUM([{r}]) AS n FROM {table} "
                 f"WHERE UPPER([{mk}]) LIKE '%{marque.replace(chr(39), '')}%' GROUP BY [{cn}], [{an}], [{kw}], [{kg}]")
            for l in _sql(q):
                if not l.get("cn"):
                    continue
                res.append({"source": ID, "marque": marque, "annee": int(l["an"]) if l.get("an") else None,
                            "texte": str(l["cn"]), "ch": l["kw"] * KW_EN_CH if l.get("kw") else None,
                            "kg": l["kg"] - CONDUCTEUR_KG if l.get("kg") else None,
                            "n": int(l.get("n") or 1), "url": PAGE})
    return res
