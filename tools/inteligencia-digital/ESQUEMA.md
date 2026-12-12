# Esquema de tablas · Sin Sesgo | Inteligencia Digital

Cada tabla es una pestaña de la hoja «Sin Sesgo | Inteligencia Digital». La fila 1 tiene los encabezados y los datos empiezan en la fila 2, listos para conectar con Looker Studio.

Reglas comunes:

- **Fechas como texto** `AAAA-MM-DD` (meses `AAAA-MM`). Así Sheets no las convierte a otra zona. En Looker Studio, cambiar el tipo del campo a *Fecha*.
- **`zona_horaria`** indica en qué zona está expresada la fecha de la fila:
  - Search Console: siempre `America/Los_Angeles` (hora del Pacífico, como la entrega Google).
  - GA4: la zona de la propiedad, leída de la propia API (`America/Mexico_City` si así está configurada).
- **Sin duplicados.** Cada ejecución vuelve a pedir días completos y reemplaza en la tabla todas las filas de esos días. La clave única de cada tabla se indica abajo.
- **`estado`** (solo en los resúmenes):
  - `final`: dato consolidado; si los valores son `0`, ese día de verdad no hubo actividad.
  - `provisional`: GA4 puede seguir procesando ese día. Por defecto son los últimos 2 días.
  - `pendiente`: todavía no hay dato. Las métricas quedan **vacías, no en cero**.
  - `parcial`: solo en usuarios mensuales; el mes no ha terminado o contiene días provisionales.
- **Antes del primer día con datos** de cada fuente no se escriben filas, para no confundir «no se medía» con «cero».
- **`actualizado_en`**: fecha y hora de la extracción, en `America/Mexico_City`.
- Solo hay datos agregados. Ninguna tabla contiene nombres, correos, teléfonos ni contenido de formularios.

## Search Console (tipo de búsqueda: web)

| Tabla | Columnas | Clave única |
| --- | --- | --- |
| `gsc_resumen_diario` | fecha, clics, impresiones, ctr, posicion_media, posicion_x_impresiones, estado, zona_horaria, actualizado_en | fecha |
| `gsc_consultas` | fecha, consulta, clics, impresiones, ctr, posicion_media, posicion_x_impresiones, zona_horaria, actualizado_en | fecha + consulta |
| `gsc_paginas` | fecha, pagina, clics, impresiones, ctr, posicion_media, posicion_x_impresiones, zona_horaria, actualizado_en | fecha + pagina |
| `gsc_consultas_paginas` | fecha, consulta, pagina, clics, impresiones, ctr, posicion_media, posicion_x_impresiones, zona_horaria, actualizado_en | fecha + consulta + pagina |

- El resumen incluye las consultas anonimizadas. Las tablas de detalle no, así que su suma puede ser menor que el resumen.
- Al agrupar por consulta o página, Google puede omitir filas poco frecuentes.
- Para promediar la posición en Looker Studio, usar `SUM(posicion_x_impresiones) / SUM(impresiones)`; no promediar `posicion_media`. Para el CTR, `SUM(clics) / SUM(impresiones)`.
- Las tablas de detalle solo guardan datos consolidados. Un día reciente que aún no aparece está marcado `pendiente` en el resumen.

## Google Analytics 4 (propiedad 569364121)

| Tabla | Columnas | Clave única |
| --- | --- | --- |
| `ga4_resumen_diario` | fecha, usuarios_activos_dia, usuarios_nuevos, sesiones, sesiones_con_interaccion, vistas, eventos, eventos_clave, estado, zona_horaria, actualizado_en | fecha |
| `ga4_usuarios_mensuales` | mes, usuarios_activos_mes, usuarios_totales_mes, usuarios_nuevos, sesiones, estado, zona_horaria, actualizado_en | mes |
| `ga4_paginas` | fecha, ruta, vistas, usuarios_activos_dia, tiempo_interaccion_seg, eventos_clave, zona_horaria, actualizado_en | fecha + ruta |
| `ga4_adquisicion` | fecha, canal, fuente, medio, campana, pagina_entrada, sesiones, sesiones_con_interaccion, usuarios_activos_dia, eventos_clave, zona_horaria, actualizado_en | fecha + canal + fuente + medio + campana + pagina_entrada |
| `ga4_geografia` | fecha, pais, region, ciudad, sesiones, usuarios_activos_dia, zona_horaria, actualizado_en | fecha + pais + region + ciudad |
| `ga4_conversiones` | fecha, evento, ruta, cta_location, form_id, paso, link_url, entidad, eventos, zona_horaria, actualizado_en | fecha + evento + ruta + cta_location + form_id + paso + link_url + entidad |
| `ga4_mapa` | fecha, map_id, interaccion, entidad, eventos, zona_horaria, actualizado_en | fecha + map_id + interaccion + entidad |

- **Usuarios únicos:** `usuarios_activos_dia` cuenta personas de un solo día y **no se suma** entre días. Para un mes, usar `ga4_usuarios_mensuales`, que calcula GA4 sin duplicar personas. Las sesiones, vistas y eventos sí se pueden sumar.
- `ga4_conversiones` incluye `whatsapp_click`, `email_click`, `quote_start`, `quote_step`, `generate_lead` y `service_link_click`. `entidad` es la clave de la entidad (p. ej. `ZAC`) cuando el CTA del mapa o del directorio la indica o cuando se elige en el formulario; sirve para medir el interés comercial por entidad. Las columnas personalizadas (`cta_location`, `form_id`, `paso`, `link_url`, `entidad`) se llenan cuando la dimensión está registrada en GA4. Si no lo está, dicen `(no registrada)`. `(not set)` significa que el evento no trae ese parámetro.
- `ga4_mapa` contiene solo `map_interaction`. `interaccion` vale `first_use`, `select` (mapa o buscador), `directory_open` (acordeón del directorio), `anchor` (llegada con `#entidad`) u `open` (página estatal, cuando exista); `entidad` es la clave del estado, por ejemplo `ZAC`.
- `ga4_adquisicion` usa la atribución de sesión (canal, fuente y medio de la sesión).

## Control

| Tabla | Contenido |
| --- | --- |
| `_registro` | Una fila por paso de cada ejecución: ejecutado_en, proceso (`instalar`, `probar`, `diaria`, `historial`), fuente, tabla, desde, hasta, filas, resultado (`ok`, `error`, `omitido`, `continúa`, `completo`), detalle (incluye cuota restante de GA4 y avisos de dimensiones sin registrar o de umbrales de privacidad) |
| `_leeme` | Diccionario resumido de tablas, dentro de la propia hoja |
