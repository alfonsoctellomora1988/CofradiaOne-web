# WEB-COM-01 — Solicitudes comerciales

Formulario de `contacto.html` conectado con el Panel Central. **Cerrado al público** hasta aprobar la información de privacidad y completar las pruebas de integración en el servidor.

## Cómo funciona

1. En el HTML el formulario está deshabilitado. `assets/contacto.js` pregunta `GET /api/v1/solicitudes-comerciales`.
2. Solo si el Panel responde `{"abierto": true, …}` se carga Turnstile, se muestra la información de privacidad aprobada y se habilitan los campos. Sin respuesta, con cualquier error o sin JavaScript, la página se queda como estaba.
3. Al enviar, `POST` a la misma ruta. La web solo confirma cuando el Panel devuelve la referencia, que se da con la solicitud ya guardada.
4. Si no hay confirmación, se avisa y se puede repetir: el reintento lleva la misma clave y no se duplica.

La web no conoce la base de datos del Panel ni ninguna clave suya. nginx añade la clave privada y la dirección de quien visita: `deploy/nginx-contacto.conf.example`.

Contrato completo de la API: `redesign/docs/API_SOLICITUDES_COMERCIALES.md` del Panel, rama `feature/gestion-comercial-6-17`.

## Datos que se piden

Motivo, nombre, hermandad y correo son obligatorios; localidad, teléfono, número aproximado de hermanos y mensaje, opcionales. Si se llega desde Planes, también el plan y la forma de pago, que se pueden cambiar o quitar; solo se ofrecen los publicados. No se piden censos ni datos de hermanos. La casilla confirma que se ha leído la información de privacidad; no es un consentimiento para enviar publicidad.

## Pruebas

| Caso | Resultado el 26/12/2026 |
|---|---|
| COM01 envío válido y referencia | PASS, en navegador contra un Panel local |
| COM02 campos no válidos | PASS: se marca el campo, con su texto, y recibe el foco |
| COM03 abuso y spam | PASS en el Panel, con un servicio Turnstile de prueba |
| COM04 fallo de red sin falso éxito | PASS en navegador |
| COM05 reintento sin duplicado | PASS: doble clic, y el mismo envío repetido |
| COM06 acceso restringido en el Panel | PASS en el Panel |
| COM07 privacidad y conservación | Mecanismo probado; **el texto y los plazos están sin aprobar** |
| COM08 sin alta automática | PASS en el Panel |

Sin probar: nginx del servidor, el widget real de `cofradiaone.es`, Safari, Firefox y lectores de pantalla.

## Antes de abrirlo

Titular y texto de privacidad aprobados, plazo de conservación, destinatario de los avisos, widget de Turnstile para `cofradiaone.es`, claves instaladas y prueba completa en el servidor. Mientras está cerrado, la página ofrece info@cofradiaone.es en su lugar; al abrirlo, el script cambia el correo por el formulario. Hay que revisar también la privacidad de `legal.html`.
