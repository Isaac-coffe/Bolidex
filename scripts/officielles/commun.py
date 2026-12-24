"""Outils communs du robot « Bases officielles » (Claude, IA, décembre 2026, demande d'Isaac).

Chaque base officielle a son « traducteur » dans scripts/officielles/sources/<id>.py. Un traducteur
rend des LIGNES au format commun ci-dessous ; tout le reste (reconnaître la carte, comparer, écrire)
est fait ici et dans robot.py, de la même façon pour toutes les bases.

Ligne commune (dict) :
  source   identifiant de la base (ex. « ademe »)
  marque   marque telle que la base l'écrit
  texte    nom du modèle + version, tels que la base les écrit (« CLIO RS 2.0 16V »)
  annee    année du modèle ou de première immatriculation (int) ou None
  ch       puissance maximale en ch (float) ou None
  kg       masse à vide en kg (float) ou None, déjà ramenée à la même définition pour toutes les bases
  n        nombre de véhicules que la ligne représente (1 pour un catalogue, le compte pour un registre)
  url      adresse où vérifier la ligne
"""
import csv
import hashlib
import io
import json
import re
import time
import unicodedata
from pathlib import Path

import requests

RACINE = Path(__file__).resolve().parent.parent.parent
CACHE = RACINE / ".cache" / "officielles"
UA = {"User-Agent": "Bolidex/1.0 (jeu de cartes, https://github.com/Isaac-coffe/Bolidex)"}
KW_EN_CH = 1.35962
HP_EN_CH = 1.01387  # cheval-vapeur américain (hp) → ch


class BaseIndisponible(Exception):
    """La base ne répond pas (panne, maintenance) : le robot continue avec les autres."""


def telecharger(url, params=None, garder=True, essais=3):
    """Télécharge (avec cache disque si garder=True). 503 = maintenance : on n'insiste pas."""
    cle = hashlib.sha1((url + json.dumps(params or {}, sort_keys=True)).encode()).hexdigest()
    fichier = CACHE / cle
    if garder and fichier.exists():
        return fichier.read_bytes()
    for i in range(essais):
        try:
            r = requests.get(url, params=params, headers=UA, timeout=180)
        except requests.RequestException as e:
            if i == essais - 1:
                raise BaseIndisponible(f"{url} : {e}")
            time.sleep(5 * (i + 1))
            continue
        if r.status_code == 503:
            raise BaseIndisponible(f"{url} : en maintenance (503)")
        if r.status_code == 429 or r.status_code >= 500:
            if i == essais - 1:
                raise BaseIndisponible(f"{url} : erreur {r.status_code}")
            time.sleep(10 * (i + 1))
            continue
        if not r.ok:
            raise BaseIndisponible(f"{url} : erreur {r.status_code} {r.text[:200]}")
        if garder:
            CACHE.mkdir(parents=True, exist_ok=True)
            fichier.write_bytes(r.content)
        return r.content
    raise BaseIndisponible(url)


def json_de(url, params=None, garder=True):
    return json.loads(telecharger(url, params, garder).decode("utf-8"))


def sans_accents(s):
    return "".join(c for c in unicodedata.normalize("NFD", s or "") if unicodedata.category(c) != "Mn")


def norm(s):
    """« Alfa Roméo  159 Sportwagon » → « ALFA ROMEO 159 SPORTWAGON » (majuscules, sans accents ni ponctuation)."""
    s = sans_accents(str(s or "")).upper().replace("+", " PLUS ")
    return re.sub(r"[^A-Z0-9]+", " ", s).strip()


def nombre(v):
    """« 1 519 », « 96,000 », 147 → nombre ; vide ou illisible → None."""
    if v is None:
        return None
    if isinstance(v, (int, float)):
        return float(v) if v == v else None
    s = str(v).strip().replace("\u00a0", "").replace(" ", "")
    if not s or s in {"-", "―", "n/a", "NA"}:
        return None
    s = s.replace(",", ".")
    m = re.match(r"^-?\d+(\.\d+)?", s)
    return float(m.group(0)) if m else None


