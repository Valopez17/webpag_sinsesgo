# Sin Sesgo — Sitio web

Sitio web de **Sin Sesgo Consulting SC**, consultora de investigación electoral y opinión pública (México).
Este repositorio contiene la homepage de alta fidelidad y el sistema visual que servirá para las páginas interiores.

> Estado: **prototipo para revisión creativa**. Todo lo marcado `[entre corchetes]` está pendiente de confirmar con la consultora. No se inventaron clientes, cifras, resultados, certificaciones, equipo ni datos de contacto.

## Estructura

```
sin-sesgo/
├── index.html                  # Homepage
├── assets/
│   ├── css/styles.css          # Tokens, componentes, secciones y animaciones
│   ├── js/main.js              # Animaciones de entrada, menú, acordeón, línea de tiempo, formulario, hero
│   └── img/
│       ├── logo-original.png   # Logotipo entregado por el cliente (fuente, no modificar)
│       ├── logo-ink.png        # Logotipo completo, fondo transparente, color tinta #17212B
│       ├── logo-ivory.png      # Logotipo completo, fondo transparente, color marfil #F3F0E9
│       ├── wordmark-ink.png    # Solo "SIN SESGO" (reserva para versiones compactas)
│       ├── wordmark-ivory.png
│       ├── favicon.png         # La "O" de anillos del logotipo
│       ├── photos/             # Fotografías del hero, la franja "En territorio" y la sección "Por qué"
│       └── team/               # Retratos en blanco y negro del equipo (originales, sin retoque)
├── docs/
│   └── brief-original.md       # Brief creativo original
└── README.md
```

Páginas previstas (aún no construidas): `servicios.html`, `nosotros.html`, `metodologia.html`, `contacto.html`. Por ahora son anclas dentro de la homepage.

## Cómo verlo

HTML, CSS y JavaScript sin dependencias ni paso de compilación. Abre `index.html` en el navegador, o sirve la carpeta:

```bash
python3 -m http.server 8000
# http://localhost:8000
```

Las tipografías se cargan desde Google Fonts, así que se necesita conexión para verlas.

## Sistema visual

| Token | Valor | Uso |
|---|---|---|
| `--ink` | `#17212B` | Texto, fondos oscuros |
| `--ivory` | `#F3F0E9` | Fondo base |
| `--blue` | `#C4D7E4` | Sección de método, acentos sobre oscuro |
| `--coral` | `#F26D6D` | Acento (coral editorial): acción y cierre comercial |
| `--coral-d` | `#B83A3A` | Coral profundo para texto sobre marfil (contraste AA) |

**Tipografía:** Instrument Serif (titulares de sección y numerales), Manrope (texto, botones, etiquetas) e Inter Tight (titular del hero).

**Idea de marca:** *sesgo* significa inclinación. Los kickers llevan una pequeña línea inclinada −12° y el logotipo aporta la línea horizontal y la "O" de anillos concéntricos.

**Componentes reutilizables:** botón (`.btn`, variantes `.primary` y `.solid`), kicker, acordeón de servicios (`.svc`), pasos de método (`.r`), puntos clave (`.pts`), franja fotográfica (`.band`), formulario, placeholder (`.ph`).

**Servicios (confirmados):** Encuestas preelectorales, Encuestas de entrada, Encuestas de salida y Conteos rápidos. Para agregar uno se duplica un bloque `.svc` en `index.html`. Las encuestas de entrada y de salida son servicios distintos.

## Logotipo

El header cambia de versión según el scroll: sobre la fotografía del hero usa `logo-ivory.png`; al pasar el hero, el header se vuelve sólido y usa `logo-ink.png`. El footer usa `logo-ivory.png`.

Las versiones en tinta y marfil se generaron a partir de `logo-original.png` (negro sobre blanco) convirtiendo la luminancia en transparencia. Así el logotipo ya no aparece como un recuadro blanco sobre la fotografía. Pendiente: vectorizar el logotipo (SVG) para mayor nitidez.

## Animaciones de entrada

- **Hero (al cargar):** la fotografía aparece, el header baja, las cuatro líneas del titular suben en secuencia y al final entran el texto y el botón.
- **Secciones (al hacer scroll):** los titulares suben palabra por palabra desde una máscara; los bloques de texto y las tarjetas suben con un fundido; las listas (servicios, pasos, puntos clave, footer) entran en cascada; el "20" sube desde abajo; la regla de 21 marcas se enciende una a una.
- Se activan con `IntersectionObserver`, una sola vez por elemento.
- **Accesibilidad:** con `prefers-reduced-motion: reduce` no se aplica ninguna animación de entrada y todo aparece en su estado final. Sin JavaScript también se ve completo. Los titulares conservan su texto completo para lectores de pantalla (`aria-label`). La secuencia de fotografías del hero tiene botón de pausa.

