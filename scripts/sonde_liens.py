"""Sonde temporaire (Claude, IA, 23/12/2026) : chercher, dans quatre Wikipédia, des articles propres à des cartes
dont l'article actuel est partagé ou trop maigre, et afficher leur introduction. Ne modifie rien."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import recuperer as R  # noqa: E402

CAS = {
    "lb-jota": ["Lamborghini Miura Jota", "Lamborghini Jota"],
    "lb-huracangt3": ["Lamborghini Huracán GT3"],
    "lb-sterrato": ["Lamborghini Huracán Sterrato"],
    "ms-v4": ["Maserati V4", "Maserati Tipo V4"],
    "ms-qp1": ["Maserati Quattroporte I", "Maserati Quattroporte (1963)"],
    "ms-qp3": ["Maserati Quattroporte III"],
    "ms-qp5": ["Maserati Quattroporte V"],
    "ms-qp6": ["Maserati Quattroporte VI"],
    "ms-granturismo": ["Maserati GranTurismo (2007)", "Maserati GranTurismo I"],
    "ms-alfieri": ["Maserati Alfieri"],
    "ar-gtv": ["Alfa Romeo Alfetta GT", "Alfa Romeo GTV6"],
    "fi-campagnola74": ["Fiat Nuova Campagnola", "Fiat Campagnola"],
    "la-b20": ["Lancia Aurelia B20 GT", "Lancia Aurelia B20"],
    "la-b24": ["Lancia Aurelia B24 Spider", "Lancia Aurelia B24"],
    "la-fulviacoupe": ["Lancia Fulvia Coupé", "Lancia Fulvia HF"],
    "la-ypsilon03": ["Lancia Ypsilon (2003)"],
    "la-ypsilon11": ["Lancia Ypsilon (2011)"],
    "la-ypsilon24": ["Lancia Ypsilon (2024)"],
    "it-750zagato": ["Fiat-Abarth 750 Zagato", "Abarth 750 Zagato", "Fiat Abarth 750"],
    "it-zondar": ["Pagani Zonda R"],
    "it-huayrar": ["Pagani Huayra R"],
}
for cid, termes in CAS.items():
    print(f"\n===== {cid}")
    for langue in ("de", "it", "fr", "en"):
        vus = []
        for terme in termes:
            s = R.get_json(f"https://{langue}.wikipedia.org/w/api.php", {
                "action": "opensearch", "search": terme, "limit": 4, "format": "json"})
            for t in (s[1] if len(s) > 1 else []):
                if t not in vus:
                    vus.append(t)
        for titre in vus[:3]:
            d = R.get_json(f"https://{langue}.wikipedia.org/w/api.php", {
                "action": "query", "titles": titre, "redirects": 1, "prop": "extracts|pageprops",
                "exintro": 1, "explaintext": 1, "format": "json"})
            for p in d.get("query", {}).get("pages", {}).values():
                if "missing" in p:
                    continue
                texte = (p.get("extract") or "").replace("\n", " ")
                print(f"  [{langue}] {p.get('title')} ({p.get('pageprops', {}).get('wikibase_item', '?')}) : {texte[:1400]}")
