"""Traducteur EPA (agence américaine de l'environnement) : voitures d'essai de consommation, États-Unis,
modèles 1984 à aujourd'hui (« Test Car List »).

Claude (IA), décembre 2026. Un fichier par année-modèle (CSV, XLSX ou ZIP) listé sur la page de l'EPA ;
données du gouvernement fédéral américain, libres de droits. Seule la puissance est utilisée
(« Rated Horsepower », en hp américains, convertis en ch) : le poids donné par l'EPA est une classe de
poids d'essai (« Equivalent Test Weight »), pas la masse à vide, donc il n'est pas repris.
"""
import io
import re
import zipfile

try:  # certains ZIP de l'EPA utilisent la compression « Deflate64 », que Python ne lit pas seul
    import zipfile_deflate64  # noqa: F401
except ImportError:
    pass

from ..commun import HP_EN_CH, colonne, nombre, norm, tables_fichier, telecharger

ID = "epa"
PAGE = "https://www.epa.gov/compliance-and-fuel-economy-data/data-cars-used-testing-fuel-economy"


def _annee(url):
    m = re.search(r"/(\d{2})[-_]?(?:tstcar|testcar|mftcl)", url, re.I)
    if not m:
        return None
    a = int(m.group(1))
    return 1900 + a if a >= 70 else 2000 + a


def _fichiers(url):
    contenu = telecharger(url)
    if url.lower().endswith(".zip"):
        z = zipfile.ZipFile(io.BytesIO(contenu))
        return [(n, z.read(n)) for n in z.namelist()]
    return [(url.rsplit("/", 1)[-1], contenu)]


def lignes(marques):
    page = telecharger(PAGE).decode("utf-8", "replace")
    liens = sorted(set(re.findall(r'href="([^"]+\.(?:csv|xlsx|zip))"', page)))
    res = []
    for l in liens:
        url = l if l.startswith("http") else "https://www.epa.gov" + l
        annee = _annee(url)
        if not annee:
            continue
        for nom, contenu in _fichiers(url):
            table = tables_fichier(contenu, nom)
            i0 = next((i for i, t in enumerate(table[:10]) if colonne(t, r".*horse.*power.*", r"rated hp", r"hp") is not None), None)
            if i0 is None:
                print(f"  epa {annee} {nom} : pas de colonne de puissance, ignoré ({table[0][:10] if table else 'vide'})")
                continue
            e = table[i0]
            cm = colonne(e, r"represented test veh make", r"veh mfr.*", r".*make.*", r"division.*", r"mfr.*name")
            cmod = colonne(e, r"represented test veh model", r".*model.*", r"carline.*")
            chp = colonne(e, r"rated horsepower", r".*horse.*power.*", r"rated hp", r"hp")
            if cm is None or cmod is None:
                print(f"  epa {annee} {nom} : colonnes marque/modèle introuvables : {e[:12]}")
                continue
            for t in table[i0 + 1:]:
                if len(t) <= max(cm, cmod, chp):
                    continue
                marque = norm(t[cm])
                if not any(marque == m or marque.startswith(m + " ") for m in marques):
                    continue
                hp = nombre(t[chp])
                res.append({"source": ID, "marque": str(t[cm]), "annee": annee, "texte": str(t[cmod]),
                            "ch": hp * HP_EN_CH if hp and hp < 2500 else None, "kg": None, "n": 1, "url": url})
    return res
