"""Création des cartes du lot Europe (Claude, IA, 30/12/2026), à partir du tri (tri_europe.py, tri_europe_main.py).

Pour chaque modèle retenu : une carte de départ dans data/cartes.json et une ligne dans data/sources/<liste>.csv.
Une marque de 5 cartes ou plus a sa propre liste, les autres vont dans la liste de leur pays.
Les modèles bien décrits mais écartés vont dans data/ecartees.csv, avec leur raison.
Relancer le script ne crée pas de doublon : les cartes déjà là sont reconnues par leur fiche Wikidata.
"""
import csv
import json
import re
import unicodedata
from collections import Counter

import tri_europe as t

DATE = "30/12/2026"
SLUG_PAYS = {"Allemagne": "allemagne", "Royaume-Uni": "royaumeuni", "Suède": "suede", "Tchéquie": "tchequie", "Slovaquie": "slovaquie",
             "Espagne": "espagne", "Pays-Bas": "paysbas", "Belgique": "belgique", "Autriche": "autriche", "Suisse": "suisse", "Pologne": "pologne",
             "Roumanie": "roumanie", "Russie": "russie", "Ukraine": "ukraine", "Biélorussie": "bielorussie", "Serbie": "serbie", "Croatie": "croatie",
             "Bulgarie": "bulgarie", "Grèce": "grece", "Portugal": "portugal", "Danemark": "danemark", "Norvège": "norvege", "Finlande": "finlande",
             "Irlande": "irlande", "Lettonie": "lettonie", "Estonie": "estonie", "Turquie": "turquie", "Hongrie": "hongrie", "Slovénie": "slovenie"}
MARQUE_AFFICHEE = {"Austin": "Austin", "Hispano-Suiza (Espagne)": "Hispano-Suiza", "Industrieverband Fahrzeugbau": "IFA", "Talbot (Royaume-Uni)": "Talbot",
                   "Talbot 105": "Talbot", "Talbot-Avenger": "Talbot", "Chrysler (Royaume-Uni)": "Chrysler", "Marussia (route)": "Marussia", "FSC Żuk": "FSC",
                   "Alta (Grèce)": "Alta", "Fiberfab (Allemagne)": "Fiberfab", "Z (Zbrojovka)": "Zbrojovka", "Praga Bohema": "Praga", "Pal-V": "PAL-V",
                   "K-1 Attack": "K-1", "Siemens-Schuckert": "Siemens", "Leyland Eight": "Leyland", "Railton Special": "Railton", "Smart": "smart",
                   "Scania-Vabis": "Scania", "Napier-Railton": "Napier", "Siata Española": "Siata", "Triro": "MFM"}
CLASSES_MB = {"105": "219 (W105)", "107": "SL (R107)", "111": "220 à 280 SE (W111)", "112": "300 SE (W112)", "116": "Classe S (W116)",
              "117": "CLA (C117)", "118": "CLA (C118)", "120": "180 (W120)", "121": "190 (W121)", "124": "Classe E (W124)", "126": "Classe S (W126)",
              "128": "220 SE (W128)", "129": "SL (R129)", "136": "170 V (W136)", "156": "GLA (X156)", "163": "ML (W163)", "168": "Classe A (W168)",
              "169": "Classe A (W169)", "171": "SLK (R171)", "172": "SLK (R172)", "176": "Classe A (W176)", "177": "Classe A (W177)",
              "180": "220 (W180)", "201": "190 (W201)", "207": "Classe E Coupé (C207)", "208": "CLK (C208)", "209": "CLK (C209)", "215": "CL (C215)",
              "216": "CL (C216)", "217": "Classe S Coupé (C217)", "218": "CLS (C218)", "219": "CLS (C219)", "230": "SL (R230)", "231": "SL (R231)",
              "238": "Classe E Coupé (C238)", "245": "Classe B (W245)", "246": "Classe B (W246)", "257": "CLS (C257)", "415": "Citan (W415)",
              "420": "Citan (W420)", "447": "Vito (W447)", "460": "Classe G (W460)", "463": "Classe G (W463)", "638": "Vito (W638)", "639": "Vito (W639)",
              **{str(n): f"Classe C (W{n})" for n in range(202, 207)}, **{str(n): f"Classe E (W{n})" for n in range(210, 215)},
              **{str(n): f"Classe S (W{n})" for n in range(220, 224)}}
