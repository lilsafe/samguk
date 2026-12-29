// 이 폴더는 저장(캐시)하지 않는다. 게임의 오프라인 저장과 섞이지 않게 범위만 나눈다.
self.addEventListener('install',()=>self.skipWaiting());
self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()));
