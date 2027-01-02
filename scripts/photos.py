#!/usr/bin/env python3
"""Robot « Chercher les photos » : rassemble et note des photos candidates pour chaque carte.

Pour chaque carte d'une marque :
1. trouve sa galerie Wikimedia Commons (colonne `commons_categorie` du CSV, sinon une
   galerie au nom précis de la version, sinon celle de la fiche Wikidata) ;
2. garde les photos sous licence libre, assez grandes, qui ne sont pas des détails
   (intérieur, moteur, jante, maquette…) ;
3. les fait noter par l'IA (`ia_photos.py`) et écrit les 8 meilleures dans
   `data/candidats/<marque>.json`, que la page de choix affiche ;
4. pose automatiquement la meilleure photo si la carte n'en a pas, ou si la photo
   choisie automatiquement avant était nettement moins bonne. Une photo choisie
   par toi (colonne `image_commons`) ou une carte vérifiée ne change jamais.

Usage : python scripts/photos.py porsche
"""
import csv
import json
import os
import re
import unicodedata
import sys
import tempfile
import time
from pathlib import Path
from urllib.parse import unquote

sys.path.insert(0, str(Path(__file__).resolve().parent))
import recuperer as R  # noqa: E402
from ia_photos import autre_generation, distance, empreinte, en_webp, encoder_noms, modele_probable, noter, preparer  # noqa: E402

CANDIDATS_DIR = R.ROOT / "data" / "candidats"
RAPPORT = R.ROOT / "data" / "rapport-photos.md"
GARDER = 8            # candidates gardées par carte
A_NOTER = 16          # photos envoyées à l'IA par carte
NOTE_MINI = 55        # en dessous, pas de pose automatique
DOUBLON = 10          # empreintes à moins de 10 bits d'écart = même photo
ECART_REMPLACEMENT = 20  # une photo posée par le robot n'est remplacée que si la nouvelle est nettement meilleure
NOTE_BONNE = 70       # au-dessus, une photo en place n'est jamais remplacée
LARGEUR_MINI = 1000
EXCLUS = re.compile(
    r"interi|innenraum|cockpit|dashboard|armaturen|steering|lenkrad|seat|sitz|engine|motor(?!sport)|"
    r"wheel|felge|rim\b|brake|bremse|badge|logo|emblem|schriftzug|detail|tail.?light|head.?light|"
    r"scheinwerfer|model|modell|scale|toy|lego|diecast|miniatur|1[:_ ]?18|1[:_ ]?43|poster|drawing|"
    r"zeichnung|plan\b|sketch|brochure|prospekt|key\b|gearbox|getriebe|exhaust|auspuff|chassis",
    re.I)
QUALITE = ("Quality images", "Featured pictures", "Valued images")
MOTS_CLES = re.compile(r"\b(RS|R|GT\d?|GTS|GTI|Turbo|S/T|Targa|Speedster|Spyder|Cup|Dakar|Safari|Sport Classic|"
                       r"DKR|WRC|WTCC|S16|S2000|T16|Mi16|VTS|Maxi|Rallye|Pistes|Picasso|Racing|Pick-up|Sahara|"
                       r"Carrera|Cabriolet|Coupé|\d{3}[A-Z]?)\b", re.I)


def api(params):
    params = {**params, "format": "json"}
    return R.get_json(R.COMMONS_API, params)


def categorie_pour(card, row, qids_partages):
    """Choisit la galerie Commons la plus précise pour cette carte."""
    if (row.get("commons_categorie") or "").strip():
        return row["commons_categorie"].strip().removeprefix("Category:")
    qid = card.get("wikidata")
    generale = None
    if qid:
        cats = R.claim_values(R.entity_data(qid), "P373")
        generale = cats[0] if cats else None
    # Plusieurs cartes partagent la même fiche (964, 964 RS, 964 Turbo…) : on cherche une galerie au nom de la version.
    # Aussi quand la fiche Wikidata n'indique aucune galerie (Peugeot 107, Citroën C6…). Claude (IA).
    if not qid or qids_partages.get(qid, 0) > 1 or not generale:
        marque = card.get("marque") or "Porsche"
        nom = re.sub(r"[«»()]", " ", card.get("nom") or "")
        requete = f"{marque} {nom}".strip()
        cles = {m.group(0).lower() for m in MOTS_CLES.finditer(nom)}
        if not cles:  # « C6 », « C5 Aircross », « Vis-à-vis » : on exige alors tous les mots du nom. Claude (IA).
            cles = {m.lower() for m in re.findall(r"[0-9A-Za-zÀ-ÿ]+", nom) if len(m) > 1 or m.isdigit()}
        if "911" in cles and any(c.isdigit() and c != "911" for c in cles):
            cles.discard("911")  # « 911 (964) » : la galerie s'appelle souvent juste « Porsche 964 … »
        data = api({"action": "query", "list": "search", "srnamespace": 14, "srsearch": requete, "srlimit": 15})
        for hit in data.get("query", {}).get("search", []):
            titre = hit["title"].removeprefix("Category:")
            bas = titre.lower()
            if marque.lower() in bas and cles and all(re.search(rf"\b{re.escape(c)}\b", bas) for c in cles) \
                    and not EXCLUS.search(titre):
                return titre
    return generale


