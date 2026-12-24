const CACHE='snk-garage-v7.5.1';
const SHELL=['./','./index.html','./styles.css?v=7.5.1','./ui.css?v=7.5.1','./app.js?v=7.5.1','./parser.js','./scanner.js','./finance.js','./engineering.js?v=7.5.1','./ecu-lab.js?v=7.5.1','./calibration-lab.js?v=7.5.1','./dataset-lab.js?v=7.5.1','./neural-lab.js?v=7.5.1','./autoencoder-lab.js?v=7.5.1','./bench-lab.js?v=7.5.1','./navigation-lab.js?v=7.5.1','./fleet-lab.js?v=7.5.1','./key-service.js?v=7.5.1','./obd-dtc.js?v=7.5.1','./manifest.webmanifest','./icon.svg','./assets/vehicles/toyota-corolla-2011-catalog.avif?v=7.5.1'];
self.addEventListener('install', event => event.waitUntil(caches.open(CACHE).then(cache=>cache.addAll(SHELL.map(path=>new Request(path,{cache:'reload'})))).then(()=>self.skipWaiting())));
self.addEventListener('activate', event => event.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(key=>key.startsWith('snk-garage-')&&key!==CACHE).map(key=>caches.delete(key)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',event=>{
 if(event.request.method!=='GET')return;
 const url=new URL(event.request.url);if(url.origin!==self.location.origin)return;
 if(event.request.mode==='navigate'){
   event.respondWith(fetch(event.request).then(response=>{if(response.ok){const clone=response.clone();caches.open(CACHE).then(c=>c.put('./index.html',clone));}return response;}).catch(()=>caches.match('./index.html')));return;
 }
 // Versioned static resources use their exact version, without overwriting a prior release's cache.
 const versioned=url.searchParams.has('v');
 if(versioned){event.respondWith(caches.match(event.request).then(cached=>cached||fetch(event.request).then(response=>{if(response.ok){const clone=response.clone();caches.open(CACHE).then(c=>c.put(event.request,clone));}return response;})));return;}
 event.respondWith(fetch(event.request).then(response=>{if(response.ok){const clone=response.clone();caches.open(CACHE).then(c=>c.put(event.request,clone));}return response;}).catch(()=>caches.match(event.request)));
});
