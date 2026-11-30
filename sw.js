const VER='shiraz-bus-v22';
const SHELL=['./','./index.html','./manifest.webmanifest','./icons/icon-192.png','./icons/icon-512.png'];
const API=/translate\.googleapis\.com|translate\.google\.com|translate\.google\.cn|api\.neshan\.org|router\.project-osrm\.org|overpass-api\.de|nominatim\.openstreetmap\.org/;
self.addEventListener('install',e=>{e.waitUntil(caches.open(VER).then(c=>c.addAll(SHELL)).then(()=>self.skipWaiting()));});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==VER).map(x=>caches.delete(x)))).then(()=>self.clients.claim()));});
self.addEventListener('fetch',e=>{
  const r=e.request;
  if(r.method!=='GET')return;
  const u=new URL(r.url);
  if(u.pathname.startsWith('/api/')||u.pathname.startsWith('/assets/')||u.pathname.startsWith('/tts/'))return; // سرور صدا: همیشه شبکه
  if(API.test(u.host))return; // live APIs: always network (app has own caches)
  if(r.mode==='navigate'){
    e.respondWith(fetch(r).then(x=>{const c=x.clone();caches.open(VER).then(h=>h.put('./index.html',c));return x;}).catch(()=>caches.match('./index.html')));
    return;
  }
  // static assets (fonts, map SDK, icons): stale-while-revalidate
  e.respondWith(caches.match(r).then(hit=>{
    const net=fetch(r).then(x=>{if(x&&(x.ok||x.type==='opaque')){const c=x.clone();caches.open(VER).then(h=>h.put(r,c));}return x;}).catch(()=>hit);
    return hit||net;
  }));
});
