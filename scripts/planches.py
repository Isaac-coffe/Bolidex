#!/usr/bin/env python3
"""Planches de photos (Claude, IA, 30/12/2026, demande d'Isaac : « 604 cartes sans photo, aller chercher plus loin »).

Pour chaque carte SANS photo d'une liste, ce robot rassemble des photos candidates et en fait une planche
numérotée, que Claude regarde pour choisir la bonne (ou conclure qu'il n'y en a pas). Il ne modifie aucune
carte : le choix est ensuite posé par le robot « Appliquer les choix ».

Candidates, dans cet ordre (sans doublon, licences libres seulement) :
  1. celles déjà trouvées par le robot Photos (data/candidats/<liste>.json), même mal notées ;
  2. la photo de la fiche Wikidata (P18) ;
  3. les photos des articles Wikipédia de la carte, dans toutes les langues ;
  4. une recherche par nom (« marque + nom ») dans Wikimedia Commons.

Sortie (branche de travail, jamais fusionnée) :
  planches/<liste>/<id>.jpg     : la planche, 9 photos au plus, chacune avec son numéro ;
  data/planches/<liste>.json    : pour chaque carte, la liste numérotée des fichiers, licences et auteurs.

Usage : python scripts/planches.py <liste> [id,id…]
"""
import io
import json
import re
import sys
import time
from pathlib import Path

import requests
from PIL import Image, ImageDraw, ImageFont

RACINE = Path(__file__).resolve().parent.parent
CARTES = RACINE / "data" / "cartes.json"
AGENT = "Bolidex/1.0 (https://github.com/Isaac-coffe/Bolidex; planches de photos)"
COMMONS = "https://commons.wikimedia.org/w/api.php"
LIBRES = re.compile(r"^(cc[ -]by|cc[ -]by-sa|cc0|public domain|domaine public|pd|attribution|gfdl|fal|free art)", re.I)
MAX = 9
TAILLE = 420

session = requests.Session()
session.headers.update({"User-Agent": AGENT})


def api(url, params, essais=4):
    for i in range(essais):
        try:
            r = session.get(url, params={**params, "format": "json"}, timeout=60)
            if r.status_code == 200:
                return r.json()
            time.sleep(5 * (i + 1))
        except (requests.RequestException, ValueError):
            time.sleep(5 * (i + 1))
    return {}


def infos(fichiers):
    """Licence, auteur et miniature de chaque fichier Commons (50 par appel)."""
    res = {}
    fichiers = [f for f in fichiers if f]
    for i in range(0, len(fichiers), 50):
        lot = fichiers[i:i + 50]
        d = api(COMMONS, {"action": "query", "titles": "|".join("File:" + f for f in lot), "prop": "imageinfo",
                          "iiprop": "url|extmetadata|size", "iiurlwidth": TAILLE})
        for p in (d.get("query", {}).get("pages") or {}).values():
            ii = (p.get("imageinfo") or [{}])[0]
            meta = ii.get("extmetadata") or {}
            nom = p.get("title", "").split(":", 1)[-1]
            res[nom] = {"fichier": nom, "miniature": ii.get("thumburl"), "largeur": ii.get("width"),
                        "hauteur": ii.get("height"),
                        "licence": (meta.get("LicenseShortName") or {}).get("value", ""),
                        "auteur": re.sub(r"<[^>]+>", "", (meta.get("Artist") or {}).get("value", ""))[:80]}
    return res


def articles_images(card):
    """Photos des articles de la carte, dans toutes les langues (fiche Wikidata)."""
    noms = []
    qid = card.get("wikidata")
    if not qid:
        return noms
    ent = api("https://www.wikidata.org/w/api.php", {"action": "wbgetentities", "ids": qid, "props": "claims|sitelinks"})
    e = (ent.get("entities") or {}).get(qid) or {}
    for s in (e.get("claims") or {}).get("P18", []):
        v = s.get("mainsnak", {}).get("datavalue", {}).get("value")
        if v:
            noms.append(v)
    for cle, lien in (e.get("sitelinks") or {}).items():
        m = re.fullmatch(r"([a-z-]+)wiki", cle)
        if not m or m.group(1) in ("commons", "species"):
            continue
        d = api(f"https://{m.group(1)}.wikipedia.org/w/api.php",
                {"action": "query", "titles": lien["title"], "prop": "images", "imlimit": 30})
        for p in (d.get("query", {}).get("pages") or {}).values():
            for im in p.get("images", []):
                nom = im["title"].split(":", 1)[-1]
                if re.search(r"\.(jpe?g|png|webp)$", nom, re.I) and not re.search(r"logo|emblem|badge|flag|map|icon", nom, re.I):
                    noms.append(nom)
        if len(noms) > 40:
            break
    return noms


