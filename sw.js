// Vento Nota Treni – çevrimdışı çalışma için önbellek
const CACHE = 'nota-treni-v6';
const FILES = ["./", "index.html", "manifest.webmanifest", "icons/icon.svg", "icons/icon-192.png", "icons/icon-512.png", "icons/apple-touch-icon.png", "ses/allfixed.mp3", "ses/dogrusu.mp3", "ses/far.mp3", "ses/findnote.mp3", "ses/fixed.mp3", "ses/hint.mp3", "ses/levelup.mp3", "ses/n_do.mp3", "ses/n_fa.mp3", "ses/n_la.mp3", "ses/n_mi.mp3", "ses/n_re.mp3", "ses/n_si.mp3", "ses/n_sol.mp3", "ses/near.mp3", "ses/ok1.mp3", "ses/ok2.mp3", "ses/ok3.mp3", "ses/ok4.mp3", "ses/ok5.mp3", "ses/q_do.mp3", "ses/q_fa.mp3", "ses/q_la.mp3", "ses/q_mi.mp3", "ses/q_re.mp3", "ses/q_si.mp3", "ses/q_sol.mp3", "ses/station.mp3", "ses/streak.mp3", "ses/timeup.mp3", "ses/welcome.mp3", "ses/whatnote.mp3"];
self.addEventListener('install', e => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES))); self.skipWaiting(); });
self.addEventListener('activate', e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k))))); self.clients.claim(); });
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET') return;
  const url = new URL(e.request.url);
  const mine = url.origin === location.origin || /fonts\.(googleapis|gstatic)\.com$/.test(url.hostname);
  if (!mine) return;
  // önce önbellek, arka planda güncelle
  e.respondWith(caches.open(CACHE).then(async c => {
    const hit = await c.match(e.request, {ignoreSearch: true});
    const net = fetch(e.request).then(r => { if (r.ok) c.put(e.request, r.clone()); return r; }).catch(() => hit);
    return hit || net;
  }));
});
