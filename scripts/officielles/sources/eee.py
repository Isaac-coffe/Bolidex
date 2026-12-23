"""Traducteur Agence européenne de l'environnement (AEE, Union européenne) : voitures neuves
immatriculées dans l'UE depuis 2010 (règlement (UE) 2019/631).

Claude (IA), décembre 2026. Service SQL public « Discodata » ; une table par année et par version
(ex. co2cars_2023Fv28 définitive, co2cars_2025Pv31 provisoire) : le traducteur lit la liste des tables,
garde la plus récente version de chaque année, et regroupe chaque table par marque, nom commercial,
année, puissance et masse, lue par pages de 20 000 lignes.
Colonnes : Mk (marque), Cn (nom commercial), year, ep (KW) (puissance), m (kg) (masse en ordre de marche,
75 kg de conducteur retirés), r (nombre d'immatriculations). Données réutilisables en citant l'AEE.
"""
import re

from ..commun import KW_EN_CH, BaseIndisponible, energie_de, json_de, norm

ID = "eee"
API = "https://discodata.eea.europa.eu/sql"
PAGE = "https://www.eea.europa.eu/en/datahub/datahubitem-view/fa8b1229-3db6-495d-b18e-9c9b3267c02b"
CONDUCTEUR_KG = 75
PAR_PAGE = 20000


def _sql(q, garder=True, page=1):
    return json_de(API, {"query": q, "p": page, "nrOfHits": PAR_PAGE}, garder).get("results", [])


def _toutes(q):
    res, page = [], 1
    while True:
        lot = _sql(q, page=page)
        res += lot
        if len(lot) < PAR_PAGE:
            return res
        page += 1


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


def extraire(marques):
    res = []
    for t in _tables():
        table = f"[CO2Emission].[latest].[{t}]"
        ex = _sql(f"SELECT TOP 1 * FROM {table}")[0]
        mk, cn, an = _col(ex, r"mk"), _col(ex, r"cn"), _col(ex, r"year")
        kw, kg, r = _col(ex, r"ep.*kw.*", r"ep"), _col(ex, r"m \(kg\)", r"m"), _col(ex, r"r")
        # Cylindrée « ec (cm3) » et énergie « Ft » ajoutées par Claude (IA) le 24/12/2026, si la table les a.
        ec = next((k for k in ex if re.fullmatch(r"ec.*cm3.*|ec", k, re.I)), None)
        ft = next((k for k in ex if re.fullmatch(r"ft", k, re.I)), None)
        plus = "".join(f", [{c}] AS {a}" for c, a in ((ec, "cm3"), (ft, "ft")) if c)
        grp = "".join(f", [{c}]" for c in (ec, ft) if c)
        q = (f"SELECT [{mk}] AS mk, [{cn}] AS cn, [{an}] AS an, [{kw}] AS kw, [{kg}] AS kg{plus}, SUM([{r}]) AS n "
             f"FROM {table} GROUP BY [{mk}], [{cn}], [{an}], [{kw}], [{kg}]{grp} ORDER BY [{mk}], [{cn}]")
        for l in _toutes(q):
            if not l.get("cn") or norm(l.get("mk")) not in marques:
                continue
            res.append({"source": ID, "marque": l["mk"], "annee": int(l["an"]) if l.get("an") else None,
                        "texte": str(l["cn"]), "ch": l["kw"] * KW_EN_CH if l.get("kw") else None,
                        "kg": l["kg"] - CONDUCTEUR_KG if l.get("kg") else None,
                        "n": int(l.get("n") or 1), "url": PAGE,
                        "cm3": l.get("cm3") or None, "energie": energie_de(l.get("ft"))})
        print(f"  eee {t} : {len(res)} lignes au total")
    return res