def recherche(card):
    texte = f"{card.get('marque', '')} {card.get('nom', '')}".strip()
    d = api(COMMONS, {"action": "query", "list": "search", "srnamespace": 6, "srsearch": texte, "srlimit": 12})
    return [r["title"].split(":", 1)[-1] for r in d.get("query", {}).get("search", [])
            if re.search(r"\.(jpe?g|png|webp)$", r["title"], re.I)]


def planche(card, cands, chemin):
    cols = 3
    lignes = (len(cands) + cols - 1) // cols
    W, H = cols * TAILLE, 40 + lignes * (TAILLE * 3 // 4 + 34)
    im = Image.new("RGB", (W, H), (20, 22, 28))
    d = ImageDraw.Draw(im)
    try:
        f = ImageFont.truetype("DejaVuSans.ttf", 18)
        g = ImageFont.truetype("DejaVuSans-Bold.ttf", 26)
    except OSError:
        f = g = ImageFont.load_default()
    titre = f"{card['id']} — {card.get('marque', '')} {card.get('nom', '')} ({card.get('debut') or '?'}–{card.get('fin') or ''})"
    d.text((10, 6), titre[:95], fill=(232, 198, 106), font=f)
    for n, c in enumerate(cands):
        x, y = (n % cols) * TAILLE, 40 + (n // cols) * (TAILLE * 3 // 4 + 34)
        try:
            r = session.get(c["miniature"], timeout=60)
            ph = Image.open(io.BytesIO(r.content)).convert("RGB")
            ph.thumbnail((TAILLE - 8, TAILLE * 3 // 4 - 4))
            im.paste(ph, (x + 4, y + 2))
        except Exception:  # noqa: BLE001 — une miniature illisible n'empêche pas la planche
            d.text((x + 20, y + 60), "illisible", fill=(200, 80, 80), font=f)
        d.rectangle((x + 4, y + 2, x + 44, y + 34), fill=(0, 0, 0))
        d.text((x + 10, y + 3), str(n + 1), fill=(255, 255, 255), font=g)
        d.text((x + 6, y + TAILLE * 3 // 4 + 6), f"{c.get('origine', '')} · {c['fichier']}"[:46], fill=(170, 176, 190), font=f)
    chemin.parent.mkdir(parents=True, exist_ok=True)
    im.save(chemin, "JPEG", quality=82)


def main(liste, cibles=None):
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]*", liste):
        raise SystemExit("Nom de liste invalide")
    cards = json.loads(CARTES.read_text(encoding="utf-8"))
    choix = [c for c in cards if (c.get("liste") or "porsche") == liste and not c.get("image")
             and (not cibles or c["id"] in cibles)]
    deja = {}
    fc = RACINE / "data" / "candidats" / f"{liste}.json"
    if fc.exists():
        deja = json.loads(fc.read_text(encoding="utf-8"))
    sortie_json = RACINE / "data" / "planches" / f"{liste}.json"
    sortie = json.loads(sortie_json.read_text(encoding="utf-8")) if sortie_json.exists() else {}
    for i, card in enumerate(choix, 1):
        print(f"▶ {i}/{len(choix)} {card['id']}", flush=True)
        ordre = [(c["fichier"], "robot") for c in (deja.get(card["id"]) or [])]
        ordre += [(n, "article") for n in articles_images(card)]
        ordre += [(n, "recherche") for n in recherche(card)]
        vus, noms = set(), []
        for nom, origine in ordre:
            cle = nom.replace("_", " ")
            if cle not in vus:
                vus.add(cle)
                noms.append((cle, origine))
        info = infos([n for n, _ in noms])
        cands = []
        for nom, origine in noms:
            c = info.get(nom)
            if c and c.get("miniature") and LIBRES.search(c.get("licence") or "") and (c.get("largeur") or 0) >= 800:
                cands.append({**c, "origine": origine})
            if len(cands) >= MAX:
                break
        sortie[card["id"]] = [{"n": n + 1, **{k: c[k] for k in ("fichier", "licence", "auteur", "origine")}}
                              for n, c in enumerate(cands)]
        if cands:
            planche(card, cands, RACINE / "planches" / liste / f"{card['id']}.jpg")
        print(f"  {len(cands)} candidate(s)", flush=True)
    sortie_json.parent.mkdir(parents=True, exist_ok=True)
    sortie_json.write_text(json.dumps(sortie, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{len(choix)} cartes sans photo ; {sum(1 for c in choix if sortie.get(c['id']))} avec au moins une candidate")


if __name__ == "__main__":
    main(sys.argv[1], set(sys.argv[2].split(",")) if len(sys.argv) > 2 and sys.argv[2] else None)
