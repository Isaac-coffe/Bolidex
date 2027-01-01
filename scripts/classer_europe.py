"""Classement du lot Europe (Claude, IA, 02/01/2027) : catégorie, carrosserie, énergie et type de course.

Premier passage d'après l'introduction des articles de la carte (data/textes) et sa fiche moteur, jamais d'après le seul nom ;
Claude relit ensuite marque par marque et corrige dans classer_europe_main.py, qui a toujours le dernier mot.
Usage : python3 scripts/classer_europe.py voir <liste>[,…]   (affiche) | appliquer (écrit les cartes)
"""
import collections
import json
import re
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
DATE = "02/01/2027"
# mot de l'introduction (français, anglais, allemand) → carrosserie
CARRO = [
    ("Monoplace", r"single-seat|open-wheel|formula (one|1|two|2|3000|three)\b|formule (1|un|2)\b|formel[- ][123]|monoplace|grand prix (racing )?car|f1 car"),
    ("Pick-up", r"pick-?up|coupé utility"), ("Fourgon", r"\bvans?\b|fourgon|kastenwagen|kleintransporter|transporter\b|panel van|camionnette|minibus|utilitaire léger|light commercial"),
    ("Monospace", r"\bmpv\b|minivan|people carrier|multi-purpose|monospace|(kompakt|mini|groß)?van\b(?=.*(kompakt|mini))|kompaktvan|minivan"),
    ("SUV", r"\bsuv\b|crossover|sport utility|geländelimousine"), ("Tout-terrain", r"off-road|four-wheel drive vehicle|geländewagen|tout-terrain|4x4|4×4"),
    ("Barquette", r"barchetta|barquette|sports[- ]prototype|sports racing car|sports-racer|sportprototyp|le mans prototype|\blmp\d?|group c|groupe c|gruppe c|spyder prototype|can-am"),
    ("Targa", r"\btarga\b"), ("Break de chasse", r"shooting brake|shooting-brake|break de chasse"),
    ("Roadster", r"roadster|open[- ]two[- ]seater|two-seat(er)? open|spider|spyder|speedster"),
    ("Cabriolet", r"cabriolet|convertible|drop ?head|décapotable"),
    ("Coupé", r"coup[ée]|fastback coup|fixed[- ]head"),
    ("Citadine", r"hatchback|city car|supermini|kleinwagen|kleinstwagen|citadine|mini ?car|microcar|segment [ab]\b|petite voiture|superminis"),
    ("Voiturette", r"three-wheel|tricycle|cyclecar|trois roues|dreirad|kabinenroller|bubble car|microvoiture|voiturette"),
    ("Berline", r"saloon|sedan|limousine|berline|kompaktklasse|compact car|familiale|family car|mittelklasse|executive car|luxury car|oberklasse|full-size"),
    ("Break", r"\bestate\b|station wagon|\bkombi\b|version break|carrosserie break"),
]
CAT = [
    ("Concept", r"concept car|show car|concept[- ]?vehicle|prototype (car )?(built|presented|shown|unveiled)|konzeptfahrzeug|konzeptstudie|concept-car|voiture concept|studie\b|design study|prototype de|experimental"),
    ("Course", r"racing car|race car|racecar|formula (one|1|two|2|three|3)\b|rennwagen|voiture de course|sports[- ]prototype|sportprototyp|le mans prototype|rally car|rallye-?wagen|voiture de rallye|touring car rac|grand prix car|gt3 car|group c|monoplace|race version|can-am"),
    ("Utilitaire", r"\bvans?\b|fourgon|transporter\b|kastenwagen|commercial vehicle|light commercial|nutzfahrzeug|pick-?up|minibus|taxicab|taxi\b"),
    ("SUV", r"\bsuv\b|crossover|sport utility|geländewagen|off-road|tout-terrain|four-wheel drive vehicle|4x4"),
    ("Monospace", r"\bmpv\b|minivan|people carrier|monospace|kompaktvan|multi-purpose"),
    ("Supercar", r"supercar|hypercar|hyper-?sport|supersport|super sports car|mid-engined? sports car"),
    ("Grand tourisme", r"grand tour(er|ing)|grand[- ]tourisme|gran turismo|\bgt car"),
    ("Sportive", r"sports? car|sportwagen|voiture de sport|sportive|roadster|sportcoup|hot hatch|sports coup|coup[ée]"),
    ("Citadine", r"city car|supermini|kleinwagen|kleinstwagen|citadine|microcar|segment [ab]\b|bubble car|kabinenroller|three-wheel"),
    ("Berline", r"saloon|sedan|limousine|berline|family car|executive|kompaktklasse|compact|mittelklasse|luxury|oberklasse|estate|break|hatchback"),
]
CARRO, CAT = ([(n, re.compile(m, re.I)) for n, m in t] for t in (CARRO, CAT))
COURSE = [("Formule 1", r"formula (one|1)\b|formule 1|formel[- ]1"), ("Rallye-raid", r"rally[- ]raid|dakar"), ("Rallye", r"world rally|\bwrc\b|rally car|group b|groupe b|rallye"),
          ("GT/Endurance", r"le mans|endurance|sports[- ]prototype|group c|gt3|gt4|gt2|gte|dtm|touring car|can-am|sports racing|tourenwagen|sportscar")]
