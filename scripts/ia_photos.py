#!/usr/bin/env python3
"""IA des photos de voitures : note une photo, puis la prépare pour la carte.

Notation (0 à 100), critères tirés des retours d'Isaac :
- photo d'époque en noir et blanc : bonus pour une voiture d'avant 1970, malus après ;
- fond blanc uni (effet catalogue ou jouet) : malus ;
- angle de vue : trois-quarts avant idéal, profil correct, de dos ou gros plan pénalisés
  (modèle image-texte CLIP, s'il est disponible) ;
- voiture nette sur fond flou (photo de course, bokeh) et bon contraste avec le fond ;
- voiture entière : coupée à gauche ou à droite = forte pénalité ;
- rien ni personne sur la voiture ; quelques personnes au loin passent, elles seront floutées ;
- une voiture petite mais bien définie n'est pas un défaut : elle sera recadrée ;
- bonus si Wikimedia la classe « image de qualité ».

Préparation (`preparer`) : floute les personnes de l'arrière-plan qui ne touchent pas la voiture,
puis recadre la photo au format de la carte, centrée sur la voiture.
"""
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

VEHICULES = {2: "voiture", 5: "bus", 7: "camion"}
GENANTS = {0: "personne", 1: "vélo", 3: "moto", 9: "feu", 11: "panneau", 13: "banc", 24: "sac à dos",
           26: "sac", 28: "valise", 39: "bouteille", 41: "tasse", 56: "chaise", 58: "plante", 60: "table", 67: "téléphone"}
RATIO_CARTE = 330 / 204  # format de la photo sur la carte

ANGLES = [  # (description, points)
    ("a photo of a car seen from the front three-quarter angle", 18),
    ("a photo of a car seen from the side, in profile", 4),
    ("a photo of a car seen straight from the front", -4),
    ("a photo of a car seen from the rear three-quarter angle", -22),
    ("a photo of a car seen from behind", -35),
    ("a close-up photo of a detail of a car, like a wheel or a headlight", -35),
]
CONTEXTES = [
    ("a professional photo of a car driving on a race track", 10),
    # Fond studio uni : plus de bonus (retour d'Isaac : « on dirait un catalogue de jouets »).
    ("a professional studio photo of a car on a plain white background", 0),
    ("a photo of a car displayed in a museum or an exhibition hall", 5),
    ("a photo of a car parked outdoors in nice scenery", 4),
    ("a photo of a car at a crowded motor show", -8),
    ("a photo of a car in a parking lot", -6),
    ("a photo of a dirty or damaged car", -10),
]

_yolo = None
_clip = None


def yolo():
    global _yolo
    if _yolo is None:
        from ultralytics import YOLO
        _yolo = YOLO("yolov8s-seg.pt")
    return _yolo


def clip():
    """Charge CLIP une fois ; renvoie None s'il n'est pas disponible (la note se passe alors de l'angle)."""
    global _clip
    if _clip is None:
        try:
            import open_clip
            import torch
            model, _, pre = open_clip.create_model_and_transforms("ViT-B-32", pretrained="laion2b_s34b_b79k")
            tok = open_clip.get_tokenizer("ViT-B-32")
            model.eval()
            with torch.no_grad():
                feats = []
                for groupe in (ANGLES, CONTEXTES):
                    t = model.encode_text(tok([d for d, _ in groupe]))
                    feats.append(t / t.norm(dim=-1, keepdim=True))
            _clip = (model, pre, feats, torch)
        except Exception as error:  # pas de réseau vers les poids, etc.
            print(f"CLIP indisponible, angle non évalué : {error}", file=sys.stderr)
            _clip = False
    return _clip or None


def _area(b):
    return max(0.0, b[2] - b[0]) * max(0.0, b[3] - b[1])


def _inter(a, b):
    return _area([max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])])


def est_devant(o, car):
    """Un gêneur est devant la voiture s'il la chevauche ET descend jusqu'à son bas de caisse.
    Une personne derrière (cachée en partie) ou le pilote dans l'habitacle ne compte pas."""
    if _inter(o["boite"], car) / _area(car) <= 0.02:
        return False
    return o["boite"][3] > car[1] + 0.75 * (car[3] - car[1])


