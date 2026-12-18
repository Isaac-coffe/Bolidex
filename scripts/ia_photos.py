#!/usr/bin/env python3
"""Juge une photo de voiture avec un détecteur d'objets (YOLOv8, modèle libre).

Note de 0 à 100 et raisons en français :
- la voiture doit être grande dans l'image et entière ;
- personne ni objet sur la voiture (sinon la photo est écartée) ;
- peu de monde et peu d'autres véhicules dans le décor ;
- bonus pour les photos labellisées « de qualité » par Wikimedia Commons.

Le détecteur ne connaît pas les poteaux, cordes ou barrières de musée :
ces cas restent à repérer dans la page de choix.
"""
import sys

VEHICULES = {2: "voiture", 5: "bus", 7: "camion"}
GENANTS = {0: "personne", 1: "vélo", 3: "moto", 9: "feu", 11: "panneau", 13: "banc", 24: "sac à dos",
           26: "sac", 28: "valise", 39: "bouteille", 41: "tasse", 56: "chaise", 58: "plante", 60: "table", 67: "téléphone"}
_model = None


def model():
    global _model
    if _model is None:
        from ultralytics import YOLO
        _model = YOLO("yolov8s.pt")
    return _model


def _inter(a, b):
    x1, y1, x2, y2 = max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])
    return max(0.0, x2 - x1) * max(0.0, y2 - y1)


def _area(b):
    return max(0.0, b[2] - b[0]) * max(0.0, b[3] - b[1])


def noter(path, qualite=False, largeur_origine=None):
    """Renvoie {"note", "raisons", "boite"} pour l'image du fichier `path`."""
    r = model()(str(path), verbose=False, conf=0.25)[0]
    H, W = r.orig_shape
    boxes = [(int(c), float(p), [float(v) for v in xyxy]) for c, p, xyxy in zip(r.boxes.cls, r.boxes.conf, r.boxes.xyxy)]
    cars = [b for b in boxes if b[0] in VEHICULES and b[1] > 0.35]
    if not cars:
        return {"note": 0, "raisons": ["aucune voiture détectée"], "boite": None}
    car = max(cars, key=lambda b: _area(b[2]))[2]
    car_area = _area(car)
    score, raisons = 50, []

    part = car_area / (W * H)
    if part < 0.12:
        score -= 25; raisons.append("voiture trop petite")
    elif part < 0.25:
        score -= 8; raisons.append("voiture un peu petite")
    else:
        score += 10

    m = 0.01
    coupee = [c for c, v in (("gauche", car[0] < W * m), ("droite", car[2] > W * (1 - m)),
                             ("haut", car[1] < H * m), ("bas", car[3] > H * (1 - m))) if v]
    if coupee:
        score -= 10 * len(coupee); raisons.append("voiture coupée (" + ", ".join(coupee) + ")")

    autres = [b for b in cars if b[2] is not car and _inter(b[2], car) < 0.9 * _area(b[2])]
    if len(autres) >= 2:
        score -= 10; raisons.append(f"{len(autres)} autres véhicules")

    genants = [b for b in boxes if b[0] in GENANTS and b[1] > 0.3]
    devant = [b for b in genants if _inter(b[2], car) / car_area > 0.02]
    # Les spectateurs minuscules au loin (tribunes, bord de piste) comptent peu.
    proches = [b for b in genants if b[0] == 0 and b not in devant and _area(b[2]) / (W * H) > 0.01]
    if devant:
        score -= 35; raisons.append("sur la voiture : " + ", ".join(sorted({GENANTS[b[0]] for b in devant})))
    elif proches:
        score -= 10 + min(15, 5 * len(proches)); raisons.append(f"{len(proches)} personne(s) dans le décor")
    else:
        score += 15; raisons.append("décor sans personne")

    if qualite:
        score += 20; raisons.append("label qualité Wikimedia")
    if largeur_origine and largeur_origine < 1200:
        score -= 10; raisons.append("petite résolution")
    return {"note": max(0, min(100, score)), "raisons": raisons, "boite": [round(v) for v in car]}


if __name__ == "__main__":
    for p in sys.argv[1:]:
        n = noter(p)
        print(p.rsplit("/", 1)[-1], n["note"], "·", " ; ".join(n["raisons"]))
