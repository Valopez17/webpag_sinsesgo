# Identidad editorial y visual de las investigaciones

Sistema editorial 2026, aprobado el 18 de diciembre de 2026. Complementa `docs/publicaciones.md`, que sigue siendo la norma de plantilla, retícula, encabezado y tipografía del sitio. Las gráficas se dibujan con `tools/vizkit.py`, las láminas para redes con `tools/render_imagenes.py` y el control de calidad visual corre en `ssi content preview` de Sin Sesgo SEO Intelligence.

El objetivo es que una gráfica de Sin Sesgo vista en redes se reconozca como nuestra antes de que alguien vea el logotipo.

## Dos líneas editoriales

| | «México, en datos» | «Conocimiento especializado» |
|---|---|---|
| Objetivo | Hallazgos originales que circulan solos: redes, menciones y enlaces | Autoridad técnica, búsquedas comerciales y captación de clientes |
| Protagonista | La gráfica; el texto acompaña | El razonamiento; la gráfica explica un concepto |
| Láminas para redes | Una por gráfica, obligatorias | Una por gráfica, recomendadas |
| Ejemplos | 005 «¿En qué gastan los hogares?», 006 «¿Quién hace compras por internet?» | 004 «Margen de error en encuestas» |

La línea se declara en `brief.yml → linea_editorial` del pipeline de contenido.

## La firma: qué hace reconocible una gráfica de Sin Sesgo

1. **La diana.** Los anillos de la «O» del logotipo rodean el hallazgo: un cuadro del cartograma, la punta de una barra, el remate de una columna, un punto de la curva o el cero de un intervalo. **Una sola diana por gráfica** (`vizkit.diana`). Si no hay un hallazgo puntual, no se pone.
2. **Titular de hallazgo** en Instrument Serif, ligero y alto, con la parte que es noticia en *itálica coral* («Casi *dos de cada cinco pesos* del hogar se van en comida»). En el código se escribe entre asteriscos: `figura_ed(..., '*dos de cada cinco pesos*')`. El titular enuncia el descubrimiento, nunca el tema.
3. **Cifras en Instrument Serif** dentro de la gráfica, grandes y escritas sobre el dato; la cifra del hallazgo, en itálica coral.
4. **Encabezado de lámina** con el glifo de la diana, «México, en datos», el tema y el número de la investigación en itálica («N.º 06»).
5. **Pie** con filete tinta, fuente, dirección del artículo, **sinsesgo.com en negrita** y el logotipo oficial (`assets/img/logo-ink.png`).
6. **Pie de cada gráfica en la página** (escritorio, móvil y vista ampliada): «Fuente: INEGI (2026a) · **sinsesgo.com**», con el dominio en negritas (800, 14 px), en tinta (blanco sobre fondo tinta) y enlazado a https://sinsesgo.com. Lo genera `pubkit.figura()`; los pies escritos a mano usan `pubkit.firma_pie()`. El SVG descargable lleva el mismo pie dentro de la imagen («Fuente: … · sinsesgo.com», enlazado) y la lámina PNG, sinsesgo.com en negrita junto al logotipo en ambos estilos. Requisito permanente: lo comprueban `tests/publicaciones.test.mjs` y la regla `pie_dominio` del control de calidad visual.

Influencia de Latinometrics que se conserva: el dato como protagonista, titulares de hallazgo, anotaciones sobre los datos, cartogramas, mapas de áreas y cuadrículas, cifras destacadas y composiciones según la historia. Lo que no se usa: su barra superior con la marca, su serif negra y pesada, su paleta, sus ilustraciones decorativas y la fila de tres cifras al pie como plantilla.

## Paleta

Base institucional: marfil `#F3F0E9` (fondo), tinta `#17212B` (texto), azul mineral `#3458A4` y coral `#F26D6D` / coral texto `#B83A3A` (hallazgo).

Secundarios (`vizkit.SECUNDARIOS`), para dar riqueza sin perder la identidad:

| Nombre | Color | Uso típico |
|---|---|---|
| Coral profundo | `#E8604C` | Marca de datos del hallazgo (barra, bloque) |
| Mineral | `#3458A4` | La historia principal o el grupo destacado |
| Ocre | `#E2A93B` (texto `#8A6413`) | Contraste cálido; franjas de incertidumbre adicional |
| Lavanda | `#9A80C9` | Categoría secundaria |
| Salvia | `#4F9A8A` | Categoría secundaria |
| Cielo | `#93BCE0` | Contexto: lo que no es la historia |

Escala divergente alrededor de una referencia (casi siempre el promedio nacional): cálidos `#C2412D #E8604C #F2A28B #F7D2C3` de un lado y fríos `#CAD7EC #93B0DC #4A6BAE #2C4C92` del otro. El lado cálido va donde está la historia (menos compras, más gasto en comida, más margen de error).

