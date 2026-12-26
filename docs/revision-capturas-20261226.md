# Revisión de capturas de diciembre de 2026

- Base de diseño: `marketing/integracion-detalles-20261224`, c5103c1.
- Origen de capturas: `marketing/capturas-ampliadas-20261226`, 8a531e1.
- 74 PNG verificados byte a byte contra los SHA de los blobs Git; se conservan los originales sin recortes y los dos documentos WebP de la demo. Se retiran del árbol de revisión las 65 imágenes WebP anteriores sustituidas por PNG. El ZIP no se incorpora.
- 19 fichas enlazadas desde el catálogo. Las 17 anteriores se amplían y se eliminan los casos prácticos; dos nuevas: compras y proveedores, y artículos, ventas y caja de eventos. Se mantienen los módulos del catálogo, el estilo, menú activo, botones y banda de apoyo antes del pie.
- Revisión visual de las 74 capturas y OCR. Indicadores coherentes con datos de demostración: Hermandad del Olivar, Valdeolivar, correos example.org, identificadores y teléfonos de ejemplo, cuentas bancarias enmascaradas; el QR del carné apunta a localhost (no se visitó). No se detectaron credenciales de producción. Esta revisión no equivale a certificar la procedencia de todos los nombres o domicilios; confirmar que los datos han sido generados para la demo antes de publicar la web.
- `python3 tests/check_site.py --release`: PASS, incluidos los enlaces de las 19 fichas, recursos gráficos y banda de apoyo.
- QA de navegador mediante vista previa aislada: navegación Inicio → Funcionalidades → Compras y regreso al catálogo, captura cargada, menú activo; 81/81 comprobaciones de anchuras (27 páginas × 375, 768 y 1366 px, mediante iframes en Chromium). Sin desbordamiento de documento ni imágenes cargadas con error; no equivale a una auditoría completa de dispositivos reales ni de todos los controles interactivos.
- Para reproducir la vista: desde la raíz, `python3 -m http.server 8000 --bind 127.0.0.1`; abrir http://127.0.0.1:8000. Para la prueba detallada de navegador use `python3 tests/responsive_all.py` con Playwright instalado.
- Sin despliegue, ni cambio en main o ejecución manual de Actions. Pendientes: verificación final de datos de demo, revisión editorial de Alfonso y aprobación comercial/legal antes de producción.
