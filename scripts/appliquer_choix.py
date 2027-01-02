#!/usr/bin/env python3
"""Robot « Appliquer les choix » : pose sur les cartes les photos choisies dans la page de choix.

Il lit le texte de la demande GitHub (issue) envoyée par la page de choix :
    - 993gt2 : File:Porsche 993 GT2.jpg     → télécharge cette photo pour la carte
    - 956 : garder                          → valide la photo actuelle
    - 99x : aucune                          → retire la photo : aucune ne montre le bon modèle
    - 911 : retiree                         → carte décochée : retirée du jeu (sa photo reste validée)
    - 911 : validee                         → carte cochée « vue » par Isaac : photo validée, plus
                                              aucun robot n'y touche (ni remplacement, ni nouveau flou)
Chaque choix est aussi écrit dans la colonne `image_commons` du CSV, pour qu'aucun robot
ne le change plus jamais.
"""
import csv
import io
import json
import os
import re
import sys
from pathlib import Path
from urllib.parse import unquote

sys.path.insert(0, str(Path(__file__).resolve().parent))
import recuperer as R  # noqa: E402

CADRAGE = "Cadrage : coup d'œil à donner (robot des photos)."
LIGNE = re.compile(r"^- ([A-Za-z0-9][A-Za-z0-9_-]*) : (garder|aucune|validee|retiree|File:[^\n|<>]+?(?: \| entier)?)\s*$", re.M)


def main():
    corps = os.environ.get("CORPS", "")
    m = re.search(r"<!-- bolidex-choix marque=([a-z0-9_,-]+) -->", corps)
    if not m:
        raise SystemExit("Ce n'est pas une demande envoyée par la page de choix.")
    listes = [x for x in m.group(1).split(",") if x]  # une ou plusieurs listes (Claude, IA)
    choix = LIGNE.findall(corps)
    if not choix:
        print("Aucune photo à changer : seulement des remarques pour Claude.")
        return
    cards = json.loads(R.CARDS_PATH.read_text(encoding="utf-8"))
    by_id = {c["id"]: c for c in cards}
    tables = {}  # chemin du CSV → (colonnes, lignes)
    par_id = {}
    for liste in listes:
        csv_path = R.SOURCES_DIR / f"{liste}.csv"
        with csv_path.open(encoding="utf-8-sig", newline="") as f:
            lecteur = csv.DictReader(f)
            champs = list(lecteur.fieldnames)
            rows = list(lecteur)
        if "image_commons" not in champs:
            champs.append("image_commons")
        tables[csv_path] = (champs, rows)
        par_id.update({r["id"]: r for r in rows})
    faits = []
    for cid, valeur in choix:
        entier = False
        card, row = by_id.get(cid), par_id.get(cid)
        if not card or not row:
            print(f"Carte inconnue, ignorée : {cid}", file=sys.stderr)
            continue
        if valeur == "retiree":
            # Carte décochée dans la page Vérification : elle sort du jeu (plus affichée dans le
            # Bolidex) mais garde sa photo validée. Ajouté par Claude (IA).
            card.pop("validee", None)
            faits.append(f"{cid} → retirée du jeu")
            continue
        if valeur == "validee":
            # Ajouté par Claude (IA) : la case « vue » de la page Vérification valide la carte, qui
            # apparaît alors dans le Bolidex (champ validee), et fige sa photo si elle en a une.
            card["validee"] = True
            if card.get("image"):
                card["photo_validee"] = True
                fichier = unquote(card.get("sources", {}).get("image", "")).rsplit("File:", 1)[-1].replace("_", " ")
                if fichier:
                    row["image_commons"] = fichier
                card.pop("image_a_verifier", None)
                faits.append(f"{cid} → carte et photo validées")
            else:
                faits.append(f"{cid} → carte validée (sans photo)")
            continue
        if valeur == "aucune":
            # Carte volontairement sans photo : on retire l'actuelle, et « aucune » dans le CSV
            # empêche les robots d'en reposer une.
            if card.get("image"):
                (R.ROOT / card["image"]).unlink(missing_ok=True)
            for cle in ("image", "credit_image", "note_photo", "empreinte_photo", "photo_preparee", "image_a_verifier"):
                card.pop(cle, None)
            for cle in ("image", "credit_image"):
                card.get("sources", {}).pop(cle, None)
            card["image_choix"] = "aucune"
            row["image_commons"] = "aucune"
            faits.append(f"{cid} → pas de photo")
            continue
        if valeur == "garder":
            if not card.get("image"):
                continue
            fichier = unquote(card.get("sources", {}).get("image", "")).rsplit("File:", 1)[-1].replace("_", " ")
        else:
            # « File:… | entier » : garder toute la photo, sans recadrage sur la voiture (Claude, IA, 31/12/2026).
            valeur, _, option = valeur.partition(" | ")
            entier = option.strip() == "entier"
            fichier = valeur.removeprefix("File:").strip()
            image = R.download_vehicle_image(card, fichier, width=1600)
            if not image:
                print(f"Photo impossible à poser pour {cid} : {fichier}", file=sys.stderr)
                continue
            card["image"] = image["image"]
            card["credit_image"] = image["credit"]
            src = card.setdefault("sources", {})
            src["image"] = src["credit_image"] = image["source"]
        if fichier:
            row["image_commons"] = fichier
        if valeur != "garder" or card.get("photo_preparee") != fichier:
            try:
                from ia_photos import preparer
                image = R.download_vehicle_image(card, fichier, width=1600) if valeur == "garder" else True
                if image:
                    from ia_photos import empreinte
                    card["empreinte_photo"] = empreinte(R.ROOT / card["image"])
                    chemin = preparer(R.ROOT / card["image"], R.ROOT / card["image"], entier=entier, annee=card.get("debut"))  # enregistrée en WebP (Claude, IA)
                    card["image"] = chemin.relative_to(R.ROOT).as_posix()
                    card["photo_preparee"] = fichier
                    from ia_photos import PART_DOUTEUSE, PART_VOITURE
                    doute = (card.get("doute") or "").replace(CADRAGE, "").strip()
                    if PART_VOITURE.get(chemin.stem, 1) < PART_DOUTEUSE:
                        doute = f"{doute} {CADRAGE}".strip()
                    if doute or card.get("doute"):
                        card["doute"] = doute
            except Exception as error:
                print(f"Préparation impossible pour {cid} : {error}", file=sys.stderr)
        chemin = R.ROOT / card["image"]
        if chemin.suffix != ".webp" and chemin.exists():
            from ia_photos import en_webp
            card["image"] = en_webp(chemin).relative_to(R.ROOT).as_posix()  # jamais de photo brute laissée en JPEG
        if valeur != "garder":
            from photos import effacer_plaque
            effacer_plaque(card)
        card["image_choix"] = "manuel"
        if valeur != "garder":
            card.pop("photo_validee", None)  # nouvelle photo : à revoir
        card.pop("image_a_verifier", None)
        faits.append(f"{cid} → {fichier or 'photo actuelle'}")
    R.CARDS_PATH.write_text(json.dumps(cards, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for csv_path, (champs, rows) in tables.items():
        sortie = io.StringIO()
        w = csv.DictWriter(sortie, fieldnames=champs, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
        csv_path.write_text(sortie.getvalue(), encoding="utf-8")
    print("\n".join(["Choix appliqués :"] + faits))


if __name__ == "__main__":
    main()