# Marques : comment chaque base peut les écrire (en plus du nom de la carte, normalisé).
ALIAS_MARQUES = {
    "MERCEDES BENZ": ["MERCEDES", "MERCEDES BENZ", "MERCEDES AMG"],
    "DS": ["DS", "DS AUTOMOBILES", "CITROEN"],  # avant 2015, les DS étaient vendues sous la marque Citroën
    "ALPINE": ["ALPINE", "RENAULT ALPINE", "ALPINE RENAULT"],
    "ABARTH": ["ABARTH", "FIAT"],
    "LANCIA": ["LANCIA", "CHRYSLER"],  # Lancia Thema et Voyager vendues aussi sous le nom Chrysler
    "ROLLS ROYCE": ["ROLLS ROYCE"],
    "LAND ROVER": ["LAND ROVER", "LANDROVER"],
}


def marques_possibles(marque):
    m = norm(marque)
    return {norm(a) for a in ALIAS_MARQUES.get(m, [m])} | {m}


def tables_fichier(contenu, nom):
    """Lignes (listes de cellules) d'un fichier CSV, TXT, XLS ou XLSX ; [] pour un autre format."""
    bas = nom.lower()
    if bas.endswith((".csv", ".txt")):
        for enc in ("utf-8-sig", "cp1252", "latin-1"):
            try:
                texte = contenu.decode(enc)
                break
            except UnicodeDecodeError:
                continue
        debut = texte[:3000]
        sep = max((";", ",", "\t", "|"), key=debut.count)
        return list(csv.reader(io.StringIO(texte), delimiter=sep))
    if bas.endswith(".xls"):
        import xlrd
        feuille = xlrd.open_workbook(file_contents=contenu).sheet_by_index(0)
        return [feuille.row_values(i) for i in range(feuille.nrows)]
    if bas.endswith(".xlsx"):
        import openpyxl
        ws = openpyxl.load_workbook(io.BytesIO(contenu), read_only=True, data_only=True).worksheets[0]
        return [list(r) for r in ws.iter_rows(values_only=True)]
    return []


def colonne(entete, *motifs):
    """Indice de la colonne dont le nom (normalisé, en minuscules) correspond au premier motif possible :
    les motifs sont essayés dans l'ordre, du plus précis au plus large."""
    noms = [norm(c).lower() for c in entete]
    for m in motifs:
        for i, c in enumerate(noms):
            if re.fullmatch(m, c):
                return i
    return None


# ---------------------------------------------------------------------------------------------------------
# Champs en plus de la puissance et du poids (Claude, IA, 24/12/2026, demande d'Isaac : « exploiter les bases
# au maximum »). Chaque traducteur peut ajouter à sa ligne : cm3 (cylindrée), cyl (nombre de cylindres),
# energie, boite, trans (roues motrices). Ces fonctions ramènent les codes de chaque base à nos mots.

# Valeurs qu'aucune traduction ne connaît : l'entrepôt les écrit dans son journal pour qu'on les ajoute.
INCONNUES = {"energie": {}, "boite": {}, "trans": {}}


def _inconnue(champ, v):
    t = str(v or "").strip()
    if t and t not in ("-", "―", "－"):
        INCONNUES[champ][t] = INCONNUES[champ].get(t, 0) + 1
    return None


def energie_de(v):
    """Code ou libellé d'énergie d'une base → « Essence », « Diesel », « Hybride », « Électrique », « GPL »,
    « Gaz naturel », « Hydrogène », « Éthanol » ; None si inconnu. Les hybrides rechargeables comptent comme
    « Hybride ». Codes ADEME archives : ES essence, GO gazole, EH/GH/EE/GL hybrides, EL électrique."""
    t = norm(v)
    if not t:
        return None
    if t in {"EH", "GH", "EE", "GL", "EG", "NH"} or "HYBRID" in t or "HNR" in t or "HR" == t or "PLUGIN" in t \
            or ("ELEC" in t and any(x in t for x in ("ESS", "GAZ", "PETROL", "DIESEL", "BENZ"))):
        return "Hybride"
    if t in {"EL"} or t.startswith("ELEC") or t in {"ELECTRIC", "ELEKTRICITEIT", "BEV"}:
        return "Électrique"
    if t in {"GO", "GAZOLE", "DIESEL", "GASOIL"}:
        return "Diesel"
    if t in {"ES", "ESSENCE", "PETROL", "BENZINE", "GASOLINE", "SUPER"}:
        return "Essence"
    if t in {"GP", "GPL", "LPG", "ES GP", "GP ES", "ESS PLUS G P L", "ESS PLUS GPL"}:
        return "GPL"
    if t in {"GN", "GNV", "CNG", "NG", "ES GN", "GN ES", "NG BIOMETHANE"}:
        return "Gaz naturel"
    if "HYDRO" in t or t in {"H2", "FUEL CELL"}:
        return "Hydrogène"
    if t in {"FE", "E85", "ETHANOL", "PETROL E85", "SUPERETHANOL"}:
        return "Éthanol"
    return _inconnue("energie", v)


