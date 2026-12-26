# Certificación web corporativa — 26/12/2026

Referencia evaluada: `c2f2479dd3c599313b59c80d8604f8cc3aae24f2`.

## Evidencia aportada por el operador

- `python3 tests/check_site.py --release`: PASS, estructura estática y referencias locales.
- `python tests/responsive_all.py --url http://127.0.0.1:8771`: 189/189 PASS, 27 páginas en siete resoluciones (375×667, 390×844, 412×915, 768×1024, 1024×768, 1366×768, 1920×1080).
- Informe local: `CofradiaOne-Responsive-20261226-131544` en Descargas. Resultados de consola comunicados por el operador; JSON y capturas no adjuntados.
- Incidencias de entorno resueltas: instalación local de Playwright en entorno virtual y cambio del puerto de pruebas 8770 a 8771.

## Alcance y límites

Chromium: navegación HTTP, desbordamiento horizontal y comportamiento del menú según el test existente. No certifica WCAG, Safari, Firefox, rendimiento, SMTP, privacidad, API ni despliegue. Diseño aprobado por el operador.

## Pendientes

Accesibilidad, rendimiento, seguridad de publicación, privacidad de capturas, documentación legal, recepción comercial, catálogo del Panel, sitemap e indexación. Mantener noindex y formulario deshabilitado hasta autorización. No publicar en producción.
