"""Tri du lot Europe (Claude, IA, 30/12/2026) : premier passage automatique sur data/inventaire/filets-europe.json.

Rattache chaque fiche à sa marque et à son pays actuel, mesure si elle est assez documentée, et met de côté ce qui
n'est pas une voiture du lot. Claude relit ensuite marque par marque (décisions à la main dans tri_europe_main.py).
"""
import csv
import json
import re
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
# pays actuel : marque=alias|alias (le nom de la marque est toujours un alias)
MARQUES = {
    "Allemagne": """Amphi-Ranger=
AWS=
Cyklonetka=
Clever=
Dauer=
Dyna-Veritas=
EAM=
Eifelland=
Farmobil=
Fend=
Triro=MFM Triro
Pilot=
Rial=
Schloemer=
Schuppan=
SolarWorld=
Solo=Solo vehicles
Trippel=
Verona=
Weidner=
Zato=
Zender=
Bohse=
Colibri=Innovative mobility
Thurner=Thurner vehicles
Hoffmann=
Hensen=
Spartan-V=
Ellenator=
Mercedes-Benz=Mercedes|Mercedes-AMG|Mercedes AMG|Mercedes-Maybach|Mercedes-Benz Group|Daimler-Benz|Mercedes Grand Prix|Benz & Cie|Benz|DaimlerChrysler|Mercedes-Benz Cars|Mercedes-Benz AG|Mercedes-Benz Vans|Daimler-Motoren-Gesellschaft|HWA AG|Vision Mercedes-Maybach|Mercedes-Benz EQ|Gottlieb Daimler|Wilhelm Maybach|Carl Benz|Brabus|Carlsson
Volkswagen=VW|Volkswagen Nutzfahrzeuge|Jetta|KdF|Volksrod
Opel=Lutzmann|Lutzmann vehicles|Opel-RAK
BMW=Groupe BMW|BMW M|BMW Série 2|Bayerische Autowerke|Dixi
Audi=Audi Sport GmbH|Audi F1 Team|Abt-Audi
Alpina=
Smart=smart
Maybach=Maybach Manufaktur
Horch=
NSU=
DKW=
Auto Union=
Wanderer=Wanderer Werke AG
Trabant=HQM Sachsenring GmbH|Sachsenring
Wartburg=Automobilwerk Eisenach|AWE|EMW
Barkas=
Melkus=
Robur=
Multicar=
Borgward=Borgward Group
Goliath=
Lloyd=
Hansa=Hansa-Lloyd
NAG=Neue Automobil Gesellschaft|Protos|Protos of Nonnendamm
Lloyd (NAMAG)=North German Automobile and Engine
Adler=
Hanomag=
Glas=Goggomobil
Stoewer=
Brennabor=
Röhr=Röhr vehicles
Maico=Champion
Gutbrod=
Messerschmitt=FMR|Fahrzeug- und Maschinenbau Regensburg
Fuldamobil=
Tempo=
Neckar=Fiat Neckar|NSU-Fiat
Zündapp=
Brütsch=
Kleinschnittger=
Victoria=
Miele=
Maibohm=
Cyklon=
Dürkopp=
Hercules=
Presto=Presto Works
AGA=
Komnick=
Loreley=
Ley=
Rumpler=
Simson=
Steiger=
Selve=
Apollo=
Dux=
Phänomen=
Phänomobil=
Wendax=
Veritas=
Wiesmann=Category:Wiesmann
Ruf=Ruf Automobile
Gumpert=Gumpert Apollo|Apollo Intensa
Isdera=
Bitter=
Lotec=
9ff=
TechArt=
Gemballa=
Mansory=
Irmscher=
Treser=
Artega=
YES!=
Melex=
ADESS=ADESS AG
ATS=ATS F1
Zakspeed=
Maurer=
TOJ=
Kauhsen=
Sauer=
E.GO=e.GO|e.GO Mobile|E.GO Mobile
Bovensiepen=
Capricorn=
Sono=Sono Motors|Sion
StreetScooter=Streetscooter
Hotzenblitz=Hotzenblitz vehicles
Mia=Mia electric
CityEL=
Karmann=
EDAG=
Schlörwagen=
Rometsch=
Weineck=
Benarrow=
Flocken=Flocken Elektrowagen
Hammel=
Automobili Pininfarina=Pininfarina Battista
Ford (Allemagne)=Ford Allemagne|Ford Europe|Ford Taunus
X-raid=
Gebhardt=
Magirus-Deutz=
Elektromote=
Amphicar=
Industrieverband Fahrzeugbau=
Protek=
Roding=
Donner=
Spatz=
Kreidler=
Fiberfab (Allemagne)=Fiberfab GmbH
Colani=
Lohner=
Siemens-Schuckert=
Heinkel=
Oettinger=
Mathis Hermès Simplex=
Keinath=
LUIS=""",
    "Royaume-Uni": """Alta=
Babs=
Bloodhound=
Blériot-Whippet=
Broadspeed=
Brunton=
Caparo=
DAX=
Eadon Green=
Foers=Ibex
Gibbs=
Golden Arrow=
Grinnall=
Guyson=
HM Vehicles=
Hustler=
Invacar=
Midas=
Minissima=
Mirage=
Opperman=
ProSport=
Ralt=
Rytecraft=
Speed of the Wind=
Talbot 105=
Tojeiro=
Theodore=
Thunderbolt=
Metrocab=MCW Metrocab
Grenville=
Climax=
JBW=JBW-Maserati
Nasamax=
Cosworth=
Embassy=
London Electrical Cab=
Rickman=
Bamby=
Microdot=
Lotus-Radford=
Lister-Jaguar=
Cooper-Bristol=
Aeon=
Kane-Pennington=
Talbot-Avenger=Talbot Avenger
Ford Consul Capri=
Ford Prefect=
Freight Rover=
Jaguar=SS Cars Ltd.|SS|Swallow Sidecar|SS Cars|SS Jaguar
Aston Martin=Aston Martin F1 Team|Aston Martin F1 Team (2021)|Aston
Lotus=Lotus Cars|Team Lotus|Lotus F1 Team
Bentley=
Rolls-Royce=Rolls-Royce Motor Cars|Rolls-Royce Limited|Rolls-Royce Motors
Land Rover=Range Rover
Rover=Rover Company|Rover Group|MG Rover Group|Rover-BRM
MG=MG marque|MG Motor|MG Car Company Limited|Morris Garages
Mini=Mini (2001-2006)|Austin Mini|Morris Mini
Austin-Healey=Austin Healey|Donald Healey Motor Company|Healey
Austin=Austin (automobile)|Austin (automobile) |Vanden Plas
Morris=
Triumph=
Standard=Standard Motor Company
Wolseley=Wolseley Motor Company
Riley=
Singer=Singer & Co
Sunbeam=Sunbeam-Talbot
Hillman=
Humber=
Talbot (Royaume-Uni)=Clément-Talbot
Chrysler (Royaume-Uni)=Chrysler UK|Chrysler Sunbeam|Talbot Sunbeam|Groupe Rootes
Vauxhall=
Bedford=
Alvis=Alvis Car and Engineering Company Ltd
Armstrong Siddeley=
Allard=
AC=AC Cars
Bristol=Bristol Cars
Daimler=Daimler Motor Company
Lanchester=Lanchester Motor Company
Lagonda=
Jensen=Jensen Motors
Jowett=
Frazer Nash=Frazer-Nash|Archibald Frazer-Nash
Lea-Francis=Lea Francis
HRG=HRG Engineering Company
Invicta=
Crossley=Crossley Motors
Railton=
Brough Superior=
Napier=
Vulcan=
Arrol-Johnston=
Argyll=
Morgan=
TVR=
Caterham=
Ginetta=
Marcos=
Reliant=
Bond=
Berkeley=Berkeley Cars
Gilbern=
Gordon-Keeble=
Peerless=
Elva=
Lister=
Lola=
Chevron=Chevron Cars Ltd
March=March Engineering
Cooper=Cooper Car Company|John Cooper
McLaren=McLaren Racing
Williams=Williams F1 Team
Brabham=Brabham Racing Organisation
Tyrrell=Tyrrell Racing
Arrows=Footwork|Footwork Racing
BRM=British Racing Motors
Vanwall=
ERA=English Racing Automobiles
Connaught=
HWM=
Hesketh=
Shadow=Shadow Racing Cars
Surtees=Surtees Racing Organisation
Hill=Embassy-Hill|Embassy Hill
Ensign=
Toleman=
Benetton=
Stewart=
BAR=British American Racing
Jaguar Racing=
Honda Racing=
Brawn=
Virgin=
Marussia=Manor Racing|Manor
Pacific=
Simtek=
Leyton House=Leyton House Racing
RAM=
Fittipaldi=
Wolf=Walter Wolf Racing
Penske=
Onyx=
Life=
Spice=
Radical=Radical Sportscars
Noble=
Ultima=Ultima Sports
Ascari=Ascari Cars
Westfield=Westfield Sportscars
Panther=Panther Westwinds
BAC=Briggs Automotive Company
Ariel=
GMA=Gordon Murray Automotive|Gordon Murray
Ineos=Ineos Automotive
LEVC=London EV Company|London Taxis International|Carbodies|Carbodies Limited
Bowler=Bowler Offroad
Arash=
Farbio=
GTM=GTM Cars
Tiger=Tiger Racing
Spectre=
Lightning=Lightning Car Company
Sinclair=Sinclair Research|Sinclair Vehicles Ltd
Peel=Peel Engineering Company
Trident=
Dutton=Dutton Cars
Tornado=
Fairthorpe=
Rochdale=
Turner=
Unipower=
Probe=
Clan=
Piper=
Ogle=
Warwick=
Paramount=
Nash-Healey=
Swallow=
Buckler=
Tornado Cars=
Leyland=British Leyland|British Leyland Motor Corporation|LDV
BMC=British Motor Corporation
Ford (Royaume-Uni)=Ford Royaume-Uni|M-Sport
David Brown=David Brown Automotive
Zenos=Zenos Cars
Prodrive=
TWR=Tom Walkinshaw Racing
McMurtry=
Melling=
Ronart=Ronart Cars
Evante=
Gibson=Gibson Technology|Zytek|Zytek Automotive|Reynard Motorsport|Reynard
ADA=ADA Engineering
Ecosse=
Ecurie Ecosse=
Keating=Keating Supercars
Strathcarron=
AEC=Associated Equipment Company
JCB=
Thrust=
Railton Special=
Bluebird=Campbell
Napier-Railton=Thomson & Taylor
Leyland Eight=
GKD=
Stimson=
Naylor=
Hooper=
Santler=
Star=
Swift=
Rudge=
Trojan=
BSA=
Calthorpe=
Bean=
Clyno=
Vale=
Squire=
Marendaz=
Lonsdale=
Scamp=
Ferguson=
Pilbeam=
Mallock=
Costin=
Tiga=
Nota=
Wells=
Watson=
Force India=
Racing Point=
Jordan=Jordan Grand Prix
Super Aguri=
Dome=
Lyncar=
Token=
Trojan F1=
Connew=
Healey=
Arrival=
Enfield=
Midland=
Nyobolt=""",
    "Suède": """Effyh=
Solon=
Volvo=Volvo Cars|Volvo Personvagnar
Saab=
Koenigsegg=
Polestar=
Scania-Vabis=Scania|Vabis
NEVS=
Uniti=
Thulin=
Jösse=Jösse Car
Tidaholm=
Kalmar=Kalmar Verkstad
Rengsjö=""",
    "Tchéquie": """Škoda=
Laurin & Klement=Laurin
Tatra=Nesselsdorfer Wagenbau-Fabriks-Gesellschaft|Nesselsdorf
Praga=
Aero=Aero Minor
Walter=Walter vehicles
Wikov=
Jawa=
Velorex=
Z (Zbrojovka)=Ceská Zbrojovka Brno|Zbrojovka|Z 
Avia=
MTX=Metalex
Kaipan=
Gordon (Tchéquie)=
Sodomka=
Praga Bohema=""",
    "Slovaquie": """K-1 Attack=K-1 vehicles
AeroMobil=
Klein Vision=Klein
BAZ=Trnavské automobilové závody""",
    "Espagne": """Hispano-Suiza=Hispano-Suiza T|Hispano-Suiza 1|Hispano-Suiza 2|La Hispano
Siata Española=Siata Ampurias|Siata Tarraco|Siata Turisa
Falcata=
FASA=
Fadisa=
Barreiros=
HRT=Hispania F1
Silence=
Hiriko=
Halcón=
SEAT=
Cupra=
Hispano-Suiza (Espagne)=La Hispano-Suiza, Fábrica de Automóviles, S.A.
Pegaso=
Santana=Santana Motor
Biscúter=Autonacional
Eucort=
Elizalde=
La Cuadra=
Hurtan=
Tauro=Tauro Sport Auto
Tramontana=Advanced Design Tramontana
GTA=GTA Motor
Aspid=
Castro=Castro vehicles
Uro=
Ebro=Ebro Véhicules Utilitaires
PTV=
Sava=
Nacional Pescara=
Ricart=
David=
Abadal=
IFR=
Campos=
Epsilon=
Dinalpin=
Authi=""",
    "Pays-Bas": """Witkar=
DAF=
Spyker=Spyker Cars
Donkervoort=
Pal-V=PAL-V
Vencer=
Lightyear=
Eysink=
Savage Rivale=Savage
Waaijenberg=Canta
Carver=
Burton=
NedCar=
Tonke=
Duesenberg (NL)=""",
    "Belgique": """Minerva=
Imperia=Impéria
FN=
Gillet=
Excelsior=
Nagant=
Métallurgique=
Germain=
Vivinus=
Pipe=Neckarsulmer-Pipe
Jamais contente=La Jamais contente|Camille Jenatzy
Edran=
Belga Rise=
Apal=
Miesse=
Dasse=
Ecurie Ecurie=""",
    "Autriche": """Steyr=
Puch=
Austro-Daimler=
Gräf & Stift=Gräf
KTM=
Red Bull=Red Bull Racing|Red Bull RB8
Magna=Magna Steyr
Tushek=Tushek&Spigel Supercars
Denzel=
Lohner-Porsche=
Siegfried Marcus=
Ledl=
Libelle=
Laurin (A)=
Perl=
Custoca=
Milan=""",
    "Suisse": """Felber=
Piëch=
Sam=Sam (Elektroauto)
Monteverdi=MBM|MBM vehicles
Rinspeed=
Sauber=BMW Sauber|Kick
Enzmann=
Martini=
Pic-Pic=
Dufaux=
Turicum=
Rapid=Rapid Holding
Sbarro=
Horlacher=Max Horlacher AG
Micro=Microlino|Micro Cars
Weber=
Twike=
Leblanc=
Spirit of=
Protoscar=Protoscar SA
nanoFlowcell=nanoFlowcell Holdings plc|QUANT
Mowag=
Ajax=
Martin=
Morand=
Soletta=
Fischer=
Cegga=
Saurer=
Isdera (CH)=""",
    "Pologne": """Syrenka=AMZ Syrenka
Gad=
Romet=
Leopard=
FSO=Fabryka Samochodów Osobowych|FIAT Polski|Polski Fiat|Polonez|FSO Polonez
FSM=Fabryka Samochodów Małolitrażowych
Syrena=
Arrinera=
CWS=Centralne Warsztaty Samochodowe
Mikrus=PZL Mielec
FSC Żuk=FSC Star|Żuk|Fabryka Samochodów Ciężarowych|Lublin|Daewoo Lublin|Intrall
Tarpan=Fabryka Samochodów Rolniczych|Honker
Izera=
Beskid=
Nysa=
PZInż=
Melex (PL)=
LS=
Ralf-Stetysz=
Smyk=""",
    "Hongrie": """Rába=
Csepel=
Weiss Manfréd=Weiss
Magomobil=
Alba Regia=
Surányi=
Antro=
MÁG=""",
    "Roumanie": """Dacia=
ARO=
Oltcit=
Malaxa=
Marta=
Lăstun=
Rocar=
Roman=
Persu=
Ford Craiova=Ford Romania""",
    "Russie": """Bercut=
Tenet=
VNIITE=
Lada=AvtoVAZ|VAZ|LADA|ВАЗ|Zhiguli|АО «Производство легковых автомобилей»|VAZInterService
GAZ=ГАЗ|GAZ Groupe|GAZelle
Volga=
Moskvitch=AZLK|Moskvich|Москвич
ZIL=Zavod Imeni Likhacheva|ZiS|ZIS|ЗИЛ
UAZ=Ulyanovsky Avtomobilny Zavod|УАЗ
IJ=Izhmash|IZh|Izh
NAMI=НАМИ
Aurus=
Marussia (route)=Marussia Motors
SMZ=SeAZ|СМЗ
KamAZ Oka=
TagAZ=
Derways=
Avtotor=
Russo-Balt=
Puzyryov=
L-1=
Doninvest=
Bilenkin=Bilenkin Classic Cars
Kombat=
Atom=
Amber=
Zetta=
Evolute=
YoMobil=Ё|Yo
KIM=
BR=BR Engineering
Avtokam=
Sollers=
Trekol=
MiG=""",
    "Ukraine": """Start=
ZAZ=Zaporozhets|ЗАЗ
LuAZ=ЛуАЗ
Bogdan=Bogdan group|Богдан
KhADI=université nationale d'automobile et des autoroutes de Kharkiv|ХАДИ|HADI""",
    "Biélorussie": """BelGee=
MAZ (sport)=""",
    "Serbie": """Zastava=Yugo""",
    "Croatie": """Rimac=Rimac Automobili
DOK-ING=""",
    "Slovénie": """Tomos=
IMV=Industrija Motornih Vozil
Robeta=
Bravia=""",
    "Bulgarie": """Bulgarrenault=
SIN=SIN Cars
Moskvitch Aleko=
Pirin-Fiat=""",
    "Grèce": """Korres=Korres (Engineering)
Namco=
Attica=
Neorion=
Theologou=
Enfield-Neorion=
Keraboss=""",
    "Portugal": """UMM=União Metalo-Mecânica
Sado=Entreposto
AGB=
Portaro=
Marlei=
Vinci=
Edfor=
Adamastor=
Alba=""",
    "Danemark": """Zenvo=
Ellert=
Hammelvognen=
Triangel=
Kewet=
Anglo-Dane=""",
    "Norvège": """Think=Think Global
Buddy=Buddy Electric|Buddy (quadricycle)
Troll=
Fresco=
Bjering=""",
    "Finlande": """Valmet=Valmet Automotive
Elcat=Elcat Electric Vehicles
Sisu=
Toroidion=
Wiima=
Korvensuu=
Finlandia=""",
    "Irlande": """DeLorean=Delorean|DMC
Shamrock=
TMC=
Alesbury=""",
    "Monaco": """Venturi (Monaco)=
Monte Carlo=""",
    "Lettonie": """RAF=Rīgas Autobusu Fabrika|РАФ
Ford-Vairogs=
Dzintara=
Leutner=
Dartz=""",
    "Lituanie": """Dakar (Lituanie)=""",
    "Estonie": """Estonia=
Nobe=Nobe Cars""",
    "Turquie": """Togg=
Anadol=Otosan
Devrim=TÜLOMSAŞ
Tofaş=
Etox=
Imza=
Diardi=
Onuk=""",
    "Chypre": """AMTC=""", "Islande": """""",
}
AUTRES = """Renault Peugeot Citroën Bugatti Ferrari Fiat Lancia Alfa Maserati Lamborghini Porsche Simca Alpine Matra Ligier Panhard Delahaye Delage Hotchkiss
Voisin Amilcar Salmson Gordini Talbot-Lago Minardi Osella Dallara AlphaTauri Toro Coloni Abarth DS De Dion-Bouton Hyundai Kia Ssangyong Genesis Ioniq Toyota Nissan
Honda Mazda Mitsubishi Subaru Suzuki Chevrolet Buick Cadillac Pontiac Dodge Plymouth Lincoln Holden Hennessey Haas Eagle Chaparral Nash Hudson Packard Tesla Chrysler Jeep
Audi-China""".split()


