/* Captain's Count: offline support for the installed app.
   Same strategy as Rummikub and Hand & Foot:
   - The game's own files: NETWORK FIRST, falling back to the saved copy. Online you always get
     the latest version; offline the saved copy opens. A network answer is only used, and only
     saved, if it's a clean 200 from this site itself, not a redirect from a login portal.
     No answer within 4 seconds = saved copy (the download keeps going and is saved for next time).
   - The whole game (code, drawings and every recording) is inside index.html, so that one file
     is the game. Opening the site at ".../" or ".../index.html" shares one saved copy, so the
     big file is only stored once.
   - Nothing else is fetched from other sites, so there's nothing else to handle.
   Bump CACHE when the APP_SHELL list changes. */
const CACHE = 'cc-app-v1';
const APP_SHELL = [
  './index.html',
  './manifest.webmanifest',
  './icon-192.png',
  './icon-512.png',
  './icon-maskable-512.png',
  './apple-touch-icon.png',
];
const NETWORK_TIMEOUT_MS = 4000;

self.addEventListener('install', event => {
  event.waitUntil(caches.open(CACHE).then(c => c.addAll(APP_SHELL)).then(() => self.skipWaiting()));
});
self.addEventListener('activate', event => {
  event.waitUntil(
    caches.keys()
      .then(keys => Promise.all(keys.filter(k => k.startsWith('cc-app-') && k !== CACHE).map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});
function isTrustworthy(res) { return !!res && res.status === 200 && res.type === 'basic' && !res.redirected; }
// The page itself is always saved as index.html, whichever address it was opened at.
function cacheKey(request) {
  const url = new URL(request.url);
  if (request.mode === 'navigate' || url.pathname.endsWith('/')) return new URL('./index.html', self.registration.scope).href;
  return request;
}
async function networkFirst(request) {
  const cache = await caches.open(CACHE);
  const key = cacheKey(request);
  const network = fetch(request).then(res => { if (isTrustworthy(res)) cache.put(key, res.clone()); return res; });
  try {
    const res = await Promise.race([network, new Promise((_, rej) => setTimeout(() => rej(new Error('timeout')), NETWORK_TIMEOUT_MS))]);
    if (isTrustworthy(res)) return res;
    throw new Error('untrustworthy response');
  } catch (e) {
    network.catch(() => {});
    const saved = await cache.match(key, { ignoreSearch: true });
    if (saved) return saved;
    return network;
  }
}
self.addEventListener('fetch', event => {
  const request = event.request;
  if (request.method !== 'GET') return;
  const url = new URL(request.url);
  if (url.origin === self.location.origin) event.respondWith(networkFirst(request));
});
