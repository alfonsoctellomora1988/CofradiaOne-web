# WEB-CAT-01 — Página de Planes y catálogo comercial

El Panel Central es la única fuente de planes y precios. La web no lleva ninguno: los pide al abrir la página.

**Estado (27/12/2026): desarrollado y probado en local. Sin publicar.** Los nombres, los precios y las cuatro tarjetas están aprobados por el titular. Falta autorizar el despliegue.

## Cómo funciona

1. `assets/catalogo.js` pide `GET /api/v1/catalogo-comercial` a la propia web; nginx lo reenvía al Panel con su clave (`deploy/nginx-catalogo.conf.example`).
2. Se comprueba la respuesta entera. Si algo no es lo esperado, no se enseña **ningún** plan: aparece un aviso y el botón «Consultar condiciones».
3. Con planes: tarjetas, comparativa y servicios adicionales. Todo entra como texto.
4. El selector mensual/anual solo sale si todos los planes con precio tienen las dos modalidades. No se calculan ahorros.
5. Cada botón lleva a `contacto.html?plan=…&modalidad=…&motivo=contratacion#contacto`. El plan se puede cambiar o quitar, y el Panel lo vuelve a comprobar. El formulario sigue cerrado.
6. El plan gratuito trae `gratis_hasta`: su tarjeta dice «Sin coste» y hasta cuántos hermanos llega. En la comparativa comparte columna con el plan de pago que tenga las mismas funciones («Gratis y Esencial»).

Contrato versión 2, completo: `redesign/docs/API_CATALOGO_COMERCIAL.md` del Panel, rama `feature/plan-gratis-6-17`. La versión 1 era una propuesta que nunca se publicó: no podía llevar dos precios por plan ni un plan sin precio.

## Diseño

Reglas propias en `assets/site.css` con el prefijo `.planes-page`; tras cambiarlas, `python3 tools/build_css.py`. Después hay que actualizar la copia del Panel (`redesign/bin/sync-web-planes.py`), que es la que usa la vista previa.

## Probarlo

```bash
python3 tests/servidor_prueba.py --port 8000     # web con un catálogo ficticio
python3 tests/check_site.py
python3 tests/planes_browser.py                  # necesita Playwright
```

La demostración completa, con el Panel, es `redesign/tests/planes-demo.py` en el repositorio del Panel.

## Criterios de aceptación

| Caso | Resultado el 27/12/2026 |
|---|---|
| CAT01 cambio de precio visible sin desplegar | PASS en el Panel (API) |
| CAT02 alta, orden y retirada | PASS en el Panel (API) |
| CAT03 borradores excluidos | PASS |
| CAT04 retirar no altera contratos | PASS |
| CAT05 fallo de API sin precios inventados | PASS, 22 respuestas malas |
| CAT06 datos inválidos rechazados, sin HTML | PASS |
| CAT07 de extremo a extremo con el Panel de QA | PASS en local; **sin probar en el servidor** |
| CAT08 solo lectura y sin datos privados | PASS |
