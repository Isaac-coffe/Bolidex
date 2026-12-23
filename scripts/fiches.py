#!/usr/bin/env python3
"""Robot « Fiches techniques » : remplit les stats des cartes à partir des infobox de Wikipédia.

Wikidata contient peu de fiches techniques ; les articles Wikipédia, eux, ont presque tous une
infobox (puissance, couple, vitesse maxi, poids, moteur, boîte…). Pour chaque carte, le robot :
1. lit l'infobox de l'article français, puis de l'article anglais ;
2. en tire les valeurs, converties en ch, N·m, km/h, kg et secondes (plage min–max si l'article
   couvre plusieurs versions) ;
3. remplit SEULEMENT les champs vides, avec la source, sans toucher une carte vérifiée ;
4. garde l'introduction des articles dans `data/textes/<marque>.json` : Claude s'en sert pour
   écrire l'historique et l'info de chaque carte avec ses propres mots.

Usage : python scripts/fiches.py porsche
"""
import csv
import json
import re
import time
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import recuperer as R  # noqa: E402
import normes  # noqa: E402
import avancement as A  # noqa: E402

TEXTES_DIR = R.ROOT / "data" / "textes"
RAPPORT = R.ROOT / "data" / "rapport-fiches.md"
NB = r"(\d+(?:[ \u00a0\u202f.,]\d{3})*(?:[.,]\d+)?)"

# Noms des champs dans les infobox : français, anglais, italien, espagnol, japonais.
CHAMPS = {
    "puissance": ["puissance", "puissance maximale", "power", "power_output", "power output",
                  "potenza", "potenza massima", "potencia", "potencia máxima", "最高出力"],
    "couple": ["couple", "couple maximal", "torque", "coppia", "coppia massima", "par motor", "par", "最大トルク"],
    "vmax": ["vitesse maxi", "vitesse maximale", "vitesse max", "vitesse", "top_speed", "top speed",
             "velocità massima", "velocità max", "velocità", "velocidad máxima", "最高速度"],
    "acc": ["0 à 100 km/h", "0 à 100", "accélération", "0-100 km/h", "acceleration", "accelerazione", "aceleración", "加速"],
    "poids": ["poids", "poids à vide", "masse", "masse à vide", "weight", "curb_weight", "curb weight", "kerb_weight",
              "peso", "massa", "peso en vacío", "車両重量", "重量"],
    "prod": ["production", "nombre d'exemplaires", "exemplaires", "units", "esemplari prodotti", "esemplari",
             "unità prodotte", "unidades producidas", "unidades", "生産台数", "販売台数"],
    "moteur": ["moteur", "moteurs", "engine", "motore", "motor", "エンジン"],
    "position": ["position du moteur", "position moteur", "layout"],
    "trans": ["transmission", "layout", "trazione", "tracción", "駆動方式"],
    "boite": ["boîte de vitesses", "boite de vitesses", "boîte", "transmission", "cambio", "caja de cambios", "変速機"],
}
# Langues lues en premier selon le pays de la marque : l'article du pays d'origine est souvent le plus complet.
PAYS_LANGUES = {"France": ["fr"], "Italie": ["it"], "Allemagne": ["de"], "Autriche": ["de"], "Suisse": ["de", "fr"],
                "Japon": ["ja"], "Royaume-Uni": ["en"], "États-Unis": ["en"], "Suède": ["sv"], "Espagne": ["es"],
                "Corée du Sud": ["ko"], "Tchéquie": ["cs"], "Pays-Bas": ["nl"], "Chine": ["zh"]}
LANGUES_INFOBOX = ("fr", "en", "it", "es", "ja")   # langues dont on sait lire l'infobox
MAX_ARTICLES = 4                                   # articles lus par carte, du plus riche au moins riche


