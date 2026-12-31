#!/usr/bin/env python3
"""Floutage des plaques d'immatriculation (demande d'Isaac du 31/12/2026, écrit par Claude, IA).

La licence libre d'une photo règle le droit d'auteur, pas la vie privée du propriétaire de la voiture : les
plaques lisibles sont donc brouillées. Un détecteur spécialisé (open-image-models, licence MIT) les trouve ;
on cherche ensuite le vrai contour de la plaque dans le cadre, et on ne mélange que ses propres couleurs :
la plaque garde sa forme et sa teinte, seuls les caractères disparaissent, et rien ne bave sur le pare-chocs.

  python3 scripts/plaques.py image.webp [autre.webp …]     floute sur place
  python3 scripts/plaques.py --voir image.webp …           dit seulement ce qui serait flouté
"""
import difflib
import re
import sys
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np

SEUIL = 0.25         # en dessous, le détecteur se trompe trop souvent (calandres, phares, numéros de course)
MODELE = "yolo-v9-s-608-license-plate-end2end"  # le plus grand modèle : cadre les plaques penchées en entier


@lru_cache(maxsize=1)
def _detecteur():
    from open_image_models import create_detector
    return create_detector(MODELE, conf_thresh=0.1)


LECTEURS = ("cct-s-v2-global-model", "cct-xs-v2-global-model", "cct-s-v1-global-model", "cct-xs-v1-global-model")
SOSIES = str.maketrans("0158269", "OISBZGG")   # chiffres et lettres que la lecture confond
EXEMPLES = Path(__file__).resolve().parent.parent / "data" / "plaques-exemples.json"
# Le robot décide seul (Isaac, 31/12/2026 : « qu'il m'adapte directement la photo sans passer par toi »). Sur une voiture
# de route, dans l'hésitation il EFFACE : effacer une plaque d'exposition ne gêne personne, oublier une vraie plaque si.
# Sur une voiture de course, couverte de publicités, il n'efface que s'il est sûr. Entre DOUTE et le seuil : coup d'œil.
SUR_ROUTE, SUR_COURSE, DOUTE = .30, .65, .15


@lru_cache(maxsize=1)
def _lecteurs():
    from fast_plate_ocr import LicensePlateRecognizer
    return [LicensePlateRecognizer(m) for m in LECTEURS]


@lru_cache(maxsize=1)
def _trieur():
    """Quatre petits modèles entraînés sur les exemples triés à l'œil ; leur avis est la moyenne des quatre."""
    import json
    from sklearn.ensemble import ExtraTreesClassifier, GradientBoostingClassifier, RandomForestClassifier
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    ex = np.array(json.loads(EXEMPLES.read_text(encoding="utf-8"))["exemples"], float)
    modeles = [RandomForestClassifier(500, min_samples_leaf=2, random_state=0),
               ExtraTreesClassifier(500, min_samples_leaf=2, random_state=0),
               GradientBoostingClassifier(random_state=0, n_estimators=200, max_depth=3, subsample=.7, learning_rate=.07),
               make_pipeline(StandardScaler(), LogisticRegression(C=.3, max_iter=3000))]
    return [m.fit(ex[:, :-1], ex[:, -1]) for m in modeles]


def _propre(s):
    return re.sub("[^A-Z0-9]", "", str(s or "").upper())


