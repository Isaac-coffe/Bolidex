"""Relecture à la main du lot Europe (Claude, IA, 30/12/2026) : ce qui n'aura PAS de carte, marque par marque.

Une ligne par motif : « code| modèle ; modèle… » (nom sans la marque, ou identifiant Wikidata quand le nom est double).
R = regroupé (famille qui a ses générations, version, doublon) ; H = hors sujet ; M = vendu seulement hors d'Europe et
peu marquant (Chine, Brésil, Inde) ; X = poids lourd, autobus, militaire ; C = concept peu documenté ; F = monoplace qui
ne remplit pas la règle d'Isaac du 30/12/2026 ; + = repêché (écarté à tort par le premier passage).
"""
DECISIONS = {}
DECISIONS["Mercedes-Benz"] = """
R| Brabus Bodo; Brabus Bullit; Brabus Rocket 900; Mercedes AMG SL 43; Mercedes Marco Polo; Mercedes S63 AMG; Mercedes-AMG C190; Mercedes-AMG E-Class; Mercedes-AMG G 65; Mercedes-AMG SL-Class; 500K Spezialroadster; C 117; C 63 AMG; C-Class All-Terrain; CL 63 AMG; CL 65 AMG; CLS 55 AMG; CLS 63 AMG; CLS Shooting Brake; Classe A; Classe B; Classe C; Classe CLA; Classe CLC; Classe CLK; Classe CLS; Classe E; Classe G; Classe GL; Classe GLE; Classe GLS; Classe S; Classe SL; Classe SLC; Classe SLK; Classe T; Classe V; Citan; Concept EQT; E 63 AMG; GLA; GLC; GLE 350; GLS 350; Heckflosse; ML; S 65 AMG; SL 63 AMG; SL 65 AMG Black Series; SL73 AMG; SLR McLaren 722 Edition; Sprinter; Sprinter (2006–2013); Sprinter (2018); Sprinter Classic; Type 109; Q117130805; Q23475064; Q67112091; Type 292; Q64568873; Type 461; Type 464; V 297; Viano; Vito; W 07; W 128; W 150; W 24; W06; W198; W207; W212 E63 AMG; W23; W251; X204; classe CL; ponton; 300; Mercedes-Maybach GLS
H| Monospaces Chrysler; Sterling Bullet; liste des modèles Mercedes-Benz; musée Mercedes-Benz de Stuttgart; S2000
X| Busscar «BusStar»; Lo 2000; MB700; Tourrider
C| F500 Mind
F| MGP W02; Mercedes AMG F1 W04; Mercedes-AMG F1 W14 E Performance
+| Benz Patent Motorwagen
"""
DECISIONS["Volkswagen"] = """
R| KdF Wagen; MAN TGE; VW Amarok I; Amarok II; VW Santana B2; Q10392361; Caddy; California; Golf; Golf R; Golf R32; Golf Variant; ID; ID.3 Neo; Jetta; Karmann-Ghia; Lupo GTI; Multivan; Passat; Passat Alltrack; Passat Variant; Passat R36; Polo; Polo G40; Race Touareg; Scirocco; Sharan; T2 electric; Tiguan; Tiguan Allspace; Tiguan X; Touareg; Touareg R50; Touran; Variant; e-Golf; e-up!; Transporter=Q719895
H| Beetle of José Mujica; Buggy; camper van; usine Volkswagen de Chattanooga; Tukan
M| Jetta VS5; Jetta VS7; Jetta VS8; VW Sagitar S; VW Tacqua; VW Tiguan L Pro; VW Voyage; 1600 Brasil; Ameo; Apollo; Bora (China); Gran Lavida; Gran Santana; ID. Aura L5; ID. Aura T6; ID. ERA 5S; ID. ERA 5X; ID. ERA 9X; ID. Era 8X; ID. UNYX 06; ID. Unyx 07; ID. Unyx 08; ID. Unyx 09; ID.6; Jetta König; Jetta Night; Jetta Pionier; Lamando; Lamando L; Lavida; Logus; Magotan; New Bora; New Santana; Passat Lingyu; Passat Pro; Phideon; Pointer; Polo Classic; Polo Playa; Polo Sedan; Sagitar; Santana 2000; Santana Quantum; Saveiro; Suran; Taigun; Talagon; Tarok; Tavendor; Tayron I; Tayron X; Tera; Teramont; Teramont X; Tharu; Q32860581; Viloran; Virtus; Voyage
X| Kommandeurswagen; Type 82 E
C| CrossBlue
"""
DECISIONS["Audi"] = """
R| 100; 200; 5000; 80; Q758735; A1 Sportback; A2 8Z; A3; A4; A4 allroad quattro; A5; A6; A7; A8; Coupé; Q2L e-tron; Q3; Q3 FJ Sportback; Q3 Sportback; Q5; Q5 GU Sportback; Q5 Sportback; Q6 e-tron Sportback; Q7; Q7 G8; Q758778; R8 LMS ultra; RSQ8; S et RS; S4 C4; S6 Plus; S7; S8 (D2); S8 D3; S8 D4; SQ5; SQ7; TT; TT RS; TTS; Q201894; e-tron Sportback; quattro A1
H| Museum mobile d'Ingolstadt; DKW F1
M| E5 Sportback; E7X; Q5 e-tron; Q6
"""
DECISIONS["BMW"] = """
R| 116; 123d; 1500; 1600; 1602; 1800; 1802; 2000; 2002; 2004; 316; 318; 635; 745h; 750; 850CSi; ActiveE; Alpina B3 Bi-Turbo; Concept 7 Series ActiveHybrid; E81; E82; E86; E88; E92; F45; M Roadster; Q796579; Q10423941; M3 CSL; M4; M5; M6 Cabrio; Série 1; Série 2 Gran Tourer; Série 3; Série 5; Série 6 Gran Coupé; Série 7; Série 8; Série 8 Gran Coupé; X1; X2; X3; X4; Q796778; X5 4.8i; X6; Q796783; Z4 M; i; i3; i5; i7; iX1; iX4; Touring
F| 269
H| Art car; Limousine du Premier ministre; Mygale FB02
M| F52; i3 (2022)
X| 325
"""
DECISIONS["Opel"] = """
R| Admiral A; Ascona; Ascona B 400; Astra; Astra TwinTop; Commodore; Corsa; Corsa Electric; Grandland A; Q580068; Kadett; Kadett City; Manta A; Meriva; Mokka; Omega; Rekord; Vectra; Zafira
H| Cadillac Catera; Chevrolet S-10 Blazer
"""
DECISIONS["Smart"] = "R| electric drive"
DECISIONS["Alpina"] = "R| Q60752835; B3 (F30); Q65083265; Q85741021; B5 (E60); Q60754060; Q60760177; Q60762629; Q60763277; Q2651134"
DECISIONS["Maybach"] = "R| 57; W 5 SG; Zeppelin DS 7; Zeppelin DS 8"
DECISIONS["Horch"] = "X| IFA P3; KFZ.15 Horch"
DECISIONS["NSU"] = "C| P10"
DECISIONS["DKW"] = "R| Sonderklasse 1001\nX| Munga"
DECISIONS["Auto Union"] = "H| Flèches d'Argent"
DECISIONS["Wanderer"] = "R| W245"
DECISIONS["Trabant"] = "R| Trabant; P50 et P60"
DECISIONS["Wartburg"] = "R| 312\n+| AWE Rennsportwagen"
DECISIONS["Barkas"] = "R| B 1000-1\nX| IFA P2M"
DECISIONS["Borgward"] = "R| Hansa 1500 Sportcoupé\n+| Borgward BX7"
DECISIONS["Goliath"] = "+| Goliath F400"
DECISIONS["Hanomag"] = "X| F-series; Garant/Kurier; Kurier"
DECISIONS["Maico"] = "R| Champion 400 H; ZF Champion"
DECISIONS["Messerschmitt"] = "R| Kabinenroller"
DECISIONS["Tempo"] = "H| Force Trax\nX| G 1200 / T 1200\n+| Tempo Matador"
DECISIONS["Wiesmann"] = "R| Category:Wiesmann MF5"
DECISIONS["ATS"] = "F| D2; D3; D5; HS1\nH| 100"
DECISIONS["Zakspeed"] = "F| 891"
DECISIONS["Pilot"] = "H| Tesla Autopilot"
DECISIONS["Spartan-V"] = "H| Spartan-V"
DECISIONS["StreetScooter"] = "+| StreetScooter Work"
DECISIONS["Jaguar"] = "R| R and SVR models; Q383827; XJ; XJR; Q965952\nH| Voiture du Premier ministre; SS-100-X\nF| R2; R4; R5"
DECISIONS["Aston Martin"] = "R| 1.5 litre; Lagonda Series 1; Lagonda Series 2; DPLM; RapidE; V12 Vantage; Vantage AMR; Vantage N24\nC| Lagonda Vignale; Rapide Bertone Jet 2+2\nH| Paul Jackman special\nF| AMR22; AMR24; AMR25; AMR26"
DECISIONS["Lotus"] = "R| 49B; 49C; 102B; 107B; 107C\nF| 16; 20; 22; 24; 32; 34; 35; 39; 41; 48; 59; 69; 76; 80; 81; 87; 92; 93T; 94T; 95T; 96T; 100T; 101; 102; 107; 109; E22; E23 Hybrid; T127; Q173330"
DECISIONS["Bentley"] = "R| Continental GT II; Continental GTC; Flying Spur II; S1 Continental; S2 Continental; Turbo RT; Thunderbolt\nC| Blizzard"
DECISIONS["Rolls-Royce"] = "H| John Lennon's psychedelic Rolls Royce\nR| Ghost I; Silver Spur"
DECISIONS["Land Rover"] = "X| 1/2 ton Lightweight; Perentie; Ranger Special Operations Vehicle\nR| Series I; Q1134042\nC| Range Rover SV Coupé"
DECISIONS["Rover"] = "H| Honda Quint; lunaire\nR| 200 Coupé"
DECISIONS["MG"] = "M| 7; GT; One; Roewe 350\nR| 1100/1300; motor MG3 I; MG3 II"
DECISIONS["Mini"] = "R| (MkI); R50; citadine"
DECISIONS["Austin"] = "R| 12/4 \"Low Loader\" Taxi; A90; A55 Cambridge; Innocenti A 40; Vanden Plas Princess 4 Litre Limousine\nH| J40\nX| K8; Champ"
DECISIONS["Morris"] = "R| 1100; LD Van; Oxford; Oxford Empire models"
DECISIONS["Triumph"] = "R| TR; TR7 Sprint"
DECISIONS["Standard"] = "H| Standard\nR| Vanguard Phase I; Vanguard Phase II; Vanguard Phase III; Vanguard Sportsman; Vanguard Vignale"
DECISIONS["Riley"] = "H| & Scott Mk III; & Scott Mk IIIC"
DECISIONS["Singer"] = "R| Gazelle VII; Vogue Series I - IV"
DECISIONS["Hillman"] = "R| Q1618799"
DECISIONS["Humber"] = "R| Sceptre Series I - II\nX| Heavy Utility Car"
DECISIONS["Vauxhall"] = "R| Astra; Belmont; Carlton"
DECISIONS["Bedford"] = "X| OY; TA; TL; type S\nH| Isuzu Fargo"
DECISIONS["AC"] = "H| Propulsion eBox; Propulsion tzero"
DECISIONS["Bristol"] = "R| 405"
DECISIONS["Daimler"] = "X| DK400\nR| Sovereign; New Fifteen; Thirty-Six Green Goddess"
DECISIONS["Caterham"] = "F| CT03"
DECISIONS["Ginetta"] = "R| Ginetta-Zytek 09S; Ginetta-Zytek GZ09S/2"
DECISIONS["TVR"] = "R| M-Series; S-Series; Tuscan; Wedges\nH| Q221825"
DECISIONS["Panther"] = "H| Panther; De Ville de Johnny Hallyday"
DECISIONS["Leyland"] = "R| British Leyland 18-22 (ADO71)/Ambassador/Princess\nX| B21; Landtrain"
DECISIONS["BMC"] = "R| Q26257523"
DECISIONS["LEVC"] = "M| L380"
# Écuries et petites marques britanniques. P = autre pays (nationalité officielle de l'écurie), à faire avec son lot.
DECISIONS["Arrows"] = "F| A3; A4; A5; A6; A7; A8; A9; A10; A11; A19; A20; A21; A22; A23; FA1; FA15; FA16; Footwork FA12; Footwork FA13; Footwork FA14"
DECISIONS["BAR"] = "F| PR01; 003; 005; 007"
DECISIONS["BRM"] = "F| P48; P67; P126; P133; P138; P139; P180; P201; P207"
# Toutes les Benetton au Royaume-Uni (décision d'Isaac du 30/12/2026).
DECISIONS["Benetton"] = "F| B188; B196; B200"
DECISIONS["Brabham"] = "F| BT2; BT10; BT11; BT18; BT21; BT22; BT23; BT25; BT30; BT34; BT37; BT42; BT45; BT48; BT56; BT58; BT60Y"
DECISIONS["Connaught"] = "F| A; Type C"
DECISIONS["Alta"] = "F| F2; GP"
DECISIONS["JBW"] = "F| JBW-Maserati"
DECISIONS["Cooper"] = "F| T23; T40; T55; T59; T66; T72; T73; T77; T79; T86"
DECISIONS["Chevron"] = "F| B24; B34"
DECISIONS["Dome"] = "P| F105; F110; Jiotto Caspita; RC82; S101; S102; Toyota 85C; Zero"
DECISIONS["Super Aguri"] = "P| SA05; SA06; SA07; SA08A"
DECISIONS["Fittipaldi"] = "P| Copersucar FD01; EF7; F5; F8C; F8"
DECISIONS["Force India"] = "P| VJM01; VJM02; VJM03; VJM04; VJM05; VJM06; VJM07; VJM08; VJM09; VJM10; VJM11"
DECISIONS["Penske"] = "P| PC-23; PC1; PC3; PC4"
DECISIONS["Theodore"] = "P| N183; TR1; TY01; TY02"
DECISIONS["Wolf"] = "H| Interim Fast Attack Vehicle\nP| WR1; WR5; WR7"
DECISIONS["Swift"] = "P| DB2"
DECISIONS["Ford (Royaume-Uni)"] = "P| *"
DECISIONS["Ford (Allemagne)"] = "P| *"
DECISIONS["Ford Consul Capri"] = "P| *"
DECISIONS["Ford Prefect"] = "P| *"
DECISIONS["Racing Point"] = "F| RP19"
DECISIONS["Hesketh"] = "F| 308C; 308D; 308E"
DECISIONS["Hill"] = "H| aide au démarrage en côte"
DECISIONS["Jordan"] = "F| 192; 193; 195; 196; 197; EJ10; EJ11; EJ12; EJ14; EJ15"
DECISIONS["Leyton House"] = "F| CG911"
DECISIONS["Lola"] = "F| T102; T370; T400; T900; T88/00; T89/00; T94/00; T95/00; T93/30; T95/30; LC88; LC89; THL1; THL2; FN06; B03/51; B02/50; B99/50"
DECISIONS["March"] = "F| 693; 711; 721; 721X; 722; 731; 732; 741; 742; 781; 782; 811; 821; CG891\nR| 84C; 86C\nP| Nissan R86V"
DECISIONS["McLaren"] = "F| M5A; M9A; M10; M14A; M15; M21; M22; M24; M28; M29; M30; MP4-9; MP4-10; MP4-11; MP4-18; MP4-21; MP4-28; MP4-29; MP4-30; MP4-31; MCL32; MCL33; MCL34; MCL35; MCL36; MCL60\nR| 570GT; 620R; 788HS; GTS; MP4-1C; MP4-17D; MP4/5B"
DECISIONS["Marussia"] = "F| MR01; MR02"
DECISIONS["Virgin"] = "F| MVR-02"
DECISIONS["Pacific"] = "F| PR02"
DECISIONS["RAM"] = "P| Dodge Ram; Ram 1500 TRX; Ram 1500; Ram Dakota; Ram Heavy Duty; Ram Pickup; Ram ProMaster; Ram Rampage\nF| March 01; 02"
DECISIONS["Simtek"] = "F| S951"
DECISIONS["Shadow"] = "F| DN1; DN3; DN6; DN7; DN9; DN11"
DECISIONS["Stewart"] = "F| SF02"
DECISIONS["Surtees"] = "F| TS9; TS14; TS16; TS20"
DECISIONS["Toleman"] = "F| TG183"
DECISIONS["Tyrrell"] = "F| 004; 009; 010; 012; 014; 015; 017; 018; 020; 020C; 021; 022; 023; 024; 025; 026; DG016"
DECISIONS["Williams"] = "F| FW; FW04; FW05; FW12; FW20; FW21; FW22; FW27; FW28; FW29; FW30; FW31; FW32; FW33; FW35; FW36; FW37; FW38; FW40; FW41; FW42; FW43; FW43B; FW44; FW45; FW46; FW47; FW48; JPH1\nR| FW08B; FW08C; FW11B; FW13B"
DECISIONS["Tiga"] = "R| GC287; GC288; GC289"
DECISIONS["Tornado"] = "H| Tornado Intercept Vehicle; Intercept Vehicle"
DECISIONS["Mirage"] = "R| (race car)"
DECISIONS["Freight Rover"] = "R| *"
DECISIONS["Chrysler (Royaume-Uni)"] = "R| Rootes Arrow"
# Autres pays
DECISIONS["Red Bull"] = "F| RB2; RB3; RB4; RB11"
DECISIONS["Steyr"] = "X| 90 series"
DECISIONS["Magna"] = "H| KSU Gazal-1"
DECISIONS["BelGee"] = "M| S50; X50"
DECISIONS["Cupra"] = "R| Ateca; León"
DECISIONS["Ebro"] = "X| F100"
DECISIONS["FASA"] = "R| *"
DECISIONS["HRT"] = "F| Hispania F111; Hispania F112"
DECISIONS["Hispano-Suiza"] = "R| La Hispano Tipo 24"
DECISIONS["Pegaso"] = "X| Troner\nR| Z 102 \"Cupula\""
DECISIONS["Uro"] = "X| *"
DECISIONS["SEAT"] = "R| Ibiza; León; Seat Altea Freetrack; Seat Altea Prototipo; Seat Altea XL; Seat Toledo; Seat 600 Formichetta\n+| SEAT Minimo"
DECISIONS["Sisu"] = "X| *"
DECISIONS["Csepel"] = "X| *"
DECISIONS["DAF"] = "X| F241 series\n+| Leyland DAF 200-400"
DECISIONS["FSC Żuk"] = "X| FSC Lublin-51"
DECISIONS["FSO"] = "R| Fiat Polski 127P; Fiat Polski 132P"
DECISIONS["UMM"] = "R| Alter 2000"
DECISIONS["Dacia"] = "R| Duster; Logan; Logan MCV; Sandero"
DECISIONS["Ford Craiova"] = "P| *"
DECISIONS["Avtotor"] = "H| *"
DECISIONS["Derways"] = "H| Lifan 320; Lifan 520; Lifan 620"
DECISIONS["GAZ"] = "X| GAZ-55; GAZ-64; GAZ-67; GAZ-46\nR| GAZelle-Business\n+| GAZ-21"
DECISIONS["Volga"] = "M| *"
DECISIONS["Tenet"] = "M| *"
DECISIONS["Lada"] = "R| 112 Coupe; 21099; ВАЗ-21099; VAZ-2102; VAZ-2104; VAZ-2105; VAZ-210934; Kalina Sport; Niva 2131; ВАЗ-2123; Revolution 3\n+| ВАЗ-2802"
DECISIONS["Moskvitch"] = "H| JAC Jiayue X4\nR| 407/403; Moskvich 423; Moskvich 426; Moskvich 427; Moskvich-2138; Moskvich 2137; Moskvich-2335; Moskwicz 433/434"
DECISIONS["TagAZ"] = "H| JAC Tongyue"
DECISIONS["UAZ"] = "R| UAZ-31512\nX| Jaguar"
DECISIONS["ZIL"] = "X| 9P138 Grad-1; BAV 485; ZIL-2906; ZIL-4906\nR| ZIL-117; ZIL-41045"
DECISIONS["Zastava"] = "X| NTV"
DECISIONS["Martin"] = "H| *"
DECISIONS["Spirit of"] = "P| *"
DECISIONS["Sauber"] = "F| BMW Sauber C29; BMW Sauber F1.06; BMW Sauber F1.07; BMW Sauber F1.09; Kick Sauber C45; C13; C14; C15; C16; C17; C18; C19; C21; C22; C23; C24; C30; C32; C33; C34; C35; C36; C37; C44"
DECISIONS["Monteverdi"] = "R| 375 S Fissore; 375 S Frua"
DECISIONS["Koenigsegg"] = "R| Agera S; CCXR Trevita"
DECISIONS["Saab"] = "R| Q122923662; 9-3 Sport-Hatch; 9-3X; Saab-Valmet Horizon\nH| musée Saab"
DECISIONS["Scania-Vabis"] = "X| *"
DECISIONS["Volvo"] = "R| 460; 700 Series; S40/V40; Q2065397; Q9369131; Q3563060; P1800 ES; PV4\nM| EM90; XC70 (2025)\nX| Brage; C303; F4; F85; L3314; LV4; LV60-series; LV66-series; LV71-series; LV76-series; LV81-series; Longnose; Roundnose; Sharpnose; Snabbe; VN"
DECISIONS["Aero"] = "H| Willys Aero; voiture à air comprimé; voiture à moteur d'avion"
DECISIONS["Praga"] = "X| T; AV"
DECISIONS["Tatra"] = "X| NW First Truck; 22; 92; V809 in the Technical Museum Tatra"
DECISIONS["Z (Zbrojovka)"] = "H| Omega"
DECISIONS["Walter"] = "H| *"
DECISIONS["Škoda"] = "R| Q10403322; Q10404225; 105; 1201; 1202; Fabia; Fabia Rally2 evo; Octavia; Praktik; Superb\nH| musée Škoda\nM| Kamiq (Chine); Kamiq GT; Kodiaq GT; Kushaq; Kylaq; Slavia; Q392036\n+| Škoda 1203; Skoda Pickup"
DECISIONS["Anadol"] = "R| A1"
DECISIONS["Bogdan"] = "R| Bogdan-2312"
DECISIONS["LuAZ"] = "X| LuAZ-967"
DECISIONS["ZAZ"] = "H| Forza\nR| 1105; ZAZ-11055; ZAZ-1102 Tavria Nova; ZAZ-966; ZAZ-969"
# Ajouts du deuxième passage
DECISIONS["GAZ"] += "\nR| Tchaïka"
DECISIONS["BMW"] += "\nR| Z"
DECISIONS["Volvo"] += "\nX| L340"
DECISIONS["Lotus"] += "\nF| 27"
DECISIONS["SEAT"] += "\nR| Q25380969"
DECISIONS["Fittipaldi"] += "\nP| FD04"
DECISIONS["Rolls-Royce"] += "\nR| Q26161035"
DECISIONS["GAZ"] += "\nR| Q16635175"
DECISIONS["Mini"] += "\nR| Q125931910"
DECISIONS["Pal-V"] = "R| *"
DECISIONS["AeroMobil"] = "R| *"
DECISIONS["Panther"] += "\nH| Panther 6"
DECISIONS["Mini"] += "\nR| Q10322510"
DECISIONS["Unipower"] = "+| Unipower"
DECISIONS["Carver"] = "+| Carver One"
DECISIONS["Lyncar"] = "+| Lyncar 006"
DECISIONS["TVR"] += "\nR| Tuscan V8"
# Marques d'un seul modèle marquant, que Wikidata décrit comme « constructeur » : la fiche de la marque sert de départ.
# Le robot Données y lirait les chiffres de l'entreprise : ces cartes sont remplies par la recherche de Claude.
MARQUES_CARTES = {
    "Q861187": ('Gordon-Keeble', 'GK1', 'Royaume-Uni'),
    "Q173093": ('Vanwall', 'VW5', 'Royaume-Uni'),
    "Q1129856": ('HRG', '1500', 'Royaume-Uni'),
    "Q1178340": ('Davrian', 'Imp', 'Royaume-Uni'),
    "Q1393391": ('Fairthorpe', 'Electron', 'Royaume-Uni'),
    "Q1626052": ('Squire', '1½ Litre', 'Royaume-Uni'),
    "Q1737682": ('Trident', 'Clipper', 'Royaume-Uni'),
    "Q2127679": ('Railton', 'Eight', 'Royaume-Uni'),
    "Q2461355": ('Turner', '950 Sports', 'Royaume-Uni'),
    "Q677147": ('Vale', 'Special', 'Royaume-Uni'),
    "Q731862": ('Elva', 'Courier', 'Royaume-Uni'),
    "Q778103": ('Clyno', '10.8 HP', 'Royaume-Uni'),
    "Q812961": ('Bean', '11.9 HP', 'Royaume-Uni'),
    "Q842941": ('Trojan', 'Utility Car', 'Royaume-Uni'),
    "Q1484191": ('GN', 'Cyclecar', 'Royaume-Uni'),
    "Q384559": ('Africar', 'Africar', 'Royaume-Uni'),
    "Q1381513": ('Evante', '140 TC', 'Royaume-Uni'),
    "Q861164": ('Peerless', 'GT', 'Royaume-Uni'),
    "Q738226": ('Asquith', 'Shire', 'Royaume-Uni'),
    "Q15682762": ('Barkas', 'V 901/2', 'Allemagne'),
    "Q2025040": ('Opel', 'RAK.1', 'Allemagne'),
    "Q568675": ('YES!', 'Roadster', 'Allemagne'),
    "Q469739": ('Loremo', 'LS', 'Allemagne'),
    "Q2293556": ('Slaby-Beringer', 'Elektrowagen', 'Allemagne'),
    "Q121665": ('AFM', 'AFM (1948)', 'Allemagne'),
    "Q1017103": ('Burton', 'Burton', 'Pays-Bas'),
    "Q1814703": ('Minerva', 'AF', 'Belgique'),
    "Q787624": ('Imperia', 'TA-8', 'Belgique'),
    "Q1389299": ('FN', '1400', 'Belgique'),
    "Q665239": ('Enzmann', '506', 'Suisse'),
    "Q2460695": ('Turicum', 'D1', 'Suisse'),
    "Q3705643": ('Denzel', '1300', 'Autriche'),
    "Q866278": ('Biscúter', 'Série 100', 'Espagne'),
    "Q1328397": ('Hurtan', 'Albaycín', 'Espagne'),
    "Q1328368": ('Nacional Pescara', '8 cylindres', 'Espagne'),
    "Q1130027": ('PTV', '250', 'Espagne'),
    "Q1462357": ('FSO', 'Warszawa', 'Pologne'),
    "Q1578308": ('Syrena', 'Syrena 100 à 105', 'Pologne'),
    "Q1390910": ('Ralf-Stetysz', 'Type TA', 'Pologne'),
    "Q1162255": ('Portaro', 'Portaro 4x4', 'Portugal'),
    "Q2276716": ('Shamrock', 'Shamrock', 'Irlande'),
    "Q1003606": ('Bulgaralpine', 'A110', 'Bulgarie'),
    "Q433446": ('Alta (Grèce)', 'A200', 'Grèce'),
}
# Modèles « sans photo » pour lesquels Claude a trouvé une piste de photo du bon modèle dans Commons (à confirmer par le robot Photos).
PHOTOS_TROUVEES = {"Q109041924", "Q110605406", "Q111211823", "Q112228310", "Q113903824", "Q114608124", "Q1272638", "Q120727395", "Q121742722", "Q130302222", "Q130377212", "Q131675980", "Q131676078", "Q131701748", "Q131926753", "Q132132490", "Q133269933", "Q135486787", "Q135581043", "Q136412299", "Q138012421", "Q138807868", "Q141104102", "Q141777991", "Q15110335", "Q1512177", "Q1551406", "Q1620671", "Q1628027", "Q1786491", "Q18616394", "Q1878770", "Q2016171", "Q2396175", "Q2669721", "Q4051558", "Q3012105", "Q30765694", "Q30637241", "Q31839430", "Q3372992", "Q3882848", "Q41815127", "Q56297698", "Q56316776", "Q60762726", "Q60982766", "Q7408947", "Q760902", "Q818447", "Q85859635", "Q87897308", "Q908987", "Q908991", "Q908994", "Q7045749", "Q97367279", "Q5205522"}