def articles(card, row):
    """Articles Wikipédia de la carte dans chaque langue, du plus utile au moins utile :
    langue du pays de la marque, puis les autres par taille décroissante (le plus riche d'abord)."""
    titres = {}
    if card.get("wikidata"):
        for cle, lien in R.entity_data(card["wikidata"]).get("sitelinks", {}).items():
            langue = cle[:-4] if cle.endswith("wiki") else None
            if langue in LANGUES_INFOBOX or langue == "de":
                titres[langue] = lien.get("title")
    for langue in ("fr", "en"):  # un titre donné à la main dans la liste a priorité
        t = R.article_title(row.get(f"wiki_{langue}") or card.get(f"wiki_{langue}"))
        if t:
            titres[langue] = t
    tailles = {}
    for langue, titre in titres.items():
        try:
            data = R.get_json(f"https://{langue}.wikipedia.org/w/api.php", {
                "action": "query", "prop": "info", "titles": titre, "redirects": 1, "format": "json"})
            tailles[langue] = max((p.get("length", 0) for p in data.get("query", {}).get("pages", {}).values()), default=0)
        except R.requests.RequestException:
            tailles[langue] = 0
    pays = [l for l in PAYS_LANGUES.get(card.get("pays") or "", []) if l in titres]
    autres = sorted((l for l in titres if l not in pays), key=lambda l: -tailles.get(l, 0))
    return [(l, titres[l], tailles.get(l, 0)) for l in pays + autres]


def wikitexte(titre, langue):
    """Article entier (avant le 23/12/2026 : seulement l'introduction, où les infobox anglaise et italienne
    n'ont pas de puissance)."""
    data = R.get_json(f"https://{langue}.wikipedia.org/w/api.php", {
        "action": "parse", "page": titre, "prop": "wikitext", "redirects": 1, "format": "json"})
    return data.get("parse", {}).get("wikitext", {}).get("*", "")


def introduction(titre, langue):
    data = R.get_json(f"https://{langue}.wikipedia.org/w/api.php", {
        "action": "query", "prop": "extracts", "exintro": 1, "explaintext": 1, "redirects": 1,
        "titles": titre, "format": "json"})
    for page in data.get("query", {}).get("pages", {}).values():
        return page.get("extract", "") or ""
    return ""


def infobox(texte):
    """Découpe l'infobox en {champ: valeur brute}."""
    debut = re.search(r"\{\{\s*(?:Infobox[ _](?:Automobile|automobile|Véhicule|Voiture|Racing car|racing car|Formula One car|[Aa]uto)"
                      r"|Auto\d?(?=\s*[\n|])|Ficha de automóvil|基礎情報[ _]自動車)", texte)
    if not debut:
        return {}
    i, prof = debut.start(), 0
    while i < len(texte):
        if texte.startswith("{{", i):
            prof += 1; i += 2; continue
        if texte.startswith("}}", i):
            prof -= 1; i += 2
            if prof == 0:
                break
            continue
        i += 1
    corps = texte[debut.end():i - 2]
    champs, prof, courant = {}, 0, ""
    morceaux = []
    for ch in re.split(r"(\{\{|\}\}|\[\[|\]\]|\|)", corps):
        if ch in ("{{", "[["):
            prof += 1
        elif ch in ("}}", "]]"):
            prof -= 1
        if ch == "|" and prof == 0:
            morceaux.append(courant); courant = ""
        else:
            courant += ch
    morceaux.append(courant)
    for m in morceaux:
        if "=" in m:
            k, v = m.split("=", 1)
            champs[k.strip().lower().replace("_", " ")] = v.strip()
    return champs


def nettoyer(v):
    v = re.sub(r"<ref[^>]*/>|<ref[^>]*>.*?</ref>|<!--.*?-->", " ", v, flags=re.S)
    v = re.sub(r"<br\s*/?>", " ; ", v)
    v = re.sub(r"<[^>]+>", " ", v)
    # {{unité|300|ch}}, {{nobr|…}}, {{convert|300|hp|kW}} → « 300 ch », « 300 hp »
    for _ in range(4):
        v = re.sub(r"\{\{\s*(?:unité|unit|nobr|nowrap|nombre)\s*\|([^{}]*)\}\}",
                   lambda m: " ".join(p for p in m.group(1).split("|") if "=" not in p), v, flags=re.I)
        # {{convert|375|-|385|CV|kW}}, {{converti|440|CV|kW}}, {{cvt|300|hp}} → « 375 - 385 CV », « 440 CV »
        # (avant le 23/12/2026, l'unité des plages était perdue et « converti », l'italien, était ignoré).
        v = re.sub(r"\{\{\s*(?:convert|converti|cvt)\s*\|\s*([\d.,]+)\s*\|\s*(?:(?:-|–|to|and|e|à)\s*\|\s*([\d.,]+)\s*\|\s*)?([^|{}]+)[^{}]*\}\}",
                   lambda m: f"{m.group(1)}{' - ' + m.group(2) if m.group(2) else ''} {m.group(3).strip()}", v, flags=re.I)
        v = re.sub(r"\{\{\s*m\s*\|\s*([\d.,]+)\s*(?:\|\s*u\s*=\s*([^|{}]+))?[^{}]*\}\}",
                   lambda m: f"{m.group(1)} {m.group(2) or ''}", v, flags=re.I)
        v = re.sub(r"\{\{\s*formatnum\s*:\s*([^{}|]+)\}\}", r"\1", v, flags=re.I)
        v = re.sub(r"\{\{[^{}]*\}\}", " ", v)
    v = re.sub(r"\[\[(?:[^|\]]*\|)?([^\]]*)\]\]", r"\1", v)
    v = v.replace("'''", "").replace("''", "").replace("&nbsp;", " ")
    return re.sub(r"\s+", " ", v).strip(" ;,")


