// Lets the installed app open without a connection. Only this site's own files are kept; nothing a person says is stored.
const CACHE = "vaani-setu-__BUILD__";
const V = "?v=__BUILD__";
const SHELL = ["./", "app.css" + V, "app.js" + V, "form.js" + V, "form-checks.js" + V, "form-voice.js" + V, "ear.js" + V, "engine-server.js" + V, "pins.js" + V, "pins-find.js" + V, "form-talk.js" + V, "engine-worker.js" + V, "engine.zip" + V, "icon.svg", "manifest.webmanifest" + V,
  "pyodide/pyodide.mjs", "pyodide/pyodide.asm.mjs", "pyodide/pyodide.asm.wasm", "pyodide/python_stdlib.zip", "pyodide/pyodide-lock.json"];

addEventListener("install", (e) => { e.waitUntil(caches.open(CACHE).then((c) => c.addAll(SHELL.map((f) => new Request(f, { cache: "reload" })))).then(() => skipWaiting())); });
addEventListener("activate", (e) => {
  e.waitUntil(caches.keys().then((all) => Promise.all(all.filter((k) => k.startsWith("vaani-setu-") && k !== CACHE).map((k) => caches.delete(k)))).then(() => clients.claim()));
});
addEventListener("fetch", (e) => {
  const url = new URL(e.request.url);
  if (e.request.method !== "GET" || url.origin !== location.origin) return;
  const keep = async (r) => { if (r.ok) (await caches.open(CACHE)).put(e.request, r.clone()); return r; };
  // An exact match only: a file from another build must never stand in for this one.
  const saved = async () => (await caches.open(CACHE)).match(e.request.mode === "navigate" ? "./" : e.request);
  // The runtime, the fonts and the photos never change within a build, so they come from the cache; everything else is fetched fresh first.
  if (/\/(pyodide|fonts|photos)\//.test(url.pathname)) e.respondWith(saved().then((r) => r || fetch(e.request).then(keep)));
  else e.respondWith(fetch(e.request.mode === "navigate" ? new Request(e.request.url, { cache: "no-cache" }) : e.request).then(keep).catch(async () => (await saved()) || Response.error()));
});
