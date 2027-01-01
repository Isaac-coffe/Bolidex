#!/usr/bin/env python3
"""Contrôle de finition (Claude, IA, 31/12/2026, demande d'Isaac : « que la création des nouvelles séries arrive à un
niveau de détail qui égale ce que tu fais avec tes finitions »).

À lancer après controle.py et avant la pull request d'un pays. controle.py cherche ce qui est FAUX ; ce script cherche
ce qui n'est PAS FINI : classement deviné, moteur mal écrit, histoire trop courte, double emploi, carte sans photo ni
proposition. Il ne modifie rien. Le niveau attendu est décrit dans le document « Bolidex – protocole et outils ».

Usage : python3 scripts/finition.py <liste>[,<liste>…] [--resume]
"""
import collections
import json
import re
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
HISTO_MIN = 200          # en dessous, l'histoire est presque toujours une simple phrase de définition
TECHNIQUE = ("moteur", "position", "trans", "boite")
CHIFFRES = ("puissance", "couple", "vmax", "acc", "poids", "prod")
# Forme commune d'un moteur : « V8 4,2 L », « 4 cylindres en ligne 1,3 à 2,0 L », « 4 moteurs électriques »…
MOTEUR = re.compile(r"^(V\d+|W\d+|Birotor|Mono\w+|Bicyl\w+|Moteur électrique|Électrique|Turbine|Pile à|\d( ou \d+|, \d+ ou \d+| à \d+)? ?(cyl|moteurs?|V\d)|\d+ cylindres|\d,\d+ L)")
ETRANGER = re.compile(r"\b(inline|straight|petrol|gasoline|with|and|cc|speed|DOHC|SOHC|OHV|en línea|gasolina|cilindri|Reihen|"
                      r"Essence :|Diesel :|cm ?3|cm³)|\d\.\d| ; |\||\{", re.I)


def vide(c, k):
    return c.get(k) in (None, "", [], {})


# Isaac, 31/12/2026 : un nombre d'exemplaires écrit dans le texte ne doit pas manquer sur la jauge Production.
_NB = (r"(?:\d[\d \u202f\u00a0]*(?:,\d+)?|(?:une?|deux|trois|quatre|cinq|six|sept|huit|neuf|dix|onze|douze|treize|quatorze|quinze|seize|"
       r"vingt|trente|quarante|cinquante|soixante)(?:-\w+)*)")
PROD_TEXTE = re.compile(rf"\b{_NB}\s+(?:millions? d['’])?(?:seuls? )?(?:exemplaires?|unités)\b|exemplaire unique|modèle unique|"
                        rf"(?:construite?s?|produite?s?|fabriquée?s?)\s+à\s+(?:seulement |environ |près de |plus de )*{_NB}\b|"
                        rf"\b{_NB}\b[^.,;]{{0,30}}\b(?:ont été|sont|est|a été) (?:construit|produit|fabriqu)", re.I)


def production_oubliee(c):
    """Nombre d'exemplaires cité dans l'historique ou l'anecdote, alors que la jauge est vide (sauf explication écrite)."""
    if c.get("prod") or c.get("prodTxt") or "Production :" in (c.get("doute") or ""):
        return None
    nom = str(c.get("nom") or "")
    for m in PROD_TEXTE.finditer((c.get("histo") or "") + " " + (c.get("info") or "")):
        t = m.group(0).strip()
        # « la 1100 a été produite » parle du modèle, « un exemplaire est exposé » d'une seule voiture
        if not re.match(r"un exemplaire\b(?! unique)|une? .*(?:a été|est)", t, re.I) and re.match(r"\S+", t).group(0) not in nom.split():
            return t
    return None


# Isaac, 01/01/2027 : presque aucune carte sans puissance ni production, et jamais un texte qui contredit les jauges.
_N = r"(\d{1,3}(?:[ \u202f\u00a0]\d{3})+|\d+(?:,\d+)?)"
CH_TEXTE = re.compile(_N + r"(?:\s*(?:à|et|ou|puis)\s*" + _N + r")?\s*(?:ch\b|chevaux)")
UNITES = {"vmax": ("vitesse", re.compile(r"(?<!0 à )(?<!\d)" + _N + r"\s*km/h")), "poids": ("poids", re.compile(r"pes\w+ (?:environ |seulement |près de )?" + _N + r"\s*kg"))}


def nombre(t):
    return float(re.sub(r"\s", "", t).replace(",", "."))


