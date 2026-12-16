# WEB-COM-01 — Solicitudes comerciales

Propuesta pendiente de validación con Panel 6.17. No habilitar el formulario hasta disponer de receptor real y aviso de privacidad aprobado.

## Flujo
POST /api/v1/solicitudes-comerciales mediante proxy de misma procedencia. El Panel valida y registra la solicitud; devuelve 201 y referencia pública opaca. No crear instalaciones, contratos ni usuarios automáticamente. El catálogo publicado es la referencia comercial; cualquier presupuesto conserva sus condiciones acordadas.

## Datos mínimos
Nombre, corporación, email, localidad opcional, motivo enumerado, tramo de hermanos opcional y mensaje opcional. No solicitar censos ni datos de hermanos. Validar longitudes, formato y enumeraciones en servidor. Aviso de privacidad accesible antes del envío; no confundir información de privacidad con consentimiento comercial.

## Controles
HTTPS, límite de tamaño, rate limit, protección antispam, validación de origen y configuración de proxy, idempotencia de reintentos, registro sin contenido personal innecesario, permisos de acceso y política de conservación aprobada. No incluir secretos en JavaScript. No mostrar éxito sin confirmación del servidor.

## QA
COM01 envío válido y referencia; COM02 campos inválidos; COM03 abuso y spam; COM04 fallo de red sin falso éxito; COM05 reintento sin duplicado; COM06 acceso restringido en Panel; COM07 privacidad y conservación; COM08 trazabilidad comercial sin alta automática.

Bloqueantes: receptor, responsable del tratamiento, base jurídica, información legal, retención, pruebas E2E y autorización de publicación.
