"""Met les logos PNG au bon format : WebP sans perte, 480 × 240 pixels au plus.

Décision d'Isaac (27/12/2026). Un logo est affiché au plus à environ 80 × 36 points sur une carte ;
agrandi sur une tablette à un écran très fin, ça fait environ 380 × 170 pixels : 480 × 240 laisse de la
marge. Sans perte (lossless) pour garder des bords nets. Les logos SVG (dessins vectoriels, déjà légers)
ne changent pas. Met aussi à jour les chemins dans data/cartes.json. (Claude, IA)

    python3 scripts/logos_webp.py
"""
import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
LOGOS = ROOT / "images" / "logos"
CARTES = ROOT / "data" / "cartes.json"
MAX = (480, 240)


def main():
    changes = {}
    avant = apres = 0
    for png in sorted(LOGOS.glob("*.png")):
        webp = png.with_suffix(".webp")
        with Image.open(png) as im:
            im = im.convert("RGBA")
            im.thumbnail(MAX, Image.LANCZOS)  # ne grandit jamais une petite image
            im.save(webp, "WEBP", lossless=True, method=6)
        avant += png.stat().st_size
        apres += webp.stat().st_size
        changes[png.relative_to(ROOT).as_posix()] = webp.relative_to(ROOT).as_posix()
        png.unlink()
    cartes = json.loads(CARTES.read_text(encoding="utf-8"))
    n = 0
    for c in cartes:
        for k, v in list(c.items()):
            if isinstance(v, str) and v in changes:
                c[k] = changes[v]
                n += 1
    CARTES.write_text(json.dumps(cartes, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{len(changes)} logos : {avant / 1024:.0f} Ko → {apres / 1024:.0f} Ko ; {n} chemins mis à jour")


if __name__ == "__main__":
    main()
