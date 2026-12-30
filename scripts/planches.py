#!/usr/bin/env python3
"""Planches de photos (Claude, IA, 30/12/2026, demande d'Isaac : « 604 cartes sans photo, aller chercher plus loin »).

Pour chaque carte SANS photo d'une liste, ce robot cherche plus loin des photos candidates et les AJOUTE aux
propositions de la page Vérif (data/candidats/<liste>.json), sans en choisir aucune : Isaac choisit (décision
d'Isaac du 30/12/2026). Il ne modifie aucune carte.

Candidates, dans cet ordre (sans doublon, licences libres seulement) :
  1. celles déjà trouvées par le robot Photos (data/candidats/<liste>.json), même mal notées ;
  2. la photo de la fiche Wikidata (P18) ;
  3. les photos des articles Wikipédia de la carte, dans toutes les langues ;
  4. une recherche par nom (« marque + nom ») dans Wikimedia Commons.

Sortie : data/candidats/<liste>.json, complété (les candidates déjà présentes restent en tête, sans doublon).

Usage : python scripts/planches.py <liste> [id,id…]
"""
import json
import re
import sys
import time
from pathlib import Path

import requests

RACINE = Path(__file__).resolve().parent.parent
CARTES = RACINE / "data" / "cartes.json"
AGENT = "Bolidex/1.0 (https://github.com/Isaac-coffe/Bolidex; planches de photos)"
COMMONS = "https://commons.wikimedia.org/w/api.php"
LIBRES = re.compile(r"^(cc[ -]by|cc[ -]by-sa|cc0|public domain|domaine public|pd|attribution|gfdl|fal|free art)", re.I)
MAX = 8   # candidates ajoutées par carte, au plus
TAILLE = 960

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


def main(liste, cibles=None):
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]*", liste):
        raise SystemExit("Nom de liste invalide")
    cards = json.loads(CARTES.read_text(encoding="utf-8"))
    choix = [c for c in cards if (c.get("liste") or "porsche") == liste and not c.get("image")
             and (not cibles or c["id"] in cibles)]
    fc = RACINE / "data" / "candidats" / f"{liste}.json"
    candidats = json.loads(fc.read_text(encoding="utf-8")) if fc.exists() else {}
    ajoutees = 0
    for i, card in enumerate(choix, 1):
        print(f"▶ {i}/{len(choix)} {card['id']}", flush=True)
        deja = candidats.get(card["id"]) or []
        vus = {c["fichier"].replace("_", " ") for c in deja}
        ordre = [(n, "article") for n in articles_images(card)] + [(n, "recherche Commons") for n in recherche(card)]
        noms = []
        for nom, origine in ordre:
            cle = nom.replace("_", " ")
            if cle not in vus:
                vus.add(cle)
                noms.append((cle, origine))
        info = infos([n for n, _ in noms])
        nouvelles = []
        for nom, origine in noms:
            c = info.get(nom)
            if c and c.get("miniature") and LIBRES.search(c.get("licence") or "") and (c.get("largeur") or 0) >= 800:
                nouvelles.append({"fichier": nom, "miniature": c["miniature"],
                                  "lien": "https://commons.wikimedia.org/wiki/File:" + nom.replace(" ", "_"),
                                  "largeur": c["largeur"], "hauteur": c["hauteur"], "auteur": c["auteur"],
                                  "licence": c["licence"], "qualite": False, "note": None,
                                  "raisons": [f"recherche élargie ({origine})"]})
            if len(nouvelles) >= MAX:
                break
        if nouvelles:
            candidats[card["id"]] = deja + nouvelles
            ajoutees += len(nouvelles)
        print(f"  {len(deja)} déjà proposée(s), {len(nouvelles)} ajoutée(s)", flush=True)
    fc.parent.mkdir(parents=True, exist_ok=True)
    fc.write_text(json.dumps(candidats, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    sans = [c["id"] for c in choix if not candidats.get(c["id"])]
    print(f"{len(choix)} cartes sans photo ; {ajoutees} candidates ajoutées ; {len(sans)} toujours sans aucune proposition :")
    print(", ".join(sans))


if __name__ == "__main__":
    main(sys.argv[1], set(sys.argv[2].split(",")) if len(sys.argv) > 2 and sys.argv[2] else None)
