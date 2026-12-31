// À augmenter à chaque changement des fonds, des icônes ou de l'interface,
// pour que les téléphones téléchargent la nouvelle version.
// La page elle-même (index.html) est aussi revérifiée sans le cache du navigateur : sinon un téléphone pouvait
// garder l'ancienne page avec le nouveau code, et le glissement des cartes ne marchait plus (Claude, IA).
const VERSION = 154;
const CACHE_NAME = `bolidex-v${VERSION}`;
// Les photos des cartes ont leur propre cache, gardé d'une version à l'autre : sinon chaque mise à jour
// les effaçait, et il fallait tout retélécharger (et hors ligne, plus aucune photo). (Claude, IA, 27/12/2026)
const PHOTOS = 'bolidex-photos';
// Le site des photos (Cloudflare), même adresse que PHOTOS_SITE dans js/app.js. (Claude, IA, 31/12/2026)
const PHOTOS_SITE = 'https://bolidex-photos.pages.dev/';
const FILES = [
  './',
  './index.html',
  './css/app.css',
  './js/app.js',
  './js/demarrage.js',
  './js/serveur.js',
  './js/verrou-admin.js',
  './js/tirage.js',
  './manifest.json',
  './manifest-admin.json',
  './images/icon-admin-192.png',
  './images/icon-admin-512.png',
  './data/cartes.json',
  './images/icon-192.png',
  './images/icon-512.png',
  './fonds/defaut.jpg',
  './fonds/records.jpg',
  './fonds/f1.jpg',
  './fonds/concept.jpg',
  './fonds/utilitaire.jpg',
  './fonds/carbone.jpg',
  './fonds/rallye.jpg',
  './fonds/dunes.jpg',
  './fonds/electrique.jpg',
  './fonds/pionnieres.jpg',
  './fonds/entredeuxguerres.jpg',
  './fonds/apresguerre.jpg',
  './fonds/supercars.jpg',
  './fonds/hybrides.jpg',
  './fonds/succes.jpg',
  './fonds/mythique.jpg',
  './fonds/prestige.jpg',
  './fonds/toutterrain.jpg'
];
const FONT_STYLESHEETS = [
  'https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;700&family=Rajdhani:wght@500;600;700&family=Inter:wght@400;500;600&family=Press+Start+2P&display=swap'
];

async function cacheFonts(cache) {
  for (const stylesheet of FONT_STYLESHEETS) {
    try {
      const response = await fetch(stylesheet);
      if (!response.ok) throw new Error(`Chargement des polices impossible : ${response.status}`);
      await cache.put(stylesheet, response.clone());
      const fontUrls = [...(await response.text()).matchAll(/url\((https:\/\/fonts\.gstatic\.com\/[^)]+)\)/g)]
        .map(match => match[1]);
      await Promise.all(fontUrls.map(async url => {
        const font = await fetch(url);
        if (font.ok) await cache.put(url, font);
      }));
    } catch (error) {
      console.warn('Polices distantes non précachées', error);
    }
  }
}

self.addEventListener('install', event => {
  event.waitUntil((async () => {
    const cache = await caches.open(CACHE_NAME);
    await cache.addAll(FILES.map(path => new URL(path, self.registration.scope)));
    await cacheFonts(cache);

    const dataResponse = await fetch(new URL('./data/cartes.json', self.registration.scope));
    if (!dataResponse.ok) throw new Error(`Impossible de précacher les cartes : ${dataResponse.status}`);
    const cards = await dataResponse.json();
    // Seuls les logos sont préchargés : les photos d'une carte ne se téléchargent qu'une fois la carte gagnée
    // (puis restent en cache pour le hors-ligne). Modifié par Claude (IA).
    const media = new Set(cards.map(card => card.logo).filter(Boolean));
    await Promise.all([...media].map(async path => {
      const url = new URL(path, self.registration.scope);
      try {
        const response = await fetch(url);
        if (response.ok) await cache.put(url, response);
        else console.warn(`Média introuvable pendant la mise en cache : ${url}`);
      } catch (error) {
        console.warn(`Média non précaché : ${url}`, error);
      }
    }));

    await self.skipWaiting();
  })());
});