def mesures(bgr, c, mots=(), course=False):
    """Ce que le trieur regarde. Quatre lecteurs lisent le cadre : sur une vraie plaque ils sont d'accord, sur un logo
    non. S'y ajoutent les couleurs, la forme, la place dans l'image et la ressemblance avec le nom du modèle.
    Les textes lus ne sont jamais enregistrés."""
    H, W = bgr.shape[:2]
    x1, y1, x2, y2, conf = c
    m = int((y2 - y1) * .05)
    vue = np.ascontiguousarray(bgr[max(0, y1 - m):y2 + m, max(0, x1 - m):x2 + m])
    T, moy, mini = [], [], []
    for lecteur in _lecteurs():
        lu = lecteur.run(vue, return_confidence=True)
        lu = lu[0] if isinstance(lu, list) else lu
        p = np.asarray(lu.char_probs if lu.char_probs is not None else [0])
        T.append(_propre(lu.plate)); moy.append(float(p.mean())); mini.append(float(p.min()))
    ressemble = lambda a, b: difflib.SequenceMatcher(None, a, b).ratio() if a or b else 1
    accord = [ressemble(T[a], T[b]) for a in range(4) for b in range(a)]
    t, ch = T[0], [sum(x.isdigit() for x in s) for s in T]
    noms = [_propre(x) for x in mots if x]
    noms += [a + b for a in noms for b in noms if a != b]
    nom = max([ressemble(s.translate(SOSIES), n.translate(SOSIES)) for s in T for n in noms if len(n) > 1 and s] or [0])
    v = [conf, *moy, *mini, np.mean(accord), min(accord), np.mean(ch), min(ch), max(ch), len(t), np.mean([len(s) for s in T]),
         ch[0] / max(1, len(t)), nom, sum(a.isdigit() != b.isdigit() for a, b in zip(t, t[1:])), (x2 - x1) / W, (y2 - y1) / H,
         (x2 - x1) / (y2 - y1), (y1 + y2) / 2 / H, abs((x1 + x2) / 2 / W - .5), course, not t, np.mean([not s for s in T])]
    masque, (X1, Y1, X2, Y2), sure, val, sens = _contour(bgr, c)
    z, d = bgr[Y1:Y2, X1:X2], masque > .5
    if d.sum() < 30:
        d[:] = True
    f, ecart = _fond(z, d, sens)
    l = d & ~f
    tsv = lambda bgr1: cv2.cvtColor(np.uint8([[bgr1]]), cv2.COLOR_BGR2HSV)[0, 0].astype(float)
    hf = tsv(np.median(z[f], axis=0) if f.any() else np.zeros(3))
    hl = tsv(np.median(z[l], axis=0) if l.any() else np.zeros(3))
    dans = bgr[y1:y2, x1:x2]
    s = cv2.cvtColor(dans, cv2.COLOR_BGR2HSV)[..., 1]
    rond = lambda h: [np.cos(h[0] / 90 * np.pi) * h[1] / 255, np.sin(h[0] / 90 * np.pi) * h[1] / 255, h[1], h[2]]
    v += [sure, val, sens, ecart, l.sum() / d.sum(), *rond(hf), *rond(hl), s.mean(), s.std(),
          cv2.Laplacian(cv2.cvtColor(dans, cv2.COLOR_BGR2GRAY), cv2.CV_64F).std()]
    return [float(x) for x in v]


def avis(bgr, c, mots=(), course=False):
    """Probabilité (0 à 1) que ce cadre soit une vraie plaque d'immatriculation."""
    x = np.array([mesures(bgr, c, mots, course)])
    return float(np.mean([m.predict_proba(x)[0, 1] for m in _trieur()]))


