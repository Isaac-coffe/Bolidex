"""Traducteur ADEME, archives 2001-2015 (France) : voitures vendues en France chaque année.

Claude (IA), décembre 2026. Jeu « Emissions de CO2 et de polluants des véhicules commercialisés en
France » sur data.gouv.fr, Licence Ouverte (Etalab). Un fichier par édition (zip contenant un CSV ou un
XLS). Colonnes reconnues par leur nom (elles varient selon les années) :
  marque  lib_mrq_doss / Marque(s) ; modèle  lib_mod_doss / « Modèle dossier » / « Modèle(s) version(s) » ;
  version dscom / « Désignation commerciale » ; puissance puiss_max / « puissance réelle » / « PUISS. » (kW) ;
  l'édition de janvier 2006 n'a pas de ligne d'en-tête : elle est sautée (signalé dans le journal) ; masse masse_ordma_min et _max (« en ordre de marche »,
  qui compte 75 kg de conducteur : retirés pour obtenir la masse à vide).
"""
import io
import re
import zipfile

from ..commun import boite_de, energie_de, KW_EN_CH, colonne, json_de, nombre, norm, tables_fichier, telecharger

ID = "ademe_archives"
JEU = "https://www.data.gouv.fr/api/1/datasets/53ba4c07a3a729219b7bead3/"
PAGE = "https://www.data.gouv.fr/datasets/53ba4c07a3a729219b7bead3"
CONDUCTEUR_KG = 75
# Noms de la colonne de puissance réelle (kW) selon les années ; jamais la puissance fiscale.
PUISSANCE = (r"puiss.*max.*", r"puissance reelle", r"puiss", r"puissance max")


def extraire(marques):
    res = []
    for ressource in json_de(JEU).get("resources", []):
        m = re.search(r"\[(\d{4})\]", ressource.get("title") or "")
        if not m or not (ressource.get("url") or "").endswith(".zip"):
            continue
        annee = int(m.group(1))
        try:
            z = zipfile.ZipFile(io.BytesIO(telecharger(ressource["url"])))
        except zipfile.BadZipFile:
            print(f"  ademe_archives {annee} : fichier illisible, ignoré")
            continue
        for nom in z.namelist():
            table = tables_fichier(z.read(nom), nom)
            if not table:
                continue
            # La ligne d'en-tête est la première qui contient une colonne de puissance.
            i0 = next((i for i, l in enumerate(table[:15]) if colonne(l, *PUISSANCE) is not None), None)
            if i0 is None:
                print(f"  ademe_archives {annee} {nom} : en-tête introuvable : {table[0][:12]}")
                continue
            e = table[i0]
            cm = colonne(e, r"lib mrq.*", r"mrq utac", r"marques?")
            cmod = colonne(e, r"lib mod doss", r"modele dossier", r"modeles? versions?", r"lib mod.*", r"modele", r"mod utac")
            cds = colonne(e, r"dscom", r"designation.*", r"description.*")
            cp = colonne(e, *PUISSANCE)
            cmin = colonne(e, r"masse ordma min", r"masse.*min.*", r"masse")
            cmax = colonne(e, r"masse ordma max", r"masse.*max.*")
            # Ajouté par Claude (IA) le 24/12/2026 : énergie (ES, GO, EH…) et boîte (« M 6 »).
            cen = colonne(e, r"energ", r"energie", r"carburant", r"cod cbr")
            cbo = colonne(e, r"typ boite nb rapp", r"typ boite.*", r"boite.*")
            if cm is None or cmod is None:
                print(f"  ademe_archives {annee} {nom} : colonnes marque/modèle introuvables : {e[:15]}")
                continue
            for l in table[i0 + 1:]:
                if len(l) <= max(cm, cmod) or norm(l[cm]) not in marques:
                    continue
                kw = nombre(l[cp]) if cp is not None and cp < len(l) else None
                masses = [nombre(l[c]) for c in (cmin, cmax) if c is not None and c < len(l)]
                masses = [x - CONDUCTEUR_KG for x in masses if x]
                texte = " ".join(str(l[c]) for c in (cmod, cds) if c is not None and c < len(l))
                for kg in masses or [None]:
                    res.append({"source": ID, "marque": str(l[cm]), "annee": annee, "texte": texte,
                                "ch": kw * KW_EN_CH if kw else None, "kg": kg, "n": 1, "url": PAGE,
                                "energie": energie_de(l[cen]) if cen is not None and cen < len(l) else None,
                                "boite": boite_de(l[cbo]) if cbo is not None and cbo < len(l) else None})
    return res
