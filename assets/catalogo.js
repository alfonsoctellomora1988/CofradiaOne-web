/* Planes publicados en el Panel Central (contrato versión 2: docs/catalogo-comercial.md). La página no trae planes
   ni precios propios: si la respuesta falta, falla o no es exactamente la esperada, no enseña ninguno. */
(async () => {
  const root = document.getElementById('catalogo-planes');
  const status = document.getElementById('catalogo-estado');
  const action = document.getElementById('catalogo-consulta');
  const compare = document.getElementById('comparativa');
  const extras = document.getElementById('servicios-adicionales');
  const special = document.getElementById('catalogo-especial');
  if (!root || !status || !action || !compare || !extras || !special) return;

  const URL = '/api/v1/catalogo-comercial';
  const NONE = 'Todavía no hay planes publicados. Cuéntanos cómo es tu hermandad y te informamos sin compromiso.';
  const DOWN = 'Ahora mismo no podemos mostrarte los planes. Escríbenos y te informamos de las condiciones sin compromiso.';
  const PERIOD = {'mes': 'al mes', 'año': 'al año', 'unico': 'pago único'};

  /* ---- Contrato ---- */
  const list = (value, max, test) => Array.isArray(value) && value.length <= max && value.every(test);
  const text = (value, max, empty = true) => typeof value === 'string' && value.length <= max && (empty || value.trim() !== '');
  const code = value => typeof value === 'string' && /^[a-z][a-z0-9-]{0,39}$/.test(value);
  const day = value => typeof value === 'string' && /^\d{4}-\d\d-\d\d$/.test(value) && !Number.isNaN(Date.parse(value));
  const unique = values => new Set(values).size === values.length;
  const prices = (value, periods) => list(value, periods.length, price => price && periods.includes(price.periodicidad)
    && Number.isSafeInteger(price.centimos) && price.centimos > 0 && price.centimos < 1e8) && unique(value.map(price => price.periodicidad));
  const plan = p => p && code(p.codigo) && text(p.nombre, 60, false) && typeof p.destacado === 'boolean' && typeof p.disponible === 'boolean'
    && text(p.lema, 200) && text(p.resumen, 400) && text(p.descripcion, 4000) && text(p.condiciones, 4000) && p.moneda === 'EUR'
    && prices(p.precios, ['mes', 'año']) && text(p.impuestos, 120, p.precios.length === 0)
    && (p.gratis_hasta === null || Number.isSafeInteger(p.gratis_hasta) && p.gratis_hasta > 0 && p.precios.length === 0) && text(p.titulo_lista, 120)
    && list(p.limites, 20, limit => limit && text(limit.nombre, 80, false) && text(limit.valor, 120, false))
    && (p.valido_hasta === null || day(p.valido_hasta)) && (p.incluye === null || code(p.incluye)) && list(p.principales, 60, name => text(name, 120, false));
  const valid = data => {
    if (data?.version !== 2 || !list(data.planes, 6, plan)) return false;
    const codes = data.planes.map(p => p.codigo);
    const known = values => list(values, 6, value => codes.includes(value)) && values.length > 0 && unique(values);
    return unique(codes) && data.planes.every(p => p.incluye === null || p.incluye !== p.codigo && codes.includes(p.incluye))
      && data.planes.filter(p => p.destacado).length <= 1
      && list(data.grupos, 40, group => group && text(group.nombre, 80, false) && list(group.funciones, 80, item => item && text(item.nombre, 120, false)
        && text(item.descripcion, 400) && (item.enlace === null || /^funcionalidad-[a-z0-9-]+\.html$/.test(item.enlace)) && known(item.planes)))
      && list(data.servicios, 40, service => service && text(service.nombre, 160, false) && service.moneda === 'EUR' && service.precios?.length > 0
        && prices(service.precios, ['unico', 'mes', 'año']) && known(service.planes));
  };

  /* ---- Piezas: todo entra como texto ---- */
  const make = (tag, className = '', ...children) => {
    const element = document.createElement(tag);
    if (className) element.className = className;
    element.append(...children);
    return element;
  };
  const money = cents => new Intl.NumberFormat('es-ES', {style: 'currency', currency: 'EUR'}).format(cents / 100);
  const upTo = p => 'Hasta ' + new Intl.NumberFormat('es-ES').format(p.gratis_hasta) + ' hermanos';
  const paragraphs = value => value.split(/\n+/).filter(line => line.trim()).map(line => make('div', 'plan-text', line));
  const link = (href, className, ...children) => Object.assign(make('a', className, ...children), {href});

  const price = (p, period) => {
    const box = make('div', 'plan-price-box');
    if (p.gratis_hasta) {
      box.append(make('div', 'plan-price', 'Sin coste'), make('div', 'plan-note', upTo(p)));
      return box;
    }
    const shown = p.precios.find(item => item.periodicidad === period) ?? p.precios[0];
    if (!shown) {
      box.append(make('div', 'plan-price-none', 'Te informamos del precio'));
      return box;
    }
    box.append(make('div', 'plan-price', money(shown.centimos), ' ', make('small', '', PERIOD[shown.periodicidad])));
    const other = period ? null : p.precios.find(item => item !== shown);
    if (other) box.append(make('div', 'plan-note', 'o ' + money(other.centimos) + ' ' + PERIOD[other.periodicidad]));
    /* Lo que se ahorra pagando al año: sale de los dos precios publicados y, si no hay ahorro, no se dice nada. */
    const cents = name => p.precios.find(item => item.periodicidad === name)?.centimos;
    const saving = period ? cents('mes') * 12 - cents('año') : 0;
    if (saving > 0) {
      box.append(period === 'año' ? make('div', 'plan-saving', 'Ahorras ' + money(saving) + ' al año')
        : make('div', 'plan-note', 'Con pago anual ahorras ' + money(saving)));
    }
    box.append(make('div', 'plan-note', p.impuestos));
    return box;
  };

  const request = (p, period) => {
    const query = new URLSearchParams({plan: p.codigo, motivo: 'contratacion'});
    const chosen = period ?? (p.precios.length === 1 ? p.precios[0].periodicidad : null);
    if (p.precios.some(item => item.periodicidad === chosen)) query.set('modalidad', {'mes': 'mensual', 'año': 'anual'}[chosen]);
    return 'contacto.html?' + query + '#contacto';
  };

  /* Cinco piezas por tarjeta, siempre las mismas: así se alinean precios y botones entre planes. */
  const card = (p, names, period) => {
    const id = 'plan-' + p.codigo;
    const title = Object.assign(make('h3', '', p.nombre), {id});
    const head = make('div', 'plan-head', ...(p.destacado ? [make('div', 'plan-flag', 'Plan destacado')] : []), title);
    if (p.lema) head.append(make('div', 'plan-pitch', p.lema));
    if (p.resumen) head.append(make('div', 'plan-text', p.resumen));

    const cost = price(p, period);
    const button = link(request(p, period), p.destacado ? 'btn gold' : 'btn', 'Solicitar información');
    button.setAttribute('aria-describedby', id);
    const ask = make('div', 'plan-action', button);
    if (!p.disponible) ask.append(make('div', 'plan-note', 'Contratación no disponible por ahora'));
    else if (p.valido_hasta) ask.append(make('div', 'plan-note', 'Se ofrece hasta el ' + p.valido_hasta.split('-').reverse().join('/')));

    const features = make('div', 'plan-features');
    if (p.titulo_lista) features.append(make('div', 'plan-base', p.titulo_lista));
    else if (p.incluye) features.append(make('div', 'plan-base', p.principales.length ? 'Todo lo del plan ' + names[p.incluye] + ', y además:' : 'Todo lo del plan ' + names[p.incluye]));
    if (p.principales.length) features.append(make('ul', '', ...p.principales.map(name => make('li', '', name))));

    const more = make('div', 'plan-more');
    if (p.limites.length) {
      more.append(make('dl', 'plan-limits', ...p.limites.map(limit => make('div', '', make('dt', '', limit.nombre), make('dd', '', limit.valor)))));
    }
    for (const [label, value] of [['Más sobre este plan', p.descripcion], ['Condiciones', p.condiciones]]) {
      if (value.trim()) more.append(make('details', '', make('summary', '', label), ...paragraphs(value)));
    }
    const article = make('article', p.destacado ? 'plan-card is-featured' : 'plan-card', head, cost, ask, features, more);
    article.setAttribute('aria-labelledby', id);
    return {article, update: next => {
      article.children[1].replaceWith(price(p, next));
      button.href = request(p, next);
    }};
  };

  /* Solo si todos los planes con precio tienen de verdad las dos modalidades. */
  const chooser = cards => {
    const group = make('fieldset', 'plan-period', make('legend', '', 'Forma de pago'));
    for (const [value, label] of [['mes', 'Mensual'], ['año', 'Anual']]) {
      const radio = Object.assign(document.createElement('input'), {type: 'radio', name: 'periodicidad', value, checked: value === 'mes'});
      radio.addEventListener('change', () => cards.forEach(item => item.update(value)));
      group.append(make('label', '', radio, make('span', '', label)));
    }
    return group;
  };

  const cell = (tag, role, className, ...children) => {
    const element = make(tag, className, ...children);
    element.setAttribute('role', role);
    return element;
  };
  /* El plan gratuito tiene las funciones de otro: comparten columna, con los dos nombres, y así cabe en el móvil. */
  const columns = data => {
    const functions = p => JSON.stringify(data.grupos.flatMap(group => group.funciones.map(item => item.planes.includes(p.codigo))));
    const free = data.planes.filter(p => p.gratis_hasta);
    const paid = data.planes.filter(p => !p.gratis_hasta).map(p => ({...p, with: free.filter(f => functions(f) === functions(p))}));
    const shared = new Set();
    paid.forEach(p => {
      p.with = p.with.filter(f => !shared.has(f.codigo));
      p.with.forEach(f => shared.add(f.codigo));
      p.nombre = [...p.with.map(f => f.nombre), p.nombre].join(' y ');
    });
    return [...free.filter(f => !shared.has(f.codigo)), ...paid];
  };
  /* Los papeles van escritos porque en el móvil las filas cambian de forma y algunos navegadores dejarían de leerla como tabla. */
  const table = data => {
    const plans = columns(data);
    const head = cell('tr', 'row', '', cell('th', 'columnheader', '', 'Función'), ...plans.map(p => cell('th', 'columnheader', p.destacado ? 'is-featured' : '', p.nombre)));
    head.querySelectorAll('th').forEach(th => { th.scope = 'col'; });
    const bodies = data.grupos.filter(group => group.funciones.length).map(group => {
      const label = cell('th', 'rowheader', '', group.nombre);
      label.scope = 'rowgroup';
      label.colSpan = plans.length + 1;
      return cell('tbody', 'rowgroup', '', cell('tr', 'row', 'compare-group', label), ...group.funciones.map(item => {
        const name = cell('th', 'rowheader', '', item.enlace ? link(item.enlace, '', item.nombre) : item.nombre);
        name.scope = 'row';
        if (item.descripcion) name.append(make('small', '', item.descripcion));
        return cell('tr', 'row', '', name, ...plans.map(p => {
          const included = item.planes.includes(p.codigo);
          const mark = make('span', '', included ? '✓' : '—');
          mark.setAttribute('aria-hidden', 'true');
          return cell('td', 'cell', (included ? 'is-included' : 'is-missing') + (p.destacado ? ' is-featured' : ''), mark, make('span', 'visually-hidden', included ? 'Incluida' : 'No incluida'));
        }));
      }));
    });
    const element = cell('table', 'table', 'compare-table', make('caption', 'visually-hidden', 'Funciones incluidas en cada plan'), cell('thead', 'rowgroup', '', head), ...bodies);
    element.dataset.plans = plans.length;
    return element;
  };

  const services = (data, names) => make('ul', 'plan-services', ...data.servicios.map(service => make('li', '',
    make('strong', '', service.nombre),
    make('span', '', service.precios.map(item => money(item.centimos) + ' ' + PERIOD[item.periodicidad]).join(' · ')),
    ...(service.planes.length === data.planes.length ? [] : [make('small', '', 'Con ' + new Intl.ListFormat('es').format(service.planes.map(value => names[value])))]))));

  const quiet = message => {
    root.replaceChildren();
    root.hidden = true;
    root.removeAttribute('aria-busy');
    status.textContent = message;
    status.hidden = action.hidden = false;
  };

  const read = async () => {
    // La vista previa del Panel trae aquí el borrador; la web publicada no lleva este bloque.
    const draft = document.getElementById('catalogo-borrador');
    if (draft) return JSON.parse(draft.textContent);
    const response = await fetch(URL, {signal: AbortSignal.timeout(8000), credentials: 'omit', redirect: 'error', headers: {Accept: 'application/json'}});
    if (!response.ok || !/^application\/json\b/.test(response.headers.get('Content-Type') ?? '')) throw new Error('HTTP');
    const body = await response.text();
    if (body.length > 200000) throw new Error('Tamaño');
    return JSON.parse(body);
  };

  try {
    const data = await read();
    if (!valid(data)) throw new Error('Contrato');
    if (!data.planes.length) return quiet(NONE);
    const names = Object.fromEntries(data.planes.map(p => [p.codigo, p.nombre]));
    const priced = data.planes.filter(p => p.precios.length);
    const both = priced.length > 0 && priced.every(p => p.precios.length === 2);
    const cards = data.planes.map(p => card(p, names, both ? 'mes' : null));
    const content = [...cards.map(item => item.article)];
    root.dataset.plans = data.planes.length;
    root.replaceChildren(...content);
    if (both) root.before(chooser(cards));
    root.removeAttribute('aria-busy');
    status.hidden = action.hidden = true;
    special.hidden = false;
    status.textContent = '';
    if (data.grupos.some(group => group.funciones.length)) {
      compare.querySelector('[data-tabla]').replaceChildren(table(data));
      compare.hidden = false;
    }
    if (data.servicios.length) {
      extras.querySelector('[data-servicios]').replaceChildren(services(data, names));
      extras.hidden = false;
    }
  } catch {
    quiet(DOWN);
  }
})();