def incoherences(c):
    """Chiffre écrit dans le texte alors que la jauge est vide, ou puissance du texte au-dessus de la jauge."""
    texte, m = (c.get("histo") or "") + " " + (c.get("info") or ""), []
    jauge = c.get("puissance") or []
    for t in CH_TEXTE.finditer(texte):
        hauts = [nombre(x) for x in t.groups() if x]
        if not jauge:
            m.append(f"puissance vide, mais écrite dans le texte : « {t.group(0)} »")
            break
        if max(hauts) > max(jauge) * 1.03 and "Puissance :" not in (c.get("doute") or ""):
            m.append(f"puissance du texte au-dessus de la jauge : « {t.group(0)} » contre {max(jauge)}")
            break
    for k, (nom, motif) in UNITES.items():
        t = motif.search(texte)
        if t and not c.get(k):
            m.append(f"{nom} vide, mais chiffre dans le texte : « {t.group(0)} »")
    return m


NOMBRE_NU = re.compile(r"(?:(?:Elle|Il|La voiture|Ce concept\b[^,]*) (?:a été|est|n'est|n'a été) (?:construit|produit|fabriqu)\w* (?:qu')?à .*\d|"
                       r"(?:Environ |Près de |Plus de |Avec )?(?:Seule?s? )?(?:une vingtaine|deux|trois|quatre|cinq|six|sept|huit|neuf|dix|\d[\d\s\u202f\u00a0]*)\b"
                       r".*(?:été|sont) (?:construit|produit|fabriqu))", re.I)
CONTEXTE = re.compile(r"clin d'œil|plus vendu|plus rare|comme son nom|minimum|homolog|record|musée|offert|vendue?s? [\d,]+ million|après|dont|carrossier", re.I)


ANNEE = r"(1[789]\d\d|20\d\d)"
DATE_VERBE = re.compile(r"lanc|présent|dévoil|apparu|arriv|sorti|produi|fabriqu|constru|commercialis|vendu|révél|succèd|remplac|naî|né\b|née\b|montr|conçu|créé|homologu|propos|élu", re.I)


def ecart_dates(c):
    """Dates du texte différentes de celles de la carte (Isaac, 01/01/2027 : Lybra, Delta). Une explication
    « Dates : … » dans le doute rend la carte acceptable. Ajouté par Claude (IA)."""
    if "Dates :" in (c.get("doute") or ""):
        return []
    h, m = re.sub(r"années " + ANNEE, "", c.get("histo") or ""), []
    debut, fin = str(c.get("debut") or ""), str(c.get("fin") or "")
    vues = re.findall(rf"(?<![/\d-]){ANNEE}\b", h)
    if not debut.isdigit() or not vues:
        return []
    plage = re.search(rf"\bde {ANNEE} à (?:\w+ )?{ANNEE}", h)
    if debut not in vues:
        proches = [a for a in vues if abs(int(a) - int(debut)) <= 4]
        phrases = [p for p in re.split(r"(?<=[.!?]) ", h) if re.search(ANNEE, p)]
        if proches and (plage or any(DATE_VERBE.search(p) for p in phrases[:2])):
            m.append(f"date de début : {debut} sur la carte, {proches[0]} dans le texte")
    fins = re.findall(rf"jusqu'(?:en|à)(?: \w+){{0,2}} {ANNEE}", h + " " + (c.get("info") or "")) + ([plage.group(2)] if plage else [])
    if fin.isdigit() and fin not in vues + fins and any(abs(int(a) - int(fin)) <= 4 for a in fins):
        m.append(f"date de fin : {fin} sur la carte, {max(fins)} dans le texte")
    return m


