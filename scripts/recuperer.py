#!/usr/bin/env python3
"""Complète les fiches depuis Wikidata et Wikimedia Commons sans remplacer les saisies."""

import csv
import html
import json
from concurrent.futures import ThreadPoolExecutor
import os
import re
import sys
import time
import unicodedata
from datetime import datetime, timedelta, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import parse_qs, quote, unquote, urlparse

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
from credits import auteur_propre  # noqa: E402


ROOT = Path(__file__).resolve().parents[1]
CARDS_PATH = ROOT / "data" / "cartes.json"
SOURCES_DIR = ROOT / "data" / "sources"
REPORT_PATH = ROOT / "data" / "rapport.md"
USER_AGENT = "BolidexDataCollector/1.1 (https://github.com/Isaac-coffe/Bolidex; personal collection app) python-requests"
REQUEST_PAUSE = 1.0
WIKIDATA_API = "https://www.wikidata.org/w/api.php"
COMMONS_API = "https://commons.wikimedia.org/w/api.php"
session = requests.Session()
session.headers.update({"User-Agent": USER_AGENT})


class TextOnly(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []

    def handle_data(self, data):
        self.parts.append(data)


def plain_text(value):
    parser = TextOnly()
    parser.feed(value or "")
    return html.unescape(" ".join(" ".join(parser.parts).split()))


RETRY_STATUSES = {429, 500, 502, 503, 504}
MAX_TRIES = 6


def get(url, params=None):
    """GET poli : pause entre requêtes, et nouvel essai si le serveur demande de ralentir."""
    for attempt in range(MAX_TRIES):
        try:
            response = session.get(url, params=params, timeout=30)
        except requests.RequestException:
            response = None
        time.sleep(REQUEST_PAUSE)
        if response is not None and response.status_code not in RETRY_STATUSES:
            response.raise_for_status()
            return response
        if attempt == MAX_TRIES - 1:
            if response is None:
                raise requests.ConnectionError(f"Échec réseau répété : {url}")
            response.raise_for_status()
        wait = 5 * (2 ** attempt)
        if response is not None:
            try:
                wait = max(wait, int(response.headers.get("Retry-After", 0)))
            except ValueError:
                pass
        wait = min(wait, 120)
        code = response.status_code if response is not None else "réseau"
        print(f"  … {code}, nouvel essai dans {wait} s", flush=True)
        time.sleep(wait)


def get_json(url, params=None):
    return get(url, params).json()


def is_missing(value):
    return value is None or value == "" or value == []


def fill(card, field, value, source):
    if is_missing(value) or not is_missing(card.get(field)):
        return False
    card[field] = value
    card.setdefault("sources", {})[field] = source
    return True


def claim_values(entity, prop):
    values = []
    for statement in entity.get("claims", {}).get(prop, []):
        value = statement.get("mainsnak", {}).get("datavalue", {}).get("value")
        if value is not None:
            values.append(value)
    return values


def entity_id(value):
    if isinstance(value, dict):
        return value.get("id")
    return None


def year_from_time(value):
    if not isinstance(value, dict):
        return None
    match = re.match(r"^[+-]?(\d{4,})-", value.get("time", ""))
    return int(match.group(1)) if match else None


# Conversion vers les unités des cartes. Les unités sont reconnues par leur nom anglais
# sur Wikidata (plus sûr que des numéros d'éléments recopiés à la main).
UNIT_FACTORS = {
    "power": {"kilowatt": 1.3596216173, "watt": 0.0013596216173, "metric horsepower": 1.0,
              "horsepower": 1.0138696654, "mechanical horsepower": 1.0138696654},
    "speed": {"kilometre per hour": 1.0, "metre per second": 3.6, "mile per hour": 1.609344},
    "mass": {"kilogram": 1.0, "gram": 0.001, "tonne": 1000.0, "pound": 0.45359237},
}
unit_label_cache = {}
ignored_units = []


def unit_label(unit_url):
    qid = unit_url.rsplit("/", 1)[-1]
    if not re.fullmatch(r"Q\d+", qid):
        return ""
    if qid not in unit_label_cache:
        unit_label_cache[qid] = label_for(qid, "en").strip().lower()
    return unit_label_cache[qid]


def numeric_values(entity, prop, kind):
    """Renvoie [valeur] ou [min, max] dans l'unité des cartes ; ignore les unités inconnues."""
    values = []
    for raw in claim_values(entity, prop):
        if not isinstance(raw, dict) or "amount" not in raw:
            continue
        try:
            amount = float(raw["amount"])
        except (TypeError, ValueError):
            continue
        unit = raw.get("unit", "")
        if kind == "count":
            if unit not in ("", "1"):
                ignored_units.append(f"{entity.get('id', '?')} {prop} : unité inattendue pour un nombre ({unit})")
                continue
        else:
            label = unit_label(unit) if unit not in ("", "1") else ""
            factor = UNIT_FACTORS[kind].get(label)
            if factor is None:
                ignored_units.append(f"{entity.get('id', '?')} {prop} : {raw['amount']} {label or 'sans unité'} (ignoré)")
                continue
            amount *= factor
        values.append(round(amount))
    values = sorted(set(values))
    if len(values) > 2:
        values = [values[0], values[-1]]
    return values


def article_title(value):
    value = (value or "").strip()
    if value.startswith("http"):
        parsed = urlparse(value)
        if "/wiki/" in parsed.path:
            return unquote(parsed.path.split("/wiki/", 1)[1]).replace("_", " ")
        return parse_qs(parsed.query).get("title", [value])[0].replace("_", " ")
    return value.replace("_", " ")


def qid_from_wikipedia(value, language):
    """Trouve la fiche Wikidata d'un article, en suivant les redirections de Wikipedia."""
    title = article_title(value)
    if not title:
        return None
    data = get_json(f"https://{language}.wikipedia.org/w/api.php", {
        "action": "query",
        "prop": "pageprops",
        "ppprop": "wikibase_item",
        "redirects": 1,
        "titles": title,
        "format": "json",
    })
    for page in data.get("query", {}).get("pages", {}).values():
        qid = page.get("pageprops", {}).get("wikibase_item")
        if qid and re.fullmatch(r"Q\d+", qid):
            redirect = (data["query"].get("redirects") or [{}])[0].get("to")
            if redirect:
                print(f"  {language} : « {title} » redirige vers « {redirect} »")
            return qid
    data = get_json(WIKIDATA_API, {
        "action": "wbgetentities",
        "sites": f"{language}wiki",
        "titles": title,
        "props": "info",
        "format": "json",
    })
    for qid, entity in data.get("entities", {}).items():
        if re.fullmatch(r"Q\d+", qid) and "missing" not in entity:
            return qid
    # Titre inexact (Claude écrit les listes sans accès direct à Wikipédia) : on cherche l'article.
    # Un résultat n'est gardé que si son titre contient tous les mots du titre demandé, pour ne
    # jamais prendre un article voisin (« Peugeot 106 » pour « Peugeot 106 GTI »). Ajouté par Claude (IA).
    def mots(texte):
        texte = unicodedata.normalize("NFKD", texte.lower())
        texte = "".join(ch for ch in texte if not unicodedata.combining(ch))
        return {m for m in re.findall(r"[a-z0-9]+", texte) if m not in {"de", "la", "le", "et", "des", "du", "l", "d"}}
    voulu = mots(title)
    data = get_json(f"https://{language}.wikipedia.org/w/api.php", {
        "action": "query", "list": "search", "srsearch": title, "srlimit": 5, "format": "json"})
    for hit in data.get("query", {}).get("search", []):
        if voulu and voulu <= mots(hit.get("title", "")):
            print(f"  {language} : « {title} » introuvable, article trouvé par recherche : « {hit['title']} »")
            return qid_from_wikipedia(hit["title"], language) if hit["title"] != title else None
    return None


def entity_data(qid):
    payload = get_json(f"https://www.wikidata.org/wiki/Special:EntityData/{qid}.json")
    return payload.get("entities", {}).get(qid, {})


def label_for(qid, language="fr"):
    if not qid:
        return ""
    data = get_json(WIKIDATA_API, {
        "action": "wbgetentities",
        "ids": qid,
        "props": "labels",
        "languages": f"{language}|en",
        "format": "json",
    })
    labels = data.get("entities", {}).get(qid, {}).get("labels", {})
    return labels.get(language, labels.get("en", {})).get("value", "")


def source_url(qid, prop=None):
    return f"https://www.wikidata.org/wiki/{qid}" + (f"#{prop}" if prop else "")


def wikipedia_url(value, language):
    value = (value or "").strip()
    if value.startswith("http"):
        return value
    title = quote(article_title(value).replace(" ", "_"), safe="()'")
    return f"https://{language}.wikipedia.org/wiki/{title}" if title else ""


def license_is_free(name):
    normalized = plain_text(name).strip().lower()
    if "public domain" in normalized or "domaine public" in normalized:
        return True
    return bool(re.match(r"^cc0(?:\s|$)", normalized) or
                re.match(r"^cc by(?:-sa)?(?:\s|$)", normalized))


def commons_file(filename, width=None):
    params = {
        "action": "query",
        "titles": f"File:{filename}",
        "prop": "imageinfo",
        "iiprop": "url|size|extmetadata",
        "format": "json",
    }
    if width:
        params["iiurlwidth"] = width
    data = get_json(COMMONS_API, params)
    pages = data.get("query", {}).get("pages", {})
    page = next(iter(pages.values()), {})
    info = (page.get("imageinfo") or [None])[0]
    if not info:
        return None
    metadata = info.get("extmetadata", {})
    license_name = plain_text(metadata.get("LicenseShortName", {}).get("value", ""))
    if not license_is_free(license_name):
        print(f"Licence non libre, fichier ignoré : {filename} ({license_name or 'inconnue'})", file=sys.stderr)
        return None
    return {
        "info": info,
        "auteur": auteur_propre(plain_text((metadata.get("Artist") or metadata.get("Attribution") or {}).get("value", ""))),
        "licence": license_name,
        "lien": info.get("descriptionurl", ""),
    }



def en_jpeg(donnees):
    """Convertit une image PNG/WebP en JPEG (fond blanc pour la transparence). None si impossible."""
    try:
        from io import BytesIO
        from PIL import Image
        image = Image.open(BytesIO(donnees))
        if image.mode in ("RGBA", "LA", "P"):
            image = image.convert("RGBA")
            fond = Image.new("RGB", image.size, "white")
            fond.paste(image, mask=image.split()[-1])
            image = fond
        else:
            image = image.convert("RGB")
        sortie = BytesIO()
        image.save(sortie, "JPEG", quality=90)
        return sortie.getvalue()
    except Exception:
        return None

def download_vehicle_image(card, filename, width=800):
    try:
        commons = commons_file(filename, width=width)
    except requests.RequestException as error:
        print(f"Photo Commons indisponible pour {card['id']} : {error}", file=sys.stderr)
        return None
    if not commons:
        return None
    info = commons["info"]
    try:
        response = get(info.get("thumburl") or info["url"])
    except requests.RequestException as error:
        print(f"Téléchargement de la photo impossible pour {card['id']} : {error}", file=sys.stderr)
        return None
    contenu = response.content
    type_image = response.headers.get("Content-Type", "").split(";", 1)[0].lower()
    if type_image != "image/jpeg":
        # Claude (IA) : une photo PNG ou WebP (fréquente sur Commons) est convertie en JPEG au lieu d'être refusée.
        contenu = en_jpeg(contenu)
        if contenu is None:
            print(f"Miniature non JPEG ({type_image}), image ignorée : {filename}", file=sys.stderr)
            return None
    relatif = f"images/voitures/{card.get('liste') or 'porsche'}/{card['id']}.jpg"  # un dossier par marque
    path = ROOT / relatif
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(contenu)
    return {
        "image": relatif,
        "credit": {"auteur": commons["auteur"], "licence": commons["licence"], "lien": commons["lien"]},
        "source": commons["lien"] or info.get("descriptionurl", ""),
    }


def download_logo(filename, manufacturer_id):
    try:
        commons = commons_file(filename, width=800)
    except requests.RequestException as error:
        print(f"Logo Commons indisponible pour {manufacturer_id} : {error}", file=sys.stderr)
        return None
    if not commons:
        return None
    info = commons["info"]
    url = info.get("url", "")
    suffix = ".svg" if url.lower().split("?", 1)[0].endswith(".svg") else ".png"
    try:
        response = get(url)
    except requests.RequestException as error:
        print(f"Téléchargement du logo impossible pour {manufacturer_id} : {error}", file=sys.stderr)
        return None
    content_type = response.headers.get("Content-Type", "").split(";", 1)[0].lower()
    if suffix == ".svg" and content_type not in ("image/svg+xml", "text/xml", "application/xml", "application/octet-stream"):
        suffix = ""
    elif suffix == ".png" and content_type != "image/png":
        suffix = ""
    if not suffix:
        print(f"Format de logo non pris en charge : {filename}", file=sys.stderr)
        return None
    path = ROOT / "images" / "logos" / f"{manufacturer_id}{suffix}"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(response.content)
    if suffix == ".png":
        # Logos PNG : WebP sans perte, 480 × 240 pixels au plus (décision d'Isaac, 27/12/2026 ;
        # voir scripts/logos_webp.py). Les SVG restent tels quels. (Claude, IA)
        from PIL import Image
        webp = path.with_suffix(".webp")
        with Image.open(path) as im:
            im = im.convert("RGBA")
            im.thumbnail((480, 240), Image.LANCZOS)
            im.save(webp, "WEBP", lossless=True, method=6)
        path.unlink()
        suffix = ".webp"
    return {
        "image": f"images/logos/{manufacturer_id}{suffix}",
        "credit": {"auteur": commons["auteur"], "licence": commons["licence"], "lien": commons["lien"]},
        "source": commons["lien"],
    }


LOGO_PROPS = ("P8972", "P154")  # « petit logo ou icône », puis « logo »


def brand_logos(manufacturer_id, brand):
    """Cherche l'emblème carré d'une marque (et garde à part son logo en longueur)."""
    result = {}
    if not brand:
        print(f"Nom de marque introuvable pour le logo {manufacturer_id}", file=sys.stderr)
        return result
    manufacturer = entity_data(manufacturer_id)
    slug = filename_slug(brand)
    seen = set()
    for prop in LOGO_PROPS:
        for filename in claim_values(manufacturer, prop):
            if filename in seen:
                continue
            seen.add(filename)
            try:
                commons = commons_file(filename)
            except requests.RequestException as error:
                print(f"Logo Commons indisponible pour {brand} : {error}", file=sys.stderr)
                continue
            if not commons:
                continue
            width, height = commons["info"].get("width") or 0, commons["info"].get("height") or 0
            ratio = width / height if width and height else 99
            kind = "embleme" if 0.67 <= ratio <= 1.5 else "texte"
            if kind in result:
                continue
            logo = download_logo(filename, slug if kind == "embleme" else f"{slug}-texte")
            if logo:
                result[kind] = logo
                print(f"  Logo {brand} ({'emblème carré' if kind == 'embleme' else 'logo en longueur'}) : {filename}")
    if "embleme" not in result:
        print(f"Aucun emblème carré trouvé pour {brand} : badge d'initiales", file=sys.stderr)
        texte = result.get("texte", {}).get("image", "")
        if texte.endswith(".svg"):
            try:
                from initiales import make
                target = f"images/logos/{slug}-initiales.svg"
                make(ROOT / texte, ROOT / target)
                result["initiales"] = {"image": target}
            except (Exception, SystemExit) as error:  # un logo inhabituel ne doit pas arrêter le robot
                print(f"Initiales impossibles pour {brand} : {error}", file=sys.stderr)
    return result


def date_range():
    today = datetime.now(timezone.utc).date()
    end = today.replace(day=1) - timedelta(days=1)
    month = end.month - 11
    year = end.year
    while month <= 0:
        month += 12
        year -= 1
    start = end.replace(year=year, month=month, day=1)
    return start.strftime("%Y%m%d"), end.strftime("%Y%m%d")


def pageviews(row):
    for language, value in (("fr", row.get("wiki_fr")), ("en", row.get("wiki_en"))):
        title = article_title(value)
        if not title:
            continue
        start, end = date_range()
        project = f"{language}.wikipedia.org"
        article = quote(title.replace(" ", "_"), safe="")
        url = (f"https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/"
               f"{project}/all-access/user/{article}/monthly/{start}/{end}")
        try:
            data = get_json(url)
        except requests.RequestException as error:
            print(f"Vues Wikimedia indisponibles pour {title} : {error}", file=sys.stderr)
            continue
        return sum(item.get("views", 0) for item in data.get("items", [])), url
    return None


# Grandes Wikipédia dont on additionne les visites (les petites changent peu le total).
LANGUES_VUES = ("en", "de", "fr", "it", "es", "ja", "ru", "pt", "nl", "pl", "sv", "zh", "ko", "cs",
                "tr", "ar", "fa", "uk", "hu", "fi", "no", "da")


def pageviews_all(entity, years=3):
    """Visites moyennes par an, toutes langues additionnées, sur les 3 dernières années complètes de mois.
    La moyenne lisse l'effet d'actualité (salon, sortie d'un modèle)."""
    links = entity.get("sitelinks", {})
    today = datetime.now(timezone.utc).date()
    end = today.replace(day=1) - timedelta(days=1)
    start = end.replace(year=end.year - years, day=1) + timedelta(days=32)
    start = start.replace(day=1)
    def vues(language):
        title = (links.get(f"{language}wiki") or {}).get("title")
        if not title:
            return None
        article = quote(title.replace(" ", "_"), safe="")
        url = (f"https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/{language}.wikipedia.org/"
               f"all-access/user/{article}/monthly/{start:%Y%m%d}/{end:%Y%m%d}")
        try:
            data = get_json(url)
        except requests.RequestException as error:
            print(f"Vues indisponibles pour {language}:{title} : {error}", file=sys.stderr)
            return None
        return sum(item.get("views", 0) for item in data.get("items", []))

    # Claude (IA) : 4 requêtes à la fois (chacune garde sa pause d'une seconde) au lieu d'une par une :
    # c'était l'essentiel de la durée du robot (une vingtaine de langues par carte).
    with ThreadPoolExecutor(max_workers=4) as pool:
        resultats = list(pool.map(vues, LANGUES_VUES))
    lues = [lang for lang, v in zip(LANGUES_VUES, resultats) if v is not None]
    total = sum(v for v in resultats if v is not None)
    return (round(total / years), lues) if lues else None


def language_count(entity):
    excluded = {"commonswiki", "metawiki", "specieswiki", "wikidatawiki"}
    return sum(1 for site in entity.get("sitelinks", {})
               if site.endswith("wiki") and site not in excluded)


def filename_slug(value):
    normalized = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode("ascii")
    slug = re.sub(r"[^a-z0-9]+", "-", normalized.lower()).strip("-")
    if not slug:
        raise ValueError(f"Nom de marque invalide pour un fichier logo : {value!r}")
    return slug


def update_score(card, entity, row):
    score = card.setdefault("scoreRarete", {})
    if is_missing(score.get("langues")):
        score["langues"] = language_count(entity)
        card.setdefault("sources", {})["scoreRarete.langues"] = source_url(card["wikidata"])
    toutes = pageviews_all(entity)  # recalculé à chaque passage : la popularité évolue
    if toutes is not None:
        score["vuesAn"], langues = toutes
        card.setdefault("sources", {})["scoreRarete.vuesAn"] = (
            "Wikimedia, visites moyennes par an sur 3 ans, langues : " + ", ".join(langues))
    if is_missing(score.get("vues12m")):
        result = pageviews(row)
        if result is not None:
            views, url = result
            score["vues12m"] = views
            card.setdefault("sources", {})["scoreRarete.vues12m"] = url


def fill_claim(card, entity, qid, field, prop, convert):
    if not is_missing(card.get(field)):
        return
    values = convert(entity, prop)
    if values:
        fill(card, field, values, source_url(qid, prop))


def missing_fields(card):
    fields = [
        "marque", "pays", "nom", "modele", "code", "debut", "fin", "cat", "carro",
        "energie", "puissance", "couple", "vmax", "acc", "poids",
        "prod", "moteur", "position", "trans", "boite", "histo", "info",
        "rar", "wiki_fr", "wiki_en", "wikidata", "image",
    ]
    missing = [field for field in fields if is_missing(card.get(field))
               and not (field == "fin" and card.get("fin") is None)]
    credit = card.get("credit_image") or {}
    if not all(credit.get(key) for key in ("auteur", "licence", "lien")):
        missing.append("credit_image")
    score = card.get("scoreRarete") or {}
    missing.extend(f"scoreRarete.{key}" for key in ("langues", "vues12m")
                   if score.get(key) is None)
    return missing


def write_report(cards):
    lines = ["# Rapport de complétude", "",
             "Champs encore vides après la dernière récupération (les valeurs manuelles sont conservées).", ""]
    for card in cards:
        missing = missing_fields(card)
        lines.append(f"- **{card.get('id', 'sans identifiant')} — {card.get('nom') or 'Sans nom'}** : "
                     + (", ".join(f"`{field}`" for field in missing) if missing else "aucun champ manquant"))
    to_check = [card for card in cards if card.get("image_a_verifier")]
    lines += ["", "## Photos à vérifier", "",
              "Photos prises sur l'article général du modèle : elles peuvent montrer une autre version ou génération. "
              "Pour imposer une photo, remplir la colonne image_commons du fichier source.", ""]
    lines += [f"- **{card['id']} — {card.get('nom') or 'Sans nom'}** : {card.get('sources', {}).get('image', '')}"
              for card in to_check] or ["- aucune"]
    lines += ["", "## Valeurs ignorées (unité inconnue)", ""]
    lines += [f"- {line}" for line in ignored_units] or ["- aucune"]
    REPORT_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")


def recover(brand, cibles=None):
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]*", brand):
        raise ValueError("Le nom de marque doit contenir uniquement des lettres minuscules, chiffres, tirets ou underscores.")
    source_path = SOURCES_DIR / f"{brand}.csv"
    if not source_path.is_file():
        raise FileNotFoundError(f"Fichier source introuvable : {source_path.relative_to(ROOT)}")

    with source_path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        required = {"id", "nom", "wiki_fr", "wiki_en", "wikidata"}
        if not reader.fieldnames or not required.issubset(reader.fieldnames):
            raise ValueError(f"Le CSV doit contenir les colonnes : {', '.join(sorted(required))}")
        rows = list(reader)
    if cibles:
        # Relance ciblée : seules ces cartes sont traitées, les autres ne bougent pas.
        inconnues = set(cibles) - {(r.get("id") or "").strip() for r in rows}
        if inconnues:
            raise SystemExit(f"Cartes absentes du CSV : {', '.join(sorted(inconnues))}")
        rows = [r for r in rows if (r.get("id") or "").strip() in cibles]
        print(f"Relance ciblée sur {len(rows)} carte(s) : {', '.join(cibles)}")

    cards = json.loads(CARDS_PATH.read_text(encoding="utf-8"))
    by_id = {card["id"]: card for card in cards}
    logo_cache = {}
    # Une même photo ne sert jamais à deux cartes (ex. l'article général d'un modèle partagé par plusieurs versions).
    used_images = {unquote(card.get("sources", {}).get("image", "")).rsplit("File:", 1)[-1].replace("_", " ")
                   for card in cards if card.get("image")}

    echecs = []
    debut_suivi = time.time()
    for numero, row in enumerate(rows, 1):
        avancement(numero, len(rows), debut_suivi, (row.get("nom") or row.get("id") or "").strip())
        try:
            card_id = (row.get("id") or "").strip()
            if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]*", card_id):
                raise ValueError(f"Identifiant de carte invalide dans {source_path.name} : {card_id!r}")
            card = by_id.get(card_id)
            if not card:
                print(f"Carte absente de cartes.json, ligne ignorée : {row.get('id')}", file=sys.stderr)
                continue
            card["liste"] = brand  # liste d'origine (fichier CSV) : sert à la page de choix des photos
            if card.get("verifie") is True:
                print(f"Carte vérifiée, inchangée : {card['id']}")
                continue
            article_source = wikipedia_url(row.get("wiki_fr"), "fr") or wikipedia_url(row.get("wiki_en"), "en")
            for field in ("nom", "wiki_fr", "wiki_en"):
                fill(card, field, (row.get(field) or "").strip(), article_source)

            qid = (card.get("wikidata") or row.get("wikidata") or "").strip()
            if not qid:
                qid = qid_from_wikipedia(row.get("wiki_fr"), "fr")
            if not qid:
                qid = qid_from_wikipedia(row.get("wiki_en"), "en")
            if not qid or not re.fullmatch(r"Q\d+", qid):
                print(f"QID introuvable pour {card['id']}", file=sys.stderr)
                continue
            fill(card, "wikidata", qid, source_url(qid))
            qid = card["wikidata"]
            entity = entity_data(qid)
            if not entity:
                print(f"Entité Wikidata introuvable : {qid}", file=sys.stderr)
                continue
            base_url = source_url(qid)

            country_ids = [entity_id(value) for value in claim_values(entity, "P495")]
            if country_ids and is_missing(card.get("pays")):
                country = label_for(country_ids[0])
                fill(card, "pays", country, source_url(qid, "P495"))

            manufacturer_ids = [entity_id(value) for value in claim_values(entity, "P176")]
            manufacturer_ids = [value for value in manufacturer_ids if value]
            manufacturer_id = manufacturer_ids[0] if manufacturer_ids else ""
            if manufacturer_id and is_missing(card.get("marque")):
                fill(card, "marque", label_for(manufacturer_id), source_url(qid, "P176"))

            start_property = "P571" if claim_values(entity, "P571") else "P2031"
            start_years = [year_from_time(value) for value in claim_values(entity, start_property)]
            start_years = [year for year in start_years if year is not None]
            if start_years:
                fill(card, "debut", min(start_years), source_url(qid, start_property))
            end_years = [year_from_time(value) for value in claim_values(entity, "P2032")]
            end_years = [year for year in end_years if year is not None]
            if end_years and card.get("fin") == "":
                fill(card, "fin", max(end_years), source_url(qid, "P2032"))

            # Mode léger (LEGER=1) : Claude remplit lui-même les chiffres techniques à partir des sources
            # (data/recherche/<marque>.json) ; le robot ne garde que les liens, les dates et la notoriété.
            if os.environ.get("LEGER") != "1":
                fill_claim(card, entity, qid, "puissance", "P2109",
                           lambda item, prop: numeric_values(item, prop, "power"))
                fill_claim(card, entity, qid, "vmax", "P2052",
                           lambda item, prop: numeric_values(item, prop, "speed"))
                fill_claim(card, entity, qid, "poids", "P2067",
                           lambda item, prop: numeric_values(item, prop, "mass"))
                production = numeric_values(entity, "P1092", "count")
                if production:
                    fill(card, "prod", production[0], source_url(qid, "P1092"))

            score = card.setdefault("scoreRarete", {})
            update_score(card, entity, row)

            forced_image = (row.get("image_commons") or "").strip()
            if forced_image.lower().startswith("file:") or forced_image.lower().startswith("fichier:"):
                forced_image = forced_image.split(":", 1)[1]
            # « aucune » : tu as choisi de laisser cette carte sans photo.
            image_values = [forced_image] if forced_image and forced_image.lower() != "aucune" else []
            # Les photos sont l'affaire du robot « Chercher les photos » : ce robot ne pose plus que
            # la photo imposée à la main dans la colonne image_commons de la liste.
            if is_missing(card.get("image")) and image_values and forced_image:
                image = download_vehicle_image(card, image_values[0])
                if image:
                    card["image"] = image["image"]
                    credit = card.setdefault("credit_image", {})
                    for key, value in image["credit"].items():
                        if is_missing(credit.get(key)):
                            credit[key] = value
                    sources = card.setdefault("sources", {})
                    sources["image"] = image["source"]
                    sources["credit_image"] = image["source"]
                    used_images.add(image_values[0].replace("_", " "))
                    if forced_image:
                        card.pop("image_a_verifier", None)
                    else:
                        card["image_a_verifier"] = True

            # Logo choisi à la main (logo_manuel) : le robot n'y touche plus.
            # Constructeur différent de la marque de la carte (ex. Lancia pour la Lancia-Ferrari D50) :
            # on ne prend pas son logo, sinon il écraserait celui de la marque.
            fabricant = (label_for(manufacturer_id) or "").lower() if manufacturer_id else ""
            meme_marque = not card.get("marque") or card["marque"].lower() in fabricant or fabricant in card["marque"].lower()
            if manufacturer_id and meme_marque and not card.get("logo_manuel"):
                if manufacturer_id not in logo_cache:
                    logo_cache[manufacturer_id] = brand_logos(manufacturer_id, card.get("marque") or label_for(manufacturer_id))
                logos = logo_cache[manufacturer_id]
                sources = card.setdefault("sources", {})
                if logos.get("embleme"):
                    # L'emblème carré remplace toujours un logo trouvé automatiquement.
                    card["logo"] = logos["embleme"]["image"]
                    card["credit_logo"] = logos["embleme"]["credit"]
                    sources["logo"] = sources["credit_logo"] = logos["embleme"]["source"]
                elif str(card.get("logo", "")).startswith("images/logos/") and not logos.get("embleme"):
                    # Un logo en longueur n'est pas un emblème : la carte affiche les initiales en attendant.
                    card["logo"] = ""
                if logos.get("initiales"):
                    card["logo_initiales"] = logos["initiales"]["image"]
                if logos.get("texte"):
                    card["logo_texte"] = logos["texte"]["image"]
                    card["credit_logo_texte"] = logos["texte"]["credit"]

            print(f"Traité : {card['id']} ({base_url})")
        except requests.RequestException as error:
            echecs.append(row.get("id"))
            print(f"Échec réseau pour {row.get('id')} ({error}), carte laissée telle quelle", file=sys.stderr)
    if echecs:
        print(f"{len(echecs)} carte(s) non traitées à cause du réseau : {', '.join(echecs)}", file=sys.stderr)

    CARDS_PATH.write_text(json.dumps(cards, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    write_report(cards)
    print(f"Rapport écrit : {REPORT_PATH.relative_to(ROOT)}")



def avancement(n, total, debut, nom=""):
    """Ligne de suivi dans l'onglet Actions (voir scripts/avancement.py). Ajouté par Claude (IA), décembre 2026."""
    import avancement as A
    A.avancement(n, total, debut, nom)


def main():
    if len(sys.argv) not in (2, 3):
        raise SystemExit("Usage : python scripts/recuperer.py <marque> [carte1,carte2,...]")
    cibles = [c.strip() for c in (sys.argv[2] if len(sys.argv) == 3 else "").split(",") if c.strip()]
    recover(sys.argv[1].strip().lower(), cibles)


if __name__ == "__main__":
    main()
