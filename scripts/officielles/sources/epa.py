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
# Colonne de puissance : « Rated Horsepower » (récents), abréviations des fichiers 2000-2009 (RTD_HP…).
HP = (r"rated horsepower", r"vc rtd hp msr", r".*horse.*power.*", r"rated hp", r".*rtd hp.*", r"hp")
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


def extraire(marques):
    page = telecharger(PAGE).decode("utf-8", "replace")
    liens = sorted(set(re.findall(r'href="([^"]+\.(?:csv|xlsx|zip))"', page)))
    res = []
    for l in liens:
        url = l if l.startswith("http") else "https://www.epa.gov" + l
        annee = _annee(url)
        if not annee or annee < 2000:
            # 1984-1999 : fichiers texte à colonnes fixes dans des ZIP anciens (compression « implode ») ;
            # pas encore lus (noté dans le catalogue).
            continue
        try:
            fichiers = _fichiers(url)
        except Exception as e:  # un fichier abîmé ou compressé autrement ne doit pas arrêter les autres années
            print(f"  epa {annee} {url.rsplit('/', 1)[-1]} : illisible ({type(e).__name__} : {e}), ignoré")
            continue
        for nom, contenu in fichiers:
            try:
                table = tables_fichier(contenu, nom)
            except Exception as e:
                print(f"  epa {annee} {nom} : illisible ({type(e).__name__} : {e}), ignoré")
                continue
            i0 = next((i for i, t in enumerate(table[:10]) if colonne(t, *HP) is not None), None)
            if i0 is None:
                print(f"  epa {annee} {nom} : pas de colonne de puissance, ignoré (colonnes : {table[0] if table else 'vide'})")
                continue
            e = table[i0]
            cm = colonne(e, r"represented test veh make", r"vi mfr nm", r"veh mfr.*", r".*make.*", r"division.*", r"mfr.*name")
            cmod = colonne(e, r"represented test veh model", r"cl nm", r".*model.*", r"carline.*")
            chp = colonne(e, *HP)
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