BMW = {"E3": "2500 à 3.3 (E3)", "E9": "2.5 CS à 3.0 CSL (E9)", **dict.fromkeys(("E21", "E30", "E36", "E46", "E90", "F30", "G20", "G50"), "Série 3"),
       **dict.fromkeys(("E12", "E28", "E34", "E39", "E60", "F10", "G30", "G60"), "Série 5"), **dict.fromkeys(("E23", "E32", "E38", "E65", "G11", "G70"), "Série 7"),
       **dict.fromkeys(("E24", "E63", "F12"), "Série 6"), "E31": "Série 8", **dict.fromkeys(("E87", "F20", "F40", "F70"), "Série 1"),
       **dict.fromkeys(("F22", "G42"), "Série 2"), "F32": "Série 4", "F48": "X1", "E84": "X1", **dict.fromkeys(("E83", "G01", "G45"), "X3"), "F26": "X4",
       **dict.fromkeys(("E70", "F15", "G05"), "X5"), **dict.fromkeys(("E71", "F16", "G06"), "X6"), **dict.fromkeys(("E85", "E89"), "Z4")}
NOMS = {
    "Q136100817": "iX3 (NA5)", "Q97159640": "iX3 (G08)", "Q135003319": "Série 3 (G50)", "Q9163497": "M5 (E39)", "Q21036535": "M3 (E30)", "Q21036536": "M3 (E36)",
    "Q21036537": "M3 (E46)", "Q123013682": "X2 (U10)", "Q55271047": "X2 (F39)", "Q796458": "X5 (E53)", "Q39076484": "Z4 (G29)", "Q796487": "F 76 (triporteur)",
    "Q1261428": "GL (X164)", "Q1755651": "ML (W164)", "Q1343719": "GL (X166)", "Q535447": "ML et GLE (W166)", "Q56600097": "GLE (V167)", "Q63248671": "GLS (X167)",
    "Q1745178": "SLK (R170)", "Q1790025": "170 (W15)", "Q915837": "Classe S Coupé (C140)", "Q1057104": "Classe S (W140)", "Q27962540": "GLC (X253)",
    "Q112194089": "GLC (X254)", "Q56885004": "Classe B (W247)", "Q28195076": "300 « Adenauer » (W186)", "Q1155910": "Classe C DTM (W203)", "Q133269933": "Classe C DTM (W204)",
    "Q18456866": "190 E DTM (W201)", "Q30751221": "Classe C DTM (W202)", "Q971157": "Classe S (W108/W109)", "Q909527": "200 à 280 E (W114/W115)", "Q844176": "Classe E (W123)",
    "Q890349": "SL « Pagode » (W113)", "Q1427838": "600 (W100)", "Q565138": "190 à 230 (W110)", "Q3042099": "540 K (W24)", "Q110173726": "500 K (W29)", "Q558488": "G4 (W31)",
    "Q26883263": "150 (W30)", "Q22677640": "170 H (W28)", "Q556323": "300 S (W188)", "Q15410125": "300 d (W189)", "Q890287": "220 (W187)", "Q750076": "300 SL (W194)",
    "Q107564169": "Mercedes-AMG SL (R232)", "Q121436393": "Mercedes-AMG GT (C192)", "Q18011551": "Mercedes-AMG GT (C190)",
    "Q78154512": "GLA (H247)", "Q140798012": "GLA (H248)", "Q138706237": "GLB (X244)", "Q115913316": "Sprinter (W906)", "Q115939826": "Sprinter (W907)",
    "Q115930169": "Sprinter (W901/W905)", "Q133327446": "CLA (C178)", "Q800021": "320 (W142)", "Q628604": "230 (W143)", "Q734598": "230 (W153)",
    "Q1934633": "Sport quattro", "Q679103": "Quattro", "Q758775": "R8 (Le Mans)", "Q56669231": "e-tron", "Q56298654": "A1 (GB)",
    "Q106169946": "B8 (2021)", "Q2651132": "B8 (E36)", "Q125417137": "Frontera (2024)", "Q560088": "Frontera (1991)", "Q2025174": "Insignia Concept (2003)",
    "Q1819861": "Combi T1", "Q25451159": "Transporter T6", "Q719895": "Transporter", "Q1418315": "Vento",
    "Q109277548": "Range Rover (L460)", "Q7292684": "Range Rover (L322)", "Q7292686": "Range Rover (L405)", "Q67226167": "Defender (L663)", "Q1130591": "Phantom VII",
    "Q1516414": "Corniche (1971)", "Q2674754": "Corniche (2000)", "Q2164317": "Twenty (1922)", "Q605812": "20 HP (1905)", "Q1638269": "Mulsanne (1980)", "Q818307": "Mulsanne (2010)",
    "Q3638331": "Brooklands (2008)", "Q818283": "Brooklands (1992)", "Q1291757": "S-Type (1963)", "Q582111": "S-Type (1999)", "Q19787640": "XF (X260)", "Q20825949": "XF (X250)",
    "Q1474162": "XK (X150)", "Q173330": "T128", "Q6685205": "T128 (Le Mans)", "Q130502465": "ZS (2024)", "Q1543944": "ZS (2001)", "Q30635583": "ZS (2017)",
    "Q1538410": "Tiger (1964)", "Q3976971": "Tiger (1925)", "Q1548674": "Minor (1948)", "Q16998122": "Minor (1928)", "Q1550595": "Major (1958)", "Q6913799": "Major (1931)",
    "Q16040721": "Hatch (R56)", "Q11781425": "Hatch (R50)", "Q17635143": "Hatch (F56)", "Q36024": "Mini", "Q23907681": "Cooper", "Q1687448": "Interceptor (1966)", "Q960934": "Interceptor (1950)",
    "Q2454466": "Vitesse (1936)", "Q547370": "Vitesse (1962)", "Q3802352": "Twelve (1939)", "Q501597": "Twelve (1921)", "Q43452497": "Vantage (2018)", "Q750039": "Vantage (2005)",
    "Q750050": "Vantage (1972)", "Q1857228": "200 et 25 (R3)", "Q19369008": "25", "Q180270": "Rapid (2012)", "Q346196": "Rapid", "Q392029": "Rapid (1935)", "Q392038": "Rapid (1984)",
    "Q391899": "Felicia (1959)", "Q392016": "Felicia (1994)", "Q391996": "Favorit (1987)", "Q391999": "Favorit (1936)", "Q1574600": "V40 (2012)", "Q20916608": "S90 (2016)",
    "Q23306999": "V90 (2016)", "Q420807": "9-3", "Q1762136": "Clubvan et monospace",
}


