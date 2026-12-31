#!/usr/bin/env python3
"""Crédit photo au bon format : le nom de l'auteur, rien d'autre (demande d'Isaac du 31/12/2026 ; Claude, IA).

« Alexandre Prevot from Nancy, France » → « Alexandre Prevot » ; pas de ville, de lien, d'adresse ni de phrase.
Une photo retouchée garde ses deux auteurs : « Thesupermat, Auge=mit ». L'auteur complet et la licence restent sur la page
Commons, que le crédit ouvre au toucher. Utilisé par les robots des photos ; controle.py refuse tout autre format.

  python scripts/credits.py          remet au bon format tous les crédits de data/cartes.json
"""
import json
import re
from pathlib import Path

INCONNU = "auteur inconnu"
MAX = 40
# Noms que les règles ne peuvent pas deviner (la phrase décrit la photo, ou la ville suit une simple virgule).
EXCEPTIONS = {
    "Grand Parc - Bordeaux, France from France": "Grand Parc - Bordeaux",
    "Andrea Pavanello, Milano": "Andrea Pavanello",
    "Riccardo Moncalvo, Torino": "Riccardo Moncalvo",
    "Norbert Aepli, Switzerland ( User:Noebu )": "Norbert Aepli",
    "Prayitno / Thank you for (12 millions +) view from Los Angeles, USA": "Prayitno",
    "CEphoto, Uwe Aranas": "Uwe Aranas",
}


def _un(t):
    t = re.sub(r"^https?://\S*?(?:User:|people/|photos/)([^/\s]+)/?\S*", lambda m: m.group(1).replace("_", " "), t.strip())
    t = re.sub(r"^No machine-readable author provided\.\s*(.+?) assumed.*", r"\1", t)
    t = re.sub(r"^This photo was taken by (.+?) (?:Autorem|Dieses|Cette|\().*", r"\1", t)
    t = re.sub(r"^FOTO:\s*(\w+).*", r"\1", t)
    t = re.sub(r"^(?:Original|Quelle|User|Photograph by|Photo by|Photo)\s*:?\s+(?=\S)|^(?:Original|Quelle|User):", "", t, flags=re.I)
    t = re.sub(r"\s*\([^)]*\)", "", t)                          # (talk), (Flickr user), (Navarra), (site.com)
    t = re.sub(r"\s+from\s+.*$", "", t)                         # la ville
    t = re.sub(r"\s+de\s+[^,]+\s*,\s*France$", "", t)
    t = re.sub(r"\s+at\s+\S*\s*\.?wikipedia\b.*$|\s+at\s+\w+ Wikipedia$", "", t, flags=re.I)
    t = re.sub(r"\s*[,-]?\s*(?:https?://|www\.)\S+.*$", "", t)  # un site
    t = re.sub(r"\s+-\s+\S+ auf \S+$", "", t)
    t = re.sub(r",\s+(?:series of|retouched|edited).*$", "", t)
    t = re.sub(r"\.\s+Agence photographique.*$", "", t)
    t = re.sub(r"^([\w.]+)@[\w.]+$", r"\1", t)                  # jamais d'adresse e-mail
    t = t.strip(" ,;/")
    return t if re.search(r"\b\w{1,3}\.$", t) else t.rstrip(" .")   # « Sergey A. » garde son point


def auteur_propre(texte):
    t = " ".join((texte or "").split())
    if t in EXCEPTIONS:
        return EXCEPTIONS[t]
    if not t:
        return ""
    if re.match(r"(unknown|inconnu|anonym|auteur inconnu)", t, re.I):
        return INCONNU
    parties = re.split(r"\s*[/;,]?\s*(?:Freisteller|Retusche|Derivative work|retouched by|edited by|Levels adjusted|cropped by)"
                       r"(?:[^/]*?\b(?:von|by uploader|by|uploader))?\s*:?\s*", re.sub(r"^No machine", "No machine", t), flags=re.I)
    noms = [n for n in dict.fromkeys(_un(p) for p in parties) if n]
    nom = ", ".join(noms)
    if len(nom) > MAX and " / " in nom:
        nom = nom.split(" / ")[0]
    return nom


def main():
    chemin = Path(__file__).resolve().parent.parent / "data/cartes.json"
    cartes = json.loads(chemin.read_text(encoding="utf-8"))
    vus = {}
    for c in cartes:
        ci = c.get("credit_image")
        if ci and ci.get("auteur") and auteur_propre(ci["auteur"]) != ci["auteur"]:
            vus[ci["auteur"]] = auteur_propre(ci["auteur"])
            ci["auteur"] = vus[ci["auteur"]]
    chemin.write_text(json.dumps(cartes, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for a, b in sorted(vus.items()):
        print(f"{a!r} → {b!r}")
    print(len(vus), "auteurs remis au bon format")


if __name__ == "__main__":
    main()