def fichiers_de(categorie, profondeur=1):
    """Liste les photos d'une galerie et de ses sous-galeries (un niveau)."""
    titres, sous = [], []
    cont = {}
    while len(titres) < 400:
        data = api({"action": "query", "list": "categorymembers", "cmtitle": f"Category:{categorie}",
                    "cmtype": "file|subcat", "cmlimit": 200, **cont})
        for m in data.get("query", {}).get("categorymembers", []):
            if m["ns"] == 6:
                titres.append(m["title"])
            elif m["ns"] == 14 and not EXCLUS.search(m["title"]):
                sous.append(m["title"].removeprefix("Category:"))
        if "continue" not in data:
            break
        cont = data["continue"]
    if profondeur:
        for s in sous[:8]:
            titres += fichiers_de(s, profondeur - 1)[:60]
    return titres


def infos(titres):
    """Licence, auteur, taille et miniature de chaque fichier, 50 par requête."""
    out = []
    for i in range(0, len(titres), 50):
        data = api({"action": "query", "titles": "|".join(titres[i:i + 50]), "prop": "imageinfo",
                    "iiprop": "url|size|mime|extmetadata", "iiurlwidth": 640})
        for page in data.get("query", {}).get("pages", {}).values():
            info = (page.get("imageinfo") or [None])[0]
            if not info or info.get("mime") != "image/jpeg":
                continue
            meta = info.get("extmetadata", {})
            licence = R.plain_text(meta.get("LicenseShortName", {}).get("value", ""))
            if not R.license_is_free(licence) or info.get("width", 0) < LARGEUR_MINI:
                continue
            if info["width"] < info["height"]:  # photo en hauteur : mauvais format pour la carte
                continue
            cats = R.plain_text(meta.get("Categories", {}).get("value", ""))
            out.append({
                "fichier": page["title"].removeprefix("File:"),
                "miniature": info.get("thumburl") or info["url"],
                "lien": info.get("descriptionurl", ""),
                "largeur": info["width"], "hauteur": info["height"],
                "auteur": R.auteur_propre(R.plain_text((meta.get("Artist") or meta.get("Attribution") or {}).get("value", ""))),
                "licence": licence,
                "qualite": any(q in cats for q in QUALITE),
            })
    return out


def pre_tri(c):
    """Classement avant l'IA : label qualité, puis taille."""
    return (c["qualite"], min(c["largeur"], 4000))


def telecharger(url, dest):
    r = R.session.get(url, timeout=30)
    time.sleep(0.4)
    r.raise_for_status()
    dest.write_bytes(r.content)


def preparer_carte(card):
    """Floute les personnes du fond et recadre la photo au format carte (une seule fois par photo)."""
    chemin = R.ROOT / card["image"]
    try:
        card["empreinte_photo"] = empreinte(chemin)  # avant recadrage, pour comparer avec les candidates
        chemin = preparer(chemin, chemin, annee=card.get("debut"))  # enregistrée en WebP (Claude, IA)
        card["photo_preparee"] = nom_fichier(card)
    except Exception as error:
        print(f"  préparation impossible pour {card['id']} : {error}", file=sys.stderr)
        if chemin.suffix != ".webp" and chemin.exists():
            chemin = en_webp(chemin)  # au moins au bon format, même sans flou ni recadrage
    card["image"] = chemin.relative_to(R.ROOT).as_posix()
    effacer_plaque(card)


