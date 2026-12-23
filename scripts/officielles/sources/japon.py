"""Traducteur ministère japonais des Transports (MLIT) : « 自動車燃費一覧 », liste annuelle des voitures en
vente au Japon (homologuées, en vente en décembre de l'année), par constructeur.

Claude (IA), décembre 2026. Licence : « 公共データ利用規約 (PDL 1.0) » du MLIT, compatible CC BY 4.0 ;
obligation de citer la source ET d'indiquer que les données ont été retravaillées (« 加工して作成 »).
Ce que la liste donne et que l'on garde : constructeur (車名), nom commercial (通称名), code de type
(型式, qui identifie précisément la version) et poids à vide (車両重量, sans conducteur). Pas de puissance.

Les noms sont en japonais : on garde le nom d'origine (colonne « origine » de l'entrepôt) et une
transcription automatique en lettres latines (pykakasi). La transcription ne donne pas toujours le nom
commercial (ルーミー → « RUUMII » pour la Toyota Roomy) : le robot de recherche n'utilise une ligne
japonaise que si son nom figure dans la table de traduction data/officielles/traductions/japon.json,
relue à la main au moment d'une série japonaise.
"""
import io
import re
import unicodedata

from ..commun import nombre, norm, telecharger

ID = "japon"
SITE = "https://www.mlit.go.jp"
INDEX = SITE + "/jidosha/jidosha_mn10_000002.html"

# Constructeurs tels que la liste les écrit → nom latin.
MARQUES_JP = {"トヨタ": "TOYOTA", "レクサス": "LEXUS", "日産": "NISSAN", "ニッサン": "NISSAN", "ホンダ": "HONDA",
              "マツダ": "MAZDA", "スバル": "SUBARU", "三菱": "MITSUBISHI", "ミツビシ": "MITSUBISHI", "スズキ": "SUZUKI",
              "ダイハツ": "DAIHATSU", "いすゞ": "ISUZU", "光岡": "MITSUOKA", "メルセデス・ベンツ": "MERCEDES BENZ",
              "メルセデス": "MERCEDES BENZ", "ＢＭＷ": "BMW", "BMW": "BMW", "アウディ": "AUDI",
              "フォルクスワーゲン": "VOLKSWAGEN", "ポルシェ": "PORSCHE", "ボルボ": "VOLVO", "プジョー": "PEUGEOT",
              "シトロエン": "CITROEN", "ルノー": "RENAULT", "フィアット": "FIAT", "アルファロメオ": "ALFA ROMEO",
              "アバルト": "ABARTH", "ジープ": "JEEP", "ミニ": "MINI", "ＭＩＮＩ": "MINI", "ランドローバー": "LAND ROVER",
              "ジャガー": "JAGUAR", "フェラーリ": "FERRARI", "ランボルギーニ": "LAMBORGHINI", "マセラティ": "MASERATI",
              "ベントレー": "BENTLEY", "ロールス・ロイス": "ROLLS ROYCE", "アストンマーティン": "ASTON MARTIN",
              "テスラ": "TESLA", "ＢＹＤ": "BYD", "ヒョンデ": "HYUNDAI", "ＤＳ": "DS", "シボレー": "CHEVROLET",
              "フォード": "FORD", "キャデラック": "CADILLAC", "ロータス": "LOTUS", "マクラーレン": "MCLAREN"}

_kks = None


def latin(texte):
    """Transcription en lettres latines (Hepburn), en majuscules."""
    global _kks
    if _kks is None:
        import pykakasi
        _kks = pykakasi.kakasi()
    t = unicodedata.normalize("NFKC", str(texte))
    return norm("".join(x["hepburn"] for x in _kks.convert(t)))


def annee_de(titre):
    """« 自動車燃費一覧（令和8年3月） » → 2025 : la liste de mars décrit les voitures en vente en décembre
    de l'année précédente."""
    t = unicodedata.normalize("NFKC", titre)
    m = re.search(r"(令和|平成|R|H)\s*(\d+|元)", t)
    if not m:
        return None
    n = 1 if m.group(2) == "元" else int(m.group(2))
    return (2018 + n if m.group(1) in ("令和", "R") else 1988 + n) - 1


def _pages_annuelles():
    html = telecharger(INDEX).decode("utf-8", "replace")
    liens = re.findall(r'<a[^>]+href="([^"]+\.html)"[^>]*>([^<]*自動車燃費一覧[^<]*)</a>', html)
    return [(l if l.startswith("http") else SITE + l, titre) for l, titre in liens]


def _colonnes(lignes):
    """Repère les colonnes d'après un en-tête sur une ou plusieurs lignes (cellules fusionnées)."""
    entetes = {}
    for i, l in enumerate(lignes[:15]):
        for j, v in enumerate(l):
            if v:
                entetes[j] = entetes.get(j, "") + unicodedata.normalize("NFKC", str(v)).replace(" ", "").replace("\n", "")
        noms = {j: t for j, t in entetes.items()}
        col = {
            "marque": next((j for j, t in noms.items() if "車名" in t), None),
            "nom": next((j for j, t in noms.items() if "通称名" in t), None),
            "type": next((j for j, t in noms.items() if t.endswith("型式") and "原動機" not in t), None),
            "poids": next((j for j, t in noms.items() if "車両重量" in t), None),
        }
        if col["nom"] is not None and col["poids"] is not None:
            return col, i + 1
    return None, None


def extraire(marques):
    import openpyxl
    res = []
    for page, titre in _pages_annuelles():
        annee = annee_de(titre)
        html = telecharger(page).decode("utf-8", "replace")
        for lien in sorted(set(re.findall(r'href="([^"]+\.xlsx)"', html))):
            url = lien if lien.startswith("http") else SITE + lien
            try:
                wb = openpyxl.load_workbook(io.BytesIO(telecharger(url)), read_only=True, data_only=True)
            except Exception as e:
                print(f"  japon {annee} {url} : illisible ({type(e).__name__}), ignoré")
                continue
            for ws in wb.worksheets:
                lignes = [list(r) for r in ws.iter_rows(values_only=True)]
                col, debut = _colonnes(lignes)
                if not col:
                    continue
                marque_jp = nom = None
                for l in lignes[debut:]:
                    cell = lambda k: l[col[k]] if col[k] is not None and col[k] < len(l) else None
                    marque_jp = cell("marque") or marque_jp
                    nom = cell("nom") or nom
                    kg = nombre(cell("poids"))
                    if not nom or not kg or not (300 < kg < 5000):
                        continue
                    mjp = unicodedata.normalize("NFKC", str(marque_jp or "")).strip()
                    marque = MARQUES_JP.get(mjp) or next((v for k, v in MARQUES_JP.items() if mjp.startswith(k)), None) or latin(mjp)
                    if norm(marque) not in marques:
                        continue
                    origine = unicodedata.normalize("NFKC", str(nom)).strip()
                    res.append({"source": ID, "marque": marque, "texte": f"{latin(origine)} {cell('type') or ''}".strip(),
                                "origine": origine, "annee": annee, "ch": None, "kg": kg, "n": 1, "url": page})
        print(f"  japon {annee} : {len(res)} lignes au total")
    return res