def nombre(s):
    s = s.replace("\u00a0", " ").replace("\u202f", " ")
    if re.fullmatch(r"\d{1,3}([ .,]\d{3})+", s):
        return float(re.sub(r"[ .,]", "", s))
    return float(s.replace(" ", "").replace(",", "."))


UNITES = {
    "puissance": [(r"ch|cv|ps|hp|bhp", 1.0, 1.0139), (r"kw", 1.3596, None)],
    "couple": [(r"n[·⋅.\s]?m|nm|n m", 1.0, None), (r"lb[·⋅.\s-]?ft|lbf[·⋅.\s-]?ft|ft[·⋅.\s-]?lb", 1.3558, None), (r"m\.?kg|kgm|kgf[·⋅・.\s-]?m", 9.807, None)],
    "vmax": [(r"km/h|km h", 1.0, None), (r"mph", 1.609, None)],
    "acc": [(r"s\b|sec|secondes?|secondi|segundos|秒", 1.0, None)],
    "poids": [(r"kg", 1.0, None), (r"lb|lbs", 0.4536, None), (r"t\b|tonnes?", 1000.0, None)],
}
BORNES = {"puissance": (3, 2500), "couple": (10, 3000), "vmax": (20, 500), "acc": (1.5, 40), "poids": (200, 4000)}


def valeurs(champ, texte):
    """Toutes les valeurs d'une unité connue dans le texte, converties."""
    out = []
    if champ == "puissance" and re.search(r"\d\s*(?:ch|ps|cv)\b", texte, re.I):
        texte = re.sub(NB + r"\s*kw\b", " ", texte, flags=re.I)  # la valeur en ch/PS est la référence
    for motif, facteur, facteur_hp in UNITES[champ]:
        for m in re.finditer(NB + r"\s*(?:-|–|à|to)?\s*" + r"(?:" + NB + r"\s*)?(" + motif + r")(?![a-z])", texte, re.I):
            unite = m.group(3).lower()
            f = facteur_hp if (champ == "puissance" and facteur_hp and unite.startswith(("hp", "bhp"))) else facteur
            for g in (m.group(1), m.group(2)):
                if g:
                    try:
                        x = nombre(g) * f
                    except ValueError:
                        continue
                    lo, hi = BORNES[champ]
                    if lo <= x <= hi:
                        out.append(round(x, 1) if champ == "acc" else round(x))
    return out


UNITE_PAR_DEFAUT = {"puissance": "ch", "couple": "N m", "vmax": "km/h", "acc": "s", "poids": "kg"}


def nus(champ, texte):
    """Valeurs écrites sans unité dans une infobox (« puissance = 375 à 455 », « peso = circa 1500 ») :
    les infobox française et italienne donnent l'unité dans le modèle, pas dans la case. Ajouté par Claude (IA),
    23/12/2026 : sans cela, presque aucune puissance n'était lue sur Wikipédia en français et en italien."""
    t = re.sub(r"\([^)]*\)", " ", texte)
    if re.search(r"[a-zA-Z]{3,}", re.sub(r"\b(?:à|a|to|e|et|circa|environ|ca|da|de|from)\b", " ", t, flags=re.I)):
        return []  # des mots : ce n'est pas une simple valeur, on ne devine pas
    return valeurs(champ, re.sub(NB, lambda m: f"{m.group(1)} {UNITE_PAR_DEFAUT[champ]}", t))


# Mots qui annoncent une puissance ou une vitesse maxi dans le texte des articles (pour les infobox qui n'en
# ont pas : anglaise et italienne). On ne lit que les 90 caractères qui suivent le mot.
ANNONCES = {
    "puissance": r"\b(?:potenza|power(?:ed)? output|produc(?:es|ed|ing)|develop(?:s|ed|ing)|rated at|deliver(?:s|ed|ing)|sviluppa(?:va)?|eroga(?:va)?|forni(?:va|sce)|puissance)\b",
    "vmax": r"\b(?:velocità massima|top speed|maximum speed|vitesse (?:maximale|maxi|de pointe))\b",
}


