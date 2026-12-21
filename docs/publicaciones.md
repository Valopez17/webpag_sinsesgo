# Publicaciones · «México, en datos»

Biblioteca de investigaciones originales en `/publicaciones`, enlazada desde el menú principal y el pie. Cada investigación tiene URL propia (`/publicaciones/<slug>`), metadatos SEO, datos estructurados `Article` + `BreadcrumbList`, autor, fechas, fuentes, metodología, gráficas SVG originales, piezas descargables y enlaces a los servicios.

Categorías: **Electoral**, **Mercados** y **Economía y sociedad**. Una categoría sin investigaciones muestra un aviso en la biblioteca; no se crean páginas de categoría vacías ni publicaciones de relleno. Cuando una categoría tenga varias investigaciones se puede crear `/publicaciones/<categoria>` como página propia.

El Observatorio Electoral será un recurso independiente; no forma parte de esta sección.

## Archivos

| Archivo | Qué es |
| --- | --- |
| `tools/publicaciones/registro.json` | Biblioteca: categorías y ficha de cada publicación (título, SEO, autor, fechas, estado) |
| `tools/publicaciones/<slug>/datos.json` | Cifras con la clave de su fuente y lista de fuentes con URL y fecha |
| `tools/publicaciones/<slug>/figuras.py` | Gráficas calculadas desde los datos (ninguna cifra a mano) |
| `tools/publicaciones/<slug>/articulo.html` | Texto editorial con marcadores `{{fig-*}}`, `{{CIFRAS}}`, `{{TABLA}}`, `{{SERVICIOS}}`, `{{METODO}}` |
| `tools/pubkit.py` | Componentes reutilizables: cartograma con hallazgo, círculos proporcionales, unidades (un cuadro por unidad), hemiciclo, votación con umbral, línea de tiempo y envoltura editorial de figura (columna, `is-wide` o banda `is-band` marfil/azul/tinta) |
| `tools/plantillas/publicacion.html`, `publicaciones.html` | Plantillas de artículo y biblioteca |
| `tools/render_imagenes.py` + `tools/fonts/` | PNG 1080×1350 para redes y portada 1200×630, con Chrome y las tipografías de la marca (OFL) |
| `assets/css/publicaciones.css`, `assets/js/publicaciones.js` | Estilos `pub-` y filtro/índice |
| `assets/publicaciones/<slug>/` | Descargables publicados: SVG, PNG, CSV y portada |

## Flujo de una publicación

1. Crear la carpeta `tools/publicaciones/<slug>/` con `datos.json`, `figuras.py` y `articulo.html`, y su ficha en `registro.json` con `"estado": "borrador"`.
2. `python3 tools/build_publicaciones.py --vista-previa --imagenes` y revisar en local. **No subir a `main` una construcción con `--vista-previa`**: incluye borradores en la biblioteca y en el inicio.
3. Validar cada cifra (ver registro de abajo). Las pruebas comprueban que cada fuente citada existe y que los totales concilian.
4. Para publicar: `"estado": "publicada"`, `"fecha_publicacion": "AAAA-MM-DD"` y `fecha_actualizacion`; añadir las dos líneas de `_redirects` del nuevo slug; `python3 tools/build_publicaciones.py --imagenes`, `python3 tools/build_paginas.py` y `node --test tests/*.mjs`.

Un borrador se genera siempre con `noindex, nofollow`, una marca visible «Borrador · no publicado», sin `datePublished` y fuera del sitemap, la biblioteca y el inicio.

## Sistema visual de las gráficas

- Figura: tarjeta blanca, «Gráfica N» en mineral, título Instrument Serif, subtítulo, gráfica, fuente enlazada y firma «Sin Sesgo · México, en datos».
- Cada gráfica se dibuja en dos tamaños (escritorio 960 y móvil 400) para conservar el tamaño del texto; el CSS muestra uno.
- Datos en tinta, grises y mineral. El coral solo marca un umbral o la fecha de corte, una vez por gráfica.
- Accesibilidad: `role="img"` con título, tabla «Ver los datos» y, en el cartograma, leyenda en HTML.
- Diseño de cada gráfica, líneas editoriales, pieza para redes, ejes de variación y QC visual: `docs/identidad-visual.md`; componentes en `tools/vizkit.py` (catálogo: `python3 tools/vizkit_catalogo.py salida.html`).

