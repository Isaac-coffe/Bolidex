"""Corrections à la main du classement Europe (Claude, IA, 02/01/2027), après relecture de chaque série.

Une ligne = « catégorie/carrosserie/course/énergie : modèle ; modèle… ». « . » = garder le premier passage.
Énergie : E essence, D diesel, H hybride, L électrique, V vapeur ; « E+H » = les deux, la première est la principale.
"""
TEXTE = """
## bmw
./././E : 1M Coupé ; Isetta ; XM
./././L : i3 (2013) ; Gina
Avant-guerre/Coupé : 327
Avant-guerre/Roadster : 328 ; 319 ; 329
Avant-guerre/Berline : 321 ; 3/15 ; 3/20 ; 309
Avant-guerre/Fourgon : F 76 (triporteur)
Berline/Coupé : 2000 GL
Citadine/Citadine : Isetta ; i3 (2013) ; Série 1 (F20) ; Série 1 (F40) ; Série 1 (F70) ; Série 3 Compact ; Série 1 (E87)
Berline/Berline : Série 2 Gran Coupé ; Série 2 Gran Coupé (F74) ; Série 6 Gran Turismo ; 531 ; M3 (E90)
Sportive/Coupé : 1M Coupé ; M3 (E30) ; M3 (E36) ; M3 (E46) ; M635CSi ; M1 ; M8 ; 700
Citadine/Berline : 700
Sportive/Berline : M3 (G80) ; M3 (E90) ; M5 (E28) ; M5 (E34) ; M5 (G90) ; M5 (E39) ; M5 (F10) ; M5 E60/E61
Sportive/Roadster : 507 ; Skytop
Supercar/Coupé : M1
Sportive/Coupé/./H : i8
Grand tourisme/Coupé : 3200 CS ; Série 6 (F12) ; Série 8 II ; Série 8 (E31) ; M8 ; 2.5 CS à 3.0 CSL (E9)
Monospace/Monospace : Série 2 Active Tourer ; Série 2 Active Tourer II
SUV/SUV/./E+D : X1 (E84) ; X1 (F48) ; X3 (F25) ; X3 (E83) ; X3 (G01) ; X5 (F15) ; X5 (G05) ; X5 (E53) ; X7 ; X4 (F26) ; X4 II ; X6 (E71) ; X6 (F16) ; X6 (G06) ; X2 (F39) ; X1 (U11)
SUV/SUV/./H : XM
SUV/SUV/./L : iX3 (G08) ; iX ; iX3 (NA5)
Course/Coupé/GT/Endurance : M4 DTM ; M3 DTM ; M6 GT3 ; M3 GT2 ; M8 GTE ; Z4 GT3 ; Z4 GTE
Course/Barquette/GT/Endurance : V12 LM ; GTP
Course/Barquette/Record/. : H2R
Course/SUV/Rallye-raid : X3CC
Course/Monoplace/. : Brutus ; HH
Concept/Coupé : Turbo ; Concept CS ; Garmisch ; Spicup by Bertone ; Vision M Next ; Nazca C2 ; Z9
Concept/Roadster : Gina ; Vision ConnectedDrive
Concept/Citadine/./L : E1
Concept/Berline : i Vision Dee
## mercedesbenz
Avant-guerre/Roadster : SSK ; SSKL ; Typ S ; 150 (W30) ; 28/95 PS ; Simplex ; 35 HP
Avant-guerre/Voiturette : Benz Velo ; Benz Victoria ; Benz Ideal ; Benz Patent Motorwagen ; Benz Patent-Motorwagen Number 3 ; Benz Parsifal
Avant-guerre/Berline : 130 ; 260 D ; 230 (W143) ; 230 (W153) ; 320 (W142) ; 170 V (W136) ; 170 H (W28) ; W 10 ; 15/70/100 PS
Avant-guerre/Berline/./D : 260 D
Avant-guerre/Cabriolet : 500 K (W29) ; 540 K (W24)
Avant-guerre/Tout-terrain : G4 (W31)
Course/. : Benz Prinz-Heinrich-Wagen ; Benz Tropfenwagen ; Grand-Prix
Course/Monoplace/. : Benz Tropfenwagen ; Grand-Prix ; W25 ; W125 ; W154 ; W165 ; Targa Florio 2 litres
Course/Monoplace/Record : T80 ; W125 Rekordwagen ; Blitzen Benz
Course/Coupé/GT/Endurance : 300 SL (W194) ; CLK LM ; CLR ; CLK DTM ; Classe C DTM (W203) ; Classe C DTM (W204) ; 190 E DTM (W201) ; Classe C DTM (W202) ; 300SEL 6.8
Sportive/Berline : 500E ; Brabus E V12 ; Brabus Rocket ; HWA Evo ; AMG GT 4 portes ; AMG C 590
Concept/Citadine/./. : Necar 5
Citadine/Citadine : Classe A (W168) ; Classe A (W169) ; Classe A (W176) ; Classe A (W177) ; F-Cell
Monospace/Monospace : Classe B (W246) ; Classe B (W245) ; Classe B (W247) ; Vaneo ; Classe R ; VLE ; EQV
Monospace/Monospace/./L : EQV ; VLE
Berline/Berline : CLS (C218) ; CLS (C219) ; CLS (C257) ; Classe E (W213) ; Classe S (W222) ; Classe S (W221) ; CLA (C178) ; EQS
Berline/Berline/./E : Classe S (W116)
Grand tourisme/Coupé : Classe S Coupé (C140) ; Classe S Coupé (C217) ; Classe E Coupé (C207) ; Classe E Coupé (C238) ; 300 S (W188) ; CLK (C208)
Sportive/Coupé : CL 203
Sportive/Roadster : 190 SL ; SL « Pagode » (W113) ; SLK (R170) ; AMG PureSpeed ; AMG SL (R232) ; SL (R107)
Sportive/Coupé/./. : 300 SL
Supercar/Coupé : SLR McLaren ; SLS AMG ; CLK GTR ; AMG Project One ; C112
Supercar/Coupé/./H : AMG Project One
Supercar/Coupé/./E : SLS AMG ; SLR McLaren
SUV/SUV/./E+D : GL (X164) ; GL (X166) ; GLS (X167) ; Classe GLK ; Classe GLB ; GLB (X244) ; GLA (X156) ; GLA (H247) ; ML (W163) ; ML (W164) ; ML et GLE (W166) ; GLC (X253) ; GLC (X254)
SUV/Tout-terrain/./E+D : Classe G (W460) ; Classe G (W463)
SUV/Tout-terrain/./E : AMG G 63 6x6
SUV/SUV/./L : EQA ; EQB ; EQC ; EQE SUV ; EQS SUV ; Classe GLC EQ Technology ; AMG GT SUV
Concept/Tout-terrain/./L : Concept EQG
Utilitaire/Fourgon/./E+D : Vito (W447) ; Vito (W639) ; Vito (W638) ; Citan (W415) ; Citan (W420) ; Sprinter (W901/W905) ; Sprinter (W906) ; MB100
Utilitaire/Fourgon/./D : Sprinter (W907)
Utilitaire/Pick-up/./D : Classe X
Concept/Berline : F100 ; F 800 Style ; F700 ; Auto 2000 ; Vision EQXX
Concept/Coupé : C111 ; C112 ; AMG Vision Gran Turismo ; Vision CLS ; Bionic
Concept/Berline/./. : Vision CLS
Concept/Citadine/./. : NAFA ; Bionic
Concept/Monoplace/./L : Vision EQ Silver Arrow
Concept/Monospace : BlueZERO
## audi
Avant-guerre/Berline : 920 ; Front ; Type R Imperator ; Type M
Avant-guerre/Roadster : 225
Berline/Berline : A6 C4 ; 100 (C4) ; A4 B7 ; 80 B2 ; 80 B3 ; 100 (C1) ; RS7
Sportive/Break : RS2 ; RS4 ; RS6
Sportive/Berline : S3 ; S4 ; S6 ; S8 ; RS7 ; RS3
Sportive/Citadine : S1 ; RS3
Sportive/Coupé : Quattro ; Sport quattro ; RS5
Sportive/Cabriolet/./. : Cabriolet
Sportive/Berline/./L : e-tron GT
Citadine/Citadine : A3 8L ; A3 8P ; A3 8V ; A3 8Y ; 50
Citadine/Citadine/./. : A2
Citadine/Citadine/./L : A2 e-tron
Berline/Break : A6 Allroad Quattro
Supercar/Coupé : R8 42 ; R8 4S
Supercar/Coupé/./H : Nuvolari
SUV/SUV/./E+D : Q3 III ; Q5 8R ; Q5 FY ; Q5 GU ; Q7 4M ; Q7 4L ; Q9 ; Q8
SUV/SUV/./L : e-tron
Course/Prototype/GT/Endurance/H : PB18 e-tron
Concept/Coupé/./L : PB18 e-tron
Concept/Coupé : Nuvolari Quattro ; Prologue ; Le Mans Quattro ; Quattro concept ; R8 Le Mans Concept ; RSQ ; Rosemeyer ; Avus Quattro
Concept/Coupé/./. : Avus Quattro
Concept/Berline : Aicon ; Forschungsauto
Concept/Berline/./L : Aicon
Concept/SUV/./L : Elaine
Concept/Citadine : Sportback concept ; Roadjet
Course/Coupé/GT/Endurance : A5 DTM ; 90 quattro IMSA GTO ; R8 LMS GT4
Course/Berline/GT/Endurance : 200 quattro Trans-Am ; V8 quattro DTM ; A4 DTM ; RS 3 LMS TCR
Course/Barquette/GT/Endurance/D : R10 TDI ; R15 TDI
Course/Barquette/GT/Endurance/D+H : R18
Course/Monoplace/Formule 1/H : R26
Course/Coupé/Rallye : Sport quattro E2 ; quattro A1 & A2
Course/SUV/Rallye-raid/H : RS Q e-tron
## volkswagen
Avant-guerre/Berline : Volksrod
Berline/Berline : Passat II ; CC
Citadine/Berline : Coccinelle ; New Beetle ; Coccinelle III
Citadine/Citadine : Golf I ; Golf II ; Golf III ; Golf IV ; Golf V ; Golf VI ; Golf VII ; Golf VIII ; Citi Golf ; Gol ; Brasilia ; Fox ; C-Trek
Citadine/Citadine/./L : ID.3 ; ID. Polo
Monospace/Monospace : Golf Plus ; Touran I ; Touran II ; Sharan I ; Sharan II
Sportive/Coupé : Type 34 ; Corrado ; Karmann Ghia ; SP2
Sportive/Cabriolet : Eos ; Golf Cabriolet ; Type 14A
Sportive/Roadster : Country Buggy
Curiosité/Tout-terrain : Schwimmwagen ; Kübelwagen ; 181 ; Country Buggy
Citadine/Coupé/./H : XL1
Concept/Coupé/./. : XL Sport Concept ; Ecoracer ; W12 ; Iroc
Concept/Coupé/./E : XL Sport Concept
Concept/Citadine : Futura ; Auto 2000 ; ARVW ; EA 48
Concept/Prototype/Record/D : ARVW
Concept/Berline : Concept D
Concept/Berline/./L : ID. Vizzion ; I.D. Concept
Concept/Citadine/./L : I.D. Concept
Concept/SUV/./L : I.D. Crozz ; ID. Life
Concept/Roadster/./L : ID. Buggy
Concept/Monospace/./L : Budd-e ; Milano
Concept/Monospace : Microbus Concept
Course/Barquette/Record/L : I.D. R Pikes Peak
Course/Citadine/Rallye/E : Polo GTI R5 ; Polo R WRC
Course/Coupé/Rallye/E : Golf GTI G60
Course/SUV/Rallye-raid/D : Race Touareg 2 ; Race Touareg 3
Concept/Tout-terrain : Tarek
SUV/SUV/./E+D : Tiguan I ; Tiguan II ; Tiguan III ; Touareg I ; Touareg II ; Touareg III
Utilitaire/Fourgon/./E+D : Caddy Typ 2K ; Caddy Typ 9K ; Caddy V ; Crafter ; LT ; Transporter T6 ; T7
Utilitaire/Pick-up : Caddy Typ 14 ; Caddy Typ 9U
Utilitaire/Fourgon/./E : Combi T1 ; Type 2 (T2) ; Samba
## opel
Avant-guerre/Berline : 1,2 L ; Kadett (1936) ; P4 ; 15/60 PS
Avant-guerre/Voiturette : Patentmotorwagen "Système Lutzmann" ; 4 PS ; 4/8 PS
Avant-guerre/Roadster : 5/12 PS ; Moonlight Roadster
Course/Monoplace/. : 12,3-Liter-Rennwagen ; Grand Prix Rennwagen
Course/Monoplace/Record : RAK.1 ; RAK2
Berline/Berline : Commodore A ; Rekord P1 ; Olympia A
Grand tourisme/Coupé : Monza
Sportive/Berline : Omega Evo 500
Citadine/Citadine : Kadett D ; Kadett E ; Astra F ; Astra G ; Astra H ; Astra J ; Astra K ; Astra L ; Corsa B
Citadine/Citadine/./L : Ampera-e ; Rocks-e
Berline/Berline/./H : Ampera
SUV/SUV/./L : HydroGen4
Berline/Break : Signum
Sportive/Coupé : Tigra
Sportive/Cabriolet : Cascada ; Tigra TwinTop
Monospace/Monospace : Agila ; Meriva B
SUV/Tout-terrain/./E+D : Frontera (1991) ; Monterey
Concept/Citadine : Flextreme ; Maxx ; Slalom ; Trixx ; Junior ; Twin
Concept/SUV/./L : GT X Experimental
Concept/Berline : Insignia Concept (2003) ; Tech 1 ; Flextreme GT/E ; Vectra GTS V8
Concept/Monoplace/./L : RAK e
Concept/Coupé/./L : Manta Electric
Course/Coupé/Rallye : Ascona 400 ; Manta 400
Course/Citadine/Rallye : Corsa Rally4 ; Adam R2
Sportive/Citadine : Astra X-Treme
Utilitaire/Fourgon/./E+D : Combo ; Arena ; Movano ; Vivaro
## smart
Citadine/Citadine/./E : Fortwo
SUV/SUV/./L+H : Hashtag 5
Berline/Berline/./H : #6
SUV/SUV/./L : 1 ; Hashtag 3
## alpina
Sportive/Berline : B10 ; B10 Bi-Turbo ; B12 ; B7 Turbo (E12) ; B9 ; B3 S ; B5 ; B7 ; B8 (2021) ; B8 (E36)
Sportive/Berline/./D : D10 ; D3 ; D5
Sportive/Coupé/./D : D4
Sportive/Coupé : B4 ; B3
SUV/SUV/./D : XD3 ; XD4
SUV/SUV/./E : XB7
Course/Coupé/GT/Endurance : B6 GT3
## mini
Citadine/Citadine/./L : Electric ; J01 ; E
Citadine/Citadine/./E : Mini
SUV/SUV/./L : Aceman
Citadine/Break : Clubman ; Clubvan et monospace
Sportive/Roadster : Roadster
Curiosité/Tout-terrain : Moke
Curiosité/Fourgon : Wildgoose
Course/Citadine/Rallye : John Cooper Works S2000
Course/SUV/Rallye/E : John Cooper Works WRC
Course/SUV/Rallye-raid/D : All4 Racing ; John Cooper Works Rally ; John Cooper Works Buggy
## astonmartin
Grand tourisme/Coupé : V8 (1996) ; DB7 ; DB7 Zagato ; Virage (V8) ; DB2/4 ; DB10 ; V12 Zagato ; 2-Litre Sports
Sportive/Roadster : DB AR1 ; 2-Litre Sports
Avant-guerre/Roadster : Le Mans
Course/Roadster/. : Razor Blade ; Halford Special
Supercar/Coupé : Vulcan ; One-77 ; Valkyrie ; Valhalla ; Valour
Supercar/Coupé/./H : Valkyrie ; Valhalla
Supercar/Barquette/./E : CC100 ; V12 Speedster
Concept/Coupé : Bulldog ; DB10
Concept/Berline : Atom
Course/Coupé/GT/Endurance : DP212 ; DP214 ; DP215 ; Vantage AMR GT3 ; Nimrod NRA/C2 ; EMKA Aston Martin
Course/Barquette/GT/Endurance : Nimrod NRA/C2 ; EMKA Aston Martin
SUV/SUV/./E : DBX
## jaguar
Avant-guerre/Roadster : SS Jaguar 100 ; SS90
Avant-guerre/Coupé : SS1 ; SS2
Avant-guerre/Berline : Mark IV
Berline/Berline/./L : Type 01
SUV/SUV/./L : I-Pace
Sportive/Roadster : XKSS ; C-Type ; XK140
Course/Barquette/GT/Endurance : C-Type ; XJR-17 ; XJ13
Course/Coupé/GT/Endurance : XKR GT2
Supercar/Coupé : XJR-15 ; XJ220
Concept/Roadster : XK180
Concept/Coupé : Ascot ; C-X75 ; C-X16
Concept/Berline : C-XF
Concept/SUV : C-X17
Concept/Coupé/./L : Type 00
## royaumeuni
Avant-guerre/Berline : Deacon ; Eighteen 15/18 ; Ten ; Eight ; 105 ; Light Six ; 28/29 ; 10.8 HP
Avant-guerre/Roadster : Nash-Healey
Sportive/Roadster : Nash-Healey
Avant-guerre/Voiturette : Utility Car ; Cyclecar
Avant-guerre/. : Enfield-Allday 10 HP Radial ; Victoria
Berline/Berline : Ranger ; Lonsdale ; Javelin ; Avenger ; Light Six
Curiosité/Voiturette/./L : Zike ; C5
Curiosité/Tout-terrain : Aquada ; Quadski
Sportive/Coupé : Invader ; GK1 ; 950 Sports ; Clipper ; Sotheby Special ; E12 ; T-60 ; Courier ; 140 TC ; Electron ; Libra ; Special ; Imp
Curiosité/Coupé : Wildcat ; Tucana
Utilitaire/Fourgon : Shire
Curiosité/Break : Africar
Citadine/Citadine/./L : 8000 ; Scottish Aviation Scamp
Citadine/Voiturette/./E : Cars ; Minicar ; Invacar ; P50 ; Trident
Citadine/Berline : 66 ; SE492 ; Opperman
Concept/Berline : ADO17 ; Project 64
Course/Monoplace/Record/. : LSR ; Bluebird-Proteus CN7 ; Campbell-Napier-Railton Blue Bird ; Campbell-Railton Blue Bird ; Golden Arrow ; Napier-Campbell Blue Bird ; Napier-Railton ; Speed of the Wind ; SSC ; Thrust2 ; Thunderbolt ; Babs ; Dieselmax
Course/Monoplace/Formule 1 : T103 ; VW5
Course/Coupé/GT/Endurance : Costin-Nathan ; Storm ; Viking Sport
Sportive/Coupé/./. : Unipower
Course/Monoplace/. : RT4 ; E-Type
Concept/Voiturette : Microdot ; Minissima ; Hustler
SUV/SUV/./. : Grenadier Quartermaster
Utilitaire/Pick-up/./E+D : Grenadier Quartermaster
Curiosité/Roadster : Beneto ; Sierra ; Bronze
SUV/Tout-terrain/./D : Wildcat
Supercar/Coupé : S1 LM ; T.33 ; T.50 ; GT3 ; KZ1
Supercar/Coupé/./L : Spéirling
Supercar/Monoplace : Mono ; T1
Sportive/Roadster/. : Atom ; Rush ; XI ; XTR2 ; Le Mans Replica ; Doretti ; Jupiter ; Type-D GT Syracuse
Utilitaire/Fourgon/./D : MCW Metrocab ; Metrocab
Course/Roadster/GT/Endurance : Le Mans Coupe
Course/Barquette/GT/Endurance : GR7 ; GR8 ; LM3000 ; Sport
Citadine/Voiturette : Bamby|Cars
Sportive/Coupé : Piper|Cars ; Ultima|Evolution ; Ultima|Sport ; Peerless|GT ; Gilbern|GT
Sportive/Coupé/./L : Lightning|GT
Course/Monoplace/Record : Railton|Special
Avant-guerre/Roadster : Vale|Special
SUV/Tout-terrain/./D : Bowler|Wildcat
Sportive/Roadster : Melling|Wildcat ; GKD|Evolution
## allemagne
Avant-guerre/Voiturette : Hammel ; Schloemer ; Elektrowagen ; Cyklonetka
Avant-guerre/Voiturette/./L : Elektrowagen ; Elektrische Viktoria
Avant-guerre/Tout-terrain : SG6
Avant-guerre/. : Supra ; Typ A ; Typ B ; Typ C ; Typ P ; Typ P 16 ; Model B ; NAG-Protos Sechszylinder ; Protos Typ C ; Typ C4 ; Typ D ; K 1 ; K 3 ; 6/30 PS ; 8 ; L 3 ; 25
Avant-guerre/Berline : Superior ; Hanseat ; Junior
Utilitaire/Fourgon : Hanseat ; Triro 500
Avant-guerre/Coupé : Superior
Course/Monoplace/. : AFM (1948) ; Meteor
Course/Barquette/. : Dyna-Veritas ; RS
Sportive/Roadster : Dyna-Veritas ; S-7 ; GT MF5 ; Roadster ; St Trop
Sportive/Coupé : CD ; FT Bonito ; Vero ; Eurostar ; WS 750 ; Cobra 780CUI Limited Edition
Citadine/Citadine : Shopper ; F 125 ; Zwickau P70 ; Champion 400 ; Champion 500 G ; Champion Ch-2 ; MC 500/4 ; Adria ; 70 S ; Mopetta ; Kabine ; Janus
Citadine/Voiturette : Kabine ; KR 175 ; Spatz ; Mopetta ; KR200 ; Flitzer
Citadine/Citadine/./L : Hotzenblitz ; CityEl ; Innovative mobility colibri ; Mia ; 4U green ; e.wave x
Curiosité/Cabriolet : Amphicar
SUV/Tout-terrain : Amphi-Ranger ; Farmobil ; G 600
Concept/Citadine : LS ; Clever
Concept/Citadine/./D : LS
Concept/Monospace/./L : Sion
Concept/Coupé : Arrow ; Commendatore ; Imperator
Avant-guerre/Berline/./E : Tropfenwagen
Concept/Voiturette : (automobile) ; Schlörwagen
Course/Monoplace/Formule 1 : D6 ; D7 ; E21 ; ARC1 ; 841 ; 871
Course/Barquette/GT/Endurance : SRG MT 77
Supercar/Coupé : Apollo Intensa Emozione ; C1000 ; Sirius ; GT9 ; 962CR
Supercar/Coupé/./. : 962 Le Mans
Supercar/Roadster/./L : Pininfarina B95
Utilitaire/Fourgon/./L : Work
Supercar/Coupé/./L : Battista
## europe
Course/Monoplace : Estonia
Avant-guerre/. : 700
Avant-guerre/Berline : A ; Chicago
Citadine/Citadine/./L : Kewet ; City ; Buddy
Citadine/Citadine : Club
SUV/SUV : X70
SUV/Tout-terrain : Portaro 4x4 ; BAZ-6909 ; Alter II
SUV/Tout-terrain/./D : Alter II
Sportive/Coupé : A110 ; Troll ; DMC-12
Citadine/Voiturette : TV (Automobil) ; A200
Concept/Citadine/./L : XD
Supercar/Coupé : ST1 ; TS1 GT ; Aurora ; Nevera ; Bohema ; Tatra V8 ; TSR
Sportive/Coupé/./. : Tatra V8
Supercar/Coupé/./L : Nevera
Curiosité/Tout-terrain : Tjorven
Utilitaire/Fourgon : 2215 Delfin ; M2 'Stils'
## skoda
Avant-guerre/Berline : 633 ; 637 ; Favorit (1936) ; Rapid (1935) ; Superb II ; Rapid
Avant-guerre/. : 4 R ; 6 R
Berline/Berline : Rapid (2012)
Citadine/Citadine : Scala
Citadine/Citadine/./L : Citigo-e iV
Monospace/Monospace : Roomster
Sportive/Cabriolet : Felicia (1959)
Course/Citadine/Rallye : Fabia WRC ; Fabia S2000 ; Fabia R5 ; Fabia RS Rally2
Course/Berline/Rallye : Octavia WRC
Course/Barquette/GT/Endurance : 1100 OHC ; Sport ; Super Sport
Concept/Coupé : ÚVMV 1100 GT ; Tudor (2002)
Concept/Citadine : Joyster
Concept/SUV/./L : Vision 7S Concept
## volvo
Avant-guerre/Berline : PV51 ; PV650 Series ; TR670 Series ; PV800
Avant-guerre/. : ÖV4
Berline/Break : 145 ; 850 ; V60 ; V50 ; V70 ; V90 (2016) ; Duett
Berline/Berline : 850 ; PV444 ; 66 ; 340/360
Citadine/Citadine : 66 ; 340/360 ; C30 ; V40 (2012)
Sportive/Coupé : 480 ; C70
Grand tourisme/Coupé : 262C ; 780
SUV/SUV/./L : EX90 ; EX30 ; EX60 ; C40
SUV/SUV/./E+D : XC60 ; XC70 ; XC40
Berline/Break/./E+D : XC70
Concept/Coupé : GTZ ; Tundra ; YCC ; Concept XC Coupe ; Venus Bilo
Avant-guerre/Berline/./. : Venus Bilo
Concept/Berline : Philip ; VESC ; VCC ; Concept You
Concept/Citadine : LCP2000 ; SCC ; ReCharge
Concept/Citadine/./H : ReCharge
Concept/Roadster : T6
Concept/Berline/./H : ECC
## mclaren
Supercar/Coupé/./E : F1 ; F1 LM ; 720S ; 750S ; 570S ; 540C ; 650 S ; MP4-12C ; 600LT
Supercar/Coupé/./H : P1 ; Artura ; Speedtail ; W1
Course/Monoplace/. : M16 ; M4A
Supercar/Monoplace : Solus GT
Course/Barquette/GT/Endurance/H : MCL-HY
Course/Coupé/GT/Endurance : 720S GT3
Supercar/Coupé : M6GT ; McL 6GT
Course/Monoplace/Formule 1/H : MCL35M ; MCL38 ; MCL39 ; MCL40
## lotus
Sportive/Berline : Carlton ; Cortina
Course/Roadster/. : Mark I ; Mark VI
Course/Barquette/GT/Endurance : Mark VIII ; 17 ; 30 ; 19 ; 62 ; Elise GT1
Course/Coupé/GT/Endurance : 62 ; Elise GT1
Course/Monoplace/. : 29 ; 63 ; 38 ; T125
Course/Monoplace/Formule 1 : 63
Sportive/Coupé : Elite 14 ; Esprit ; Europa
Concept/Coupé : Etna
Concept/Coupé/./L : Theory 1
Sportive/Roadster : 2-Eleven ; 3-Eleven ; 340R ; Elan ; Elan M100 ; Seven
Sportive/Coupé/./E : Emira ; Europa S
Supercar/Coupé/./L : Evija
Supercar/Barquette : 66
## seat
Citadine/Citadine : León I ; León II ; León III ; León IV ; Panda ; Ronda ; Ritmo ; Marbella
Sportive/Coupé : 128 3P
Monospace/Monospace : Toledo III
Concept/Citadine/./L : Minimo
Concept/Coupé/./L : IBE
Concept/SUV : Tribu Concept
Concept/Berline : Bolero
Concept/Roadster : Tango ; Formula
Course/Berline/Rallye : Córdoba WRC
Course/Coupé/GT/Endurance : Cupra GT
## austin
Avant-guerre/Berline : 10 ; 12/4 ; 12/6 ; 16 ; 7 ; Twelve (1921)
Avant-guerre/Voiturette : 7 CV
Berline/Berline/./E : A40
Berline/Berline : A40 Devon ; Arrow ; Cambridge ; Et Morris 1100 / 1300
Citadine/Citadine : Maxi ; Allegro ; Maestro
Utilitaire/Berline : FX3 ; FX4
Sportive/Coupé : Arrow
Sportive/Cabriolet : A90 Atlantic
## mg
Avant-guerre/Roadster : C-type ; F-type ; J-type ; L-type ; N-type ; P-type ; 14/28 ; 14/40 ; D-type ; M-type ; 'Old Number One'
Avant-guerre/Berline : 18/80 ; KN
Course/Monoplace/. : R-type ; Q-type
Course/Roadster/. : K-type ; EX182
Course/Citadine/Rallye : Metro 6R4
Citadine/Citadine : ZR ; MG4 EV ; 3
Citadine/Citadine/./L : MG4 EV
Supercar/Coupé : XPower SV
SUV/SUV/./L : Marvel R ; S5 EV ; S6 EV
SUV/SUV/./E : ZS (2017) ; HS
## bentley
Avant-guerre/. : Mother Gun ; 3 Litre ; 4½ Litre ; 6½ Litre ; Speed Six
Avant-guerre/Roadster : Barnato Hassan Special ; Mother Gun ; 3 Litre ; 4½ Litre
Course/Roadster/GT/Endurance : Blower No.1
Course/Barquette/GT/Endurance : Speed 8
Grand tourisme/Coupé : Continental ; Brooklands (2008) ; Corniche ; Batur
Avant-guerre/Berline/./. : Corniche
Berline/Berline : Flying Spur
Supercar/Coupé : Hunaudières
Concept/Coupé/./. : Hunaudières ; EXP 10 Speed 6 ; EXP 100 GT ; Java
Concept/Coupé/./L : EXP 100 GT
Concept/Roadster/./L : EXP 12 Speed 6e
Concept/SUV : EXP 9 F
Grand tourisme/Roadster : Bacalar
SUV/SUV/./L : Torcal
SUV/SUV/./E : Bentayga
## rollsroyce
Avant-guerre/. : 10 HP ; 15 HP ; 30 hp ; V-8 ; Silver Ghost
Avant-guerre/././E : V-8
Avant-guerre/Berline : 20/25 HP ; 25/30 ; Phantom I ; Phantom II ; Phantom III ; Wraith
SUV/SUV : Cullinan
Grand tourisme/Coupé : Camargue ; Corniche (1971) ; Wraith (coupé) ; Sweptail ; Phantom Coupé
Grand tourisme/Coupé/./L : Spectre
Grand tourisme/Cabriolet : Corniche (1971) ; Droptail ; Boat Tail ; Dawn ; Phantom Drophead Coupé
Grand tourisme/Cabriolet/./. : 100EX
Concept/Cabriolet : 100EX
## tatra
Avant-guerre/Voiturette : Präsident ; NW B ; NW D ; NW E
Avant-guerre/Berline : 52 ; 54 ; 75 ; 77 ; 87 ; 12 ; 11 ; 10 ; 30 ; 70 ; 90
Concept/Berline : V 799 ; V570
Concept/Citadine : V570
Course/Monoplace/. : 605 ; 607 ; NW Rennzweier
Course/Barquette/. : 602
Utilitaire/Fourgon/./L : Beta
Curiosité/Coupé : Microcar M19
## triumph
Avant-guerre/Berline : Gloria ; Super 7 ; Super 9 ; 10/20 ; Vitesse (1936)
Sportive/Roadster : Spitfire ; Stag ; TR250 ; TR4 ; TR4A ; TR5 ; TR6 ; TR8 ; TR2
Concept/Roadster : TR1 ; Fury
## lada
Berline/Berline : Aura ; Iskra
Citadine/Citadine : Samara ; VAZ-2108 ; VAZ 2113 ; 2114 ; 112 ; 2115
Berline/Berline/./. : 2115
Berline/Break : 111 ; Largus
Concept/Citadine/./. : VAZ-1004
Concept/Break/./L : VAZ-2801
Concept/Citadine/./L : VAZ-2802
Concept/Tout-terrain : VAZ-2122
SUV/SUV : XRAY
SUV/Tout-terrain : Chevrolet Niva
Berline/Break/./L : EL Lada
## dacia
Citadine/Citadine : Sandero III ; Solenza
Citadine/Citadine/./. : Solenza
Concept/SUV/./E : Duster Concept
Concept/Tout-terrain/./L : Manifesto
Berline/Break : Striker
SUV/SUV/./E+D : Duster I ; Duster II
Course/Tout-terrain/Rallye-raid : Sandrider
Utilitaire/Fourgon/./E+D : Dokker
## lola
Course/Monoplace/. : T332 ; B02/00 ; T500 ; T90 ; T90/00 ; T91/00 ; T93/00
Course/Barquette/GT/Endurance : T290 ; T590
Course/Monoplace/Formule 1 : Mk4
Course/Coupé/GT/Endurance : T600 ; T92/10 ; B08/80 ; B09/60
## rover
Avant-guerre/Berline : 16 ; 20 ; Meteor
Avant-guerre/Voiturette : 8 ; 6
Citadine/Citadine : 25 ; 200 et 25 (R3) ; Streetwise
Concept/Roadster : JET1
Concept/Coupé : T3
Course/Barquette/GT/Endurance : Rover-BRM
## vauxhall
Avant-guerre/Berline : 12-4 ; 14-40 ; Big Six ; Cadet ; Light Six ; 12 ; 18 HP
Avant-guerre/. : 12/14 HP ; 20-60
Avant-guerre/Roadster : 30-98
Citadine/Berline : Viva
Concept/Roadster : Equus
Concept/Coupé : XVR
Concept/Berline : SRV
## saab
Berline/Break : 9-2X
Citadine/Citadine : 600
Citadine/Berline : 92 ; 93 ; 96
Citadine/Break : 95
Sportive/Coupé : GT750
Concept/Prototype : 92001 ; Toad
Concept/Coupé : PhoeniX ; Catherina ; Quantum
Concept/Break : 98
Concept/Citadine/./H : 9-X BioHybrid
Concept/Targa : Catherina
Course/Monoplace/. : Formula Junior
Sportive/Roadster : Quantum ; Sonett
## tvr
Sportive/Cabriolet : 3000S ; 350SE ; 390SE ; 400SE ; 420SE ; 420 SEAC ; 450 SEAC ; Griffith ; S ; Tamora ; Tuscan (2000)
Sportive/Coupé : Tuscan (2000) ; Tasmin ; 280i
Sportive/Roadster : Tamora ; Griffith
Sportive/Coupé/./. : Cerbera Speed 12
Course/Roadster/GT/Endurance : Tuscan Challenge
## espagne
Avant-guerre/. : 20-30
Course/Monoplace/. : 8 cylindres
Avant-guerre/Voiturette : Centauro
Avant-guerre/Coupé : Type 20 ; Type 25
Citadine/Voiturette : Série 100 ; 250
Citadine/Voiturette/./L : S04 ; Mycar ; Hiriko
SUV/SUV : S700 ; S800
Citadine/Citadine : Dinalpin
Sportive/Coupé : Dinalpin ; Z-103
Sportive/Roadster : Albaycín ; Falcarto ; SS
Supercar/Coupé : Spano ; Tramontana
Supercar/Monoplace : Tramontana
Curiosité/Tout-terrain : Falcata
SUV/Tout-terrain/./D : PS-10 ; Aníbal
## gaz
Avant-guerre/Berline : GAZ-M1 ; 11-73
Avant-guerre/. : GAZ-A
Avant-guerre/Pick-up : GAZ-M415
Avant-guerre/Tout-terrain : GAZ-61
Berline/Break : GAZ-22
SUV/Tout-terrain : GAZ-M72
Course/Monoplace/Record : GAZ-GL-1
Utilitaire/Fourgon/./E+D : GAZelle ; Sobol
## morris
Avant-guerre/Berline : Big Six ; Isis ; Six ; Ten ; Twelve ; Oxford Six ; Oxford series II ; Oxford Série III
Avant-guerre/Roadster : Oxford bullnose ; Cowley
Citadine/Berline : Minor (1948)
Citadine/Citadine : Nomad
Utilitaire/Fourgon : Commercial J-type
## bristol
Grand tourisme/Coupé : 400 ; 401 ; 402 ; 403 ; 404 et 405 ; 406 ; 406 Zagato ; 407 ; 408 ; 409 ; 410 ; 411 ; 603 ; Blenheim ; Britannia ; Brigand ; 412
Grand tourisme/Cabriolet : 402 ; Beaufighter ; 412
Sportive/Roadster : Arnolt-Bristol ; Blenheim Speedster ; Bullet
Supercar/Coupé : Fighter
Course/Coupé/GT/Endurance : 450
## daimler
Avant-guerre/Voiturette : Phoenix ; Riemenwagen ; Schroedter-Wagen ; Stahlradwagen ; Motorkutsche
Avant-guerre/Berline : Consort ; Twenty-Two
Berline/Berline : Consort ; Empress ; Thirty-Six
Avant-guerre/Tout-terrain : Dernburg-Wagen
Sportive/Roadster : SP250
## alvis
Avant-guerre/Berline : Crested Eagle ; Firefly ; 12/75 ; 12/60
Avant-guerre/Roadster : 12/50 ; 12/60
Avant-guerre/Cabriolet : Speed 20 ; Speed 25
Grand tourisme/Coupé : TC 108G ; TD 21 ; TE 21 ; TF 21
## dkw
Avant-guerre/Cabriolet : F2 ; F4 ; F5 ; F7 ; F8
Avant-guerre/. : Typ 4=8 ; Typ P
Avant-guerre/Roadster : Typ P
Citadine/Berline : Junior ; F11/F12
## ruf
Supercar/Coupé : CTR ; CTR2 ; CTR Anniversary ; SCR 2018
Sportive/Coupé/./. : SCR
Supercar/Coupé/./L : ERuf Model A
SUV/SUV/./E : Dakara
## ginetta
Sportive/Coupé : G10 ; G60
Sportive/Roadster : G27 ; F400
Course/Coupé/GT/Endurance : G40 ; G50 ; G55 ; G56
Sportive/Coupé/./. : G32
## wolseley
Avant-guerre/Voiturette : 3 1/2 hp
Avant-guerre/Berline : 18/85 ; Fourteen ; Ten ; Twenty-Five ; Eight
Berline/Berline : Eight
Utilitaire/Berline : Oxford Taxi
Course/. : Racing
Course/Monoplace/. : Racing
## sunbeam
Avant-guerre/Berline : 3 Litre
Avant-guerre/Roadster : 3 Litre
Sportive/Coupé : Rapier Fastback ; Rapier
Sportive/Roadster : Sunbeam-Talbot Alpine (1953–1955)
Course/Monoplace/Record : 1000 hp ; 350HP ; Silver Bullet (automobile) ; Tiger (1925)
Course/Monoplace/. : Grand Prix
## koenigsegg
Supercar/Coupé/./H : Gemera ; Regera
Supercar/Coupé/./. : CC
Concept/Coupé/./L : Quant
Course/Coupé/GT/Endurance : CCGT
## landrover
SUV/SUV/./E+D : Range Rover (L460) ; Range Rover (L405) ; Range Rover (L322) ; Range Rover P38A ; Range Rover Evoque ; Freelander
SUV/Tout-terrain/./E+D : Discovery ; Series ; Range Rover Classic ; Defender I
## morgan
Sportive/Roadster : 4/4 ; +4+ ; Aero 8 ; Plus 4
Sportive/Coupé : +4+ ; Aeromax
Citadine/Voiturette : F-Series 3-wheeler
Concept/Coupé/./L : LIFEcar
Concept/Roadster/./L : Plus E
Curiosité/Voiturette : 3-Wheeler
## pologne
Avant-guerre/. : T-1 ; Type TA
Avant-guerre/Berline : L-S
Citadine/Berline : Syrena 100 à 105
Concept/Citadine : AMZ Syrenka
Concept/Coupé : Sport
Supercar/Coupé : Hussarya
Utilitaire/Fourgon/./D : FS Lublin
## reliant
Citadine/Citadine : Kitten ; Rebel ; FW11
Citadine/Voiturette : Regent ; Supervan
Utilitaire/Voiturette : Regent ; Supervan ; 5 cwt Van ; TW9
Curiosité/Voiturette : TW9
Concept/Citadine : FW11
Grand tourisme/Break de chasse : Scimitar GT
Grand tourisme/Coupé : Scimitar
Sportive/Roadster : Sabre ; Scimitar SS1
## russie
Berline/Berline/./H : Senat
Citadine/Berline : KIM-10
Citadine/Citadine/./L : Atom
SUV/Tout-terrain : T-98 Kombat ; Tager ; TREKOL-39294 ; Cowboy
Sportive/Coupé : Aquila
Concept/SUV/./H : Yo-Mobile
Monospace/Monospace/./H : Arsenal
## jensen
Grand tourisme/Coupé : 541S ; Interceptor (1950) ; SP2
Concept/Roadster : P66
Supercar/Coupé : SP2
Grand tourisme/Coupé/./. : SP2
## nsu
Avant-guerre/Berline : 10/52 PS
Avant-guerre/. : 10/20 PS ; 5/15 PS
Course/Roadster/. : 6/60 hp Compressor ; 6/30 PS
Citadine/Berline : 1000 ; Typ 110 ; TT ; Prinz
Sportive/Berline : TT
Sportive/Coupé : Sportprinz
Concept/Coupé : Bertone NSU Trapeze
## riley
Avant-guerre/Berline : 12/6 ; 16 ; Nine
Avant-guerre/Roadster : MPH
Citadine/Berline : Elf
Course/Barquette/GT/Endurance : MkXI
## standard
Avant-guerre/Berline : Ten ; Superior ; Flying Fourteen ; Sixteen ; Eight ; Flying Sixteen/Twenty
Avant-guerre/. : Six ; Twelve
## ac
Avant-guerre/Voiturette : Sociable
Sportive/Roadster : Ace ; Frua ; MK VI
Grand tourisme/Coupé : Frua
Supercar/Coupé : 378 GT Zagato
## autriche
Avant-guerre/. : AD 6-17 ; ADM ; ADR ; 40/45 PS ; SP2
Avant-guerre/Berline : AS
Course/Roadster/. : Sascha
Sportive/Roadster : 1300 ; Adria TS
Sportive/Coupé : Adria TS
## lagonda
Avant-guerre/Berline : 14/60 ; 16/65 ; LG6
Avant-guerre/Roadster : 16/80 ; LG45 ; Rapier
Course/Coupé/GT/Endurance : DP115
Grand tourisme/Coupé : 3-Litre
## moskvitch
SUV/Tout-terrain : 410
Citadine/Citadine : 2141 Aleko
Berline/Berline : 2142
## suisse
Avant-guerre/. : Ajax ; D1
Citadine/Citadine/./L : Sam ; Trend
Citadine/Voiturette : Kleinwagen ; Autoroller
Citadine/Voiturette/./L : Microlino ; Twike
Sportive/Roadster : 506
Concept/Roadster : Zazen
Curiosité/Roadster/./L : sQuba
## daf
Citadine/Berline : 600 ; 30 ; 33 ; 44 ; 46 ; 66 ; 750 ; Daffodil ; 77
Citadine/Coupé : 55
Concept/Citadine : 77
Concept/Coupé : Siluro
## hillman
Avant-guerre/Berline : 14 ; Wizard
Citadine/Break : Husky
Citadine/Berline : Imp
## monteverdi
Grand tourisme/Coupé : 375 L (Frua) ; Berlinetta ; High Speed
Grand tourisme/Cabriolet : Palm Beach
SUV/Tout-terrain : Sahara ; Safari
Concept/Coupé : Hai 650 F1
## adler
Avant-guerre/Voiturette : 8 HP ; Vis-à-vis
## borgward
Concept/Berline/./L : Isabella Concept
Course/Barquette/GT/Endurance : RS
Citadine/Citadine : Isabella Coupé
## zil
Course/Roadster/. : ZIL-112 Sports
Concept/Berline : ZIL-4112R
Course/Coupé/. : ZIS-Sport
## hispanosuiza
Avant-guerre/. : 16 HP ; 20-30 HP ; 25/100 PS
## praga
Avant-guerre/Berline : Super Piccolo ; Piccolo ; Alfa
Course/Coupé/GT/Endurance : R1
Supercar/Coupé : R1R
## ukraine
Citadine/Berline : 965 ; 966/968
Citadine/Citadine : Tavria ; ZAZ-1103 Slavuta
Berline/Berline : ZAZ-1103 Slavuta
Utilitaire/Fourgon : Bogdan-2310
Utilitaire/Pick-up : Bogdan-2310
SUV/Tout-terrain : LuAZ-1901
Concept/Tout-terrain/./D : LuAZ-1901
## chevron
Course/Coupé/GT/Endurance : B8 ; B16
## spyker
Sportive/Coupé : C12 Zagato ; Silvestris V8
Concept/Roadster : Silvestris V8
Course/. : 60HP
Course/Coupé/GT/Endurance : C8 Laviolette GT2-R
## steyr
Avant-guerre/Berline : 50 ; 30 ; 430 ; Austria
Avant-guerre/. : VI
## uaz
Utilitaire/Fourgon : UAZ-450 ; UAZ-451 ; UAZ-452
SUV/Tout-terrain : Bars ; Patriot
## wanderer
Avant-guerre/Voiturette : Puppchen
Avant-guerre/Berline : W10 ; W11 ; W23 ; W24
Avant-guerre/Roadster : W25K
## zastava
Citadine/Citadine : Yugo Florida ; Z10 ; Skala ; Koral
Citadine/Berline : 750
## allard
Sportive/Roadster : K3 ; JR
Course/Roadster/GT/Endurance : JR
Citadine/Voiturette : Clipper
## armstrongsiddeley
Avant-guerre/Berline : 12 hp ; 20 hp
Grand tourisme/Coupé : Typhoon
Grand tourisme/Cabriolet : Hurricane
## caterham
Concept/Coupé/./L : Project V
Sportive/Roadster : 7 CSR
Course/Barquette/. : SP/300.R
## fso
Avant-guerre/Berline : Fiat Polski 508
Course/Coupé/Rallye : Polonez 2000 Rally
Concept/Coupé : Ogar
## glas
Citadine/Berline : Isar ; 1004
Sportive/Roadster : Goggomobil Dart
## humber
Avant-guerre/Berline : Super Snipe ; 15
## lloyd
Citadine/Berline : Arabella ; 250 ; 300 ; 400 ; 600
Sportive/Coupé : Alexander Frua
## panther
Grand tourisme/Berline : De Ville
Sportive/Roadster : Kallista ; J.72
Curiosité/Roadster : Lazer
## polestar
Grand tourisme/Coupé/./H : 1
Concept/Berline/./L : Precept
Sportive/Roadster/./L : 6
## singer
Avant-guerre/Berline : Bantam ; 10
## stoewer
Avant-guerre/Berline : R 150 ; 8
Avant-guerre/. : D 3
Avant-guerre/Tout-terrain : Light Standard Passenger Car
## austinhealey
Sportive/Roadster : 3000 ; Sebring Sprite
Sportive/Coupé : Sebring Sprite
## bedford
Utilitaire/Fourgon : HC ; CF ; Beagle
Avant-guerre/Fourgon : HC
Utilitaire/Break : Beagle
## belgique
Curiosité/Tout-terrain : Stalker
Supercar/Coupé/./H : GP
Avant-guerre/Berline : AF ; TA-8
## cupra
Citadine/Citadine/./L : Born ; Raval
Concept/Citadine/./L : UrbanRebel
SUV/SUV/./L : Tavascan
## goliath
Avant-guerre/Voiturette : Rapid
SUV/Tout-terrain : Jagdwagen Typ 34
Avant-guerre/Fourgon : F400
## hanomag
Avant-guerre/Berline : 1,3 Liter ; 3/16 PS ; 3/17 PS ; Rekord ; Sturm
Avant-guerre/Voiturette : 2/10 PS
## horch
Avant-guerre/Berline : 8 ; 10
Avant-guerre/Cabriolet : 853
## leyland
Utilitaire/Fourgon/./E+D : Sherpa ; Convoy ; Pilot
## maybach
Avant-guerre/Berline : DSH ; W3 ; W5 ; Zeppelin
Berline/Berline : 57 et 62
Concept/Coupé : Exelero
## paysbas
Sportive/Roadster : Burton
Curiosité/Voiturette : Canta
Citadine/Voiturette/./L : Witkar
Citadine/Voiturette : One
Curiosité/Voiturette/./. : One
Concept/Coupé : Roadyacht GTS
Curiosité/Voiturette/./E : Carver One
Berline/Berline/./L : Lightyear 0
Curiosité/Voiturette/./E : Carver|One
Berline/Berline/./L : Lightyear|One
## shadow
Course/Monoplace/Formule 1 : DN5 ; DN8
## turquie
Concept/Berline : Devrim
## wartburg
Avant-guerre/Voiturette : Wartburg-Motorwagen
Berline/Berline : 311/312
Sportive/Roadster : 313
Course/Barquette/GT/Endurance : AWE Rennsportwagen
## zbrojovka
Avant-guerre/Berline : Z 4 ; Z 6
Course/Roadster/. : Z 6V
## aero
Avant-guerre/Roadster : 30 ; 20 ; 500 ; 662
Citadine/Citadine : Minor II
## autounion
Course/Monoplace/. : Type A ; Type C ; Type D
## donkervoort
Sportive/Roadster : D8 ; D8 GTO
Supercar/Targa : F22 ; P24 RS
## hansa
Avant-guerre/Berline : 1100 ; 2000 ; Hansa-Lloyd Trumpf-Aß ; Hansa-Lloyd Treff-Aß
Avant-guerre/. : Typ P
## ij
Utilitaire/Fourgon : 2717
Citadine/Citadine : Oda ; Comby
Utilitaire/Fourgon/./. : 27175
## levc
Utilitaire/Berline/./D : TX1 ; TXII ; TX4
Utilitaire/Berline/./H : TX
Utilitaire/Fourgon/./H : VN5
## marcos
Sportive/Coupé/./. : Mantis
## noble
Supercar/Coupé/./E : M600 ; M12 ; M400 ; M15 ; M14
## radical
Course/Barquette/GT/Endurance : SR4 ; SR8 ; SR10
## trabant
Citadine/Berline : 601 ; 600 ; P50 ; 1.1
Concept/Citadine/./L : NT
## redbull
Supercar/Coupé/GT/Endurance/H : RB17
Supercar/Coupé/./H : RB17
Concept/Monoplace : X2010
Course/Monoplace/Formule 1/H : RB10 ; RB12 ; RB13 ; RB14 ; RB15 ; RB16 ; RB16B ; RB18 ; RB19 ; RB20 ; RB21 ; RB22
## brabham
Supercar/Coupé/./E : BT62
Course/Roadster/GT/Endurance : BT5
## cooper
Course/Monoplace/. : Mark IV ; T12 ; T54
Course/Barquette/GT/Endurance : T61 ; Zerex Special ; T38 ; T39
## sauber
Course/Barquette/GT/Endurance : C2 ; C1 ; C5
## march
Course/Monoplace/Formule 1 : 2-4-0 ; 701 ; 751 ; 761 ; 881
Course/Monoplace/. : 85C
"""
ENERGIE = {"E": "Essence", "D": "Diesel", "H": "Hybride", "L": "Électrique", "V": "Vapeur"}