def _lab(img):
    """Image en L*a*b* avec a et b signés (0 = gris). Pillow range a et b dans des octets non signés
    (-1 devient 255) : sans cette conversion, verts et bleus paraissaient très colorés et le gris
    d'une photo noir et blanc aussi. Corrigé par Claude (IA)."""
    brut = np.asarray(img.convert("RGB").convert("LAB"))
    lab = brut.astype(np.float32)
    lab[:, :, 1:] = brut[:, :, 1:].view(np.int8).astype(np.float32)
    return lab


def masque_voiture(voiture, W, H):
    """Masque (0/1) de la voiture principale, ou None si YOLO n'en a pas donné le contour."""
    if not voiture or voiture.get("masque") is None or len(voiture["masque"]) <= 2:
        return None
    calque = Image.new("L", (W, H), 0)
    ImageDraw.Draw(calque).polygon([tuple(pt) for pt in voiture["masque"]], fill=1)
    return np.asarray(calque)


def est_pilote(o, car, cm=None):
    """Personne qui chevauche nettement la voiture : le pilote (sa tête dépasse souvent du cockpit
    d'une voiture ouverte). Avant, il fallait 80 % de chevauchement et le visage du pilote d'une
    125 F1 était flouté à tort."""
    x0, y0, x1, y1 = o["boite"]
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    centre_dans = car[0] <= cx <= car[2] and car[1] <= cy <= car[3]
    # Le centre de la personne doit être dans la voiture : sinon c'est un passant derrière elle
    # (sur la Dino 246, des passants debout derrière le toit n'étaient plus floutés).
    if not (centre_dans and _inter(o["boite"], car) > 0.3 * _area(o["boite"])):
        return False
    # Un vrai pilote est entouré par la carrosserie (l'habitacle remplit une bonne partie de son cadre :
    # 25 à 30 % sur les 125 F1 et 375 F1). Un spectateur debout derrière une voiture qui remplit la photo
    # n'a presque pas de voiture dans son cadre (0 à 12 % sur l'A441 et l'Alpenglow), il doit être flouté.
    # Ajouté par Claude (IA), décembre 2026.
    if cm is not None:
        x0, y0, x1, y1 = (int(round(v)) for v in o["boite"])
        zone = cm[max(0, y0):max(0, y1), max(0, x0):max(0, x1)]
        return zone.size > 0 and zone.mean() >= 0.18
    return True


def analyser(path):
    """Détecte la voiture principale, les gêneurs et leurs contours."""
    img = Image.open(path).convert("RGB")
    r = yolo()(np.asarray(img)[:, :, ::-1], verbose=False, conf=0.2)[0]
    H, W = r.orig_shape
    objets = []
    masques = r.masks.xy if r.masks is not None else [None] * len(r.boxes)  # contours en pixels de l'image
    for c, p, xyxy, m in zip(r.boxes.cls, r.boxes.conf, r.boxes.xyxy, masques):
        objets.append({"classe": int(c), "conf": float(p), "boite": [float(v) for v in xyxy], "masque": m})
    voitures = [o for o in objets if o["classe"] in VEHICULES and o["conf"] > 0.25]
    voiture = max(voitures, key=lambda o: _area(o["boite"])) if voitures else None
    return img, W, H, objets, voitures, voiture


def _nettete(gris, zone):
    x0, y0, x1, y1 = [int(v) for v in zone]
    bloc = gris[max(0, y0):y1, max(0, x0):x1]
    if bloc.shape[0] < 8 or bloc.shape[1] < 8:
        return 0.0
    lap = np.abs(4 * bloc[1:-1, 1:-1] - bloc[:-2, 1:-1] - bloc[2:, 1:-1] - bloc[1:-1, :-2] - bloc[1:-1, 2:])
    return float(lap.var())


def _angle_contexte(img):
    try:
        return _angle_contexte_clip(img)
    except Exception as error:
        print(f"Angle non évalué : {error}", file=sys.stderr)
        return None


def _angle_contexte_clip(img):
    c = clip()
    if not c:
        return None
    model, pre, feats, torch = c
    with torch.no_grad():
        f = model.encode_image(pre(img).unsqueeze(0))
        f = f / f.norm(dim=-1, keepdim=True)
        res = []
        for groupe, t in zip((ANGLES, CONTEXTES), feats):
            p = (100 * f @ t.T).softmax(dim=-1)[0].tolist()
            res.append((sum(pi * pts for pi, (_, pts) in zip(p, groupe)), groupe[int(np.argmax(p))][0], max(p)))
    return res


