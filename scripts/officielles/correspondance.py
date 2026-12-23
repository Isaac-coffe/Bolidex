"""Reconnaître à quelle carte appartient une ligne d'une base officielle (Claude, IA, décembre 2026).

Règles, les mêmes pour toutes les bases :
1. la marque de la ligne doit être celle de la carte (ou un autre nom de la même marque, voir commun.py) ;
2. le nom de la carte (sans génération ni parenthèses : « Clio III » → « CLIO », « 911 GT3 (996) » → « 911 GT3 ») doit apparaître
   en mots entiers dans le nom de la ligne ;
3. si une AUTRE carte est plus précise et colle aussi (« 500X », « Clio RS », « 205 GTI »), la ligne est à
   elle, pas à la carte générale ;
4. les carrosseries qui ont leur propre nom (break, cabriolet, utilitaire) sont écartées quand la carte
   n'en est pas une ;
5. l'année de la ligne doit tomber dans les années de production de la carte (aucune marge pour les
   catalogues, un an pour les registres, où l'immatriculation suit la fabrication) ; si la fin de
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


# Écritures équivalentes dans les bases (« CLIO RENAULT SPORT » = « CLIO RS »).
SYNONYMES = [(r"\bRENAULT SPORT\b", "RS"), (r"\bR S\b", "RS")]


def norm_texte(t):
    t = norm(t)
    for motif, rempl in SYNONYMES:
        t = re.sub(motif, rempl, t)
    return t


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
    fin = c.get("fin") if isinstance(c.get("fin"), int) else c.get("_fin")
    return debut, fin


ROMAINS = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X"]


def generation(c):
    """Numéro de génération écrit dans le nom de la carte (« Clio III » → « III »), sinon None."""
    mots = norm(re.sub(r"\(.*?\)", " ", c.get("nom") or "")).split()
    return next((m for m in mots[1:] if m in ROMAINS), None)


def preparer(cartes):
    """Ajoute à chaque carte ce qu'il faut pour la reconnaissance (mots du modèle, mots des autres cartes)."""
    for c in cartes:
        c["_marques"] = marques_possibles(c.get("marque"))
        c["_mots"] = set(nom_modele(c).split())
        c["_gen"] = generation(c)
    # Fin de production inconnue : la génération suivante de même nom (« Punto I » → « Punto II »,
    # « Panda (2003) » → « Panda (2012) ») donne la fin ; sinon on garde la règle des 12 ans.
    # Même marque exactement : l'Abarth 500 (2008) n'est pas la suite de la Fiat 500 (2007).
    # Ajouté par Claude (IA) : la Punto I recevait les moteurs de la Punto II.
    for c in cartes:
        d = c.get("debut") if isinstance(c.get("debut"), int) else None
        suivants = [a["debut"] for a in cartes if a is not c and isinstance(a.get("debut"), int) and d and a["debut"] > d
                    and norm(a.get("marque") or "") == norm(c.get("marque") or "") and nom_modele(a) == nom_modele(c) and nom_modele(c)]
        c["_fin"] = min(suivants) if suivants else None
    for c in cartes:
        c["_autres"] = [a["_mots"] if a["_marques"] & c["_marques"] else set(norm(a["marque"]).split()) | a["_mots"]
                        for a in cartes if a is not c and a["_mots"]]


def correspond(c, ligne):
    if not {norm(p) for p in str(ligne["marque"]).split("/")} & c["_marques"]:
        return False
    texte = norm_texte(ligne["texte"])
    modele = nom_modele(c)
    if not modele or not (re.search(rf"(^| ){re.escape(modele)}( |$)", texte) or colle(modele, texte)):
        return False
    mots_texte = set(texte.split())
    if any(a > c["_mots"] and a <= mots_texte for a in c["_autres"]):
        return False
    # La ligne écrit une génération juste après le nom (« LAGUNA III BERLINE ») : elle doit être la même
    # que celle de la carte.
    g = re.search(rf"(?:^| ){re.escape(modele)} ({'|'.join(ROMAINS)})(?: |$)", texte)
    if g and c.get("_gen") and g.group(1) != c["_gen"]:
        return False
    variante = CARRO_VARIANTE.get(c.get("carro"))
    for nom, motif in VARIANTES.items():
        if nom != variante and re.search(motif, texte):
            return False
    a = ligne.get("annee")
    debut, fin = annees(c)
    if a and debut:
        # Catalogue : l'édition d'une année ne contient que les voitures en vente cette année-là (pas de
        # marge, sinon la génération suivante, de même nom, s'y mêle). Registre : un an de marge.
        marge = 1 if ligne["source"] in REGISTRES else 0
        # Fin inconnue : on ne suppose pas la voiture encore produite, on s'arrête 12 ans après le début.
        if a < debut or a > (fin if fin else debut + SANS_FIN) + marge:
            return False
    return True
