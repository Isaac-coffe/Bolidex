"""Sonde du robot Fiches techniques (Claude, IA, 23/12/2026) : montre où sont les chiffres dans les articles
Wikipédia de quelques cartes italiennes, pour corriger la lecture. Ne modifie rien."""
import re
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import recuperer as R  # noqa: E402

PAGES = [("it", "Lamborghini Countach"), ("en", "Lamborghini Countach"), ("fr", "Lamborghini Countach"),
         ("it", "Lamborghini Diablo"), ("en", "Lamborghini Diablo"), ("it", "Alfa Romeo 156"),
         ("en", "Alfa Romeo 156"), ("fr", "Alfa Romeo 156"), ("it", "Fiat Punto"), ("it", "Lancia Delta"),
         ("it", "Maserati Bora"), ("en", "Maserati Bora")]
MOTS = re.compile(r"potenza|power|puissance|velocit|top.?speed|vitesse|peso|weight|poids|masse|coppia|torque|couple"
                  r"|esemplari|units|production", re.I)
for langue, titre in PAGES:
    data = R.get_json(f"https://{langue}.wikipedia.org/w/api.php", {
        "action": "parse", "page": titre, "prop": "wikitext", "redirects": 1, "format": "json"})
    t = data.get("parse", {}).get("wikitext", {}).get("*", "")
    print(f"\n===== {langue} {titre} : {len(t)} caractères")
    modeles = sorted({m.strip() for m in re.findall(r"\{\{\s*([^|}\n]+)", t)})
    print("MODÈLES :", ", ".join(modeles)[:1500])
    sec0 = t.split("\n==", 1)[0]
    print("SECTION 0 (début) :")
    print(sec0[:1800])
    print("LIGNES AVEC CHIFFRES TECHNIQUES (hors section 0) :")
    n = 0
    for ligne in t[len(sec0):].split("\n"):
        if MOTS.search(ligne) and re.search(r"\d", ligne) and n < 30:
            print("  |", ligne[:220]); n += 1
