"""Run on dist after preparing changes to refresh the Accord offline file list."""
import hashlib
import json
from pathlib import Path
import sys

dist = Path(sys.argv[1]).resolve(strict=True)
entry = ['index.html', 'workshop/index.html']
# features.js uses atlas-data.js. studio-models.js also uses assemblies.js.
exclude = {'sw.js', 'workshop/sw.js', 'app.js', 'hub.js', 'styles.css', 'hub.css'}
kinds = ('.js', '.mjs', '.json', '.css', '.webmanifest', '.webp', '.jpg', '.jpeg',
         '.avif', '.png', '.ico', '.svg', '.woff2', '.woff', '.ttf', '.otf',
         '.bin', '.gif', '.wasm', '.glb')
names = [f.relative_to(dist).as_posix() for f in dist.rglob('*')
         if f.is_file() and f.suffix.lower() in kinds
         and f.relative_to(dist).as_posix() not in exclude
         and not any(part.startswith('.') for part in f.relative_to(dist).parts)]

def priority(path):
    return (path.startswith(('assets/diagrams/', 'workshop/media/', 'workshop/models/')), path)

manifest = {}
for name in entry + sorted(names, key=priority):
    path = './'+name.removesuffix('index.html')
    manifest[path] = hashlib.sha256((dist/name).read_bytes()).hexdigest()[:24]
packed = json.dumps(manifest, indent=1, ensure_ascii=True)
version = hashlib.sha256(packed.encode()).hexdigest()[:24]
worker = """// Generated from the combined Hub and Workshop publish directory.
const build = '%s';
const manifest = %s;
""" % (version, packed)
worker += r"""
const scope = self.registration.scope;
const prefix = 'accord-hub-v1:' + scope + ':';
const bucket = prefix + build;
const names = Object.keys(manifest);
const cacheKeys = new Set(names.map(name => new URL(name, scope).href));
const meta = new URL('.accord-hub-cache-version', scope).href;
let done = 0;

async function notify(state) {
  try {
    for (const client of await self.clients.matchAll({includeUncontrolled:true, type:'window'})) {
      if (client.url.startsWith(scope))
        client.postMessage({type:'accord-cache', state, done, total:names.length});
    }
  } catch {}
}
async function fill() {
  const store = await caches.open(bucket);
  let previous, fingerprints = {};
  try {
    const prev = (await caches.keys()).filter(n => n.startsWith(prefix) && n !== bucket).pop();
    if (prev) {
      previous = await caches.open(prev);
      fingerprints = await (await previous.match(meta)).json();
    }
  } catch {}
  let cursor = 0, failure;
  async function cacheOne(file) {
    const url = new URL(file, scope).href;
    if (fingerprints[file] === manifest[file]) {
      const old = await previous.match(url, {ignoreVary:true});
      if (old) {
        await store.put(url, old);
        return;
      }
    }
    for (let attempt = 0; ; attempt++) {
      try {
        const res = await fetch(url, {cache:'reload', mode:'same-origin', redirect:'error'});
        if (res.status !== 200 || (!file.endsWith('/') && /text\/html/i.test(res.headers.get('content-type') || '')))
          throw new Error('Offline download failed for ' + file);
        await store.put(url, res);
        return;
      } catch (error) {
        if (attempt >= 2 || error.name === 'QuotaExceededError') throw error;
        await new Promise(resolve => setTimeout(resolve, 550 * (attempt + 1)));
      }
    }
  }
  async function lane() {
    while (!failure && cursor < names.length) {
      const file = names[cursor++];
      try {
        await cacheOne(file);
        done++;
        if (done % 12 === 0) await notify('saving');
      } catch (error) { failure = error; }
    }
  }
  await notify('saving');
  await Promise.all(Array.from({length:6}, lane));
  if (failure) throw failure;
  await store.put(meta, new Response(JSON.stringify(manifest)));
}
self.addEventListener('install', event => event.waitUntil((async () => {
  try {
    await fill();
    await self.skipWaiting();
  } catch (error) {
    await notify('error');
    if (!self.registration.active) await caches.delete(bucket);
    throw error;
  }
})()));
self.addEventListener('activate', event => event.waitUntil((async () => {
  await self.clients.claim();
  done = names.length;
  await notify('ready');
  for (const key of await caches.keys()) {
    if (key.startsWith(prefix) && key !== bucket) await caches.delete(key);
  }
})()));
self.addEventListener('fetch', event => {
  const req = event.request;
  if (req.method !== 'GET' || req.headers.has('Range') || !req.url.startsWith(scope)) return;
  const url = new URL(req.url);
  url.search = '';
  url.hash = '';
  if (url.pathname.endsWith('/index.html')) url.pathname = url.pathname.slice(0,-10);
  if (!cacheKeys.has(url.href)) return;
  event.respondWith((async () => {
    try {
      const response = await (await caches.open(bucket)).match(url.href, {ignoreVary:true});
      if (response) return response;
    } catch {}
    return fetch(req);
  })());
});
"""
(dist / 'sw.js').write_text(worker, encoding='utf-8')
print(f'Accord offline build {version}: {len(manifest)} files ({sum((dist/k).stat().st_size for k in entry+names):,} bytes).')
