# Sistema visual de Sin Sesgo

Fuente de verdad: la página principal. Este sistema la evoluciona; no es un rebranding. Se aplica al inicio y a todas las páginas de servicio.

## Paleta (tokens en `:root` de `assets/css/styles.css`)

| Token | Valor | Uso |
| --- | --- | --- |
| `--paper` (alias `--ivory`) | `#F8F9FA` | Fondo principal y texto claro sobre tinta |
| `--ink` | `#17212B` | Texto, secciones oscuras, botón sólido |
| `--blue` | `#C4D7E4` | Secciones de apoyo (experiencia, banda), datos sobre fondo oscuro |
| `--blue-l` | `#E8EFF4` | Superficie suave (CTA intermedio) |
| `--mineral` | `#3458A4` | Gráficas, datos estadísticos, estados interactivos y foco |
| `--mineral-l` | `#DDE5F2` | Rangos y resaltados suaves en gráficas y tablas |
| `--coral` | `#F26D6D` | Solo conversión y firma: botón principal del héroe, franja de cierre «Cotiza», subrayado del menú, línea del pie y una línea de tendencia por visualización |
| `--mute` | `#55606B` | Texto secundario (contraste AA sobre `--paper`) |

Reglas de color:
- Coral con moderación: máximo un bloque grande por página (la franja de cierre) y el CTA principal.
- Toda gráfica usa tinta, gris y mineral; el coral no codifica datos.
- Sobre tinta, los acentos van en `--blue` (el mineral no tiene contraste suficiente sobre tinta).
- Sin degradados, sin lavanda, sin sombras marcadas. Radios de 3-4 px en tarjetas; los botones conservan su forma de píldora.

## Tipografía (sin cambios)

- Titulares: Instrument Serif, con itálica para el énfasis (una palabra o línea, nunca un párrafo).
- Texto e interfaz: Manrope. Etiquetas («kicker»): Manrope 700, 13 px.
- Cifras protagonistas: Instrument Serif en gran escala, tracking negativo.

## Fotografía

- Documental, en blanco y negro para páginas de servicio, contextualizada en México y en trabajo de campo real.
- Pie «Fotografía ilustrativa» cuando no corresponda a un estudio concreto.
- AVIF + WebP en `assets/img/opt/` con hash en el nombre; ancho mínimo de 900 px.

## Componentes compartidos de servicio (`assets/css/servicios.css`, prefijo `sv-`)

| Componente | Clase | Uso |
| --- | --- | --- |
| Héroe con visualización | `sv-hero`, `sv-viz`, `#sv-field` | H1 + texto + CTA a la izquierda; campo de puntos a la derecha |
| Franja de cifras | `sv-stats` | Solo cifras validadas |
| Cuadrícula con micrográficas | `sv-uses`, `sv-ugrid`, `.mv` | Qué permite decidir |
| Sección oscura con foto | `sv-modes`, `sv-photo`, `sv-mode`, `sv-steps` | Modalidades y proceso |
| Tabla con intervalos | `sv-specs`, `sv-row`, `sv-ci` | Muestras y márgenes |
| CTA intermedio | `sv-mid` | Tras especificaciones |
| Entregables | `sv-deliver`, `doc` | Ejemplos marcados «Ilustrativo» |
| Experiencia | `sv-cases`, `case.hero`, `case.c2-c4` | Una ficha protagonista + secundarias |
| Preguntas frecuentes | `#preguntas` + `.svc` del inicio | Acordeón común |
| Cierre | `cta sv-cta` | Franja coral con Cotiza y WhatsApp |

Componentes del inicio que se reutilizan tal cual: cabecera, menú, botones (`btn`, `btn solid`, `btn primary`, `btn wa`), acordeón `.svc`, franja `.cta`, pie, barra móvil `.mbar`, modal de cotización y animaciones `data-r`, `data-split`, `data-stagger`.

### Página de investigación de mercados (`assets/css/mercados.css`, `body.mk`)

Excepción aprobada para explorar, solo en esta página: dirección de periodismo de datos (Latinometrics), con fondo marfil, titulares serif en mineral, lectura en Source Serif 4 y una paleta complementaria exclusiva para gráficas (petróleo, jade, ámbar, lavanda y terracota). El coral sigue reservado para la conversión y el verde para WhatsApp. Detalle en `docs/investigacion-de-mercados.md`.

## Reglas SEO y de conversión para nuevas páginas de servicio

- Un solo H1 con el nombre del servicio; H2 por bloque; H3 en tarjetas y preguntas.
- Todo el texto en el HTML inicial; las visualizaciones son decorativas (`aria-hidden`).
- Title, description, canonical, Open Graph y JSON-LD `Service` + `BreadcrumbList`; alta en `sitemap.xml`.
- CTA «Cotiza» (modal) y WhatsApp con código de origen `[XX-UBICACION]` en héroe, CTA intermedio y cierre.
- Enlace desde el menú o desde el servicio correspondiente del inicio.
- Incluir el bloque de consentimiento + Google Tag Manager y el `<noscript>` (ver `docs/analitica.md`); los CTA llevan `data-loc` para atribuir eventos.
- Verificar con `node --test tests/*.mjs`, axe y Lighthouse móvil antes de publicar.

## Mapa por entidad (componente editorial)

- Cartograma hexagonal de las 32 entidades (opción A aprobada). Geometría en `assets/data/mx-entidades.json`; cada uso tiene su propio archivo de datos (`assets/data/mapa-*.json`) con `estados`, `porDefecto` y `valores` por clave de entidad.
- El SVG se prerenderiza en el HTML con `tools/build_paginas.py` (llama a `assets/js/tilemap.js` desde Node). Así el mapa se ve sin JS y los enlaces a páginas estatales son `<a href>` rastreables.
- Colores: mosaico `--blue-l`; con página `--mineral`; seleccionado o con foco `--ink`; anillo de foco de teclado `--coral`. Sin degradados ni colores partidistas.
- Una entidad solo se marca como «Página disponible» y se enlaza cuando su página existe en el repositorio: el script de construcción y las pruebas lo verifican.
- Para otra variable (calendario electoral, indicadores, resultados de una investigación), se crea un nuevo `assets/data/mapa-<tema>.json` y se reutiliza el mismo marcado.
- Directorio territorial (`#directorio`): una ficha `<details name="entidades">` por entidad, con `id` = slug (`#zacatecas`), `<h3>` con el nombre y datos verificados de `assets/data/entidades-mx.json` (capital, distritos federales, elección local 2027, con fuentes). Está en el HTML inicial; el mapa y el directorio se sincronizan y el ancla se actualiza con `history.replaceState`, sin crear URLs nuevas ni entradas en el sitemap.
- No se afirma experiencia, oficinas ni cobertura por entidad: solo datos públicos verificables y la invitación a cotizar.
