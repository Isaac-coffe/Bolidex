"""Moteurs du lot Europe que moteurs.py laisse de côté (Claude, IA, 02/01/2027) : listes essence et diesel, W12, électriques.

Même principe : la forme change, jamais la valeur. Ce qui n'est pas dit par la source n'est pas ajouté.
Usage : python3 scripts/moteurs_europe.py [--appliquer]
"""
import json
import re
import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

from finition import ETRANGER, MOTEUR

CARTES = Path(__file__).resolve().parent.parent / "data" / "cartes.json"
MOTS = {"single": 1, "mono": 1, "un": 1, "twin": 2, "two": 2, "deux": 2, "bi": 2, "zwei": 2, "three": 3, "trois": 3, "drei": 3, "four": 4, "quatre": 4, "vier": 4,
        "five": 5, "cinq": 5, "fünf": 5, "six": 6, "sechs": 6, "eight": 8, "huit": 8, "acht": 8, "twelve": 12, "douze": 12, "zwölf": 12}
NB = r"(\d{1,2}|" + "|".join(MOTS) + ")"


def nb(x):
    return int(x) if x.isdigit() else MOTS[x]


LG = "(2|3|4|5|6|8|" + "|".join(MOTS) + ")"
PAS = r"(?![.,]?\d|[a-z]|[- ]?(?:stroke|tiempos|temps|takt|cam\b|soupapes|valve|ch\b|hp\b|ps\b))"


def configs(t):
    """Toutes les dispositions citées, morceau par morceau (« V6 3.0 ; 4-cyl. 2.0 »)."""
    r = set()
    for m in re.split(r" ; |\n|/(?=V\d)", t):
        r |= config(m)
    return {x for x in r if not (isinstance(x, tuple) and x[1] == "" and any(isinstance(y, tuple) and y[0] == x[0] and y[1] for y in r))}


def config(t):
    u, r = t.lower().replace("\xa0", " ").replace("‑", "-"), set()
    u = re.sub(r"vr[- ]?6", "v6", u).replace("wr16", "w16").replace("v-twin", "v2").replace("bicylindre", "2 cylindres").replace("bicilíndrico", "2 cilindros")
    u = re.sub(rf"(?<![a-z0-9]){NB}[- ]?(?:stroke|tiempos|temps|takt|tps|turbo|scroll|cam)\w*", " ", u)
    for m in re.finditer(r"(?<![a-z0-9])(v|w)[- ]?(2|4|5|6|8|10|12|16|18)(?!\d|[.,]\d)", u):
        r.add(m[1].upper() + m[2])
    for m in re.finditer(rf"(?<![a-z0-9])(?:flat|boxer|h|f)[- ]?(2|4|6|8|12|twin|two|four|six|eight|deux){PAS}|{LG}[- ]?c[yi]l\w*\.?(?: \w+)? (?:à plat|opposés|boxer|contrapuestos)|plano de {LG}", u):
        x = next(x for x in m.groups() if x)
        r.add((nb({"seis": "6"}.get(x, x)), "à plat"))
    for m in re.finditer(rf"(?<![a-z0-9])(?:straight|inline|in-line|i|l|r)[- ]?(2|3|4|5|6|8|twin|three|four|five|six|eight){PAS}|(?<![\d.,]){LG}[- ]?c[yi]l\w*\.?,? ?(?:en l[ií][gn]\w*|in[- ]?line|in linea)|(?<![\d.,]){LG} en l[ií][gn]\w*", u):
        r.add((nb(next(x for x in m.groups() if x)), "en ligne"))
    if re.search(r"single[- ]?cyl|, single$|single$|monoc[yi]l|einzyl|1[- ]cyl", u) and not r:
        r.add((1, "en ligne"))
    if not r:
        for m in re.finditer(rf"(?<![\d.,]){LG}[- ]?(?:cyl|zyl|cil)", u):
            r.add((nb(m[1]), ""))
    if re.search(r"wankel|rotati|rotary|kreiskolben", u):
        r.add("Rotatif")
    return r


def cylindrees(t):
    t, r = t.replace("\xa0", " ").replace("\u202f", " "), set()
    t = re.sub(r"(\d)[.,](\d{3})(?= ?(?:cc|cm|c\.c))", r"\1\2", t)
    for m in re.finditer(r"(?<![\d.,A-Za-z])(\d{1,2} ?\d{3}|\d{2,3})(?:[.,]\d+)? ?(?:cc|cm|c\.c)", t):
        r.add(int(m[1].replace(" ", "")) / 1000)
    if not r:
        for m in re.finditer(r"(?<![\d.,])(\d{1,2}[.,]\d{1,2})(?!\d|[.,]\d| ?(?:kg|s\b|m\b|ch|hp|ps|kw|cu|in\b|bar|°))", t, re.I):
            r.add(float(m[1].replace(",", ".")))
        for m in re.finditer(r"(?<![\d.,])(\d{1,2})[- ]?(?:L\b|litres?|liters?)", t):
            r.add(float(m[1]))
    return {x for x in r if .04 <= x <= 48}