def norm_marques():
    noms, orgs = [], {}
    for pays, bloc in MARQUES.items():
        for l in bloc.split("\n"):
            if not l.strip():
                continue
            m, al = l.split("=", 1)
            m = m.strip()
            for a in {m, *[x for x in al.split("|") if x]}:
                orgs.setdefault(a, (m, pays))
                noms.append((a, m, pays))
    noms.sort(key=lambda x: -len(x[0]))
    return noms, orgs


NATV = re.compile(r"voiture|automobile$|modèle d.automobile|série de modèles d.automobile|camionnette|tout-terrain|véhicule électrique|"
                  r"modèle de véhicule|quadricycle|voiturette|monoplace|prototype|véhicule amphibie|utilitaire|microvoiture|concept", re.I)
NATX = re.compile(r"constructeur|marque|entreprise|écurie|être humain|liste|homonymie|championnat|moteur|plate-forme|type de|classe de|catégorie|"
                  r"bus|autocar|camion$|modèle de camion|moto|scooter|tracteur|blindé|combat|militaire|military|saison|course automobile|pays|film|jeu", re.I)


def charger():
    F = json.loads((RACINE / "data" / "inventaire" / "filets-europe.json").read_text(encoding="utf-8"))
    N = {k: v[0] for k, v in F["natures"].items()}
    O = F["organisations"]
    M = {m["qid"]: m for m in F["modeles"]}
    # Deuxième passage du robot Filets : fiches rattrapées, petites marques d'un seul modèle, pistes de photos.
    F2 = json.loads((RACINE / "data" / "inventaire" / "filets2-europe.json").read_text(encoding="utf-8"))
    N.update({k: v[0] for k, v in F2["natures"].items()})
    O.update(F2["organisations"])
    from tri_europe_main import MARQUES_CARTES, PHOTOS_TROUVEES
    for m in F2["modeles"]:
        if m["voiture"] or m["qid"] in MARQUES_CARTES:
            m["voiture"] = True
            M[m["qid"]] = m
    for q in PHOTOS_TROUVEES:
        if q in M:
            M[q]["image"] = True
    # Fiches que Wikidata n'a pas rendues au robot : on reprend l'inventaire.
    for f in (RACINE / "data" / "inventaire").glob("*.json"):
        if f.stem in ("france", "italie", "porsche", "filets-europe", "filets2-europe") or f.stem.startswith("delta"):
            continue
        for d in json.loads(f.read_text(encoding="utf-8")):
            if d["qid"] not in M:
                M[d["qid"]] = {"qid": d["qid"], "nom": d["nom"], "noms": {}, "desc": "", "nat": [], "orgs": [], "org_nom": d["marque"] or d["constructeur"],
                               "origine": [], "parents": d["parents"], "debut": d["debut"], "fin": d["fin"], "wiki": {k: d["wiki_" + k] for k in ("fr", "en") if d["wiki_" + k]},
                               "langues": d["langues"], "commons": "", "image": d["image"], "pays_inv": [f.stem], "voiture": True}
    noms, orgs = norm_marques()
    res = []
    for m in M.values():
        nats = [N.get(n, "") for n in m["nat"]]
        m["nats"] = nats
        ok = m["voiture"] or (any(NATV.search(n) for n in nats) and not any(NATX.search(n) for n in nats))
        if not ok:
            continue
        m["langues"] = max(m.get("langues", 0), len(m["wiki"]))
        m["max"] = max(m.get("long", {}).values(), default=0)
        n = m["nom"] or next(iter(m["wiki"].values()), "")
        m["nom"] = n
        on = [m["org_nom"]] if m.get("org_nom") else [O.get(o, [o])[0] for o in m["orgs"]]
        m["org_noms"] = on
        tr = None
        for x in (n, *m.get("noms", {}).values(), *m["wiki"].values()):
            tr = next(((mq, p) for a, mq, p in noms if x.lower().startswith(a.lower()) and not x[len(a):len(a) + 1].isalpha()), None)
            if tr:
                break
        premier = n.split(" ")[0] if n else ""
        if not tr:
            tr = next((orgs[o] for o in on if o in orgs), None)
            if tr and premier in AUTRES:
                tr = None
        m["marque"], m["pays"] = tr or ("", "")
        if m["qid"] in MARQUES_CARTES:
            m["marque"], m["modele"], m["pays"] = MARQUES_CARTES[m["qid"]]
            m["nom"] = f'{m["marque"]} {m["modele"]}' if m["modele"] != m["marque"] else m["marque"]
        res.append(m)
    return res, O


