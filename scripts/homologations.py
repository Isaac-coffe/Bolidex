#!/usr/bin/env python3
"""Robot « Homologations » : complète et vérifie les cartes modernes avec la base officielle européenne.

Écrit par Claude (IA) à la demande d'Isaac, décembre 2026. Deuxième source après Wikipédia : le robot
Données reste la base, celui-ci vient ensuite compléter les cases vides et signaler les écarts.

Source : base de l'Agence européenne de l'environnement (AEE) des voitures neuves immatriculées dans
l'Union européenne depuis 2010 (règlement (UE) 2019/631), interrogée par son service SQL public
« Discodata » (https://discodata.eea.europa.eu), table [CO2Emission].[latest].[co2cars]. Données publiques
de l'AEE, réutilisables en citant la source.

Pour chaque carte de route (pas de course, de concept ni de curiosité) produite en 2010 ou après :
1. cherche les lignes de la même marque dont le nom commercial contient le nom du modèle, pendant les
   années de production de la carte ;
2. écarte les lignes qui appartiennent à une autre carte de la même marque (« 500X » n'est pas la
   « 500 ») et les carrosseries break, cabriolet ou utilitaires quand la carte n'en est pas une ;
3. regroupe toutes les versions en une plage : puissance (kW convertis en ch), masse, cylindrée,
   et le nombre d'immatriculations dans l'UE (indice de diffusion pour la rareté) ;
4. remplit SEULEMENT les cases vides (puissance, poids), jamais une carte vérifiée ou validée,
   avec la source ; la masse européenne « en ordre de marche » compte 75 kg de conducteur, que le
   robot retire pour donner le poids à vide ;
5. signale dans data/rapport-homologations.md les écarts de plus de 10 % avec les valeurs déjà
   présentes : Claude les tranche à la main, rien n'est remplacé automatiquement.
Le détail de chaque correspondance est gardé dans data/homologations/<liste>.json.

Usage : python scripts/homologations.py <liste> [id1,id2,...]
"""
import json
import re
import sys
import time
import unicodedata
from pathlib import Path

import requests

RACINE = Path(__file__).resolve().parent.parent
CARTES = RACINE / "data" / "cartes.json"
DOSSIER = RACINE / "data" / "homologations"
RAPPORT = RACINE / "data" / "rapport-homologations.md"
API = "https://discodata.eea.europa.eu/sql"
TABLE = "[CO2Emission].[latest].[co2cars]"
SOURCE = "https://www.eea.europa.eu/en/datahub/datahubitem-view/fa8b1229-3db6-495d-b18e-9c9b3267c02b"
PREMIERE_ANNEE = 2010
KW_EN_CH = 1.35962
CONDUCTEUR_KG = 75
ECART = 0.10
EXCLUS = {"Course", "Concept", "Curiosité", "Avant-guerre"}
# Carrosseries qui ont souvent leur propre nom commercial : écartées si la carte n'en est pas une.
VARIANTES = {
    "break": r"\b(SW|S\.?W\.?|SPORTWAGON|SPORTSWAGON|STATION|WAGON|BREAK|ESTATE|TOURER|AVANT|VARIANT|KOMBI|TOURING)\b",
    "cabriolet": r"\b(CABRIO|CABRIOLET|SPIDER|SPYDER|ROADSTER|CONVERTIBLE|VOLANTE)\b",
    "utilitaire": r"\b(VAN|CARGO|FOURGON|COMBI|KOMBI|PANEL|PICK.?UP)\b",
}
CARRO_VARIANTE = {"Break": "break", "Berline et break": "break", "Cabriolet": "cabriolet", "Roadster": "cabriolet",
                  "Fourgon": "utilitaire", "Pick-up": "utilitaire", "Ludospace": "utilitaire"}
MARQUES_AEE = {"Citroën": "CITROEN", "Škoda": "SKODA", "Mercedes-Benz": "MERCEDES"}


def sans_accents(s):
    return "".join(c for c in unicodedata.normalize("NFD", s or "") if unicodedata.category(c) != "Mn")


def norm(s):
    return re.sub(r"[^A-Z0-9]+", " ", sans_accents(s).upper()).strip()


def nom_modele(c):
    """Nom commercial à chercher : nom de la carte sans génération ni parenthèses (« Clio III » → « CLIO »)."""
    n = re.sub(r"\(.*?\)", " ", c.get("modele") or c.get("nom") or "")
    n = re.sub(r"\b(I|II|III|IV|V|VI|VII|VIII)\b", " ", n)
    return norm(n)


