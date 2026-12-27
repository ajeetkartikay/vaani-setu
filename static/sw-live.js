// For the server build: when the host has stopped the server, a returning visitor gets the app's screens from this device
// instead of the host's error page, and the page then waits for the server. Nothing a person says is stored.
const CACHE = "vaani-setu-live";
let asleep = 0;          // until then every file comes from the device, so that all of them are from the same version

addEventListener("install", (e) => { e.waitUntil(skipWaiting()); });
addEventListener("activate", (e) => { e.waitUntil(clients.claim()); });
addEventListener("fetch", (e) => {
  const url = new URL(e.request.url); if (e.request.method !== "GET" || url.origin !== location.origin || url.pathname.includes("/api/")) return;
  const page = e.request.mode === "navigate", name = page ? "./" : e.request;
  e.respondWith((async () => {
    const box = await caches.open(CACHE), saved = await box.match(name);
    if (saved && !page && Date.now() < asleep) return saved;
    const fresh = fetch(page ? new Request(e.request.url, { cache: "no-cache" }) : e.request).then(async (r) => { if (r.ok && r.headers.get("X-Vaani-Setu")) { await box.put(name, r.clone()); return r; } return r.headers.get("X-Vaani-Setu") ? r : Promise.reject(r); });
    if (!saved) return fresh.catch((r) => (r instanceof Response ? r : Response.error()));
    try { const r = await Promise.race([fresh, new Promise((_, no) => { setTimeout(no, 5000); })]); if (page) asleep = 0; return r; } catch { fresh.catch(() => {}); if (page) asleep = Date.now() + 60000; return saved; }
  })());
});
// The first visit loads its files before this worker is in charge, so the page asks for them once more.
addEventListener("message", (e) => { if (e.data && e.data.keep) e.waitUntil(caches.open(CACHE).then((box) => Promise.all(e.data.keep.map(async (u) => { const r = await fetch(u); if (r.ok && r.headers.get("X-Vaani-Setu")) await box.put(u, r); })))); });
