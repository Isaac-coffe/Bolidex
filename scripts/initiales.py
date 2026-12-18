#!/usr/bin/env python3
"""Fabrique le badge d'initiales d'une marque à partir de son logo en longueur.

On garde les deux premières lettres du logo texte (même police, même couleur),
pour les marques dont l'emblème carré n'est pas disponible sous licence libre.
Usage : python scripts/initiales.py images/logos/porsche-texte.svg images/logos/porsche-initiales.svg
"""
import io
import re
import sys
from pathlib import Path

import cairosvg
import numpy as np
from PIL import Image

SCALE = 4  # rendu agrandi pour bien voir les espaces entre les lettres


def svg_size(text):
    root = re.search(r"<svg\b[^>]*>", text, re.S).group(0)
    vb = re.search(r'viewBox="([^"]+)"', root)
    if vb:
        x, y, w, h = map(float, re.split(r"[ ,]+", vb.group(1).strip()))
        return x, y, w, h
    num = lambda name: float(re.match(r"[\d.]+", re.search(rf'\b{name}="([^"]+)"', root).group(1)).group(0))
    return 0.0, 0.0, num("width"), num("height")


def glyph_columns(text, w, h):
    png = cairosvg.svg2png(bytestring=text.encode(), output_width=int(w * SCALE), output_height=int(h * SCALE))
    alpha = np.asarray(Image.open(io.BytesIO(png)).convert("RGBA"))[:, :, 3]
    filled = alpha.max(axis=0) > 40
    runs, start = [], None
    for x, on in enumerate(list(filled) + [False]):
        if on and start is None:
            start = x
        elif not on and start is not None:
            runs.append([start, x])
            start = None
    # fusionne les morceaux trop proches (une même lettre en plusieurs traits)
    gap = max(2, int(0.012 * len(filled)))
    merged = []
    for run in runs:
        if merged and run[0] - merged[-1][1] <= gap:
            merged[-1][1] = run[1]
        else:
            merged.append(run)
    rows = np.where(alpha.max(axis=1) > 40)[0]
    return merged, rows.min(), rows.max() + 1


def make(source, target, letters=2):
    text = Path(source).read_text(encoding="utf-8")
    x0, y0, w, h = svg_size(text)
    glyphs, top, bottom = glyph_columns(text, w, h)
    if len(glyphs) < letters:
        raise SystemExit(f"Moins de {letters} lettres trouvées dans {source}")
    left, right = glyphs[0][0] / SCALE, glyphs[letters - 1][1] / SCALE
    top, bottom = top / SCALE, bottom / SCALE
    pad = (bottom - top) * 0.08
    box = f"{x0 + left - pad:.2f} {y0 + top - pad:.2f} {right - left + 2 * pad:.2f} {bottom - top + 2 * pad:.2f}"
    root = re.search(r"<svg\b[^>]*>", text, re.S).group(0)
    new_root = re.sub(r'\s(width|height|viewBox)="[^"]*"', "", root)
    new_root = new_root.replace("<svg", f'<svg viewBox="{box}"', 1)
    Path(target).write_text(text.replace(root, new_root, 1), encoding="utf-8")
    print(f"Initiales écrites : {target} ({letters} lettres)")


if __name__ == "__main__":
    make(sys.argv[1], sys.argv[2])
