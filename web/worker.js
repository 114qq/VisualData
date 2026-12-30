// Cache only the public, same-origin application files in this installation.
const scope = self.registration.scope;
const prefix = "visualdata:" + scope + ":";
const version = prefix + "__REVISION__";
const files = __FILES__.map(name => new URL(name, scope).href);
const shell = new URL("index.html", scope).href;

self.addEventListener("install", event => {
  event.waitUntil(caches.open(version).then(cache => cache.addAll(
    files.map(url => new Request(url, { cache: "reload" }))
  )));
});

self.addEventListener("activate", event => {
  event.waitUntil((async () => {
    for (const name of await caches.keys()) {
      if (name.startsWith(prefix) && name !== version) await caches.delete(name);
    }
    await self.clients.claim();
  })());
});

// A controller can survive storage eviction. Check this worker's version only,
// without fetching files, caching user input or reading the WASM body again.
self.addEventListener("message", event => {
  const port = event.ports[0];
  if (event.data !== "vdcode:offline-ready" || !port) return;
  event.waitUntil((async () => {
    let complete = false;
    try {
      if (await caches.has(version)) {
        const cache = await caches.open(version);
        const present = new Set((await cache.keys()).map(request => request.url));
        complete = files.every(url => present.has(url));
      }
    } catch { /* Storage may be blocked. Keep the application usable online. */ }
    port.postMessage(complete);
    port.close();
  })());
});

self.addEventListener("fetch", event => {
  if (event.request.method !== "GET") return;
  const url = new URL(event.request.url);
  if (url.origin !== self.location.origin) return;
  url.search = "";
  const key = url.href === scope ? shell : url.href;
  if (!files.includes(key)) return;
  event.respondWith(caches.open(version).then(async cache =>
    (await cache.match(key)) || fetch(event.request)
  ));
});
