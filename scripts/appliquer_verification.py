# -*- coding: utf-8 -*-
"""Reporte dans data/cartes.json la vérification à la main des cartes.

Écrit par Claude (IA) le 25/12/2026, à la demande d'Isaac Coffe.
Étendu par Claude (IA) le 26/12/2026 aux nouvelles cartes (listes « -maj ») :
  python3 scripts/appliquer_verification.py          → anciennes séries (comme avant)
  python3 scripts/appliquer_verification.py maj      → nouvelles cartes
  python3 scripts/appliquer_verification.py connues  → cases vides des cartes connues
    (ajouté par Claude (IA) le 26/12/2026 : lit data/verification/remplir-connues.json,
    remplit seulement les cases vides, ne remplace jamais un chiffre déjà présent ;
    journal data/confirmations/manuel-connues.json)
Pour les nouvelles cartes, seul data/verification/en-cours-maj.json est lu (pas de
règle automatique), et le journal est data/confirmations/manuel-maj.json.

Deux fichiers sont lus :
  - data/verification/en-cours-catalogue.json : la vérification à la main
    (une recherche par chiffre, faite par Claude). Pour chaque carte et chaque
    champ : « v » vaut « ok » (chiffre confirmé par une 2e source), « garde »
    (2e source introuvable ou en désaccord, on garde la valeur et on le dit),
    ou la nouvelle valeur (fourchette, nombre ou texte), avec « url » et « note » ;
  - data/verification/auto-catalogue.json : les trois règles automatiques
    validées par Isaac (voir scripts/verif_auto.py).
La décision à la main l'emporte sur la règle automatique pour le même chiffre.

Ce que fait le script :
  - une nouvelle valeur remplace l'ancienne, et sa source est notée ;
  - un chiffre confirmé garde sa valeur ; l'adresse de la 2e source est notée
    dans sources sous « <champ>.recoupement » ;
  - « garde » ajoute une phrase au doute de la carte ;
  - chaque changement est expliqué dans le doute de la carte (« Recoupement du
    25/12/2026 (Claude, IA) : … ») et dans le journal
    data/confirmations/manuel-catalogue.json.
Il ne touche pas aux photos, et chaque série ne touche que ses cartes.

Le script peut être relancé après de nouvelles vérifications : les décisions
déjà reportées (même carte, même champ, même décision, d'après le journal)
sont sautées, pour ne pas répéter les notes du doute.

À lancer seulement quand aucun robot n'écrit dans data/cartes.json sur la
branche (règle d'Isaac : un seul robot qui écrit cartes.json à la fois).
"""
import json
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
DATES = {"catalogue": "25/12/2026", "maj": "26/12/2026"}
ENTIERS = {"prod"}


def case_vide(champ, ancienne):
    """Claude (IA), 26/12/2026 : case vide au format du champ ([] pour les chiffres,
    None pour la production, texte vide pour un texte comme la boîte)."""
    if champ in ENTIERS:
        return None
    if isinstance(ancienne, str):
        return ""
    return []


def valeur_propre(champ, v):
    """Met la valeur au format des cartes : entier pour la production, fourchette sinon."""
    if champ in ENTIERS:
        if isinstance(v, list):
            v = v[0] if len(v) == 1 else v
        return int(v) if isinstance(v, (int, float)) else v
    return v