self.addEventListener('activate', event => {
  event.waitUntil((async () => {
    const names = await caches.keys();
    await Promise.all(names.filter(name => name.startsWith('bolidex-') && name !== CACHE_NAME && name !== PHOTOS)
      .map(name => caches.delete(name)));
    // Anciennes photos venues de GitHub, remplacées par celles de Cloudflare : on libère la place. (Claude, IA)
    const photos = await caches.open(PHOTOS);
    for (const demande of await photos.keys()) {
      const u = new URL(demande.url);
      if (u.origin === self.location.origin && u.pathname.includes('/images/voitures/')) await photos.delete(demande);
    }
    await self.clients.claim();
  })());
});

// GitHub Pages laisse les navigateurs garder les fichiers 10 minutes sans rien redemander. Pour qu'une nouvelle
// version arrive plus vite, l'appli redemande au serveur, au plus une fois toutes les 5 minutes, si son code et ses
// cartes ont changé (petite question au serveur, rien n'est retéléchargé s'ils sont identiques). (Isaac, Claude IA)
const VERIF_DELAI = 5 * 60e3;
const derniereVerif = new Map(); // une date par fichier (code, style, cartes)

self.addEventListener('fetch', event => {
  const request = event.request;
  if (request.method !== 'GET') return;

  // Photo venue de Cloudflare : demandée en mode « cors », sinon le navigateur la montre mais refuse de la garder
  // pour le hors-ligne. Sans réponse, on prend celle gardée sur le téléphone. (Claude, IA, 31/12/2026)
  if (request.url.startsWith(PHOTOS_SITE)) {
    event.respondWith((async () => {
      const cache = await caches.open(PHOTOS);
      try {
        const response = await fetch(request.url, {mode: 'cors', credentials: 'omit'});
        if (response.ok) await cache.put(request.url, response.clone());
        return response;
      } catch (error) {
        const cached = await cache.match(request.url, {ignoreVary: true});
        return cached || fetch(request);
      }
    })());
    return;
  }

  const url = new URL(request.url);
  const sameOrigin = url.origin === self.location.origin;
  const dataRequest = sameOrigin && url.pathname.endsWith('/data/cartes.json');
  const appShell = sameOrigin && /\/(css\/app\.css|js\/(app|serveur|tirage|demarrage)\.js|manifest(-admin)?\.json)$/.test(url.pathname);
  const mediaRequest = sameOrigin && /\/images\/logos\//.test(url.pathname);
  const navigation = request.mode === 'navigate';
  const googleFont = url.hostname === 'fonts.googleapis.com' || url.hostname === 'fonts.gstatic.com';

  if (navigation || dataRequest || appShell || mediaRequest) {
    event.respondWith((async () => {
      const cache = await caches.open(mediaRequest ? PHOTOS : CACHE_NAME);
      try {
        let response;
        if ((dataRequest || appShell || navigation) && Date.now() - (derniereVerif.get(url.pathname) || 0) > VERIF_DELAI) {
          derniereVerif.set(url.pathname, Date.now());
          response = await fetch(request.url, {cache: 'no-cache', credentials: 'same-origin'});
        } else response = await fetch(request);
        if (response.ok) await cache.put(request, response.clone());
        return response;
      } catch (error) {
        const cached = await cache.match(request) || (navigation
          ? await cache.match(new URL('./index.html', self.registration.scope))
          : null);
        if (cached) return cached;
        throw error;
      }
    })());
    return;
  }

  if (!sameOrigin && !googleFont) return;
  event.respondWith((async () => {
    const cache = await caches.open(CACHE_NAME);
    const cached = await cache.match(request);
    if (cached) return cached;
    const response = await fetch(request);
    if (response.ok) await cache.put(request, response.clone());
    return response;
  })());
});