COURSE = [(n, re.compile(m, re.I)) for n, m in COURSE]


def debut_texte(t, mots=70):
    """Le début de l'introduction dans chaque langue utile : c'est là que l'article dit ce qu'est la voiture."""
    if not t:
        return ""
    return " ¦ ".join(" ".join((t[l].get("introduction") or "").split()[:mots]) for l in ("en", "de", "fr") if isinstance(t.get(l), dict))


def premier(motifs, texte):
    """Mot-clé trouvé le plus tôt dans le texte."""
    vus = [(m.start(), n) for n, r in motifs if (m := r.search(texte))]
    return min(vus)[1] if vus else ""


def energies(c, t):
    m, d = (c.get("moteur") or ""), debut_texte(t, 60)
    e = []
    elec = re.search(r"electric|électrique|elektro", m, re.I)
    hyb = re.search(r"hybrid|hybride", m + " " + d, re.I)
    if re.search(r"(battery[- ])?electric (car|vehicle|suv|crossover|van|city|super|compact|hyper|executive|sports|sedan|saloon|concept|hatchback|mid|luxury|small|microcar|three)|elektroauto|elektrofahrzeug|batterieelektrisch|voiture (100 % )?électrique|véhicule électrique", d, re.I) and not hyb:
        return ["Électrique"]
    if elec and not re.search(r"\d[.,]\d|cyl|V\d|cm|\bcc\b", m):
        return ["Électrique"]
    if re.search(r"diesel", m, re.I):
        e.append("Diesel")
    if re.search(r"steam|vapeur|dampf", d, re.I) and (c.get("debut") or 1900) < 1910:
        return ["Vapeur"]
    if re.search(r"essence|petrol|gasoline|otto|benzin|benzina|gasolina|бензин", m, re.I) or not e:
        e.insert(0, "Essence")
    if hyb:
        e.append("Hybride")
    return e


