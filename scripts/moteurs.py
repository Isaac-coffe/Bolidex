#!/usr/bin/env python3
"""Moteurs écrits partout de la même façon (Claude, IA, 31/12/2026, demande d'Isaac : des séries « finies » dès leur création).

Le robot Données recopie les fiches Wikipédia telles quelles (« 1.6 L DOHC I4 », « 4 en línea de 1.1 a 1.5 L »).
Ce script les réécrit en « 4 cylindres en ligne 1,1 à 1,5 L ». Il change la forme, jamais la valeur, et laisse de côté
ce qu'il ne comprend pas : Claude l'écrit alors à la main. Ne touche ni aux cartes publiées ni aux photos validées.

Usage : python3 scripts/moteurs.py <liste>[,<liste>…] [--appliquer]
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from finition import ETRANGER, MOTEUR  # noqa: E402

CARTES = Path(__file__).resolve().parent.parent / "data" / "cartes.json"


def cyl(t):
    out=set()
    t=t.replace('&nbsp;',' ').replace('\u202f',' ').replace('\xa0',' ')
    for m in re.finditer(r'(?<![\d.,])(\d{1,2})[ .,]?(\d{3})(?:[.,]\d+)?\s*\|?\s*(?:cc|cm|cm3|cm³)\b',t): out.add(int(m.group(1)+m.group(2))/1000)
    for m in re.finditer(r'(?<![\d.,])(\d{3})\s*\|?\s*(?:cc|cm3|cm³|cm)\b',t): out.add(int(m.group(1))/1000)
    for m in re.finditer(r'(?<![\d.,])(\d{1,2}[.,]\d{1,2})\s*\|?\s*(?:l\b|litre|liter|L\b|litri)',t): out.add(float(m.group(1).replace(',','.')))
    return {x for x in out if .2<=x<=22}
def conf(t):
    r=set(); u=t.lower()
    for m in re.finditer(r'\b[vV][- ]?(2|4|5|6|8|10|12|16)\b',t): r.add('V'+m.group(1))
    if re.search(r'\bflat[- ]?(\d+)|boxer|à plat|contrapposti',u):
        m=re.search(r'flat[- ]?(\d+)|(\d+) cylindres (?:opposés|à plat)|boxer[- ](\d+)',u); 
        if not m: return None
        r.add(f"{[x for x in m.groups() if x][0]} cylindres à plat")
    for m in re.finditer(r'(?:straight|inline|in-line)[- ]?(\d|three|four|five|six|eight|twin)|\bi(\d)\b|\bl(\d)\b|(\d) cyl[a-zé.]* en l[ií][gn]\w*|(\d) cilindri in linea|(\d) cilindros en l[ií]nea|reihen(\w+)zyl',u):
        x=[z for z in m.groups() if z][0]; n={'three':3,'four':4,'five':5,'six':6,'eight':8,'twin':2,'vier':4,'sechs':6,'acht':8,'drei':3,'fünf':5}.get(x,x)
        r.add(f'{n} cylindres en ligne')
    if not r:  # disposition non précisée par la source : on ne l'invente pas
        r = {f"{n} cylindres" for n in re.findall(r"(\d+) cylindres", u)}
    return r
fmt=lambda x: f'{x:.1f}'.replace('.',',') if x>=1 else f'{x:.2f}'.rstrip('0').replace('.',',')
def moteur(t):
    c=conf(t)
    if not c: return None
    k=cyl(t)
    if len(c)==1: h=c.pop()
    elif all('en ligne' in x for x in c):
        ns=sorted(int(x.split()[0]) for x in c); h=(f'{ns[0]} ou {ns[1]}' if len(ns)==2 else f'{ns[0]} à {ns[-1]}')+' cylindres en ligne'
    elif len(c)==2:
        h=' ou '.join(sorted(c,key=lambda x:int(re.search(r'\d+',x).group())))
    else: return None
    if not k: return h
    a,b=fmt(min(k)),fmt(max(k))
    return f'{h} {a} L' if a==b else f'{h} {a} à {b} L'


def prepare(t):
    """Ramène les écritures anglaises, espagnoles et françaises à des mots que moteur() connaît."""
    t = re.sub(r"(?i)quatre", " 4", t)
    t = re.sub(r"(?i)(?:trois|six) cylindres en ligne", "6 cylindres en ligne", t) if re.search(r"(?i)\bsix cylindres", t) else t
    t = re.sub(r"(\d)[- ](?:cyl(?:\.|indres?|inders?|indros?|indri)?)(?=\W|$)", r"\1 cylindres ", t, flags=re.I)
    t = re.sub(r" {2,}", " ", t)
    t = re.sub(r"cm 3", "cm3", t)
    t = re.sub(r"(\d)[.,](\d{3}) ?(cc|cm)", r"\1\2 \3", t)
    t = t.replace("V-8", "V8").replace("straight four", "straight-4").replace("inline-four", "inline 4").replace("Inline-8", "inline 8")
    t = re.sub(r"\bL([3-6])\b", r"I\1", t)
    t = re.sub(r"(\d) en l[ií]nea", r"\1 cylindres en ligne", t)
    return re.sub(r"(\d\.\d)(?:–| a | à | - )(\d\.\d) L", r"\1 L \2 L", t)


def sur(t):
    """Vrai si chaque cylindrée citée a son moteur : sinon « 2,0 L 4 cylindres et V6 3,0 L » deviendrait un V6 2,0 à 3,0 L."""
    morceaux = [m for m in re.split(r"[;|*\n]", t) if m.strip()]
    if re.search(r"\d\.\d(?! ?(?:L\b|l\b|-?lit))(?!\d*\s*(?:cc|cm|L\b))", t):
        return False  # une cylindrée sans unité serait perdue
    return all(conf(m) for m in morceaux if cyl(m)) and len(conf(t) or ()) == 1


def main():
    listes = sys.argv[1].split(",") if len(sys.argv) > 1 else []
    if not listes:
        raise SystemExit(__doc__)
    cartes = json.loads(CARTES.read_text(encoding="utf-8"))
    faits = main_requis = 0
    for c in cartes:
        t = c.get("moteur") or ""
        if c.get("liste") not in listes or not t or c.get("validee") or c.get("photo_validee"):
            continue
        if MOTEUR.match(t) and not ETRANGER.search(t) and len(t) <= 70:
            continue
        # Plusieurs moteurs, ou essence et diesel : la fourchette doit être écrite à la main.
        p = prepare(t)
        n = moteur(p) if not re.search(r"(?i)diesel|électri|hybri|electri", t) and sur(p) else None
        n = "Monocylindre" + n[len("1 cylindres"):].replace(" en ligne", "") if n and n.startswith("1 cylindres") else n
        if n and MOTEUR.match(n):
            print(f"{c['id']} : « {t[:70]} » → « {n} »")
            c["moteur"] = n
            faits += 1
        else:
            print(f"À LA MAIN {c['id']} : « {t[:110]} »")
            main_requis += 1
    print(f"{faits} moteur(s) réécrit(s), {main_requis} à écrire à la main")
    if "--appliquer" in sys.argv and faits:
        CARTES.write_text(json.dumps(cartes, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