def effacer_plaque(card):
    """Efface la plaque d'immatriculation de la photo d'une carte (demande d'Isaac, Claude IA, 31/12/2026).
    Un échec n'empêche jamais de poser la photo : il est seulement signalé."""
    try:
        from plaques import flouter_fichier
        n, doutes = flouter_fichier(R.ROOT / card["image"], (card.get("marque"), card.get("nom"), card.get("modele")),
                                    card.get("cat") == "Course")
        if n:
            print(f"  {card['id']} : {n} plaque(s) effacée(s)")
        doute = re.sub(r" ?Plaque : coup d'œil à donner \(robot des photos\)\.", "", card.get("doute") or "")
        if doutes:  # ni sûr que ce soit une plaque, ni sûr que non : on n'efface pas, Claude regardera
            doute = (doute + " Plaque : coup d'œil à donner (robot des photos).").strip()
        if doute or card.get("doute"):
            card["doute"] = doute
    except Exception as error:
        print(f"  plaque non vérifiée pour {card['id']} : {error}", file=sys.stderr)


def poser(card, cand):
    """Télécharge la photo choisie dans images/voitures/<marque>, la prépare et met à jour la carte."""
    image = R.download_vehicle_image(card, cand["fichier"], width=1600)
    if not image:
        return False
    card["image"] = image["image"]
    card["credit_image"] = image["credit"]
    sources = card.setdefault("sources", {})
    sources["image"] = sources["credit_image"] = image["source"]
    card["image_a_verifier"] = True
    card["image_choix"] = "auto"
    preparer_carte(card)
    return True


def nom_fichier(card):
    return unquote(card.get("sources", {}).get("image", "")).rsplit("File:", 1)[-1].replace("_", " ")


