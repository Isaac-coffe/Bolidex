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
