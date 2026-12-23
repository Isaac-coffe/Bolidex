"""Traducteur RDW (Pays-Bas) : registre de tous les véhicules immatriculés aux Pays-Bas, anciens compris.

Claude (IA), décembre 2026. Données ouvertes du RDW, licence CC0 (domaine public), service « SODA ».
Jeu « Gekentekende_voertuigen » (m9d7-ebf2), voitures particulières (voertuigsoort = Personenauto) :
  merk (marque), handelsbenaming (nom commercial), datum_eerste_toelating (première mise en circulation,
  où que ce soit dans le monde : sert d'année), massa_ledig_voertuig (masse à vide, kg),
  massa_rijklaar (masse en ordre de marche, kg) et vermogen_massarijklaar (puissance / masse en ordre de
  marche, kW/kg) : leur produit donne la puissance en kW sans aller chercher la fiche carburant ;
  cilinderinhoud (cylindrée, cm3) et aantal_cilinders (nombre de cylindres), ajoutés le 24/12/2026.
Pour l'entrepôt : une requête regroupée par marque (nom, année, masse, rapport puissance/masse, nombre),
lue par pages de 50 000 lignes.
"""
from ..commun import KW_EN_CH, BaseIndisponible, json_de, nombre, norm

ID = "rdw"
VEHICULES = "https://opendata.rdw.nl/resource/m9d7-ebf2.json"
PAGE = "https://opendata.rdw.nl/d/m9d7-ebf2"
PAR_PAGE = 50000


def _marques_rdw():
    """Les marques telles que le RDW les écrit (« ALFA ROMEO », « MERCEDES-BENZ »…)."""
    r = json_de(VEHICULES, {"$select": "merk, count(*) AS n", "$where": "voertuigsoort = 'Personenauto'",
                            "$group": "merk", "$limit": 50000})
    return {norm(x["merk"]): x["merk"] for x in r if x.get("merk")}


def extraire(marques):
    noms = _marques_rdw()
    champs = json_de(VEHICULES, {"$limit": 1})[0].keys()
    ratio = "vermogen_massarijklaar" in champs
    if not ratio:
        print("  rdw : champ vermogen_massarijklaar absent, puissance non lue")
    res = []
    for m in sorted(marques):
        merk = noms.get(m)
        if not merk:
            continue
        # Cylindrée (cm3) et nombre de cylindres ajoutés par Claude (IA) le 24/12/2026.
        sel = ("handelsbenaming, date_extract_y(datum_eerste_toelating_dt) AS an, massa_ledig_voertuig AS kg"
               + (", massa_rijklaar AS mr, vermogen_massarijklaar AS ratio" if ratio else "")
               + ", cilinderinhoud AS cm3, aantal_cilinders AS cyl, count(*) AS n")
        grp = "handelsbenaming, an, kg" + (", mr, ratio" if ratio else "") + ", cm3, cyl"
        debut, avant = 0, len(res)
        while True:
            try:
                page = json_de(VEHICULES, {"$select": sel, "$where": f"merk = '{merk.replace(chr(39), chr(39) * 2)}' "
                                           "AND voertuigsoort = 'Personenauto'", "$group": grp, "$order": grp,
                                           "$limit": PAR_PAGE, "$offset": debut})
            except BaseIndisponible as e:
                print(f"  rdw {merk} : {e}")
                break
            for g in page:
                mr, rt = nombre(g.get("mr")), nombre(g.get("ratio"))
                kw = mr * rt if mr and rt and 0.005 < rt < 1.5 else None
                res.append({"source": ID, "marque": merk, "texte": g.get("handelsbenaming", ""),
                            "annee": int(nombre(g["an"])) if nombre(g.get("an")) else None,
                            "ch": kw * KW_EN_CH if kw else None, "kg": nombre(g.get("kg")),
                            "n": int(nombre(g.get("n")) or 1), "url": PAGE,
                            "cm3": nombre(g.get("cm3")) or None, "cyl": nombre(g.get("cyl")) or None})
            if len(page) < PAR_PAGE:
                break
            debut += PAR_PAGE
        print(f"  rdw {merk} : {len(res) - avant} groupes")
    return res