## Proceso de construcción

1. **v0.1 — Primera propuesta.** Homepage con las siete secciones del brief, paleta y tipografías propuestas y acordeón de servicios.
2. **v0.2 — Refinamiento de dirección de arte.** Auditoría crítica (identidad, tipografía, composición, ritmo, recursos gráficos, titulares y CTAs): idea del "nivel", titulares escalonados, ritmo de fondos (marfil, tinta, marfil, azul, marfil, coral, tinta), el "20" gigante en cursiva, títulos fijos (*sticky*) en servicios y método, botones con relleno animado.
3. **v0.3 — Versión fotográfica.** Hero con secuencia de fotografías y palabra rotativa en el titular, header transparente sobre el hero, franja "En territorio" y fotografía en la sección "Por qué Sin Sesgo", y logotipo real del cliente.
4. **v0.4 — Logo corregido, animaciones, CTA y repositorio** *(esta versión)*:
   - El logotipo se veía como un recuadro blanco porque el PNG original tenía fondo blanco opaco. Se reemplazó por versiones transparentes en tinta y marfil, y se agregó el favicon.
   - Se añadieron las animaciones de entrada descritas arriba.
   - El CTA principal del hero cambió de "Conoce nuestros servicios" a **"Habla con un investigador"** y ahora lleva a la sección de contacto.
   - Las imágenes incrustadas en el HTML (base64) pasaron a archivos en `assets/img/photos/`; el archivo único se separó en `index.html`, `assets/css` y `assets/js`.
   - Se eliminó código sin uso de versiones anteriores (campo de puntos del hero, símbolo del logotipo provisional).

## Sección "Nuestro equipo"

Franja compacta `#equipo` (≈ 480 px de alto en desktop) entre "Por qué Sin Sesgo" y el cierre comercial: fondo blanco, título y texto centrados, y cinco cuadros de 140 px en una sola fila. Los dos primeros son retratos en blanco y negro (`assets/img/team/`, usados tal como se entregaron; solo se recortan con CSS a cuadrado): **Verónica Arredondo** (`retrato-02.png`) y **Valeria Falcón** (`retrato-01.png`), con el nombre de pila en tipografía manuscrita (Caveat) y el nombre completo en gris debajo. Los otros tres son cuadros negros vacíos (`.slot`) reservados para futuros integrantes: para activar uno, se sustituye el `<div class="ph-img"></div>` por una `<img>` y se añade su `<p class="first">`.

En móvil la retícula pasa a 3 columnas. Hover discreto (acercamiento lento de la foto) y entrada con el sistema de animaciones existente.

Pendiente: cargos (no se muestran hasta confirmarse) y la página "Conoce al equipo", que por ahora enlaza a la misma sección.

## Pendientes de contenido

- Nombres, cargos y perfiles del equipo.
- Correo, teléfono y dirección; aviso de privacidad y redes sociales.
- **Fotografías:** confirmar origen y licencia de las imágenes actuales y sustituirlas por fotografía documental propia si se desea. La fotografía de "Por qué Sin Sesgo" (`plaza-caminando.png`) se usa tal como se entregó, sin retoque ni cambio de color.
- Revisar el titular rotativo del hero ("México", "la Gen Z", "los compradores") contra el posicionamiento electoral de la marca.
- Conexión real del formulario (hoy solo valida y muestra un mensaje).

## Siguientes pasos sugeridos

1. Página interior de **Servicios**, con el mismo acordeón y componentes.
2. Páginas de **Nosotros**, **Metodología** y **Contacto**.
3. Extraer header y footer a plantillas compartidas cuando existan varias páginas.
4. Auditoría de rendimiento y accesibilidad con el contenido final.

## Despliegue en Cloudflare (Workers Static Assets)

El sitio es estático y no tiene paso de compilación. Se despliega con la integración automática de Cloudflare con GitHub.

- `wrangler.jsonc`: proyecto `sinsesgo`; sirve la raíz del repositorio (`"directory": "./"`), por lo que todas las rutas relativas (`assets/css`, `assets/js`, `assets/img`) se conservan idénticas.
- `.assetsignore`: excluye de la publicación lo que no es web (README, `docs/`, archivos de configuración e imágenes sin uso). Siguen en el repositorio.
- Peso: el archivo más grande publicado es `plaza-caminando.png` (~2.4 MiB); el límite de Cloudflare es 25 MiB por archivo. No hay videos.
- Sin formularios de terceros: el formulario envía a `POST /api/contact` (Worker propio, ver `docs/formulario-contacto.md`).