def trouver(bgr, seuil=SEUIL):
    """Cadres (x1, y1, x2, y2, confiance) de tout ce qui ressemble à une plaque.
    La photo est regardée en entier, puis de plus près par morceaux qui se chevauchent : c'est ainsi que se voient les
    petites plaques, les plaques sombres des voitures anciennes et celles des autos à l'arrière-plan."""
    H, W = bgr.shape[:2]
    vues = [(0, 0, bgr)] + [(x, H // 5, np.ascontiguousarray(bgr[H // 5:, x:x + W // 2])) for x in (0, W // 4, W // 2)]
    cadres = []
    for X, Y, vue in vues:
        nouveaux = []
        for d in _detecteur().predict(vue):
            b, conf = d.bounding_box, float(d.confidence)
            x1, y1, x2, y2 = max(0, b.x1 + X), max(0, b.y1 + Y), min(W, b.x2 + X), min(H, b.y2 + Y)
            l, h = x2 - x1, y2 - y1
            if conf < seuil or l < 8 or h < 5:
                continue
            if l > 0.42 * W or h > 0.25 * H or h > 1.6 * l:   # trop grand ou debout : pas une plaque
                continue
            # Morceau coupé au bord d'une vue, ou cadre déjà vu : on garde le premier trouvé.
            if any(min(x2, c[2]) > max(x1, c[0]) and min(y2, c[3]) > max(y1, c[1]) for c in cadres):
                continue
            nouveaux.append((x1, y1, x2, y2, conf))
        cadres += nouveaux
    return cadres


def _preciser(bgr, c):
    """Second regard, de près : sur une plaque très penchée, le premier cadre n'en couvre parfois qu'un bout."""
    H, W = bgr.shape[:2]
    l, h = c[2] - c[0], c[3] - c[1]
    m = int(max(l * 1.1, h * 1.6, 40))
    X, Y = max(0, c[0] - m), max(0, c[1] - m)
    vue = bgr[Y:min(H, c[3] + m), X:min(W, c[2] + m)]
    mieux = c
    for d in _detecteur().predict(np.ascontiguousarray(vue)):
        b, conf = d.bounding_box, float(d.confidence)
        n = (max(0, b.x1 + X), max(0, b.y1 + Y), min(W, b.x2 + X), min(H, b.y2 + Y), c[4])
        commun = max(0, min(n[2], c[2]) - max(n[0], c[0])) * max(0, min(n[3], c[3]) - max(n[1], c[1]))
        if conf >= .5 and commun > .6 * l * h and (n[2] - n[0]) * (n[3] - n[1]) < 5 * l * h and conf >= c[4] - .1:
            mieux = n
            break
    return mieux


def _fond(z, dedans, sens=None):
    """Pixels du fond de la plaque : on sépare clair et foncé, et on garde le groupe le plus nombreux.
    (Les caractères, et la bande bleue européenne, sont dans l'autre groupe.)"""
    g = cv2.cvtColor(z, cv2.COLOR_BGR2GRAY)
    v = g[dedans]
    s, _ = cv2.threshold(v.reshape(-1, 1), 0, 255, cv2.THRESH_OTSU)
    clair = v > s
    ecart = float(np.abs(z[dedans][clair].mean(axis=0) - z[dedans][~clair].mean(axis=0)).max()) if clair.any() and (~clair).any() else 0.0
    if sens is None:
        sens = clair.mean() >= .5
    return dedans & ((g > s) == sens), ecart


def _contour(bgr, cadre):
    """Essaie plaque claire à lettres foncées, puis l'inverse, et garde la forme la mieux dessinée."""
    a, b = _contour_sens(bgr, cadre, True), _contour_sens(bgr, cadre, False)
    return a if a[3] >= b[3] else b


def _contour_sens(bgr, cadre, sens):
    """Zone agrandie autour de la plaque et masque de son vrai contour, même penchée ou de travers.

    Le détecteur donne un cadre droit. Une plaque penchée touche ce cadre par ses quatre coins : on essaie donc
    tous les parallélogrammes possibles et on garde celui dont les bords suivent le mieux un vrai changement
    de couleur (plaque à l'intérieur, voiture à l'extérieur)."""
    H, W = bgr.shape[:2]
    x1, y1, x2, y2 = cadre[:4]
    l, h = x2 - x1, y2 - y1
    mx, my = max(4, int(l * .18)), max(4, int(h * .35))
    X1, Y1, X2, Y2 = max(0, x1 - mx), max(0, y1 - my), min(W, x2 + mx), min(H, y2 + my)
    zone = bgr[Y1:Y2, X1:X2]
    e = 320 / zone.shape[1]
    z = cv2.resize(zone, None, fx=e, fy=e, interpolation=cv2.INTER_CUBIC if e > 1 else cv2.INTER_AREA)
    z = cv2.GaussianBlur(z, (0, 0), 1.2).astype(np.float32)
    zh, zw = z.shape[:2]
    a1, b1, a2, b2 = [v * e for v in (x1 - X1, y1 - Y1, x2 - X1, y2 - Y1)]
    bl, bh = a2 - a1, b2 - b1
    # Les caractères : taches de l'autre couleur, entières dans le cadre. La bonne forme les contient tous.
    cad = np.zeros((zh, zw), bool)
    cad[int(b1):int(b2) + 1, int(a1):int(a2) + 1] = True
    noyau = np.zeros_like(cad)
    noyau[int(b1 + .3 * bh):int(b2 - .3 * bh) + 1, int(a1 + .15 * bl):int(a2 - .15 * bl) + 1] = True
    z8 = z.astype(np.uint8)
    pfond, _ = _fond(z8, noyau, sens)
    if not pfond.any():
        pfond = noyau
    cf, cl = np.median(z[pfond], axis=0), np.median(z[noyau & ~pfond], axis=0) if (noyau & ~pfond).any() else np.zeros(3)
    lettre = (np.abs(z - cl).sum(axis=2) < np.abs(z - cf).sum(axis=2)) & cad
    _, et = cv2.connectedComponents(lettre.astype(np.uint8))
    bord = cad & ~(cv2.erode(cad.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0)
    lettre &= ~np.isin(et, np.unique(et[bord & lettre]))
    ly, lx = np.nonzero(lettre)
    # Aucune vraie lettre avec ce choix clair/foncé : c'est sans doute l'autre qui est le bon.
    malus = .35 * max(0, 1 - len(lx) / (.07 * bl * bh))
    if len(lx) > 400:
        ly, lx = ly[::len(lx) // 400], lx[::len(lx) // 400]

    def dans(q, px_, py_):
        d = np.ones(len(px_), bool)
        for i in range(4):
            (px, py), (rx, ry) = q[i], q[(i + 1) % 4]
            d &= (rx - px) * (py_ - py) - (ry - py) * (px_ - px) >= 0
        return d

    def oublies(q):
        """Part des caractères laissée hors de la forme."""
        return 1 - dans(q, lx, ly).mean() if len(lx) >= 20 else 0.0

    # Une bonne forme ne contient que la plaque : sa couleur de fond et ses lettres, pas du pare-chocs ni de l'herbe.
    uni = lettre | (np.abs(z - cf).max(axis=2) < 48)
    gy, gx = np.mgrid[b1:b2:18j, a1:a2:26j]
    gx, gy = gx.ravel().clip(0, zw - 1), gy.ravel().clip(0, zh - 1)
    guni = uni[gy.astype(int), gx.astype(int)]

    def impur(q):
        d = dans(q, gx, gy)
        return 1 - guni[d].mean() if d.sum() > 10 else 1.0

    pas = np.linspace(.06, .94, 22)[:, None]
    ec = max(2.5, bh * .06)

    def note(q):
        q = np.asarray(q, np.float32)
        c, bords = q.mean(axis=0), []
        for i in range(4):
            p, r = q[i], q[(i + 1) % 4]
            v = r - p
            n = np.array([v[1], -v[0]]) / max(1e-3, np.hypot(*v))
            if np.dot(n, (p + r) / 2 - c) < 0:
                n = -n
            pts = p + v * pas
            d, o = pts - n * ec, pts + n * ec
            ok = (o[:, 0] >= 0) & (o[:, 0] < zw - 1) & (o[:, 1] >= 0) & (o[:, 1] < zh - 1)
            if ok.sum() < 8:           # plaque coupée par le bord de la photo
                bords.append(.6)
                continue
            d, o = d[ok].clip(0, [zw - 1, zh - 1]).astype(int), o[ok].astype(int)
            diff = np.abs(z[d[:, 1], d[:, 0]] - z[o[:, 1], o[:, 0]]).max(axis=1)
            bords.append(float(np.minimum(diff, 45).mean() / 45))
        return (sum(bords) / 4 + .4 * min(bords)) / 1.4

    def quad(pente, biais, r1, r2, r3, r4):
        g, d, ht, ba = a1 + r1 * bl, a2 - r2 * bl, b1 + r3 * bh, b2 - r4 * bh
        dy, dx = pente * bh, biais * bh
        q = [[g, ht], [d, ht + dy], [d, ba], [g, ba - dy]] if dy >= 0 else [[g, ht - dy], [d, ht], [d, ba + dy], [g, ba]]
        if dx >= 0:                     # côtés gauche et droit inclinés
            q[0][0] += dx; q[2][0] -= dx
        else:
            q[3][0] -= dx; q[1][0] += dx
        return q

    borne = min(.8, 1.1 * bl / bh)
    essais = [(p, b, 0, 0, 0, 0) for p in np.linspace(-borne, borne, 41) for b in (-.4, -.2, -.1, 0, .1, .2, .4)]
    # À note égale on préfère la plus grande forme : mieux vaut couvrir un peu trop que laisser un chiffre.
    val = lambda k: note(quad(*k)) - 1.5 * oublies(quad(*k)) - .8 * impur(quad(*k)) - .10 * abs(k[0]) - .12 * abs(k[1]) - .5 * sum(max(0, r) for r in k[2:]) - .25 * sum(max(0, -r) for r in k[2:])
    mieux = max(essais, key=val)
    for _ in range(2):                  # on affine bord par bord
        for j, pasj in ((2, .02), (3, .02), (4, .05), (5, .05), (0, .02), (1, .04)):
            mieux = max((tuple(v + (s * pasj if i == j else 0) for i, v in enumerate(mieux)) for s in (-3, -2, -1, 0, 1, 2, 3)), key=val)
    q = np.asarray(quad(*mieux), np.float32)
    c = q.mean(axis=0)
    q = c + (q - c) * (1 + 1.5 / max(8, bh))
    grand = 4
    masque = np.zeros(((Y2 - Y1) * grand, (X2 - X1) * grand), np.uint8)
    cv2.fillConvexPoly(masque, np.round(q / e * grand).astype(np.int32), 1)
    masque = cv2.resize(masque.astype(np.float32), (X2 - X1, Y2 - Y1), interpolation=cv2.INTER_AREA)
    return masque, (X1, Y1, X2, Y2), note(quad(*mieux)), val(mieux) - malus, sens


def _effacer(sortie, bgr, c, alea, forme=None):
    """Efface les caractères d'une plaque dans `sortie`. Rend vrai si quelque chose a été changé.
    `forme` : contour donné à la main (points x, y), pour les rares photos où le robot se trompe."""
    H, W = bgr.shape[:2]
    h = c[3] - c[1]
    m, (X1, Y1, X2, Y2), sure, _, sens = _contour(bgr, c)
    lettres_seules = sure < .58      # plaque sombre sur pare-chocs sombre : pas de contour fiable
    if forme is not None:
        m, lettres_seules = np.zeros((Y2 - Y1, X2 - X1), np.uint8), False
        cv2.fillPoly(m, [np.round(np.asarray(forme) - (X1, Y1)).astype(np.int32)], 1)
        m = m.astype(np.float32)
    if lettres_seules:
        m = np.zeros((Y2 - Y1, X2 - X1), np.float32)
        m[c[1] - Y1:c[3] - Y1, c[0] - X1:c[2] - X1] = 1
    z8, z = bgr[Y1:Y2, X1:X2], sortie[Y1:Y2, X1:X2].copy()
    dedans = m > .5
    r = max(1, int(h * .07))
    coeur = cv2.erode(dedans.astype(np.uint8), np.ones((2 * r + 1, 2 * r + 1), np.uint8)) > 0
    if not coeur.any():
        coeur = dedans
    # Le liseré, juste à l'intérieur du bord, n'a presque jamais de lettre : s'il est net, il donne la couleur du fond.
    r2 = max(r + 1, int(h * .16))
    lisere = coeur & ~(cv2.erode(dedans.astype(np.uint8), np.ones((2 * r2 + 1, 2 * r2 + 1), np.uint8)) > 0)
    if lisere.sum() > 8 and not lettres_seules:
        clairs = _fond(z8, coeur, True)[0]
        sens = bool(.35 * clairs[lisere].mean() + .65 * clairs[coeur].mean() + (.03 if sens else -.03) >= .47)
    fond, ecart = _fond(z8, coeur, sens)
    if not fond.any():
        return False
    if ecart < 14:                  # plaque déjà blanche ou déjà floutée : on n'y touche pas
        return False
    # On étale la seule couleur de fond de la plaque : elle garde sa teinte et sa lumière, le pare-chocs ne bave
    # pas dedans, ni elle dehors. Un reste de flou évite l'effet « collé ».
    def etaler(poids, sx, sy):
        num = cv2.GaussianBlur(z * poids[..., None], (0, 0), sx, sigmaY=sy)
        return num / np.maximum(cv2.GaussianBlur(poids, (0, 0), sx, sigmaY=sy)[..., None], 1e-3)
    s = max(2.5, h * .5)
    if lettres_seules:
        lettres = (dedans & ~fond & (np.abs(z8.astype(np.float32) - np.median(z8[fond], axis=0)).max(axis=2) > 16)).astype(np.uint8)
        # Ce qui touche le bord du cadre est la voiture autour de la plaque, pas une lettre.
        _, et = cv2.connectedComponents(lettres)
        bord = dedans & ~(cv2.erode(dedans.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0)
        seules = (lettres > 0) & ~np.isin(et, np.unique(et[bord & (lettres > 0)]))
        if seules.sum() > .06 * dedans.sum():
            lettres = seules.astype(np.uint8)
        else:
            # Ni contour ni lettres fiables : un vrai flou, fondu tout autour, plutôt qu'un aplat au mauvais endroit.
            m2 = np.zeros_like(m)
            cv2.ellipse(m2, ((c[0] + c[2]) // 2 - X1, (c[1] + c[3]) // 2 - Y1), (int((c[2] - c[0]) * .56), int(h * .6)), 0, 0, 360, 1, -1)
            a = cv2.GaussianBlur(m2, (0, 0), max(2, h * .07))[..., None]
            lisse = cv2.GaussianBlur(z, (0, 0), max(3, h * .17)) + alea.normal(0, 1.6, z.shape[:2])[..., None]
            sortie[Y1:Y2, X1:X2] = z * (1 - a) + lisse * a
            return True
        k = max(3, int(h * .12)) | 1
        lettres = cv2.dilate(lettres, np.ones((k, k), np.uint8))
        propre = (fond & (lettres == 0)).astype(np.float32)
        if propre.sum() < 20:
            propre = fond.astype(np.float32)
        lisse = etaler(propre, s * .7, s * .6)
        a = cv2.GaussianBlur(lettres.astype(np.float32), (0, 0), max(.6, h * .03))[..., None]
    else:
        lisse = .85 * etaler(fond.astype(np.float32), s, s * .7) + .15 * etaler(dedans.astype(np.float32), s, s * .6)
        a = cv2.GaussianBlur(m, (0, 0), max(.5, h * .02))[..., None]
    lisse += alea.normal(0, 1.6, z.shape[:2])[..., None]
    sortie[Y1:Y2, X1:X2] = z * (1 - a) + lisse * a
    return True


def flouter(bgr, mots=(), course=False, seuil=SEUIL):
    """Rend (photo aux plaques effacées, nombre effacé, nombre de cas douteux). L'original n'est pas modifié.
    `mots` : marque et noms du modèle ; `course` : voiture de course, couverte de publicités."""
    sortie = bgr.astype(np.float32).copy()
    alea, n, doutes = np.random.default_rng(1), 0, 0
    for c in trouver(bgr, seuil):
        p = avis(bgr, c, mots, course)
        if p >= (SUR_COURSE if course else SUR_ROUTE):
            n += _effacer(sortie, bgr, c, alea)
        elif p >= DOUTE:
            doutes += 1
    return np.clip(sortie, 0, 255).astype(np.uint8), n, doutes


def flouter_fichier(chemin, mots=(), course=False, seuil=SEUIL):
    """Efface sur place les plaques d'une photo ; n'y touche pas du tout s'il n'y en a pas. Rend (effacées, douteuses)."""
    from PIL import Image
    chemin = Path(chemin)
    bgr = cv2.cvtColor(np.asarray(Image.open(chemin).convert("RGB")), cv2.COLOR_RGB2BGR)
    neuf, n, doutes = flouter(bgr, mots, course, seuil)
    if n:
        enregistrer(neuf, chemin)
    return n, doutes


def enregistrer(bgr, chemin):
    from PIL import Image
    from ia_photos import QUALITE_WEBP
    # Même qualité que les autres photos : sinon, une photo à la plaque effacée redevenait lourde. (Claude, IA)
    reglages = {"quality": QUALITE_WEBP, "method": 6} if Path(chemin).suffix == ".webp" else {"quality": 90}
    Image.fromarray(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)).save(chemin, **reglages)


if __name__ == "__main__":
    for f in [a for a in sys.argv[1:] if not a.startswith("--")]:
        if "--voir" in sys.argv:
            im = cv2.imread(f)
            print(f, [(c[:4], round(avis(im, c), 2)) for c in trouver(im)])
        else:
            print(f, "effacées, douteuses :", flouter_fichier(f))
