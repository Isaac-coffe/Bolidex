"""Remplace les moteurs coupés à 90 caractères par le texte entier des dossiers, puis moteurs_europe.py les met en forme (Claude, IA).
Usage : python3 scripts/moteurs_entiers.py <dossier des dossiers> [--appliquer]"""
import glob, json, re, sys
sys.path.insert(0, "scripts")
import moteurs_europe as M
D = {}
for f in glob.glob(sys.argv[1] + "/*.json"):
    D.update(json.load(open(f, encoding="utf-8")))
cartes = json.load(open(M.CARTES, encoding="utf-8"))
ok = non = 0
# Textes sans disposition lisible par l'outil, ou abîmés : écrits à la main d'après le texte entier.
MAIN = {"volkswagen-lupo": "1,0 L à 1,7 L", "audi-a2": "1,2 L à 1,6 L", "bmw-i32013": "Moteur électrique", "messerschmit-kr200": "Monocylindre 0,19 L", "astonmartin-vantageamrgt3": "V8 4,0 L",
        "bmw-serie3e30": "4 ou 6 cylindres en ligne 1,6 à 2,7 L", "bmw-serie3e36": "4 ou 6 cylindres en ligne 1,6 à 3,2 L", "bmw-315x2": "6 cylindres en ligne 1,5 L",
        "morris-minor1928": "4 cylindres en ligne 0,85 L", "devrim-devrim": "4 cylindres en ligne 2,0 L", "wolseley-hornet": "6 cylindres en ligne 1,3 à 1,4 L", "peel-p50": "",
        "bmw-1mcoupe": "6 cylindres en ligne 3,0 L", "audi-a18x": "", "audi-s3": "", "bmw-serie1f40": "", "bmw-serie4ii": "", "bmw-serie5g30": "", "opel-astrak": "", "opel-zafiralife": "",
        "jcb-dieselmax": "", "tvr-s": "", "volkswagen-polorwrc": "", "volvo-260": "", "volvo-760": "", "volvo-960": ""}


def autres_energies(texte, c):
    """Le texte entier cite parfois un diesel ou une hybride que la carte n'a pas : on l'ajoute à « energies »."""
    en = [x.strip() for x in (c.get("energies") or c.get("energie") or "").split(",") if x.strip()]
    u = re.sub(r"(?i)(?:mild|micro)[- ]?hybrid\w*|hybri\w* 48 ?v\w*|48 ?v[- ]?hybrid\w*", "", texte)
    plus = [n for n, r in (("Essence", r"(?i)\bessence\b(?! rechargeable)|petrol|gasolina"), ("Diesel", r"(?i)diesel|gazole|diésel"), ("Hybride", r"(?i)hybri|plug-in"))
            if re.search(r, u) and n.lower() not in " ".join(en).lower()]
    return en, plus


net = lambda s: re.sub(r"[\s;]+", "", s)
for c in cartes:
    t = c.get("moteur") or ""
    if c.get("maj_inventaire") != "30/12/2026" or len(t) < 86:
        continue
    plein = [(l, v) for l, x in D.get(c["id"], {}).items() for v in x["fiche"].values() if net(v).startswith(net(t)[:55]) and len(v) >= len(t)]
    if plein:
        en, plus = autres_energies(plein[0][1], c)
        if plus and en and en[0] not in ("Électrique", "Hybride"):
            print("  ÉNERGIES", c["id"], en, "+", plus)
            tous = {x.lower() for x in en + plus}
            c["energies"] = ", ".join(x for x in ("essence", "diesel", "hybride", "électrique") if x in tous).capitalize()
            c.setdefault("sources", {})["energies"] = D[c["id"]][plein[0][0]]["lien"]
    n = MAIN[c["id"]] if c["id"] in MAIN else M.ecrire(plein[0][1], c) if plein else None
    if n == "" or n and M.MOTEUR.match(n) and not M.ETRANGER.search(n) and len(n) <= 90:
        plein = plein or [("?", t)]
        print(f"{c['id']} [{plein[0][0]}] : « {plein[0][1][:700]} » → « {n} »"); c["moteur"] = n; ok += 1
    else:
        print(f"À LA MAIN {c['id']} {bool(plein)} : « {(plein[0][1] if plein else t)[:300]} » ({n})"); non += 1
print(ok, "faits,", non, "à la main")
if "--appliquer" in sys.argv:
    M.CARTES.write_text(json.dumps(cartes, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