## Registro de validación · Elecciones México 2027 (corte: 12 de diciembre de 2026)

| Dato | Valor | Fuente principal | Comprobación |
| --- | --- | --- | --- |
| Jornada electoral | 6 jun 2027 | INE, comunicado 330; TEPJF, Calendario Electoral Local | Coinciden |
| Diputaciones federales | 500 = 300 MR + 200 RP | INE, comunicado 327 | INE, comunicado 536 |
| Gubernaturas | 17 (lista) | INE, Anteproyecto de presupuesto 2027 | TEPJF; `entidades-mx.json` |
| Congresos locales / entidades con ayuntamientos | 31 / 30 | INE, comunicado 330 | TEPJF por entidad |
| Cargos locales | 19,288 (corte 16 nov 2026) | INE, Segundo Informe del Plan Integral, tabla 1, p. 5 | 17 + 1,098 + 17,736 + 437 = 19,288 |
| Regidurías / sindicaturas | 14,148 / 1,786 | INE, Segundo Informe | + 1,802 presidencias = 17,736 cargos de ayuntamiento |
| Presidencias municipales y alcaldías | 1,802 | INE, Segundo Informe | Igual al encabezado del TEPJF |
| Cargos auxiliares | 437 | INE, Segundo Informe | Campeche: 23 presidencias + 23 sindicaturas + 92 regidurías de juntas municipales; Tlaxcala: 299 presidencias de comunidad (igual en el TEPJF) |
| Diputaciones locales por congreso | 31 valores, total 1,098 | TEPJF | Suma = 1,098 del INE (extraído dos veces del PDF) |
| Distritos federales por entidad | total 300 | INE, distritación 2023 | Ya verificados en `entidades-mx.json` |
| Casillas previstas | 176,741 | INE, comunicado 370 | Sesión del CG del 3 dic 2026 |
| Reforma electoral constitucional | 259–234–1, 11 mar 2026 | Diario de los Debates | Varias fuentes; umbral 330 = ⌈2/3 × 494⌉ (calculado) |
| Elección judicial | 4 jun 2028 | DOF, 2 jun 2026 | Varias fuentes |
| Plurinominales: mecanismo | 30 nov 2026; límite 23 ago 2027 | INE, comunicado 536 | INE, nota del 1 dic 2026 |

### Cotejo final (12 de diciembre de 2026)

Cada cifra se cotejó contra el documento oficial citado, leído completo mediante lector web (el entorno de construcción no tiene acceso directo a los dominios oficiales):

- **TEPJF, Calendario Electoral Local (actualización del 10 nov 2026):** las 31 cifras de diputaciones locales (MR + RP) se extrajeron tres veces con resultados idénticos y suman 1,098, igual que el INE. Encabezado: 17 gubernaturas, 31 congresos, 1,802 presidencias municipales (incluye las 16 alcaldías de la CDMX). Campeche 138 cargos de juntas municipales + Tlaxcala 299 presidencias de comunidad = 437. Coahuila solo ayuntamientos; Durango y Veracruz solo diputaciones.
- **INE, comunicados 327, 330, 370, 536, anteproyecto de presupuesto, Yucatán (30 nov) y versión estenográfica del 3 dic:** confirmados en sus páginas.
- **Distritos por entidad:** coinciden en las 32 entidades con el Acuerdo INE/CG130/2023 y con los totales de las cinco circunscripciones (61, 59, 60, 61, 59).
- **Votación de la reforma:** Diario de los Debates, sesión No. 24 (259–234–1, «no hay mayoría calificada») y Gaceta Parlamentaria. Un boletín con 269–225 corresponde a la reforma de 2022 y no aplica.
- **Elección judicial:** decreto publicado en el DOF el 2 jun 2026, transitorio tercero: primer domingo de junio de 2028 (4 de junio), federal y local el mismo día.

Enlaces corregidos en el cotejo: el Diario de los Debates (antes apuntaba a un anexo sin la votación), la distritación (antes, una guía con totales por circunscripción) y el DOF (antes, un .doc ilegible).

Coherencia automatizada (`tests/publicaciones.test.mjs`): cada fuente citada existe en `datos.json`; los totales concilian; el CSV coincide fila por fila con los datos; el texto contiene las cifras de los datos.

Diferencia detectada y no usada: el INE da dos incrementos de casillas frente a 2024 (6,738 en el comunicado 370 y 6,560 según la cifra de 170,181 del anteproyecto). Por eso el texto no da ese incremento.

