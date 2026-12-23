"""Suivi de l'avancement des robots, pour Isaac, dans l'onglet Actions de GitHub (Claude, IA, décembre 2026).

Chaque robot écrit une ligne par carte (ou par base) :
  ▶ Carte 37/316 (12 %) — liste 2/6 maserati — Bora — encore environ 14 min (fin vers 17:42, heure de Paris)

Quand un robot traite plusieurs listes l'une après l'autre, le workflow donne le total de toutes les listes
(variables AVANCEMENT_TOTAL, AVANCEMENT_DEJA, AVANCEMENT_DEBUT, AVANCEMENT_LISTE) : le compteur et l'heure de
fin portent alors sur tout le passage, pas seulement sur la liste en cours."""
import os
import time
from datetime import datetime, timedelta, timezone

try:
    from zoneinfo import ZoneInfo
    PARIS = ZoneInfo("Europe/Paris")
except Exception:  # pas de base des fuseaux : on reste en temps universel
    PARIS = None


def _entier(nom, defaut):
    try:
        return int(os.environ.get(nom) or defaut)
    except ValueError:
        return defaut


def avancement(n, total, debut, nom="", unite="Carte"):
    deja = _entier("AVANCEMENT_DEJA", 0)
    tout = _entier("AVANCEMENT_TOTAL", 0) or total
    try:
        depart = float(os.environ.get("AVANCEMENT_DEBUT") or debut)
    except ValueError:
        depart = debut
    fait = min(deja + n, tout) if tout else n
    ecoule = max(time.time() - depart, 0)
    reste = ecoule / fait * (tout - fait) if fait else 0
    if fait >= tout:
        duree = "dernière"
    elif reste < 90:
        duree = "presque fini"
    else:
        fin = datetime.now(timezone.utc) + timedelta(seconds=reste)
        heure = fin.astimezone(PARIS).strftime("%H:%M") + ", heure de Paris" if PARIS else fin.strftime("%H:%M UTC")
        duree = f"encore environ {round(reste / 60)} min (fin vers {heure})"
    liste = os.environ.get("AVANCEMENT_LISTE")
    morceaux = [f"▶ {unite} {fait}/{tout} ({round(100 * fait / tout) if tout else 100} %)"]
    if liste:
        morceaux.append(f"liste {liste}")
    if nom:
        morceaux.append(nom)
    morceaux.append(duree)
    print(" — ".join(morceaux), flush=True)