def requete(sql, essais=4):
    for i in range(essais):
        try:
            r = requests.get(API, params={"query": sql, "p": 1, "nrOfHits": 5000}, timeout=120,
                             headers={"User-Agent": "Bolidex/1.0 (https://github.com/Isaac-coffe/Bolidex)"})
            r.raise_for_status()
            return r.json().get("results", [])
        except Exception as e:  # le service public est parfois lent : on réessaie
            print(f"  requête refusée ({e}), nouvel essai dans {10 * (i + 1)} s")
            time.sleep(10 * (i + 1))
    raise RuntimeError("Discodata ne répond pas")


def colonnes():
    """Noms exacts des colonnes de la table (ils changent selon les versions de la base)."""
    ligne = requete(f"SELECT TOP 1 * FROM {TABLE}")[0]
    def trouve(*motifs):
        for k in ligne:
            if any(re.fullmatch(m, k, re.I) for m in motifs):
                return k
        raise RuntimeError(f"colonne introuvable : {motifs} parmi {list(ligne)}")
    return {"mk": trouve(r"mk"), "cn": trouve(r"cn"), "an": trouve(r"year"),
            "kw": trouve(r"ep.*kw.*", r"ep"), "kg": trouve(r"m \(kg\)", r"m"), "cc": trouve(r"ec.*cm3.*", r"ec"),
            "r": trouve(r"r"), "st": next((k for k in ligne if k.lower() == "status"), None)}


def lignes_marque(col, marque):
    """Toutes les combinaisons nom commercial × année × motorisation d'une marque, déjà regroupées."""
    mk = MARQUES_AEE.get(marque, norm(marque))
    q = lambda c: f"[{c}]"
    sql = (f"SELECT {q(col['cn'])} AS cn, {q(col['an'])} AS an, MIN({q(col['kw'])}) AS kw_min, MAX({q(col['kw'])}) AS kw_max, "
           f"MIN({q(col['kg'])}) AS kg_min, MAX({q(col['kg'])}) AS kg_max, MIN({q(col['cc'])}) AS cc_min, MAX({q(col['cc'])}) AS cc_max, "
           f"SUM({q(col['r'])}) AS r{f', {q(col[chr(115)+chr(116)])} AS st' if col['st'] else ''} FROM {TABLE} "
           f"WHERE UPPER({q(col['mk'])}) LIKE '%{mk.replace(chr(39), '')}%' "
           f"GROUP BY {q(col['cn'])}, {q(col['an'])}{f', {q(col[chr(115)+chr(116)])}' if col['st'] else ''}")
    lignes = requete(sql)
    # Une même année peut exister en version provisoire (P) et définitive (F) : on garde la définitive.
    finales = {(l["cn"], l["an"]) for l in lignes if l.get("st") == "F"}
    return [l for l in lignes if l.get("st") in (None, "F") or (l["cn"], l["an"]) not in finales]


def correspond(c, ligne, autres):
    """La ligne (nom commercial) appartient-elle à cette carte ? `autres` = jeux de mots des autres cartes
    (même marque : nom du modèle ; autre marque : marque + modèle, pour reconnaître « 500 ABARTH »)."""
    cn, modele = norm(ligne["cn"]), nom_modele(c)
    if not modele or not re.search(rf"(^| ){re.escape(modele)}( |$)", cn):
        return False
    mots_cn, mots = set(cn.split()), set(modele.split())
    # Une autre carte plus précise qui colle aussi (500X, Clio RS, Abarth 500…) : la ligne est à elle.
    if any(a > mots and a <= mots_cn for a in autres):
        return False
    variante = CARRO_VARIANTE.get(c.get("carro"))
    for nom, motif in VARIANTES.items():
        if nom != variante and re.search(motif, cn):
            return False
    return True


def annees(c):
    debut = c.get("debut") or 0
    fin = c.get("fin") if isinstance(c.get("fin"), int) else 9999
    return max(debut, PREMIERE_ANNEE), fin


