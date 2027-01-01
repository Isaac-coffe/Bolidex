#!/usr/bin/env python3
"""Robot des logos (Claude, IA, 31/12/2026, demande d'Isaac : « que les nouvelles séries n'oublient plus plein de logos »).

Le robot de collecte ne prend un logo que s'il est inscrit sur la fiche Wikidata de la marque : la plupart des marques
anciennes n'en ont pas, alors que Wikimedia Commons possède souvent le logo. Ce robot-ci cherche dans Commons.

  python scripts/logos.py manque [liste,liste…]     marques qui s'affichent encore sans vrai logo (ne modifie rien)
  python scripts/logos.py chercher [liste,liste…]   cherche des candidats (licence libre) : logos/candidats.json et
                                                    logos/planche-*.jpg, à regarder à l'œil
  python scripts/logos.py poser                     pose les choix écrits dans logos/choix.txt, une ligne par marque :
        Marque = File:Nom du fichier.svg            emblème (carré ou rond)
        Marque = File:Nom du fichier.svg | fond     même chose, avec un fond blanc (logo sombre, illisible sur le noir)
        Marque = File:Photo.jpg | rogner 10 5 90 95 garde ce rectangle de la photo (en % : gauche haut droite bas)
        Marque = File:Photo.jpg | ovale 10 5 90 95  même chose, découpé en rond ou en ovale (écusson pris en photo)
        Marque = File:Photo.jpg | forme 10 5 90 5 50 95  découpé suivant des points (x y, en %) : écusson pointu
        Marque = texte | fond                       reprend le logo écrit déjà trouvé (logo_texte de la carte)
        Marque = aucun | raison                     cherché, rien de libre : noté pour ne plus chercher

Pour chercher avec d'autres mots : logos/marques.txt, une ligne « Marque = mots ; autres mots » (seules ces marques sont
alors cherchées). Les originaux téléchargés restent dans logos/brut/ (à retirer avant la pull request).
Les marques cherchées sans résultat sont notées dans data/logos-cherches.json. Un logo posé est marqué « logo_manuel » :
le robot de collecte n'y touche plus.
"""
import collections
import json
import re
import sys
import time
from datetime import date
from io import BytesIO
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
CARTES = RACINE / "data/cartes.json"
CHERCHES = RACINE / "data/logos-cherches.json"
DOSSIER = RACINE / "logos"
COMMONS = "https://commons.wikimedia.org/w/api.php"
MOT = re.compile(r"logo|emblem|badge|wordmark|marque|schriftzug|insigne|stemma|script|signet|blason|crest", re.I)
VIDE_MARQUE = {"automobiles", "automobili", "carrozzeria", "carrosserie", "scuderia", "societe", "francaise", "team",
               "motors", "engineering", "racing", "technology", "sport", "avions", "competition", "formula", "officine",
               "automotive", "france", "paris", "auto", "costruzioni", "turismo", "freres"}
MAX = 8


def lire(chemin, defaut):
    return json.loads(chemin.read_text(encoding="utf-8")) if chemin.exists() else defaut


def simple(t):
    import unicodedata
    return re.sub(r"[^a-z0-9]+", " ", unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()).strip()


def sans_logo(cartes, listes=()):
    """{marque: nombre de cartes} pour les marques sans emblème ni badge, hors marques déjà cherchées en vain."""
    vues = lire(CHERCHES, {})
    ok = {c["marque"] for c in cartes if c.get("logo")}
    n = collections.Counter(c["marque"] for c in cartes if not listes or c.get("liste") in listes)
    return {m: k for m, k in n.most_common() if m not in ok and m not in vues}


