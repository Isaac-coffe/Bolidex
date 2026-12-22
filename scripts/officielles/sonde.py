#!/usr/bin/env python3
"""Sonde des bases officielles ouvertes (Claude, IA, décembre 2026, robot « Bases officielles »).

Ne modifie rien. Interroge chaque base du catalogue avec une toute petite requête et affiche ce qu'elle
répond : licence annoncée, fichiers disponibles, noms des colonnes, un exemple de ligne. Sert à écrire et
à vérifier les « traducteurs » du robot (un par base), et à repérer une base qui a changé de format.

Usage : python scripts/officielles/sonde.py [id_source ...]
"""
import csv
import io
import json
import re
import sys
import zipfile

import requests

UA = {"User-Agent": "Bolidex/1.0 (jeu de cartes, https://github.com/Isaac-coffe/Bolidex)"}


def get(url, **kw):
    r = requests.get(url, headers=UA, timeout=120, **kw)
    print(f"  GET {url[:160]} -> {r.status_code} ({len(r.content)} octets, {r.headers.get('content-type', '?')})")
    return r


def entete_csv(texte, n=2):
    lignes = list(csv.reader(io.StringIO(texte)))[: n + 1]
    for l in lignes:
        print("   |", l[:60])


def ckan(base, ident):
    r = get(f"{base}/api/3/action/package_show", params={"id": ident})
    p = r.json()["result"]
    print("  licence :", p.get("license_id"), p.get("license_title"), p.get("license_url"))
    for res in p.get("resources", []):
        print("  ressource :", res.get("name") if isinstance(res.get("name"), str) else res.get("name", {}),
              "|", res.get("format"), "|", res.get("url"))
    return p


def eee():
    q = ("SELECT TABLE_NAME FROM [CO2Emission].INFORMATION_SCHEMA.TABLES "
         "WHERE TABLE_SCHEMA = 'latest' AND TABLE_NAME LIKE 'co2cars%'")
    r = get("https://discodata.eea.europa.eu/sql", params={"query": q, "p": 1, "nrOfHits": 200})
    print("  ", r.text[:1500])
    if r.ok:
        noms = [l.get("TABLE_NAME") for l in r.json().get("results", [])]
        if noms:
            t = sorted(noms)[-1]
            r = get("https://discodata.eea.europa.eu/sql",
                    params={"query": f"SELECT TOP 1 * FROM [CO2Emission].[latest].[{t}]", "p": 1, "nrOfHits": 1})
            print("  ", r.text[:1500])


def ademe():
    for ident in ("ademe-car-labelling", "53ba4c07a3a729219b7bead3"):
        r = get(f"https://www.data.gouv.fr/api/1/datasets/{ident}/")
        d = r.json()
        print("  jeu :", d.get("title"), "| licence :", d.get("license"))
        for res in d.get("resources", [])[:40]:
            print("  ressource :", res.get("title"), "|", res.get("format"), "|", res.get("url"))
    # Premier fichier CSV du jeu actuel : colonnes
    d = get("https://www.data.gouv.fr/api/1/datasets/ademe-car-labelling/").json()
    for res in d.get("resources", []):
        if (res.get("format") or "").lower() == "csv":
            r = get(res["url"])
            r.encoding = r.apparent_encoding
            entete_csv(r.text)
            break


def epa():
    r = get("https://www.fueleconomy.gov/feg/epadata/vehicles.csv.zip")
    z = zipfile.ZipFile(io.BytesIO(r.content))
    nom = z.namelist()[0]
    entete_csv(z.read(nom).decode("utf-8", "replace")[:20000])
    r = get("https://www.epa.gov/compliance-and-fuel-economy-data/data-cars-used-testing-fuel-economy")
    liens = sorted(set(re.findall(r'href="([^"]+\.(?:csv|xlsx|zip))"', r.text)))
    print("  liens « test car list » :", len(liens))
    for l in liens[:40]:
        print("   ", l)


def canada():
    ckan("https://open.canada.ca/data", "98f1a129-f628-4ce4-b24d-6f16bf24dd64")


def vca():
    r = get("https://carfueldata.vehicle-certification-agency.gov.uk/downloads/default.aspx")
    liens = sorted(set(re.findall(r'href="([^"]+)"', r.text)))
    for l in liens:
        if re.search(r"(csv|zip|download|xls)", l, re.I):
            print("   ", l)
    r = get("https://www.vehicle-certification-agency.gov.uk/crown-copyright/")
    print("  conditions (extrait) :", re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", r.text))[:1200])


def rdw():
    r = get("https://opendata.rdw.nl/resource/m9d7-ebf2.json", params={"$limit": 1, "merk": "PORSCHE"})
    print("  ", r.text[:2500])
    r = get("https://opendata.rdw.nl/resource/8ys7-d773.json", params={"$limit": 1})
    print("  ", r.text[:1500])
    q = {"$select": "handelsbenaming, count(*) AS n, min(massa_ledig_voertuig) AS mmin, max(massa_ledig_voertuig) AS mmax",
         "$where": "merk = 'PORSCHE' AND voertuigsoort = 'Personenauto'", "$group": "handelsbenaming",
         "$order": "n DESC", "$limit": 15}
    r = get("https://opendata.rdw.nl/resource/m9d7-ebf2.json", params=q)
    print("  ", r.text[:2500])


def nz():
    r = get("https://opendata-nzta.opendata.arcgis.com/api/v3/datasets/900045c553c245e7830f65ee2c947640_0")
    print("  ", r.text[:2500])


def japon():
    r = get("https://www.mlit.go.jp/jidosha/jidosha_mn10_000002.html")
    r.encoding = r.apparent_encoding
    for l in sorted(set(re.findall(r'href="([^"]+)"', r.text))):
        if "jidosha" in l and ("fr10" in l or "tk10" in l or "mn10" in l):
            print("   ", l)


def dgt():
    r = get("https://www.dgt.es/menusecundario/dgt-en-cifras/dgt-en-cifras-resultados/dgt-en-cifras-detalle/"
            "Microdatos-de-Matriculaciones-de-Vehiculos-mensual/")
    for l in sorted(set(re.findall(r'href="([^"]+\.(?:zip|txt|csv|pdf))"', r.text)))[:20]:
        print("   ", l)


def australie():
    ckan("https://data.gov.au/data", "green-vehicle-guide")


SONDES = {"eee": eee, "ademe": ademe, "epa": epa, "canada": canada, "vca": vca, "rdw": rdw, "nz": nz,
          "japon": japon, "dgt": dgt, "australie": australie}

if __name__ == "__main__":
    for nom in sys.argv[1:] or SONDES:
        print(f"\n===== {nom} =====")
        try:
            SONDES[nom]()
        except Exception as e:  # une base en panne ne doit pas cacher les autres
            print(f"  ÉCHEC : {type(e).__name__} : {e}")