def boite_de(v, rapports=None):
    """Libellé de boîte d'une base → « Manuelle 6 », « Automatique 8 », « Variation continue »,
    « Double embrayage 7 »… (type, puis nombre de rapports s'il est connu) ; None si inconnu.
    ADEME archives : « M 6 », « A 7 », « V 0 » ; ADEME : « MANUELLE » + nombre de rapports ; Japon : « 6MT »,
    « 8AT », « CVT », « 7DCT », « 6AMT »."""
    t = norm(unicodedata.normalize("NFKC", str(v or "")))
    if not t:
        return None
    n = nombre(rapports)
    # Nouvelle-Zélande : « 5-GEAR MANUAL », « 6-GEAR AUTO », « CONTINUOUSLY VARIABLE » ; Japon : « 自動７速 »
    # (automatique 7 rapports). Ajouté par Claude (IA) le 24/12/2026 d'après le journal de l'entrepôt.
    m = re.fullmatch(r"(\d+) GEAR (MANUAL|AUTO|AUTOMATIC)", t)
    if m:
        return f"{'Manuelle' if m.group(2) == 'MANUAL' else 'Automatique'} {int(m.group(1))}"
    if t.startswith("CONTINUOUSLY"):
        return "Variation continue"
    m = re.fullmatch(r"自動\s*(\d+)\s*速", unicodedata.normalize("NFKC", str(v or "")).strip())
    if m:
        return f"Automatique {int(m.group(1))}"
    m = re.search(r"(\d+)\s*(MT|AT|DCT|AMT|EAT|DSG)\b", t) or re.search(r"\b(MT|AT|DCT|AMT|CVT)\s*(\d+)\b", t)
    if m:
        a, b = m.groups()
        code, n = (b, float(a)) if a.isdigit() else (a, float(b))
    else:
        code = t.split()[0]
        m2 = re.search(r"\b(\d{1,2})\b", t)
        if n is None and m2:
            n = float(m2.group(1))
    nom = {"M": "Manuelle", "MT": "Manuelle", "MANUELLE": "Manuelle", "MANUAL": "Manuelle", "HANDGESCHAKELD": "Manuelle",
           "MECANIQUE": "Manuelle", "MECA": "Manuelle", "BVM": "Manuelle", "BVA": "Automatique", "SEMI": "Robotisée",
           "ROBOTISEE": "Robotisée", "SEQUENTIELLE": "Robotisée",
           "A": "Automatique", "AT": "Automatique", "EAT": "Automatique", "AUTOMATIQUE": "Automatique", "AUTOMATIC": "Automatique",
           "AUTO": "Automatique", "AUTOMAAT": "Automatique",
           "V": "Variation continue", "CVT": "Variation continue", "VARIATION": "Variation continue",
           "DCT": "Double embrayage", "DSG": "Double embrayage",
           "AMT": "Robotisée"}.get(code)
    if not nom:
        return _inconnue("boite", v)
    if nom == "Variation continue" or not n or n <= 1:
        return nom
    return f"{nom} {int(n)}"


def trans_de(v):
    """Roues motrices (Japon, colonne 駆動形式 : F avant, R arrière, A toutes) → « Traction », « Propulsion »,
    « Intégrale » ; None si inconnu."""
    t = norm(unicodedata.normalize("NFKC", str(v or "")))
    return {"F": "Traction", "FF": "Traction", "FWD": "Traction", "R": "Propulsion", "RR": "Propulsion",
            "FR": "Propulsion", "MR": "Propulsion", "RWD": "Propulsion", "A": "Intégrale", "4WD": "Intégrale",
            "AWD": "Intégrale"}.get(t) or _inconnue("trans", v)
