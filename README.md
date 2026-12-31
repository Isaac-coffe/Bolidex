# Bolidex

Bolidex est une collection de cartes de voitures en français, réalisée en HTML, CSS et JavaScript sans framework ni étape de compilation. L’application fonctionne aussi comme PWA et conserve son interface et ses données pour une utilisation hors ligne après la première visite.

## Structure

- `index.html` : structure de la page.
- `css/app.css`, `js/app.js` : styles et comportement de l’application.
- `data/cartes.json` : cartes et sources des informations.
- `data/sources/<marque>.csv` : liste des cartes à enrichir.
- `data/rapport.md` : champs manquants relevés par la dernière récupération.
- `fonds/` : textures de cartes.
- `images/logos/` : logos Commons, avec leurs crédits dans les cartes.
- Les photos des cartes sont dans un autre dépôt, [Bolidex-photos](https://github.com/Isaac-coffe/Bolidex-photos), mis en ligne par Cloudflare. Les robots les y rangent avec `scripts/photos_depot.py`.
- `scripts/recuperer.py` : récupération depuis Wikidata et Wikimedia Commons (Python 3 et `requests`).
- `.github/workflows/` : publication Pages et récupération manuelle des données.

## Lancer l’application

Comme les cartes sont chargées avec `fetch()`, ouvrez le site depuis un serveur HTTP, pas directement avec `file://` :

```sh
python3 -m http.server 8000
```

Puis visitez <http://localhost:8000>. Activez une fois **Settings → Pages → Build and deployment → GitHub Actions** dans le dépôt. Le workflow `Publier Bolidex sur GitHub Pages` déploie ensuite automatiquement la racine du dépôt sur chaque push vers `main`.

## Récupérer des données

Créez `data/sources/<marque>.csv` avec les colonnes `id,nom,wiki_fr,wiki_en,wikidata,image_commons`. Le QID est facultatif. Les identifiants doivent correspondre à ceux de `data/cartes.json`.

La colonne `image_commons` est facultative : elle impose une photo précise (nom exact du fichier sur Wikimedia Commons). Sinon, la photo vient de l'article Wikidata et la carte est marquée `image_a_verifier`, car elle peut montrer une autre génération du modèle. Ces cartes sont listées dans `data/rapport.md`, avec les valeurs ignorées faute d'unité reconnue.

```sh
python3 -m pip install requests
python3 scripts/recuperer.py porsche
```

Le script complète seulement les champs vides, ignore toute carte `verifie: true`, ne modifie jamais `rar`, télécharge uniquement les images dont la licence Commons est libre et inscrit l’URL source pour chaque valeur ajoutée. Il met à jour `data/rapport.md`. Une pause est observée entre les appels réseau.

La même opération est disponible dans **Actions → Récupérer les données → Run workflow** : saisissez le nom du fichier CSV sans extension. Le workflow propose ensuite une pull request pour relecture.

## Installer sur Android

Publiez d’abord le site en HTTPS sur GitHub Pages, puis ouvrez son adresse dans Chrome ou Firefox sur Android. Dans le menu du navigateur, choisissez **Ajouter à l’écran d’accueil** (ou **Installer l’application**). Après la première visite avec le réseau, Bolidex et ses cartes restent accessibles hors ligne ; les nouvelles données sont récupérées lorsque le réseau est disponible.

Adresse Pages habituelle : `https://<utilisateur>.github.io/<depot>/`.

## Mettre à jour l'appli installée

Quand vous changez les fonds, les icônes ou l'interface, augmentez `VERSION` en haut de `sw.js`. Les téléphones qui ont installé l'appli téléchargeront alors la nouvelle version à la prochaine ouverture avec du réseau.

## Licence

Projet personnel, tous droits réservés : toute utilisation commerciale est interdite sans accord écrit. Les photos et données issues de Wikimedia gardent leur propre licence. Détails dans [LICENSE.md](LICENSE.md).
