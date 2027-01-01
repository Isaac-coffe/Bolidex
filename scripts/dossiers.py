#!/usr/bin/env python3
"""Robot « Dossiers » (Claude, IA, 02/01/2027) : rassemble de quoi compléter et raconter chaque carte du lot Europe.

Pour chaque carte : fiche technique ENTIÈRE (sans coupe), introduction et phrases utiles (chiffres, production, histoire)
des articles Wikipédia en français, anglais, allemand, italien, espagnol et dans la langue du pays. N'écrit aucune carte :
les dossiers vont dans dossiers/<liste>.json, sur une branche à part (serie/europe-dossiers) qui ne se fusionne pas.
"""
import collections
import json
import re
import sys
import time
from pathlib import Path
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fiches as F  # noqa: E402
import recuperer as R  # noqa: E402

SORTIE = R.ROOT / "dossiers"
TOUJOURS = ["fr", "en", "de", "it", "es"]
PAYS = {"Tchéquie": "cs", "Slovaquie": "sk", "Pologne": "pl", "Russie": "ru", "Ukraine": "uk", "Suède": "sv", "Pays-Bas": "nl", "Belgique": "nl",
        "Norvège": "no", "Danemark": "da", "Finlande": "fi", "Roumanie": "ro", "Hongrie": "hu", "Serbie": "sr", "Croatie": "hr", "Slovénie": "sl",
        "Portugal": "pt", "Turquie": "tr", "Grèce": "el", "Bulgarie": "bg", "Lettonie": "lv", "Estonie": "et", "Lituanie": "lt"}
INFOBOX = re.compile(r"\{\{\s*(?:[^{}|\n]*(?:infobox|taxobox|ficha|PKW|automob|automóvil|automobil|auto|samoch|автомоб|bil|基礎情報)[^{}|\n]*)(?=[\n|])", re.I)
IMAGE = re.compile(r"image|bild|foto|photo|légende|legend|caption|didasc|name|nom\b|logo|размер|подпись|изобр|popisek|obrázek|opis|grafika|beschreibung", re.I)
UTILE = [
    (re.compile(r"\d[\d .,]*\s*(?:exemplaires|unités|units|cars|built|examples|Exemplare|Stück|Fahrzeuge|Wagen|esemplari|unità|unidades|kus[ůy]|vozů|egzemplarz|sztuk|экземпляр|штук|exemplar|bilar|stuks|produced|produziert|gebaut|vyroben|wyprodukow|выпущен)", re.I), 3),
    (re.compile(r"\d\s*(?:PS|ch|cv|hp|bhp|kW|KM|л\.\s?с|hk|hästkrafter|koní|pk)\b"), 2),
    (re.compile(r"\d\s*(?:km/h|mph|км/ч)", re.I), 2),
    (re.compile(r"\b(?:premier|première|first|erste[rnms]?|primo|prima|primer|record|Rekord|világ|първ|перв|první|pierwsz|världens|only|unique|einzige|einmalig|unico|seul|nickname|surnom|Spitzname|genannt|named after|nommé|benannt|film|James Bond|winner|won|victoire|gewann|Sieg|vinse|famous|célèbre|berühmt|design(?:ed|er)|dessin|entworfen|prix|price|Preis|accident|Unfall|fire|museum|Museum|musée)\b", re.I), 1),
]


def boite(t):
    """Fiche technique entière : {champ: texte nettoyé}, quelle que soit la langue."""
    m = INFOBOX.search(t)
    if not m:
        return {}, ""
    i, prof = m.start(), 0
    while i < len(t):
        if t.startswith("{{", i):
            prof, i = prof + 1, i + 2
        elif t.startswith("}}", i):
            prof, i = prof - 1, i + 2
            if not prof:
                break
        else:
            i += 1
    corps, morceaux, courant, prof = t[m.end():i - 2], [], "", 0
    for ch in re.split(r"(\{\{|\}\}|\[\[|\]\]|\|)", corps):
        prof += (ch in ("{{", "[[")) - (ch in ("}}", "]]"))
        if ch == "|" and not prof:
            morceaux.append(courant)
            courant = ""
        else:
            courant += ch
    morceaux.append(courant)
    res = {}
    for x in morceaux:
        k, _, v = x.partition("=")
        # Les listes {{ubl|a|b}} et les modèles de mesure gardent leur contenu ; les autres modèles disparaissent.
        v = re.sub(r"\{\{\s*(?:ubl|unbulleted list|plainlist|flatlist|hlist|collapsible list|nowrap|val|abbr)\s*\|?", " ; ", v, flags=re.I)
        v = F.nettoyer(v.replace("\n*", " ; ")).replace("}}", " ").replace("|", " ; ")
        if k.strip() and v and not IMAGE.search(k):
            res[k.strip()[:50]] = v[:1500]
    return res, t[:m.start()] + t[i:]


