"""Dessine les 7 nouveaux fonds de cartes (Isaac Coffe et Claude, 29/12/2026).

Pionnières, Entre-deux-guerres, Après-guerre, Supercars, Hybrides, Succès commercial, Voiture mythique.
Descriptions : document « Bolidex – données et étapes », tableau des fonds. Chaque fond est dessiné en
double taille puis réduit (traits lisses), au format des autres fonds : 708 × 1108, JPEG, sombre et discret.

Lancer : python3 scripts/fonds_nouveaux.py [nom…]   (sans nom : les 7). Écrit dans fonds/.
Versions retenues (29/12/2026) : pionnieres v5, entredeuxguerres v3, apresguerre v5, supercars v5, hybrides v5,
succes v2, mythique v2. Les essais précédents sont gardés (fonctions *_v1… et docs/fonds-essais/).
"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 708, 1108
S = 2                      # dessin en double taille
WS, HS = W * S, H * S
DOSSIER = Path(__file__).resolve().parent.parent / "fonds"
rng = np.random.default_rng(1929)


def fond_uni(rgb):
    return np.ones((HS, WS, 3), np.float32) * np.array(rgb, np.float32)


def grain(img, force):
    return img + rng.normal(0, force, (HS, WS, 1)).astype(np.float32)


def vignette(img, force=0.45):
    y, x = np.mgrid[0:HS, 0:WS].astype(np.float32)
    d = np.sqrt(((x - WS / 2) / (WS / 2)) ** 2 + ((y - HS / 2) / (HS / 2)) ** 2)
    return img * (1 - force * np.clip(d - 0.55, 0, 1)[..., None] / 0.9)


def calque():
    """Calque transparent (dessin en niveaux d'opacité), à fondre ensuite avec une couleur."""
    im = Image.new("L", (WS, HS), 0)
    return im, ImageDraw.Draw(im)


def fondre(img, masque, rgb, opacite):
    a = np.asarray(masque, np.float32)[..., None] / 255 * opacite
    return img * (1 - a) + np.array(rgb, np.float32) * a


def enregistrer(img, nom):
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).resize((W, H), Image.LANCZOS)
    im.save(DOSSIER / f"{nom}.jpg", quality=86, optimize=True, progressive=True)
    print(f"fonds/{nom}.jpg")


def engrenage(d, cx, cy, r, dents, largeur):
    pts = []
    for i in range(dents * 4):
        a = i / (dents * 4) * 2 * math.pi
        rr = r if (i // 2) % 2 == 0 else r * 0.86
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, outline=255, width=largeur)
    d.ellipse([cx - r * 0.25, cy - r * 0.25, cx + r * 0.25, cy + r * 0.25], outline=255, width=largeur)