def main(marque, cibles=None):
    """cibles : liste d'identifiants de cartes ; vide = toute la marque."""
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]*", marque):
        raise SystemExit("Nom de marque invalide")
    cards = json.loads(R.CARDS_PATH.read_text(encoding="utf-8"))
    by_id = {c["id"]: c for c in cards}
    with (R.SOURCES_DIR / f"{marque}.csv").open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    if cibles:
        # Relance ciblée : seules ces cartes sont traitées, les autres ne bougent pas.
        inconnues = set(cibles) - {r.get("id", "").strip() for r in rows}
        if inconnues:
            raise SystemExit(f"Cartes absentes de {marque}.csv : {', '.join(sorted(inconnues))}")
        rows = [r for r in rows if r.get("id", "").strip() in cibles]
        print(f"Relance ciblée sur {len(rows)} carte(s) : {', '.join(cibles)}")
    if os.environ.get("RECADRER_SEULEMENT") == "1":
        # Mode rapide (demandé par Isaac, décembre 2026) : on ne cherche aucune nouvelle photo.
        # On reprend seulement la photo déjà choisie de chaque carte, en grand, pour refaire le
        # flou et le cadrage avec la dernière version de l'IA. Les photos validées ne bougent pas.
        # Quelques secondes par carte au lieu d'une demi-minute. (Claude, IA.)
        journal = []
        debut_suivi = time.time()
        for numero, row in enumerate(rows, 1):
            R.avancement(numero, len(rows), debut_suivi, (row.get("nom") or row.get("id") or "").strip())
            card = by_id.get(row.get("id", "").strip())
            if not card or not card.get("image"):
                continue
            if card.get("photo_validee"):
                journal.append((card, None, "photo validée : pas touchée"))
                continue
            fichier = nom_fichier(card)
            try:
                image = R.download_vehicle_image(card, fichier, width=1600) if fichier else None
            except R.requests.RequestException as error:
                journal.append((card, None, f"erreur réseau ({error})"))
                continue
            if image:
                preparer_carte(card)
                journal.append((card, None, "flou et cadrage refaits"))
                print(f"{card['id']} : flou et cadrage refaits")
        R.CARDS_PATH.write_text(json.dumps(cards, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        lignes = ["# Rapport du robot Photos (flou et cadrage seulement)", "",
                  "| Carte | Résultat |", "| --- | --- |"]
        lignes += [f"| {c['id']} — {c.get('nom', '')} | {a} |" for c, _, a in journal]
        RAPPORT.write_text("\n".join(lignes) + "\n", encoding="utf-8")
        return
    qids = {}
    for c in cards:
        if c.get("wikidata"):
            qids[c["wikidata"]] = qids.get(c["wikidata"], 0) + 1
    utilisees = {nom_fichier(c) for c in cards if c.get("image")}
    # Vérification du modèle : l'IA compare chaque photo aux noms de toutes les cartes de la marque.
    noms = [f"{c.get('marque') or 'Porsche'} {re.sub(r'[«»]', '', c.get('nom') or '')}".strip() for c in cards]
    try:
        feats_noms = encoder_noms(noms)
    except Exception as error:
        print(f"Vérification du modèle indisponible : {error}", file=sys.stderr)
        feats_noms = None
    index = {c["id"]: i for i, c in enumerate(cards)}

    def compact(t):
        return re.sub(r"[^a-z0-9]", "", (t or "").lower())

    MARQUES_CONNUES = ["peugeot", "citroen", "fiat", "toyota", "opel", "mitsubishi", "renault", "dacia", "lancia",
                       "nissan", "volkswagen", "ford", "alfa romeo", "porsche", "ferrari", "alpine", "talbot", "simca"]

    def verifier(card, chemin, cand):
        """Signale une photo qui ressemble nettement plus à un autre modèle d'une autre époque ou catégorie."""
        # Voitures jumelles (Peugeot Expert / Citroën Jumpy / Fiat Scudo…) : le nom du fichier cite une
        # autre marque et pas celle de la carte → presque toujours la jumelle. Ajouté par Claude (IA).
        fichier = unicodedata.normalize("NFKD", cand["fichier"].lower()).encode("ascii", "ignore").decode()
        marque = unicodedata.normalize("NFKD", (card.get("marque") or "").lower()).encode("ascii", "ignore").decode()
        autres = [m for m in MARQUES_CONNUES if m != marque and re.search(rf"\b{m}\b", fichier)]
        if autres and marque and not re.search(rf"\b{re.escape(marque)}\b", fichier):
            cand["note"] = max(0, cand["note"] - 50)
            cand["raisons"].append(f"autre marque dans le nom du fichier ({autres[0]})")
            cand["modele_douteux"] = f"marque {autres[0]}"
            return
        gen = autre_generation(cand["fichier"], card)
        if gen:  # le nom du fichier annonce une autre génération : presque toujours la mauvaise voiture
            cand["note"] = max(0, cand["note"] - 40)
            cand["raisons"].append(f"autre génération dans le nom du fichier ({gen})")
            cand["modele_douteux"] = f"génération {gen}"
            return
        nom = compact(re.sub(r"\(.*?\)", "", card.get("nom") or ""))
        if len(nom) >= 4 and nom in compact(cand["fichier"]):
            return  # le nom du fichier cite exactement ce modèle : pas de doute
        try:
            p = modele_probable(chemin, cand.get("boite"), feats_noms)
        except Exception as error:
            print(f"  vérification impossible : {error}", file=sys.stderr)
            return
        if not p:
            return
        moi = p[index[card["id"]]]
        haut = max(range(len(p)), key=p.__getitem__)
        autre = cards[haut]
        rang = sorted(p, reverse=True).index(moi) + 1
        eloigne = abs((autre.get("debut") or 0) - (card.get("debut") or 0)) > 12 or \
            (autre.get("carro") != card.get("carro") and autre.get("cat") != card.get("cat"))
        if haut != index[card["id"]] and rang > 5 and eloigne and p[haut] > 3 * moi:
            cand["note"] = max(0, cand["note"] - 20)
            cand["raisons"].append(f"modèle douteux : ressemble à {autre.get('nom')}")
            cand["modele_douteux"] = autre.get("nom")

    CANDIDATS_DIR.mkdir(parents=True, exist_ok=True)
    sortie = CANDIDATS_DIR / f"{marque}.json"
    candidats = json.loads(sortie.read_text(encoding="utf-8")) if sortie.exists() else {}
    journal = []
    tmp = Path(tempfile.mkdtemp())

    debut_suivi = time.time()
    for numero, row in enumerate(rows, 1):
        R.avancement(numero, len(rows), debut_suivi, (row.get("nom") or row.get("id") or "").strip())
        card = by_id.get((row.get("id") or "").strip())
        if not card:
            continue
        try:
            cat = categorie_pour(card, row, qids)
            if not cat:
                journal.append((card, None, "aucune galerie Commons trouvée"))
                print(f"{card['id']} : aucune galerie")
                continue
            liste = [t for t in fichiers_de(cat) if not EXCLUS.search(t)]
            if card.get("wikidata"):  # la photo officielle de la fiche Wikidata concourt aussi
                liste = [f"File:{f}" for f in R.claim_values(R.entity_data(card["wikidata"]), "P18")] + liste
            liste = list(dict.fromkeys(liste))
            officielles = set(liste[:3])
            cands = sorted(infos(liste), key=lambda c: (f"File:{c['fichier']}" in officielles, *pre_tri(c)),
                           reverse=True)[:A_NOTER]
            notes = []
            for i, cand in enumerate(cands):
                fichier = tmp / f"{card['id']}-{i}.jpg"
                try:
                    telecharger(cand["miniature"], fichier)
                except Exception as error:
                    print(f"  miniature indisponible : {cand['fichier']} ({error})", file=sys.stderr)
                    continue
                cand.update(noter(fichier, cand["qualite"], cand["largeur"], card.get("debut")))
                cand["galerie"] = cat
                cand["empreinte"] = empreinte(fichier)
                if cand["note"] > 0:
                    verifier(card, fichier, cand)
                notes.append(cand)
            notes.sort(key=lambda c: c["note"], reverse=True)
            # Même photo trouvée deux fois (copies, recadrages) : on ne garde que la mieux notée.
            uniques = []
            for cand in notes:
                if all(distance(cand["empreinte"], u["empreinte"]) >= DOUBLON for u in uniques):
                    uniques.append(cand)
            notes = uniques
            candidats[card["id"]] = notes[:GARDER]
            ailleurs = [c.get("empreinte_photo") for c in cards if c is not card and c.get("empreinte_photo")]
            meilleure = next((c for c in notes if c["fichier"] not in utilisees
                              and all(distance(c["empreinte"], e) >= DOUBLON for e in ailleurs)), None)
            action = "aucune candidate"
            if meilleure:
                action = f"meilleure : {meilleure['note']}/100"
                force = bool((row.get("image_commons") or "").strip()) or card.get("verifie") is True or card.get("photo_validee") \
                    or card.get("image_choix") in ("manuel", "aucune")
                actuelle = None
                if card.get("image") and not force:
                    chemin = R.ROOT / card["image"]
                    actuelle = noter(chemin, annee=card.get("debut"))["note"] if chemin.exists() else 0
                    if autre_generation(nom_fichier(card) or "", card):
                        actuelle = max(0, actuelle - 40)  # photo actuelle d'une autre génération : à remplacer
                    card["note_photo"] = actuelle
                # Une photo posée par le robot (jamais validée) peut être remplacée dès qu'il trouve mieux.
                auto = card.get("image_choix") == "auto"
                if not force and meilleure["note"] >= NOTE_MINI and (
                        actuelle is None
                        or (auto and meilleure["note"] >= actuelle + 5)
                        or (actuelle < NOTE_BONNE and meilleure["note"] >= actuelle + ECART_REMPLACEMENT)):
                    ancienne = nom_fichier(card) if card.get("image") else None
                    if poser(card, meilleure):
                        card["note_photo"] = meilleure["note"]
                        utilisees.add(meilleure["fichier"])
                        if ancienne:
                            utilisees.discard(ancienne)
                        action = (f"photo remplacée ({actuelle} → {meilleure['note']})" if actuelle is not None
                                  else f"photo posée ({meilleure['note']}/100)")
            if card.get("image") and card.get("photo_preparee") != nom_fichier(card) and not card.get("photo_validee"):
                # (Une photo validée par Isaac — case « vue » — n'est plus jamais retouchée.)
                # Photo déjà en place (même choisie par toi) : on la reprend en grand pour la flouter et la recadrer.
                fichier = nom_fichier(card)
                image = R.download_vehicle_image(card, fichier, width=1600) if fichier else None
                if image:
                    preparer_carte(card)
                    action += " · photo recadrée"
            journal.append((card, cat, action))
            print(f"{card['id']} : galerie « {cat} », {len(notes)} notées, {action}")
        except R.requests.RequestException as error:
            journal.append((card, None, f"erreur réseau ({error})"))
            print(f"{card['id']} : erreur réseau ({error})", file=sys.stderr)

    sortie.write_text(json.dumps(candidats, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    R.CARDS_PATH.write_text(json.dumps(cards, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    lignes = ["# Rapport du robot Photos", "",
              f"{sum(1 for c in cards if c.get('image'))} cartes sur {len(cards)} ont une photo.", "",
              "| Carte | Galerie Commons | Résultat |", "| --- | --- | --- |"]
    for card, cat, action in journal:
        lignes.append(f"| {card['id']} — {card.get('nom', '')} | {cat or '—'} | {action} |")
    RAPPORT.write_text("\n".join(lignes) + "\n", encoding="utf-8")
    print(f"Rapport écrit : {RAPPORT.relative_to(R.ROOT)}")


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        raise SystemExit("Usage : python scripts/photos.py <marque> [carte1,carte2,...]")
    cibles = [c.strip() for c in (sys.argv[2] if len(sys.argv) == 3 else "").split(",") if c.strip()]
    main(sys.argv[1].strip().lower(), cibles)
