#!/usr/bin/env python3
"""Static checks; --release additionally requires publication assets."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
import argparse
import sys

ROOT = Path(__file__).resolve().parents[1]
class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []
        self.links = []
        self.assets = []
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if 'id' in a:
            self.ids.append(a['id'])
        if tag == 'a' and 'href' in a:
            self.links.append(a['href'])
        if tag == 'img' and a.get('sizes', '').startswith('auto') and not (a.get('width') and a.get('height')):
            # Con sizes=auto y sin medidas, Chrome deja la imagen en 150 px de alto y sale aplastada.
            errors.append('Image without width and height: ' + a.get('src', '?'))
        if tag in ('img', 'script') and 'src' in a:
            self.assets.append(a['src'])
        if tag == 'link' and a.get('rel') in ('stylesheet', 'icon', 'apple-touch-icon', 'manifest'):
            self.assets.append(a['href'])

parser = argparse.ArgumentParser()
parser.add_argument('--release', action='store_true')
args = parser.parse_args()
errors = []
pages = {}
for name in ('index.html','solucion.html','funcionalidades.html','planes.html','recursos.html','contacto.html','legal.html','nosotros.html', *(p.name for p in sorted(ROOT.glob('funcionalidad-*.html')))):
    path = ROOT / name
    if not path.is_file():
        errors.append('Missing page: ' + name)
        continue
    page = Page()
    page.feed(path.read_text(encoding='utf-8'))
    pages[name] = page
for code in ('404', '503'):
    path = ROOT / (code + '.html')
    if not path.is_file():
        errors.append('Missing error page: ' + code)
    else:
        error_page = Page()
        error_page.feed(path.read_text(encoding='utf-8'))
        for asset in error_page.assets:
            if not (ROOT / asset.lstrip('/')).is_file():
                errors.append('Missing error page asset: ' + asset)
if not (ROOT / 'robots.txt').is_file():
    errors.append('Missing robots.txt')
for name, page in pages.items():
    if len(page.ids) != len(set(page.ids)):
        errors.append('Duplicate HTML IDs: ' + name)
    for href in page.links:
        u = urlsplit(href)
        if u.scheme or u.netloc:
            continue
        target = u.path.lstrip('/') or name
        if target.startswith('assets/capturas/') and target.endswith(('.webp', '.png')):
            if not (ROOT / target).is_file():
                errors.append('Missing capture: ' + href)
        elif target not in pages:
            errors.append('Missing page: ' + href)
        elif u.fragment and u.fragment not in pages[target].ids:
            errors.append('Missing anchor: ' + href)
assets = {asset for page in pages.values() for asset in page.assets}
assets.update(('assets/hero-editorial.webp', 'assets/social-preview.jpg', 'assets/icon-192.png', 'assets/icon-512.png', 'assets/icon-maskable.png'))
for asset in assets:
    if not (ROOT / asset.lstrip('/')).is_file():
        if not args.release and asset in ('assets/logo.png', 'assets/hero-editorial.webp'):
            print('PENDING:', asset)
        else:
            errors.append('Missing asset: ' + asset)
# CSS background references and catalog navigation are also local resources.
import re
# All corporate pages close with the approved support band just before the footer.
support_pattern = r'<section class="support-band">.*?</section>'
reference = re.search(support_pattern, (ROOT / 'funcionalidades.html').read_text(), re.S).group()
for name in pages:
    html = (ROOT / name).read_text()
    if re.findall(support_pattern, html, re.S) != [reference]:
        errors.append(f'Missing, duplicate or inconsistent support band: {name}')
    if not re.search(support_pattern + r'\s*</main>\s*<footer class="corporate-footer"', html, re.S):
        errors.append(f'Support band must immediately precede footer: {name}')
details = {name for name in pages if name.startswith('funcionalidad-')}
if len(details) != 19:
    errors.append(f'Expected 19 detail pages, got {len(details)}')
# Every detailed screen must have an adjacent explanation, and the parent
# catalog must remain selected in the shared navigation.
detail_css = (ROOT / 'assets/detalles.css').read_text()
if 'a[aria-current="location"]:not(.btn){color:#ebb753;font-weight:700}' not in detail_css:
    errors.append('Missing active catalog navigation style')
for name in sorted(details):
    html = (ROOT / name).read_text()
    if 'href="funcionalidades.html" aria-current="location"' not in html:
        errors.append(f'Missing active catalog navigation: {name}')
    screen_blocks = re.findall(r'<article class="screen-detail [^"]+">.*?</article>', html, re.S)
    if not screen_blocks or any(block.count('class="screen-explanation"') != 1 or block.count('class="detail-figure ') < 1 for block in screen_blocks) or sum(block.count('class="detail-figure ') for block in screen_blocks) != html.count('class="detail-figure '):
        errors.append(f'Each screenshot must belong to an explained functional block: {name}')
    if 'class="detail-practice"' in html or '<h3>Un caso práctico</h3>' in html:
        errors.append(f'Unexpected practical example: {name}')
    capabilities = re.findall(r'<section class="detail-capabilities">.*?</section>', html, re.S)
    if len(capabilities) != 1 or capabilities[0].count('<article>') != 6:
        errors.append(f'Expected six explained capabilities: {name}')
    if 'class="related-context"' not in html:
        errors.append(f'Missing expanded workflow or module context: {name}')
    back = re.search(r'<a class="detail-back" href="([^"]+)">', html)
    return_link = re.search(r'<nav class="detail-return"[^>]*><a href="([^"]+)">Volver a todas las funcionalidades</a></nav>', html)
    if not back or not return_link or back.group(1) != return_link.group(1):
        errors.append(f'Missing independent catalog return link: {name}')
    related = re.search(r'<nav class="detail-links"[^>]*>.*?</nav>', html, re.S)
    if not related or 'href="funcionalidades.html"' in related.group():
        errors.append(f'Catalog return should not be a related feature: {name}')


# The complete capture catalog remains reachable through the dedicated pages.
all_captures = {f'assets/capturas/{p.name}' for p in (ROOT / 'assets/capturas').iterdir() if p.suffix in ('.png', '.webp')}
detail_capture_links = {link for name in details for link in pages[name].links if link.startswith('assets/capturas/')}
if not all_captures.issubset(detail_capture_links):
    errors.append('Capture missing from detail pages')
for name in {'index.html', 'solucion.html', 'funcionalidades.html'} | details:
    html = (ROOT / name).read_text()
    if 'class="capture-links"' in html:
        errors.append(f'Redundant capture links: {name}')
    if html.count('class="capture-screen ') != html.count('class="capture-zoom"'):
        errors.append(f'Missing visual zoom cue: {name}')
if not details.issubset(set(pages['funcionalidades.html'].links)):
    errors.append('Detail page missing from catalog navigation')
if len(list((ROOT / 'assets/capturas').glob('*.png'))) != 0 or len(list((ROOT / 'assets/capturas').glob('*.webp'))) != 76:
    errors.append('Expected 76 WebP captures and no PNG captures')
for css in (ROOT / 'assets').glob('*.css'):
    for ref in re.findall(r'url\(\s*[\"\']?([^\"\')]+)', css.read_text()):
        if not urlsplit(ref).scheme and not (css.parent / ref).is_file():
            errors.append(f'Missing CSS resource: {css.name}: {ref}')
# El formulario nace cerrado: solo lo abre el Panel, y la página no lleva claves ni escribe HTML recibido.
contact = (ROOT / 'contacto.html').read_text()
form = re.search(r'<form class="contact-form" id="demo-form" method="post">.*?</form>', contact, re.S)
if not form or '<fieldset disabled>' not in form.group() or not re.search(r'<button[^>]*type="submit" disabled>', form.group()):
    errors.append('Contact form must be disabled in the HTML')
if 'challenges.cloudflare.com' in contact:
    errors.append('Turnstile must only load when the form is open')
if '<div id="contacto-formulario" hidden>' not in contact or 'mailto:info@cofradiaone.es' not in contact:
    errors.append('With the form closed, the contact page must offer the email address')
for path in sorted(ROOT.glob('*.html')):
    if re.search(r'Web en preparación|Canal en preparación|WhatsApp', path.read_text()):
        errors.append('Leftover preparation notice: ' + path.name)
script = (ROOT / 'assets/contacto.js').read_text()
if re.search(r'innerHTML|insertAdjacentHTML|localStorage|sessionStorage|document\.cookie|[a-f0-9]{32}', script) or 'answer?.abierto !== true' not in script:
    errors.append('Contact script must fail closed, keep nothing and carry no keys')
# Planes: la página no lleva planes ni precios propios, y no escribe HTML recibido.
plans = (ROOT / 'planes.html').read_text()
if '€' in plans or plans.count('id="catalogo-planes"') != 1 or 'id="catalogo-consulta"' not in plans or re.search(r'id="comparativa"[^>]* hidden', plans) is None or 'catalogo-borrador' in plans:
    errors.append('Plans page must carry no plans, no prices and no draft of its own')
catalog = (ROOT / 'assets/catalogo.js').read_text()
if re.search(r'innerHTML|insertAdjacentHTML|localStorage|sessionStorage|document\.cookie', catalog) or 'data?.version !== 2' not in catalog:
    errors.append('Catalog script must render text only and check the contract version')
if not re.search(r'<div class="form-grid" id="plan-elegido" hidden>', form.group() if form else ''):
    errors.append('Chosen plan must stay hidden until the catalog answers')
# La seguridad del servidor bloquea los estilos escritos dentro de la página: solo valen los de las hojas de estilo.
for path in sorted(ROOT.glob('*.html')):
    if re.search(r'<[^>]+\sstyle=|<style', path.read_text()):
        errors.append('Inline style would be blocked by the server: ' + path.name)
# Legal: los huecos del titular se rellenan al publicar, nunca en este repositorio, que es público.
legal = (ROOT / 'legal.html').read_text()
if args.release and 'class="pendiente"' in legal:
    errors.append('Legal page still has pending data: ' + ', '.join(sorted(set(re.findall(r'class="pendiente">([^<]+)', legal)))))
if not args.release and re.search(r'\b(?:\d{8}|[XYZ]\d{7})-?[A-Z]\b', legal):
    errors.append('Legal page must not carry a tax ID in this public repository')
for error in errors:
    print('FAIL:', error)
if not errors:
    print('PASS: static structure and local references')
print('Browser, SMTP, legal and deployment checks are not covered.')
sys.exit(bool(errors))