def litres(x):
    return str(Decimal(str(x)).quantize(Decimal("0.1" if x >= 1 else "0.01"), ROUND_HALF_UP)).replace(".", ",")


def electrique(t):
    return bool(re.search(r"[ée]le[ck]tri|synchrone?|síncrono|aimants? permanents?|permanent magnet|\bmotors?\b.*kw|\bkers\b|hybrid", t, re.I))


def ecrire(t, carte):
    en = (carte.get("energies") or carte.get("energie") or "").lower()
    if en == "électrique" and not configs(t) and not cylindrees(t):
        n = re.search(r"(?<![\d.,])([1-4])(?: ou (\d))? ?[×x]? ?(?:moteurs|electric motors|motors|eléctricos|électromoteurs|AC syn|\d+ kW electric)|(dual|two|deux|tri|quad|four)[- ](?:motor|moteurs|electric)", t, re.I)
        if n and n[1]:
            return "Moteur électrique" if n[1] == "1" and not n[2] else f"{n[1]}{' ou ' + n[2] if n[2] else ''} moteurs électriques"
        if n:
            return {"dual": "2", "two": "2", "deux": "2", "tri": "3", "quad": "4", "four": "4"}[n[3].lower()] + " moteurs électriques"
        return "Moteur électrique"
    c, k = configs(t), cylindrees(t)
    # Une cylindrée citée sans sa disposition, à côté d'une autre qui l'a : ne garder que les cylindrées, jamais un seul des moteurs.
    bouts = [(config(m), cylindrees(m)) for m in re.split(r" ; | - |\*", t)]
    if any(a for a, _ in bouts) and any(x and not a for a, x in bouts) and (len(k) > 1 or not k) and sum(bool(x) for _, x in bouts) > 1:
        if not all(a for a, x in bouts if not x and a) or any(a and x for a, x in bouts):
            c = set()
    if "Rotatif" in c:
        return None
    if not c and not k:
        return None
    lignes = sorted(x[0] for x in c if isinstance(x, tuple) and x[1] == "en ligne")
    plats = sorted(x[0] for x in c if isinstance(x, tuple) and x[1] == "à plat")
    nus = sorted(x[0] for x in c if isinstance(x, tuple) and not x[1])
    v = sorted((x for x in c if isinstance(x, str)), key=lambda x: (x[0], int(x[1:])))
    parts = []
    for l, suite in ((nus, ""), (lignes, " en ligne"), (plats, " à plat")):
        if l == [1]:
            parts.append("Monocylindre")
        elif l:
            parts.append((" ou ".join(map(str, l)) if len(l) < 3 else f"{', '.join(map(str, l[:-1]))} ou {l[-1]}") + " cylindres" + suite)
    parts += v
    tete = parts[0] if len(parts) == 1 else ", ".join(parts[:-1]) + " ou " + parts[-1] if parts else ""
    vol = ""
    if k:
        a, b = litres(min(k)), litres(max(k))
        vol = f"{a} L" if a == b else (f"{a} à {b} L" if tete else f"{a} L à {b} L")
    res = f"{tete} {vol}".strip()
    if "hybride" in en:
        res += " et moteur électrique" if en == "hybride" else ", seul ou avec un moteur électrique"
    return res


def main():
    try:
        from moteurs_europe_main import A_LA_MAIN
    except ImportError:
        A_LA_MAIN = {}
    cartes = json.loads(CARTES.read_text(encoding="utf-8"))
    faits, reste, coupes = 0, 0, 0
    for c in cartes:
        t = c.get("moteur") or ""
        if c.get("maj_inventaire") != "30/12/2026" or not t:
            continue
        if len(t) >= 86:  # texte coupé à 90 caractères par le robot : on attend le texte entier (robot Dossiers)
            coupes += 1
            continue
        en = (c.get("energies") or c.get("energie") or "").lower()
        bon = MOTEUR.match(t) and not ETRANGER.search(t) and len(t) <= 90 and not re.search(r"essence|diesel|hybride", t, re.I)
        if c["id"] in A_LA_MAIN:
            n = A_LA_MAIN[c["id"]]
        elif bon and ("hybride" not in en and "électrique" not in en or "électrique" in t):
            continue
        else:
            n = ecrire(t, c)
        if n is not None and (n == "" or MOTEUR.match(n) and not ETRANGER.search(n) and len(n) <= 90):
            print(f"{c['id']} : « {t[:120]} » → « {n} »")
            c["moteur"], faits = n, faits + 1
        else:
            print(f"À LA MAIN {c['id']} : « {t[:120]} » ({n})")
            reste += 1
    print(f"{faits} réécrits, {reste} à la main, {coupes} coupés")
    if "--appliquer" in sys.argv:
        CARTES.write_text(json.dumps(cartes, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
