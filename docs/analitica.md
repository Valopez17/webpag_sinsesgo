# Analítica de sinsesgo.com

- Contenedor: Google Tag Manager `GTM-NGPRJS52`. Propiedad GA4: `G-SPRL9KR22Z` (se configura **solo dentro de GTM**; no instalar gtag.js en el código).
- Consentimiento (Consent Mode v2) antes de GTM, en `<head>` de cada página: publicidad siempre `denied`; `analytics_storage` `granted` salvo que la persona lo desactive en /aviso-de-privacidad (clave `ss_analytics` en localStorage) y `denied` por defecto en EEE, Reino Unido y Suiza.
- Toda página nueva debe copiar el bloque «Consentimiento + Google Tag Manager» del `<head>` y el `<noscript>` justo después de `<body>`. La prueba `tests/site.test.mjs` lo exige para cada `.html`.

## Eventos (dataLayer, `assets/js/main.js`)

| Evento | Cuándo | Parámetros |
| --- | --- | --- |
| `whatsapp_click` | Clic en cualquier enlace `https://wa.me/` | `page_path`, `cta_location` y `state_code` si el enlace es de una entidad (panel del mapa) |
| `email_click` | Clic en cualquier enlace `mailto:` | `page_path`, `cta_location` |
| `quote_start` | Apertura del modal «Cotiza» o primer foco en el formulario de contacto | `page_path`, `form_id` (`modal` / `contacto`), `cta_location` y `state_code` si el CTA es de una entidad (mapa o directorio) |
| `quote_step` | Avance a los pasos 2 y 3 del modal | `page_path`, `form_id`, `step`, `cta_location`, `state_code` (entidad elegida en el campo opcional) |
| `generate_lead` | Solo cuando `/api/contact` responde `ok:true` | `page_path`, `form_id`, `cta_location`, `state_code` (entidad elegida, si la hay) |
| `map_interaction` | Mapa y directorio por entidad (`assets/js/tilemap.js`): primer uso (`first_use`), selección en el mapa o el buscador (`select`), apertura de una entidad en el directorio (`directory_open`), llegada con ancla `#entidad` (`anchor`) y apertura de una página estatal (`open`). El paso del cursor no se mide. | `page_path`, `map_id`, `interaction`, `state_code` (clave de entidad, p. ej. `ZAC`) |
| `service_link_click` | Clic en un enlace editorial a una página de servicio (`data-ev="servicio"`, p. ej. el hero de inicio) | `page_path`, `cta_location`, `link_url` (ruta interna) |
| `article_like` | Firma de una publicación (`assets/js/publicaciones.js`): marcar «me gusta». Quitarlo no se mide. | `page_path`, `item_id` (slug) |
| `share` | Firma de una publicación: compartir con el menú del sistema o copiando el enlace (evento recomendado de GA4) | `page_path`, `method` (`nativo` / `copiar_enlace`), `content_type` (`article`), `item_id` |

Nunca se envían nombre, correo, teléfono, mensaje ni respuestas del formulario (servicio, ámbito). La entidad (`state_code`) es una clave geográfica agregada para medir interés comercial por territorio; no describe preferencias políticas.

## Configuración en GTM

Variables (capa de datos): `DLV - page_path` → `page_path`; `DLV - cta_location` → `cta_location`; `DLV - form_id` → `form_id`; `DLV - step` → `step`.

Activadores (evento personalizado, coincidencia exacta): `CE - whatsapp_click`, `CE - email_click`, `CE - quote_start`, `CE - quote_step`, `CE - generate_lead`, `CE - service_link_click`.

Variables adicionales: `DLV - link_url` → `link_url` (`service_link_click`); `DLV - map_id`, `DLV - interaction` y `DLV - state_code` (`map_interaction`).

Importación lista: `docs/gtm/sinsesgo-eventos-comerciales.json` (ver la sección «Importar en GTM» más abajo).

Etiquetas:
1. **Etiqueta de Google** con ID `G-SPRL9KR22Z`, activador *Initialization - All Pages*. Parámetros de configuración: `allow_google_signals` = `false`, `allow_ad_personalization_signals` = `false`. Configuración de consentimiento: requiere `analytics_storage`.
2. **GA4 - Evento** (una por evento o una sola con nombre `{{Event}}` y los cinco activadores), con ID de medición `G-SPRL9KR22Z` y parámetros `page_path`, `cta_location`, `form_id`, `step`.

