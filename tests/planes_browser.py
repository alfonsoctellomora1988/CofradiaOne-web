#!/usr/bin/env python3
"""La página de Planes y el plan elegido en Contacto, en un navegador de verdad y con respuestas buenas y malas."""
import copy, json, sys, threading
from playwright.sync_api import sync_playwright
import servidor_prueba

GOOD = json.loads(servidor_prueba.CATALOG)
SIZES = [(375, 667), (390, 844), (412, 915), (768, 1024), (1024, 768), (1366, 768), (1920, 1080)]
done = 0


def check(ok, label):
    global done
    if not ok:
        raise SystemExit('FAIL ' + label)
    done += 1
    print('PASS', label)


def variant(change):
    data = copy.deepcopy(GOOD)
    change(data)
    return data


def main():
    server = servidor_prueba.serve()
    threading.Thread(target=server.serve_forever, daemon=True).start()
    url = f'http://127.0.0.1:{server.server_port}'
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        context = browser.new_context(viewport={'width': 1366, 'height': 900}, reduced_motion='reduce')
        problems = []

        def open_page(path='planes.html', answer=None, status=200, kind='application/json', ready='#catalogo-planes:not([aria-busy])', where=None):
            page = (where or context).new_page()
            page.on('pageerror', lambda e: problems.append(str(e)))
            page.on('dialog', lambda d: (problems.append('diálogo'), d.dismiss()))
            if answer == 'corte':
                page.route('**/api/v1/catalogo-comercial', lambda r: r.abort())
            elif answer is not None or status != 200:
                body = answer if isinstance(answer, str) else json.dumps(answer or {'error': 'x'})
                page.route('**/api/v1/catalogo-comercial', lambda r: r.fulfill(status=status, content_type=kind, body=body))
            page.goto(url + '/' + path, wait_until='networkidle')
            page.wait_for_selector(ready, state='attached')
            return page

        # --- Publicado ---
        page = open_page()
        cards = page.locator('.plan-card')
        check(cards.count() == 4 and page.locator('.plan-card h3').all_inner_texts() == ['Gratis', 'Esencial', 'Plus', 'Integral'], 'los planes publicados, en su orden')
        check(page.locator('.is-featured.plan-card h3').all_inner_texts() == ['Plus'] and page.locator('.is-featured.plan-card').evaluate('e => getComputedStyle(e).borderTopColor') == 'rgb(185, 134, 25)', 'el destacado, en dorado corporativo')
        tops = lambda selector: {round(b) for b in page.locator(selector).evaluate_all('l => l.map(e => e.getBoundingClientRect().top)')}
        check(len(tops('.plan-price')) == 1 and len(tops('.plan-action .btn')) == 1, 'precios y botones a la misma altura')
        check(not page.locator('#catalogo-estado').is_visible() and not page.locator('#catalogo-consulta').is_visible(), 'sin avisos sobrantes')
        check(page.locator('#catalogo-especial a').is_visible(), 'los trabajos especiales, en una línea para pedir presupuesto')
        check(page.locator('#links a[aria-current=page]').inner_text() == 'Planes' and page.locator('h1').inner_text() == 'Planes' and page.locator('.page-subtitle').inner_text() == 'Una solución para cada hermandad.', 'cabecera y menú')
        body = page.locator('main').inner_text().lower()
        check(not any(word in body for word in ('más vendido', 'más popular', 'descuento')), 'sin reclamos inventados')

        # --- Mensual y anual ---
        prices = lambda: [t.replace('\xa0', ' ') for t in page.locator('.plan-price').all_inner_texts()]
        check(prices()[1].startswith('1,11 €') and 'al mes' in prices()[1], 'precio mensual con su periodicidad')
        page.locator('.plan-period input').first.focus()
        page.keyboard.press('ArrowRight')
        check(prices()[1].startswith('11,11 €') and 'al año' in prices()[1] and 'modalidad=anual' in page.locator('.plan-action .btn').nth(1).get_attribute('href'), 'cambia a anual con el teclado, precio y botón')
        saving = lambda p: [x.replace('\xa0', ' ') for x in p.locator('.plan-saving').all_inner_texts()]
        check(saving(page) == [f"Ahorras {(12 * p['precios'][0]['centimos'] - p['precios'][1]['centimos']) / 100:.2f} € al año".replace('.', ',') for p in GOOD['planes'][1:]], 'el ahorro anual es la diferencia exacta entre los dos precios')
        dear = open_page(answer=variant(lambda d: d['planes'][1]['precios'][1].update(centimos=d['planes'][1]['precios'][0]['centimos'] * 12)))
        dear.locator('.plan-period input').nth(1).check(force=True)
        check(len(saving(dear)) == 2 and 'horras' not in dear.locator('.plan-card').nth(1).inner_text(), 'sin ahorro no se anuncia ninguno')
        free = cards.first
        check(prices()[0] == 'Sin coste' and 'Hasta 100 hermanos' in free.locator('.plan-price-box').inner_text() and '€' not in free.inner_text() and 'modalidad' not in free.locator('.btn').get_attribute('href'), 'el gratuito: sin coste, con su tope y sin forma de pago, también al cambiar a anual')
        check(cards.locator('.plan-base').all_inner_texts() == ['El plan Esencial, en pequeño:', 'Hermanos sin límite, con:', 'Todo lo del plan Esencial, y además:', 'Todo lo del plan Plus, y además:'], 'cada lista con su encabezado')
        one = variant(lambda d: d['planes'][1]['precios'].pop())
        other = open_page(answer=one)
        check(other.locator('.plan-period').count() == 0 and other.locator('.plan-price').count() == 4 and 'o 22,22' in other.locator('.is-featured .plan-price-box').inner_text().replace('\xa0', ' '), 'si no todos tienen las dos, no hay selector')
        none = open_page(answer=variant(lambda d: [p.update(precios=[], impuestos='', gratis_hasta=None) for p in d['planes']]))
        check(none.locator('.plan-price').count() == 0 and none.locator('.plan-price-none').count() == 4 and '€' not in none.locator('#planes').inner_text(), 'sin precio publicado no se inventa ninguno')

        # --- Comparativa ---
        table = page.get_by_role('table', name='Funciones incluidas en cada plan')
        check(table.count() == 1 and table.get_by_role('columnheader').all_inner_texts() == ['Función', 'Gratis y Esencial', 'Plus', 'Integral'], 'comparativa: el gratuito comparte columna con el plan que tiene las mismas funciones')
        apart = open_page(answer=variant(lambda d: [f['planes'].remove('gratis') for f in d['grupos'][0]['funciones'][1:2]]))
        check(apart.locator('.compare-table thead th').all_inner_texts() == ['Función', 'Gratis', 'Esencial', 'Plus', 'Integral'], 'y tiene la suya si no coinciden')
        row = table.get_by_role('row').filter(has_text='Cuotas por ejercicio')
        check([c.strip() for c in row.locator('.visually-hidden').all_text_contents()] == ['No incluida', 'Incluida', 'Incluida'], 'cada función dice en qué plan está, también al lector de pantalla')
        links = table.locator('a').evaluate_all('l => l.map(a => a.getAttribute("href"))')
        check(len(links) == 4 and all((servidor_prueba.ROOT / link).is_file() for link in links), 'enlaza con las funciones que tienen página')
        check(page.locator('.plan-services li').count() == 1, 'servicios adicionales')

        # --- Contacto ---
        page.locator('.plan-action .btn').nth(2).click()
        page.wait_for_selector('#plan-elegido:not([hidden])', state='attached')
        check(not page.locator('#demo-form').is_visible() and '%2C%20pago%20anual' in page.locator('#enlace-correo').get_attribute('href'), 'con el formulario cerrado se ofrece el correo, con el plan en el asunto')
        chosen = lambda p: p.evaluate('() => { const f = document.querySelector("#demo-form").elements; return [f.motivo.value, f.plan.value, f.modalidad.value]; }')
        check('contacto.html' in page.url and chosen(page) == ['contratacion', 'pro', 'anual'], 'el botón lleva a Contacto con el plan y la forma de pago')
        check(page.locator('#demo-form fieldset').evaluate('e => e.disabled') and page.locator('#demo-form button[type=submit]').is_disabled(), 'y el formulario sigue cerrado')
        page.evaluate('() => { document.querySelector("#demo-form fieldset").disabled = false; document.querySelector("#contacto-formulario").hidden = false; }')
        page.locator('[name=plan]').select_option('')
        check(chosen(page)[1:] == ['', ''], 'se puede quitar')
        page.locator('[name=plan]').select_option('integral')
        check(page.locator('[name=modalidad] option').all_text_contents() == ['Sin decidir', 'Mensual', 'Anual'], 'y cambiar')
        for query, expected in (('?plan=inventado&modalidad=anual&motivo=otro', ['', '', '']), ('?plan=pro&modalidad=semanal', ['', 'pro', '']), ('?plan=gratis&modalidad=mensual', ['', 'gratis', '']), ('?plan=%3Cscript%3E', ['', '', ''])):
            p = open_page('contacto.html' + query, ready='#plan-elegido:not([hidden])')
            check(chosen(p) == expected, 'dirección manipulada: ' + query)
            p.close()
        p = open_page('contacto.html?plan=pro', status=503, ready='#plan-elegido[hidden]')
        check(p.locator('#enlace-correo').is_visible() and not p.locator('#demo-form').is_visible(), 'sin catálogo, Contacto funciona sin preguntar el plan')

        # --- Vacío, caído y respuestas malas ---
        empty = open_page(answer={'version': 2, 'vigente_desde': None, 'planes': [], 'grupos': [], 'servicios': []})
        check('Todavía no hay planes' in empty.locator('#catalogo-estado').inner_text() and empty.locator('#catalogo-consulta').is_visible() and not empty.locator('#comparativa').is_visible() and not empty.locator('#catalogo-especial').is_visible(), 'sin planes publicados lo dice y ofrece consultar')
        plan = lambda change: variant(lambda d: change(d['planes'][1]))
        bad = {
            'caída': ('corte', 200, 'application/json'), 'error 503': (None, 503, 'application/json'), 'límite 429': (None, 429, 'application/json'), 'página de error': ('<h1>x</h1>', 200, 'text/html'), 'JSON roto': ('{', 200, 'application/json'),
            'nulo': ('null', 200, 'application/json'), 'versión anterior': (variant(lambda d: d.update(version=1)), 200, 'application/json'), 'versión futura': (variant(lambda d: d.update(version=3)), 200, 'application/json'),
            'precio negativo': (plan(lambda p: p['precios'][0].update(centimos=-1)), 200, 'application/json'), 'precio cero': (plan(lambda p: p['precios'][0].update(centimos=0)), 200, 'application/json'),
            'precio con decimales': (plan(lambda p: p['precios'][0].update(centimos=1.5)), 200, 'application/json'), 'precio en texto': (plan(lambda p: p['precios'][0].update(centimos='111')), 200, 'application/json'),
            'gratuito con precio': (plan(lambda p: p.update(gratis_hasta=100)), 200, 'application/json'), 'tope imposible': (variant(lambda d: d['planes'][0].update(gratis_hasta=0)), 200, 'application/json'), 'sin decir si es gratuito': (plan(lambda p: p.pop('gratis_hasta')), 200, 'application/json'),
            'otra moneda': (plan(lambda p: p.update(moneda='USD')), 200, 'application/json'), 'otra periodicidad': (plan(lambda p: p['precios'][0].update(periodicidad='día')), 200, 'application/json'),
            'precio sin impuestos': (plan(lambda p: p.update(impuestos='')), 200, 'application/json'), 'sin nombre': (plan(lambda p: p.update(nombre=' ')), 200, 'application/json'), 'código repetido': (plan(lambda p: p.update(codigo='pro')), 200, 'application/json'),
            'dos destacados': (plan(lambda p: p.update(destacado=True)), 200, 'application/json'), 'enlace ajeno': (variant(lambda d: d['grupos'][0]['funciones'][0].update(enlace='https://evil.invalid/')), 200, 'application/json'),
            'enlace con programa': (variant(lambda d: d['grupos'][0]['funciones'][0].update(enlace='javascript:alert(1)')), 200, 'application/json'), 'función de un plan que no está': (variant(lambda d: d['grupos'][0]['funciones'][0].update(planes=['otro'])), 200, 'application/json'),
            'demasiado grande': (json.dumps(GOOD) + ' ' * 200001, 200, 'application/json'),
        }
        for label, (answer, status, kind) in bad.items():
            p = open_page(answer=answer, status=status, kind=kind)
            ok = p.locator('.plan-card').count() == 0 and 'no podemos mostrarte los planes' in p.locator('#catalogo-estado').inner_text() and p.locator('#catalogo-consulta').is_visible() and '€' not in p.locator('main').inner_text() and not p.locator('#comparativa').is_visible()
            check(ok, 'no enseña nada dudoso: ' + label)
            p.close()
        evil = open_page(answer=plan(lambda p: p.update(nombre='<img src=x onerror=alert(1)>', resumen='<script>alert(1)</script>')))
        check(evil.locator('.plan-card img, .plan-card script').count() == 0 and '<img src=x' in evil.locator('.plan-card h3').nth(1).inner_text(), 'el texto recibido entra como texto')

        # --- Sin JavaScript ---
        plain = browser.new_context(java_script_enabled=False)
        p = plain.new_page()
        p.goto(url + '/planes.html')
        check(p.locator('#catalogo-consulta').is_visible() and 'hace falta JavaScript' in p.locator('noscript').inner_text(), 'sin JavaScript se puede consultar')

        # --- Teclado, tamaños y estabilidad ---
        page = open_page()
        for selector in ('.plan-action .btn', '.plan-more summary', '.compare-table a'):
            page.locator(selector).first.focus()
            page.keyboard.press('Tab'), page.keyboard.press('Shift+Tab')
            style = page.evaluate('() => { const s = getComputedStyle(document.activeElement); return [s.outlineStyle, parseFloat(s.outlineWidth)]; }')
            check(style[0] != 'none' and style[1] >= 2, 'foco visible: ' + selector)
        for width, height in SIZES:
            where = browser.new_context(viewport={'width': width, 'height': height}, reduced_motion='reduce', is_mobile=width < 600, has_touch=width < 1100)
            p = where.new_page()
            p.add_init_script('window.shift = 0; new PerformanceObserver(l => l.getEntries().forEach(e => { if (!e.hadRecentInput) window.shift += e.value; })).observe({type: "layout-shift", buffered: true});')
            p.goto(url + '/planes.html', wait_until='networkidle')
            small = p.locator('.plan-action .btn, .plan-period label, .plan-more summary').evaluate_all('l => l.filter(e => e.getBoundingClientRect().height < 24).length')
            overflow = p.evaluate('document.documentElement.scrollWidth - document.documentElement.clientWidth')
            shift = p.evaluate('window.shift')
            stuck = p.evaluate("""() => { const t = document.querySelector('.compare-table'); const row = t.querySelectorAll('tbody tr')[7]; row.scrollIntoView({block: 'center', behavior: 'instant'});
                const h = t.querySelector('thead th:last-child').getBoundingClientRect(), bar = document.querySelector('header').getBoundingClientRect(); return h.top >= bar.bottom - 4 && h.top <= bar.bottom + 4; }""")
            fits = p.locator('.compare-table').evaluate('t => t.getBoundingClientRect().right <= innerWidth + 1')
            check(overflow <= 0 and fits and small == 0 and shift < 0.1, f'{width}x{height}: sin desbordar, cómodo de pulsar y estable (salto {shift:.3f})')
            check(stuck, f'{width}x{height}: los nombres de los planes acompañan a la comparativa')
            where.close()
        check(problems == [], 'sin errores en la página' + ('' if not problems else ': ' + problems[0]))
        browser.close()
    server.shutdown()
    print('PASS planes en el navegador:', done)


if __name__ == '__main__':
    sys.exit(main())
