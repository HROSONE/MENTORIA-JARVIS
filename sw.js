// Service worker do Hryz City (PWA).
// - Código do jogo (HTML/JS/CSS): rede primeiro, cache se estiver offline → atualizações chegam na hora.
// - Modelos, imagens, sons e o Three.js do CDN: cache primeiro → abre rápido e não baixa 80 MB de novo.
// Ao mudar a estratégia, troque VERSAO para limpar os caches antigos.
const VERSAO = 'hryz-v1';
const CACHE_CODIGO = `${VERSAO}-codigo`;
const CACHE_PESADO = `${VERSAO}-pesado`;
const ESSENCIAIS = ['/', '/index.html', '/manifest.webmanifest', '/jogo/pwa/icone-192.png', '/jogo/pwa/capa-carregamento-960.webp'];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE_CODIGO).then(c => c.addAll(ESSENCIAIS)).catch(() => {}));
  self.skipWaiting();
});

self.addEventListener('activate', e => {
  e.waitUntil((async () => {
    for (const k of await caches.keys()) if (!k.startsWith(VERSAO)) await caches.delete(k);
    await self.clients.claim();
  })());
});

const PESADO = /\.(glb|gltf|bin|webp|png|jpe?g|ktx2|hdr|mp3|wav|ogg|m4a|woff2?)$/i;

self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  const mesmaOrigem = url.origin === self.location.origin;
  const cdn = url.hostname === 'cdn.jsdelivr.net' || url.hostname === 'fonts.gstatic.com' || url.hostname === 'fonts.googleapis.com';
  if (!mesmaOrigem && !cdn) return;                       // API do Gemini, etc.: direto na rede
  if (req.headers.has('range')) return;                   // vídeo/áudio em pedaços: deixa o navegador cuidar

  if (cdn || (mesmaOrigem && PESADO.test(url.pathname))) {
    e.respondWith((async () => {
      const cache = await caches.open(CACHE_PESADO);
      const salvo = await cache.match(req);
      if (salvo) return salvo;
      const resp = await fetch(req);
      if (resp.ok || resp.type === 'opaque') cache.put(req, resp.clone()).catch(() => {});
      return resp;
    })());
    return;
  }

  e.respondWith((async () => {
    const cache = await caches.open(CACHE_CODIGO);
    try {
      const resp = await fetch(req);
      if (resp.ok) cache.put(req, resp.clone()).catch(() => {});
      return resp;
    } catch (err) {
      const salvo = await cache.match(req, { ignoreSearch: req.mode === 'navigate' });
      if (salvo) return salvo;
      if (req.mode === 'navigate') { const raiz = await cache.match('/index.html'); if (raiz) return raiz; }
      throw err;
    }
  })());
});
