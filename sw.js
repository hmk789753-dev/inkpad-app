/* Offline support: the app and its files are kept on the device after the first visit. */
const VERSION = "inkpad-v16";
const CORE = ["./", "index.html", "fonts.css", "vendor/jspdf.umd.min.js", "vendor/pdf.min.js", "vendor/pdf.worker.min.js", "manifest.webmanifest",
  "icons/doodle-logo.png", "icons/icon-192.png", "icons/icon-512.png", "icons/icon-maskable-512.png", "icons/apple-touch-icon.png"];

self.addEventListener("install", e => {
  e.waitUntil(caches.open(VERSION).then(c => c.addAll(CORE)).then(() => self.skipWaiting()));
});

self.addEventListener("activate", e => {
  e.waitUntil((async () => {
    for (const k of await caches.keys()) if (k !== VERSION) await caches.delete(k);
    await self.clients.claim();
    // fetch every font file in the background so all Korean letters work offline later
    try{
      const css = await (await fetch("fonts.css")).text(), c = await caches.open(VERSION);
      const files = [...css.matchAll(/url\(([^)]+\.woff2)\)/g)].map(m => m[1]);
      for (let i = 0; i < files.length; i += 12)
        await Promise.all(files.slice(i, i + 12).map(async u => { if (!(await c.match(u))) await c.add(u).catch(() => {}); }));
    }catch(_){}
  })());
});

self.addEventListener("fetch", e => {
  const req = e.request, url = new URL(req.url);
  if (req.method !== "GET" || url.origin !== location.origin) return;
  if (req.mode === "navigate"){
    // the page itself: newest when online, saved copy when offline
    e.respondWith(fetch(req).then(r => { const copy = r.clone(); caches.open(VERSION).then(c => c.put("index.html", copy)); return r; })
      .catch(() => caches.match("index.html")));
    return;
  }
  e.respondWith(caches.match(req).then(hit => hit || fetch(req).then(r => {
    if (r.ok){ const copy = r.clone(); caches.open(VERSION).then(c => c.put(req, copy)); }
    return r;
  })));
});
