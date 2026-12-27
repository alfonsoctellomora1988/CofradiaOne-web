# Expediente legal de la web corporativa

**Textos aprobados por el titular el 27/12/2026**, para salir con el formulario cerrado. Ese mismo día decidió salir con el **formulario abierto**: los cambios que eso exige en Privacidad y Cookies, y el párrafo del plan Gratis en el aviso legal, están en `legal.html`, **aprobados también por el titular el 27/12/2026**. Aprobar los textos no autoriza a publicar. Sin publicar y sin revisión de un profesional.

Antes de publicar hay que rellenar los huecos marcados (`class="pendiente"`): nombre, NIF y dirección del titular, fecha y plazo de las copias, y confirmar la ubicación del servidor, las copias en Backblaze y las transferencias. **Se rellenan en la copia que se instala, no en este repositorio, que es público.** `python3 tests/check_site.py --release` falla mientras quede alguno.

El widget de Turnstile tiene que ir **sin «pre-clearance»**: con ella dejaría una cookie (`cf_clearance`) y Cookies dice que no hay ninguna. Al probarlo en el servidor, comprobar que el navegador no guarda nada.

Lo que sigue es la lista de trabajo anterior.

## Datos pendientes de confirmar
- Titular del servicio, forma jurídica, NIF, domicilio, contacto y datos registrales cuando procedan.
- Responsable del tratamiento de solicitudes comerciales y canal de ejercicio de derechos.
- Proveedores efectivos de alojamiento, correo, antispam y otros servicios, ubicación y transferencias cuando procedan.
- Base jurídica, finalidades, destinatarios y plazos de conservación por tratamiento.

## Aviso legal
Identificación del titular, objeto de la web, condiciones de uso, propiedad intelectual, enlaces y canal de contacto. No atribuir titularidad a una cofradía por la experiencia personal del fundador.

## Privacidad
Separar visitas a la web, solicitudes comerciales y comunicaciones promocionales. Informar antes de recoger datos. No exigir consentimiento promocional para atender una consulta. No solicitar datos de hermanos en el formulario.

## Cookies y tecnologías
Inventariar cookies, almacenamiento local, scripts externos y solicitudes a terceros en navegador real. Determinar si procede consentimiento y configurar el mecanismo antes de activar tecnologías no necesarias. No incorporar analítica ni publicidad por defecto.

## Contratación
Coordinar con las plantillas del Panel: propuesta, alcance, precio, condiciones de servicio, soporte, migración, tratamiento de datos, devolución o supresión y finalización. Diferenciar el tratamiento comercial propio del tratamiento de datos por cuenta de cada hermandad.

## Puerta de publicación
Titular confirmado; textos aprobados; inventario técnico verificado; enlaces legales accesibles; formulario y API certificados; noindex retirado únicamente con autorización. No mostrar directorio público, contadores ni clientes sin autorización.
