"""Range les nouvelles cartes des listes « -maj » dans leur série (Claude, IA, 29/12/2026, demande d'Isaac).

Exemple : peugeot-maj va dans peugeot, france-maj dans france.
  - data/cartes.json : « liste » passe de « peugeot-maj » à « peugeot ». Le champ « maj_inventaire » reste :
    c'est lui qui dit qu'une carte vient de la mise à jour par inventaire (vérification à la main « maj »).
  - data/sources/<liste>-maj.csv : les lignes sont ajoutées à data/sources/<liste>.csv.
  - data/candidats, categories, confirmations, textes, officielles : les fiches des cartes sont réunies
    dans le fichier de la série. Aucune fiche n'est remplacée : si une carte était dans les deux, celle
    de la série est gardée et le script le signale.
  - les fichiers « -maj » vides sont supprimés.
Ne touche pas à data/verification ni à data/confirmations/manuel-maj.json (vérification à la main « maj »).
On peut le relancer après une prochaine mise à jour par inventaire.

Usage : python3 scripts/fusionner_maj.py
"""
import csv
import json
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
DOSSIERS = ("candidats", "categories", "confirmations", "textes")


def lire(chemin):
    return json.loads(chemin.read_text(encoding="utf-8"))


def ecrire(chemin, donnees, modele=None):
    """Écrit dans la même mise en forme que le fichier d'origine (retrait, fin de ligne) : petits écarts."""
    texte = (modele or chemin).read_text(encoding="utf-8") if (modele or chemin).exists() else ""
    lignes = texte.splitlines()
    retrait = len(lignes[1]) - len(lignes[1].lstrip(" ")) if len(lignes) > 1 else 2
    fin = "\n" if texte.endswith("\n") or not texte else ""
    chemin.write_text(json.dumps(donnees, ensure_ascii=False, indent=retrait or None) + fin, encoding="utf-8")


def reunir(dans, de, quoi, alertes):
    for cle, val in de.items():
        if cle in dans:
            alertes.append(f"{quoi} : {cle} déjà présent dans la série, fiche « -maj » ignorée")
        else:
            dans[cle] = val


def main():
    alertes = []
    chemin = RACINE / "data/cartes.json"
    cartes = lire(chemin)
    listes = sorted({c["liste"] for c in cartes if str(c.get("liste", "")).endswith("-maj")})
    for c in cartes:
        if str(c.get("liste", "")).endswith("-maj"):
            c["liste"] = c["liste"][:-4]
    ecrire(chemin, cartes)

    for maj in sorted({p.stem for p in (RACINE / "data/sources").glob("*-maj.csv")} | set(listes)):
        serie = maj[:-4]
        # Sources des robots
        src, dst = RACINE / f"data/sources/{maj}.csv", RACINE / f"data/sources/{serie}.csv"
        if src.exists():
            with src.open(encoding="utf-8", newline="") as f:
                lignes = list(csv.DictReader(f))
            if dst.exists():
                with dst.open(encoding="utf-8", newline="") as f:
                    lecteur = csv.DictReader(f)
                    entete, anciennes = lecteur.fieldnames, list(lecteur)
            else:
                entete, anciennes = list(lignes[0].keys()) if lignes else [], []
            ids = {l["id"] for l in anciennes}
            for l in lignes:
                if l["id"] in ids:
                    alertes.append(f"sources/{serie}.csv : {l['id']} déjà présent, ligne « -maj » ignorée")
                else:
                    anciennes.append(l)
            # Même fin de ligne que le fichier de la série (certains sont en \r\n, d'autres en \n).
            modele = dst if dst.exists() else src
            fin = "\r\n" if b"\r\n" in modele.read_bytes()[:500] else "\n"
            with dst.open("w", encoding="utf-8", newline="") as f:
                w = csv.DictWriter(f, fieldnames=entete, extrasaction="ignore", lineterminator=fin)
                w.writeheader()
                w.writerows(anciennes)
            src.unlink()
        # Fichiers rangés par carte
        for dossier in DOSSIERS:
            src, dst = RACINE / f"data/{dossier}/{maj}.json", RACINE / f"data/{dossier}/{serie}.json"
            if src.exists():
                dans = lire(dst) if dst.exists() else {}
                reunir(dans, lire(src), f"{dossier}/{serie}.json", alertes)
                ecrire(dst, dans, dst if dst.exists() else src)
                src.unlink()
        src, dst = RACINE / f"data/officielles/{maj}.json", RACINE / f"data/officielles/{serie}.json"
        if src.exists():
            de = lire(src)
            dans = lire(dst) if dst.exists() else {"bases": de.get("bases", {}), "cartes": {}}
            reunir(dans.setdefault("cartes", {}), de.get("cartes", {}), f"officielles/{serie}.json", alertes)
            ecrire(dst, dans, dst if dst.exists() else src)
            src.unlink()
        print(f"{maj} → {serie}")
    for a in alertes:
        print("ATTENTION :", a)


if __name__ == "__main__":
    main()
