# Tri de la catégorie A France (Claude, IA, 25/12/2026). Décision par QID : règles générales + cas nommés.
import json, csv, re
L = json.load(open('/home/claude/bolidex/data/inventaire/france.json'))
A = [d for d in L if d['statut'] == 'manquant' and d['langues'] >= 3 and d['image']]
LISTE = {'Peugeot': 'peugeot', 'Lion-Peugeot': 'peugeot', 'Renault': 'renault', 'Renault F1 Team': 'renault',
         'Citroën': 'citroen', 'DS Automobiles': 'ds', 'Simca': 'simca', 'Bugatti': 'bugatti', 'Q2308012': 'bugatti',
         'Alpine F1 Team': 'alpine', 'Matra': 'matra'}
# Écartées : (catégorie, raison)
ECART = {
 'Mobilize Limo': ('autre marque', "berline Geely vendue sous la marque Mobilize, pas un modèle conçu en France"),
 'Dacia Sandero': ('autre série', "Dacia : marque roumaine, ira dans une future série Roumanie"),
 'Dacia Duster': ('autre série', "Dacia : marque roumaine, ira dans une future série Roumanie"),
 'Dacia Logan III': ('autre série', "Dacia : marque roumaine, ira dans une future série Roumanie"),
 'Renault Premier': ('autre série', "Eagle Premier, voiture américaine (AMC/Chrysler) : future série États-Unis"),
 'Hillman Imp': ('autre série', "voiture britannique, entrée par erreur dans l'inventaire français"),
 'Jeep Compact SUV': ('autre marque', "Jeep (Stellantis), pas une marque française"),
 'Opel Combo': ('autre marque', "Opel, marque allemande (jumeau du Berlingo)"),
 'Mercedes-Benz Classe T': ('autre marque', "Mercedes-Benz, jumeau du Kangoo"),
 'Mitsubishi ASX': ('autre marque', "Mitsubishi vendu sous sa marque, jumeau du Captur"),
 'Nissan March': ('autre marque', "Nissan, marque japonaise"),
 'Suzuki Alto V': ('autre marque', "Suzuki, marque japonaise"),
 'Nissan NV300': ('autre marque', "Nissan, jumeau du Trafic"),
 'Toyota Yaris Cross': ('autre marque', "Toyota, marque japonaise (assemblée en France)"),
 'Hoffmann 2CV Cabrio': ('anecdotique', "transformation d'un carrossier allemand"),
 'Group Rally2': ('pas une voiture', "catégorie de rallye, pas un modèle"),
 'véhicules utilitaires Renault du début des années 1930': ('pas une voiture', "gamme, pas un modèle"),
 'Gamme 1936 d\'utilitaires Renault': ('pas une voiture', "gamme, pas un modèle"),
 'Easymile EZ10': ('hors périmètre', "navette autonome, pas une automobile"),
 'Peugeot ROA': ('autre série', "production iranienne (Iran Khodro) : future série Iran"),
 'Peugeot Pars': ('autre série', "production iranienne (Iran Khodro) : future série Iran"),
}
REGROUPE = {  # nom → carte qui le couvre
 'Citroën C4': 'cit-c41', 'Citroën C3': 'cit-c31', 'Citroën C5': 'cit-c51', 'Citroën Berlingo': 'cit-berlingo1',
 'Citroën Jumpy': 'cit-jumpy1', 'Citroën Jumper': 'cit-jumper1', 'Peugeot 308': 'pg-3081', 'Peugeot 508': 'pg-5081',
 'Peugeot 3008': 'pg-30081', 'Peugeot 2008': 'pg-20081', 'Peugeot 5008': 'pg-50081', 'Peugeot Boxer': 'pg-boxer1',
 'Citroen ë-Berlingo': 'cit-berlingo3', 'Peugeot e-208': 'pg-2082', 'Peugeot 207 Compact': 'pg-206',
 'taxis de la Marne': 'ren-typeag', 'Versions coupé de la Simca 1000': 'fr-simca1000',
 'Simca-Gordini type 15 S coupé': 'fr-gordinit15', 'Citroën DS3 RRC': 'cit-ds3wrc', 'Renault Medallion': 'ren-r21',
 'Renault Alliance': 'ren-r9', 'Simca 1301 / 1501': 'fr-simca1301', 'Renault Twingo Electric': 'ren-twingo3', 'Simca Chambord': 'fr-vedette',
 # Doublons Wikidata de cartes existantes (une deuxième fiche pour le même modèle)
 'Citroën DS4': 'cit-ds4', 'Citroën C3 Aircross': 'cit-c3aircross', 'Citroën C4 Picasso II': 'cit-c4picasso2',
 'Citroën C2': 'cit-c2', 'Citroën Ami 8': 'cit-ami8', 'Facel Vega HK500': 'fr-hk500', 'Renault Master I': 'ren-master1',
 'Renault Trafic I': 'ren-trafic1', 'Renault 17': 'ren-r15r17', 'Renault 3': 'ren-r4', 'Citroën ID': 'cit-ds', 'Renault Arkana': 'ren-arkana', 'Renault Kaptur': 'ren-captur1',
 'Renault Koleos': None,  # remplacée par Koleos I et II (générations)
}
DOUTE = set()  # poids lourds et engins : écartés (décision d'Isaac du 25/12/2026), voir ECART
ECART.update({n: ('hors périmètre', "poids lourd ou véhicule militaire (hors permis voiture)") for n in
              ('SAVIEM H', 'Saviem J', 'Saviem TP3', 'Peugeot DMA', 'Renault Super Goélette', 'Laffly S15')})
