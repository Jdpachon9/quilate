// Quilate sin señal, solo en la app instalada a mano desde el menú del navegador (la página no ofrece instalarla):
// guarda una copia en el celular para que abra aunque no haya internet. En el navegador no se registra.
// La página se pide primero a la red, para tener siempre lo último; si la red no responde en 3,5 segundos
// o no hay señal, se muestra la copia guardada. Los íconos y las imágenes salen de la copia y se
// actualizan por detrás. El video no se guarda: pesa mucho y solo se ve con señal.
const VERSION = 'quilate-2027-01-02';
const BASICO = [
  './',
  'app.js',
  'contratos.js',
  'sellos/2027-01-02.json',
  'sellos/2027-01-02.txt',
  'marco.js',
  'privacidad.html',
  'manifest.webmanifest',
  'portada.jpg',
  'marca/quilate-icono-180.png',
  'marca/jd-linea.svg',
  'marca/jd-marca-blanca.svg',
  'marca/jd-icono-redondo.svg',
  'marca/app/icono-192.png',
  'marca/app/icono-512.png',
  'marca/app/icono-maskable-192.png',
  'marca/app/icono-maskable-512.png'
];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(VERSION).then(c => c.addAll(BASICO)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', e => {
  e.waitUntil(
    caches.keys()
      .then(ks => Promise.all(ks.filter(k => k !== VERSION).map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

// La app vive en una sola página: / y /index.html son la misma.
function llave(url) {
  const u = new URL(url);
  u.search = ''; u.hash = '';
  if (u.href === self.registration.scope + 'index.html') return self.registration.scope;
  return u.href;
}

function primeroRed(req, e) {
  const k = llave(req.url);
  const red = fetch(req).then(res => {
    if (res && res.ok) {
      const copia = res.clone();
      e.waitUntil(caches.open(VERSION).then(c => c.put(k, copia)));
    }
    return res;
  });
  e.waitUntil(red.catch(() => null));
  return new Promise(resolve => {
    let listo = false;
    const dar = r => { if (!listo && r) { listo = true; resolve(r); } };
    const t = setTimeout(() => caches.match(k).then(dar), 3500);
    red.then(r => { clearTimeout(t); dar(r); })
      .catch(() => {
        clearTimeout(t);
        caches.match(k)
          .then(r => r || caches.match(self.registration.scope))
          .then(r => { if (!listo) { listo = true; resolve(r || Response.error()); } });
      });
  });
}

function primeroCopia(req, e) {
  const k = llave(req.url);
  return caches.open(VERSION).then(c => c.match(k).then(guardado => {
    const red = fetch(req).then(res => {
      if (res && res.ok && res.type === 'basic') e.waitUntil(c.put(k, res.clone()));
      return res;
    });
    e.waitUntil(red.catch(() => null));
    return guardado || red;
  }));
}

self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const u = new URL(req.url);
  if (u.origin !== self.location.origin) return;
  if (req.headers.has('range') || u.pathname.endsWith('.mp4')) return;
  // La página y su programa van juntos: los dos se piden primero a la red, para que nunca queden de versiones distintas
  if (req.mode === 'navigate' || u.pathname.endsWith('.js')) { e.respondWith(primeroRed(req, e)); return; }
  e.respondWith(primeroCopia(req, e));
});