def noter(path, qualite=False, largeur_origine=None, annee=None):
    img, W, H, objets, voitures, voiture = analyser(path)
    if not voiture:
        return {"note": 0, "raisons": ["aucune voiture détectée"], "boite": None}
    car = voiture["boite"]
    score, raisons = 50, []
    echelle = (largeur_origine or W) / W

    # Taille : une voiture petite mais bien définie sera recadrée.
    largeur_px = (car[2] - car[0]) * echelle
    part = _area(car) / (W * H)
    if largeur_origine and largeur_px < 700:
        score -= 15; raisons.append("voiture trop petite pour être recadrée")
    elif part > 0.25:
        score += 5

    # Voiture entière ?
    m = 0.01
    g, d = car[0] < W * m, car[2] > W * (1 - m)
    h, b = car[1] < H * m, car[3] > H * (1 - m)
    if (car[2] - car[0]) > 0.97 * W and (car[3] - car[1]) > 0.9 * H:
        score -= 40; raisons.append("gros plan, voiture pas entière")
    else:
        coupe = 25 * (g + d) + 10 * h + 15 * b
        if coupe:
            score -= coupe
            raisons.append("voiture coupée (" + ", ".join(n for n, v in (("gauche", g), ("droite", d), ("haut", h), ("bas", b)) if v) + ")")

    # Voiture encore entière une fois recadrée au format de la carte ?
    perdu_l, perdu_h = perte_au_recadrage(W, H, car)
    if perdu_l > 0.03 or perdu_h > 0.05:
        malus = min(45, round(120 * perdu_l + 80 * perdu_h))
        score -= malus
        raisons.append(f"voiture coupée une fois au format de la carte ({round(100 * max(perdu_l, perdu_h))} %)")

    # Autres véhicules, voitures qui se chevauchent.
    def meme_voiture(o):  # le détecteur donne parfois deux boîtes pour la même voiture
        i = _inter(o["boite"], car)
        return i > 0.85 * _area(o["boite"]) or i / (_area(o["boite"]) + car_area - i) > 0.5
    car_area = _area(car)
    autres = [o for o in voitures if o is not voiture and not meme_voiture(o)]
    devant_auto = [o for o in autres if _inter(o["boite"], car) > 0.1 * _area(o["boite"])
                   and o["boite"][3] >= car[3] - 0.05 * (car[3] - car[1])]
    if devant_auto:
        # Une autre voiture au premier plan : la photo est écartée, même si la bonne voiture est derrière.
        score -= 60; raisons.append("autre voiture au premier plan")
    elif any(0.25 * _area(o["boite"]) < _inter(o["boite"], car) and _area(o["boite"]) > 0.2 * car_area for o in autres):
        score -= 15; raisons.append("autre voiture collée à la voiture")
    elif len(autres) >= 2:
        score -= 8; raisons.append(f"{len(autres)} autres véhicules")

    # Gêneurs sur la voiture, personnes au loin (floutées ensuite).
    genants = [o for o in objets if o["classe"] in GENANTS and o["conf"] > 0.3]
    devant = [o for o in genants if est_devant(o, car)]
    cm = masque_voiture(voiture, W, H)
    loin = [o for o in genants if o["classe"] == 0 and o not in devant
            and not est_pilote(o, car, cm)]  # le pilote dans l'habitacle ne compte pas
    if devant:
        score -= 35; raisons.append("sur la voiture : " + ", ".join(sorted({GENANTS[o["classe"]] for o in devant})))
    elif len(loin) > 5:
        score -= 10; raisons.append(f"{len(loin)} personnes au fond (floutées)")
    elif loin:
        score -= 3; raisons.append(f"{len(loin)} personne(s) au fond (floutées)")
    else:
        score += 8; raisons.append("décor sans personne")

    # Netteté de la voiture face au fond, et contraste de couleurs.
    gris = np.asarray(img.convert("L"), dtype=np.float32)
    n_car = _nettete(gris, car)
    fond = [_nettete(gris, z) for z in ([0, 0, W, car[1]], [0, car[3], W, H], [0, 0, car[0], H], [car[2], 0, W, H])]
    fond = [v for v in fond if v > 0]
    if fond and n_car > 0:
        ratio = n_car / (np.median(fond) + 1e-6)
        if ratio > 3:
            score += 15; raisons.append("voiture nette sur fond flou")
        elif ratio > 1.8:
            score += 7; raisons.append("fond plus doux que la voiture")
    lab = _lab(img)
    x0, y0, x1, y1 = [int(v) for v in car]
    cw, ch = x1 - x0, y1 - y0
    coeur = lab[y0 + ch // 5:y1 - ch // 5, x0 + cw // 5:x1 - cw // 5].reshape(-1, 3)
    mx, my = int(cw * 0.25), int(ch * 0.25)
    autour = np.concatenate([lab[max(0, y0 - my):y0, max(0, x0 - mx):x1 + mx].reshape(-1, 3),
                             lab[y1:y1 + my, max(0, x0 - mx):x1 + mx].reshape(-1, 3),
                             lab[y0:y1, max(0, x0 - mx):x0].reshape(-1, 3),
                             lab[y0:y1, x1:x1 + mx].reshape(-1, 3)])
    # Photo en noir et blanc (ou presque sans couleur) : le contraste de couleurs n'a pas de sens.
    # Retour d'Isaac : une voiture ancienne est souvent mieux représentée par une photo d'époque.
    chroma = float(np.mean(np.abs(lab[:, :, 1:])))
    noir_blanc = chroma < 4
    if noir_blanc:
        if annee and annee < 1970:
            score += 10; raisons.append("photo d'époque en noir et blanc")
        else:
            score -= 10; raisons.append("noir et blanc pour une voiture récente")
    elif len(coeur) and len(autour):
        ecart = float(np.linalg.norm(np.median(coeur, 0) - np.median(autour, 0)))
        if ecart > 45:
            score += 8; raisons.append("bon contraste avec le fond")
        elif ecart < 15:
            score -= 8; raisons.append("peu de contraste avec le fond")
    # Fond uni très clair : effet catalogue ou voiture-jouet (retour d'Isaac sur la 156 F1 et la 333 SP).
    if len(autour):
        clair, ecart_type = float(np.mean(autour[:, 0])), float(np.std(autour[:, 0]))
        if ecart_type < 25 and clair > 170:
            score -= 15; raisons.append("fond blanc uni, effet catalogue")
        elif ecart_type < 8:
            score -= 6; raisons.append("fond trop uni")

    # Angle de vue et contexte (CLIP).
    ac = _angle_contexte(img.crop((max(0, x0 - mx), max(0, y0 - my), min(W, x1 + mx), min(H, y1 + my))))
    if ac:
        (pa, angle, _), (pc, ctx, _) = ac
        score += round(pa + pc)
        noms = {ANGLES[0][0]: "trois-quarts avant", ANGLES[1][0]: "profil", ANGLES[2][0]: "de face",
                ANGLES[3][0]: "trois-quarts arrière", ANGLES[4][0]: "de dos", ANGLES[5][0]: "gros plan"}
        raisons.append("vue " + noms[angle])
        ctxs = {CONTEXTES[0][0]: "sur circuit", CONTEXTES[1][0]: "fond studio", CONTEXTES[2][0]: "musée ou exposition",
                CONTEXTES[3][0]: "beau décor", CONTEXTES[4][0]: "salon bondé", CONTEXTES[5][0]: "parking",
                CONTEXTES[6][0]: "voiture sale ou abîmée"}
        raisons.append(ctxs[ctx])

    if qualite:
        score += 10; raisons.append("label qualité Wikimedia")
    if largeur_origine and largeur_origine < 1200:
        score -= 10; raisons.append("petite résolution")
    return {"note": max(0, min(100, int(round(score)))), "raisons": raisons, "boite": [round(v) for v in car]}


def empreinte(path):
    """Empreinte visuelle (64 bits, en hexadécimal) : deux photos presque identiques ont des empreintes proches."""
    img = Image.open(path).convert("L").resize((9, 8), Image.LANCZOS)
    px = np.asarray(img, dtype=np.int16)
    bits = (px[:, 1:] > px[:, :-1]).flatten()
    return f"{int(''.join('1' if b else '0' for b in bits), 2):016x}"


def distance(a, b):
    """Nombre de bits différents entre deux empreintes (0 = identiques, moins de 10 = même photo)."""
    return bin(int(a, 16) ^ int(b, 16)).count("1")


def encoder_noms(noms):
    """Prépare les descriptions de tous les modèles de la marque pour la vérification du modèle."""
    c = clip()
    if not c:
        return None
    model, _, _, torch = c
    import open_clip
    tok = open_clip.get_tokenizer("ViT-B-32")
    with torch.no_grad():
        t = model.encode_text(tok([f"a photo of a {n}" for n in noms]))
        return t / t.norm(dim=-1, keepdim=True)


def modele_probable(path, boite, feats_noms):
    """Probabilités que la voiture de la photo soit chacun des modèles de la liste."""
    c = clip()
    if not c or feats_noms is None:
        return None
    model, pre, _, torch = c
    img = Image.open(path).convert("RGB")
    if boite:
        img = img.crop(tuple(boite))
    with torch.no_grad():
        f = model.encode_image(pre(img).unsqueeze(0))
        f = f / f.norm(dim=-1, keepdim=True)
        return (100 * f @ feats_noms.T).softmax(dim=-1)[0].tolist()


def fenetre(W, H, car):
    """Cadre final au format de la carte : la voiture occupe environ 78 % de la largeur."""
    cx, cy = (car[0] + car[2]) / 2, (car[1] + car[3]) / 2
    cw = max((car[2] - car[0]) / 0.78, (car[3] - car[1]) / 0.70 * RATIO_CARTE, 600)
    cw = min(cw, W, H * RATIO_CARTE)
    chh = cw / RATIO_CARTE
    x0 = min(max(0, cx - cw / 2), W - cw)
    y0 = min(max(0, cy - chh / 2 - 0.04 * chh), H - chh)
    return x0, y0, x0 + cw, y0 + chh


def perte_au_recadrage(W, H, car):
    """Part de la voiture (en largeur et en hauteur) qui sortirait du cadre de la carte."""
    x0, y0, x1, y1 = fenetre(W, H, car)
    lw, lh = car[2] - car[0], car[3] - car[1]
    perdu_l = (max(0, x0 - car[0]) + max(0, car[2] - x1)) / lw if lw else 0
    perdu_h = (max(0, y0 - car[1]) + max(0, car[3] - y1)) / lh if lh else 0
    return perdu_l, perdu_h


def agrandir_fond(img, W, H, car, marge_max=0.10):
    """Prolonge le fond (bords étirés puis floutés) pour que toute la voiture tienne au format carte.

    On n'ajoute au plus que marge_max de la hauteur (ou de la largeur) de chaque côté : au-delà,
    le faux fond se verrait. Renvoie l'image, ses nouvelles dimensions et la boîte décalée."""
    perdu_l, perdu_h = perte_au_recadrage(W, H, car)
    # Seulement si la voiture serait vraiment coupée (plus de 8 %) : pour un petit bout de pare-chocs,
    # les bandes de fond ajoutées se voient plus que la coupe (vu sur les Renault, décembre 2026).
    if perdu_l < 0.08 and perdu_h < 0.08:
        return img, W, H, car
    lw, lh = car[2] - car[0], car[3] - car[1]
    cw = max(lw / 0.92, lh / 0.85 * RATIO_CARTE)  # cadre qui montre toute la voiture, avec juste un peu d'air
    haut = bas = gauche = droite = 0
    if H * RATIO_CARTE < min(cw, W):  # trop basse : on ajoute du fond en haut et en bas
        manque = min(min(cw, W) / RATIO_CARTE - H, 2 * marge_max * H)
        cy = (car[1] + car[3]) / 2
        haut = int(max(0, min(manque, manque / 2 + (H / 2 - cy))))
        bas = int(max(0, manque - haut))
        # Voiture déjà coupée en haut (ou en bas) : tout le fond ajouté va de l'autre côté, pour
        # au moins ne pas lui couper l'avant et l'arrière.
        if car[1] < 0.01 * H:
            haut, bas = 0, int(manque) if car[3] < 0.99 * H else 0
        elif car[3] > 0.99 * H:
            haut, bas = int(manque), 0
    H2 = H + haut + bas
    if cw > W and H2 * RATIO_CARTE > W:  # trop étroite : on ajoute du fond sur les côtés
        manque = min(min(cw, H2 * RATIO_CARTE) - W, 2 * marge_max * W)
        cx = (car[0] + car[2]) / 2
        gauche = int(max(0, min(manque, manque / 2 + (W / 2 - cx))))
        droite = int(max(0, manque - gauche))
        if car[0] < 0.01 * W:  # voiture déjà coupée à gauche : le fond va à droite
            gauche, droite = 0, int(manque) if car[2] < 0.99 * W else 0
        elif car[2] > 0.99 * W:
            gauche, droite = int(manque), 0
    if not (haut or bas or gauche or droite):
        return img, W, H, car
    a = np.asarray(img)
    # On étire le dernier rang de pixels, puis on le floute très fort : une couleur de fond douce,
    # sans rayures. (Un miroir recopiait la voiture elle-même quand elle était près du bord.)
    # Mais on préfère recopier en miroir la bande de fond voisine (sol, mur) qui ne contient pas la
    # voiture, répétée si besoin : la texture continue et le raccord ne se voit presque pas.
    def bande(morceau, n, vers_haut):
        if len(morceau) < 6:
            return None
        sortie, sens = [], True
        while sum(len(m) for m in sortie) < n:
            sortie.append(morceau[::-1] if sens else morceau)
            sens = not sens
        b = np.concatenate(sortie, 0)[:n]
        return b[::-1] if vers_haut else b
    miroir = True
    if haut:
        h_ = bande(a[:max(0, int(car[1]) - 2)], haut, True)
        miroir &= h_ is not None
    if bas:
        b_ = bande(a[min(H, int(car[3]) + 2):][::-1], bas, False)
        miroir &= b_ is not None
    if miroir and not (gauche or droite):
        a = np.concatenate([x for x in (h_ if haut else None, a, b_ if bas else None) if x is not None], 0)
    else:
        miroir = False
        a = np.pad(a, ((haut, bas), (gauche, droite), (0, 0)), mode="edge")
    neuf = Image.fromarray(a)
    # Les bandes ajoutées sont floutées, avec un fondu vers la vraie photo.
    flou = neuf.filter(ImageFilter.GaussianBlur(max(4, max(W, H) / 160) if miroir else max(10, max(W, H) / 22)))
    alpha = np.zeros(a.shape[:2], dtype=np.float32)
    fondu = max(8, int(min(W, H) * 0.04))
    if haut:
        alpha[:haut] = 1
        alpha[haut:haut + fondu] = np.linspace(1, 0, fondu)[:, None][:alpha[haut:haut + fondu].shape[0]]
    if bas:
        alpha[-bas:] = 1
        z = alpha[-bas - fondu:-bas]
        alpha[-bas - fondu:-bas] = np.maximum(z, np.linspace(0, 1, fondu)[:, None][:z.shape[0]])
    if gauche:
        alpha[:, :gauche] = 1
        alpha[:, gauche:gauche + fondu] = np.linspace(1, 0, fondu)[None, :][:, :alpha[:, gauche:gauche + fondu].shape[1]]
    if droite:
        alpha[:, -droite:] = 1
        z = alpha[:, -droite - fondu:-droite]
        alpha[:, -droite - fondu:-droite] = np.maximum(z, np.linspace(0, 1, fondu)[None, :][:, :z.shape[1]])
    m = alpha[..., None]
    grain = np.random.default_rng(1).normal(0, 3.5, alpha.shape)[..., None] * m
    sortie = np.asarray(neuf, dtype=np.float32) * (1 - m) + np.asarray(flou, dtype=np.float32) * m + grain
    car = [car[0] + gauche, car[1] + haut, car[2] + gauche, car[3] + haut]
    return Image.fromarray(np.clip(sortie, 0, 255).astype("uint8")), a.shape[1], a.shape[0], car


PART_VOITURE = {}  # {fichier préparé : part de la photo occupée par la voiture reconnue}
PART_DOUTEUSE = 0.06  # en dessous, le robot a sans doute pris une voiture du fond (Bugatti Type 23, 31/12/2026)


def photo_ancienne(img, annee=None):
    """Vraie pour une photo en noir et blanc ou sépia d'une voiture d'avant 1990 : la foule fait partie de l'image,
    on ne floute personne (demande d'Isaac, 02/01/2027, sur la Maserati 350S aux Mille Miglia 1956 ; Claude, IA).
    Une photo sépia a la même teinte partout : on mesure l'écart à la teinte médiane, en gardant les plus petites
    touches de couleur (99,5 %), pour ne pas confondre avec une voiture grise photographiée en couleurs."""
    if annee and annee >= 1990:
        return False
    petit = img.convert("RGB")
    petit.thumbnail((200, 200))
    ab = _lab(petit)[:, :, 1:]
    return float(np.percentile(np.linalg.norm(ab - np.median(ab, axis=(0, 1)), axis=2), 99.5)) < 8


def preparer(src, dest, largeur_max=1200, entier=False, annee=None):
    """Floute les personnes du fond (sauf sur une photo ancienne) et recadre au format carte, centré sur la voiture.
    annee : année de début de la voiture.
    entier=True : garde toute la photo (seulement mise au format), quand le robot se trompe de voiture (Claude, IA)."""
    img, W, H, objets, voitures, voiture = analyser(src)
    PART_VOITURE[Path(dest).stem] = 1.0 if entier or not voiture else _area(voiture["boite"]) / (W * H)
    if entier:
        voiture = {"boite": [0, 0, W, H], "masque": None}
    if voiture:
        car = voiture["boite"]
        # 1. Flou des personnes qui ne touchent pas la voiture.
        # Retours d'Isaac (décembre 2026) : l'ancien flou faisait « coup de pinceau sous Paint »,
        # puis le flou des têtes seules restait trop fort et trop contrasté avec le fond.
        # Maintenant : un flou léger sur toute la silhouette (on regarde la voiture, pas la chemise
        # des gens), un peu plus marqué sur la tête, juste assez pour qu'on ne reconnaisse pas
        # le visage. Les bords sont très progressifs et un léger grain est remis par-dessus.
        # (Claude, IA — fonction preparer de scripts/ia_photos.py.)
        protege = None
        if voiture["masque"] is not None and len(voiture["masque"]) > 2:  # on ne floute jamais la voiture
            calque = Image.new("L", (W, H), 0)
            ImageDraw.Draw(calque).polygon([tuple(pt) for pt in voiture["masque"]], fill=255)
            protege = np.asarray(calque.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(3)), dtype=np.float32) / 255
        # Le flou est léger : on peut flouter aussi les personnes collées à la voiture
        # (la voiture est protégée). Jamais le pilote.
        cm = masque_voiture(voiture, W, H)
        gens = [] if photo_ancienne(img, annee) else [o for o in objets if o["classe"] == 0 and o["masque"] is not None and len(o["masque"]) > 2
                and not est_pilote(o, car, cm)]
        sortie = np.asarray(img, dtype=np.float32).copy()
        for o in gens:
            x0, y0, x1, y1 = o["boite"]
            # Taille de la personne : sa hauteur, ou d'après sa largeur quand le bas du corps est caché
            # (derrière une voiture, seuls la tête et les épaules dépassent : sans ça, la zone de la tête
            # était trop petite et le visage restait net — retour d'Isaac sur l'A441).
            ph = max(12.0, y1 - y0, 2.5 * (x1 - x0))
            calque = Image.new("L", (W, H), 0)
            ImageDraw.Draw(calque).polygon([tuple(pt) for pt in o["masque"]], fill=255)
            plume = max(2.0, ph * 0.05)  # bord qui s'efface doucement
            corps = np.asarray(calque.filter(ImageFilter.MaxFilter(max(3, int(ph * 0.03) | 1)))
                               .filter(ImageFilter.GaussianBlur(plume)), dtype=np.float32) / 255
            tete = np.zeros((H, W), dtype=np.float32)
            ht0, ht1 = max(0, int(y0 - ph * 0.03)), min(H, int(y0 + ph * 0.22))
            tete[ht0:ht1, :] = 1
            tete = np.asarray(Image.fromarray((tete * corps * 255).astype("uint8"))
                              .filter(ImageFilter.GaussianBlur(plume)), dtype=np.float32) / 255
            tete = np.clip(tete * 1.5, 0, 1)
            if protege is not None:
                corps *= 1 - protege
                tete *= 1 - protege
            r_corps = min(max(1.2, ph / 110), W / 250)  # à peine flou : la silhouette se fond dans le fond
            r_tete = min(max(2.0, ph / 38), W / 110)  # le visage n'est plus reconnaissable
            m = int(plume * 3 + r_tete * 3)
            bx0, by0 = max(0, int(x0) - m), max(0, int(y0) - m)
            bx1, by1 = min(W, int(x1) + m), min(H, int(y1) + m)
            zone = img.crop((bx0, by0, bx1, by1))
            grain = np.random.default_rng(0).normal(0, 1.8, (by1 - by0, bx1 - bx0))[..., None]
            for rayon, alpha in ((r_corps, corps), (r_tete, tete)):
                flou = np.asarray(zone.filter(ImageFilter.GaussianBlur(rayon)), dtype=np.float32) + grain
                a = alpha[by0:by1, bx0:bx1, None]
                sortie[by0:by1, bx0:bx1] = sortie[by0:by1, bx0:bx1] * (1 - a) + flou * a
        if gens:
            img = Image.fromarray(np.clip(sortie, 0, 255).astype("uint8"))
        # 2. Recadrage : la voiture occupe environ 78 % de la largeur, au format de la carte.
        # Si la photo est trop étroite (ou trop basse) pour montrer toute la voiture au format de
        # la carte, on prolonge doucement le fond en haut et en bas (ou sur les côtés) au lieu de
        # couper la voiture — retour d'Isaac sur la FXX et la FXX K. (Claude, IA.)
        if not entier:
            img, W, H, car = agrandir_fond(img, W, H, car)
        img = img.crop(tuple(round(v) for v in fenetre(W, H, car)))
    return enregistrer(img, src, dest, largeur_max)