Configuración en Cloudflare (Workers & Pages → Create → Import a repository): repositorio `Valopez17/webpag_sinsesgo`, rama `main`, nombre del proyecto `sinsesgo` (debe coincidir con `name` de `wrangler.jsonc`), comando de build vacío y comando de deploy `npx wrangler deploy`. Cada push a `main` publica de nuevo.

## Historial reciente

- **v1.5:** aviso de privacidad y SEO técnico. (1) `aviso-de-privacidad.html` (se sirve en `/aviso-de-privacidad`: con `html_handling` por defecto, un archivo `foo.html` se sirve sin barra final) con el texto íntegro de `docs/aviso-de-privacidad.md`; enlace discreto en el footer y aviso simplificado visible antes del botón de envío en los dos formularios. (2) Metadatos: title, description, canonical, `es-MX`, Open Graph, Twitter/X Cards, favicon (`favicon.png`, `favicon.ico`, `apple-touch-icon.png`), imagen social `assets/img/og-sin-sesgo.jpg` (1200×630, compuesta con la foto del Zócalo y el logo existentes) y JSON-LD `Organization` + `WebSite` solo con datos institucionales confirmados. (3) `sitemap.xml` y `robots.txt` (permite todo salvo `/api/` y declara el sitemap). (4) `tests/site.test.mjs`: pruebas estáticas de SEO, aviso, sitemap/robots, archivos publicados y ausencia de rastreadores/secretos. Sin cambios en el Worker, Turnstile, bindings ni `wrangler.jsonc`. Sin analítica ni rastreadores.
- **v1.6:** ajustes técnicos previos a publicar contenido. (1) Rendimiento: el LCP real (P75 5,156 ms) lo marcaba la palabra rotativa del titular a los ~4.5 s, porque el titular partía de `opacity:0` y Chrome ignora las fotos de ancho completo como candidato LCP. Ahora el titular parte de `opacity:.01` (misma apariencia), la cortina de entrada del hero es un velo que se disuelve (`.slides::before`) en lugar de animar la opacidad de las fotos, y las fotos se sirven en AVIF/WebP con hash en `assets/img/opt/` (móvil 900 px / escritorio), generadas con `tools/optimize-images.py` (los originales siguen en `assets/img/photos`). Preload con `fetchpriority="high"` de la primera foto (móvil y escritorio), fotos 2 y 3 y la banda se piden tras la carga (`.rdy`; la rotación espera a que estén listas), foto de plaza con `<picture>` + `srcset` (perezosa), logos en WebP sin pérdida, preconnect a `fonts.gstatic.com` y `_headers` con caché `immutable` solo para `assets/img/opt/*`. (2) Aviso de privacidad: sección 7 actualizada (Cloudflare Web Analytics). Sin cambios en diseño, textos comerciales, formularios, Worker, Turnstile, bindings ni `wrangler.jsonc`.
- **v1.4:** confirmación posterior al envío. Cuando la API confirma el envío (`ok: true`), el modal «Hablemos» se cierra (si aplica) y se abre una ventana de confirmación independiente («Mensaje enviado.» + «Volver al inicio»), con el mismo `<dialog>` nativo, paleta y animación del modal. Los formularios se restablecen. Los errores conservan el comportamiento de reintento. Sin cambios en el Worker, Turnstile ni la configuración de Cloudflare.
- **v1.3:** formulario de contacto funcional. Worker `src/worker.js` con `POST /api/contact` (validación, Turnstile con Siteverify, hostname y acción, límite de frecuencia, honeypot) y envío con Cloudflare Email Sending (binding `EMAIL` restringido a `contacto@sinsesgo.com`, Reply-To = correo del visitante). El front (contacto y modal) confirma solo cuando Cloudflare acepta el envío y, ante un error, conserva los datos y pide un token nuevo. Requiere el secreto `TURNSTILE_SECRET_KEY` en Cloudflare: ver `docs/formulario-contacto.md`. Sin cambios de diseño.
- **v1.2:** la tercera variante del hero pasa de "los compradores" a "el electorado" (las tres frases usan "decide"). En pantallas de hasta 860 px el botón Menú queda en el extremo derecho, con el mismo margen lateral que el logo (el `nav` vacío se contaba como tercer elemento del `flex` y lo centraba). Desktop sin cambios.
- **v1.1:** ajustes de móvil y contacto. (1) El titular del hero ya no se corta en 320–430 px: la palabra rotativa podía no partirse por una regla de especificidad y "compradores" sobresalía; ahora parte la línea y, solo para "los compradores", reduce la sangría lo necesario. Desktop sin cambios. (2) Concordancia: el verbo rotatorio es `decide` con México y la Gen Z, y `deciden` con los compradores ("Entender cómo deciden los compradores"). (3) `contacto@sinsesgo.com` como `mailto` en contacto y footer. (4) Espacio oculto (`hidden`, `data-wa`) para WhatsApp Business: se activa poniendo el número en `https://wa.me/52XXXXXXXXXX` y quitando `hidden`. (5) Los formularios ya no simulan un envío exitoso: avisan que aún no envían y remiten al correo. Propuesta de integración en `docs/propuesta-formulario.md` (no implementada).
- **v1.0:** configuración para Cloudflare Workers Static Assets (`wrangler.jsonc` y `.assetsignore`). Sin cambios de diseño, textos, animaciones ni comportamiento.
- **v0.9.1:** el paso 3 del modal "Hablemos" incluye el campo opcional "Celular o WhatsApp" (`type="tel"`, teclado numérico en móvil).
- **v0.9:** se elimina la sección "Las personas detrás de los datos" (retratos, nombres y enlace "Conoce al equipo"), junto con su CSS y la tipografía Caveat. Los retratos siguen guardados en `assets/img/team/` por si se retoma. Queda el bloque de texto "Equipo" dentro de "Por qué Sin Sesgo".
- **v0.8.1:** se elimina la rayita inclinada que antecedía a las etiquetas de sección (`.kicker`); las etiquetas quedan alineadas con el titular.
- **v0.8:** los botones "Hablemos" del hero y "Cuéntanos tu caso" (servicios) abren un modal por pasos (`<dialog>` nativo: Esc, foco atrapado, bloqueo de scroll): 1) qué quiere entender, 2) ámbito, 3) nombre y correo. Imagen lateral con la fotografía del Zócalo (oculta en móvil). Sin JavaScript o sin soporte de `<dialog>`, los enlaces llevan a `#contacto`. El formulario del cierre coral se conserva tal cual. Sigue sin backend: el envío es de prototipo.
- **v0.7.1:** "En territorio" a 88vh y cierre coral a 100svh en desktop.
- **v0.7:** optimización para laptop y pantallas anchas (1440, 1920 y 2560 px): paddings verticales y titulares con `clamp()` solo desde 1024 px (tablet y móvil conservan su escala), contenedor hasta 1920 px, franja fotográfica sin altura excesiva y foto de "Por qué Sin Sesgo" en 4 columnas desde 1700 px. Altura total de la página a 1920×1080: de ~9450 a ~7590 px. Animaciones de entrada afinadas (20 px, 700 ms, curva `cubic-bezier(.22,1,.36,1)`, 100 ms entre elementos), revelado con máscara en la fotografía, entrada escalonada de retratos y nombres, y transiciones suaves en el acordeón (los paneles cerrados quedan fuera del árbol de accesibilidad). Si el JavaScript falla o se prefiere menos movimiento, todo el contenido permanece visible. Se eliminan los placeholders visibles (contacto, aviso de privacidad, redes) y la columna "Institucional" del footer.
- **v0.6:** nueva fotografía en "Por qué Sin Sesgo" (personas caminando por una plaza, vista cenital) y se elimina su pie de foto provisional.
- **v0.5:** CTA del hero cambia a "Hablemos"; se elimina la línea de tiempo de la sección de trayectoria; servicios ampliados a cuatro con descripciones confirmadas; textos de los cuatro pasos de método y de "Equipo" sin placeholders; nombres completos bajo los retratos; se desactiva el rebote de *overscroll* (`overscroll-behavior: none`) para evitar la línea blanca arriba y abajo.