SEUIL_CONCEPT = 3  # revu le 25/12/2026 avec Isaac : même exigence que la catégorie A
CONCEPTS = re.compile(r"concept|Altica|Egeus|Nepta|Ondelios|Fluence Concept|Eolab|Frendzy|Fiftie|Zoom|"
                      r"Laguna roadster|Talisman|Alpine Célébration|Megane eVision|Peugeot (SR1|HR1|EX3|HX1|RC Hybrid4|Exalt|Fractal|"
                      r"e-Legend|Quark|Moonster|Prologue|BB1|20Cup|Flux|4002|Moovie|Buggy Hoggar|RC|H2O|Touareg|806 Runabout|908 RC)$|"
                      r"Citroën (C-XR|C-Métisse|Hypnos|C-Airplay|C-Buggy|DS Inside|Technospace|Lacoste|Tubik|Metropolis|"
                      r"AirCross|Prototype C|C-Airdeam|GQ|C-Cactus|Revolte|Xanae|Xénia|Eco 2000|C6 Lignage|GS Camargue|"
                      r"Zabrus|C-Triomphe)$|C-Sportlounge|DS (E-Tense Performance|Aero Sport Lounge)|Bugatti (EB218|EB118|EB18/3|Vision)|"
                      r"Exagon|Renault Wind$|Renault Kangoo Compact|Renault Laguna Concept", re.I)
lignes = []
for d in A:
    n = d['nom'] or ''
    m = d['marque'] or d['constructeur'] or ''
    liste = LISTE.get(m, 'france')
    base = dict(qid=d['qid'], nom=n, marque=m, annees=f"{d['debut'] or ''}–{d['fin'] or ''}", langues=d['langues'],
                image='oui', lien=f"https://fr.wikipedia.org/wiki/{d['wiki_fr'].replace(' ', '_')}" if d['wiki_fr'] else '')
    if d['qid'] == 'Q594990':
        lignes.append({**base, 'decision': 'à vérifier', 'liste': liste, 'raison': "deuxième fiche « Peugeot 301 » : doublon de la carte pg-301 ou autre modèle ?"}); continue
    if not n:
        lignes.append({**base, 'decision': 'à vérifier', 'liste': liste, 'raison': "fiche Wikidata sans nom"}); continue
    if n in ECART:
        c, r = ECART[n]; lignes.append({**base, 'decision': 'écarter', 'categorie': c, 'raison': r}); continue
    if n in REGROUPE:
        if REGROUPE[n]:
            lignes.append({**base, 'decision': 'regrouper', 'carte': REGROUPE[n], 'raison': f"couvert par la carte {REGROUPE[n]}"})
        else:
            lignes.append({**base, 'decision': 'regrouper', 'raison': "fiche de famille : une carte par génération"})
        continue
    if n in DOUTE:
        lignes.append({**base, 'decision': 'à décider', 'liste': liste, 'raison': "poids lourd ou engin : périmètre"}); continue
    if CONCEPTS.search(n):
        if d['langues'] >= SEUIL_CONCEPT:
            lignes.append({**base, 'decision': 'ajouter', 'liste': liste, 'categorie': 'Concept', 'raison': f"concept, {d['langues']} langues"})
        else:
            lignes.append({**base, 'decision': 'écarter', 'categorie': 'concept anecdotique', 'raison': f"concept peu documenté ({d['langues']} langues)"})
        continue
    lignes.append({**base, 'decision': 'ajouter', 'liste': liste})
# Même nom deux fois dans l'inventaire (deux fiches Wikidata) : on garde la plus connue, l'autre est regroupée.
vus = {}
for l in sorted(lignes, key=lambda l: -l['langues']):
    if l['decision'] == 'ajouter':
        if l['nom'] in vus:
            l.update(decision='regrouper', raison=f"deuxième fiche Wikidata du même modèle ({vus[l['nom']]})")
        else:
            vus[l['nom']] = l['qid']
cols = ['qid', 'nom', 'marque', 'annees', 'langues', 'image', 'decision', 'liste', 'carte', 'categorie', 'raison', 'lien']
with open('/home/claude/bolidex/data/inventaire/tri-france-A.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); [w.writerow({k: l.get(k, '') for k in cols}) for l in lignes]
from collections import Counter
print(Counter(l['decision'] for l in lignes)); print(Counter(l.get('liste') for l in lignes if l['decision'] == 'ajouter'))
