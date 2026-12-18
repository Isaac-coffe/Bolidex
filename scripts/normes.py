#!/usr/bin/env python3
"""Normes communes des fiches : transmission et boîte écrites partout de la même façon.

Utilisé par le robot de données (scripts/fiches.py) avant d'écrire une carte,
et par la vérification des cartes (python scripts/normes.py) qui liste ce qui sort de la norme.

Transmission : uniquement « Propulsion », « Traction », « Intégrale », ou plusieurs reliés par « ou »
(« Propulsion ou intégrale » = un modèle décliné dans les deux). Ce sont aussi les choix du filtre.
Boîte : « <type> <n> rapports », plusieurs reliés par « ou » (« Manuelle 6 rapports ou double embrayage 7 rapports »).
Types : manuelle, automatique, double embrayage, séquentielle, robotisée ; « Réducteur » pour l'électrique.
"""
import json
import re
import sys
from pathlib import Path

TRANSMISSIONS = ("Propulsion", "Traction", "Intégrale")
MOTIFS_TRANS = (
    ("Propulsion", r"propulsion|roues? arri[eè]re|rear[- ]wheel|\brwd\b"),
    ("Traction", r"\btraction\b|roues? avant|front[- ]wheel|\bfwd\b"),
    ("Intégrale", r"int[ée]grale|4\s*x\s*4|quatre roues|all[- ]wheel|four[- ]wheel|\bawd\b|\b4wd\b"),
)
TYPES_BOITE = (  # du plus précis au plus général
    ("double embrayage", r"double[- ]embrayage|dual[- ]clutch|\bpdk\b|\bedc\b|\bdsg\b"),
    ("séquentielle", r"s[ée]quentiel|sequential"),
    ("robotisée", r"robotis"),
    ("automatique", r"automati|tiptronic|semi[- ]auto"),
    ("manuelle", r"manuel|manual"),
)
FORME_TRANS = re.compile(r"^(Propulsion|Traction|Intégrale)( ou (propulsion|traction|intégrale))*$")
FORME_BOITE = re.compile(r"^(Réducteur|Aucune.*|((Manuelle|Automatique|Double embrayage|Séquentielle|Robotisée)"
                         r"( \d+( (ou|puis) \d+)* rapports)?)( ou (manuelle|automatique|double embrayage|séquentielle|robotisée)"
                         r"( \d+( (ou|puis) \d+)* rapports)?)*)$")


def categories_transmission(texte):
    """Les catégories du filtre auxquelles appartient une transmission écrite librement."""
    t = (texte or "").lower()
    return [nom for nom, motif in MOTIFS_TRANS if re.search(motif, t)]


def transmission(texte):
    """« propulsion, intégrale avec l'électrique » → « Propulsion ou intégrale » ; vide si rien de reconnu."""
    cats = categories_transmission(texte)
    return " ou ".join(c if i == 0 else c.lower() for i, c in enumerate(cats))


def boite(texte):
    """« 5 rapports Getrag G50 manuelle ; 4 rapports Tiptronic » → « Manuelle 5 rapports ou automatique 4 rapports ».

    Vide si le texte ne parle pas d'une boîte (par exemple une transmission écrite au mauvais endroit)."""
    t = (texte or "").lower()
    if re.search(r"r[ée]ducteur|single[- ]speed|1 rapport\b", t):
        return "Réducteur"
    morceaux = [m for m in re.split(r"[;/]| ou | or |,", t) if m.strip()]
    vus = []
    for morceau in morceaux:
        genre = next((nom for nom, motif in TYPES_BOITE if re.search(motif, morceau)), None)
        nombres = re.findall(r"\b([2-9]|10)\b(?=[^;]*?(?:rapports?|vitesses?|speed|gears?|\b))", morceau)
        if not genre and not nombres:
            continue
        if not genre:
            genre = vus[-1][0] if vus else "manuelle"
        n = sorted({int(x) for x in nombres})
        if vus and vus[-1][0] == genre and not vus[-1][1]:
            vus[-1] = (genre, n)
        elif vus and vus[-1][0] == genre:
            vus[-1] = (genre, sorted(set(vus[-1][1]) | set(n)))
        else:
            vus.append((genre, n))
    if not vus:
        return ""
    parts = []
    for genre, n in vus:
        bout = genre + (" " + " ou ".join(map(str, n)) + " rapports" if n else "")
        parts.append(bout)
    texte = " ou ".join(parts)
    return texte[0].upper() + texte[1:]


def hors_norme(cartes):
    """Cartes dont la transmission ou la boîte ne suit pas la norme."""
    out = []
    for c in cartes:
        for cle, forme in (("trans", FORME_TRANS), ("boite", FORME_BOITE)):
            v = c.get(cle) or ""
            if v and not forme.match(v):
                out.append((c["id"], cle, v))
    return out


if __name__ == "__main__":
    cartes = json.loads((Path(__file__).resolve().parent.parent / "data" / "cartes.json").read_text(encoding="utf-8"))
    fautes = hors_norme(cartes)
    for cid, cle, v in fautes:
        print(f"{cid} · {cle} : {v}")
    print(f"{len(fautes)} valeur(s) hors norme")
    sys.exit(1 if fautes else 0)