def manques(c, candidats):
    """Ce qui empêche la carte d'être « finie »."""
    m = []
    for k, nom in (("cat", "catégorie"), ("carro", "carrosserie"), ("energie", "énergie")):
        if vide(c, k):
            m.append(f"{nom} vide")
    if re.search(r"silhouette devinées|sûrement fausse|» à revoir", c.get("doute") or ""):
        m.append("classement deviné, jamais relu")
    if "Plaque : coup d'œil" in (c.get("doute") or ""):
        m.append("plaque d'immatriculation à regarder")
    if "Cadrage : coup d'œil" in (c.get("doute") or ""):
        m.append("cadrage de la photo à regarder")
    mot = c.get("moteur") or ""
    if mot and (ETRANGER.search(mot) or not MOTEUR.match(mot) or len(mot) > 90):
        m.append(f"moteur à réécrire : « {mot[:50]} »")
    # Chaque case a son rôle (Isaac, 31/12/2026) : le moteur décrit les moteurs, l'énergie dit essence, diesel, hybride…
    if re.search(r"\b(essence|diesel|hybride|gazole)\b", mot, re.I):
        m.append(f"énergie écrite dans la case moteur : « {mot[:50]} »")
    toutes = (c.get("energies") or c.get("energie") or "").lower()
    if ("hybride" in toutes or "électrique" in toutes) and mot and not re.search(r"électrique|hydrogène", mot) \
            and "Hybride léger :" not in (c.get("doute") or ""):
        m.append("hybride ou électrique, mais aucun moteur électrique dans la case moteur")
    if " ou " in (c.get("energie") or ""):
        m.append("plusieurs énergies dans « energie » : les lister dans « energies »")
    doute = c.get("doute") or ""
    if not c.get("puissance") and "Puissance :" not in doute:
        m.append("puissance vide : la chercher vraiment, ou écrire « Puissance : … » dans le doute")
    if not c.get("prod") and not c.get("prodTxt") and "Production :" not in doute:
        m.append("production vide : la chercher vraiment, ou écrire « Production : … » dans le doute")
    m += incoherences(c) + ecart_dates(c)
    # Un nombre d'exemplaires n'a sa place dans l'anecdote que s'il raconte quelque chose (« la plus vendue de son époque »).
    for ph in re.split(r"(?<=[.!?])\s", (c.get("info") or "").strip()):
        if len(ph) < 95 and NOMBRE_NU.match(ph) and not CONTEXTE.search(ph):
            m.append(f"anecdote : nombre d'exemplaires sans contexte, déjà dans la case production : « {ph[:60]} »")
    if production_oubliee(c):
        m.append(f"production vide, mais écrite dans le texte : « {production_oubliee(c)} »")
    h = c.get("histo") or ""
    if h and len(h) < HISTO_MIN:
        m.append(f"histoire trop courte ({len(h)} caractères)")
    # « Rien sans source » passe avant tout : une carte bien remplie mais mal sourcée n'est pas finie (Isaac, 31/12/2026).
    sans = [k for k in TECHNIQUE + CHIFFRES + ("histo", "info") if not vide(c, k) and vide(c.get("sources") or {}, k)]
    if sans:
        m.append("valeur sans source : " + ", ".join(sans))
    if vide(c, "image") and not candidats.get(c["id"]):
        m.append("ni photo ni proposition")
    return m


def main():
    listes = sys.argv[1].split(",") if len(sys.argv) > 1 else []
    if not listes:
        raise SystemExit(__doc__)
    cartes = json.loads((RACINE / "data/cartes.json").read_text(encoding="utf-8"))
    par_fiche = collections.defaultdict(list)
    for c in cartes:
        if c.get("wikidata"):
            par_fiche[c["wikidata"]].append(c)
    total = 0
    for liste in listes:
        f = RACINE / f"data/candidats/{liste}.json"
        candidats = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
        serie = [c for c in cartes if c.get("liste") == liste]
        compte, lignes, doubles = collections.Counter(), [], []
        for c in serie:
            m = manques(c, candidats)
            jumelles = [x["id"] for x in par_fiche.get(c.get("wikidata"), []) if x["id"] != c["id"]]
            if jumelles:
                doubles.append(f"- {c['id']} et {', '.join(jumelles)}")
            if m:
                lignes.append(f"- {c['id']} ({c['nom']}) : " + " ; ".join(m))
                compte.update(re.split(r" :| \(", x)[0] for x in m)
        # Logos (Isaac, 31/12/2026) : une marque sans logo doit au moins avoir été cherchée (scripts/logos.py).
        from logos import sans_logo
        for marque, k in sans_logo(cartes, [liste]).items():
            lignes.append(f"- marque {marque} ({k} cartes) : pas de logo, lancer le robot « Logos des marques »")
            compte["marque sans logo, jamais cherchée"] += 1
        n = len(serie) or 1
        tech = sum(not vide(c, k) for c in serie for k in TECHNIQUE) * 100 // (n * len(TECHNIQUE))
        chif = sum(not vide(c, k) for c in serie for k in CHIFFRES) * 100 // (n * len(CHIFFRES))
        rien = sum(all(vide(c, k) for k in CHIFFRES) for c in serie)
        print(f"\n## {liste} : {len(serie)} cartes, {len(lignes)} point(s) à finir")
        print(f"Cases techniques remplies : {tech} % ; chiffres remplis : {chif} % ; sans aucun chiffre : {rien} ; "
              f"sans photo posée : {sum(vide(c, 'image') for c in serie)} ; sans anecdote : {sum(vide(c, 'info') for c in serie)}")
        for k, v in compte.most_common():
            print(f"  {v:4} × {k}")
        if "--resume" not in sys.argv:
            print("\n".join(lignes))
            if doubles:
                print("À regarder, même fiche Wikidata (double emploi, ou deux cartes voulues) :\n" + "\n".join(doubles))
        total += len(lignes)
    print(f"\nÀ finir : {total}")


if __name__ == "__main__":
    main()