def niveau(m):
    """Photo libre et vrai article (règle d'Isaac du 30/12/2026)."""
    photo = m["image"] or (m.get("photos") or [0])[0] > 0 or (m.get("photos") or [0, 0])[1] > 0
    # Un vrai article : assez long en anglais, allemand ou français ; sinon présent dans au moins cinq langues.
    article = m["max"] >= 3000 or m["langues"] >= 5 or (m["langues"] >= 3 and m["max"] == 0)
    return ("P" if photo else "-") + ("A" if article else "-")


def deja():
    cartes = json.loads((RACINE / "data" / "cartes.json").read_text(encoding="utf-8"))
    ec = {l["qid"]: l for l in csv.DictReader((RACINE / "data" / "ecartees.csv").open(encoding="utf-8"))}
    return {c["wikidata"]: c["id"] for c in cartes if c.get("wikidata")}, ec, cartes


RAISON = {"R": "regroupé (famille, version ou doublon d'une carte)", "H": "hors sujet (pas une voiture de ce pays, ou pas une voiture)",
          "M": "modèle vendu surtout hors d'Europe et peu marquant", "X": "poids lourd, autobus ou véhicule militaire",
          "C": "concept peu documenté", "F": "monoplace qui ne remplit pas la règle du 30/12/2026", "P": "série d'un autre pays ou d'un autre lot (Ford, Japon, États-Unis, Inde…)"}