def sans_accent(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


def slug(s, n=24):
    return re.sub(r"[^a-z0-9]+", "", sans_accent(s.lower().replace("ł", "l").replace("ø", "o").replace("š", "s")))[:n]


CORRIGES = {"100 C1 (1968-1977)": "100 (C1)", "100 C3": "100 (C3)", "100 C4": "100 (C4)", "7 F01": "Série 7 (F01)", "Concept XM": "XM", "INext": "iX", "Up!": "up!",
            "SQuba": "sQuba", "Type 4 : 411, 412": "411 et 412", "2 Series Gran Coupé": "Série 2 Gran Coupé (F74)", "Octavia de 1959": "Octavia (1959)", "Superb (1934-1949)": "Superb (1934)",
            "ВАЗ-2802": "VAZ-2802", "VAZ 1004": "VAZ-1004", "Clan (car)": "Crusader", "(electric car)": "Atom", "(Kleinstwagen)": "Kleinwagen", "(Elektroauto)": "Sam", "SP": "SP2",
            "(quadricycle)": "Buddy", "León IV / Cupra Leon": "León IV", "S": "Typ S", "SS": "Typ SS"}


def nom_carte(m):
    n = nom_brut(m)
    if m["marque"] == "Mercedes-Benz":
        n = re.sub(r"^Mercedes-AMG |^Mercedes AMG ", "AMG ", re.sub(r"^Mercedes (?!AMG)", "", n))
    if m["nom"] == "Lotus Type 132":
        return "Eletre"
    if m["marque"] not in ("Mercedes-Benz",) and n in ("S", "SS"):
        return n
    return re.sub(r"^Serie (\d)", r"Série \1", CORRIGES.get(n, n))


def nom_brut(m):
    if m["qid"] in NOMS:
        return NOMS[m["qid"]]
    if "modele" in m:
        return m["modele"]
    n, mq = m["nom"].strip(), m["marque"]
    aff = MARQUE_AFFICHEE.get(mq, mq)
    prefixes = {mq, aff, sans_accent(mq)} | {"Seat", "Skoda", "volvo", "motor MG", "Lada", "LADA", "Moskvich", "Moskwicz", "Izh", "Land Rover", "Th!nk",
                                                "Gordon Murray Automotive", "Gordon Murray", "LTI", "LDV", "SAVA", "PZInz", "Togg", "BMW", "VW", "Audi", "Kick Sauber"}
    if mq in ("Mercedes-Benz",):
        prefixes = {"Mercedes-Benz"}
        x = re.match(r"^(?:Mercedes-Benz )?Type (\d+)$", n)
        if x and x[1] in CLASSES_MB:
            return CLASSES_MB[x[1]]
    if mq == "BMW":
        x = re.match(r"^BMW ([EFG]\d+)$", n)
        if x and x[1] in BMW:
            return BMW[x[1]] if "(" in BMW[x[1]] else f"{BMW[x[1]]} ({x[1]})"
    if mq == "Lada":
        prefixes -= {"BMW"}
    for p in sorted(prefixes, key=len, reverse=True):
        if n.lower().startswith(p.lower() + " ") and len(n) > len(p) + 1:
            n = n[len(p) + 1:].strip()
            break
        if n.lower().startswith(p.lower() + "-") and p in (mq, "Moskvich") and mq in ("Moskvitch",):
            n = n[len(p) + 1:]
            break
    return n[0].upper() + n[1:] if n and n[0].islower() and not re.match(r"i\d|iX|e-|e\.|i ", n) else n


F1 = re.compile(r"Formule 1", re.I)
RALLYE = re.compile(r"\b(WRC|R5|Rally\d?|Rallye|S2000|6R4|RS Q e-tron|Race Touareg|X3CC|All4 Racing|John Cooper Works (Rally|Buggy)|Ascona 400|130 RS|200 RS|Sport quattro E2|Sandrider|quattro A1)\b", re.I)
ENDUR = re.compile(r"sport-prototype|Le Mans|Groupe C|LMP|LMH|Hypercar|Daytona hybride", re.I)
ENDUR_N = re.compile(r"\b(GT[1234]|GT3|GTE|LMP\d?|LMS|DTM|LM\b|CLR|CLK GTR|XJR-?\d+|R8C|R8R|R10|R15|R18|V12 LMR?|DBR9|AMR-One|Speed 8|GTR|TCR)\b")
SUV = re.compile(r"\b(X\d|X\d \(|iX\d?|Q\d|e-tron$|GL[ABCEKS]?\b|ML\b|EQ[ABC]\b|SUV|Tiguan|Touareg|T-Roc|T-Cross|Taigo|Atlas|Taos|ID\.[4]|Karoq|Kodiaq|Kamiq|Y[ée]ti|Enyaq|Elroq|Epiq|Peaq|"
                 r"Ateca|Arona|Tarraco|Formentor|Terramar|Tavascan|Antara|Mokka|Grandland|Crossland|Frontera|XC\d+|C40|EX\d+|Bentayga|Cullinan|DBX|F-Pace|E-Pace|I-Pace|"
                 r"Range Rover|Discovery|Freelander|Duster|Bigster|Niva|Patriot|Grenadier|HS|GS|Marvel|Aceman|Countryman|9-4X|9-7X|Classe G|Classe X|EQG|Komendant|T10X)\b")
MONO = re.compile(r"\b(Touran|Sharan|Zafira|Meriva|Altea|Alhambra|Vaneo|Classe R|Lodgy|Agila|Sintra|Routan|Golf Plus|Sportsvan|Active Tourer|Roomster|minispace)\b")
UTIL = re.compile(r"\b(Transporter|Caddy|Crafter|LT\b|Combi|Combo|Vivaro|Movano|Arena|Vito|Sprinter|Citan|MB100|Dokker|Pick-?up|Amarok|Taro|Bakkie|Inca|Trans\b|Van\b|Sobol|GAZelle|"
                  r"Sherpa|Convoy|Maxus|Pilot|J-type|J2|J4|CA\b|CF\b|HA\b|HC\b|Barkas|Schnellaster|Matador|RAF|Commer|TX\d?|TX\b|FX[34]|Taxi|Metrocab|1203|Lublin|Rival|LT 500|B 611|T\d Transporter|Work)\b")
SUPER = re.compile(r"\b(Agera|Regera|Jesko|Gemera|CC\w*|One:1|Nevera|Concept One|P1|Senna|Speedtail|Sabre|W1|F1|F1 GTR|Elva|720S|765LT|750S|650 ?S|675LT|600LT|570S|Artura|MP4-12C|Valkyrie\w*|Valhalla|Vulcan|One-77|"
                   r"Victor|XJ220|XJR-15|SLR McLaren\w*|SLS AMG|CLK GTR|Project One|M1|R8|R8 42|R8 4S|T\.50|T\.33|S1 LM|Apollo\w*|TSR|ST1|Aurora|Noble|M600|Evija|Speed 12|Spano|Tramontana|Veyron|Solus|B95|XL-?1|A10|KZ1|Mono)\b")
SPORT = re.compile(r"sport|roadster|supercar|coupé|Grand Tourisme", re.I)
SPORT_N = re.compile(r"\b(TT|Z\d|SLK|SL\b|SLC|AMG|RS\d?|S[1-8]|M\d|GT\w*|Spider|Spyder|Roadster|Coup[ée]|Speedster|Calibra|Manta|Tigra|Corrado|Scirocco|Karmann|Cobra|Ace|Aceca|Healey|Sprite|Spitfire|TR\d\w*|"
                     r"Stag|Elan|Elise|Exige|Esprit|Europa|Evora|Emira|Seven|MG[ABCF]\b|Midget|E-Type|Type E|F-Type|XK\w*|Vantage|DB\d.*|Vanquish|Virage|Rapide|Continental GT|Griffith|Chimaera|Tuscan|Cerbera|Sagaris|Tamora|"
                     r"Aero 8|Plus \w+|P1800|Sonett|C70|480|M\d\d|Quattro)\b")


def categorie(m, nom):
    nats = " | ".join(m["nats"])
    an = m["debut"] or 0
    if m["marque"] in ("Thrust", "Bloodhound", "Bluebird", "Babs", "Golden Arrow", "Thunderbolt", "Railton Special", "Speed of the Wind", "Napier-Railton") or re.search(r"T80|Rekordwagen|350HP|1000 hp|Blitzen|Blue Bird|JCB|Dieselmax", m["nom"]):
        return "Course", "", ["record"]
    if RALLYE.search(m["nom"]):
        return "Course", "Rallye", []
    if F1.search(nats) or m["dec_f1"]:
        return "Course", "Formule 1", []
    if ENDUR.search(nats) or ENDUR_N.search(m["nom"]) or m["marque"] in ("Lola", "March", "Chevron", "Spice", "Tiga", "Pilbeam", "Mirage", "Gibson", "BR", "Shadow", "Dome", "ADA"):
        return "Course", "GT/Endurance", []
    if re.search(r"voiture de course|automobile de course|monoplace", nats):
        return "Course", "", []
    if re.search(r"concept|prototype|show car", nats + " " + m["nom"], re.I):
        return "Concept", "", ["concept"]
    if an and an < 1946:
        return "Avant-guerre", "", []
    if UTIL.search(nom) or "camionnette" in nats or "minibus" in nats:
        return "Utilitaire", "", ["utilitaire"]
    if SUV.search(nom) or re.search(r"utilitaire de sport|tout-terrain|SUV|crossover", nats):
        return "SUV", "", []
    if MONO.search(nom) or "monospace" in nats:
        return "Monospace", "", []
    if SUPER.search(nom) or "supercar" in nats:
        return "Supercar", "", []
    if re.search(r"trois roues|tricar|microcitadine", nats):
        return "Citadine", "", []
    if re.search(r"citadine|sous-compacte|Segment A|Segment B", nats) or re.search(r"\b(Corsa|Polo|Ibiza|Fabia|Lupo|Fox|up!|Citigo|Mii|Adam|Karl|A1|A2|Arosa|Marbella|Fortwo|Mini|Hatch|Metro|Imp|Classe A|Sandero|Spring|Born|ID\.3)\b", nom):
        return "Citadine", "", []
    if SPORT.search(nats) or SPORT_N.search(nom):
        return "Sportive", "", []
    return "Berline", "", []


def retenus():
    L, _ = t.trier()
    A = [m for m in L if m["dec"] == "ajouter"]
    f1m = {"Arrows", "BAR", "Benetton", "Brabham", "Brawn", "BRM", "Caterham", "Connew", "Cooper", "Eifelland", "Ensign", "Hesketh", "Hill", "HRT", "Jordan", "Leyton House", "Life",
           "Lyncar", "Marussia", "Midland", "Onyx", "Pacific", "Racing Point", "RAM", "Rial", "Simtek", "Stewart", "Surtees", "Toleman", "Tyrrell", "Virgin", "Williams", "Zakspeed", "Red Bull"}
    n = Counter(m["marque"] for m in A)
    for m in A:
        m["dec_f1"] = (m["marque"] in f1m or bool(re.search(r"McLaren (M2B|M7A|M9A|M19A|M23|M26|MP4[-/]\d+A?$|MCL\d)|Mercedes.*(F1 W|MGP|W196)|Jaguar R\d$|AMR2\d|DBR4|Audi R26|Lotus (12|18|21|25|33|43|49|56|63|72|77|78|79|88|91|9\dT)$|Vanwall VW5", m["nom"]))
                       ) and not re.search(r"RB17|X2010|BT62|BT5$|BT17|MP4-12C|Seven|7 CSR|SP/300|Caterham 21|Project V|Zerex|T3[89]|P154|P167|B2$", m["nom"])
        m["nom_carte"] = nom_carte(m)
        m["aff"] = MARQUE_AFFICHEE.get(m["marque"], m["marque"])
        m["liste"] = {"Z (Zbrojovka)": "zbrojovka"}.get(m["marque"], slug(m["marque"])) if n[m["marque"]] >= 5 else SLUG_PAYS[m["pays"]]
    # Une marque renommée (« Talbot 105 », « Napier-Railton »…) reste dans son pays.
    return L, A


def main():
    L, A = retenus()
    chemin = t.RACINE / "data" / "cartes.json"
    cartes = json.loads(chemin.read_text(encoding="utf-8"))
    ids, qids = {c["id"] for c in cartes}, {c.get("wikidata") for c in cartes} | {c.get("fiche_marque") for c in cartes}
    prefixes, nouvelles, sources = {}, [], {}
    for m in sorted(A, key=lambda m: (m["liste"], m["aff"], m["debut"] or 9999, m["nom_carte"])):
        if m["qid"] in qids:
            continue
        base = f"{slug(m['aff'], 12)}-{slug(m['nom_carte']) or m['qid'].lower()}"
        cid, k = base, 2
        while cid in ids:
            cid, k = f"{base}x{k}", k + 1
        ids.add(cid)
        cat, course, etiq = categorie(m, m["nom_carte"])
        # Fiche d'une marque entière (petites marques d'un seul modèle) : pas de lien, le robot Données lirait les années de l'entreprise.
        marque_seule = "modele" in m and any("constructeur" in n or "marque" in n or "entreprise" in n or "écurie" in n for n in m["nats"]) and m["nom_carte"] not in ("Warszawa", "RAK.1", "V 901/2", "Syrena 100 à 105")
        an = m["debut"] if m["debut"] and not marque_seule else ""
        doute = f"Carte créée le {DATE} depuis l'inventaire Europe (Claude, IA) : catégorie et silhouette devinées d'après le nom, à vérifier."
        if marque_seule:
            doute += f" Pas d'article propre au modèle : à remplir à la main (article de la marque : {next(iter(m['wiki'].values()), m['nom'])})."
        wf, we = ("", "") if marque_seule else (m["wiki"].get("fr", ""), m["wiki"].get("en", ""))
        c = {"id": cid, "nom": m["nom_carte"], "marque": m["aff"], "modele": m["nom_carte"], "pays": m["pays"], "debut": an, "fin": m["fin"] if an and m["fin"] else "",
             "cat": cat, "carro": "", "course": course, "energie": "", "etiq": etiq,
             "sil": "proto" if cat in ("Course", "Concept") else "suv" if cat in ("SUV", "Monospace", "Utilitaire") else "vintage" if (an and an < 1965) else "sport",
             "wikidata": "" if marque_seule else m["qid"], "wiki_fr": wf, "wiki_en": we, "liste": m["liste"], "maj_inventaire": DATE, "doute": doute,
             "sources": {} if marque_seule else {"wikidata": f"https://www.wikidata.org/wiki/{m['qid']}"}}
        if marque_seule:
            c["fiche_marque"] = m["qid"]
        nouvelles.append(c)
        sources.setdefault(m["liste"], []).append({"id": cid, "nom": c["nom"], "wiki_fr": wf, "wiki_en": we, "wikidata": c["wikidata"], "image_commons": "",
                                                   "commons_categorie": m["commons"] or ""})
    cartes.extend(nouvelles)
    chemin.write_text(json.dumps(cartes, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    cols = ["id", "nom", "wiki_fr", "wiki_en", "wikidata", "image_commons", "commons_categorie"]
    for liste, lignes in sources.items():
        f = t.RACINE / "data" / "sources" / f"{liste}.csv"
        neuf = not f.exists()
        with f.open("a", newline="", encoding="utf-8") as s:
            w = csv.DictWriter(s, fieldnames=cols)
            if neuf:
                w.writeheader()
            w.writerows(lignes)
    # Registre des écartés.
    ec = t.RACINE / "data" / "ecartees.csv"
    anciens = list(csv.DictReader(ec.open(encoding="utf-8")))
    deja = {l["qid"] for l in anciens}
    cols = list(anciens[0])
    lignes = []
    for m in L:
        if m["dec"] in ("ajouter", "carte", "écartée", "P") or m["qid"] in deja:
            continue
        raison = t.RAISON.get(m["dec"]) or ("article trop court ou absent" if m["dec"] == "sans article" else "aucune photo libre trouvée")
        lignes.append({"qid": m["qid"], "nom": m["nom"], "marque": m["marque"], "annees": f"{m['debut'] or ''}–{m['fin'] or ''}", "raison": raison,
                       "categorie_raison": "données insuffisantes" if m["dec"].startswith("sans") else {"R": "regroupé", "F": "règle des monoplaces", "M": "marché hors d'Europe",
                       "X": "hors périmètre", "C": "concept anecdotique", "H": "hors sujet"}[m["dec"]], "langues_wikipedia": m["langues"], "image_libre": "non" if m["dec"] == "sans photo" else "oui",
                       "lien": f"https://www.wikidata.org/wiki/{m['qid']}", "date": DATE, "decide_par": "Claude (IA), règles validées par Isaac"})
    with ec.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows({k: l.get(k, "") for k in cols} for l in anciens + lignes)
    print(len(nouvelles), "cartes créées dans", len(sources), "listes ;", len(lignes), "lignes au registre des écartées")


if __name__ == "__main__":
    main()
