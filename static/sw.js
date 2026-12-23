const CACHE_NAME = 'ann-v1';
const urlsToCache = [
  '/',
  '/static/ANN.css',
  '/static/js/app.js',
  '/static/manifest.json',
];

self.addEventListener('install', event => {
  event.waitUntil(
    caches.open(CACHE_NAME).then(cache => cache.addAll(urlsToCache))
  );
});

self.addEventListener('fetch', event => {
  event.respondWith(
    caches.match(event.request).then(response => {
      return response || fetch(event.request);
    })
  );
});

self.addEventListener('activate', event => {
  event.waitUntil(
    caches.keys().then(keys =>
      Promise.all(keys.filter(k => k !== CACHE_NAME).map(k => caches.delete(k)))
    )
  );
});// In sw.js — cache-first for static, network-first for API
self.addEventListener('fetch', event => {
  if (event.request.url.includes('/api/') || event.request.url.includes('flutterwave')) {
    event.respondWith(fetch(event.request).catch(() => new Response('Offline', {status: 503})));
  } else {
    event.respondWith(caches.match(event.request).then(r => r || fetch(event.request)));
  }
});