def propre(t):
    t = re.sub(r"\{\|.*?\n\|\}", " ", t, flags=re.S)
    t = re.sub(r"\[\[(?:[^\[\]|:]{2,12}):[^\[\]]*(?:\[\[[^\]]*\]\][^\[\]]*)*\]\]", " ", t)
    t = re.sub(r"^=+.*?=+\s*$", "\n", t, flags=re.M)
    return [F.nettoyer(p) for p in re.split(r"\n\s*\n|\n[*#:;]+", t)]


def extrait(t):
    fiche, reste = boite(t)
    coupe = re.search(r"^==", reste, re.M)
    intro = " ".join(p for p in propre(reste[:coupe.start()] if coupe else reste[:4000]) if len(p) > 20)[:1800]
    notes = []
    corps = re.split(r"^==+\s*(?:références|notes|references|einzelnachweise|weblinks|literatur|note|voir aussi|see also|referencias|reference|přípisy|примечания|przypisy|referenser|liens externes)", reste[coupe.start():] if coupe else "", flags=re.M | re.I)[0]
    n = 0
    for p in propre(corps):
        for s in re.split(r"(?<=[a-zà-ÿа-я)»\"”]{2}[.!?])\s+(?=[A-ZÀ-ÝА-Я«\"„])", p):
            n += 1
            if 35 < len(s) < 450:
                poids = sum(w for r, w in UTILE if r.search(s))
                if poids:
                    notes.append((-poids, n, s))
    garde = sorted(sorted(notes)[:16], key=lambda x: x[1])
    return {"fiche": fiche, "intro": intro, "phrases": [s for _, _, s in garde]}


def api(langue, **p):
    for essai in range(4):
        try:
            return R.get_json(f"https://{langue}/w/api.php", {**p, "format": "json", "formatversion": 2})
        except Exception as e:  # réseau : on attend puis on recommence
            print("  nouvel essai", langue, e)
            time.sleep(5 * (essai + 1))
    return {}


def main():
    cartes = [c for c in json.loads((R.ROOT / "data" / "cartes.json").read_text(encoding="utf-8")) if c.get("maj_inventaire") == "30/12/2026"]
    qids = collections.defaultdict(list)
    for c in cartes:
        if c.get("wikidata"):
            qids[c["wikidata"]].append(c)
    liens, liste = {}, list(qids)
    for i in range(0, len(liste), 50):
        d = api("www.wikidata.org", action="wbgetentities", ids="|".join(liste[i:i + 50]), props="sitelinks")
        for q, e in (d.get("entities") or {}).items():
            liens[q] = {k[:-4]: v["title"] for k, v in (e.get("sitelinks") or {}).items() if k.endswith("wiki")}
    print(len(liens), "objets Wikidata lus")
    demandes = collections.defaultdict(lambda: collections.defaultdict(list))
    for q, cs in qids.items():
        l = liens.get(q, {})
        langues = [x for x in TOUJOURS if x in l]
        for c in cs:
            x = PAYS.get(c.get("pays"))
            if x and x in l and x not in langues:
                langues.append(x)
        if len(langues) < 2:
            langues += [x for x in ("nl", "pl", "cs", "ru", "pt", "sv", "uk", "hu") if x in l and x not in langues][:2]
        for x in langues:
            demandes[x][l[x]] += [c["id"] for c in cs]
    res = collections.defaultdict(dict)
    for langue, pages in demandes.items():
        titres = list(pages)
        print(langue, len(titres), "articles", flush=True)
        for i in range(0, len(titres), 20):
            lot, suite = titres[i:i + 20], {}
            vus = {}
            while True:
                d = api(f"{langue}.wikipedia.org", action="query", prop="revisions", rvprop="content", rvslots="main", titles="|".join(lot), **suite)
                for p in d.get("query", {}).get("pages", []):
                    if p.get("revisions"):
                        vus[p["title"]] = p["revisions"][0]["slots"]["main"]["content"]
                suite = d.get("continue") or {}
                if not suite:
                    break
            for titre, t in vus.items():
                e = extrait(t)
                e["lien"] = f"https://{langue}.wikipedia.org/wiki/" + quote(titre.replace(" ", "_"))
                for cid in pages.get(titre, []):
                    res[cid][langue] = e
            time.sleep(.3)
    SORTIE.mkdir(exist_ok=True)
    par_liste = collections.defaultdict(dict)
    for c in cartes:
        par_liste[c["liste"]][c["id"]] = res.get(c["id"], {})
    for l, d in par_liste.items():
        (SORTIE / f"{l}.json").write_text(json.dumps(d, ensure_ascii=False, indent=0), encoding="utf-8")
    vides = [c["id"] for c in cartes if not res.get(c["id"])]
    print(f"{len(cartes) - len(vides)} dossiers, {len(vides)} vides : {' '.join(vides)}")


if __name__ == "__main__":
    main()
