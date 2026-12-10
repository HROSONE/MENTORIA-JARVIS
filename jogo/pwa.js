// PWA do Hryz City: registra o service worker e controla os botões "Instalar".
// Script comum (não-módulo), carregado no <head> para pegar o evento beforeinstallprompt antes do jogo carregar.
(function () {
  const ehStandalone = () => matchMedia('(display-mode: fullscreen)').matches || matchMedia('(display-mode: standalone)').matches || navigator.standalone === true;
  const ehIOS = /iphone|ipad|ipod/i.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
  let pedido = null;

  if ('serviceWorker' in navigator && location.protocol !== 'file:' && !/[?&]semsw\b/.test(location.search)) {
    addEventListener('load', () => navigator.serviceWorker.register('/sw.js').catch(() => {}));
  }

  function botoes() { return document.querySelectorAll('.btn-instalar'); }
  function atualizar() {
    const mostrar = !ehStandalone() && (pedido || ehIOS);
    botoes().forEach(b => b.classList.toggle('oculto', !mostrar));
    document.documentElement.classList.toggle('app-instalado', ehStandalone());
  }
  function avisar(txt) {
    let el = document.getElementById('aviso-instalar');
    if (!el) {
      el = document.createElement('div');
      el.id = 'aviso-instalar';
      el.addEventListener('click', () => el.classList.add('oculto'));
      document.body.appendChild(el);
    }
    el.innerHTML = txt;
    el.classList.remove('oculto');
    clearTimeout(el._t); el._t = setTimeout(() => el.classList.add('oculto'), 9000);
  }

  async function instalar(ev) {
    ev?.stopPropagation();
    if (pedido) {
      pedido.prompt();
      const r = await pedido.userChoice.catch(() => null);
      if (r?.outcome === 'accepted') pedido = null;
      atualizar();
    } else if (ehIOS) {
      avisar('Para instalar no iPhone: toque em <b>Compartilhar</b> <span style="font-size:15px">⬆️</span> e depois em <b>Adicionar à Tela de Início</b>.');
    } else {
      avisar('Abra o menu do Chrome <b>⋮</b> e toque em <b>Instalar app</b> (ou <b>Adicionar à tela inicial</b>).');
    }
  }

  addEventListener('beforeinstallprompt', e => { e.preventDefault(); pedido = e; atualizar(); });
  addEventListener('appinstalled', () => { pedido = null; atualizar(); avisar('Hryz City instalado! Abra pelo ícone na tela inicial.'); });
  document.addEventListener('DOMContentLoaded', () => {
    botoes().forEach(b => b.addEventListener('click', instalar));
    atualizar();
  });
  window.__pwa = { instalar, estado: () => ({ standalone: ehStandalone(), temPedido: !!pedido, ios: ehIOS }) };
})();
