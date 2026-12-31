#!/usr/bin/env python3
"""Robots en parallèle, un seul écrivain (Claude, IA, 23/12/2026).

Quand un robot traite plusieurs listes, GitHub lance une copie par liste, en même temps. Aucune copie ne
dépose rien : chacune « emballe » son travail dans un paquet (les cartes qu'elle a changées, les fichiers
qu'elle a ajoutés, modifiés ou supprimés, ses rapports). Une dernière étape « déballe » tous les paquets sur
une seule copie du dépôt, puis dépose le tout en une fois. La règle d'Isaac est respectée : jamais deux
robots qui écrivent data/cartes.json en même temps.

Usage :
  python scripts/paquet.py emballer <liste> <dossier>     (dans chaque copie, après le robot)
  python scripts/paquet.py deballer <dossier> [<dossier>…] (étape finale, dans l'ordre des listes)
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
CARTES = RACINE / "data" / "cartes.json"


def git(*args):
    return subprocess.run(["git", *args], cwd=RACINE, check=True, capture_output=True, text=True).stdout


def rapport(chemin):
    return chemin.startswith("data/rapport") and chemin.endswith(".md")


def emballer(liste, dossier):
    out = Path(dossier)
    out.mkdir(parents=True, exist_ok=True)
    avant = {c["id"]: c for c in json.loads(git("show", "HEAD:data/cartes.json"))}
    apres = json.loads(CARTES.read_text(encoding="utf-8"))
    changees = {c["id"]: c for c in apres if avant.get(c["id"]) != c}
    (out / "cartes.json").write_text(json.dumps(changees, ensure_ascii=False, indent=1), encoding="utf-8")
    supprimes, copies = [], 0
    git("add", "-A", "--", "data", "images")
    for ligne in git("diff", "--cached", "--name-status", "--no-renames", "--", "data", "images").splitlines():
        etat, chemin = ligne.split("\t", 1)
        if chemin == "data/cartes.json":
            continue
        if etat == "D":
            supprimes.append(chemin)
            continue
        cible = out / ("rapports" if rapport(chemin) else "fichiers") / chemin
        cible.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(RACINE / chemin, cible)
        copies += 1
    (out / "supprimes.txt").write_text("\n".join(supprimes) + "\n", encoding="utf-8")
    (out / "liste.txt").write_text(liste + "\n", encoding="utf-8")
    print(f"Paquet {liste} : {len(changees)} carte(s) changée(s), {copies} fichier(s), {len(supprimes)} suppression(s)")


def sans_repetition(morceaux):
    """Rapports de toutes les copies à la suite, chaque ligne une seule fois (Claude, IA, 31/12/2026) : data/rapport.md
    parle de toutes les cartes, et 125 copies faisaient 149 Mo, refusés par GitHub (100 Mo au plus)."""
    if len(morceaux) == 1:
        return morceaux[0]
    vues, lignes = set(), []
    for m in morceaux:
        for ligne in m.split("\n"):
            if ligne.strip():
                if ligne in vues:
                    continue
                vues.add(ligne)
            elif lignes and not lignes[-1].strip():
                continue
            lignes.append(ligne)
        lignes.append("")
    return "\n".join(lignes)


def deballer(dossiers):
    cartes = json.loads(CARTES.read_text(encoding="utf-8"))
    index = {c["id"]: i for i, c in enumerate(cartes)}
    deja, rapports = {}, {}
    for d in map(Path, dossiers):
        if not (d / "cartes.json").exists():
            print(f"{d} : paquet absent (cette copie du robot a échoué), ignoré")
            continue
        liste = (d / "liste.txt").read_text(encoding="utf-8").strip()
        changees = json.loads((d / "cartes.json").read_text(encoding="utf-8"))
        for cid, carte in changees.items():
            if cid in deja:
                print(f"Attention : {cid} changée par {deja[cid]} et par {liste} ; on garde {liste}")
            deja[cid] = liste
            if cid in index:
                cartes[index[cid]] = carte
            else:
                index[cid] = len(cartes)
                cartes.append(carte)
        fichiers = d / "fichiers"
        if fichiers.exists():
            for f in fichiers.rglob("*"):
                if f.is_file():
                    cible = RACINE / f.relative_to(fichiers)
                    cible.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(f, cible)
        for chemin in (d / "supprimes.txt").read_text(encoding="utf-8").split():
            (RACINE / chemin).unlink(missing_ok=True)
        rap = d / "rapports"
        if rap.exists():
            for f in sorted(rap.rglob("*.md")):
                rapports.setdefault(str(f.relative_to(rap)), []).append(f.read_text(encoding="utf-8"))
        print(f"Paquet {liste} déballé : {len(changees)} carte(s)")
    CARTES.write_text(json.dumps(cartes, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for chemin, morceaux in rapports.items():
        (RACINE / chemin).write_text(sans_repetition(morceaux), encoding="utf-8")


def cartes_de(liste, cartes):
    """Parmi les cartes demandées (« alp-m64,ms-bora »), celles de cette liste : chaque copie ne traite que
    les siennes. Rien d'écrit si aucune n'en fait partie."""
    import csv
    chemin = RACINE / "data" / "sources" / f"{liste}.csv"
    with chemin.open(encoding="utf-8-sig", newline="") as f:
        ids = {(r.get("id") or "").strip() for r in csv.DictReader(f)}
    print(",".join(c for c in (x.strip() for x in cartes.split(",")) if c in ids))


if __name__ == "__main__":
    if len(sys.argv) >= 4 and sys.argv[1] == "emballer":
        emballer(sys.argv[2], sys.argv[3])
    elif len(sys.argv) == 4 and sys.argv[1] == "cartes":
        cartes_de(sys.argv[2], sys.argv[3])
    elif len(sys.argv) >= 3 and sys.argv[1] == "deballer":
        deballer(sys.argv[2:])
    else:
        raise SystemExit(__doc__)
