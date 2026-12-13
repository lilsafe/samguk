// 한 판 천하 · 오프라인 캐시 (화면은 네트워크 우선, 그림은 캐시 우선)
const C='hpch-v1', CORE=['./','./index.html','./icon-192.png','./icon-512.png','./manifest.webmanifest'];
self.addEventListener('install',e=>{ e.waitUntil(caches.open(C).then(c=>c.addAll(CORE)).then(()=>self.skipWaiting())); });
self.addEventListener('activate',e=>{ e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==C).map(k=>caches.delete(k)))).then(()=>self.clients.claim())); });
self.addEventListener('fetch',e=>{ const u=new URL(e.request.url); if(e.request.method!=='GET'||u.origin!==location.origin) return;
  if(e.request.mode==='navigate'||u.pathname.endsWith('.html')){ e.respondWith(fetch(e.request).then(r=>{ const cp=r.clone(); caches.open(C).then(c=>c.put('./index.html',cp)); return r; }).catch(()=>caches.match('./index.html'))); return; }
  e.respondWith(caches.match(e.request).then(m=>m||fetch(e.request))); });