LOURD = re.compile(r"autobus|\bbus\b|autocar|trolley|modèle de camion|^camion$|camion|truck|blindé|véhicule de combat|militaire|military|tracteur|moto|engin|"
                   r"half-track|ambulance|moteur|bateau", re.I)
CONCEPT = re.compile(r"concept|prototype|show ?car|\bstudy\b|studie|\bvision\b|Vision Gran", re.I)


def trier():
    """Rend toutes les fiches du lot avec m["dec"] : "ajouter", ou un code de RAISON, ou "carte", "écartée", "sans photo", "sans article"."""
    from tri_europe_main import DECISIONS
    L, _ = charger()
    cartes, ec, _ = deja()
    L = [m for m in L if m["pays"]]
    for m in L:
        nats = " | ".join(m["nats"])
        e = ec.get(m["qid"])
        if m["qid"] in cartes:
            m["dec"] = "carte"
        elif "modele" in m:
            m["dec"] = "ajouter"
        elif e and e["categorie_raison"] not in ("autre marque", "autre série"):
            m["dec"] = "écartée"
        elif "A" not in niveau(m):
            m["dec"] = "sans article"
        elif "P" not in niveau(m):
            m["dec"] = "sans photo"
        elif LOURD.search(nats) and "camionnette" not in nats:
            m["dec"] = "X"
        elif (CONCEPT.search(m["nom"]) or CONCEPT.search(nats)) and m["langues"] < 3:
            m["dec"] = "C"
        else:
            m["dec"] = "ajouter"
    inconnus = []
    for mq, txt in DECISIONS.items():
        cible = [m for m in L if m["marque"] == mq]
        for ligne in filter(str.strip, txt.split("\n")):
            code, noms = ligne.split("|", 1)
            for n in noms.split(";"):
                n = n.strip().split("=")[-1] if "=Q" in n else n.strip()
                ok = [m for m in cible if n == "*" or m["qid"] == n or m["nom"] == n or m["nom"].lower() == f"{mq} {n}".lower()]
                for m in ok:
                    if code == "+":
                        m["dec"] = "ajouter"
                    elif m["dec"] == "ajouter" or code in "PF":
                        m["dec"] = code
                if not ok:
                    inconnus.append(f"{mq}: {n}")
    return L, inconnus
