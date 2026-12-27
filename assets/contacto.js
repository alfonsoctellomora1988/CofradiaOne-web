/* Formulario de contacto. En el HTML está cerrado y solo se abre si el Panel responde que lo está: sin
   respuesta, sin JavaScript o con cualquier fallo, la página se queda como estaba. No guarda nada en el equipo. */
(() => {
  const URL = '/api/v1/solicitudes-comerciales';
  const form = document.querySelector('#demo-form');
  const fields = form?.querySelector('fieldset');
  const button = form?.querySelector('button[type=submit]');
  const note = form?.querySelector('.form-note');
  if (!form || !fields || !button || !note || !window.crypto?.randomUUID) return;

  const TEXT = {
    datos: 'Revisa los campos marcados.',
    comprobacion: 'No hemos podido comprobar que eres una persona. Inténtalo de nuevo.',
    demasiados: 'Has enviado varias solicitudes seguidas. Espera unos minutos y vuelve a intentarlo.',
    cerrado: 'Ahora mismo no podemos recibir solicitudes. No se ha enviado nada.',
    tamano: 'El mensaje es demasiado largo.',
    otro: 'No hemos podido confirmar el envío. Vuelve a intentarlo: si ya había llegado, no se duplicará.'
  };
  const make = (tag, props = {}, ...children) => {
    const element = Object.assign(document.createElement(tag), props);
    element.append(...children);
    return element;
  };
  const status = make('p', {className: 'form-note', tabIndex: -1});
  status.setAttribute('role', 'status');
  let config, widget, token = '', key = '', sent = '', busy = false;

  const say = (text, alert = false) => {
    status.setAttribute('role', alert ? 'alert' : 'status');
    status.textContent = text;
  };
  const clear = () => {
    form.querySelectorAll('[data-error]').forEach(element => element.remove());
    form.querySelectorAll('[aria-invalid]').forEach(element => {
      element.removeAttribute('aria-invalid');
      element.removeAttribute('aria-describedby');
    });
  };
  const mark = errors => {
    let first = null;
    for (const [name, text] of Object.entries(errors || {})) {
      const field = form.elements.namedItem(name);
      if (!field) continue;
      const id = 'error-' + name;
      const message = make('small', {id, textContent: text});
      message.dataset.error = '';
      field.setAttribute('aria-invalid', 'true');
      field.setAttribute('aria-describedby', id);
      field.closest('label').append(message);
      first ??= field;
    }
    (first || status).focus();
  };
  const restart = () => {
    token = '';
    window.turnstile?.reset(widget);
  };

  /* Cloudflare Turnstile, el mismo servicio que usan las hermandades. Solo se carga con el formulario abierto. */
  const challenge = box => new Promise((resolve, reject) => {
    const script = make('script', {src: 'https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit', async: true});
    script.addEventListener('error', () => reject(new Error('turnstile')));
    script.addEventListener('load', () => {
      try {
        widget = window.turnstile.render(box, {
          sitekey: config.site_key, language: 'es', size: 'flexible',
          callback: value => { token = value; },
          'expired-callback': () => { token = ''; },
          'error-callback': () => { token = ''; }
        });
        resolve();
      } catch (error) {
        reject(error);
      }
    });
    document.head.append(script);
  });

  const open = async () => {
    const box = make('div');
    const policy = make('a', {href: config.privacidad.enlace, textContent: 'Política de privacidad', target: '_blank', rel: 'noopener'});
    const privacy = make('p', {className: 'form-note', id: 'privacidad-texto'});
    privacy.append(config.privacidad.texto + ' ', policy);
    const check = make('input', {type: 'checkbox', name: 'privacidad', required: true});
    // Las casillas no llevan el ancho de los demás campos.
    Object.assign(check.style, {display: 'inline-block', width: 'auto', margin: '0 8px 0 0'});
    const label = make('label', {}, check, 'He leído la información de privacidad');
    note.before(privacy, label, box);
    try {
      await challenge(box);
    } catch (error) {
      [privacy, label, box].forEach(element => element.remove());
      throw error;
    }
    note.replaceWith(status);
    fields.disabled = false;
    button.disabled = false;
    // Mientras está cerrado, en su lugar se ofrece el correo.
    document.querySelector('#contacto-formulario')?.removeAttribute('hidden');
    document.querySelector('#contacto-correo')?.setAttribute('hidden', '');
  };

  const submit = async () => {
    const values = Object.fromEntries([...new FormData(form)].filter(([name, value]) => !name.startsWith('cf-') && name !== 'privacidad'
      && (value !== '' || !['plan', 'modalidad'].includes(name))));
    const body = {...values, privacidad: form.elements.privacidad.checked, privacidad_version: config.privacidad.version};
    // Un reintento de lo mismo lleva la misma clave; si se cambia algo, es otro envío.
    const content = JSON.stringify(body);
    if (content !== sent) [sent, key] = [content, crypto.randomUUID()];
    const response = await fetch(URL, {
      method: 'POST', headers: {'Content-Type': 'application/json'}, credentials: 'omit', cache: 'no-store', redirect: 'error',
      signal: AbortSignal.timeout(20000), body: JSON.stringify({...body, clave: key, turnstile: token})
    });
    const answer = await response.json();
    if (response.ok && typeof answer.referencia === 'string') {
      form.reset();
      sent = '';
      say('Hemos recibido tu solicitud. Tu referencia es ' + answer.referencia + '. Te responderemos lo antes posible.');
      status.focus();
      return;
    }
    say(TEXT[answer.error] || TEXT.otro, true);
    mark(answer.campos);
  };

  /* El plan llega en la dirección desde la página de Planes. Se elige entre los publicados y se puede cambiar o quitar:
     si el catálogo no responde, el formulario funciona igual sin preguntarlo. El Panel lo vuelve a comprobar. */
  const plans = async () => {
    const box = form.querySelector('#plan-elegido');
    const {plan, modalidad} = form.elements;
    const wanted = new URLSearchParams(location.search);
    const reason = [...form.elements.motivo.options].find(option => option.value && option.value === wanted.get('motivo'));
    if (reason) reason.defaultSelected = reason.selected = true;
    if (!box || !plan || !modalidad) return;
    const response = await fetch('/api/v1/catalogo-comercial', {credentials: 'omit', redirect: 'error', signal: AbortSignal.timeout(8000)});
    const data = response.ok ? await response.json() : null;
    const offered = data?.version === 2 && Array.isArray(data.planes) ? data.planes.filter(item => /^[a-z][a-z0-9-]{0,39}$/.test(item?.codigo) && typeof item.nombre === 'string' && Array.isArray(item.precios)) : [];
    if (!offered.length) return;
    // Al recargar o volver a esta página el navegador no debe rescatar otra elección: manda la dirección.
    plan.autocomplete = modalidad.autocomplete = 'off';
    plan.append(...offered.map(item => new Option(item.nombre, item.codigo, item.codigo === wanted.get('plan'), item.codigo === wanted.get('plan'))));
    const periods = chosen => {
      const prices = offered.find(item => item.codigo === plan.value)?.precios ?? [];
      const options = [['mensual', 'Mensual', 'mes'], ['anual', 'Anual', 'año']].filter(([, , period]) => prices.some(price => price?.periodicidad === period));
      modalidad.replaceChildren(new Option('Sin decidir', ''), ...options.map(([value, label]) => new Option(label, value, value === chosen, value === chosen)));
      modalidad.closest('label').hidden = options.length === 0;
    };
    plan.addEventListener('change', () => periods(modalidad.value));
    // Con el formulario cerrado, el plan elegido va en el asunto del correo.
    const mail = document.querySelector('#enlace-correo');
    const chosen = offered.find(item => item.codigo === wanted.get('plan'));
    if (mail && chosen) {
      const period = {mensual: ', pago mensual', anual: ', pago anual'}[wanted.get('modalidad')] ?? '';
      mail.href = 'mailto:info@cofradiaone.es?subject=' + encodeURIComponent('Información sobre el plan ' + chosen.nombre + period);
    }
    form.addEventListener('reset', () => setTimeout(() => periods(wanted.get('modalidad'))));
    periods(wanted.get('modalidad'));
    box.hidden = false;
  };
  plans().catch(() => {});

  form.addEventListener('submit', async event => {
    event.preventDefault();
    if (busy || !config) return;
    clear();
    if (!token) {
      say('Espera un momento a que termine la comprobación de seguridad y vuelve a enviar.', true);
      return;
    }
    busy = true;
    button.disabled = true;
    form.setAttribute('aria-busy', 'true');
    say('Enviando tu solicitud…');
    try {
      await submit();
    } catch {
      say(TEXT.otro, true);
      status.focus();
    }
    restart();
    busy = false;
    button.disabled = false;
    form.removeAttribute('aria-busy');
  });

  fetch(URL, {credentials: 'omit', cache: 'no-store', redirect: 'error', signal: AbortSignal.timeout(8000)})
    .then(response => response.ok ? response.json() : null)
    .then(answer => {
      if (answer?.abierto !== true || !answer.site_key || !answer.privacidad?.texto || !answer.privacidad.enlace?.startsWith('https://')) return;
      config = answer;
      return open();
    })
    .catch(() => { config = null; });
})();
