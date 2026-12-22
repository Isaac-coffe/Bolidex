"""Traducteur ADEME, archives 2001-2015 (France) : voitures vendues en France chaque année.

Claude (IA), décembre 2026. Jeu « Emissions de CO2 et de polluants des véhicules commercialisés en
France » sur data.gouv.fr, Licence Ouverte (Etalab). Un fichier par édition (zip contenant un CSV ou un
XLS). Colonnes reconnues par leur nom (elles varient selon les années) :
  marque  lib_mrq_doss / lib_mrq / mrq_utac ; modèle  lib_mod_doss / lib_mod / mod_utac ;
  version dscom ; puissance puiss_max (kW) ; masse masse_ordma_min et _max (« en ordre de marche »,
  qui compte 75 kg de conducteur : retirés pour obtenir la masse à vide).
"""
import io
import re
import zipfile

from ..commun import KW_EN_CH, colonne, json_de, nombre, norm, tables_fichier, telecharger

ID = "ademe_archives"
JEU = "https://www.data.gouv.fr/api/1/datasets/53ba4c07a3a729219b7bead3/"
PAGE = "https://www.data.gouv.fr/datasets/53ba4c07a3a729219b7bead3"
CONDUCTEUR_KG = 75


def lignes(marques):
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
            i0 = next((i for i, l in enumerate(table[:15]) if colonne(l, r"puiss.*max.*") is not None), None)
            if i0 is None:
                print(f"  ademe_archives {annee} {nom} : en-tête introuvable : {table[0][:12]}")
                continue
            e = table[i0]
            cm = colonne(e, r"lib mrq.*", r"mrq utac", r"marque")
            cmod = colonne(e, r"lib mod.*", r"mod utac", r"modele")
            cds = colonne(e, r"dscom", r"designation.*", r"description.*")
            cp = colonne(e, r"puiss.*max.*")
            cmin = colonne(e, r"masse ordma min", r"masse.*min.*", r"masse")
            cmax = colonne(e, r"masse ordma max", r"masse.*max.*")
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
                                "ch": kw * KW_EN_CH if kw else None, "kg": kg, "n": 1, "url": PAGE})
    return res
