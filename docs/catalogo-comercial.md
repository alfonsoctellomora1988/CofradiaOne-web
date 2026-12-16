# WEB-CAT-01 — Catálogo comercial centralizado (bloqueante)

El Panel Central es la única fuente de planes y precios. La web no contiene tarifas manuales ni inventadas.

## Contrato propuesto, pendiente de contrastar con el Panel actual
GET /api/v1/catalogo-comercial (misma procedencia mediante proxy Nginx).
Respuesta JSON: version de esquema, lista ordenada de planes publicados, nombre, descripción, precios en unidades monetarias menores, moneda, periodicidad, tratamiento fiscal, cuota de implantación si procede, prestaciones y límites públicos, destacado.
No exponer datos de clientes, contratos, descuentos privados, credenciales ni identificadores internos innecesarios.

## Criterios de aceptación
- CAT01: cambio de precio publicado en Panel visible en web sin desplegar código.
- CAT02: alta, orden y retirada de planes publicados reflejados en web.
- CAT03: planes privados y borradores excluidos.
- CAT04: retirada no altera contratos existentes.
- CAT05: fallo de API muestra indisponibilidad, nunca precios inventados.
- CAT06: datos inválidos rechazados; renderizado como texto, sin HTML arbitrario.
- CAT07: pruebas E2E contra Panel de QA y revisión de impuestos y periodicidades.
- CAT08: endpoint público de solo lectura y sin acceso a datos privados.

No publicar la web hasta certificar estos criterios. Ruta y esquema son propuesta, no API existente verificada.