def chercher(listes):
    from PIL import Image, ImageDraw
    import planches as P
    P.TAILLE = 330
    marques, mots = sans_logo(lire(CARTES, []), listes), {}
    f = DOSSIER / "marques.txt"
    for ligne in f.read_text(encoding="utf-8").splitlines() if f.exists() else ():
        if "=" in ligne:
            m, v = ligne.split("=", 1)
            mots[m.strip()] = [x.strip() for x in v.split(";") if x.strip()]
    if mots:
        marques = {m: marques.get(m, 0) for m in mots}
    res, vignettes = {}, []
    for rang, (m, k) in enumerate(marques.items(), 1):
        fichiers = []
        court = " ".join(w for w in m.split() if simple(w) and simple(w) not in VIDE_MARQUE) or m
        noms = mots.get(m) or list(dict.fromkeys((m, court)))
        for q in [f"{x} {y}" for x in noms for y in ("logo", "emblem", "badge")]:
            d = P.api(COMMONS, {"action": "query", "list": "search", "srsearch": q, "srnamespace": 6, "srlimit": 25})
            fichiers += [x["title"][5:] for x in d.get("query", {}).get("search", [])]
        for cat in [c for x in noms for c in (f"Logos of {x}", f"{x} logos", f"{x} logo", f"{x} emblems")]:
            d = P.api(COMMONS, {"action": "query", "list": "categorymembers", "cmtitle": f"Category:{cat}", "cmtype": "file",
                                "cmlimit": 30})
            fichiers += [x["title"][5:] for x in d.get("query", {}).get("categorymembers", [])]
        jetons = [j for x in noms for j in simple(x).split() if j not in VIDE_MARQUE and len(j) > 1] or simple(m).split()
        jetons = list(dict.fromkeys(jetons))

        def note(f):
            t = simple(f)
            return (3 * all(j in t for j in simple(noms[0]).split() if j in jetons) + 2 * bool(re.search("logo", f, re.I)) + bool(MOT.search(f))
                    + 2 * f.lower().endswith(".svg") + f.lower().endswith(".png"))
        fichiers = [f for f in dict.fromkeys(fichiers)
                    if re.search(r"\.(svg|png|jpe?g|gif)$", f, re.I) and any(j in simple(f) for j in jetons)
                    and (MOT.search(f) or f.lower().endswith(".svg"))]
        fichiers = sorted(fichiers, key=note, reverse=True)[:MAX]
        d = P.api(COMMONS, {"action": "query", "titles": "|".join("File:" + f for f in fichiers), "prop": "imageinfo",
                            "iiprop": "url|extmetadata|size", "iiurlwidth": 330}) if fichiers else {}
        infos = {}
        for p in (d.get("query", {}).get("pages") or {}).values():
            ii = (p.get("imageinfo") or [{}])[0]
            lic = ((ii.get("extmetadata") or {}).get("LicenseShortName") or {}).get("value", "")
            if ii.get("thumburl") and P.LIBRES.match(lic):
                infos[p["title"][5:]] = (ii["thumburl"], lic, ii.get("width"), ii.get("height"))
        res[m] = [{"fichier": f, "licence": infos[f][1], "taille": f"{infos[f][2]}×{infos[f][3]}"} for f in fichiers if f in infos]
        for i, x in enumerate(res[m]):
            try:
                time.sleep(.3)
                im = Image.open(BytesIO(P.session.get(infos[x["fichier"]][0], timeout=60).content)).convert("RGBA")
                im.thumbnail((112, 100))
            except Exception as e:  # une vignette illisible ne doit pas arrêter la recherche
                print("  vignette impossible :", x["fichier"], e)
                continue
            case = Image.new("RGB", (240, 124), "white")   # à gauche sur blanc, à droite sur le fond noir des cartes
            ImageDraw.Draw(case).rectangle((120, 0, 240, 108), fill="#0b0b14")
            for x0 in (4, 124):
                case.paste(im, (x0 + (112 - im.width) // 2, 4 + (100 - im.height) // 2), im)
            ImageDraw.Draw(case).text((3, 110), f"{m[:26]} n°{i + 1}", fill="black")
            vignettes.append(case)
        print(f"{rang}/{len(marques)} {m} ({k} cartes) : {len(res[m])} candidat(s)")
    DOSSIER.mkdir(exist_ok=True)
    for f in DOSSIER.glob("planche-*.jpg"):
        f.unlink()
    for p in range(0, len(vignettes), 72):
        lot = vignettes[p:p + 72]
        feuille = Image.new("RGB", (6 * 244, (len(lot) + 5) // 6 * 128), "#888")
        for i, v in enumerate(lot):
            feuille.paste(v, (i % 6 * 244 + 2, i // 6 * 128 + 2))
        feuille.save(DOSSIER / f"planche-{p // 72 + 1}.jpg", quality=88)
    (DOSSIER / "candidats.json").write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def fond_blanc(chemin):
    """Ajoute un fond blanc (cadre arrondi) derrière un logo sombre."""
    if chemin.suffix == ".svg":
        t = chemin.read_text(encoding="utf-8")
        racine = re.search(r"<svg\b[^>]*>", t, re.S)
        vb = re.search(r'viewBox\s*=\s*["\']([^"\']+)', racine.group(0))
        if vb:
            x, y, l, h = map(float, re.split(r"[ ,]+", vb.group(1).strip()))
        else:
            x = y = 0
            l, h = (float(re.search(rf'\b{k}\s*=\s*["\']([\d.]+)', racine.group(0)).group(1)) for k in ("width", "height"))
        b = max(l, h) * .07
        tete = re.sub(r'\s(viewBox|width|height)\s*=\s*("[^"]*"|\'[^\']*\')', "", racine.group(0))
        # La taille est indispensable : sans elle, le logo fait 0 pixel dans l'écran des marques (Isaac, 01/01/2027 ; Claude, IA).
        k = 512 / max(l + 2 * b, h + 2 * b)
        tete = (tete[:-1] + f' viewBox="{x - b:g} {y - b:g} {l + 2 * b:g} {h + 2 * b:g}"'
                + f' width="{(l + 2 * b) * k:.0f}" height="{(h + 2 * b) * k:.0f}">')
        rect = f'<rect x="{x - b:g}" y="{y - b:g}" width="{l + 2 * b:g}" height="{h + 2 * b:g}" rx="{b * 1.4:g}" fill="#fff"/>'
        chemin.write_text(t[:racine.start()] + tete + rect + t[racine.end():], encoding="utf-8")
    else:
        from PIL import Image, ImageDraw
        im = Image.open(chemin).convert("RGBA")
        b = round(max(im.size) * .07)
        f = Image.new("RGBA", (im.width + 2 * b, im.height + 2 * b), (0, 0, 0, 0))
        ImageDraw.Draw(f).rounded_rectangle((0, 0, f.width - 1, f.height - 1), round(b * 1.4), fill="white")
        f.alpha_composite(im, (b, b))
        f.save(chemin, "WEBP", lossless=True, method=6)


def sans_marges(im):
    """Retire les bords transparents ou tout blancs : le logo remplit sa place."""
    from PIL import Image, ImageChops
    cadre = im.getchannel("A").getbbox()
    im = im.crop(cadre) if cadre else im
    if im.getchannel("A").getextrema()[0] == 255:
        ecart = ImageChops.difference(im.convert("RGB"), Image.new("RGB", im.size, "white")).convert("L")
        cadre = ecart.point(lambda v: 255 * (v > 16)).getbbox()
        im = im.crop(cadre) if cadre else im
    return im


def telecharger(fichier, slug, option=""):
    """Prend un logo libre ; SVG tel quel, le reste en WebP (480 × 240 au plus). Garde l'original dans logos/brut/."""
    import planches as P
    from PIL import Image, ImageDraw
    brut = DOSSIER / "brut"
    brut.mkdir(parents=True, exist_ok=True)
    credits = lire(brut / "credits.json", {})
    if fichier not in credits:
        d = P.api(COMMONS, {"action": "query", "titles": f"File:{fichier}", "prop": "imageinfo",
                            "iiprop": "url|extmetadata|size", "iiurlwidth": 1000})
        ii = (next(iter((d.get("query", {}).get("pages") or {}).values()), {}).get("imageinfo") or [None])[0]
        meta = (ii or {}).get("extmetadata") or {}
        propre = lambda k: " ".join(re.sub(r"<[^>]+>", " ", (meta.get(k) or {}).get("value", "")).split())
        if not ii or not P.LIBRES.match(propre("LicenseShortName")):
            raise ValueError(f"introuvable ou non libre : {fichier}")
        svg = fichier.lower().endswith(".svg") and ii["size"] < 200_000   # au-delà, l'image calculée par Commons suffit
        for essai in range(6):             # Commons demande de ralentir (429) : on attend, puis on réessaie
            time.sleep(2 + 20 * essai)
            rep = P.session.get(ii["url"] if svg or not ii.get("thumburl") else ii["thumburl"], timeout=60)
            if rep.status_code != 429:
                break
        rep.raise_for_status()
        nom = f"{slug}{'.svg' if svg else '.img'}"
        (brut / nom).write_bytes(rep.content)
        credits[fichier] = {"brut": nom, "auteur": propre("Artist")[:120], "licence": propre("LicenseShortName"),
                            "lien": ii["descriptionurl"]}
        (brut / "credits.json").write_text(json.dumps(credits, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    c = credits[fichier]
    source, svg = brut / c["brut"], c["brut"].endswith(".svg")
    chemin = RACINE / "images/logos" / f"{slug}.{'svg' if svg else 'webp'}"
    if svg:
        chemin.write_bytes(source.read_bytes())
    else:
        im = Image.open(source).convert("RGBA")
        forme = re.match(r"(rogner|ovale) ([\d. ]+)", option)
        if forme:
            g, h, d, b = (float(x) / 100 for x in forme.group(2).split())
            im = im.crop((round(g * im.width), round(h * im.height), round(d * im.width), round(b * im.height)))
            if forme.group(1) == "ovale":
                masque = Image.new("L", (im.width * 4, im.height * 4), 0)
                ImageDraw.Draw(masque).ellipse((0, 0, im.width * 4 - 1, im.height * 4 - 1), fill=255)
                im.putalpha(masque.resize(im.size, Image.LANCZOS))
        forme = re.match(r"forme ([\d. ]+)", option)
        if forme:
            n = [float(x) / 100 for x in forme.group(1).split()]
            masque = Image.new("L", (im.width * 2, im.height * 2), 0)
            ImageDraw.Draw(masque).polygon([(x * im.width * 2, y * im.height * 2) for x, y in zip(n[::2], n[1::2])], fill=255)
            im.putalpha(masque.resize(im.size, Image.LANCZOS))
        im = sans_marges(im)
        im.thumbnail((480, 240), Image.LANCZOS)
        im.save(chemin, "WEBP", lossless=True, method=6)
    return chemin, {k: c[k] for k in ("auteur", "licence", "lien")}


def poser():
    import recuperer as R
    cartes, vues = lire(CARTES, []), lire(CHERCHES, {})
    for ligne in (DOSSIER / "choix.txt").read_text(encoding="utf-8").splitlines():
        if "=" not in ligne or ligne.startswith("#"):
            continue
        marque, choix = (x.strip() for x in ligne.split("=", 1))
        choix, _, option = (x.strip() for x in choix.partition("|"))
        siennes = [c for c in cartes if c["marque"] == marque]
        if not siennes:
            print("marque inconnue :", marque)
            continue
        if choix == "aucun":
            vues[marque] = f"{date.today().isoformat()} : {option or 'aucun logo libre trouvé sur Commons'} (Claude, IA)"
            continue
        try:
            if choix == "texte":
                avec = next(c for c in siennes if c.get("logo_texte"))
                source = RACINE / avec["logo_texte"]
                chemin = source.with_name(R.filename_slug(marque) + source.suffix)
                chemin.write_bytes(source.read_bytes())
                if source.suffix == ".webp":
                    from PIL import Image
                    sans_marges(Image.open(source).convert("RGBA")).save(chemin, "WEBP", lossless=True, method=6)
                credit = avec["credit_logo_texte"]
            else:
                chemin, credit = telecharger(re.sub(r"^File:", "", choix), R.filename_slug(marque), option)
            if option.endswith("fond"):
                fond_blanc(chemin)
        except (Exception, SystemExit) as e:  # un fichier inhabituel ne doit pas arrêter les autres
            print(f"ÉCHEC {marque} : {e}")
            continue
        for c in siennes:
            c["logo"], c["credit_logo"], c["logo_manuel"] = str(chemin.relative_to(RACINE)), credit, True
            c.setdefault("sources", {})["logo"] = c["sources"]["credit_logo"] = credit["lien"]
        print(f"{marque} : {chemin.name} sur {len(siennes)} carte(s)")
    CARTES.write_text(json.dumps(cartes, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    CHERCHES.write_text(json.dumps(vues, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")


if __name__ == "__main__":
    action = sys.argv[1] if len(sys.argv) > 1 else ""
    listes = [x.strip().lower() for x in (sys.argv[2] if len(sys.argv) > 2 else "").split(",") if x.strip()]
    if action == "manque":
        for m, k in sans_logo(lire(CARTES, []), listes).items():
            print(f"{k:4} {m}")
    elif action == "chercher":
        chercher(listes)
    elif action == "poser":
        poser()
    else:
        raise SystemExit(__doc__)