def corps(texte):
    """Plage des puissances et vitesses maxi annoncées dans le corps de l'article (toutes versions confondues).
    Refusée si l'écart est trop grand (plus de 3 fois), signe que l'article parle d'autres voitures."""
    res = {}
    for ligne in texte.split("\n"):
        if ligne.startswith(("{{", "|", "!", "{|", "*", "[[File", "[[Image", "[[Fichier", "[[File")):
            continue
        propre = nettoyer(ligne)
        # « de 0 à 100 km/h », « 0-60 mph », « da 0 a 100 km/h » : une accélération, pas une vitesse maxi.
        propre = re.sub(r"\b0\s*(?:-|–|à|a|to|/)\s*(?:100|60|62|160|200)\s*(?:km/h|km h|mph)", " ", propre, flags=re.I)
        for champ, motif in ANNONCES.items():
            for m in re.finditer(motif, propre, re.I):
                fenetre = re.split(r"(?<=[a-zà-ÿ\)])\.\s", propre[m.end():m.end() + 90])[0]  # jusqu'à la fin de la phrase
                v = valeurs(champ, fenetre)
                if v:
                    res.setdefault(champ, []).extend(v[:2])
    return {k: sorted({min(v), max(v)}) for k, v in res.items() if v and max(v) <= 3 * min(v)}


def boite_fr(t):
    """Traduit les boîtes de vitesses des articles anglais."""
    t = re.sub(r"(\d+)[- ]speed", r"\1 rapports", t, flags=re.I)
    for en, fr in (("dual-clutch", "double embrayage"), ("dual clutch", "double embrayage"), ("automatic", "automatique"),
                   ("manual", "manuelle"), ("sequential", "séquentielle"), ("semi-automatic", "semi-automatique"),
                   (" and ", " et "), (" or ", " ou ")):
        t = re.sub(en, fr, t, flags=re.I)
    return re.sub(r"(\d+ rapports) (manuelle|automatique|séquentielle|semi-automatique)", r"\2 \1", t)


def lire(champs, langue):
    """Tire de l'infobox les stats et les textes techniques, au format des cartes."""
    res = {}
    def brut(nom):
        for cle in CHAMPS[nom]:
            if cle in champs and champs[cle].strip():
                return nettoyer(champs[cle])
        return ""
    for nom in ("puissance", "couple", "vmax", "acc", "poids"):
        t = brut(nom)
        if t:
            v = valeurs(nom, t) or (nus(nom, t) if langue in ("fr", "it", "es") else [])
            if v:
                res[nom] = sorted({min(v), max(v)})
    t = brut("prod")
    if t:
        m = re.search(NB + r"\s*(?:exemplaires|unités|units|voitures|cars|built|produits|esemplari|unità|unidades|台)", t, re.I) \
            or re.fullmatch(r"\s*(?:circa|environ|ca\.?)?\s*" + NB + r"\s*", t, re.I)  # « esemplari = 2.049 »
        if m:
            try:
                n = int(nombre(m.group(1)))
                # Un nombre seul entre 1880 et 2030 est sans doute une année (« production = 1962 »).
                if not (m.re.pattern.startswith(r"\s*(?:circa") and 1880 <= n <= 2030):
                    res["prod"] = n
            except ValueError:
                pass
    t = brut("moteur")
    if t:
        res["moteur"] = t[:90]
    if langue == "en" and brut("position"):
        lay = brut("position").lower()
        if lay:
            if "mid" in lay:
                res["position"] = "Centrale arrière"
            elif "rear-engine" in lay or "rear engine" in lay:
                res["position"] = "Arrière"
            elif "front" in lay and "engine" in lay:
                res["position"] = "Avant"
            if "all-wheel" in lay or "four-wheel" in lay or "4wd" in lay or "awd" in lay:
                res["trans"] = "Intégrale"
            elif "rear-wheel" in lay or "rear wheel" in lay:
                res["trans"] = "Propulsion"
            elif "front-wheel" in lay or "front wheel" in lay:
                res["trans"] = "Traction"
        t = champs.get("transmission")
        if t:
            res["boite"] = boite_fr(nettoyer(t))[:90]
    elif langue == "fr":
        for nom in ("position", "trans", "boite"):
            t = brut(nom)
            if t:
                res[nom] = t[:90]
    # Normes communes (scripts/normes.py) : transmission et boîte écrites partout pareil.
    # Ce qui ne rentre pas dans la norme est laissé vide, pour que Claude le complète à la main.
    for nom, norme in (("trans", normes.transmission), ("boite", normes.boite)):
        if nom in res:
            res[nom] = norme(res[nom])
            if not res[nom]:
                del res[nom]
    return res


