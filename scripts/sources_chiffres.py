#!/usr/bin/env python3
"""Sources des chiffres (Claude, IA, 30/12/2026, demande d'Isaac).

Pour chaque chiffre d'une liste (puissance, couple, vmax, 0-100, poids, production) :
  1. recopie dans `sources` de la carte l'adresse qui l'a confirmé, trouvée par le robot Confirmations ou par le
     recoupement à la main (clé « <champ>.recoupement ») ;
  2. écrit dans le doute la note « Confirmé seulement par Wikipédia (fr, en) : poids. » quand les seules sources sont
     des Wikipédia de langues différentes (règle d'Isaac du 30/12/2026) ;
  3. liste les chiffres qui n'ont encore qu'une seule source.

Aucune valeur n'est changée. Relancer le script met la note à jour sans la doubler.

Usage : python3 scripts/sources_chiffres.py <liste> [--appliquer]
"""
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

RACINE = Path(__file__).resolve().parent.parent
CARTES = RACINE / "data" / "cartes.json"
CONF = RACINE / "data" / "confirmations"
CHAMPS = {"puissance": "puissance", "couple": "couple", "vmax": "vitesse maximale", "acc": "0 à 100 km/h",
          "poids": "poids", "prod": "production"}
# Domaines des constructeurs et bases officielles : une seule de ces sources suffit.
OFFICIELS = {"peugeot", "citroen", "citroenorigins", "dsautomobiles", "renault", "renaultgroup", "alpinecars", "bugatti",
             "bugatti-newsroom", "fiat", "alfaromeo", "lancia", "ferrari", "maserati", "lamborghini", "porsche",
             "stellantis", "stellantisheritage", "stellantisnorthamerica", "dacia", "ademe", "data", "epa",
             "fueleconomy", "europa"}
# Deuxième source trouvée au recoupement du 25/12/2026, nommée dans le journal mais dont l'adresse n'avait pas été notée.
CITE = "Cité au recoupement du 25/12/2026 (adresse non notée) : "
NOTE = re.compile(r"\s*Confirmé seulement par Wikipédia \([^)]*\) : [^.]*\.")


def domaine(url):
    if url.startswith(CITE):
        return "journal:" + url[len(CITE):].lower()
    hote = urlparse(url).netloc.lower().removeprefix("www.")
    return re.sub(r"\.m\.wikipedia\.org$", ".wikipedia.org", hote)


def officiel(hote):
    morceaux = hote.split(".")
    if hote == "data.gouv.fr" or hote.endswith((".data.gouv.fr", ".europa.eu", "epa.gov")):
        return True
    nom = morceaux[-3] if len(morceaux) > 2 and morceaux[-2] in ("co", "com") else morceaux[-2] if len(morceaux) > 1 else ""
    return nom in OFFICIELS - {"data", "epa", "europa"}


def adresses(carte, champ):
    return [v for k, v in (carte.get("sources") or {}).items()
            if (k == champ or k.startswith(champ + ".")) and isinstance(v, str) and v.startswith(("http", CITE))]


def classer(urls):
    """« officiel », « deux », « wikipedia », « une » ou « aucune », et les langues de Wikipédia."""
    hotes = {domaine(u) for u in urls}
    langues = sorted(h.split(".")[0] for h in hotes if h.endswith(".wikipedia.org"))
    autres = {h for h in hotes if not h.endswith((".wikipedia.org", "wikidata.org"))}
    if any(officiel(h) for h in autres):
        return "officiel", langues
    if autres and len(autres) + len(langues) > 1:
        return "deux", langues
    if len(langues) > 1:
        return "wikipedia", langues
    return ("une" if autres or langues else "aucune"), langues


def lire(chemin):
    return json.loads(chemin.read_text(encoding="utf-8")) if chemin.exists() else {}


def completer(carte, robot, journaux):
    """Ajoute à la carte les adresses qui confirment exactement la valeur actuelle."""
    for champ in CHAMPS:
        valeur = carte.get(champ)
        if valeur in (None, "", []):
            continue
        trouvees = []
        fiche = (robot.get(carte["id"]) or {}).get("chiffres", {}).get(champ) or {}
        if fiche.get("valeur") == valeur:
            trouvees += [a.get("url") for a in fiche.get("avis") or [] if a.get("accord") == "confirme"]
        for journal in journaux:
            v = (journal.get(carte["id"]) or {}).get(champ)
            if isinstance(v, dict) and v.get("decision") in (valeur, [valeur]):
                trouvees += [v.get("url"), v.get("url2")]
        vus = {domaine(u) for u in adresses(carte, champ)}
        for url in trouvees:
            if not url or not str(url).startswith("http") or domaine(url) in vus:
                continue
            vus.add(domaine(url))
            sources, n = carte.setdefault("sources", {}), 1
            while f"{champ}.recoupement{n if n > 1 else ''}" in sources:
                n += 1
            sources[f"{champ}.recoupement{n if n > 1 else ''}"] = url


def noter(carte):
    groupes = {}
    for champ, nom in CHAMPS.items():
        if carte.get(champ) not in (None, "", []):
            genre, langues = classer(adresses(carte, champ))
            if genre == "wikipedia":
                groupes.setdefault(", ".join(langues), []).append(nom)
    doute = NOTE.sub("", carte.get("doute") or "").strip()
    notes = [f"Confirmé seulement par Wikipédia ({l}) : {', '.join(n)}." for l, n in groupes.items()]
    nouveau = " ".join(x for x in [doute, *notes] if x)
    if nouveau or "doute" in carte:
        carte["doute"] = nouveau
    return sum(map(len, groupes.values()))


def main(liste, appliquer):
    cartes = json.loads(CARTES.read_text(encoding="utf-8"))
    robot = lire(CONF / f"{liste}.json")
    journaux = [lire(f) for f in sorted(CONF.glob("manuel*.json"))]
    notes, seules, choix = 0, [], [c for c in cartes if (c.get("liste") or "porsche") == liste]
    if not choix:
        raise SystemExit(f"Aucune carte pour la liste {liste}")
    for c in choix:
        completer(c, robot, journaux)
        notes += noter(c)
        for champ in CHAMPS:
            if c.get(champ) not in (None, "", []) and classer(adresses(c, champ))[0] in ("une", "aucune"):
                seules.append(f"  {c['id']} {champ} {c[champ]} : {', '.join(adresses(c, champ)) or 'aucune source'}")
    print(f"{liste} : {notes} chiffre(s) confirmé(s) seulement par Wikipédia, {len(seules)} avec moins de deux sources")
    print("\n".join(seules))
    if appliquer:
        CARTES.write_text(json.dumps(cartes, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1].startswith("-"):
        raise SystemExit("Usage : python3 scripts/sources_chiffres.py <liste> [--appliquer]")
    main(sys.argv[1].lower(), "--appliquer" in sys.argv)
