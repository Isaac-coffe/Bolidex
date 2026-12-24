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

from ..commun import boite_de, nombre, norm, telecharger, trans_de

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
    """Repère les colonnes d'après un en-tête écrit sur plusieurs lignes (cellules fusionnées) : on réunit les
    12 premières lignes, puis les données commencent à la première ligne qui a un poids après « 車名 »."""
    entetes, i_nom = {}, None
    for i, l in enumerate(lignes[:12]):
        if i_nom is not None and any(isinstance(v, (int, float)) and v for v in l):
            break  # première ligne de données (elle contient des nombres) : fin de l'en-tête
        for j, v in enumerate(l):
            if isinstance(v, str) and v.strip():
                entetes[j] = entetes.get(j, "") + unicodedata.normalize("NFKC", v).replace(" ", "").replace("\n", "")
        if i_nom is None and any(isinstance(v, str) and "車名" in v for v in l):
            i_nom = i
    col = {
        "marque": next((j for j, t in entetes.items() if "車名" in t), None),
        "nom": next((j for j, t in entetes.items() if "通称名" in t), None),
        "type": next((j for j, t in entetes.items() if t == "型式"), None),
        "poids": next((j for j, t in entetes.items() if "車両重量" in t), None),
        # Ajoutés par Claude (IA) le 24/12/2026 : cylindrée (L), boîte, roues motrices.
        "cyl": next((j for j, t in entetes.items() if "総排" in t), None),
        "boite": next((j for j, t in entetes.items() if "変速装置" in t), None),
        "trans": next((j for j, t in entetes.items() if "駆動" in t), None),
    }
    if i_nom is None or col["nom"] is None or col["poids"] is None:
        return None, None
    for i in range(i_nom + 1, min(len(lignes), i_nom + 12)):
        l = lignes[i]
        if col["poids"] < len(l) and _poids(l[col["poids"]])[0]:
            return col, i
    return None, None


def _feuilles(contenu, nom):
    """(titre de feuille, lignes) de toutes les feuilles d'un fichier XLSX ou XLS."""
    if nom.lower().endswith(".xlsx"):
        import openpyxl
        wb = openpyxl.load_workbook(io.BytesIO(contenu), read_only=True, data_only=True)
        return [(ws.title, [list(r) for r in ws.iter_rows(values_only=True)]) for ws in wb.worksheets]
    import xlrd
    wb = xlrd.open_workbook(file_contents=contenu)
    return [(sh.name, [sh.row_values(i) for i in range(sh.nrows)]) for sh in wb.sheets()]


def _poids(v):
    """« 1290～1300 », « 700~710 », 1080 → (min, max)."""
    t = unicodedata.normalize("NFKC", str(v or ""))
    n = [float(x) for x in re.findall(r"\d{3,4}(?:\.\d+)?", t)]
    n = [x for x in n if 300 < x < 5000]
    return (min(n), max(n)) if n else (None, None)


def _texte(v):
    t = unicodedata.normalize("NFKC", str(v or "")).strip()
    return "" if not t or t.startswith("※") or t == "None" else t


def extraire(marques):
    res = []
    for page, titre in _pages_annuelles():
        annee = annee_de(titre)
        html = telecharger(page).decode("utf-8", "replace")
        avant = len(res)
        for lien in sorted(set(re.findall(r'href="([^"]+\.xlsx?)"', html))):
            url = lien if lien.startswith("http") else SITE + lien
            try:
                feuilles = _feuilles(telecharger(url), url)
            except Exception as e:
                print(f"  japon {annee} {url} : illisible ({type(e).__name__}), ignoré")
                continue
            for titre_f, lignes in feuilles:
                col, debut = _colonnes(lignes)
                if not col:
                    continue
                # Les feuilles sont nommées en lettres latines par constructeur (« HONDA », « Lexus ») ;
                # sinon on lit le nom japonais du constructeur dans la colonne 車名.
                m_feuille = norm(titre_f)
                marque_jp = nom = None
                for l in lignes[debut:]:
                    cell = lambda j: l[j] if j is not None and j < len(l) else None
                    marque_jp = _texte(cell(col["marque"])) or marque_jp
                    # Le nom commercial est sous l'en-tête 通称名, qui couvre deux ou trois colonnes : la
                    # première peut contenir un renvoi de note (« ※1 »), le nom est dans la suivante.
                    nom = next((t for t in (_texte(cell(j)) for j in range(col["nom"], col["nom"] + 3)
                                            if j != col["type"]) if t and not re.fullmatch(r"[\d,～~\- ]+", t)), None) or nom
                    kg_min, kg_max = _poids(cell(col["poids"]))
                    if not nom or not kg_min:
                        continue
                    mjp = marque_jp or ""
                    marque = (m_feuille if m_feuille in marques else None) or MARQUES_JP.get(mjp) \
                        or next((v for k, v in MARQUES_JP.items() if mjp.startswith(k)), None) or latin(mjp)
                    if norm(marque) not in marques:
                        continue
                    code = _texte(cell(col["type"]))
                    # Même nom de constructeur écrit de deux façons selon les feuilles (« Mercedes », « Landrover »).
                    marque = {"MERCEDES": "MERCEDES BENZ", "LANDROVER": "LAND ROVER"}.get(norm(marque), marque)
                    # Une cellule peut porter deux modèles jumeaux sur deux lignes (« アルファード⏎ヴェルファイア ») :
                    # une ligne par nom, pour qu'aucun nom collé à l'autre ne soit inventé.
                    for un_nom in [n.strip() for n in re.split(r"[\n\r]+", nom) if n.strip()]:
                        for kg in {kg_min, kg_max}:
                            litres = nombre(cell(col["cyl"]))
                            res.append({"source": ID, "marque": marque, "texte": f"{latin(un_nom)} {code}".strip(),
                                        "origine": un_nom, "annee": annee, "ch": None, "kg": kg, "n": 1, "url": page,
                                        "cm3": round(litres * 1000) if litres and 0.3 < litres < 9 else None,
                                        "boite": boite_de(cell(col["boite"])), "trans": trans_de(cell(col["trans"]))})
        print(f"  japon {annee} : {len(res) - avant} lignes")
    return res