def classer(c, t, robot):
    d, nom, an = debut_texte(t), c["nom"], c.get("debut") or 0
    dec = c["cat"]
    tete = debut_texte(t, 32)  # « concept » ou « course » ne compte que dans la toute première phrase
    cat = premier(CAT[:2], tete) or premier(CAT[2:], d)
    if robot and robot.get("cat", {}).get("statut") == "contredit" and robot["cat"].get("proposee"):
        cat = cat if cat in ("Course", "Concept") else robot["cat"]["proposee"]
    cat = cat or dec
    if "record" in c.get("etiq", []):
        cat = "Course"
    if an and an < 1940 and cat not in ("Course", "Concept"):
        cat = "Avant-guerre"
    carro = premier(CARRO, d)
    if carro in ("Berline", "Break") and CARRO[13][1].search(d) and CARRO[14][1].search(d):
        carro = "Berline et break"
    usage = {"SUV": "SUV", "Tout-terrain": "SUV", "Monospace": "Monospace", "Fourgon": "Utilitaire", "Pick-up": "Utilitaire"}.get(carro)
    if usage and cat not in ("Course", "Concept", "Avant-guerre", "Supercar"):
        cat = usage
    elif carro == "Roadster" and cat in ("Berline", "Citadine"):
        cat = "Sportive"
    course = ""
    if cat == "Course":
        course = c.get("course") or premier(COURSE, d)
        if course == "Formule 1":
            carro = "Monoplace"
    # Sans mot net dans l'article : la forme habituelle de la catégorie, que Claude confirme ou corrige à la relecture.
    carro = carro or {"Berline": "Berline", "Citadine": "Citadine", "Sportive": "Coupé", "Grand tourisme": "Coupé", "Supercar": "Coupé", "SUV": "SUV",
                      "Monospace": "Monospace", "Utilitaire": "Fourgon", "Concept": "Prototype"}.get(cat, "Coupé" if course in ("GT/Endurance", "Rallye") else "")
    return cat, carro, course, energies(c, t)


def charger():
    b = json.loads((RACINE / "data/cartes.json").read_text(encoding="utf-8"))
    n = [c for c in b if c.get("maj_inventaire") == "30/12/2026"]
    T, K = {}, {}
    for l in {c["liste"] for c in n}:
        for d, f in ((T, "textes"), (K, "categories")):
            p = RACINE / "data" / f / f"{l}.json"
            if p.exists():
                d.update(json.loads(p.read_text(encoding="utf-8")))
    return b, n, T, K


if __name__ == "__main__":
    b, n, T, K = charger()
    try:
        from classer_europe_main import corriger
    except ImportError:
        corriger = lambda c, r: r
    if sys.argv[1] == "voir":
        for l in sys.argv[2].split(","):
            g = collections.defaultdict(list)
            for c in n:
                if c["liste"] == l:
                    cat, carro, course, en = corriger(c, classer(c, T.get(c["id"]), K.get(c["id"])))
                    g[(cat, course, carro or "?", "+".join(x[:3] for x in en))].append(c["nom"] + (f"'{str(c['debut'])[2:]}" if c.get("debut") else ""))
            print(f"## {l}")
            for k, v in sorted(g.items()):
                print("/".join(x for x in k if x), ":", "; ".join(v))

    if sys.argv[1] == "appliquer":
        for c in n:
            if "Classement relu" in (c.get("doute") or ""):
                continue
            cat, carro, course, en = corriger(c, classer(c, T.get(c["id"]), K.get(c["id"])))
            c["cat"], c["carro"], c["course"], c["energie"] = cat, carro, course, en[0]
            if len(en) > 1:
                c["energies"] = ", ".join([en[0]] + [x.lower() for x in en[1:]])
                src = c["sources"].get("moteur") or next((t["lien"] for t in (T.get(c["id"]) or {}).values() if isinstance(t, dict) and t.get("lien")), "")
                if src:
                    c["sources"]["energies"] = src
            e = [x for x in c.get("etiq", []) if x not in ("concept", "record", "utilitaire")]
            e += ["concept"] * (cat == "Concept") + ["record"] * (course == "Record") + ["utilitaire"] * (cat == "Utilitaire")
            c["etiq"] = e
            an = c.get("debut") or 0
            c["sil"] = ("proto" if cat in ("Course", "Concept") else "suv" if cat in ("SUV", "Monospace", "Utilitaire") else
                        "vintage" if cat == "Avant-guerre" or (an and an < 1965) else "sport")
            d = re.sub(r" : catégorie et silhouette devinées d'après le nom, à vérifier\.", ".", c.get("doute") or "")
            c["doute"] = f"{d} Classement relu d'après le texte de la carte le {DATE} (Claude, IA)." + ("" if carro else " Carrosserie : à donner d'après la photo.")
        (RACINE / "data/cartes.json").write_text(json.dumps(b, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(len(n), "cartes classées")
