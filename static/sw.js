/* ZynBox PWA Service Worker — strictly bypasses all API, auth, admin, media & download traffic */
const CACHE_NAME = 'zynbox-pwa-v3';
const PRECACHE_URLS = [
  '/static/css/zynbox.min.css',
  '/static/img/zynbox-icon.svg',
  '/static/manifest.json',
];

const BYPASS_PREFIXES = ['/api/', '/admin/', '/accounts/', '/media/'];

function shouldBypassRequest(request) {
  if (!request || request.method !== 'GET') {
    return true;
  }
  if (request.headers && request.headers.has('range')) {
    return true;
  }
  let url;
  try {
    url = new URL(request.url);
  } catch {
    return true;
  }
  if (url.origin !== self.location.origin) {
    return true;
  }
  const pathLower = url.pathname.toLowerCase();
  if (BYPASS_PREFIXES.some((prefix) => pathLower.startsWith(prefix))) {
    return true;
  }
  // Never intercept or cache any download route or download query
  if (pathLower.includes('download') || url.search.toLowerCase().includes('download')) {
    return true;
  }
  return false;
}

self.addEventListener('install', (event) => {
  event.waitUntil(
    caches
      .open(CACHE_NAME)
      .then((cache) => cache.addAll(PRECACHE_URLS).catch(() => {}))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches
      .keys()
      .then((keys) =>
        Promise.all(
          keys.filter((key) => key !== CACHE_NAME).map((oldKey) => caches.delete(oldKey))
        )
      )
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', (event) => {
  if (shouldBypassRequest(event.request)) {
    return;
  }

  // Network-first for same-origin static assets & shell pages so installed PWAs always get fresh JS/HTML
  event.respondWith(
    fetch(event.request)
      .then((response) => {
        if (response && response.ok && response.type === 'basic') {
          const url = new URL(event.request.url);
          if (url.pathname.startsWith('/static/')) {
            const copy = response.clone();
            caches.open(CACHE_NAME).then((cache) => cache.put(event.request, copy)).catch(() => {});
          }
        }
        return response;
      })
      .catch(() => caches.match(event.request))
  );
});
