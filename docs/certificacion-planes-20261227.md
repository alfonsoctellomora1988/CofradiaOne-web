# Página de Planes: validación del 27/12/2026

En local, con un catálogo ficticio y la misma política de seguridad que `deploy/nginx-preview.conf`. **No es una certificación del servidor ni autoriza a publicar.**

| Prueba | Resultado |
|---|---|
| `tests/check_site.py` | PASS |
| `tests/planes_browser.py` (Chromium) | 73 PASS con cuatro planes, uno gratuito: planes, selector, destacado, comparativa, plan elegido, vacío, 22 respuestas malas, sin JavaScript, foco y siete tamaños |
| `tests/responsive_all.py`, 27 páginas en siete tamaños | 189 PASS |
| Ejemplo de nginx del catálogo, con nginx real y un Panel simulado | PASS: clave y dirección propias, una sola copia por minuto, sin parámetros, solo lectura y límite de visitas |

## Lighthouse 12.8.2

| Página | | Rendimiento | Accesibilidad | Buenas prácticas |
|---|---|---|---|---|
| Planes | Móvil | 95 | 100 | 100 |
| Planes | Escritorio | 100 | 100 | 100 |
| Contacto | Móvil | 95 | 100 | 100 |
| Contacto | Escritorio | 100 | 100 | 100 |

SEO da 69 porque la web pide a los buscadores que no la indexen mientras está en preparación.

## Visto en otras páginas, sin tocar

- Con la política de seguridad puesta, el navegador bloquea los estilos escritos dentro del HTML. En las páginas que los tienen, los textos de «Hablemos de tu hermandad» pierden el centrado y buenas prácticas baja a 89-93. En Planes ya están en la hoja de estilos.
- Funcionalidades: contraste insuficiente en algunos separadores (accesibilidad 95-96).

El rendimiento móvil de esas páginas dio entre 90 y 94, con otras pruebas en marcha en el mismo equipo. No es comparable con la certificación anterior.

## Sin probar

Servidor real, Safari, Firefox, lectores de pantalla y teléfonos físicos.