### Conciliación de cargos locales: fechas de corte y diferencias entre fuentes

| Fuente | Fecha / corte | Total | Ayuntamientos | Regidurías | Sindicaturas | Presidencias | Diputaciones | Gubernaturas | Auxiliares |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| INE, comunicado 330 | 31 jul 2026 | 19,609 | 18,057 | 14,365 | 1,890 | 1,802 | 1,098 | 17 | 437 |
| TEPJF, Calendario Electoral Local (encabezado) | 10 nov 2026 | — | — | — | — | 1,802 | 1,098 (por entidad: 664 MR + 434 RP) | 17 | 138 + 299 |
| **INE, Segundo Informe del Plan Integral (vigente)** | **corte 16 nov 2026; presentado 23 nov 2026** | **19,288** | **17,736** | **14,148** | **1,786** | **1,802** | **1,098 (664 MR + 434 RP)** | **17** | **437** |
| INE, nota sobre Yucatán | 30 nov 2026 | 19,609 | — | 14,365 | 1,890 | — | — | — | — |

- **Cifra que usa la investigación:** el Segundo Informe, por ser el documento oficial más reciente con fecha de corte explícita, elaborado con información de los 32 OPL (circular INE/UTVOPL/135/2026) y recibido por el Consejo General el 30 nov 2026. No se encontró un informe posterior al 12 dic 2026.
- **Diferencia con julio:** −321 cargos, todos en ayuntamientos (−217 regidurías y −104 sindicaturas). Gubernaturas, diputaciones, presidencias y auxiliares no cambian. Regidurías: 14,148 / 19,288 = 73.35 % → **73.4 %** (antes, 73.3 % con las cifras de julio).
- **La nota de Yucatán** (30 nov) es posterior en fecha de publicación, pero repite las cifras de julio y no indica corte; se considera arrastre del comunicado 330.
- **Sin reparto por entidad:** no existe desglose oficial por entidad de la diferencia. El desglose por entidad de ayuntamientos del calendario del TEPJF (leído con lector web) suma 1,804 presidencias, 1,866 sindicaturas y 14,341 regidurías y concejalías, que no concilian con su propio encabezado ni con el INE. La investigación no publica cargos de ayuntamiento por entidad (el CSV solo indica si hay elección de ayuntamientos), así que nada se distribuye artificialmente.
- **Casillas:** 176,741, corroboradas en el comunicado 370 (4 sep) y en la versión estenográfica del Consejo General del 3 dic 2026.
- **Acceso a la fuente:** el PDF del Segundo Informe se leyó completo (31 páginas) en el navegador; la tabla 1 de la página 5 contiene el desglose y la página 4 la fecha de corte.


## Plantilla v3: experiencia editorial (propuesta, rama `publicaciones-v3`)

- **Encabezado compacto** con 4 cifras clave y visualización limitada en alto.
- **Índice**: columna fija a la izquierda desde 1280 px (`nav.pub-idx-l`); barra plegable y fija en pantallas menores (`nav.pub-idx-m`). Ambos marcan la sección activa (`aria-current`).
- **«En resumen»**: `{{HALLAZGOS}}` en `articulo.html`, generado con `pubkit.hallazgos()`; tres hallazgos enlazados a su gráfica.
- **Gráficas**: alto limitado por el viewport (`max-height: calc(100vh - 366px)`, 412 px por debajo de 1280 px; mínimo 340 px). Barra única con Ampliar (diálogo `dialog.pub-zoom`), Datos, Descargar, Enlace y Citar. Referencias abreviadas («INE (2026a)») generadas con `pubkit.referencias()` y enlazadas a `#fuente-{id}`.
- **Fuentes**: cada una muestra Publicado, Corte (si aplica) y Consultado (`fecha`, `corte`, `consultado` en `datos.json`).
- **Tabla por entidad**: plegada, con búsqueda sin acentos y orden por columna.
- **Reutilización**: `registro.json → reutilizacion`. Solo se publica con `estado: "aprobada"`; con `--vista-previa` se muestra como propuesta.

## Ajustes finales de la plantilla (rama `feat/publicaciones-ux`)

