// Lets the installed app open without a connection. Only this site's own files are kept; nothing a person says is stored.
const CACHE = "vaani-setu-__BUILD__";
const SHELL = ["./", "app.css", "app.js", "art.js", "engine-worker.js", "engine.zip", "icon.svg", "manifest.webmanifest",
  "pyodide/pyodide.mjs", "pyodide/pyodide.asm.mjs", "pyodide/pyodide.asm.wasm", "pyodide/python_stdlib.zip", "pyodide/pyodide-lock.json"];

addEventListener("install", (e) => { e.waitUntil(caches.open(CACHE).then((c) => c.addAll(SHELL)).then(() => skipWaiting())); });
addEventListener("activate", (e) => {
  e.waitUntil(caches.keys().then((all) => Promise.all(all.filter((k) => k.startsWith("vaani-setu-") && k !== CACHE).map((k) => caches.delete(k)))).then(() => clients.claim()));
});
addEventListener("fetch", (e) => {
  const url = new URL(e.request.url);
  if (e.request.method !== "GET" || url.origin !== location.origin) return;
  const keep = async (r) => { if (r.ok) (await caches.open(CACHE)).put(e.request, r.clone()); return r; };
  const saved = () => caches.match(e.request, { ignoreSearch: true });
  // The runtime and the fonts never change within a build, so they come from the cache; everything else is fetched fresh first.
  if (/\/(pyodide|fonts)\//.test(url.pathname)) e.respondWith(saved().then((r) => r || fetch(e.request).then(keep)));
  else e.respondWith(fetch(e.request).then(keep).catch(async () => (await saved()) || Response.error()));
});
