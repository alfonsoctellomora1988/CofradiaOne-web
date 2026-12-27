#!/usr/bin/env python3
"""Contacto en un navegador: cerrado, abierto, envío y fallos. El Panel y Turnstile son de mentira; no sale nada del equipo."""
import json, sys, threading
from playwright.sync_api import sync_playwright
import servidor_prueba

OPEN = dict(abierto=True, site_key='clave-de-prueba', privacidad=dict(texto='Texto de privacidad ficticio.', enlace='https://cofradiaone.es/legal.html#privacidad', version='prueba-1'))
WIDGET = "window.turnstile={render:(box,o)=>{setTimeout(()=>o.callback('ficha-de-prueba'),50);return 1},reset(){}}"
done = 0


def check(ok, label):
    global done
    if not ok:
        raise SystemExit('FAIL ' + label)
    done += 1
    print('PASS', label)


def main():
    server = servidor_prueba.serve()
    threading.Thread(target=server.serve_forever, daemon=True).start()
    url = f'http://127.0.0.1:{server.server_port}/contacto.html'
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        sent = []

        def visit(state=OPEN, widget=True, reply=(201, {'referencia': 'SC-PRUEBA'}), query='', js=True):
            # La política de la página la amplía nginx solo en Contacto; aquí se omite.
            page = browser.new_context(bypass_csp=True, java_script_enabled=js).new_page()

            def api(route):
                if route.request.method == 'POST':
                    sent.append(json.loads(route.request.post_data))
                    route.fulfill(status=reply[0], content_type='application/json', body=json.dumps(reply[1]))
                else:
                    route.fulfill(status=200 if state else 503, content_type='application/json', body=json.dumps(state or {}))
            page.route('**/api/v1/solicitudes-comerciales', api)
            page.route('https://challenges.cloudflare.com/**', lambda r: r.fulfill(status=200, content_type='text/javascript', body=WIDGET) if widget else r.abort())
            page.goto(url + query, wait_until='networkidle')
            return page

        shown = lambda p: (p.locator('#demo-form').is_visible(), p.locator('#contacto-correo').is_visible())
        for label, options in (('cerrado', dict(state={'abierto': False})), ('Panel caído', dict(state=None)), ('sin antispam', dict(widget=False)), ('sin JavaScript', dict(js=False))):
            check(shown(visit(**options)) == (False, True), label + ': se ofrece el correo')

        page = visit(query='?plan=pro&modalidad=anual&motivo=contratacion')
        check(shown(page) == (True, False), 'abierto: el formulario sustituye al correo')
        form = page.locator('#demo-form')
        check('Texto de privacidad ficticio.' in form.inner_text() and form.get_by_role('link', name='Política de privacidad').count() == 1, 'con la información de privacidad del Panel')
        page.locator('#demo-form button[type=submit]').click()
        check(sent == [], 'sin los datos necesarios no se envía')
        for name, value in dict(nombre='Persona Ficticia', hermandad='Hermandad Ficticia', email='prueba@example.invalid', mensaje='Mensaje ficticio').items():
            page.locator(f'#demo-form [name={name}]').fill(value)
        page.locator('#demo-form [name=privacidad]').check()
        page.locator('#demo-form button[type=submit]').click()
        page.get_by_text('SC-PRUEBA').wait_for()
        body = sent[-1]
        check(len(sent) == 1 and (body['plan'], body['modalidad'], body['privacidad'], body['privacidad_version'], body['turnstile']) == ('pro', 'anual', True, 'prueba-1', 'ficha-de-prueba') and body['clave'],
              'se envía una vez, con el plan, la privacidad y la comprobación, y enseña la referencia')
        check(page.evaluate('() => document.cookie + localStorage.length + sessionStorage.length') == '00', 'la página no guarda nada en el equipo')

        page = visit(reply=(422, {'error': 'datos', 'campos': {'email': 'Correo no válido'}}))
        page.locator('#demo-form [name=motivo]').select_option('demo')
        for name, value in dict(nombre='Persona Ficticia', hermandad='Hermandad Ficticia', email='prueba@example.invalid').items():
            page.locator(f'#demo-form [name={name}]').fill(value)
        page.locator('#demo-form [name=privacidad]').check()
        page.locator('#demo-form button[type=submit]').click()
        page.get_by_text('Correo no válido').wait_for()
        check(page.get_by_text('Tu referencia').count() == 0, 'un rechazo no se da por enviado')
        browser.close()
    print(f'PASS contacto en el navegador: {done}')


if __name__ == '__main__':
    sys.exit(main())