- **Legibilidad**: los rótulos SVG se dimensionan para el tamaño al que se ven. En escritorio (1024–1920 px), mínimo efectivo de ~12 px en anotaciones y 14–16 px en etiquetas principales. El encabezado usa `cartograma2(variante='encabezado')`: claves de entidad y anotación más grandes. Excepción: en el cartograma móvil (390 px), las claves de 4 letras miden ~9.6 px, el máximo que cabe en cada hexágono; «Ampliar → Acercar» las muestra en grande.
- **Anclas**: un solo desplazamiento: `scroll-padding-top` = cabecera (+ barra del índice por debajo de 1280 px). Los elementos solo añaden `scroll-margin-top: 10px`.
- **Ampliar**: el diálogo abre la gráfica completa ajustada a la pantalla y el botón «Acercar» la amplía con desplazamiento. Lleva subtítulo (unidades), leyenda, notas y fuentes. En móvil ocupa toda la pantalla.
- **Encabezado móvil**: el cartograma pasa a miniatura sin rótulos junto a su pie, porque la gráfica 1 da el detalle. La biblioteca, el inicio y la portada 1200×630 conservan su visualización (`HERO_BIBLIOTECA`, `HERO_PORTADA`).
- **Bloque comercial**: lo añade la plantilla (`{{SERVICIOS}}`) después del artículo, fuera del índice lateral. Va a ancho completo con márgenes `.wrap` y cuatro enlaces en 2 × 2 (1 columna en móvil).
- **Continuidad**: `{{CONTINUIDAD}}` muestra hasta 3 investigaciones publicadas (misma categoría primero). Si no hay otras, solo enlaza a la biblioteca.
- **Fechas**: «corte» se reserva para las fuentes oficiales. Sin Sesgo indica su fecha de consulta («Fuentes consultadas al…», «Consulta de Sin Sesgo»).
- **SVG descargable**: puede tener una variante propia (`descarga=True`). El del cartograma incluye su leyenda.
- **Copia de revisión**: `python3 tools/copia_revision.py <slug> salida.html` genera un archivo autocontenido que funciona sin conexión, con tipografías, logotipos, estilos, scripts y descargas incluidos, y sin GTM.
- **Retícula editorial**: `.pub-body` es una columna de 1,000 px con un único margen izquierdo, alineada junto al índice desde 1280 px y centrada como bloque por debajo. Textos y gráficas comparten el mismo ancho útil, `--pub-texto` = `--pub-ancho` (1,000 px; en la práctica 914–953 px junto al índice, ~105–109 caracteres por línea a 18 px). Las bandas de color sangran `--pub-banda` hacia fuera, de modo que su título, su dibujo y sus fuentes empiezan en el mismo margen que el texto. Las separaciones son `--pub-v1` (texto ↔ bloques) y `--pub-v2` (antes de cada sección).
- **Composición interna de las figuras**: `.pub-fig-i` es una caja interna centrada en el marco. Agrupa etiqueta, título, subtítulo, gráfica, notas y pie con fuentes y acciones, y todo comparte el mismo ancho. Ese ancho es `clamp(--pub-stage-min 800px, alto aprobado × proporción del dibujo, --pub-stage-max 880px)`. La proporción se toma del `viewBox` de escritorio (`--ar`, que escribe `pubkit.figura`). El dibujo se centra dentro de la caja y el alto máximo (`--pub-fig-h`) no cambia. El hemiciclo conserva su tamaño natural de 760 px. En móvil la caja ocupa todo el ancho.

## Estándar editorial permanente de «México, en datos»