## Configuración en GA4

- Marcar `generate_lead` como evento clave.
- Dimensiones personalizadas (ámbito evento): `cta_location`, `form_id`, `step`.
- Medición mejorada: **desactivar «Interacciones con formularios»** (generaría form_start/form_submit duplicados y contaría envíos fallidos). Mantener vistas de página y desplazamientos.
- Recopilación de datos: Google Signals desactivado; personalización de anuncios desactivada para todas las regiones.
- Retención de datos: la que defina la empresa (14 meses recomendado).
- Probar con la vista previa de GTM (Tag Assistant) antes de publicar el contenedor.

## Importar en GTM

Archivo: `docs/gtm/sinsesgo-eventos-comerciales.json` (formato de exportación de GTM, versión 2). Contiene:

- 8 variables de capa de datos (`DLV · page_path`, `cta_location`, `form_id`, `step`, `link_url`, `map_id`, `interaction`, `state_code`).
- 7 activadores de evento personalizado (`CE · whatsapp_click`, `email_click`, `quote_start`, `quote_step`, `generate_lead`, `service_link_click`, `map_interaction`).
- 1 etiqueta «Evento de GA4» con nombre `{{Event}}` y ID de medición `G-SPRL9KR22Z`. **No incluye etiqueta de Google**: usa la que ya está publicada.

Pasos: GTM › Administrar › Importar contenedor › elegir el archivo › Espacio de trabajo existente › **Combinar** › «Cambiar el nombre de las etiquetas, activadores y variables en conflicto» › Confirmar. Después: Vista previa (Tag Assistant), comprobar los eventos y **Enviar › Publicar**.

En GA4 (Administrar): registrar como dimensiones personalizadas de evento `cta_location`, `form_id`, `step`, `link_url`, `map_id`, `interaction`, `state_code`; marcar `generate_lead` como evento clave; desactivar «Interacciones con formularios» en la medición mejorada.

## Investigación de mercados (`/investigacion-de-mercados`)

- No añade eventos: usa `quote_start`, `quote_step`, `generate_lead`, `whatsapp_click`, `email_click` y `service_link_click`, con `cta_location` `im-hero`, `im-medio`, `im-cierre`, `im-ejemplo` e `im-publicaciones`. WhatsApp lleva el código de origen `[IM-…]`.
- Los botones «Cotiza» de la página llevan `data-servicio="Investigación de mercados"`. Ese atributo solo preselecciona la opción en el modal y **no** se envía a la capa de datos.

## Firma de las publicaciones: «me gusta» y compartir

- Los contadores públicos se guardan en el Durable Object `Reacciones` del Worker (`/api/reacciones`, binding `REACCIONES`, almacenamiento SQLite, migración `v1` en `wrangler.jsonc`). Cloudflare lo crea al desplegar; no requiere configuración en el panel.
- Solo se guardan dos números por publicación (`l:<slug>`, `s:<slug>`). No se guarda la IP ni ningún dato de la persona; el límite por IP (30 acciones cada 10 min) vive en memoria del Worker.
- El «me gusta» de cada navegador se recuerda en `localStorage` (`ss_like:<slug>`) para poder quitarlo. Es un contador orientativo: no impide que alguien lo infle borrando su almacenamiento.

## Excluir las visitas del equipo aunque cambie la IP

Abre /equipo-interno en el dominio principal y elige «Excluir mis visitas». Recarga las pestañas abiertas. Cada perfil usa su propia cookie __Host-ss_interno, sin identificadores personales, con vigencia máxima de un año. Si se borra o caduca, vuelve a activar la exclusión. Para revertirla usa «Volver a incluir mis visitas» y recarga las pestañas. La página de preferencias se sirve sin etiquetas y fuera del sitemap.

El bloque de exclusión consulta la cookie antes del consentimiento, desactiva la medición de GA4 y omite la carga de GTM en el navegador marcado. El consentimiento de privacidad sigue siendo independiente. Para pruebas instrumentadas usa otro perfil. Esta opción no afecta al histórico de GA4, al registro del servidor ni a Search Console.