# Tableaux « Technische Daten » de Wikipédia en allemand : intitulé de ligne → champ.
LIGNES_DE = [
    (r"(?:max\.?\s*)?(?:Nenn)?leistung|Höchstleistung|Motorleistung", "puissance"),
    (r"(?:max\.?\s*)?Drehmoment", "couple"),
    (r"Höchstgeschwindigkeit|Vmax|Spitze", "vmax"),
    (r"Beschleunigung|0\s*[–-]\s*100", "acc"),
    (r"Leergewicht|Leermasse|Gewicht|Masse", "poids"),
]


def titre_de(card):
    """Titre de l'article allemand, trouvé grâce au lien Wikidata de la carte."""
    if not card.get("wikidata"):
        return None
    return R.entity_data(card["wikidata"]).get("sitelinks", {}).get("dewiki", {}).get("title")


def tableau_de(titre):
    """Valeurs des tableaux techniques d'un article allemand (toutes les versions → plage min–max)."""
    data = R.get_json("https://de.wikipedia.org/w/api.php", {
        "action": "parse", "page": titre, "prop": "wikitext", "redirects": 1, "format": "json"})
    texte = data.get("parse", {}).get("wikitext", {}).get("*", "")
    res = {}
    for tableau in re.findall(r"\{\|.*?\n\|\}", texte, flags=re.S):
        for ligne in re.split(r"\n\|-[^\n]*", tableau):
            ligne = nettoyer(ligne.replace("\n", " "))
            cellules = [c.strip() for c in re.split(r"\s*(?:\|\||!!|\||!)\s*", ligne) if c.strip()]
            if len(cellules) < 2:
                continue
            for motif, champ in LIGNES_DE:
                if re.fullmatch(rf"(?:{motif})\b.*", cellules[0], flags=re.I) and len(cellules[0]) < 45:
                    if champ == "acc" and "100" not in cellules[0] and "100" not in " ".join(cellules[1:2]):
                        continue
                    v = valeurs(champ, " ; ".join(cellules[1:]))
                    if v:
                        res.setdefault(champ, []).extend(v)
                    break
    return {k: sorted({min(v), max(v)}) for k, v in res.items()}


