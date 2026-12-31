#!/usr/bin/env python3
"""Range les photos des cartes dans le dépôt Bolidex-photos (Isaac Coffe et Claude, 31/12/2026).

Les photos ne vont plus dans ce dépôt, trop lourd à la longue : les robots les rangent dans Bolidex-photos, que
Cloudflare met en ligne. Dans data/cartes.json, le chemin garde la même forme : images/voitures/<liste>/<nom>.webp.

Une photo nouvelle ou changée reçoit toujours un nouveau nom (<carte>-<empreinte>.webp). Ainsi, la photo et le crédit
du jeu en ligne ne changent qu'à la fusion de la pull request, et les téléphones ne gardent pas l'ancienne photo.

Usage :
  python scripts/photos_depot.py apporter          avant le robot : copie ici les photos de Bolidex-photos
  python scripts/photos_depot.py ranger [--groupe] après le robot : envoie les photos nouvelles ou changées
                                                   (--groupe : sans mise en ligne, faite ensuite par « publier »)
  python scripts/photos_depot.py publier           une seule mise en ligne pour tout le lot
« ranger » et « publier » ont besoin de la clé PHOTOS_TOKEN (secret du dépôt, jamais écrite dans un fichier).
"""
import hashlib
import io
import json
import os
import random
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
CARTES = RACINE / "data" / "cartes.json"
PHOTOS = "images/voitures"
COPIE = Path(os.environ.get("RUNNER_TEMP") or tempfile.gettempdir()) / "bolidex-photos"
ADRESSE = os.environ.get("PHOTOS_DEPOT") or "https://github.com/Isaac-coffe/Bolidex-photos.git"
SANS_MISE_EN_LIGNE = "[CF-Pages-Skip] "  # préfixe compris par Cloudflare Pages


def git(*args, dossier=COPIE, verifier=True):
    return subprocess.run(["git", *args], cwd=dossier, check=verifier, capture_output=True, text=True)


def adresse_envoi():
    if not ADRESSE.startswith("https://"):
        return ADRESSE  # essais sur un dépôt local
    cle = (os.environ.get("PHOTOS_TOKEN") or "").strip()
    if not cle:
        raise SystemExit("Clé PHOTOS_TOKEN absente ou expirée : les photos ne peuvent pas être rangées dans Bolidex-photos.")
    return ADRESSE.replace("https://", f"https://x-access-token:{cle}@")


def cloner():
    shutil.rmtree(COPIE, ignore_errors=True)
    subprocess.run(["git", "clone", "-q", "--depth", "1", ADRESSE, str(COPIE)], check=True)


def envoyer(message):
    """Dépose et envoie. Plusieurs copies du robot peuvent envoyer en même temps : on récupère et on réessaie."""
    vers = adresse_envoi()
    git("-c", "user.name=Claude (IA)", "-c", "user.email=noreply@anthropic.com", "commit", "-q", "-m", message)
    for _ in range(10):
        if git("push", "-q", vers, "HEAD:main", verifier=False).returncode == 0:
            return
        time.sleep(random.uniform(1, 6))
        git("fetch", "-q", "origin", "main")
        git("-c", "user.name=Claude (IA)", "-c", "user.email=noreply@anthropic.com", "rebase", "-q", "FETCH_HEAD", verifier=False)
    # Le détail de l'erreur n'est pas affiché : il pourrait contenir l'adresse avec la clé.
    raise SystemExit("Envoi impossible vers Bolidex-photos : clé PHOTOS_TOKEN refusée ou expirée, ou réseau en panne.")


def apporter():
    adresse_envoi()  # clé absente : on s'arrête tout de suite, pas après une heure de travail
    cloner()
    shutil.copytree(COPIE / "site" / PHOTOS, RACINE / PHOTOS, dirs_exist_ok=True)
    print(sum(1 for f in (COPIE / "site" / PHOTOS).rglob("*") if f.is_file()), "photos apportées")


def au_format(chemin):
    """Octets de la photo en WebP. Une photo brute (JPEG), pas encore préparée, est convertie."""
    if chemin.suffix == ".webp":
        return chemin.read_bytes()
    from PIL import Image
    with Image.open(chemin) as img:
        img = img.convert("RGB")
    if img.width > 1200:
        img = img.resize((1200, round(img.height * 1200 / img.width)), Image.LANCZOS)
    sortie = io.BytesIO()
    img.save(sortie, "WEBP", quality=75, method=6)
    return sortie.getvalue()


def ranger(groupe):
    if not COPIE.exists():
        raise SystemExit("Lancer d'abord « apporter ».")
    cartes = json.loads(CARTES.read_text(encoding="utf-8"))
    rangees = 0
    for carte in cartes:
        chemin = carte.get("image") or ""
        if not chemin.startswith(PHOTOS + "/"):
            continue
        ici, la_bas = RACINE / chemin, COPIE / "site" / chemin
        if not ici.exists():
            if not la_bas.exists():
                print(f"Attention : photo introuvable pour {carte['id']} ({chemin})")
            continue
        if la_bas.exists() and la_bas.read_bytes() == ici.read_bytes():
            continue
        octets = au_format(ici)
        nouveau = f"{Path(chemin).parent.as_posix()}/{carte['id']}-{hashlib.sha256(octets).hexdigest()[:8]}.webp"
        cible = COPIE / "site" / nouveau
        cible.parent.mkdir(parents=True, exist_ok=True)
        cible.write_bytes(octets)
        carte["image"] = nouveau
        rangees += 1
    git("add", "-A", "--", "site")
    if git("diff", "--cached", "--quiet", verifier=False).returncode:
        envoyer(f"{SANS_MISE_EN_LIGNE if groupe else ''}{rangees} photo(s) rangée(s) par les robots — Claude (IA)")
    if rangees:  # seulement une fois les photos bien arrivées
        CARTES.write_text(json.dumps(cartes, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    # Aucune photo ne doit partir dans ce dépôt : on remet le dossier comme avant le robot.
    shutil.rmtree(RACINE / PHOTOS, ignore_errors=True)
    if git("ls-files", "--", PHOTOS, dossier=RACINE).stdout.strip():
        git("checkout", "-q", "--", PHOTOS, dossier=RACINE)
    print(rangees, "photo(s) rangée(s) dans Bolidex-photos")


def publier():
    cloner()
    if not git("log", "-1", "--format=%s").stdout.startswith(SANS_MISE_EN_LIGNE.strip()):
        print("Tout est déjà en ligne")
        return
    (COPIE / "site" / "version.txt").write_text(time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime()) + "\n", encoding="utf-8")
    git("add", "--", "site/version.txt")
    envoyer("Mise en ligne des nouvelles photos — Claude (IA)")
    print("Mise en ligne demandée à Cloudflare")


if __name__ == "__main__":
    action = sys.argv[1] if len(sys.argv) > 1 else ""
    if action == "apporter":
        apporter()
    elif action == "ranger":
        ranger("--groupe" in sys.argv)
    elif action == "publier":
        publier()
    else:
        raise SystemExit(__doc__)
