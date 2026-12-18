// KrishiVaani service worker: the app shell works offline; advice needs the server.
const CACHE = "krishivaani-v1";
const SHELL = [
  "/", "/static/styles.css", "/static/app.js", "/static/i18n.js", "/manifest.webmanifest",
  "/static/icons/icon-192.png", "/static/icons/icon-512.png",
  "/static/fonts/baloo-2-latin-500-normal.woff2", "/static/fonts/baloo-2-latin-700-normal.woff2",
  "/static/fonts/baloo-2-latin-800-normal.woff2",
  "/static/fonts/noto-sans-devanagari-devanagari-400-normal.woff2", "/static/fonts/noto-sans-devanagari-devanagari-700-normal.woff2",
  "/static/fonts/noto-sans-telugu-telugu-400-normal.woff2", "/static/fonts/noto-sans-telugu-telugu-700-normal.woff2",
  "/static/fonts/noto-sans-bengali-bengali-400-normal.woff2", "/static/fonts/noto-sans-bengali-bengali-700-normal.woff2",
];
self.addEventListener("install", (e) => { e.waitUntil(caches.open(CACHE).then((c) => c.addAll(SHELL))); self.skipWaiting(); });
self.addEventListener("activate", (e) => {
  e.waitUntil(caches.keys().then((ks) => Promise.all(ks.filter((k) => k !== CACHE).map((k) => caches.delete(k)))));
  self.clients.claim();
});
self.addEventListener("fetch", (e) => {
  const url = new URL(e.request.url);
  if (e.request.method !== "GET" || url.pathname.startsWith("/api/")) return; // always live
  e.respondWith(
    fetch(e.request).then((r) => { const copy = r.clone(); caches.open(CACHE).then((c) => c.put(e.request, copy)); return r; })
      .catch(() => caches.match(e.request))
  );
});
