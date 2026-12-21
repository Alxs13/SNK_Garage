const CACHE='snk-garage-v5.9.1';
const SHELL=['./','./index.html','./styles.css?v=5.9.1','./ui.css?v=5.9.1','./app.js?v=5.9.1','./parser.js','./scanner.js','./finance.js','./manifest.webmanifest','./icon.svg','./assets/vehicles/chevrolet-sail-2013.svg?v=5.9.1','./assets/vehicles/suzuki-swift-2014.svg?v=5.9.1','./assets/vehicles/suzuki-spresso-2023.svg?v=5.9.1','./assets/vehicles/toyota-corolla-2017.svg?v=5.9.1'];
self.addEventListener('install', event => event.waitUntil(caches.open(CACHE).then(cache=>cache.addAll(SHELL)).then(()=>self.skipWaiting())));
self.addEventListener('activate', event => event.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(key=>key.startsWith('snk-garage-')&&key!==CACHE).map(key=>caches.delete(key)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',event=>{
 if(event.request.method!=='GET')return;
 const url=new URL(event.request.url);if(url.origin!==self.location.origin)return;
 if(event.request.mode==='navigate'){
   event.respondWith(fetch(event.request).then(response=>{if(response.ok){const clone=response.clone();caches.open(CACHE).then(c=>c.put('./index.html',clone));}return response;}).catch(()=>caches.match('./index.html')));return;
 }
 event.respondWith(fetch(event.request).then(response=>{if(response.ok){const clone=response.clone();caches.open(CACHE).then(c=>c.put(event.request,clone));}return response;}).catch(()=>caches.match(event.request)));
});
