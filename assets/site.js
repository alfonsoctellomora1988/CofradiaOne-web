const menu=document.querySelector('.menu');
const links=document.querySelector('#links');
const mobile=window.matchMedia('(max-width: 1099px)');
function closeMenu(){links.classList.remove('open');menu.setAttribute('aria-expanded','false');}
menu.addEventListener('click',()=>{const open=links.classList.toggle('open');menu.setAttribute('aria-expanded',String(open));});
links.addEventListener('click',e=>{if(e.target.closest('a'))closeMenu();});
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&links.classList.contains('open')){closeMenu();menu.focus();}});
document.addEventListener('click',e=>{if(!e.target.closest('.nav'))closeMenu();});
mobile.addEventListener('change',closeMenu);

// El formulario nunca se envía por su cuenta: si está abierto, lo hace contacto.js.
document.querySelector('#demo-form')?.addEventListener('submit',e=>e.preventDefault());

/* Entrada editorial de bloques al llegar al viewport; nunca ocultar contenido
   fuera de una animación activa. No animar destinos de enlaces internos. */
(() => {
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)');
  if (reduced.matches || !('IntersectionObserver' in window)) return;
  const selectors = [
    'main > section:not(.hero):not(.page-heading):not(.module-catalog) > .wrap',
    'main .module-description', 'main .module-devices',
    'main .story-photo', 'main .origin-media'
  ].join(',');
  const targets = [...document.querySelectorAll(selectors)].filter(el =>
    !el.closest('.hero,.page-heading') &&
    !el.querySelector('.module-description,.module-devices,.story-photo,.origin-media') &&
    !el.closest('.guide-flip') &&
    !el.closest('[id]')?.matches(':target')
  );
  const observer = new IntersectionObserver(entries => {
    for (const entry of entries) {
      if (!entry.isIntersecting) continue;
      observer.unobserve(entry.target);
      if (!reduced.matches && !entry.target.contains(document.activeElement)) {
        entry.target.classList.add('c1-enter');
        entry.target.addEventListener('animationend', () => entry.target.classList.remove('c1-enter'), {once:true});
      }
    }
  }, {threshold:0, rootMargin:'0px 0px -24px 0px'});
  for (const el of targets) {
    if (el.getBoundingClientRect().top >= window.innerHeight) observer.observe(el);
  }
  reduced.addEventListener?.('change', event => {
    if (event.matches) {
      observer.disconnect();
      document.querySelectorAll('.c1-enter').forEach(el => el.classList.remove('c1-enter'));
    }
  });
})();

/* FAQ: animar el cierre antes de retirar el atributo open.
   El summary conserva su activación nativa por teclado. */
(() => {
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)');
  for (const details of document.querySelectorAll('.resource-faq-groups details')) {
    const summary = details.querySelector('summary');
    const answer = details.querySelector('p');
    if (!summary || !answer || !answer.animate) continue;
    let closing = null;
    summary.addEventListener('click', event => {
      if (closing) {
        event.preventDefault();
        closing.cancel();
        closing = null;
        return;
      }
      if (!details.open || reduced.matches) return;
      event.preventDefault();
      const height = answer.getBoundingClientRect().height;
      const margin = getComputedStyle(answer).marginBottom;
      const animation = answer.animate([
        {height: height + 'px', opacity: 1, marginBottom: margin, overflow: 'hidden'},
        {height: '0px', opacity: 0, marginBottom: '0px', overflow: 'hidden'}
      ], {duration: 280, easing: 'ease-in-out', fill: 'forwards'});
      closing = animation;
      animation.onfinish = () => {
        if (closing !== animation) return;
        details.open = false;
        closing = null;
        animation.cancel();
      };
    });
    reduced.addEventListener?.('change', event => {
      if (event.matches && closing) {
        closing.cancel();
        closing = null;
        details.open = false;
      }
    });
  }
})();

/* Captura ampliada: centrada sobre la propia página. Otra pulsación la enseña a tamaño real.
   Sin JavaScript, o con Cmd/Ctrl, el enlace sigue abriendo la imagen en otra pestaña. */
(() => {
  const captures = document.querySelectorAll('a.capture-screen');
  if (!captures.length || !window.HTMLDialogElement) return;
  const dialog = document.createElement('dialog');
  dialog.className = 'capture-dialog';
  const close = document.createElement('button');
  close.type = 'button';
  close.className = 'capture-close';
  close.setAttribute('aria-label', 'Cerrar');
  const view = document.createElement('div');
  view.className = 'capture-view';
  dialog.append(close, view);
  document.body.append(dialog);
  const real = on => {
    dialog.classList.toggle('is-real', on);
    if (on) view.scrollTo((view.scrollWidth - view.clientWidth) / 2, 0);
  };
  for (const link of captures) {
    link.setAttribute('aria-label', (link.getAttribute('aria-label') || 'Ampliar captura').replace(' (nueva pestaña)', ''));
    link.setAttribute('aria-haspopup', 'dialog');
    link.addEventListener('click', event => {
      if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      const image = new Image();
      image.alt = link.querySelector('img')?.alt || '';
      image.src = link.href;
      image.addEventListener('click', () => real(!dialog.classList.contains('is-real')));
      view.replaceChildren(image);
      dialog.setAttribute('aria-label', image.alt || 'Captura ampliada');
      real(false);
      dialog.showModal();
      document.documentElement.classList.add('capture-open');
    });
  }
  close.addEventListener('click', () => dialog.close());
  view.addEventListener('click', event => { if (event.target === view) dialog.close(); });
  dialog.addEventListener('close', () => {
    if (dialog.open) return; // Ya se ha abierto otra captura: no vaciarla.
    document.documentElement.classList.remove('capture-open');
    view.replaceChildren();
  });
})();