def main(serie="catalogue"):
    if serie not in DATES:
        sys.exit("série inconnue : " + serie + " (catalogue ou maj)")
    DATE = DATES[serie]
    cartes = json.loads((RACINE / "data/cartes.json").read_text(encoding="utf-8"))
    par_id = {c["id"]: c for c in cartes}
    manuel = json.loads((RACINE / f"data/verification/en-cours-{serie}.json").read_text(encoding="utf-8"))
    # Claude (IA), 26/12/2026 : les règles automatiques ne concernent que les anciennes séries.
    auto = (json.loads((RACINE / "data/verification/auto-catalogue.json").read_text(encoding="utf-8"))
            if serie == "catalogue" else {})

    decisions = {}
    for cid, champs in auto.items():
        for champ, d in champs.items():
            if not isinstance(d, dict):
                continue
            if d.get("decision") == "remplir":
                decisions[(cid, champ)] = {"v": d["valeur"], "url": d.get("url", ""),
                                           "note": "règle automatique 3 : " + d.get("note", ""), "auto": True}
            elif d.get("decision") == "ok":
                decisions[(cid, champ)] = {"v": "ok", "url": d.get("url", ""),
                                           "note": f"règle automatique {d.get('regle')} : " + d.get("note", ""),
                                           "auto": True}
    for cid, champs in manuel.items():
        for champ, d in champs.items():
            decisions[(cid, champ)] = dict(d, auto=False)

    chemin_journal = RACINE / f"data/confirmations/manuel-{serie}.json"
    journal = json.loads(chemin_journal.read_text(encoding="utf-8")) if chemin_journal.exists() else {}
    compte, absentes = {"corrigé": 0, "confirmé": 0, "gardé": 0, "ignoré": 0, "déjà reporté": 0}, []
    notes = {}
    for (cid, champ), d in sorted(decisions.items()):
        c = par_id.get(cid)
        if c is None:
            absentes.append(cid)
            continue
        # Claude (IA), 26/12/2026 : chaque série ne touche que ses propres cartes.
        # Claude (IA), 29/12/2026 : les listes « -maj » sont rangées dans leur série (scripts/fusionner_maj.py) ;
        # une nouvelle carte se reconnaît désormais à son champ « maj_inventaire ».
        if bool(c.get("maj_inventaire")) != (serie == "maj"):
            continue
        v = d["v"]
        deja = journal.get(cid, {}).get(champ)
        if deja and deja.get("decision") == v:
            compte["déjà reporté"] += 1
            continue
        ancienne = c.get(champ)
        vide = ancienne in (None, "", [])
        if v == "ok":
            if vide:
                verdict = "ignoré"   # rien à confirmer : la case est vide
            else:
                verdict = "confirmé"
                if d.get("url"):
                    c.setdefault("sources", {})[f"{champ}.recoupement"] = d["url"]
                # Claude (IA), 25/12/2026 : deuxième source éventuelle d'une confirmation.
                if d.get("url2"):
                    c.setdefault("sources", {})[f"{champ}.recoupement2"] = d["url2"]
        elif v == "garde":
            verdict = "gardé" if not vide else "ignoré"
            if not vide:
                notes.setdefault(cid, []).append(f"{champ} {ancienne} gardé sans deuxième source sûre ({d.get('note', '')})")
        elif v == "vide":
            # Claude (IA), 25/12/2026 : « vide » retire un chiffre qu'aucune deuxième source ne confirme
            # (règle d'Isaac : pas d'info, case vide). Avant, le mot « vide » aurait été écrit dans la case.
            if vide:
                verdict = "ignoré"
            else:
                verdict = "corrigé"
                # Claude (IA), 25/12/2026 : case vide au format des cartes ([] pour les chiffres)
                c[champ] = case_vide(champ, ancienne)
                c.get("sources", {}).pop(champ, None)
                notes.setdefault(cid, []).append(f"{champ} {ancienne} retiré ({d.get('note', '')})")
        elif champ == "cylindree":
            # Claude (IA), 26/12/2026 : les cartes n'ont pas de case « cylindrée » (elle est dans
            # le texte du moteur). On ne crée pas de case en double : la correction est signalée
            # dans le doute, et le texte du moteur se corrige à la main (choix d'Isaac).
            verdict = "corrigé"
            notes.setdefault(cid, []).append(f"cylindrée à corriger dans le texte du moteur : {v} L ({d.get('note', '')})")
        else:
            verdict = "corrigé"
            nouvelle = valeur_propre(champ, v)
            c[champ] = nouvelle
            if d.get("url"):
                c.setdefault("sources", {})[champ] = d["url"]
            # Claude (IA), 25/12/2026 : la deuxième source qui confirme la valeur est notée
            # à côté de la première, sous « <champ>.recoupement » (demande d'Isaac).
            if d.get("url2"):
                c.setdefault("sources", {})[f"{champ}.recoupement"] = d["url2"]
            avant = "case vide" if vide else f"{ancienne}"
            notes.setdefault(cid, []).append(f"{champ} : {avant} → {nouvelle} ({d.get('note', '')})")
        compte[verdict] += 1
        journal.setdefault(cid, {})[champ] = {"verdict": verdict, "ancienne_valeur": ancienne,
                                              "nouvelle_valeur": c.get(champ), "url": d.get("url", ""),
                                              "url2": d.get("url2", ""),
                                              "note": d.get("note", ""), "automatique": d["auto"],
                                              "decision": v}
    for cid, lignes in notes.items():
        c = par_id[cid]
        c["doute"] = ((c.get("doute") or "") + f" Recoupement du {DATE} (Claude, IA) : " + " ; ".join(lignes) + ".").strip()

    (RACINE / "data/cartes.json").write_text(json.dumps(cartes, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    chemin_journal.write_text(
        json.dumps(journal, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(compte, ensure_ascii=False), "cartes absentes :", sorted(set(absentes)))


def connues():
    """Claude (IA), 26/12/2026 : reporte la recherche des cases vides des cartes connues.

    Une valeur trouvée remplit la case seulement si elle est vide (règle d'Isaac :
    un robot ne remplace jamais une valeur existante). Ses deux sources sont notées
    (« <champ> » et « <champ>.recoupement ») et le remplissage est expliqué dans le
    doute. Une case « vide » (recherche faite, rien de sûr) reste vide : la recherche
    est seulement notée dans le journal, pour ne pas la refaire.
    """
    DATE = "26/12/2026"
    cartes = json.loads((RACINE / "data/cartes.json").read_text(encoding="utf-8"))
    par_id = {c["id"]: c for c in cartes}
    resultats = json.loads((RACINE / "data/verification/remplir-connues.json").read_text(encoding="utf-8"))
    chemin_journal = RACINE / "data/confirmations/manuel-connues.json"
    journal = json.loads(chemin_journal.read_text(encoding="utf-8")) if chemin_journal.exists() else {}
    compte, absentes, notes = {"rempli": 0, "cherché sans résultat": 0, "déjà plein": 0, "déjà reporté": 0}, [], {}
    for cid, champs in sorted(resultats.items()):
        c = par_id.get(cid)
        if c is None:
            absentes.append(cid)
            continue
        for champ, d in sorted(champs.items()):
            v = d["v"]
            if journal.get(cid, {}).get(champ, {}).get("decision") == v:
                compte["déjà reporté"] += 1
                continue
            ancienne = c.get(champ)
            vide = ancienne in (None, "", [])
            if v == "vide":
                verdict = "cherché sans résultat"
            elif not vide:
                verdict = "déjà plein"
            else:
                verdict = "rempli"
                c[champ] = valeur_propre(champ, v)
                if d.get("url"):
                    c.setdefault("sources", {})[champ] = d["url"]
                if d.get("url2"):
                    c.setdefault("sources", {})[f"{champ}.recoupement"] = d["url2"]
                notes.setdefault(cid, []).append(f"{champ} : case vide → {c[champ]} ({d.get('note', '')})")
            compte[verdict] += 1
            journal.setdefault(cid, {})[champ] = {"verdict": verdict, "ancienne_valeur": ancienne,
                                                  "nouvelle_valeur": c.get(champ), "url": d.get("url", ""),
                                                  "url2": d.get("url2", ""), "note": d.get("note", ""),
                                                  "automatique": False, "decision": v}
    for cid, lignes in notes.items():
        c = par_id[cid]
        c["doute"] = ((c.get("doute") or "") + f" Cases vides remplies le {DATE} (Claude, IA) : "
                      + " ; ".join(lignes) + ".").strip()
    (RACINE / "data/cartes.json").write_text(json.dumps(cartes, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    chemin_journal.write_text(json.dumps(journal, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(compte, ensure_ascii=False), "cartes absentes :", sorted(set(absentes)))


if __name__ == "__main__":
    serie = sys.argv[1] if len(sys.argv) > 1 else "catalogue"
    connues() if serie == "connues" else main(serie)