Aprobado el 13 de diciembre de 2026 (PR #3). Todas las publicaciones nacen con estas reglas; vienen de la plantilla (`tools/plantillas/publicacion.html`, `assets/css/publicaciones.css`, `tools/pubkit.py`) y no se redefinen por artículo.

**Superficie y color**
- Fondo marfil `#F3F0E9` uniforme en el artículo (`main.pub-lectura`), en la barra del índice y en «Sigue explorando». El encabezado de la investigación y el bloque comercial conservan el fondo tinta.
- Gráficas de fondo claro: marco fino de 1 px color tinta (`clase='is-marco'`), sin bandas de color. Su relleno vertical es breve (12–18 px) para no añadir altura; el dibujo conserva su tamaño.
- Gráficas de fondo oscuro: banda tinta (`clase='is-band is-tinta'`), como la de la reforma. Es la única banda permitida.
- Los dibujos se diseñan para el fondo marfil: los elementos «de fondo» usan azul claro `#C4D7E4`, no blanco. Las piezas para redes mantienen su propio fondo.
- Paleta: tinta `#17212B`, marfil `#F3F0E9`, azul mineral `#3458A4`, azul claro `#C4D7E4`; coral `#F26D6D` solo para énfasis, nunca para identificar partidos.

**Tipografía**
- Párrafos de lectura (cuerpo y metodología): Source Serif 4, 18 px (16.5 px en metodología), alojada en `assets/fonts/source-serif-4/` (SIL OFL 1.1).
- Titulares, títulos de gráficas y cifras destacadas: Instrument Serif.
- Gráficas, tablas, navegación, índice, resumen, pies, notas y controles: Manrope.
- Encabezados de sección (`h2` del cuerpo y de metodología) en azul mineral.
- Texto alineado a la izquierda, nunca justificado.
- Negritas selectivas (`<strong>`, peso 600) solo en los hallazgos estadísticos principales: como guía, dos por párrafo como máximo y no más de ocho por investigación.

**Retícula y figuras**
- Columna de 1,000 px con un margen izquierdo común para encabezados, párrafos, resumen, tabla y metodología.
- Cada figura tiene una caja interna centrada (`.pub-fig-i`) con etiqueta, título, subtítulo, gráfica, notas y pie (fuentes y acciones), todos con el mismo ancho (800–880 px, según la proporción del dibujo y el alto aprobado). La diferencia entre el margen de los párrafos y el margen interno de las figuras es intencional.
- Altura máxima del dibujo: `--pub-fig-h` (viewport − 366 px; − 412 px por debajo de 1280 px; mínimo 340 px). Cada figura completa debe caber en 1024 × 768, 1280 × 720, 1440 × 900 y 1920 × 1080.
- Rótulos SVG: 12 px efectivos como mínimo en anotaciones y 14 px en etiquetas principales, en escritorio.

## Plantilla para varias investigaciones (desde la Investigación 002)

El generador ya no contiene nada propio de una investigación. Lo específico vive en el módulo de cada una (`tools/publicaciones/<slug>/figuras.py`):

- `construir(ctx)` devuelve las figuras y los marcadores del cuerpo (`{{fig-*}}`, `{{EXPLORADOR}}`, …) y, si se quieren, `HERO` (visualización junto al encabezado), `HERO_PORTADA` (gráfica de la portada 1200×630) y `HERO_BIBLIOTECA` (ficha destacada; no se usa si la investigación tiene color de portada propio). `bloques()` devuelve `cifras` (indicadores del encabezado).
- `bloques(ctx)` devuelve `cifras` (franja del encabezado), `marcadores` extra (p. ej. `{{TABLA}}`), `metodo` (párrafos iniciales de «Metodología y fuentes»), `archivos` y `descargas` (archivos que se copian a `assets/publicaciones/<slug>/` y su lista en «Descargas») y `destacada` (cifras de la ficha en la biblioteca).
- `registro.json → numero` (`"001"`, `"002"`, …) numera la ficha destacada.
- El encabezado sin `HERO` ni `cifras` (`.pub-hero-g.is-solo`) existe solo como respaldo técnico: la regla editorial exige resumen gráfico e indicadores (ver «Regla permanente» más abajo).
- Las redirecciones `/publicaciones/<slug>.html` y `/publicaciones/<slug>/` → URL limpia se añaden a `_redirects` al crear cada investigación.

## Matriz interactiva (`data-pub-matriz`)

Componente para comparar un indicador entre entidades. Lo estrena «¿Qué preocupa a México?».

- **Estructura:** es una tabla real, indexable y legible sin JavaScript. Las filas van en un orden fijo y las columnas son Nacional (fija, sin escala de color, con borde tinta) y las 32 entidades, en orden alfabético al inicio.
- **Datos por celda:** cada celda lleva el valor sin redondear (`data-v`), un decimal visible, el IC 95 % (`data-ic`), el CV (`data-cv`) y la precisión (`data-p`).
- **Interacción** (`publicaciones.js`, sección 7):
  - **Ordenar:** con el selector o con el nombre de la fila, las entidades van de mayor a menor por el valor sin redondear, con empate alfabético.
  - **Destacar:** marca una entidad con contorno coral, sin cambiar el orden.
  - **Restablecer** y **Compartir enlace:** el estado queda en la URL (`?orden=<tema>&entidad=<slug>`).
  - **Detalle:** el IC y la precisión se consultan con ratón, toque o teclado (flechas, Inicio y Fin). El detalle enlaza a `/encuestas-electorales#<entidad>`.
  - **Medición:** eventos `matrix_sort`, `matrix_highlight`, `matrix_reset` y `matrix_share`.
- **Escala uniforme** de seis tramos: 0–<10, 10–<20, 20–<30, 30–<45, 45–<60 y 60–100, en `#E4EDF1 #C4D7E4 #93ADC5 #5578AA #3458A4 #17212B`. Lleva texto tinta en los tres tramos claros y blanco en los oscuros, todos con contraste ≥ 4.5:1. La precisión moderada se marca con «†».
- **Encabezado y columnas fijas:** la fila de encabezado y las dos primeras columnas quedan fijas dentro del área desplazable, cuyo alto cabe en la pantalla. En escritorio ancho, la matriz se extiende a la derecha de la columna de lectura (`--mx-extra`). En móvil ocupa el ancho completo, y desde 320 px quedan visibles al menos dos columnas de entidades junto a las fijas.
- **Prueba en navegador:** `python3 tests/matriz_navegador.py`, después de `--vista-previa`. Cubre 320, 375, 768, 1440 y 1920 px, los 13 ordenamientos, el destacado, la URL, el teclado, la precisión, las descargas y el desbordamiento.

## Investigación 002 · «¿Qué preocupa a México?»

- **Fuente:** paquete de investigación del 13 dic 2026, con `explorador.json`, la base validada (528 filas) y la matriz redondeada, en `tools/publicaciones/que-preocupa-a-mexico/`. Los scripts de procesamiento están en `procesamiento/` y requieren los microdatos `TPer_Vic1.csv`, que no se publican.
- **Cotejo en cada compilación:** `figuras.py` verifica 429 celdas contra la base validada y la matriz redondeada, el orden nacional de las filas, la única precisión moderada (Sonora · Desastres naturales) y cada cifra del texto editorial. No recalcula nada.
- **Cotejo y aprobación:** las 13 cifras nacionales coinciden con la presentación del INEGI (p. 33). El resto de las estimaciones por entidad, los IC y los CV se publican como cálculo propio de Sin Sesgo, con aprobación expresa del 13 dic 2026, y la advertencia metodológica lo dice («no cifras oficiales del INEGI»).
- **Estado:** `publicada` el 13 de diciembre de 2026 (`fecha_publicacion` y `fecha_actualizacion` = 2026-12-13); indexable, en el sitemap, en la biblioteca, en el inicio y en «Sigue explorando» de la 001 (y viceversa).

## Encabezado compartido de las investigaciones (estándar permanente)

> **Estándar definitivo (aprobado el 13 dic 2026 y en producción):** encabezado compacto común, con resumen gráfico de datos reales y de 2 a 4 indicadores (secciones siguientes), y portada 1200 × 630 con color por investigación dentro de la paleta institucional («Color de portada por investigación»). Las dos investigaciones publicadas usan este estándar. Cualquier investigación nueva lo sigue sin excepciones; un cambio al estándar se aplica a todas a la vez.

Todas las investigaciones de «México, en datos» usan el mismo componente de encabezado (`tools/plantillas/publicacion.html` → `.pub-hero`, estilos en `assets/css/publicaciones.css`). Se aplica también a la Investigación 001.

- **Estructura:** migas; columna izquierda `.pub-hero-t` (serie y categoría, titular, entradilla y metadatos); columna derecha `.pub-hero-d` con el resumen gráfico (`HERO`, con su pie `hero_pie`) y los indicadores (`cifras`). En escritorio la proporción es 2 : 1.
- **Altura común y compacta en escritorio (≥ 901 px):** `--pub-hero-h = clamp(472px, 255px + 16.5vw, 510px)` como altura mínima, pensada para titulares de hasta dos líneas. Es alrededor de un 25 % menos que la versión anterior. En una misma resolución todas las investigaciones miden lo mismo: 472 px de 1024 a 1316 px de ancho, 493 px en 1440 px y 510 px desde 1546 px. Si el contenido de una investigación no cabe, se ajusta su distribución (o se acortan textos); no se sube la altura de una sola.
- **Titular:** Instrument Serif, `clamp(36px, 3.7vw, 56px)`, sin límite de caracteres por línea y con `text-wrap: balance`; debe caber en dos líneas en escritorio. Si un titular nuevo necesita tres, se acorta el titular, no se cambia el componente.
- **Posiciones fijas:** migas, serie y titular empiezan a la misma altura en todas las investigaciones; los metadatos (autor, fechas, lectura y descargables) quedan anclados al pie de la columna izquierda, a la misma altura.
- **Columna derecha:** centrada en vertical. Una gráfica ilustrativa en SVG lleva el pie al lado (52 % gráfica); una matriz lleva el pie debajo. Hasta tres indicadores van en una fila y cuatro, en 2 × 2. Los indicadores usan Instrument Serif con etiqueta en Manrope, como en la 001.
- **Se conservan:** fondo tinta, tipografías, márgenes laterales (`--pad`, ancho `--max`) y colores actuales.
- **Móvil y tableta (≤ 900 px):** una sola columna y altura natural; el encabezado crece lo necesario y no recorta contenido.
- **Verificación:** medir el alto de `.pub-hero`, el número de líneas del `h1` y la posición de `.pub-meta` en 1024 × 768, 1280 × 720, 1440 × 900 y 1920 × 1080 para todas las investigaciones; deben coincidir.

### Regla permanente: resumen gráfico con datos reales e indicadores

- Todas las publicaciones de «México, en datos» comparten el mismo sistema de encabezado: migas, serie y categoría, titular, entradilla y metadatos, con la misma estructura, altura, márgenes, espaciados y alineaciones descritos arriba.
- **Todo encabezado contiene un resumen gráfico basado en datos reales de la investigación** y **entre dos y cuatro indicadores relevantes**, con la atribución de la fuente (en el pie del gráfico o en una línea «Fuente: …» bajo los indicadores).
- El resumen gráfico es el recurso visual distintivo de cada investigación: sale de sus propios datos y dialoga con su visualización principal. No se usan adornos genéricos ni fondos decorativos sin datos.
- Los indicadores salen de los mismos datos validados de la investigación; no se redondean de otra forma ni se recalculan.
- Las pruebas (`tests/publicaciones.test.mjs`) verifican en cada investigación que haya resumen gráfico y de dos a cuatro indicadores.
- Encabezados actuales:
  - **001:** cartograma de las 17 entidades que eligen gubernatura (fuente: TEPJF e INE, en el pie) y cuatro indicadores: 6 jun, 500, 19,288 y 176,741.
  - **002:** la matriz en miniatura, en formato horizontal: 13 filas (preocupaciones, en el orden de la matriz interactiva) × 32 columnas (entidades, en orden alfabético). Cada celda es una estimación real: toma el tramo de color de la matriz interactiva y lo expresa como opacidad de azul claro `#C4D7E4` sobre tinta (9 % a 72 %). Generado por `matriz_encabezado()`, con estilos en `.pub-hero-mx`; no es un treemap. Lleva tres indicadores, 60.7% Inseguridad, 36.7% Salud y 33.8% Aumento de precios (`cifras_encabezado()`, que verifica las cifras), y la línea «Fuente: ENVIPE 2026, INEGI.».

## Color de portada por investigación

Cada investigación puede tener una portada 1200 × 630 de color propio, dentro de la paleta editorial institucional. La composición no cambia: serie y categoría, titular en Instrument Serif, logotipo institucional y la gráfica de `HERO_PORTADA`.

- Se declara en `registro.json → portada`: `{"fondo", "texto", "grafico"}`. Sin ese campo se usa la portada original de la serie (fondo tinta, texto marfil, acento azul).
- El logotipo sigue al texto: marfil sobre fondos oscuros y tinta sobre fondos claros.
- `HERO_PORTADA` debe dibujarse con los colores declarados (texto y gráfica). Solo cambia la portada; las visualizaciones del artículo conservan su paleta.
- La misma `portada.jpg` se usa en las tarjetas del listado, en la ficha destacada de la biblioteca, en «Sigue explorando», en `og:image`, `twitter:image` y en la imagen del JSON-LD.
- Contraste mínimo de 4.5 : 1 entre texto y fondo.

| Investigación | Fondo | Texto | Elementos gráficos |
|---|---|---|---|
| 001 · Elecciones México 2027 | Tinta `#17212B` | Marfil `#F3F0E9` | Azul claro `#C4D7E4` (portada original) |
| 002 · ¿Qué preocupa a México? | Coral editorial `#F26D6D` | Tinta `#17212B` | Marfil `#F3F0E9`; inseguridad, en tinta |
