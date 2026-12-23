"""Sonde temporaire (Claude, IA, 23/12/2026) : retrouver les bons articles Wikipédia de cartes dont le lien
mène à une page d'homonymie ou à une autre voiture. Ne modifie rien : affiche les candidats."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import recuperer as R  # noqa: E402

CAS = {
    "fi-topolino": ["Fiat 500 Topolino", "Fiat 500 (1936)"],
    "fi-600": ["Fiat 600 (1955)", "Fiat 600"],
    "fi-croma": ["Fiat Croma (1985)", "Fiat Croma I", "Fiat Croma"],
    "fi-ulysse": ["Fiat Ulysse (1994)", "Fiat Ulysse I", "Fiat Ulysse"],
    "fi-124abarth": ["Fiat Abarth 124 Rallye", "Fiat 124 Abarth Rally", "Fiat 124 Abarth"],
    "fi-fiorino2": ["Fiat Fiorino II", "Fiat Fiorino (1988)", "Fiat Fiorino"],
    "fi-scudo2": ["Fiat Scudo II", "Fiat Scudo (2007)", "Fiat Scudo"],
    "la-gamma": ["Lancia Gamma (1976)", "Lancia Gamma (1975)", "Lancia Gamma"],
    "la-delta1": ["Lancia Delta (1979)", "Lancia Delta I", "Lancia Delta"],
    "la-newstratos": ["New Stratos", "Lancia New Stratos", "Fenomenon Stratos"],
    "ar-spider": ["Alfa Romeo Spider (1966)", "Alfa Romeo Spider", "Alfa Romeo Duetto", "Alfa Romeo Spider (Typ 105/115)"],
    "ar-bimotore": ["Alfa Romeo Bimotore", "Alfa Romeo 16C Bimotore"],
    "it-950spider": ["Innocenti 950 Spider", "Innocenti Spider", "Innocenti 950"],
}
for cid, titres in CAS.items():
    print(f"\n===== {cid}")
    for langue in ("fr", "en", "it", "de"):
        for titre in titres:
            d = R.get_json(f"https://{langue}.wikipedia.org/w/api.php", {
                "action": "query", "titles": titre, "redirects": 1, "prop": "pageprops|extracts|info",
                "exintro": 1, "explaintext": 1, "exchars": 220, "format": "json"})
            for p in d.get("query", {}).get("pages", {}).values():
                if "missing" in p:
                    continue
                pp = p.get("pageprops", {})
                homo = " [HOMONYMIE]" if "disambiguation" in pp else ""
                print(f"  {langue} « {titre} » → « {p.get('title')} » {pp.get('wikibase_item', '?')} {p.get('length', 0)}o{homo}")
                print(f"      {(p.get('extract') or '').replace(chr(10), ' ')[:220]}")
        s = R.get_json(f"https://{langue}.wikipedia.org/w/api.php", {
            "action": "opensearch", "search": titres[0], "limit": 6, "format": "json"})
        print(f"  {langue} recherche « {titres[0]} » : {s[1] if len(s) > 1 else []}")
