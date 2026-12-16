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
        if tag in ('img', 'script') and 'src' in a:
            self.assets.append(a['src'])
        if tag == 'link' and a.get('rel') in ('stylesheet', 'icon'):
            self.assets.append(a['href'])

parser = argparse.ArgumentParser()
parser.add_argument('--release', action='store_true')
args = parser.parse_args()
page = Page()
page.feed((ROOT / 'index.html').read_text(encoding='utf-8'))
errors = []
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
if len(page.ids) != len(set(page.ids)):
    errors.append('Duplicate HTML IDs')
for href in page.links:
    u = urlsplit(href)
    if not u.scheme and not u.netloc and not u.path and u.fragment not in page.ids:
        errors.append('Missing anchor: ' + href)
for asset in set(page.assets + ['assets/hero.jpg']):
    if not (ROOT / asset).is_file():
        if not args.release and asset in ('assets/logo.png', 'assets/hero.jpg'):
            print('PENDING:', asset)
        else:
            errors.append('Missing asset: ' + asset)
for error in errors:
    print('FAIL:', error)
if not errors:
    print('PASS: static structure and local references')
print('Browser, SMTP, legal and deployment checks are not covered.')
sys.exit(bool(errors))
