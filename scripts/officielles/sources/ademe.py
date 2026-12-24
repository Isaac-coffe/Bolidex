"""Traducteur ADEME « Car Labelling » (France), voitures neuves vendues en France aujourd'hui.

Claude (IA), décembre 2026. Fichier CSV mis à jour chaque trimestre, licence Ouverte 2.0 (Etalab).
Colonnes utilisées : Marque, Modèle, « Description Commerciale », « Puissance maximale » (kW),
« Poids à vide » (kg), et depuis le 24/12/2026 « Cylindrée », « Energie », « Type de boite », « Nombre rapports ». Pas d'année : la ligne vaut pour l'année du fichier (voitures en vente).
"""
import csv
import datetime
import io

from ..commun import KW_EN_CH, boite_de, energie_de, nombre, norm, telecharger

ID = "ademe"
URL = "https://data.ademe.fr/data-fair/api/v1/datasets/ademe-car-labelling/raw"
PAGE = "https://www.data.gouv.fr/datasets/ademe-car-labelling"


def extraire(marques):
    texte = telecharger(URL).decode("utf-8-sig")
    annee = datetime.date.today().year
    res = []
    for r in csv.DictReader(io.StringIO(texte), delimiter=";"):
        if norm(r.get("Marque")) not in marques:
            continue
        kw = nombre(r.get("Puissance maximale"))
        res.append({"source": ID, "marque": r["Marque"], "annee": annee,
                    "texte": f"{r.get('Modèle', '')} {r.get('Libellé modèle', '')} {r.get('Description Commerciale', '')}",
                    "ch": kw * KW_EN_CH if kw else None, "kg": nombre(r.get("Poids à vide")), "n": 1, "url": PAGE,
                    # Ajouté par Claude (IA) le 24/12/2026 : cylindrée, énergie, boîte et nombre de rapports.
                    "cm3": nombre(r.get("Cylindrée")) or None, "energie": energie_de(r.get("Energie")),
                    "boite": boite_de(r.get("Type de boite"), r.get("Nombre rapports"))})
    return res
