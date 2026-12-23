# CofradiaOne · Web corporativa

Web independiente, HTML5, CSS y JavaScript sin dependencias.

## Vista local

Ejecutar `python3 -m http.server 8000` desde la raíz y abrir http://localhost:8000.

## Pendientes de publicación

- Incorporar assets/logo.png y assets/hero.jpg autorizados.
- Capturas reales de la demo integradas en Inicio, Solución y Funcionalidades (21 recursos WebP; ampliación en nueva pestaña).
- Aprobar precios, textos legales y tratamiento de datos.
- Habilitar contacto y demo con validación en servidor y protección antiabuso.
- Certificar navegación, accesibilidad y diseño responsive.
- Configurar Nginx y HTTPS. No desplegado todavía.

## Comprobaciones estáticas

`python3 tests/check_site.py` verifica identificadores, anclas y recursos locales; admite imágenes pendientes en desarrollo.

`python3 tests/check_site.py --release` exige también los recursos gráficos. No sustituye QA de navegador, correo ni revisión legal.

## Revisión aislada en VPS

Consultar `deploy/nginx-preview.conf` y `docs/publicacion.md`. Verificar puerto y configuración antes de instalar. No activar acceso público durante la revisión.