def _lire():
    """{liste: {nom: [cat, carro, course, énergies]}} ; une ligne plus basse complète ou remplace la précédente."""
    res, liste = {}, None
    for l in TEXTE.strip().split("\n"):
        if l.startswith("## "):
            liste = res.setdefault(l[3:].strip(), {})
            continue
        code, noms = l.split(" : ", 1)
        code = code.replace("GT/Endurance", "GT|Endurance")
        p = [x.replace("GT|Endurance", "GT/Endurance") for x in code.split("/")] + ["."] * 4
        for n in noms.split(" ; "):
            d = liste.setdefault(n.strip(), [None] * 4)
            for i in range(4):
                if p[i] not in (".", ""):
                    d[i] = p[i]
                elif i == 2 and p[0] != ".":
                    d[i] = ""        # une catégorie donnée sans type de course : pas de type de course
                elif i == 1 and p[0] == "Avant-guerre" and p[1] == ".":
                    d[i] = ""        # forme à donner d'après la photo
    return res


MAIN = _lire()


def corriger(carte, r):
    d = MAIN.get(carte["liste"], {})
    d = d.get(f'{carte["marque"]}|{carte["nom"]}') or d.get(carte["nom"])  # « Marque|Nom » quand deux cartes ont le même nom
    if not d:
        return r
    cat, carro, course, en = r
    return (d[0] or cat, d[1] if d[1] is not None else carro, d[2] if d[2] is not None else course,
            [ENERGIE[x] for x in d[3].split("+")] if d[3] else en)