# ----- 1. Pionnières : vieux papier brun, planche de brevet à la plume -----
def pionnieres():
    img = fond_uni((46, 34, 21))
    # Fibres du papier : bruit étiré.
    fib = rng.normal(0, 1, (HS // 8, WS // 2)).astype(np.float32)
    fib = np.asarray(Image.fromarray(fib).resize((WS, HS), Image.BICUBIC))
    img = img + fib[..., None] * 3.5
    img = grain(img, 3)
    m, d = calque()
    L = 3
    # Roue à rayons (en haut à gauche), engrenages (à droite), lanterne (en bas).
    cx, cy, r = WS * 0.30, HS * 0.27, WS * 0.21
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=255, width=L * 2)
    d.ellipse([cx - r * 0.9, cy - r * 0.9, cx + r * 0.9, cy + r * 0.9], outline=255, width=L)
    d.ellipse([cx - r * 0.12, cy - r * 0.12, cx + r * 0.12, cy + r * 0.12], outline=255, width=L)
    for i in range(16):
        a = i / 16 * 2 * math.pi
        d.line([cx + r * 0.12 * math.cos(a), cy + r * 0.12 * math.sin(a), cx + r * 0.9 * math.cos(a + 0.12),
                cy + r * 0.9 * math.sin(a + 0.12)], fill=255, width=L)
    engrenage(d, WS * 0.74, HS * 0.50, WS * 0.15, 12, L)
    engrenage(d, WS * 0.53, HS * 0.62, WS * 0.09, 9, L)
    # Lanterne : corps, verre, cheminée.
    lx, ly = WS * 0.28, HS * 0.74
    d.rectangle([lx - 70, ly - 110, lx + 70, ly + 90], outline=255, width=L)
    d.ellipse([lx - 55, ly - 80, lx + 55, ly + 30], outline=255, width=L)
    d.polygon([(lx - 40, ly - 110), (lx + 40, ly - 110), (lx + 20, ly - 170), (lx - 20, ly - 170)], outline=255, width=L)
    # Cotes et lignes de construction, comme sur une planche.
    for y in (HS * 0.08, HS * 0.92):
        d.line([WS * 0.07, y, WS * 0.93, y], fill=255, width=L)
    d.line([cx - r, cy + r + 60, cx + r, cy + r + 60], fill=255, width=L)
    for x in (cx - r, cx + r):
        d.line([x, cy + r + 40, x, cy + r + 80], fill=255, width=L)
    for i in range(7):  # lignes d'écriture
        y = HS * 0.83 + i * 22
        d.line([WS * 0.55, y, WS * (0.88 - 0.04 * (i % 3)), y], fill=255, width=2)
    m = m.filter(ImageFilter.GaussianBlur(1.0))
    img = fondre(img, m, (16, 10, 5), 0.75)
    # Bords vieillis : taches plus sombres sur le pourtour.
    tache = np.asarray(Image.fromarray(rng.normal(0, 1, (HS // 40, WS // 40)).astype(np.float32)).resize((WS, HS), Image.BICUBIC))
    img = img - np.clip(tache, 0, None)[..., None] * 4
    return vignette(img, 0.65)


# ----- 2. Entre-deux-guerres : Art déco, éventails et soleil levant dorés sur bleu nuit -----
def entredeuxguerres():
    img = grain(fond_uni((9, 12, 26)), 1.5)
    m, d = calque()
    cx, cy = WS / 2, HS * 1.02
    r0 = WS * 0.30
    for i in range(33):  # rayons du soleil levant, longs et courts en alternance
        a = math.pi + i / 32 * math.pi
        long = 3000 if i % 2 == 0 else WS * 0.75
        d.line([cx + r0 * math.cos(a), cy + r0 * math.sin(a), cx + long * math.cos(a), cy + long * math.sin(a)], fill=255, width=4 if i % 2 == 0 else 3)
    for r in (r0, r0 + 22, WS * 0.75):  # le soleil et un arc
        d.arc([cx - r, cy - r, cx + r, cy + r], 180, 360, fill=255, width=5)
    # Éventails en haut, côte à côte.
    for j in range(4):
        fx, fy = WS * (0.125 + j * 0.25), HS * 0.10
        for k in range(1, 5):
            r = k * WS * 0.032
            d.arc([fx - r, fy - r, fx + r, fy + r], 0, 180, fill=255, width=3)
        for i in range(9):
            a = i / 8 * math.pi
            d.line([fx, fy, fx + WS * 0.128 * math.cos(a), fy + WS * 0.128 * math.sin(a)], fill=255, width=2)
    # Gradins (redans) sur les côtés.
    for k in range(6):
        y = HS * (0.30 + k * 0.035)
        for x0, x1 in ((0, WS * (0.10 - k * 0.012)), (WS * (0.90 + k * 0.012), WS)):
            d.line([x0, y, x1, y], fill=255, width=3)
    d.line([WS * 0.04, HS * 0.04, WS * 0.96, HS * 0.04], fill=255, width=4)
    d.line([WS * 0.04, HS * 0.20, WS * 0.96, HS * 0.20], fill=255, width=4)
    img = fondre(img, m.filter(ImageFilter.GaussianBlur(0.8)), (190, 150, 78), 0.20)
    return vignette(img, 0.5)


# ----- 3. Après-guerre : rouge cerise très sombre, baguettes chromées de calandre -----
def apresguerre():
    img = grain(fond_uni((34, 8, 12)), 1.5)
    y = np.arange(HS, dtype=np.float32)[:, None]
    # Bandeau de baguettes horizontales (au milieu de la carte), dégradé de chrome sur chaque baguette.
    haut, bas, pas = HS * 0.30, HS * 0.74, 46
    dans = (y >= haut) & (y <= bas)
    phase = ((y - haut) % pas) / pas
    barre = (phase < 0.62)
    profil = np.where(barre, np.clip(np.sin(np.clip(phase / 0.62, 0, 1) * math.pi), 0, 1) ** 0.6, 0)
    reflet = 0.55 + 0.45 * np.cos((np.arange(WS, dtype=np.float32)[None, :] / WS - 0.35) * 2 * math.pi)
    chrome = (profil * reflet * dans)[..., None]
    img = img * (1 - 0.6 * chrome) + np.array((96, 84, 88), np.float32) * 0.6 * chrome
    # Cadre de la calandre, et deux filets chromés fins plus loin.
    for yy, e in ((haut - 18, 6), (bas + 18, 6), (HS * 0.16, 3), (HS * 0.86, 3)):
        img[int(yy):int(yy) + e] = img[int(yy):int(yy) + e] * 0.5 + np.array((100, 86, 90)) * 0.5
    img = grain(img, 1.2)
    return vignette(img, 0.55)


# ----- 4. Supercars : soufflerie, lignes de flux autour d'une forme invisible, lueur orange -----
def supercars():
    img = grain(fond_uni((19, 20, 24)), 1.5)
    m, d = calque()
    # Écoulement autour d'une forme profilée (ellipse) au centre, de gauche à droite (Joukowski simplifié).
    a, b, cx, cy = WS * 0.36, HS * 0.10, WS * 0.5, HS * 0.52
    for k in range(-26, 27):
        y0 = cy + k * HS * 0.019
        pts = []
        for i in range(121):
            x = -WS * 0.1 + i * WS * 1.2 / 120
            u = (x - cx) / a
            ecart = (y0 - cy) / b
            dev = math.copysign(1, ecart or 1) * math.exp(-u * u * 1.4) * 1.15 / (1 + abs(ecart) * 0.35)
            pts.append((x, y0 + dev * b))
        d.line(pts, fill=255 if abs(k) < 9 else 150, width=3)
    img = fondre(img, m.filter(ImageFilter.GaussianBlur(1)), (150, 156, 168), 0.22)
    # Lueur orange vif, au bord de fuite.
    yy, xx = np.mgrid[0:HS, 0:WS].astype(np.float32)
    lueur = np.exp(-(((xx - WS * 0.82) / (WS * 0.35)) ** 2 + ((yy - cy) / (HS * 0.16)) ** 2))
    lignes = np.asarray(m, np.float32) / 255
    img = img + (lueur * (0.25 + 0.75 * lignes))[..., None] * np.array((60, 22, 4), np.float32)
    return vignette(img, 0.5)


# ----- 5. Hybrides : métal brossé et engrenages / pistes de circuit vertes, fondu en diagonale -----
def hybrides():
    y, x = np.mgrid[0:HS, 0:WS].astype(np.float32)
    # Métal brossé : bruit très étiré horizontalement.
    brosse = np.asarray(Image.fromarray(rng.normal(0, 1, (HS, WS // 60)).astype(np.float32)).resize((WS, HS), Image.BILINEAR))
    metal = fond_uni((30, 31, 34)) + brosse[..., None] * 6
    mg, dg = calque()
    engrenage(dg, WS * 0.26, HS * 0.80, WS * 0.17, 14, 4)
    engrenage(dg, WS * 0.52, HS * 0.93, WS * 0.10, 10, 4)
    metal = fondre(metal, mg.filter(ImageFilter.GaussianBlur(1)), (70, 72, 78), 0.45)
    # Circuit : pistes à angles de 45°, pastilles.
    circuit = grain(fond_uni((10, 22, 17)), 1.2)
    mc, dc = calque()
    for _ in range(70):
        px, py = rng.uniform(0, WS), rng.uniform(0, HS)
        pts = [(px, py)]
        for _ in range(rng.integers(2, 5)):
            dx, dy = [(1, 0), (0, 1), (1, 1), (1, -1), (0, -1)][rng.integers(0, 5)]
            l = rng.uniform(60, 260)
            px, py = px + dx * l, py + dy * l
            pts.append((px, py))
        dc.line(pts, fill=255, width=4)
        for qx, qy in (pts[0], pts[-1]):
            dc.ellipse([qx - 9, qy - 9, qx + 9, qy + 9], outline=255, width=4)
    circuit = fondre(circuit, mc.filter(ImageFilter.GaussianBlur(0.8)), (52, 150, 96), 0.38)
    # Fondu en diagonale : métal en bas à gauche, circuit en haut à droite.
    t = np.clip(((x / WS) - (y / HS) + 0.0) / 0.5 + 0.5, 0, 1)[..., None]
    t = t * t * (3 - 2 * t)
    return vignette(metal * (1 - t) + circuit * t, 0.5)


# ----- 6. Succès commercial : des centaines de voitures identiques, en rangées, vues de dessus -----
def succes():
    img = grain(fond_uni((18, 22, 30)), 1.2)
    m, d = calque()
    lw, lh, gx, gy = 58, 112, 30, 64  # voiture (double taille) et espaces
    ligne = 0
    y = -40
    while y < HS:
        decal = (ligne % 2) * (lw + gx) / 2
        x = -lw + decal
        while x < WS:
            d.rounded_rectangle([x, y, x + lw, y + lh], radius=20, fill=255)
            # Pare-brise et lunette (plus sombres).
            d.rounded_rectangle([x + 8, y + 26, x + lw - 8, y + 46], radius=6, fill=90)
            d.rounded_rectangle([x + 9, y + lh - 34, x + lw - 9, y + lh - 20], radius=5, fill=110)
            x += lw + gx
        y += lh + gy
        ligne += 1
    img = fondre(img, m.filter(ImageFilter.GaussianBlur(0.6)), (44, 52, 66), 0.30)
    return vignette(img, 0.55)


# ----- 7. Voiture mythique : velours noir, guillochage doré, couronne de lauriers -----
def mythique():
    img = grain(fond_uni((11, 9, 9)), 2.2)
    m, d = calque()
    cx, cy = WS / 2, HS / 2
    # Guillochage : rosaces de cercles ondulés, comme un cadran de montre.
    for k in range(66):
        r0 = 140 + k * 26
        pts = []
        for i in range(721):
            t = i / 720 * 2 * math.pi
            r = r0 + 9 * math.sin(t * 36 + k * 0.35)
            pts.append((cx + r * math.cos(t), cy + r * math.sin(t)))
        d.line(pts, fill=255, width=2)
    img = fondre(img, m.filter(ImageFilter.GaussianBlur(0.7)), (180, 140, 66), 0.15)
    # Couronne de lauriers, à peine visible : deux branches qui partent du bas et s'ouvrent en haut.
    ml, dl = calque()
    R = WS * 0.30
    for cote in (-1, 1):
        tige = [(cx + cote * R * math.sin(f), cy + R * math.cos(f)) for f in np.linspace(0.18, 2.55, 60)]
        dl.line(tige, fill=255, width=5)
        for i, f in enumerate(np.linspace(0.30, 2.50, 14)):
            for dehors in (1, -1):
                g = f + 0.05 * dehors
                px, py = cx + cote * (R + dehors * 26) * math.sin(g), cy + (R + dehors * 26) * math.cos(g)
                tangente = math.degrees(math.atan2(-math.sin(f), cote * math.cos(f)))
                lx, ly = 40, 15
                feuille = Image.new("L", (120, 120), 0)
                ImageDraw.Draw(feuille).ellipse([60 - lx, 60 - ly, 60 + lx, 60 + ly], fill=255)
                feuille = feuille.rotate(-(tangente + cote * dehors * 28), resample=Image.BICUBIC)
                ml.paste(255, (int(px - 60), int(py - 60)), feuille)
    img = fondre(img, ml.filter(ImageFilter.GaussianBlur(1.5)), (190, 150, 72), 0.11)
    return vignette(img, 0.6)



# ===================== Deuxième version (retours d'Isaac du 29/12/2026) =====================
# La première version reste ci-dessus (FONDS_V1) : on peut la redessiner avec « v1-<nom> ».

POLICE = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
POLICE_D = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"


def police(taille, droite=False):
    from PIL import ImageFont
    try:
        return ImageFont.truetype(POLICE_D if droite else POLICE, taille)
    except OSError:
        return ImageFont.load_default()


def relief(img, masque, clair, sombre, force):
    """Effet gravé/embossé (comme le fond Électriques) : un trait clair et son ombre décalée."""
    m = np.asarray(masque, np.float32) / 255
    ombre = np.roll(np.roll(m, 2, 0), 2, 1)
    img = img * (1 - (ombre * force)[..., None]) + np.array(sombre, np.float32) * (ombre * force)[..., None]
    return img * (1 - (m * force)[..., None]) + np.array(clair, np.float32) * (m * force)[..., None]


def hachures(d, boite, pas=10, largeur=2):
    x0, y0, x1, y1 = boite
    k = -(y1 - y0)
    while k < x1 - x0:
        a = (x0 + max(k, 0), y0 + max(-k, 0))
        b = (x0 + min(k + (y1 - y0), x1 - x0), y0 + min(x1 - x0 - k, y1 - y0))
        d.line([a, b], fill=255, width=largeur)
        k += pas


def roue_rayons(d, cx, cy, r, n=14, L=3):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=255, width=L * 2)
    d.ellipse([cx - r * 0.86, cy - r * 0.86, cx + r * 0.86, cy + r * 0.86], outline=255, width=L)
    d.ellipse([cx - r * 0.14, cy - r * 0.14, cx + r * 0.14, cy + r * 0.14], outline=255, width=L)
    for i in range(n):
        a = i / n * 2 * math.pi
        d.line([cx + r * 0.14 * math.cos(a), cy + r * 0.14 * math.sin(a), cx + r * 0.86 * math.cos(a + 0.1),
                cy + r * 0.86 * math.sin(a + 0.1)], fill=255, width=L)


def repere(d, x, y, tx, ty, n, f):
    """Numéro de référence relié à une pièce, comme sur les planches de brevet."""
    d.line([x, y, tx, ty], fill=255, width=2)
    d.text((tx + (6 if tx >= x else -30), ty - 18), str(n), font=f, fill=255)


def pionnieres_v2():
    img = fond_uni((46, 34, 21))
    fib = rng.normal(0, 1, (HS // 8, WS // 2)).astype(np.float32)
    img = img + np.asarray(Image.fromarray(fib).resize((WS, HS), Image.BICUBIC))[..., None] * 3.5
    img = grain(img, 3)
    m, d = calque()
    L = 3
    fn, ft, fp = police(30), police(46, True), police(24)
    # Cadre double et cartouche, comme une vraie planche.
    d.rectangle([60, 60, WS - 60, HS - 60], outline=255, width=6)
    d.rectangle([78, 78, WS - 78, HS - 78], outline=255, width=2)
    d.text((WS / 2, 130), "Voiture automobile à pétrole", font=ft, fill=255, anchor="mm")
    d.text((WS - 120, 130), "Pl. I", font=fn, fill=255, anchor="rm")
    d.line([110, 170, WS - 110, 170], fill=255, width=2)
    # Fig. 1 : la voiture vue de côté (caisse, siège haut, grandes roues, lanterne, direction).
    oy = 560
    roue_rayons(d, 330, oy, 150)
    roue_rayons(d, 1060, oy + 30, 120, 12)
    d.line([200, oy - 150, 1200, oy - 150], fill=255, width=L * 2)          # longeron
    d.rectangle([300, oy - 330, 760, oy - 150], outline=255, width=L)          # caisse arrière
    hachures(d, (300, oy - 330, 760, oy - 150), 18, 2)
    d.rectangle([500, oy - 450, 700, oy - 330], outline=255, width=L)          # dossier
    d.arc([760, oy - 330, 1000, oy - 150], 180, 270, fill=255, width=L)       # tablier courbe
    d.line([880, oy - 150, 980, oy - 380], fill=255, width=L)                   # colonne de direction
    d.ellipse([950, oy - 410, 1010, oy - 380], outline=255, width=L)
    d.rectangle([1150, oy - 260, 1210, oy - 180], outline=255, width=L)       # lanterne
    for k in range(4):
        d.line([200 + k * 30, oy - 130 - k * 6, 420 + k * 30, oy - 130 - k * 6], fill=255, width=2)  # ressorts
    d.text((WS / 2, oy + 200), "Fig. 1.", font=fn, fill=255, anchor="mm")
    for (x, y, tx, ty, n) in ((330, oy, 200, oy + 120, 1), (600, oy - 390, 520, oy - 520, 2), (980, oy - 380, 1100, oy - 470, 3),
                              (1180, oy - 220, 1260, oy - 330, 4), (1060, oy + 30, 1180, oy + 160, 5), (700, oy - 150, 760, oy - 60, 6)):
        repere(d, x, y, tx, ty, n, fp)
    d.line([110, 820, WS - 110, 820], fill=255, width=2)
    # Fig. 2 : coupe du cylindre (parois hachurées, piston, bielle, manivelle, soupapes).
    cx, cy = 400, 1150
    for x0 in (cx - 150, cx + 110):
        d.rectangle([x0, cy - 250, x0 + 40, cy + 80], outline=255, width=L)
        hachures(d, (x0, cy - 250, x0 + 40, cy + 80), 12, 2)
    d.rectangle([cx - 150, cy - 290, cx + 150, cy - 250], outline=255, width=L)
    hachures(d, (cx - 150, cy - 290, cx + 150, cy - 250), 12, 2)
    d.rectangle([cx - 105, cy - 120, cx + 105, cy - 40], outline=255, width=L)  # piston
    for k in range(3):
        d.line([cx - 105, cy - 105 + k * 14, cx + 105, cy - 105 + k * 14], fill=255, width=2)
    d.line([cx, cy - 80, cx + 60, cy + 180], fill=255, width=L * 2)                # bielle
    d.ellipse([cx - 110, cy + 110, cx + 110, cy + 330], outline=255, width=L)       # manivelle
    d.ellipse([cx + 40, cy + 160, cx + 80, cy + 200], outline=255, width=L)
    for vx in (cx - 60, cx + 60):
        d.line([vx, cy - 290, vx, cy - 380], fill=255, width=L)
        d.line([vx - 30, cy - 290, vx + 30, cy - 290], fill=255, width=L)
    d.text((cx, cy + 390), "Fig. 2.", font=fn, fill=255, anchor="mm")
    for (x, y, tx, ty, n) in ((cx + 105, cy - 80, cx + 260, cy - 140, 7), (cx + 30, cy + 60, cx + 230, cy + 60, 8),
                              (cx - 110, cy + 220, cx - 250, cy + 260, 9), (cx - 60, cy - 360, cx - 230, cy - 400, 10)):
        repere(d, x, y, tx, ty, n, fp)
    # Fig. 3 : engrenages et chaîne de transmission.
    gx, gy = 1030, 1080
    engrenage(d, gx, gy, 130, 16, L)
    engrenage(d, gx + 30, gy + 290, 80, 11, L)
    d.line([gx - 130, gy, gx - 50, gy + 290], fill=255, width=L)
    d.line([gx + 130, gy, gx + 110, gy + 290], fill=255, width=L)
    for k in range(10):
        t = k / 9
        x, y = (gx - 130) * (1 - t) + (gx - 50) * t, gy * (1 - t) + (gy + 290) * t
        d.ellipse([x - 8, y - 8, x + 8, y + 8], outline=255, width=2)
    d.text((gx, gy + 470), "Fig. 3.", font=fn, fill=255, anchor="mm")
    repere(d, gx + 90, gy - 90, gx + 230, gy - 200, 11, fp)
    d.line([110, 1620, WS - 110, 1620], fill=255, width=2)
    # Fig. 4 : châssis vu de dessus (cadre, essieux, différentiel, cotes).
    y4 = 1800
    d.rectangle([250, y4 - 90, 1160, y4 + 90], outline=255, width=L)
    for x in (330, 1080):
        d.line([x, y4 - 170, x, y4 + 170], fill=255, width=L * 2)
        for sy in (-1, 1):
            d.rectangle([x - 30, y4 + sy * 170 - 25, x + 30, y4 + sy * 170 + 25], outline=255, width=L)
    d.ellipse([290, y4 - 40, 370, y4 + 40], outline=255, width=L)
    d.line([370, y4, 780, y4], fill=255, width=L)
    d.rectangle([780, y4 - 50, 900, y4 + 50], outline=255, width=L)
    hachures(d, (780, y4 - 50, 900, y4 + 50), 14, 2)
    d.line([250, y4 + 230, 1160, y4 + 230], fill=255, width=2)
    for x in (250, 1160):
        d.line([x, y4 + 210, x, y4 + 250], fill=255, width=2)
    d.text((705, y4 + 230), "2 m 40", font=fp, fill=255, anchor="mm")
    d.text((WS / 2, y4 + 300), "Fig. 4.", font=fn, fill=255, anchor="mm")
    # Signatures en bas, comme sur les dépôts de brevet.
    d.text((140, HS - 150), "Témoins :", font=fp, fill=255)
    d.text((WS - 520, HS - 150), "L'inventeur :", font=fp, fill=255)
    for x0 in (260, WS - 360):
        pts = [(x0 + k * 18, HS - 130 + 14 * math.sin(k * 1.3)) for k in range(14)]
        d.line(pts, fill=255, width=2)
    m = m.filter(ImageFilter.GaussianBlur(1.0))
    img = fondre(img, m, (14, 8, 4), 0.82)
    tache = np.asarray(Image.fromarray(rng.normal(0, 1, (HS // 40, WS // 40)).astype(np.float32)).resize((WS, HS), Image.BICUBIC))
    img = img - np.clip(tache, 0, None)[..., None] * 4
    return vignette(img, 0.65)


def usure(img, force=1.0):
    """Patine d'objet ancien : rayures fines, poussière, bords qui jaunissent."""
    m, d = calque()
    for _ in range(int(160 * force)):
        x, y = rng.uniform(0, WS), rng.uniform(0, HS)
        a, l = rng.uniform(0, math.pi), rng.uniform(40, 260)
        d.line([x, y, x + l * math.cos(a), y + l * math.sin(a)], fill=int(rng.uniform(60, 200)), width=1)
    for _ in range(int(900 * force)):
        x, y, r = rng.uniform(0, WS), rng.uniform(0, HS), rng.uniform(1, 3)
        d.ellipse([x - r, y - r, x + r, y + r], fill=int(rng.uniform(80, 255)))
    img = fondre(img, m, (120, 104, 80), 0.10 * force)
    yy, xx = np.mgrid[0:HS, 0:WS].astype(np.float32)
    bord = np.clip(np.maximum(np.abs(xx / WS - 0.5), np.abs(yy / HS - 0.5)) * 2 - 0.75, 0, 1) / 0.25
    return img + (bord ** 2)[..., None] * np.array((18, 12, 2), np.float32) * force


def entredeuxguerres_v2():
    img = entredeuxguerres()
    # Laque bleu nuit passée : un voile brun-sépia léger, la dorure un peu usée.
    img = img * 0.92 + np.array((10, 8, 4), np.float32)
    return vignette(usure(img, 1.2), 0.35)


def etoile_atomique(d, cx, cy, r, branches=8):
    for i in range(branches):
        a = i / branches * 2 * math.pi
        l = r if i % 2 == 0 else r * 0.55
        d.line([cx, cy, cx + l * math.cos(a), cy + l * math.sin(a)], fill=255, width=4)
    d.ellipse([cx - r * 0.12, cy - r * 0.12, cx + r * 0.12, cy + r * 0.12], fill=255)


def boomerang(d, cx, cy, s, ang):
    pts = []
    for t in np.linspace(-1, 1, 40):
        pts.append((t, 0.35 * (1 - t * t) - 0.12))
    pts += [(t, 0.35 * (1 - t * t)) for t in np.linspace(1, -1, 40)]
    c, sn = math.cos(ang), math.sin(ang)
    d.polygon([(cx + s * (x * c - y * sn), cy + s * (x * sn + y * c)) for x, y in pts], outline=255, fill=120)


def apresguerre_v2():
    """Années 50 : imprimé d'époque (trame de points), étoiles « atomiques » et boomerangs, bleu canard passé."""
    img = grain(fond_uni((14, 30, 33)), 1.5)
    yy, xx = np.mgrid[0:HS, 0:WS].astype(np.float32)
    # Trame d'imprimerie : points ronds qui grossissent vers le bas.
    pas = 22
    cx_, cy_ = (xx % pas) - pas / 2, (yy % pas) - pas / 2
    r = 2 + 5 * (yy / HS)
    trame = (np.sqrt(cx_ ** 2 + cy_ ** 2) < r).astype(np.float32)
    img = img + trame[..., None] * np.array((10, 16, 16), np.float32)
    m, d = calque()
    pos = [(0.20, 0.13, 120), (0.80, 0.24, 90), (0.14, 0.56, 70), (0.86, 0.64, 130), (0.30, 0.88, 95), (0.70, 0.93, 70), (0.52, 0.40, 60)]
    for px, py, rr in pos:
        etoile_atomique(d, WS * px, HS * py, rr * 1.4)
    for px, py, s, a in ((0.55, 0.12, 170, 0.3), (0.25, 0.33, 150, -0.6), (0.75, 0.45, 160, 2.6), (0.40, 0.70, 150, 1.2), (0.82, 0.82, 140, -0.4)):
        boomerang(d, WS * px, HS * py, s, a)
    img = fondre(img, m.filter(ImageFilter.GaussianBlur(1)), (214, 196, 160), 0.16)
    return vignette(usure(img, 0.8), 0.5)


PROFIL = [(-0.03, 0.0), (0.00, 0.10), (0.04, 0.16), (0.18, 0.21), (0.34, 0.27), (0.46, 0.48), (0.56, 0.54), (0.68, 0.52),
          (0.82, 0.44), (0.95, 0.36), (1.00, 0.27), (1.05, 0.0)]  # hauteur du haut de la carrosserie, en fraction de la hauteur


def supercars_v2():
    """Simulation de soufflerie (CFD) : lignes de flux qui épousent une supercar vue de côté, se resserrent
    au-dessus du toit (vitesse : bleu → orange) et tourbillonnent dans le sillage ; maillage près de la carrosserie."""
    img = grain(fond_uni((14, 16, 21)), 1.4)
    x0, x1, sol, haut = WS * 0.10, WS * 0.90, HS * 0.76, HS * 0.15
    xs = np.linspace(-WS * 0.05, WS * 1.05, 600)
    u = (xs - x0) / (x1 - x0)
    pu, ph = zip(*PROFIL)
    hb = np.interp(u, pu, ph, left=0.0, right=0.0) * haut
    # Le flux « sent » la voiture un peu avant le nez et la quitte doucement : profil lissé.
    # Derrière la voiture, l'air ne retombe pas d'un coup : le flux décolle et redescend lentement (sillage).
    queue = np.interp(1.0, pu, ph) * haut
    hf = np.where(u > 1.0, queue * np.exp(-(u - 1.0) / 0.30), hb)
    hf = np.where(u < 0.0, np.interp(0.0, pu, ph) * haut * np.exp(u / 0.05), hf)
    noyau = np.exp(-np.linspace(-3, 3, 61) ** 2)
    hl = np.convolve(np.pad(hf, 30, mode="edge"), noyau / noyau.sum(), mode="same")[30:-30]
    hl = np.maximum(hl, hb)
    Lc = haut * 1.25
    lignes = Image.new("RGB", (WS, HS), (0, 0, 0))
    d = ImageDraw.Draw(lignes)
    for k in range(100):
        h0 = 6 + k * HS * 0.0078
        h = h0 + hl * np.exp(-h0 / Lc)
        # Sillage : remous derrière la voiture, d'autant plus forts que la ligne passe près.
        s_ = np.clip(u - 1.0, 0, None)
        h = h + np.sin(s_ * 26 + k * 0.7) * haut * 0.07 * np.exp(-s_ * 2.5) * np.exp(-h0 / (haut * 0.9)) * np.clip(s_ * 10, 0, 1)
        vit = np.clip(hl * np.exp(-h0 / Lc) / Lc * 2.2, 0, 1)           # resserrement des lignes = vitesse
        ys = sol - h
        for a in range(len(xs) - 1):
            v = vit[a]
            c = (int(40 + 200 * v), int(90 + 90 * (1 - abs(v - 0.5) * 2)), int(200 - 180 * v))
            d.line([(xs[a], ys[a]), (xs[a + 1], ys[a + 1])], fill=c, width=3)
    m, dm = calque()
    bord = [(x, sol - hh) for x, hh, uu in zip(xs, hb, u) if 0 <= uu <= 1]
    dm.line(bord + [(x1, sol - haut * 0.10), (x0, sol - haut * 0.10), bord[0]], fill=255, width=4)
    for xr in (x0 + (x1 - x0) * 0.19, x0 + (x1 - x0) * 0.80):
        dm.ellipse([xr - 80, sol - 80, xr + 80, sol + 80], outline=255, width=4)
        dm.ellipse([xr - 50, sol - 50, xr + 50, sol + 50], outline=255, width=2)
    for x, hh, uu in zip(xs[::8], hb[::8], u[::8]):  # maillage triangulaire collé à la carrosserie
        if 0 <= uu <= 1:
            for j in range(4):
                y = sol - hh - 10 - j * 20
                dm.line([x, y, x + 15, y - 20], fill=120, width=1)
                dm.line([x, y, x + 15, y], fill=120, width=1)
    dm.line([0, sol + 82, WS, sol + 82], fill=160, width=3)   # sol de la soufflerie, quadrillé en perspective
    for i in range(-12, 13):
        dm.line([WS / 2 + i * 60, sol + 82, WS / 2 + i * 260, HS], fill=90, width=2)
    yy = sol + 82
    for j in range(8):
        yy += 18 + j * 14
        dm.line([0, yy, WS, yy], fill=90, width=2)
    img = fondre(img, m.filter(ImageFilter.GaussianBlur(0.8)), (130, 140, 160), 0.20)
    l = np.asarray(lignes.filter(ImageFilter.GaussianBlur(0.9)), np.float32)
    img = img + l * 0.40
    return vignette(img, 0.5)


def puce(d, x, y, w, h, broches):
    d.rectangle([x, y, x + w, y + h], fill=40, outline=255, width=3)
    d.rectangle([x - 16, y - 16, x + w + 16, y + h + 16], outline=140, width=2)
    for i in range(broches):
        t = (i + 0.5) / broches
        for (ax, ay, bx, by) in ((x + w * t, y, x + w * t, y - 12), (x + w * t, y + h, x + w * t, y + h + 12),
                                 (x, y + h * t, x - 12, y + h * t), (x + w, y + h * t, x + w + 12, y + h * t)):
            d.line([ax, ay, bx, by], fill=255, width=3)


def bus(d, depart, pas, n, chemin, largeur=3):
    """Faisceau de n pistes parallèles qui suit un chemin à angles droits ou à 45°."""
    for i in range(n):
        ox, oy = depart[0] + i * pas[0], depart[1] + i * pas[1]
        pts = [(ox, oy)]
        for dx, dy in chemin:
            pts.append((pts[-1][0] + dx, pts[-1][1] + dy))
        d.line(pts, fill=255, width=largeur)
        d.ellipse([pts[-1][0] - 7, pts[-1][1] - 7, pts[-1][0] + 7, pts[-1][1] + 7], outline=255, width=3)


def moteur_coupe(d, x, y, s):
    """Moteur 4 cylindres en ligne, en coupe : bloc, pistons, bielles, vilebrequin, bougies."""
    L = 4
    d.rectangle([x, y, x + 4 * s, y + 2.2 * s], outline=255, width=L)
    for i in range(4):
        cx = x + (i + 0.5) * s
        hp = (0.35 if i in (0, 3) else 0.95) * s
        d.rectangle([cx - s * 0.38, y + 0.15 * s, cx + s * 0.38, y + 1.45 * s], outline=255, width=L)  # chemise
        d.rectangle([cx - s * 0.34, y + hp, cx + s * 0.34, y + hp + 0.32 * s], outline=255, width=L)  # piston
        for k in range(2):
            d.line([cx - s * 0.34, y + hp + 0.08 * s * (k + 1), cx + s * 0.34, y + hp + 0.08 * s * (k + 1)], fill=255, width=2)
        ma = y + 1.85 * s + (0.18 * s if i in (0, 3) else -0.18 * s)
        d.line([cx, y + hp + 0.16 * s, cx, ma], fill=255, width=L * 2)                                # bielle
        d.ellipse([cx - 0.14 * s, ma - 0.14 * s, cx + 0.14 * s, ma + 0.14 * s], outline=255, width=L)
        d.line([cx, y - 0.25 * s, cx, y + 0.12 * s], fill=255, width=L)                                # bougie
        d.rectangle([cx - 0.07 * s, y - 0.4 * s, cx + 0.07 * s, y - 0.25 * s], outline=255, width=L)
    d.line([x - 0.2 * s, y + 1.85 * s, x + 4.2 * s, y + 1.85 * s], fill=255, width=L * 2)            # vilebrequin
    engrenage(d, x + 4.45 * s, y + 1.85 * s, 0.32 * s, 14, L)


def hybrides_v2():
    """Moteur thermique en coupe (bas à gauche, métal brossé) relié par des faisceaux à une carte électronique
    dans le style du fond Électriques (haut à droite) ; fondu en diagonale."""
    y, x = np.mgrid[0:HS, 0:WS].astype(np.float32)
    brosse = np.asarray(Image.fromarray(rng.normal(0, 1, (HS, WS // 60)).astype(np.float32)).resize((WS, HS), Image.BILINEAR))
    metal = fond_uni((28, 29, 32)) + brosse[..., None] * 6
    mg, dg = calque()
    moteur_coupe(dg, WS * 0.06, HS * 0.66, WS * 0.155)
    # Culasse : arbre à cames et soupapes au-dessus des cylindres, hachures du bloc.
    sx, sy, ss = WS * 0.06, HS * 0.66, WS * 0.155
    dg.rectangle([sx, sy - 0.75 * ss, sx + 4 * ss, sy - 0.42 * ss], outline=255, width=4)
    dg.line([sx - 0.1 * ss, sy - 0.6 * ss, sx + 4.1 * ss, sy - 0.6 * ss], fill=255, width=6)
    for i in range(8):
        cx = sx + (i + 0.5) * ss / 2
        dg.ellipse([cx - 0.12 * ss, sy - 0.72 * ss, cx + 0.12 * ss, sy - 0.48 * ss], outline=255, width=3)
    hachures(dg, (sx + 4 * ss - 0.25 * ss, sy, sx + 4 * ss, sy + 2.2 * ss), 14, 2)
    hachures(dg, (sx, sy, sx + 0.12 * ss, sy + 2.2 * ss), 14, 2)
    metal = relief(metal, mg.filter(ImageFilter.GaussianBlur(0.8)), (120, 122, 130), (6, 6, 8), 0.62)
    circuit = grain(fond_uni((16, 22, 20)), 2.0)
    mc, dc = calque()
    puce(dc, WS * 0.60, HS * 0.08, 230, 230, 12)
    puce(dc, WS * 0.36, HS * 0.30, 170, 170, 9)
    puce(dc, WS * 0.80, HS * 0.40, 120, 160, 7)
    bus(dc, (WS * 0.60 - 12, HS * 0.08 + 30), (0, 18), 9, [(-200, 0), (-180, 180), (0, 260)])
    bus(dc, (WS * 0.60 + 30, HS * 0.08 + 242), (18, 0), 9, [(0, 160), (220, 220), (0, 120)])
    bus(dc, (WS * 0.36 + 20, HS * 0.30 + 182), (18, 0), 7, [(0, 200), (-260, 260), (0, 420)])
    bus(dc, (WS * 0.80 + 132, HS * 0.40 + 20), (0, 18), 6, [(120, 0)])
    bus(dc, (WS * 0.36 + 182, HS * 0.30 + 30), (0, 18), 6, [(80, 0), (120, -120), (100, 0)])
    for _ in range(140):  # petits composants
        cx, cy = rng.uniform(WS * 0.3, WS), rng.uniform(0, HS * 0.75)
        w, h = (26, 14) if rng.random() < 0.5 else (14, 26)
        dc.rectangle([cx, cy, cx + w, cy + h], outline=200, width=2)
    circuit = relief(circuit, mc.filter(ImageFilter.GaussianBlur(0.8)), (130, 175, 150), (4, 6, 5), 0.50)
    t = np.clip(((x / WS) - (y / HS) + 0.05) / 0.45 + 0.5, 0, 1)[..., None]
    t = t * t * (3 - 2 * t)
    return vignette(metal * (1 - t) + circuit * t, 0.5)


def silhouette(d, x, y, s, val):
    """Petite voiture vue de côté (une citadine), tournée vers la gauche."""
    pts = [(0, 0.55), (0.06, 0.36), (0.22, 0.32), (0.34, 0.08), (0.70, 0.06), (0.86, 0.30), (0.99, 0.36), (1.0, 0.55)]
    d.polygon([(x + px * s, y + py * s * 0.62) for px, py in pts], fill=val)
    for wx in (0.2, 0.8):
        r = s * 0.11
        d.ellipse([x + wx * s - r, y + 0.55 * s * 0.62 - r, x + wx * s + r, y + 0.55 * s * 0.62 + r], fill=max(0, val - 120))


def succes_v2():
    """Une marée de voitures identiques qui s'éloigne jusqu'à l'horizon, comme un parc de sortie d'usine."""
    img = grain(fond_uni((16, 20, 28)), 1.2)
    m, d = calque()
    y, s, rang = HS * 1.04, 230, 0
    while y > HS * 0.04 and s > 10:
        n = int(WS / (s * 1.18)) + 2
        dec = (rang % 2) * s * 0.55
        val = int(255 * (0.35 + 0.65 * (y / HS)))
        for i in range(n):
            silhouette(d, -s + dec + i * s * 1.18, y - s * 0.62, s, val)
        y -= s * 0.50
        s *= 0.95
        rang += 1
    img = fondre(img, m.filter(ImageFilter.GaussianBlur(0.7)), (48, 56, 72), 0.28)   # moins présent sur la carte (Isaac)
    return vignette(img, 0.55)


def mythique_v2():
    img = grain(fond_uni((11, 9, 9)), 2.2)
    m, d = calque()
    cx, cy = WS / 2, HS / 2
    for k in range(96):  # guillochage plus serré et plus visible, jusqu'au centre
        r0 = 16 + k * 19
        pts = [(cx + (r0 + 7 * math.sin(t * 48 + k * 0.42)) * math.cos(t), cy + (r0 + 7 * math.sin(t * 48 + k * 0.42)) * math.sin(t))
               for t in np.linspace(0, 2 * math.pi, 1081)]
        d.line(pts, fill=255, width=2)
    img = fondre(img, m.filter(ImageFilter.GaussianBlur(0.6)), (176, 136, 64), 0.28)      # guillochage un peu plus visible (Isaac)
    ml, dl = calque()
    R = WS * 0.30
    for cote in (-1, 1):
        dl.line([(cx + cote * R * math.sin(f), cy + R * math.cos(f)) for f in np.linspace(0.18, 2.55, 60)], fill=255, width=6)
        for f in np.linspace(0.30, 2.50, 14):
            for dehors in (1, -1):
                g = f + 0.05 * dehors
                px, py = cx + cote * (R + dehors * 26) * math.sin(g), cy + (R + dehors * 26) * math.cos(g)
                tangente = math.degrees(math.atan2(-math.sin(f), cote * math.cos(f)))
                feuille = Image.new("L", (120, 120), 0)
                ImageDraw.Draw(feuille).ellipse([20, 45, 100, 75], fill=255)
                feuille = feuille.rotate(-(tangente + cote * dehors * 28), resample=Image.BICUBIC)
                ml.paste(255, (int(px - 60), int(py - 60)), feuille)
    img = relief(img, ml.filter(ImageFilter.GaussianBlur(1.2)), (200, 158, 74), (2, 2, 2), 0.17)  # lauriers plus discrets (Isaac)
    return vignette(img, 0.55)



# ===================== Troisième version (retours d'Isaac du 29/12/2026, deuxième passage) =====================

def bords_brules(img, force=1.0):
    """Bords d'un vieux papier : plus sombres et irréguliers, comme roussis par le temps."""
    yy, xx = np.mgrid[0:HS, 0:WS].astype(np.float32)
    d = np.minimum.reduce([xx, WS - xx, yy, HS - yy]) / (WS * 0.5)
    bruit = np.asarray(Image.fromarray(rng.normal(0, 1, (HS // 30, WS // 30)).astype(np.float32)).resize((WS, HS), Image.BICUBIC))
    t = np.clip(1 - (d * 7 + bruit * 0.35), 0, 1) ** 1.5
    return img * (1 - 0.55 * force * t)[..., None] + np.array((22, 12, 4), np.float32) * (0.55 * force * t)[..., None]


def mini_dessin(d, kind, cx, cy, r, L, fp, num):
    """Une petite figure de planche de brevet, centrée sur (cx, cy), de rayon r environ."""
    if kind == "roue":
        roue_rayons(d, cx, cy, r * 0.9, 12, L)
    elif kind == "engrenages":
        engrenage(d, cx - r * 0.35, cy, r * 0.55, 12, L)
        engrenage(d, cx + r * 0.5, cy + r * 0.15, r * 0.36, 9, L)
    elif kind == "cylindre":
        for x0 in (cx - r * 0.7, cx + r * 0.45):
            d.rectangle([x0, cy - r * 0.8, x0 + r * 0.25, cy + r * 0.4], outline=255, width=L)
            hachures(d, (x0, cy - r * 0.8, x0 + r * 0.25, cy + r * 0.4), 9, 1)
        d.rectangle([cx - r * 0.42, cy - r * 0.3, cx + r * 0.42, cy + r * 0.05], outline=255, width=L)
        d.line([cx, cy - r * 0.1, cx + r * 0.25, cy + r * 0.75], fill=255, width=L)
        d.ellipse([cx - r * 0.35, cy + r * 0.5, cx + r * 0.35, cy + r * 1.0], outline=255, width=L)
    elif kind == "voiture":
        roue_rayons(d, cx - r * 0.55, cy + r * 0.35, r * 0.42, 10, 2)
        roue_rayons(d, cx + r * 0.65, cy + r * 0.42, r * 0.34, 10, 2)
        d.line([cx - r, cy, cx + r, cy], fill=255, width=L)
        d.rectangle([cx - r * 0.7, cy - r * 0.45, cx + r * 0.05, cy], outline=255, width=L)
        hachures(d, (cx - r * 0.7, cy - r * 0.45, cx + r * 0.05, cy), 10, 1)
        d.rectangle([cx - r * 0.45, cy - r * 0.8, cx - r * 0.05, cy - r * 0.45], outline=255, width=L)
        d.line([cx + r * 0.35, cy, cx + r * 0.6, cy - r * 0.6], fill=255, width=L)
    elif kind == "lanterne":
        d.rectangle([cx - r * 0.35, cy - r * 0.5, cx + r * 0.35, cy + r * 0.5], outline=255, width=L)
        d.ellipse([cx - r * 0.25, cy - r * 0.35, cx + r * 0.25, cy + r * 0.15], outline=255, width=L)
        d.polygon([(cx - r * 0.2, cy - r * 0.5), (cx + r * 0.2, cy - r * 0.5), (cx + r * 0.1, cy - r * 0.85), (cx - r * 0.1, cy - r * 0.85)], outline=255, width=L)
        d.line([cx + r * 0.35, cy, cx + r * 0.7, cy], fill=255, width=L)
    elif kind == "volant":
        d.ellipse([cx - r * 0.8, cy - r * 0.8, cx + r * 0.8, cy + r * 0.8], outline=255, width=L * 2)
        for a in (90, 210, 330):
            t = math.radians(a)
            d.line([cx, cy, cx + r * 0.8 * math.cos(t), cy + r * 0.8 * math.sin(t)], fill=255, width=L)
        d.ellipse([cx - r * 0.15, cy - r * 0.15, cx + r * 0.15, cy + r * 0.15], outline=255, width=L)
    elif kind == "ressort":
        for k in range(5):
            w = r * (1 - k * 0.16)
            d.arc([cx - w, cy - r * 0.3 + k * 8, cx + w, cy + r * 0.3 + k * 8], 200, 340, fill=255, width=L)
        d.ellipse([cx - r - 10, cy - 30, cx - r + 10, cy - 10], outline=255, width=L)
        d.ellipse([cx + r - 10, cy - 30, cx + r + 10, cy - 10], outline=255, width=L)
    elif kind == "chaine":
        for k in range(12):
            x = cx - r + k * r / 5.5
            d.ellipse([x - 9, cy - r * 0.18, x + 9, cy + r * 0.18], outline=255, width=2)
            d.ellipse([x - 3, cy - 3, x + 3, cy + 3], fill=255)
    elif kind == "carburateur":
        d.rectangle([cx - r * 0.2, cy - r * 0.8, cx + r * 0.2, cy + r * 0.6], outline=255, width=L)
        d.ellipse([cx + r * 0.25, cy - r * 0.2, cx + r * 0.85, cy + r * 0.4], outline=255, width=L)
        d.line([cx + r * 0.2, cy + r * 0.1, cx + r * 0.25, cy + r * 0.1], fill=255, width=L)
        d.line([cx - r * 0.7, cy - r * 0.5, cx - r * 0.2, cy - r * 0.5], fill=255, width=L)
        hachures(d, (cx - r * 0.2, cy + r * 0.2, cx + r * 0.2, cy + r * 0.6), 8, 1)
    elif kind == "manivelle":
        d.line([cx - r, cy, cx - r * 0.3, cy], fill=255, width=L * 2)
        d.line([cx - r * 0.3, cy, cx - r * 0.3, cy + r * 0.5], fill=255, width=L * 2)
        d.line([cx - r * 0.3, cy + r * 0.5, cx + r * 0.3, cy + r * 0.5], fill=255, width=L * 2)
        d.line([cx + r * 0.3, cy + r * 0.5, cx + r * 0.3, cy], fill=255, width=L * 2)
        d.line([cx + r * 0.3, cy, cx + r, cy], fill=255, width=L * 2)
        for x in (cx - r * 0.65, cx + r * 0.65):
            d.rectangle([x - 12, cy - 16, x + 12, cy + 16], outline=255, width=2)
    elif kind == "soupape":
        d.line([cx, cy - r * 0.8, cx, cy + r * 0.4], fill=255, width=L)
        d.polygon([(cx - r * 0.35, cy + r * 0.55), (cx + r * 0.35, cy + r * 0.55), (cx + r * 0.08, cy + r * 0.4), (cx - r * 0.08, cy + r * 0.4)], outline=255, width=L)
        for k in range(6):
            y = cy - r * 0.6 + k * r * 0.12
            d.line([cx - r * 0.22, y, cx + r * 0.22, y + r * 0.06], fill=255, width=2)
    elif kind == "chassis":
        d.rectangle([cx - r, cy - r * 0.3, cx + r, cy + r * 0.3], outline=255, width=L)
        for x in (cx - r * 0.75, cx + r * 0.75):
            d.line([x, cy - r * 0.55, x, cy + r * 0.55], fill=255, width=L)
        d.rectangle([cx - r * 0.1, cy - r * 0.15, cx + r * 0.2, cy + r * 0.15], outline=255, width=L)
        d.line([cx - r * 0.75, cy, cx - r * 0.1, cy], fill=255, width=2)
    elif kind == "corne":
        d.polygon([(cx - r * 0.8, cy - r * 0.08), (cx + r * 0.3, cy - r * 0.15), (cx + r * 0.8, cy - r * 0.5), (cx + r * 0.8, cy + r * 0.5), (cx + r * 0.3, cy + r * 0.15), (cx - r * 0.8, cy + r * 0.08)], outline=255, width=L)
        d.ellipse([cx - r * 1.0, cy - r * 0.2, cx - r * 0.6, cy + r * 0.2], outline=255, width=L)
    elif kind == "vis":
        d.rectangle([cx - r * 0.3, cy - r * 0.7, cx + r * 0.3, cy - r * 0.45], outline=255, width=L)
        for k in range(8):
            y = cy - r * 0.4 + k * r * 0.13
            d.line([cx - r * 0.18, y, cx + r * 0.18, y + r * 0.07], fill=255, width=2)
        d.line([cx - r * 0.18, cy - r * 0.45, cx - r * 0.18, cy + r * 0.65], fill=255, width=2)
        d.line([cx + r * 0.18, cy - r * 0.45, cx + r * 0.18, cy + r * 0.65], fill=255, width=2)
    # Numéros de repère autour de la figure, puis la légende « Fig. n ».
    for k in range(2):
        a = rng.uniform(0, 2 * math.pi)
        repere(d, cx + r * 0.5 * math.cos(a), cy + r * 0.5 * math.sin(a), cx + r * 1.05 * math.cos(a), cy + r * 1.0 * math.sin(a), num * 2 + k, fp)
    d.text((cx, cy + r * 1.22), f"Fig. {num}.", font=police(26), fill=255, anchor="mm")


def pionnieres_v3():
    img = fond_uni((70, 54, 34))                        # papier un peu plus clair
    fib = rng.normal(0, 1, (HS // 8, WS // 2)).astype(np.float32)
    img = img + np.asarray(Image.fromarray(fib).resize((WS, HS), Image.BICUBIC))[..., None] * 4
    img = grain(img, 3.2)
    m, d = calque()
    L = 3
    d.rectangle([60, 60, WS - 60, HS - 60], outline=255, width=6)
    d.rectangle([78, 78, WS - 78, HS - 78], outline=255, width=2)
    d.text((WS / 2, 128), "Voiture automobile à pétrole", font=police(44, True), fill=255, anchor="mm")
    d.text((WS - 120, 128), "Pl. II", font=police(30), fill=255, anchor="rm")
    d.text((120, 128), "N° 312.408", font=police(26), fill=255, anchor="lm")
    d.line([110, 168, WS - 110, 168], fill=255, width=2)
    # Une grille serrée de petites figures (3 colonnes, 5 rangées), comme une vraie planche.
    sortes = ["voiture", "roue", "cylindre", "engrenages", "carburateur", "volant", "ressort", "lanterne",
              "manivelle", "soupape", "chaine", "chassis", "corne", "vis", "engrenages"]
    fp = police(20)
    cols, rows = 3, 5
    x0, x1, y0, y1 = 110, WS - 110, 200, HS - 230
    cw, ch = (x1 - x0) / cols, (y1 - y0) / rows
    for i, sorte in enumerate(sortes):
        c, r_ = i % cols, i // cols
        cx, cy = x0 + (c + 0.5) * cw, y0 + (r_ + 0.42) * ch
        mini_dessin(d, sorte, cx, cy, min(cw, ch) * 0.33, L, fp, i + 1)
    for r_ in range(1, rows):  # filets entre les rangées
        y = y0 + r_ * ch - 6
        d.line([110, y, WS - 110, y], fill=140, width=1)
    d.text((140, HS - 160), "Témoins :", font=police(24), fill=255)
    d.text((WS - 520, HS - 160), "L'inventeur :", font=police(24), fill=255)
    for xs in (260, WS - 360):
        d.line([(xs + k * 18, HS - 140 + 14 * math.sin(k * 1.3)) for k in range(14)], fill=255, width=2)
    img = fondre(img, m.filter(ImageFilter.GaussianBlur(0.9)), (18, 11, 5), 0.78)
    tache = np.asarray(Image.fromarray(rng.normal(0, 1, (HS // 40, WS // 40)).astype(np.float32)).resize((WS, HS), Image.BICUBIC))
    img = img - np.clip(tache, 0, None)[..., None] * 2.5
    img = bords_brules(img, 1.0)
    return vignette(img, 0.45)


def entredeuxguerres_v3():
    img = entredeuxguerres()
    img = img * 0.9 + np.array((13, 10, 4), np.float32)         # voile sépia un peu plus marqué
    img = usure(img, 2.0)
    return vignette(bords_brules(img, 0.6), 0.35)


def apresguerre_v3():
    """Tableau de bord des années 50 : tôle peinte bordeaux très sombre, gros compteur rond à lunette chromée
    et cadran crème passé, petits cadrans, volant en bakélite qui dépasse en bas."""
    img = grain(fond_uni((30, 14, 15)), 1.6)
    yy, xx = np.mgrid[0:HS, 0:WS].astype(np.float32)
    img = img + (np.cos((yy / HS - 0.3) * 3.0) * 6)[..., None]  # reflet doux de la tôle
    m, d = calque()            # traits clairs (crème)
    ch, dch = calque()         # chrome des lunettes
    def cadran(cx, cy, r, mx, pas, grad=True):
        dch.ellipse([cx - r * 1.08, cy - r * 1.08, cx + r * 1.08, cy + r * 1.08], outline=255, width=int(r * 0.07))
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=255, width=3)
        for k in range(0, mx + 1, pas):
            a = math.radians(135 + 270 * k / mx)
            l = 0.16 if (k // pas) % 2 == 0 else 0.09
            d.line([cx + r * 0.92 * math.cos(a), cy + r * 0.92 * math.sin(a), cx + r * (0.92 - l) * math.cos(a), cy + r * (0.92 - l) * math.sin(a)], fill=255, width=4)
            if grad and (k // pas) % 2 == 0:
                d.text((cx + r * 0.62 * math.cos(a), cy + r * 0.62 * math.sin(a)), str(k), font=police(int(r * 0.13), True), fill=255, anchor="mm")
        a = math.radians(135 + 270 * 0.38)
        d.line([cx, cy, cx + r * 0.8 * math.cos(a), cy + r * 0.8 * math.sin(a)], fill=255, width=6)
        dch.ellipse([cx - r * 0.07, cy - r * 0.07, cx + r * 0.07, cy + r * 0.07], fill=255)
    cadran(WS * 0.5, HS * 0.30, WS * 0.30, 140, 10)
    d.text((WS * 0.5, HS * 0.30 + WS * 0.13), "km/h", font=police(40), fill=255, anchor="mm")
    cadran(WS * 0.18, HS * 0.58, WS * 0.12, 4, 1, False)
    cadran(WS * 0.82, HS * 0.58, WS * 0.12, 4, 1, False)
    for x in (0.38, 0.5, 0.62):  # boutons tirettes
        dch.ellipse([WS * x - 30, HS * 0.58 - 30, WS * x + 30, HS * 0.58 + 30], outline=255, width=8)
    dch.line([60, HS * 0.68, WS - 60, HS * 0.68], fill=255, width=10)   # baguette chromée du tableau
    # Volant en bakélite (haut de la couronne et une branche), qui dépasse en bas.
    vol, dv = calque()
    R = WS * 0.55
    dv.ellipse([WS / 2 - R, HS * 0.80, WS / 2 + R, HS * 0.80 + 2 * R], outline=255, width=46)
    dv.line([WS / 2, HS * 0.80 + R, WS / 2 - R * 0.95, HS * 0.80 + R * 0.75], fill=255, width=34)
    img = fondre(img, m.filter(ImageFilter.GaussianBlur(0.8)), (205, 188, 150), 0.16)
    img = relief(img, ch.filter(ImageFilter.GaussianBlur(1.2)), (120, 112, 110), (6, 3, 3), 0.38)
    img = relief(img, vol.filter(ImageFilter.GaussianBlur(2)), (62, 40, 30), (4, 2, 2), 0.55)
    return vignette(usure(img, 0.7), 0.55)


def supercars_v3():
    """Modèle 3D en fil de fer d'une supercar, comme dans un logiciel de conception, sur un fond de nid d'abeille
    en aluminium : la haute technologie."""
    img = grain(fond_uni((16, 17, 21)), 1.3)
    # Nid d'abeille discret.
    nid, dn = calque()
    rh = 34
    for j in range(int(HS / (rh * 1.5)) + 2):
        for i in range(int(WS / (rh * 1.732)) + 2):
            cx = i * rh * 1.732 + (j % 2) * rh * 0.866
            cy = j * rh * 1.5
            dn.polygon([(cx + rh * math.cos(math.radians(30 + 60 * k)), cy + rh * math.sin(math.radians(30 + 60 * k))) for k in range(6)], outline=255, width=2)
    img = relief(img, nid.filter(ImageFilter.GaussianBlur(0.6)), (40, 42, 48), (8, 8, 10), 0.35)
    # La voiture : sections (largeur, hauteur) le long de la longueur, projetées en vue de trois-quarts avant.
    pu, ph = zip(*PROFIL[1:-1])
    def section(u):
        h = np.interp(u, pu, ph)
        w = 0.80 + 0.20 * math.sin(math.pi * min(1, max(0, u)) ** 0.7)
        return w, h
    # Caméra : vue de trois-quarts avant, un peu plongeante, en perspective. Voiture de 4,6 × 2,0 × 1,15 m.
    LONG, LARG, HAUT_ = 4.6, 2.0, 2.1
    lacet, tangage, dist = math.radians(28), math.radians(14), 8.0
    def proj(x, y, z):  # x : longueur (0 = nez, 1 = arrière), y : largeur (-1 côté caméra … 1), z : hauteur (fraction)
        X, Y, Z = (x - 0.5) * LONG, y * LARG / 2, z * HAUT_
        X, Y = X * math.cos(lacet) - Y * math.sin(lacet), X * math.sin(lacet) + Y * math.cos(lacet)
        Y, Z = Y * math.cos(tangage) + Z * math.sin(tangage), -Y * math.sin(tangage) + Z * math.cos(tangage)
        f = dist / (dist + Y)
        return WS * 0.47 + X * f * WS * 0.175, HS * 0.58 - Z * f * WS * 0.175
    w, dw = calque()
    us = np.linspace(0, 1, 34)
    vs = np.linspace(-1, 1, 15)
    def point(u, v):
        # Flancs droits jusqu'à la ceinture de caisse, puis un habitacle plus étroit et bas : une silhouette en coin.
        wd, h = section(u)
        ceinture = min(h, 0.26)
        z = ceinture + (h - ceinture) * max(0.0, 1 - (abs(v) / 0.62) ** 4) ** 0.5
        return proj(u, v * wd, z)
    for u in us:     # sections transversales
        dw.line([point(u, v) for v in vs], fill=255, width=2)
    for v in vs:     # lignes longitudinales
        dw.line([point(u, v) for u in np.linspace(0, 1, 80)], fill=255, width=2)
    for side in (-1, 1):  # bas de caisse et montants des flancs
        dw.line([proj(u, side * section(u)[0], 0.05) for u in np.linspace(0, 1, 80)], fill=255, width=2)
        for u in us[::3]:
            dw.line([proj(u, side * section(u)[0], 0.05), point(u, side)], fill=255, width=2)
    for u0 in (0.18, 0.80):  # roues (côté caméra seulement)
        for side in (-1,):
            cx, cy = proj(u0, side * section(u0)[0] * 1.02, 0.06)
            for rr in (1.0, 0.62):
                pts = [proj(u0 + 0.065 * rr * math.cos(t), side * section(u0)[0] * 1.02, 0.13 + 0.13 * rr * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 48)]
                dw.line(pts + [pts[0]], fill=255, width=3)
    img = fondre(img, w.filter(ImageFilter.GaussianBlur(0.7)), (90, 190, 220), 0.42)
    # Repères de cotes, comme dans un logiciel.
    c, dc = calque()
    a, b = proj(0, -1.25, 0.0), proj(1, -1.25, 0.0)
    dc.line([a, b], fill=255, width=2)
    for p in (a, b):
        dc.line([p[0], p[1] - 14, p[0], p[1] + 14], fill=255, width=2)
    dc.text(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 30), "4 610 mm", font=police(28, True), fill=255, anchor="mm")
    img = fondre(img, c, (230, 120, 40), 0.35)
    return vignette(img, 0.5)


def v_moteur(d, cx, cy, s, L=5):
    """Moteur en V vu de face (le pictogramme d'un V6) : deux rangées de cylindres à 60°, pistons, bielles,
    vilebrequin, culasses avec arbres à cames."""
    for cote in (-1, 1):
        a = math.radians(90 + cote * 30)          # axe du cylindre, 30° de part et d'autre de la verticale
        ux, uy = -math.cos(a) * cote * -1, -math.sin(a)
        ux, uy = math.cos(math.radians(90 - cote * 30 + 180)), math.sin(math.radians(90 - cote * 30 + 180))
        nx, ny = -uy, ux
        base = (cx + ux * s * 0.35, cy + uy * s * 0.35)
        def p(t, n):
            return (base[0] + ux * t * s + nx * n * s, base[1] + uy * t * s + ny * n * s)
        d.polygon([p(0, -0.32), p(1.15, -0.32), p(1.15, 0.32), p(0, 0.32)], outline=255, width=L)  # cylindre
        d.polygon([p(1.15, -0.42), p(1.45, -0.42), p(1.45, 0.42), p(1.15, 0.42)], outline=255, width=L)  # culasse
        cam = p(1.30, 0)
        d.ellipse([cam[0] - s * 0.09, cam[1] - s * 0.09, cam[0] + s * 0.09, cam[1] + s * 0.09], outline=255, width=L)
        d.polygon([p(0.55, -0.28), p(0.85, -0.28), p(0.85, 0.28), p(0.55, 0.28)], outline=255, width=L)  # piston
        pis = p(0.6, 0)
        d.line([pis, (cx, cy)], fill=255, width=L * 2)                                           # bielle
    d.ellipse([cx - s * 0.32, cy - s * 0.32, cx + s * 0.32, cy + s * 0.32], outline=255, width=L)   # vilebrequin
    d.ellipse([cx - s * 0.08, cy - s * 0.08, cx + s * 0.08, cy + s * 0.08], fill=255)
    d.arc([cx - s * 0.75, cy - s * 0.2, cx + s * 0.75, cy + s * 0.9], 20, 160, fill=255, width=L)  # carter
    d.text((cx, cy + s * 0.62), "V6", font=police(int(s * 0.32), True), fill=255, anchor="mm")


def hybrides_v3():
    """Séparation verticale. À gauche, le thermique : métal brossé, moteur V6 vu de face et petits engrenages.
    À droite, l'électrique : une carte électronique rangée, dans le style du fond Électriques."""
    yy, xx = np.mgrid[0:HS, 0:WS].astype(np.float32)
    brosse = np.asarray(Image.fromarray(rng.normal(0, 1, (HS, WS // 60)).astype(np.float32)).resize((WS, HS), Image.BILINEAR))
    metal = fond_uni((30, 31, 34)) + brosse[..., None] * 6
    mg, dg = calque()
    v_moteur(dg, WS * 0.25, HS * 0.42, WS * 0.20)
    engrenage(dg, WS * 0.14, HS * 0.74, WS * 0.075, 14, 4)
    engrenage(dg, WS * 0.29, HS * 0.78, WS * 0.055, 11, 4)
    engrenage(dg, WS * 0.20, HS * 0.88, WS * 0.045, 10, 4)
    engrenage(dg, WS * 0.36, HS * 0.15, WS * 0.05, 10, 4)
    engrenage(dg, WS * 0.10, HS * 0.12, WS * 0.065, 12, 4)
    metal = relief(metal, mg.filter(ImageFilter.GaussianBlur(0.8)), (125, 128, 136), (6, 6, 8), 0.6)
    # Carte électronique : deux puces, faisceaux parallèles à angles droits et à 45°, rien ne se croise.
    circuit = grain(fond_uni((17, 23, 21)), 2.0)
    mc, dc = calque()
    A = (WS * 0.66, HS * 0.20, 250, 250)
    B = (WS * 0.70, HS * 0.60, 190, 190)
    puce(dc, *A, 12)
    puce(dc, *B, 9)
    ax, ay, aw, ah = A
    bx, by, bw, bh = B
    pas = 18
    bus(dc, (ax + 40, ay + ah + 12), (pas, 0), 8, [(0, 120), (40, 40), (0, by - ay - ah - 12 - 160 - 26)])
    bus(dc, (ax + aw + 12, ay + 30), (0, pas), 8, [(WS - ax - aw - 12, 0)])
    bus(dc, (ax + 30, ay - 12), (pas, 0), 9, [(0, -(ay - 12))])
    bus(dc, (ax - 12, ay + 40), (0, pas), 7, [(-120, 0), (-60, 60), (-(ax - 12 - 120 - 60 - WS * 0.52), 0)])
    bus(dc, (bx - 12, by + 30), (0, pas), 6, [(-(bx - 12 - WS * 0.52), 0)])
    bus(dc, (bx + 30, by + bh + 12), (pas, 0), 7, [(0, 160), (60, 60), (0, HS - by - bh - 12 - 220)])
    bus(dc, (bx + bw + 12, by + 40), (0, pas), 5, [(WS - bx - bw - 12, 0)])
    # Petits composants seulement là où il n'y a rien.
    occupe = np.asarray(mc.filter(ImageFilter.MaxFilter(41)), np.uint8)
    for gy in range(40, HS - 40, 70):
        for gx in range(int(WS * 0.55), WS - 40, 70):
            if occupe[gy, gx] == 0 and rng.random() < 0.55:
                w, h = (30, 14) if rng.random() < 0.5 else (14, 30)
                dc.rectangle([gx, gy, gx + w, gy + h], outline=220, width=3)
    circuit = relief(circuit, mc.filter(ImageFilter.GaussianBlur(0.8)), (140, 180, 160), (4, 6, 5), 0.48)
    # Jonction verticale, un peu fondue, marquée d'une rangée de rivets.
    t = np.clip((xx / WS - 0.50) / 0.04 + 0.5, 0, 1)[..., None]
    img = metal * (1 - t) + circuit * t
    r_, dr = calque()
    for y in range(60, HS, 90):
        dr.ellipse([WS * 0.5 - 10, y - 10, WS * 0.5 + 10, y + 10], outline=255, width=4)
    img = relief(img, r_.filter(ImageFilter.GaussianBlur(0.8)), (110, 112, 118), (5, 5, 6), 0.45)
    return vignette(img, 0.5)



# ===================== Quatrième version (retours d'Isaac du 29/12/2026, troisième passage) =====================

ETIQUETTES = {"voiture": "Élévation latérale", "roue": "Roue à rayons", "cylindre": "Coupe du cylindre",
              "engrenages": "Train d'engrenages", "carburateur": "Carburateur à flotteur", "volant": "Volant de direction",
              "ressort": "Ressort à lames", "lanterne": "Lanterne à acétylène", "manivelle": "Arbre coudé",
              "soupape": "Soupape et ressort", "chaine": "Chaîne de transmission", "chassis": "Châssis, vue en plan",
              "corne": "Avertisseur à poire", "vis": "Boulon de fixation"}


def axe(d, x0, y0, x1, y1):
    """Trait d'axe (mixte : long, court) comme sur les dessins techniques."""
    l = math.hypot(x1 - x0, y1 - y0)
    if l == 0:
        return
    ux, uy = (x1 - x0) / l, (y1 - y0) / l
    t = 0
    while t < l:
        for seg, plein in ((26, True), (8, False), (6, True), (8, False)):
            if plein:
                a, b = t, min(l, t + seg)
                d.line([x0 + ux * a, y0 + uy * a, x0 + ux * b, y0 + uy * b], fill=200, width=1)
            t += seg


def cote(d, x0, x1, y, texte, f):
    """Ligne de cote avec ses flèches et sa valeur."""
    d.line([x0, y, x1, y], fill=230, width=1)
    for x, s_ in ((x0, 1), (x1, -1)):
        d.polygon([(x, y), (x + s_ * 14, y - 5), (x + s_ * 14, y + 5)], fill=230)
        d.line([x, y - 16, x, y + 16], fill=230, width=1)
    d.text(((x0 + x1) / 2, y - 14), texte, font=f, fill=230, anchor="mm")


def griffonnage(d, x, y, largeur, lignes, f):
    """Notes manuscrites de l'inventeur : de vrais mots techniques, en italique, en petites lignes."""
    mots = ["tige", "écrou", "bague", "axe", "levier", "bielle", "came", "ressort", "boulon", "palier", "galet",
            "jante", "moyeu", "pignon", "écrou à oreilles", "graissage", "joint", "chape", "goupille", "rondelle"]
    for k in range(lignes):
        texte = " ".join(rng.choice(mots) for _ in range(4))
        d.text((x, y + k * 26), texte[: int(largeur / 11)], font=f, fill=170)


def pionnieres_v4():
    img = fond_uni((60, 46, 28))                        # entre la version 2 (foncée) et la 3 (claire)
    fib = rng.normal(0, 1, (HS // 8, WS // 2)).astype(np.float32)
    img = img + np.asarray(Image.fromarray(fib).resize((WS, HS), Image.BICUBIC))[..., None] * 4
    img = grain(img, 3.2)
    m, d = calque()
    L = 3
    d.rectangle([60, 60, WS - 60, HS - 60], outline=255, width=6)
    d.rectangle([78, 78, WS - 78, HS - 78], outline=255, width=2)
    d.text((WS / 2, 128), "Voiture automobile à pétrole", font=police(44, True), fill=255, anchor="mm")
    d.text((WS - 120, 128), "Pl. II", font=police(30), fill=255, anchor="rm")
    d.text((120, 128), "N° 312.408", font=police(26), fill=255, anchor="lm")
    d.line([110, 168, WS - 110, 168], fill=255, width=2)
    sortes = ["voiture", "roue", "cylindre", "engrenages", "carburateur", "volant", "ressort", "lanterne",
              "manivelle", "soupape", "chaine", "chassis", "corne", "vis", "engrenages"]
    fp, fn, fg = police(20), police(22), police(19)
    cols, rows = 3, 5
    x0, x1, y0, y1 = 110, WS - 110, 200, HS - 230
    cw, ch = (x1 - x0) / cols, (y1 - y0) / rows
    for i, sorte in enumerate(sortes):
        c, r_ = i % cols, i // cols
        cx, cy = x0 + (c + 0.5) * cw, y0 + (r_ + 0.40) * ch
        r = min(cw, ch) * 0.30
        mini_dessin(d, sorte, cx, cy, r, L, fp, i + 1)
        # Axes, cote et légende : ce qui rend une planche crédible.
        axe(d, cx - r * 1.25, cy, cx + r * 1.25, cy)
        axe(d, cx, cy - r * 1.1, cx, cy + r * 1.1)
        cote(d, cx - r, cx + r, cy - r * 1.05, f"{rng.integers(8, 95)} c/m", fg)
        d.text((cx, cy + r * 1.50), ETIQUETTES[sorte], font=fn, fill=230, anchor="mm")
        griffonnage(d, x0 + c * cw + 14, y0 + r_ * ch + ch - 60, cw - 30, 2, fg)
    for r_ in range(1, rows):
        y = y0 + r_ * ch - 6
        d.line([110, y, WS - 110, y], fill=140, width=1)
    for c in range(1, cols):
        x = x0 + c * cw
        d.line([x, y0, x, y1], fill=90, width=1)
    d.text((140, HS - 160), "Témoins :", font=police(24), fill=255)
    d.text((WS - 520, HS - 160), "L'inventeur :", font=police(24), fill=255)
    for xs in (260, WS - 360):
        d.line([(xs + k * 18, HS - 140 + 14 * math.sin(k * 1.3)) for k in range(14)], fill=255, width=2)
    img = fondre(img, m.filter(ImageFilter.GaussianBlur(0.9)), (16, 10, 4), 0.80)
    tache = np.asarray(Image.fromarray(rng.normal(0, 1, (HS // 40, WS // 40)).astype(np.float32)).resize((WS, HS), Image.BICUBIC))
    img = img - np.clip(tache, 0, None)[..., None] * 3
    img = bords_brules(img, 1.0)
    return vignette(img, 0.5)


def apresguerre_v4():
    """Pied-de-poule des sièges des années 50 : un tissu tissé (vrai sergé 2/2, quatre fils sombres, quatre clairs),
    passé, élimé et poussiéreux. Rien de figuratif : une matière d'époque."""
    yy, xx = np.mgrid[0:HS, 0:WS]
    fil = 11                                              # largeur d'un fil (double taille)
    i, j = yy // fil, xx // fil
    chaine, trame, dessus = (j % 8 < 4), (i % 8 < 4), ((i + j) % 4 < 2)
    sombre = np.where(dessus, chaine, trame)
    clair, fonce = np.array((60, 49, 37), np.float32), np.array((24, 18, 14), np.float32)
    img = np.where(sombre[..., None], fonce, clair).astype(np.float32)
    # Relief du tissage : chaque fil est un peu bombé, dans le sens où il passe.
    fy, fx = (yy % fil) / fil, (xx % fil) / fil
    bombe = np.where(dessus, np.sin(fx * math.pi), np.sin(fy * math.pi)) ** 0.7
    img = img * (0.78 + 0.30 * bombe)[..., None]
    # Usure : zones plus pâles (tissu élimé), poussière, voile jauni, bords plus sombres.
    use = np.asarray(Image.fromarray(rng.normal(0, 1, (HS // 90, WS // 90)).astype(np.float32)).resize((WS, HS), Image.BICUBIC))
    img = img * (1 + 0.10 * np.clip(use, -1, 1))[..., None] + np.array((6, 4, 0), np.float32)
    img = grain(img, 3)
    img = img * 0.72                                       # assez sombre pour la carte
    return vignette(usure(img, 1.0), 0.6)


def topo_supercar(u, v):
    """Hauteur d'une supercar vue de dessus (u : largeur -1..1, v : longueur 0 = nez … 1 = arrière), 0 hors voiture."""
    # Silhouette en plan : nez étroit et pointu, flancs larges, arrière large et coupé net.
    demi = np.interp(v, [0, 0.06, 0.25, 0.55, 0.85, 1.0], [0.30, 0.55, 0.78, 0.74, 0.86, 0.82])
    dedans = (np.abs(u) < demi) & (v >= 0) & (v <= 1)
    # Profil en long : capot bas, pare-brise, toit, ligne fuyante vers l'aileron.
    haut = np.interp(v, [0, 0.08, 0.30, 0.42, 0.55, 0.75, 0.92, 1.0], [0.10, 0.20, 0.28, 0.52, 0.56, 0.45, 0.40, 0.34])
    cabine = np.clip(1 - (np.abs(u) / (demi * 0.62)) ** 4, 0, 1) ** 0.5
    corps = 0.26 + (haut - 0.26) * cabine
    corps = np.where(haut < 0.26, haut, corps) * np.clip(1 - (np.abs(u) / np.maximum(demi, 1e-3)) ** 8, 0, 1) ** 0.25
    # Ailes au-dessus des roues.
    for v0 in (0.20, 0.80):
        aile = np.exp(-((v - v0) / 0.09) ** 2) * np.exp(-((np.abs(u) - demi * 0.85) / 0.12) ** 2) * 0.10
        corps = corps + aile
    return np.where(dedans, corps, 0.0)


SILHOUETTE = [(0.00, 0.30), (0.03, 0.36), (0.16, 0.42), (0.33, 0.48), (0.42, 0.58), (0.50, 0.80), (0.60, 0.86),
              (0.70, 0.82), (0.84, 0.66), (0.96, 0.62), (1.00, 0.54), (1.00, 0.26), (0.92, 0.20), (0.08, 0.20)]
ROUES = [(0.19, 0.20, 0.17), (0.80, 0.20, 0.17)]   # centre (x, y) et rayon, en fraction de la longueur et de la hauteur


def supercars_v4():
    """Topographie futuriste : des lignes horizontales sur toute la carte, comme un relevé en relief. Là où
    passe la voiture (une supercar vue de côté), le relief se soulève : les lignes se tassent au-dessus du toit,
    s'écartent dedans, et la silhouette apparaît, roues comprises. Cyan au repos, orange sur le relief."""
    img = grain(fond_uni((12, 14, 19)), 1.2)
    L_, H_ = WS * 0.88, WS * 0.88 * 0.30
    ox, oy = WS * 0.06, HS * 0.60                       # coin bas-gauche de la voiture
    sil = Image.new("L", (WS, HS), 0)
    ds = ImageDraw.Draw(sil)
    ds.polygon([(ox + x * L_, oy - y * H_ * 1.0) for x, y in SILHOUETTE], fill=255)
    for x, y, r in ROUES:
        ds.ellipse([ox + x * L_ - r * H_, oy - y * H_ - r * H_ * 0.65, ox + x * L_ + r * H_, oy - y * H_ + r * H_ * 1.35], fill=255)
    relief_ = np.asarray(sil.filter(ImageFilter.GaussianBlur(60)), np.float32) / 255
    net = np.asarray(sil.filter(ImageFilter.GaussianBlur(6)), np.float32) / 255
    hauteur = (0.75 * relief_ + 0.25 * net) * HS * 0.075
    lignes = Image.new("RGB", (WS, HS), (0, 0, 0))
    d = ImageDraw.Draw(lignes)
    xs = np.arange(0, WS, 3)
    for k in range(-10, 190):
        y0 = k * HS / 175
        yi = np.clip(y0, 0, HS - 1).astype(int)
        h = hauteur[np.full(xs.shape, yi), xs]
        h = hauteur[np.clip((y0 - h).astype(int), 0, HS - 1), xs]      # deux passes : la ligne suit le relief
        y = y0 - h + np.sin(xs / WS * 6 + k * 0.3) * 3
        t = np.clip(h / (HS * 0.075), 0, 1)
        for a in range(len(xs) - 1):
            c = (int(45 + 210 * t[a] ** 1.3), int(110 + 70 * t[a]), int(190 - 150 * t[a] ** 1.3))
            d.line([(xs[a], y[a]), (xs[a + 1], y[a + 1])], fill=c, width=3 if t[a] > 0.1 else 2)
    l = np.asarray(lignes.filter(ImageFilter.GaussianBlur(0.8)), np.float32)
    img = img + l * 0.40
    # Contour de la voiture et des roues, très fin, comme un tracé de logiciel.
    c_, dc_ = calque()
    dc_.line([(ox + x * L_, oy - y * H_) for x, y in SILHOUETTE + SILHOUETTE[:1]], fill=255, width=3)
    for x, y, r in ROUES:
        cx, cy = ox + x * L_, oy - y * H_ + r * H_ * 0.35
        for rr in (1.0, 0.62):
            dc_.ellipse([cx - r * H_ * rr, cy - r * H_ * rr, cx + r * H_ * rr, cy + r * H_ * rr], outline=255, width=3)
    img = fondre(img, c_.filter(ImageFilter.GaussianBlur(0.8)), (255, 150, 70), 0.30)
    return vignette(img, 0.45)


def v6_detaille(d, cx, cy, s, L=5):
    """Moteur V6 vu de face, détaillé : deux rangées de cylindres à 60° avec chemises, pistons et segments,
    bielles, vilebrequin à contrepoids, culasses à double arbre à cames, collecteur d'admission au centre,
    collecteurs d'échappement sur les côtés, carter d'huile, courroie de distribution et poulies."""
    pts_cames = []
    for cote in (-1, 1):
        ang = math.radians(-90 + cote * 30)                 # axe : 30° de part et d'autre de la verticale (vers le haut)
        ux, uy = math.cos(ang), math.sin(ang)
        nx, ny = -uy, ux
        def p(t, n):
            return (cx + ux * t * s + nx * n * s, cy + uy * t * s + ny * n * s)
        d.polygon([p(0.25, -0.36), p(1.20, -0.36), p(1.20, 0.36), p(0.25, 0.36)], outline=255, width=L)   # bloc
        d.polygon([p(0.32, -0.27), p(1.18, -0.27), p(1.18, 0.27), p(0.32, 0.27)], outline=200, width=2)    # chemise
        for t in np.linspace(0.40, 1.10, 7):                                                               # ailettes
            d.line([p(t, -0.36), p(t, -0.42)], fill=200, width=2)
        d.polygon([p(0.78, -0.25), p(1.02, -0.25), p(1.02, 0.25), p(0.78, 0.25)], outline=255, width=L)    # piston
        for t in (0.96, 0.92, 0.88):                                                                       # segments
            d.line([p(t, -0.25), p(t, 0.25)], fill=255, width=2)
        d.line([p(0.86, 0), (cx, cy)], fill=255, width=L * 2)                                              # bielle
        d.polygon([p(1.20, -0.46), p(1.55, -0.46), p(1.55, 0.46), p(1.20, 0.46)], outline=255, width=L)    # culasse
        for n in (-0.22, 0.22):                                                                            # deux arbres à cames
            c_ = p(1.40, n)
            d.ellipse([c_[0] - s * 0.08, c_[1] - s * 0.08, c_[0] + s * 0.08, c_[1] + s * 0.08], outline=255, width=L)
            pts_cames.append(c_)
        for n in (-0.12, 0.12):                                                                            # soupapes
            d.line([p(1.18, n), p(1.32, n)], fill=255, width=3)
        for t in (1.25, 1.50):                                                                             # vis de culasse
            for n in (-0.40, 0.40):
                b = p(t, n)
                d.ellipse([b[0] - 7, b[1] - 7, b[0] + 7, b[1] + 7], fill=255)
        bougie = p(1.62, 0)                                                                                # bougie
        d.line([p(1.55, 0), bougie], fill=255, width=4)
        d.ellipse([bougie[0] - 10, bougie[1] - 10, bougie[0] + 10, bougie[1] + 10], outline=255, width=3)
        ech = [p(0.95, cote * 0 + (-0.46 if cote < 0 else 0.46)), p(0.95, (-0.80 if cote < 0 else 0.80)), p(0.30, (-0.95 if cote < 0 else 0.95))]
        d.line(ech, fill=255, width=L * 3)                                                                 # échappement
    # Collecteur d'admission entre les deux rangées, avec son boîtier papillon.
    d.polygon([(cx - s * 0.30, cy - s * 1.30), (cx + s * 0.30, cy - s * 1.30), (cx + s * 0.18, cy - s * 0.55), (cx - s * 0.18, cy - s * 0.55)], outline=255, width=L)
    d.ellipse([cx - s * 0.16, cy - s * 1.62, cx + s * 0.16, cy - s * 1.30], outline=255, width=L)
    # Vilebrequin à contrepoids, carter d'huile.
    d.ellipse([cx - s * 0.30, cy - s * 0.30, cx + s * 0.30, cy + s * 0.30], outline=255, width=L)
    d.pieslice([cx - s * 0.30, cy - s * 0.30, cx + s * 0.30, cy + s * 0.30], 40, 140, outline=255, width=L)
    d.ellipse([cx - s * 0.07, cy - s * 0.07, cx + s * 0.07, cy + s * 0.07], fill=255)
    d.polygon([(cx - s * 0.85, cy + s * 0.10), (cx + s * 0.85, cy + s * 0.10), (cx + s * 0.65, cy + s * 0.70), (cx - s * 0.65, cy + s * 0.70)], outline=255, width=L)
    for k in range(5):
        d.line([cx - s * 0.6 + k * s * 0.3, cy + s * 0.70, cx - s * 0.6 + k * s * 0.3, cy + s * 0.78], fill=255, width=3)
    # Courroie de distribution : poulie du vilebrequin vers les poulies des arbres à cames (côtés extérieurs).
    for c_ in (pts_cames[0], pts_cames[-1]):
        d.line([(cx + (s * 0.42 if c_[0] > cx else -s * 0.42), cy), (c_[0] + (s * 0.09 if c_[0] > cx else -s * 0.09), c_[1])], fill=230, width=3)
    d.text((cx, cy + s * 0.42), "V6", font=police(int(s * 0.26), True), fill=255, anchor="mm")


def pcb(dc, x0, x1, y0, y1):
    """Carte électronique « rangée » : connecteur à doigts dorés au bord droit, un gros circuit (QFP), deux
    petits (SOIC), des résistances et condensateurs à deux pastilles, des vias, des pistes à 45° qui vont des
    broches aux doigts du connecteur, et la sérigraphie (repères U1, R12…)."""
    f = police(26, True)
    # Connecteur au bord droit.
    nd = int((y1 - y0 - 200) / 36)
    doigts = []
    for k in range(nd):
        y = y0 + 100 + k * 36
        dc.rectangle([x1 - 60, y, x1 - 8, y + 22], fill=255)
        doigts.append((x1 - 60, y + 11))
    # Gros circuit U1 (QFP) et deux SOIC.
    def qfp(cx, cy, w, n):
        dc.rectangle([cx - w, cy - w, cx + w, cy + w], outline=255, width=4)
        dc.ellipse([cx - w + 18, cy - w + 18, cx - w + 34, cy - w + 34], outline=255, width=3)
        broches = {"d": [], "g": [], "h": [], "b": []}
        for k in range(n):
            t = -w + (k + 0.5) * 2 * w / n
            dc.rectangle([cx + w + 6, cy + t - 5, cx + w + 30, cy + t + 5], fill=255); broches["d"].append((cx + w + 30, cy + t))
            dc.rectangle([cx - w - 30, cy + t - 5, cx - w - 6, cy + t + 5], fill=255); broches["g"].append((cx - w - 30, cy + t))
            dc.rectangle([cx + t - 5, cy - w - 30, cx + t + 5, cy - w - 6], fill=255); broches["h"].append((cx + t, cy - w - 30))
            dc.rectangle([cx + t - 5, cy + w + 6, cx + t + 5, cy + w + 30], fill=255); broches["b"].append((cx + t, cy + w + 30))
        return broches
    def soic(cx, cy, n):
        dc.rectangle([cx - 50, cy - n * 14, cx + 50, cy + n * 14], outline=255, width=4)
        out = []
        for k in range(n):
            y = cy - n * 14 + 14 + k * 28
            dc.rectangle([cx + 56, y - 6, cx + 82, y + 6], fill=255); out.append((cx + 82, y))
            dc.rectangle([cx - 82, y - 6, cx - 56, y + 6], fill=255)
        return out
    W_ = x1 - x0
    u1 = qfp(x0 + W_ * 0.45, y0 + (y1 - y0) * 0.30, 120, 10)
    dc.text((x0 + W_ * 0.45, y0 + (y1 - y0) * 0.30), "U1", font=f, fill=180, anchor="mm")
    u2 = soic(x0 + W_ * 0.42, y0 + (y1 - y0) * 0.62, 6)
    dc.text((x0 + W_ * 0.42, y0 + (y1 - y0) * 0.62), "U2", font=f, fill=180, anchor="mm")
    u3 = soic(x0 + W_ * 0.42, y0 + (y1 - y0) * 0.84, 5)
    dc.text((x0 + W_ * 0.42, y0 + (y1 - y0) * 0.84), "U3", font=f, fill=180, anchor="mm")
    # Pistes : chaque broche de droite rejoint un doigt du connecteur (palier vertical, puis 45°).
    sorties = u1["d"] + u2 + u3
    sorties.sort(key=lambda p_: p_[1])
    pas_x = (x1 - 60 - max(p_[0] for p_ in sorties) - 60) / max(1, len(sorties))
    for k, (sx, sy) in enumerate(sorties[:len(doigts)]):
        tx, ty = doigts[k]
        xm = sx + 30 + k * pas_x
        dy = ty - sy
        pts = [(sx, sy), (xm, sy)]
        if abs(dy) > 1:
            pts.append((xm + min(abs(dy), tx - xm - 20) , sy + math.copysign(min(abs(dy), tx - xm - 20), dy)))
        pts.append((pts[-1][0], ty) if abs(pts[-1][1] - ty) > 1 else pts[-1])
        pts.append((tx, ty))
        dc.line(pts, fill=255, width=5)
    # Broches du haut de U1 : un faisceau qui monte puis part à 45° vers le haut de la carte.
    for k, (bx, by) in enumerate(u1["h"]):
        dc.line([(bx, by), (bx, by - 40 - k * 6), (bx - 120, by - 160 - k * 6), (bx - 120, y0)], fill=255, width=5)
    # Broches de gauche de U1 : vers une rangée de vias, puis vers la gauche.
    for k, (bx, by) in enumerate(u1["g"]):
        vx = bx - 60 - (k % 2) * 30
        dc.line([(bx, by), (vx, by)], fill=255, width=5)
        dc.ellipse([vx - 11, by - 11, vx + 11, by + 11], outline=255, width=5)
    # Bas de U1 vers le haut de U2 (bus parallèle, coudé à 45°).
    for k, (bx, by) in enumerate(u1["b"][:6]):
        tx = x0 + W_ * 0.42 - 70 + k * 28
        ty = y0 + (y1 - y0) * 0.62 - 6 * 14 - 30
        mid = by + 40 + k * 10
        dc.line([(bx, by), (bx, mid), (tx, mid + abs(tx - bx)), (tx, ty)], fill=255, width=4)
    # Composants passifs (deux pastilles et sérigraphie) dans les espaces libres de gauche.
    for k in range(9):
        x = x0 + 40 + (k % 3) * 80
        y = y0 + (y1 - y0) * (0.50 + 0.05 * (k // 3))
        dc.rectangle([x, y, x + 14, y + 20], fill=255)
        dc.rectangle([x + 34, y, x + 48, y + 20], fill=255)
        dc.rectangle([x - 6, y - 6, x + 54, y + 26], outline=150, width=2)
        dc.text((x + 24, y + 44), f"{'RC'[k % 2]}{10 + k}", font=police(18, True), fill=160, anchor="mm")
    # Vias isolés et trous de fixation.
    for k in range(18):
        x, y = x0 + 30 + (k * 97) % (W_ - 150), y0 + 60 + ((k * 263) % int(y1 - y0 - 120))
        dc.ellipse([x - 9, y - 9, x + 9, y + 9], outline=200, width=4)
    for (hx, hy) in ((x0 + 60, y0 + 60), (x0 + 60, y1 - 60)):
        dc.ellipse([hx - 26, hy - 26, hx + 26, hy + 26], outline=255, width=6)


def hybrides_v4():
    """Séparation verticale. À gauche : métal brossé, V6 détaillé placé bas (sous la photo), engrenages autour.
    À droite : une vraie carte électronique (vernis vert sombre, pistes de cuivre, connecteur doré)."""
    yy, xx = np.mgrid[0:HS, 0:WS].astype(np.float32)
    brosse = np.asarray(Image.fromarray(rng.normal(0, 1, (HS, WS // 60)).astype(np.float32)).resize((WS, HS), Image.BILINEAR))
    metal = fond_uni((30, 31, 34)) + brosse[..., None] * 6
    mg, dg = calque()
    v6_detaille(dg, WS * 0.255, HS * 0.80, WS * 0.155)
    engrenage(dg, WS * 0.10, HS * 0.60, WS * 0.050, 12, 4)
    engrenage(dg, WS * 0.40, HS * 0.58, WS * 0.040, 10, 4)
    engrenage(dg, WS * 0.07, HS * 0.93, WS * 0.045, 10, 4)
    engrenage(dg, WS * 0.43, HS * 0.95, WS * 0.035, 9, 4)
    metal = relief(metal, mg.filter(ImageFilter.GaussianBlur(0.8)), (130, 132, 140), (6, 6, 8), 0.62)
    # Carte : vernis vert très sombre, pistes en cuivre terne, doigts dorés.
    circuit = grain(fond_uni((12, 26, 19)), 1.8)
    mc, dc = calque()
    pcb(dc, WS * 0.53, WS, 0, HS)
    cuivre = mc.filter(ImageFilter.GaussianBlur(0.7))
    circuit = relief(circuit, cuivre, (122, 104, 64), (3, 8, 5), 0.42)
    t = np.clip((xx / WS - 0.505) / 0.03 + 0.5, 0, 1)[..., None]
    img = metal * (1 - t) + circuit * t
    r_, dr = calque()
    for y in range(60, HS, 90):
        dr.ellipse([WS * 0.505 - 10, y - 10, WS * 0.505 + 10, y + 10], outline=255, width=4)
    img = relief(img, r_.filter(ImageFilter.GaussianBlur(0.8)), (110, 112, 118), (5, 5, 6), 0.45)
    return vignette(img, 0.5)



# ===================== Cinquième version (retours d'Isaac du 29/12/2026, quatrième passage) =====================

NOTES = ["l'allumage se fait par tube incandescent", "graissage à compte-gouttes, voir détail", "la chaîne transmet le mouvement aux roues motrices",
         "essai du 12 mai : chauffe trop", "réduire la course du piston", "palier en bronze, à revoir", "le flotteur règle l'arrivée d'essence",
         "voir fig. 3 pour le montage", "rapport 1/4 en première vitesse", "pression des ressorts : 40 kg", "ajouter un frein sur l'arbre",
         "la manivelle sert à la mise en marche", "jante en bois cerclée de fer", "embrayage à cône garni de cuir", "refroidissement à thermosiphon",
         "6 ch à 1 200 tours", "poids à vide : 680 kg", "carrosserie en tôle sur bâti en frêne"]


def crayonne(masque, passes=3, ecart=2.0):
    """Effet de croquis : le même dessin repassé plusieurs fois, un peu décalé, comme au crayon."""
    base = np.asarray(masque, np.float32)
    acc = base.copy()
    for _ in range(passes - 1):
        dx, dy = rng.normal(0, ecart, 2)
        acc = np.maximum(acc, np.roll(np.roll(base, int(round(dx)), 1), int(round(dy)), 0) * rng.uniform(0.45, 0.8))
    return Image.fromarray(np.clip(acc, 0, 255).astype(np.uint8))


def pionnieres_v5():
    """Feuille de brouillon d'inventeur : planche de croquis (traits repassés), notes manuscrites partout,
    mots barrés, calculs dans la marge, flèches ; papier plus sombre."""
    img = fond_uni((50, 38, 23))
    fib = rng.normal(0, 1, (HS // 8, WS // 2)).astype(np.float32)
    img = img + np.asarray(Image.fromarray(fib).resize((WS, HS), Image.BICUBIC))[..., None] * 4
    img = grain(img, 3.2)
    m, d = calque()
    L = 3
    d.rectangle([60, 60, WS - 60, HS - 60], outline=255, width=5)
    d.text((WS / 2, 124), "Voiture automobile à pétrole — essais", font=police(42, True), fill=255, anchor="mm")
    d.text((WS - 110, 124), "f° 7", font=police(30), fill=255, anchor="rm")
    d.line([100, 162, WS - 100, 162], fill=255, width=2)
    sortes = ["voiture", "roue", "cylindre", "engrenages", "carburateur", "volant", "ressort", "lanterne",
              "manivelle", "soupape", "chaine", "chassis", "corne", "vis", "engrenages"]
    fp, fn, fg = police(20), police(22), police(21)
    cols, rows = 3, 5
    x0, x1, y0, y1 = 100, WS - 100, 190, HS - 200
    cw, ch = (x1 - x0) / cols, (y1 - y0) / rows
    for i, sorte in enumerate(sortes):
        c, r_ = i % cols, i // cols
        cx, cy = x0 + (c + 0.5) * cw + rng.uniform(-14, 14), y0 + (r_ + 0.36) * ch + rng.uniform(-8, 8)
        r = min(cw, ch) * 0.27
        mini_dessin(d, sorte, cx, cy, r, L, fp, i + 1)
        if rng.random() < 0.5:   # second croquis plus petit à côté (variante, détail)
            mini_dessin(d, rng.choice(sortes), cx + r * 1.55 * (1 if c < 2 else -1), cy - r * 0.6, r * 0.42, 2, fp, i + 16)
        axe(d, cx - r * 1.2, cy, cx + r * 1.2, cy)
        cote(d, cx - r, cx + r, cy - r * 1.05, f"{rng.integers(8, 95)} c/m", fg)
        d.text((cx, cy + r * 1.46), ETIQUETTES[sorte], font=fn, fill=230, anchor="mm")
        # Trois lignes de notes, dont parfois un mot barré.
        for k in range(3):
            tx, ty = x0 + c * cw + 12, y0 + r_ * ch + ch - 86 + k * 25
            note = str(rng.choice(NOTES))[: int((cw - 24) / 10)]
            d.text((tx, ty), note, font=fg, fill=200)
            if rng.random() < 0.25:
                lw = min(cw - 30, len(note) * 9)
                d.line([tx, ty + 12, tx + lw * 0.45, ty + 9], fill=220, width=2)
    # Calculs et flèches dans les marges.
    for k in range(6):
        d.text((70, 250 + k * 340), f"{rng.integers(2, 9)} × {rng.integers(100, 900)} = …", font=police(19), fill=170)
    for k in range(5):
        ax, ay = rng.uniform(150, WS - 150), rng.uniform(250, HS - 250)
        bx, by = ax + rng.uniform(-160, 160), ay + rng.uniform(-110, 110)
        d.line([(ax, ay), ((ax + bx) / 2 + 30, (ay + by) / 2 - 30), (bx, by)], fill=190, width=2)
        d.polygon([(bx, by), (bx - 12, by - 4), (bx - 4, by - 12)], fill=190)
    d.text((140, HS - 140), "Témoins :", font=police(24), fill=255)
    d.text((WS - 520, HS - 140), "L'inventeur :", font=police(24), fill=255)
    for xs in (260, WS - 360):
        d.line([(xs + k * 18, HS - 120 + 14 * math.sin(k * 1.3)) for k in range(14)], fill=255, width=2)
    trait = crayonne(m.filter(ImageFilter.GaussianBlur(0.8)), 3, 1.6)
    img = fondre(img, trait, (22, 15, 8), 0.50)          # dessins moins marqués (Isaac)
    tache = np.asarray(Image.fromarray(rng.normal(0, 1, (HS // 40, WS // 40)).astype(np.float32)).resize((WS, HS), Image.BICUBIC))
    img = img - np.clip(tache, 0, None)[..., None] * 3
    img = bords_brules(img, 1.1)
    return vignette(img, 0.55)


def apresguerre_v5():
    """Le pied-de-poule de la version 4, lissé, plus sombre et moins contrasté, avec par-dessus, très discrets,
    les cadrans du tableau de bord de la version 3."""
    tissu = apresguerre_v4()
    moyenne = tissu.mean(axis=(0, 1), keepdims=True)
    tissu = moyenne + (tissu - moyenne) * 0.30                     # contraste réduit (encore moins, Isaac)
    tissu = np.asarray(Image.fromarray(np.clip(tissu, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.6)), np.float32)
    tissu = tissu * 0.78
    m, d = calque()
    ch, dch = calque()
    def cadran(cx, cy, r, mx, pas, grad=True):
        dch.ellipse([cx - r * 1.08, cy - r * 1.08, cx + r * 1.08, cy + r * 1.08], outline=255, width=int(r * 0.06))
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=255, width=3)
        for k in range(0, mx + 1, pas):
            a = math.radians(135 + 270 * k / mx)
            l = 0.16 if (k // pas) % 2 == 0 else 0.09
            d.line([cx + r * 0.92 * math.cos(a), cy + r * 0.92 * math.sin(a), cx + r * (0.92 - l) * math.cos(a), cy + r * (0.92 - l) * math.sin(a)], fill=255, width=4)
            if grad and (k // pas) % 2 == 0:
                d.text((cx + r * 0.62 * math.cos(a), cy + r * 0.62 * math.sin(a)), str(k), font=police(int(r * 0.13), True), fill=255, anchor="mm")
        a = math.radians(135 + 270 * 0.38)
        d.line([cx, cy, cx + r * 0.8 * math.cos(a), cy + r * 0.8 * math.sin(a)], fill=255, width=6)
    # Cadrans placés là où la carte laisse voir le fond : en haut, et en bas entre les compteurs.
    cadran(WS * 0.5, HS * 0.86, WS * 0.30, 140, 10)
    cadran(WS * 0.13, HS * 0.10, WS * 0.10, 4, 1, False)
    cadran(WS * 0.87, HS * 0.10, WS * 0.10, 4, 1, False)
    img = fondre(tissu, m.filter(ImageFilter.GaussianBlur(0.9)), (200, 182, 146), 0.10)
    img = relief(img, ch.filter(ImageFilter.GaussianBlur(1.2)), (95, 88, 82), (5, 3, 3), 0.25)
    return vignette(img, 0.55)


def hybrides_v5():
    """La version 4, en plus sombre et moins contrastée : un vrai arrière-plan."""
    img = hybrides_v4()
    moyenne = np.array((18, 20, 20), np.float32)
    img = moyenne + (img - moyenne) * 0.55
    return img * 0.85


HYPERCAR = [(0.00, 0.17), (0.03, 0.22), (0.14, 0.28), (0.30, 0.34), (0.40, 0.48), (0.47, 0.64), (0.55, 0.69),
            (0.64, 0.66), (0.76, 0.56), (0.88, 0.50), (0.96, 0.49), (1.00, 0.42), (1.00, 0.20), (0.95, 0.13), (0.05, 0.13)]
VITRE = [(0.42, 0.49), (0.48, 0.62), (0.55, 0.66), (0.63, 0.63), (0.68, 0.53)]


def supercars_v5():
    """Lignes topographiques sur toute la carte ; dans le bas, une hypercar vue de côté, en grand (toute la largeur).
    Le relief est plus serré près de la carrosserie, si bien que les lignes en suivent les contours (toit, vitre,
    roues), puis s'apaisent en lignes horizontales. Discret : cyan sombre, orange seulement sur le haut du relief."""
    img = grain(fond_uni((11, 13, 18)), 1.1)
    L_ = WS * 1.04
    H_ = L_ * 0.33
    ox, oy = -WS * 0.02, HS * 0.84
    sil = Image.new("L", (WS, HS), 0)
    ds = ImageDraw.Draw(sil)
    ds.polygon([(ox + x * L_, oy - y * H_) for x, y in HYPERCAR], fill=255)
    for x0_ in (0.20, 0.80):
        cx, cy, r = ox + x0_ * L_, oy - 0.13 * H_, 0.17 * H_
        ds.ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
    vit = Image.new("L", (WS, HS), 0)
    ImageDraw.Draw(vit).polygon([(ox + x * L_, oy - y * H_) for x, y in VITRE], fill=255)
    large = np.asarray(sil.filter(ImageFilter.GaussianBlur(70)), np.float32) / 255
    moyen = np.asarray(sil.filter(ImageFilter.GaussianBlur(22)), np.float32) / 255
    net = np.asarray(sil.filter(ImageFilter.GaussianBlur(5)), np.float32) / 255
    creux = np.asarray(vit.filter(ImageFilter.GaussianBlur(6)), np.float32) / 255
    hauteur = (0.45 * large + 0.35 * moyen + 0.20 * net - 0.10 * creux) * HS * 0.085
    lignes = Image.new("RGB", (WS, HS), (0, 0, 0))
    d = ImageDraw.Draw(lignes)
    xs = np.arange(0, WS, 3)
    for k in range(-6, 200):
        y0 = k * HS / 190
        h = hauteur[np.full(xs.shape, int(np.clip(y0, 0, HS - 1))), xs]
        for _ in range(2):                                   # la ligne suit le relief là où elle passe vraiment
            h = hauteur[np.clip((y0 - h).astype(int), 0, HS - 1), xs]
        y = y0 - h + np.sin(xs / WS * 5 + k * 0.27) * 2.5
        t = np.clip(h / (HS * 0.085), 0, 1)
        for a in range(len(xs) - 1):
            c = (int(40 + 200 * t[a] ** 1.6), int(100 + 70 * t[a]), int(170 - 130 * t[a] ** 1.6))
            d.line([(xs[a], y[a]), (xs[a + 1], y[a + 1])], fill=c, width=2)
    l = np.asarray(lignes.filter(ImageFilter.GaussianBlur(0.8)), np.float32)
    img = img + l * 0.24                                  # moins présent sur la carte (Isaac)
    c_, dc_ = calque()
    dc_.line([(ox + x * L_, oy - y * H_) for x, y in HYPERCAR + HYPERCAR[:1]], fill=255, width=3)
    dc_.line([(ox + x * L_, oy - y * H_) for x, y in VITRE + VITRE[:1]], fill=200, width=2)
    for x0_ in (0.20, 0.80):
        cx, cy, r = ox + x0_ * L_, oy - 0.13 * H_, 0.17 * H_
        for rr in (1.0, 0.64, 0.25):
            dc_.ellipse([cx - r * rr, cy - r * rr, cx + r * rr, cy + r * rr], outline=255, width=3)
    img = fondre(img, c_.filter(ImageFilter.GaussianBlur(0.8)), (240, 140, 64), 0.14)
    # Petit chronomètre, discret, au milieu à droite (dans le vide entre la photo et le compteur Vmax) : la performance.
    ch_, dh = calque()
    cx, cy, r = WS * 0.82, HS * 0.535, WS * 0.085
    dh.ellipse([cx - r, cy - r, cx + r, cy + r], outline=255, width=4)
    dh.ellipse([cx - r * 0.88, cy - r * 0.88, cx + r * 0.88, cy + r * 0.88], outline=170, width=2)
    for k in range(60):
        a = math.radians(k * 6 - 90)
        l = 0.16 if k % 5 == 0 else 0.07
        dh.line([cx + r * 0.86 * math.cos(a), cy + r * 0.86 * math.sin(a), cx + r * (0.86 - l) * math.cos(a), cy + r * (0.86 - l) * math.sin(a)], fill=230, width=3 if k % 5 == 0 else 1)
    dh.rectangle([cx - r * 0.12, cy - r * 1.28, cx + r * 0.12, cy - r * 1.04], outline=255, width=3)      # poussoir
    dh.line([cx - r * 0.2, cy - r * 1.30, cx + r * 0.2, cy - r * 1.30], fill=255, width=4)
    for sgn in (-1, 1):                                                                                     # poussoirs latéraux
        a = math.radians(-90 + sgn * 42)
        dh.line([cx + r * 1.0 * math.cos(a), cy + r * 1.0 * math.sin(a), cx + r * 1.16 * math.cos(a), cy + r * 1.16 * math.sin(a)], fill=255, width=6)
    sx, sy = cx, cy + r * 0.38                                                                              # petit compteur
    dh.ellipse([sx - r * 0.22, sy - r * 0.22, sx + r * 0.22, sy + r * 0.22], outline=200, width=2)
    a = math.radians(-90 + 6 * 23)                                                                          # aiguille des secondes
    dh.line([cx - r * 0.15 * math.cos(a), cy - r * 0.15 * math.sin(a), cx + r * 0.78 * math.cos(a), cy + r * 0.78 * math.sin(a)], fill=255, width=3)
    dh.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=255)
    img = fondre(img, ch_.filter(ImageFilter.GaussianBlur(0.7)), (240, 140, 64), 0.16)
    return vignette(img, 0.45)


FONDS_V1 = {"pionnieres": pionnieres, "entredeuxguerres": entredeuxguerres, "apresguerre": apresguerre,
            "supercars": supercars, "hybrides": hybrides, "succes": succes, "mythique": mythique}
FONDS_V2 = {"pionnieres": pionnieres_v2, "entredeuxguerres": entredeuxguerres_v2, "apresguerre": apresguerre_v2,
            "supercars": supercars_v2, "hybrides": hybrides_v2, "succes": succes_v2, "mythique": mythique_v2}
FONDS_V3 = {"pionnieres": pionnieres_v3, "entredeuxguerres": entredeuxguerres_v3, "apresguerre": apresguerre_v3,
            "supercars": supercars_v3, "hybrides": hybrides_v3}
FONDS_V4 = {"pionnieres": pionnieres_v4, "apresguerre": apresguerre_v4, "supercars": supercars_v4, "hybrides": hybrides_v4}
FONDS = {"pionnieres": pionnieres_v5, "entredeuxguerres": entredeuxguerres_v3, "apresguerre": apresguerre_v5,
         "supercars": supercars_v5, "hybrides": hybrides_v5, "succes": succes_v2, "mythique": mythique_v2}

if __name__ == "__main__":
    # « nom » : la version actuelle ; « v1-nom », « v2-nom » : les versions précédentes (gardées), écrites sous fonds/v1-nom.jpg…
    for nom in sys.argv[1:] or FONDS:
        if nom[:3] in ("v1-", "v2-", "v3-", "v4-"):
            enregistrer({"v1-": FONDS_V1, "v2-": FONDS_V2, "v3-": FONDS_V3, "v4-": FONDS_V4}[nom[:3]][nom[3:]](), nom)
        else:
            enregistrer(FONDS[nom](), nom)