def traiter(liste, ids=None):
    cartes = json.loads(CARTES.read_text(encoding="utf-8"))
    cibles = [c for c in cartes if (c.get("liste") or "porsche") == liste and (not ids or c["id"] in ids)
              and c.get("cat") not in EXCLUS and annees(c)[1] >= PREMIERE_ANNEE and (c.get("debut") or 0) <= 2030]
    if not cibles:
        print("Aucune carte moderne de route dans cette liste.")
        return
    col = colonnes()
    print("Colonnes :", col)
    par_marque, resultats, rapport = {}, {}, []
    for c in cibles:
        m = c["marque"]
        if m not in par_marque:
            print(f"Lecture de la marque {m}…")
            par_marque[m] = lignes_marque(col, m)
            print(f"  {len(par_marque[m])} combinaisons nom × année")
        autres = [set((nom_modele(a) if a["marque"] == m else norm(a["marque"]) + " " + nom_modele(a)).split())
                  for a in cartes if a["id"] != c["id"]]
        a0, a1 = annees(c)
        lignes = [l for l in par_marque[m] if l.get("an") and a0 <= int(l["an"]) <= a1 + 1 and correspond(c, l, autres)]
        if not lignes:
            resultats[c["id"]] = {"trouve": False}
            continue
        val = lambda k, f: [l[k] for l in lignes if isinstance(l.get(k), (int, float)) and l[k] > 0 and f(l[k])]
        kw = val("kw_min", lambda x: x < 1500) + val("kw_max", lambda x: x < 1500)
        kg = val("kg_min", lambda x: 400 < x < 4000) + val("kg_max", lambda x: 400 < x < 4000)
        cc = val("cc_min", lambda x: x > 0) + val("cc_max", lambda x: x > 0)
        res = {"trouve": True, "noms": sorted({l["cn"] for l in lignes}), "annees": [min(int(l["an"]) for l in lignes), max(int(l["an"]) for l in lignes)],
               "immatriculations_ue": int(sum(l.get("r") or 0 for l in lignes)),
               "puissance_ch": [round(min(kw) * KW_EN_CH), round(max(kw) * KW_EN_CH)] if kw else None,
               "poids_kg": [min(kg) - CONDUCTEUR_KG, max(kg) - CONDUCTEUR_KG] if kg else None,
               "cylindree_cm3": [min(cc), max(cc)] if cc else None, "source": SOURCE}
        resultats[c["id"]] = res
        if c.get("verifie") or c.get("validee"):
            continue  # une carte vérifiée ou publiée ne change jamais automatiquement : seulement le rapport
        for champ, cle in (("puissance", "puissance_ch"), ("poids", "poids_kg")):
            v = res.get(cle)
            if not v:
                continue
            actuel = c.get(champ) or []
            if not actuel:
                c[champ] = sorted(set(v))
                c.setdefault("sources", {})[champ] = SOURCE
                rapport.append(f"| {c['id']} | {c['nom']} | {champ} | (vide) | {'–'.join(map(str, sorted(set(v))))} | rempli |")
            else:
                lo, hi = min(actuel), max(actuel)
                if abs(lo - v[0]) > ECART * v[0] or abs(hi - v[1]) > ECART * v[1]:
                    rapport.append(f"| {c['id']} | {c['nom']} | {champ} | {lo}–{hi} | {v[0]}–{v[1]} | écart à trancher |")
    for c in cibles:  # écarts aussi signalés pour les cartes vérifiées
        if (c.get("verifie") or c.get("validee")) and resultats.get(c["id"], {}).get("trouve"):
            res = resultats[c["id"]]
            for champ, cle in (("puissance", "puissance_ch"), ("poids", "poids_kg")):
                v, actuel = res.get(cle), c.get(champ) or []
                if v and actuel and (abs(min(actuel) - v[0]) > ECART * v[0] or abs(max(actuel) - v[1]) > ECART * v[1]):
                    rapport.append(f"| {c['id']} | {c['nom']} | {champ} | {min(actuel)}–{max(actuel)} | {v[0]}–{v[1]} | écart (carte publiée) |")
    CARTES.write_text(json.dumps(cartes, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    DOSSIER.mkdir(parents=True, exist_ok=True)
    chemin = DOSSIER / f"{liste}.json"
    anciens = json.loads(chemin.read_text(encoding="utf-8")) if chemin.exists() else {}
    anciens.update(resultats)
    chemin.write_text(json.dumps(anciens, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    trouves = sum(1 for r in resultats.values() if r["trouve"])
    texte = [f"# Rapport du robot Homologations ({liste})", "",
             f"Source : base européenne des voitures neuves immatriculées depuis {PREMIERE_ANNEE} (AEE, Discodata).", "",
             f"Cartes modernes de route examinées : {len(cibles)} ; retrouvées dans la base : {trouves}.", "",
             "| Carte | Nom | Donnée | Carte | Base européenne | Suite |", "| --- | --- | --- | --- | --- | --- |", *rapport, "",
             "## Non retrouvées", "", *[f"- {i}" for i, r in resultats.items() if not r["trouve"]], ""]
    RAPPORT.write_text("\n".join(texte), encoding="utf-8")
    print(f"{trouves}/{len(cibles)} cartes retrouvées, {sum('rempli' in l for l in rapport)} cases remplies, "
          f"{sum('écart' in l for l in rapport)} écarts à trancher.")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    traiter(sys.argv[1], set(filter(None, (sys.argv[2] if len(sys.argv) > 2 else "").split(","))))
