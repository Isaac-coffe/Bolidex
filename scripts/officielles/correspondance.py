"""Reconnaître à quelle carte appartient une ligne d'une base officielle (Claude, IA, décembre 2026).

Règles, les mêmes pour toutes les bases :
1. la marque de la ligne doit être celle de la carte (ou un autre nom de la même marque, voir commun.py) ;
2. le nom de la carte (sans génération ni parenthèses : « Clio III » → « CLIO », « 911 GT3 (996) » → « 911 GT3 ») doit apparaître
   en mots entiers dans le nom de la ligne ;
3. si une AUTRE carte est plus précise et colle aussi (« 500X », « Clio RS », « 205 GTI »), la ligne est à
   elle, pas à la carte générale ;
4. les carrosseries qui ont leur propre nom (break, cabriolet, utilitaire) sont écartées quand la carte
   n'en est pas une ;
5. l'année de la ligne doit tomber dans les années de production de la carte (un an de marge pour les
   catalogues, deux pour les registres, où l'immatriculation suit la fabrication) ; si la fin de
   production est inconnue, on s'arrête 12 ans après le début.
"""
import re

from .commun import marques_possibles, norm

VARIANTES = {
    "break": r"\b(SW|S W|SPORTWAGON|SPORTSWAGON|STATION|WAGON|BREAK|ESTATE|TOURER|AVANT|VARIANT|KOMBI|TOURING|SHOOTING BRAKE)\b",
    "cabriolet": r"\b(CABRIO|CABRIOLET|SPIDER|SPYDER|ROADSTER|CONVERTIBLE|VOLANTE|CC)\b",
    "utilitaire": r"\b(VAN|CARGO|FOURGON|PANEL|PICK UP|PICKUP|UTILITAIRE|SOCIETE|AFFAIRE)\b",
}
CARRO_VARIANTE = {"Break": "break", "Berline et break": "break", "Break de chasse": "break", "Cabriolet": "cabriolet",
                  "Roadster": "cabriolet", "Targa": "cabriolet", "Fourgon": "utilitaire", "Pick-up": "utilitaire",
                  "Ludospace": "utilitaire"}
REGISTRES = {"rdw", "nz"}
SANS_FIN = 12


def nom_modele(c):
    """Nom commercial à chercher : nom de la carte (plus précis que le champ « modèle » : « 911 GT3 » et non
    « 911 ») sans génération ni parenthèses."""
    n = re.sub(r"\(.*?\)", " ", c.get("nom") or c.get("modele") or "")
    n = re.sub(r"\b(I|II|III|IV|V|VI|VII|VIII|IX|X)\b", " ", n)
    return norm(n)


def colle(modele, texte):
    """« F12BERLINETTA » contre « F12 BERLINETTA » : mêmes mots, espaces différents."""
    cible, mots = modele.replace(" ", ""), texte.split()
    return any("".join(mots[i:j]) == cible for i in range(len(mots)) for j in range(i + 1, min(i + 4, len(mots)) + 1))


def annees(c):
    debut = c.get("debut") if isinstance(c.get("debut"), int) else None
    fin = c.get("fin") if isinstance(c.get("fin"), int) else None
    return debut, fin


def preparer(cartes):
    """Ajoute à chaque carte ce qu'il faut pour la reconnaissance (mots du modèle, mots des autres cartes)."""
    for c in cartes:
        c["_marques"] = marques_possibles(c.get("marque"))
        c["_mots"] = set(nom_modele(c).split())
    for c in cartes:
        c["_autres"] = [a["_mots"] if a["_marques"] & c["_marques"] else set(norm(a["marque"]).split()) | a["_mots"]
                        for a in cartes if a is not c and a["_mots"]]


def correspond(c, ligne):
    if not {norm(p) for p in str(ligne["marque"]).split("/")} & c["_marques"]:
        return False
    texte = norm(ligne["texte"])
    modele = nom_modele(c)
    if not modele or not (re.search(rf"(^| ){re.escape(modele)}( |$)", texte) or colle(modele, texte)):
        return False
    mots_texte = set(texte.split())
    if any(a > c["_mots"] and a <= mots_texte for a in c["_autres"]):
        return False
    variante = CARRO_VARIANTE.get(c.get("carro"))
    for nom, motif in VARIANTES.items():
        if nom != variante and re.search(motif, texte):
            return False
    a = ligne.get("annee")
    debut, fin = annees(c)
    if a and debut:
        marge = 2 if ligne["source"] in REGISTRES else 1
        # Fin inconnue : on ne suppose pas la voiture encore produite, on s'arrête 12 ans après le début.
        if a < debut or a > (fin if fin else debut + SANS_FIN) + marge:
            return False
    return True
