"""Convertit une fois toutes les photos des cartes du JPEG au WebP (qualité : QUALITE_WEBP, dans ia_photos.py).

Décision d'Isaac (décembre 2026). La photo reste la même (même cadrage, même flou) :
seul le format change, en gardant 1 200 pixels de large au plus. Le script met à jour
le chemin « image » des cartes et efface le JPEG. On peut le relancer sans risque : il
ne touche qu'aux photos encore en JPEG. (Claude, IA.)

    python3 scripts/convertir_webp.py
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ia_photos import QUALITE_WEBP  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
CARTES = ROOT / "data" / "cartes.json"


def convertir(relatif):
    src = ROOT / relatif
    dest = src.with_suffix(".webp")
    with Image.open(src) as img:
        img = img.convert("RGB")
        if img.width > 1200:
            img = img.resize((1200, round(img.height * 1200 / img.width)), Image.LANCZOS)
        img.save(dest, "WEBP", quality=QUALITE_WEBP, method=6)
    with Image.open(dest) as verif:  # le fichier se relit bien, à la même taille
        verif.load()
        assert verif.size == img.size
    return relatif, dest.relative_to(ROOT).as_posix(), src.stat().st_size, dest.stat().st_size


def main():
    cartes = json.loads(CARTES.read_text(encoding="utf-8"))
    a_faire = sorted({c["image"] for c in cartes if c.get("image", "").endswith(".jpg")})
    with ProcessPoolExecutor(2) as ex:
        faits = dict((r[0], r) for r in ex.map(convertir, a_faire, chunksize=8))
    avant = apres = 0
    for c in cartes:
        r = faits.get(c.get("image"))
        if r:
            c["image"] = r[1]
    CARTES.write_text(json.dumps(cartes, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for relatif, _, a, b in faits.values():
        (ROOT / relatif).unlink()
        avant, apres = avant + a, apres + b
    print(f"{len(faits)} photos converties : {avant / 2**20:.0f} Mo → {apres / 2**20:.0f} Mo")


if __name__ == "__main__":
    main()
