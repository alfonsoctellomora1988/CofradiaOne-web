#!/usr/bin/env python3
"""Web en local con un catálogo ficticio, para las pruebas. No es un servidor de publicación.

    python3 tests/servidor_prueba.py [--port 8000] [--sin-catalogo]
"""
import argparse, functools, http.server, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
CATALOG = (ROOT / 'tests/datos/catalogo-prueba.json').read_bytes()
# La misma política que deploy/nginx-preview.conf.
CSP = "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self'; img-src 'self' data:; connect-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'none'"


class Handler(http.server.SimpleHTTPRequestHandler):
    catalog = CATALOG
    protocol_version = 'HTTP/1.1'

    def do_GET(self):
        path = self.path.split('?')[0]
        if path not in ('/api/v1/catalogo-comercial', '/api/v1/solicitudes-comerciales'):
            return super().do_GET()
        # El formulario, cerrado: como está de fábrica.
        body = self.catalog if path.endswith('catalogo-comercial') else b'{"abierto":false}'
        self.send_response(200 if body else 503)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def end_headers(self):
        self.send_header('Content-Security-Policy', CSP)
        super().end_headers()

    def log_message(self, *_):
        pass


def serve(port=0, catalog=CATALOG):
    handler = type('Prueba', (Handler,), {'catalog': catalog})
    return http.server.ThreadingHTTPServer(('127.0.0.1', port), functools.partial(handler, directory=str(ROOT)))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--port', type=int, default=8000)
    parser.add_argument('--sin-catalogo', action='store_true')
    args = parser.parse_args()
    with serve(args.port, b'' if args.sin_catalogo else CATALOG) as server:
        print(f'http://localhost:{args.port}/planes.html · datos ficticios', flush=True)
        server.serve_forever()