# Format des photos des cartes : WebP qualité 75, 1 200 pixels de large au plus.
# Décision d'Isaac (31/12/2026, sur comparaison ; avant : 85) : environ un tiers plus léger, sans perte visible,
# et 1 200 pixels gardent la photo nette même agrandie sur un iPhone ou une tablette. (Claude, IA.)
QUALITE_WEBP = 75


def enregistrer(img, src, dest, largeur_max=1200):
    """Enregistre la photo en WebP à côté de dest (extension .webp) et efface la photo brute.
    Renvoie le chemin du fichier WebP."""
    dest = Path(dest).with_suffix(".webp")
    img = img.convert("RGB")
    if img.width > largeur_max:
        img = img.resize((largeur_max, round(img.height * largeur_max / img.width)), Image.LANCZOS)
    img.save(dest, "WEBP", quality=QUALITE_WEBP, method=6)
    if Path(src).resolve() != dest.resolve():
        Path(src).unlink(missing_ok=True)
    return dest


def en_webp(src, largeur_max=1200):
    """Sans flou ni recadrage : réduit et convertit seulement (si la préparation a échoué)."""
    with Image.open(src) as img:
        img.load()
        return enregistrer(img, src, src, largeur_max)


if __name__ == "__main__":
    for p in sys.argv[1:]:
        n = noter(p)
        print(p.rsplit("/", 1)[-1], n["note"], "·", " ; ".join(n["raisons"]))


GENERATIONS = re.compile(r"(?<![\d.,])(356|550|901|911|912|914|924|928|930|944|959|964|968|986|987|993|996|997|"
                         r"981|982|991|992|970|971|955|957|958|9YA|9Y0|95B)(?![\d.,])", re.I)


def autre_generation(nom_fichier, card):
    """Le nom du fichier cite un code de génération différent de celui de la carte (« 992 » pour une 996)."""
    codes_carte = set(GENERATIONS.findall(" ".join(str(card.get(k) or "") for k in ("nom", "code", "modele", "id"))))
    codes_carte = {c.upper() for c in codes_carte} - {"911"}
    if not codes_carte:
        return None
    cites = {c.upper() for c in GENERATIONS.findall(nom_fichier)} - {"911"}
    autres = cites - codes_carte
    return sorted(autres)[0] if autres and not (cites & codes_carte) else None