## Páginas generadas

`encuestas-electorales.html` y `404.html` se generan con `python3 tools/build_paginas.py` a partir de `tools/plantillas/` y de la cabecera, pie y ventana de cotización de `index.html`. No editarlas a mano: editar la plantilla y volver a generar. Requiere Node para prerenderizar el mapa por entidad.

## Publicaciones («México, en datos»)

`/publicaciones` (biblioteca) y `/publicaciones/<slug>` (investigaciones) se generan con `python3 tools/build_publicaciones.py` (`--imagenes` para PNG y portada; `--vista-previa` solo para revisar borradores en local). El inicio muestra las tres últimas investigaciones publicadas entre los marcadores `<!-- publicaciones:inicio/fin -->`. Flujo, plantilla, sistema de gráficas y registro de validación: [`docs/publicaciones.md`](docs/publicaciones.md).

## Inteligencia digital (Apps Script)

`tools/inteligencia-digital/` contiene el MVP gratuito que guarda informes agregados de GA4 y Search Console en Google Sheets. Guía de instalación: [`tools/inteligencia-digital/README.md`](tools/inteligencia-digital/README.md). Esquema: [`ESQUEMA.md`](tools/inteligencia-digital/ESQUEMA.md). No se publica con el sitio (`tools` está en `.assetsignore`).

## Pruebas

`node --test tests/*.mjs`