**Validación del 18 dic 2026**, con el validador de paletas sobre marfil y todos los pares:
- los seis secundarios se distinguen con protanopia, deuteranopia y tritanopia (ΔE ≥ 8.7) y con visión normal (ΔE ≥ 15.4);
- el texto sobre cada relleno lo elige `vizkit.sobre()` (tinta o marfil, el de mayor contraste) y cumple 4.5:1;
- ocre, salvia, cielo y los tonos claros miden menos de 3:1 contra el marfil, así que **toda marca lleva su cifra escrita** y cada figura tiene su tabla «Datos».

Rojo y verde nunca forman una escala.

## Componentes y cuándo usarlos

| Si la historia es… | Componente (`tools/vizkit.py`) |
|---|---|
| Cómo varía un indicador entre las 32 entidades | `cartograma`: cuadros de igual área en la retícula del sitio (`mx-entidades.json → sq`), abreviatura y cifra en cada cuadro (también en móvil), escala divergente con la referencia nacional en la leyenda, grupo indistinguible con borde punteado, notas en el golfo y en la fila sur |
| Cómo se reparte un total | `mapa_areas`: áreas proporcionales; la cifra crece con el bloque; los bloques sin espacio llevan su nombre en una línea al pie |
| Un ranking de categorías | `barras`: la historia en coral profundo o mineral, el contexto en cielo; en móvil la etiqueta va sobre la barra |
| Un gradiente por grupos ordenados | `columnas` (edad) o `cuadriculas` de 100 (estrato), con el salto entre extremos («2.9×») si es la noticia |
| La relación entre dos variables | SVG propio con `lienzo`, `T` y `diana` (p. ej., `engel` de la 005) |
| Una incertidumbre | SVG propio: curvas, franjas e intervalos (p. ej., `curva` y `ventaja` de la 004) |

Los componentes anteriores (`ranking`, `escalera`, `franja_svg` y los de `pubkit`) siguen disponibles para las publicaciones aprobadas antes de este sistema.

**Libertad compositiva.** No hay plantilla de cifras al pie: cada gráfica decide dónde van sus anotaciones (golfo, Pacífico, sobre la barra, junto al punto). Lo que no cambia es la firma.

## Textos: menos y en su lugar

- **Subtítulo** (una o dos líneas): unidad, universo, periodo y geografía.
- **Nota visible** (una frase, menos de 140 caracteres): lo imprescindible para leer la gráfica.
- **Metodología** en un desplegable bajo la gráfica (`figura_ed(..., metodo=...)`): fórmula, pruebas de diferencia, precisión, supuestos y advertencias de interpretación.
- **Rigor estadístico.** Se dicen siempre la fuente, la unidad, el periodo y la referencia. Las entidades que la muestra no distingue se marcan como tales. Una ventaja se juzga por el intervalo de la diferencia, no por si los intervalos de cada opción se traslapan. Una correlación entre entidades no describe a cada hogar. No se agregan afirmaciones causales ni de costo que los datos no sostienen.

## Lámina para redes (1080 × 1350)

`render_imagenes.py` la genera para cada gráfica que trae `social_ed(titulo, sub, numero, tema)` (estilo `editorial`) con la versión `redes` del dibujo. El generador se detiene si una lámina no cabe en 1080 × 1350.

Composición:
- encabezado con la diana;
- titular con el hallazgo en itálica coral;
- subtítulo breve;
- la gráfica a todo el ancho;
- pie con filete, fuente, dirección del artículo y **sinsesgo.com en negrita junto al logotipo** (requisito permanente: el generador se detiene si falta y registra cada lámina en `laminas.json`, que revisa el control de calidad).

## Web responsiva

- Cada gráfica tiene dos dibujos: `ancho` (952 de ancho) y `movil` (400 de ancho, con rótulos de al menos 14 unidades para conservar 12 px efectivos).
- En el móvil, el cartograma conserva abreviaturas y cifras y apila las notas bajo el mapa. Las barras ponen la etiqueta encima. Las cuadrículas pasan a 2 × 2.
- El resumen gráfico del encabezado es la versión móvil, en oscuro, del dibujo principal (`data-vk-hero`, a todo el ancho de su columna).

## Control de calidad visual

`ssi content preview` ejecuta `qc_visual` en 1440 × 900 y 390 × 844. Revisa:
- desbordes y traslapes de rótulos;
- texto de menos de 12 px;
- contraste de cada texto contra la figura que tiene debajo, no solo contra el fondo;
- paleta;
- **una diana por gráfica**;
- titular con el hallazgo marcado y notas breves (el detalle, en «Metodología»);
- alto de figura;
- láminas de 1080 × 1350, una por gráfica, con sinsesgo.com en negrita junto al logotipo (`laminas.json`), y portada de 1200 × 630.

Produce `qc-visual.md` y una hoja de contacto para la **revisión visual humana**, que es obligatoria antes de publicar.