def main(marque, cibles=None):
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]*", marque):
        raise SystemExit("Nom de marque invalide")
    cards = json.loads(R.CARDS_PATH.read_text(encoding="utf-8"))
    by_id = {c["id"]: c for c in cards}
    with (R.SOURCES_DIR / f"{marque}.csv").open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    if cibles:
        # Relance ciblée : seules ces cartes sont traitées, les autres ne bougent pas.
        inconnues = set(cibles) - {(r.get("id") or "").strip() for r in rows}
        if inconnues:
            raise SystemExit(f"Cartes absentes du CSV : {', '.join(sorted(inconnues))}")
        rows = [r for r in rows if (r.get("id") or "").strip() in cibles]
        print(f"Relance ciblée sur {len(rows)} carte(s) : {', '.join(cibles)}")
    TEXTES_DIR.mkdir(parents=True, exist_ok=True)
    textes_path = TEXTES_DIR / f"{marque}.json"
    textes = json.loads(textes_path.read_text(encoding="utf-8")) if textes_path.exists() else {}
    journal = []
    debut_suivi = time.time()
    for numero, row in enumerate(rows, 1):
        A.avancement(numero, len(rows), debut_suivi, (row.get("nom") or row.get("id") or "").strip())
        card = by_id.get((row.get("id") or "").strip())
        if not card:
            continue
        rempli, sources_txt, en_texte = [], {}, []
        try:
            liste = articles(card, row)
            lus = [a for a in liste if a[0] in LANGUES_INFOBOX][:MAX_ARTICLES]
            for langue, titre, taille in lus:
                url = R.wikipedia_url(titre, langue)
                texte = wikitexte(titre, langue)
                intro = introduction(titre, langue)
                if intro:
                    sources_txt[langue] = {"titre": titre, "lien": url, "taille": taille, "introduction": intro[:2500]}
                if card.get("verifie") is True:
                    continue
                en_texte.append((langue, url, corps(texte)))
                for champ, valeur in lire(infobox(texte), langue).items():
                    if R.is_missing(card.get(champ)) or (champ == "prod" and card.get(champ) in (None, 0)):
                        card[champ] = valeur
                        card.setdefault("sources", {})[champ] = url
                        if champ == "prod":
                            card["prodTxt"] = ""
                        rempli.append(f"{champ} ({langue})")
            titre = titre_de(card) if card.get("verifie") is not True else None
            if titre:
                url = R.wikipedia_url(titre, "de")
                for champ, valeur in tableau_de(titre).items():
                    if R.is_missing(card.get(champ)):
                        card[champ] = valeur
                        card.setdefault("sources", {})[champ] = url
                        rempli.append(f"{champ} (de)")
            # En dernier recours, le texte des articles (infobox de toutes les langues et tableaux allemands
            # d'abord) : seulement les cases encore vides. Ajouté par Claude (IA), 23/12/2026.
            # Pas pour un article partagé par plusieurs cartes (générations de la Quattroporte, Stratos et
            # New Stratos…) : le texte mélange toutes les versions.
            partage = any(a is not card and any(a.get(k) and a.get(k) == card.get(k) for k in ("wikidata", "wiki_fr", "wiki_en"))
                          for a in cards)
            if card.get("verifie") is not True and not partage:
                # Le texte seul se trompe trop souvent (autre version, voiture concurrente citée) : une valeur
                # n'est reprise que si deux articles de langues différentes donnent la même à 10 % près.
                # Sinon elle est seulement signalée dans le rapport, pour que Claude la vérifie.
                for champ in ANNONCES:
                    vus = [(l, u, t[champ]) for l, u, t in en_texte if champ in t]
                    if not vus or not R.is_missing(card.get(champ)):
                        continue
                    proches = lambda p, q: all(abs(a - b) <= 0.1 * max(a, b) for a, b in zip((p[0], p[-1]), (q[0], q[-1])))
                    accord = next(((a, b) for i, a in enumerate(vus) for b in vus[i + 1:] if proches(a[2], b[2])), None)
                    if accord:
                        (l1, u1, v1), (l2, u2, v2) = accord
                        card[champ] = sorted({min(v1[0], v2[0]), max(v1[-1], v2[-1])})
                        card.setdefault("sources", {})[champ] = u1
                        rempli.append(f"{champ} (texte {l1}+{l2})")
                    else:
                        rempli.append(f"{champ} à vérifier, texte seul : " + " ; ".join(f"{l} {'–'.join(map(str, v))}" for l, _, v in vus))
            if sources_txt:
                textes[card["id"]] = {"nom": card.get("nom"), **sources_txt}
            langues_lues = "articles lus : " + (", ".join(f"{l} ({t // 1000} ko)" for l, _, t in lus) or "aucun")
            rempli_txt = ", ".join(rempli) or "rien de nouveau"
            journal.append((card, f"{rempli_txt} — {langues_lues}"))
            print(f"{card['id']} : {', '.join(rempli) or 'rien de nouveau'}")
        except R.requests.RequestException as error:
            journal.append((card, f"erreur réseau ({error})"))
            print(f"{card['id']} : erreur réseau ({error})", file=sys.stderr)
    R.CARDS_PATH.write_text(json.dumps(cards, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    textes_path.write_text(json.dumps(textes, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    stats = ("puissance", "couple", "vmax", "acc", "poids")
    lignes = ["# Rapport du robot Fiches techniques", "",
              "| Stat | Cartes remplies |", "| --- | --- |"]
    lignes += [f"| {s} | {sum(1 for c in cards if c.get(s))} / {len(cards)} |" for s in stats]
    lignes += ["", "| Carte | Champs ajoutés |", "| --- | --- |"]
    lignes += [f"| {c['id']} — {c.get('nom', '')} | {a} |" for c, a in journal]
    RAPPORT.write_text("\n".join(lignes) + "\n", encoding="utf-8")
    print(f"Rapport écrit : {RAPPORT.relative_to(R.ROOT)}")


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        raise SystemExit("Usage : python scripts/fiches.py <marque> [carte1,carte2,...]")
    cibles = [c.strip() for c in (sys.argv[2] if len(sys.argv) == 3 else "").split(",") if c.strip()]
    main(sys.argv[1].strip().lower(), cibles)
