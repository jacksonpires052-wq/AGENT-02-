/* App de acessos: busca sempre a versao nova e guarda uma copia para abrir sem internet. Os numeros nunca ficam guardados aqui. */
const C = "acessos-v1";
self.addEventListener("install", () => self.skipWaiting());
self.addEventListener("activate", e => e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== C).map(k => caches.delete(k)))).then(() => self.clients.claim())));
self.addEventListener("fetch", e => {
  const u = new URL(e.request.url);
  if (e.request.method !== "GET" || u.origin !== location.origin || !u.pathname.startsWith("/acessos/")) return;
  e.respondWith(fetch(e.request).then(r => { if (r.ok) { const c = r.clone(); caches.open(C).then(k => k.put(e.request, c)); } return r; }).catch(() => caches.match(e.request)));
});
