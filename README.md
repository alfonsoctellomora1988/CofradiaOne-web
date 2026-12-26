# CofradiaOne · Web corporativa

Web independiente, HTML5, CSS y JavaScript sin dependencias.

## Vista local

Ejecutar `python3 -m http.server 8000` desde la raíz y abrir http://localhost:8000.

## Pendientes de publicación

- Recursos gráficos originales y logotipos incorporados; se utiliza assets/hero-editorial.webp.
- Revisión de diciembre: 74 capturas PNG de la versión 6.17.3 (commit 8a531e1) y dos vistas de documentos preexistentes. 19 páginas de detalle, incluidas Compras y proveedores y Artículos, ventas y caja de eventos. Se añaden tareas, ejercicios, conciliación y arqueo; se retiran los casos prácticos. Capturas ampliables en nueva pestaña; carga diferida.
- Aprobar precios, textos legales y tratamiento de datos.
- Abrir el formulario de contacto: está conectado con el Panel y probado en local, pero cerrado hasta aprobar la privacidad. Ver `docs/contacto-comercial.md`.
- Certificar navegación, accesibilidad y diseño responsive.
- Configurar Nginx y HTTPS. No desplegado todavía.

## Comprobaciones estáticas

`python3 tests/check_site.py` verifica identificadores, anclas y recursos locales; admite imágenes pendientes en desarrollo.

`python3 tests/check_site.py --release` exige también los recursos gráficos. No sustituye QA de navegador, correo ni revisión legal.

## Revisión aislada en VPS

Consultar `deploy/nginx-preview.conf` y `docs/publicacion.md`. Verificar puerto y configuración antes de instalar. No activar acceso público durante la revisión.
