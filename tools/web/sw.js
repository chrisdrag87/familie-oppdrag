/* Sender alt tavla spør om, til Python-koden i den ytre siden. Ingenting forlater nettleseren. */
'use strict';
self.addEventListener('install', function () { self.skipWaiting(); });
self.addEventListener('activate', function (e) { e.waitUntil(self.clients.claim()); });
const LIVE = /^(.*\/)live\/(\w+)(\/.*)$/;

async function ask(id, request, path) {
  const raw = request.method === 'POST' ? await request.arrayBuffer() : null;
  const shells = (await self.clients.matchAll({ type: 'window', includeUncontrolled: true })).filter(function (c) { return !LIVE.test(new URL(c.url).pathname); });
  if (!shells.length) { return new Response('', { status: 503 }); }
  return new Promise(function (done) {
    const line = new MessageChannel();
    line.port1.onmessage = function (m) { done(new Response(m.data.body, { status: m.data.status, headers: { 'Content-Type': m.data.type, 'Cache-Control': 'no-store' } })); };
    // Er demoen åpen i flere faner, svarer bare den som eier denne tavla
    shells.forEach(function (c, i) {
      const own = i === 0 ? line : new MessageChannel();
      if (own !== line) { own.port1.onmessage = line.port1.onmessage; }
      c.postMessage({ id: id, method: request.method, path: path, key: request.headers.get('X-Tavle') || '', raw: raw }, [own.port2]);
    });
    setTimeout(function () { done(new Response('', { status: 504 })); }, 20000);
  });
}

self.addEventListener('fetch', function (e) {
  const url = new URL(e.request.url);
  if (url.origin !== self.location.origin) { return; }
  const own = LIVE.exec(url.pathname);
  if (own) { e.respondWith(ask(own[2], e.request, own[3] + url.search)); return; }
  if (!e.clientId || e.request.mode === 'navigate') { return; }
  e.respondWith(self.clients.get(e.clientId).then(function (c) {
    const from = c && LIVE.exec(new URL(c.url).pathname);
    return from ? ask(from[2], e.request, url.pathname + url.search) : fetch(e.request);
  }));
});
