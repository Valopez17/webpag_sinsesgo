# Página comercial · Investigación de mercados (`/investigacion-de-mercados`)

Rama `feat/investigacion-de-mercados`. Estado: **propuesta en revisión; no publicada** (sin merge ni despliegue sin autorización).

## Objetivo y posicionamiento

- Generar solicitudes de cotización de empresas, instituciones y agencias, y posicionar en búsqueda orgánica en México.
- **Title:** Investigación de mercados en México | Sin Sesgo
- **Description (143 caracteres):** Estudios de mercado, perfil del consumidor, encuestas de satisfacción y análisis estadístico. Investigación a medida para empresas en México.
- **H1:** Investigación de mercados en México
- **Palabras clave principales:** investigación de mercados, investigación de mercado, estudios de mercado.
- **Complementarias:** agencia de investigación de mercados en México, empresas de estudios de mercado, perfil del consumidor, comportamiento del consumidor, hábitos de consumo, encuestas de satisfacción al cliente, investigación cuantitativa, levantamiento de encuestas.
- Las pruebas verifican que todas aparezcan en el texto y ponen un tope a las repeticiones, para evitar el relleno de palabras clave.

## Identidad visual (segunda dirección: periodismo de datos)

La página se construye desde el lenguaje visual del periodismo de datos, con Latinometrics como referencia (inicio, servicios, artículos y guía de gráficas). Esa referencia rige toda la composición, no solo las gráficas. **Los cambios aplican solo a esta página** (`body.mk` y `assets/css/mercados.css`): las demás páginas conservan su diseño.

- **Fondo:** marfil `#F3F0E9` (el de la identidad editorial) y banda `#EAE5DA` en los pies de pieza. Bordes finos en tinta o arena (`#B8B0A1`).
- **Tipografía:**
  - titulares en Instrument Serif, en azul mineral y a menor escala (H1 hasta 104 px; H2 de 32 a 50 px);
  - textos de lectura en Source Serif 4;
  - interfaz, datos y etiquetas en Manrope.
- **Paleta de visualización complementaria** (solo en gráficas): petróleo `#377D86`, jade `#82AD9A`, ámbar `#E2AD73`, lavanda `#9989B5` y terracota `#BF7563`, junto con mineral, celeste y tinta. El coral queda reservado para «Cotiza» y el verde para WhatsApp (ícono y estado activo).
- **Héroe:** composición centrada con H1, una línea de subtítulo, Cotiza y WhatsApp, y dos gráficas protagonistas ilustrativas (factores de compra y canal de compra).
- **Servicios:** galería de seis piezas gráficas, cada una con título, una línea y el desplegable accesible «Qué resuelve» (`<details>`) con «Decide» y «Mide». Cinco piezas son ilustrativas; la de análisis estadístico usa datos reales (matriz ENVIPE 2026 con los tramos de la matriz publicada).
- **Modalidades:** árbol de decisión que responde a «¿A quién necesitas escuchar?» y lleva a cada una de las cuatro modalidades.
- **Metodología:** proceso de seis controles y dos gráficas reales: margen de error teórico (fórmula) e intervalos de confianza de la ENVIPE 2026 (calculados por Sin Sesgo, no oficiales).
- **Entregables:** composición de cinco piezas numeradas (informe, gráficas, tabulados, ficha metodológica y base anonimizada), todas ilustrativas.
- **Ejemplo real:** principales preocupaciones nacionales de la ENVIPE 2026, con enlace a la investigación.
- **Sin fotografías.** Se retiró la de la encuestadora con chaleco de Sin Sesgo y no se sustituyó.
- **Rotulado de datos:**
  - todo dato ficticio lleva «Ilustrativo · datos ficticios»;
  - todo dato real cita su fuente;
  - cada gráfica tiene `role="img"` y una descripción con sus cifras clave.
- La página no carga `servicios.css`: los componentes `mk-` son propios.

## Archivos

- `tools/plantillas/investigacion-de-mercados.html`: plantilla de la página.
- `tools/mercados.py`: contenido comercial (servicios, modalidades, calidad, entregables, soluciones, preguntas frecuentes) y gráficas SVG.
- `tools/build_paginas.py`: genera `investigacion-de-mercados.html` con la cabecera, el pie, la barra móvil y el modal de `index.html`. Las investigaciones de «México, en datos» se toman de `tools/publicaciones/registro.json` (solo las publicadas).
- `assets/css/mercados.css`: estilos `mk-`.
- `tests/mercados.test.mjs`: pruebas estáticas (estructura, SEO, datos reales sin modificar, dirección visual aislada en esta página).
- `tests/mercados_navegador.py`: prueba funcional en navegador (con `AXE=<ruta a axe.min.js>` añade la revisión de accesibilidad).

## Conversión y analítica

- **Botones:** «Cotiza» abre el modal existente con `data-servicio="Investigación de mercados"`. El modal preselecciona esa opción, y su paso 2 pregunta «¿Qué cobertura necesitas?» con las opciones Nacional, Varias entidades o regional, Estatal, Ciudad o municipio, o Aún no lo sé.
- **Formulario en todo el sitio:** «Investigación de mercados» es ahora una opción en el modal y en el formulario de contacto del inicio. El Worker (`src/worker.js`) acepta el nuevo interés y las nuevas coberturas.
- **WhatsApp:** mismo número, con mensaje «quiero cotizar una investigación de mercados» y código de origen `[IM-HERO]`, `[IM-MEDIO]`, `[IM-CIERRE]`. Las piezas compartidas usan `[IM-CABECERA]`, `[IM-MOVIL]` y `[IM-PIE]`.
- **Eventos sin cambios ni duplicados:** `quote_start`, `quote_step`, `generate_lead`, `whatsapp_click`, `email_click` y `service_link_click` (enlaces a publicaciones). El `cta_location` usa el prefijo `im-`. Los eventos no envían el servicio elegido ni datos del formulario.
- Consentimiento y GTM idénticos al resto del sitio.

## SEO técnico

- URL canónica, Open Graph y Twitter. La imagen social es `og-sin-sesgo.jpg`, la misma que usan las demás páginas.
- JSON-LD: `Service` con `hasOfferCatalog` (las seis líneas, cada una con su ancla) y `BreadcrumbList`. Sin precios, reseñas ni calificaciones.
- En el sitemap, con `lastmod` 2026-12-14. Al publicar, se actualiza la fecha.
- Enlaces internos: el enlace del héroe del inicio queda activado («Investigación de mercados»), hay un enlace en el pie de todas las páginas y la página enlaza a `/encuestas-electorales`, `/publicaciones` y cada investigación publicada.
- El menú principal no se modificó. Añadir el servicio al menú queda como decisión aparte.

## Afirmaciones que requieren validación antes de publicar

| # | Afirmación en la página | Origen | Qué confirmar |
|---|---|---|---|
| 1 | 20+ años de investigación electoral y de opinión pública | Ya publicada en el inicio y en `/encuestas-electorales` | Que siga vigente y pueda presentarse como trayectoria institucional en una página de mercados |
| 2 | 18k+ entrevistas presenciales, 21k+ telefónicas automatizadas y 5k+ personas en campo | Ya publicadas en `/encuestas-electorales` | Que las cifras estén actualizadas; se presentan explícitamente como experiencia electoral y de opinión pública, no de mercados |
| 3 | Proyectos: encuesta de salida 2021 en Zacatecas (7,200 cuestionarios, 120 casillas) y tres encuestas municipales 2024 (600 entrevistas cada una) | Ya publicados en `/encuestas-electorales` | Que se puedan citar también en esta página |
| 4 | Modalidad «En puntos de afluencia» (tiendas, plazas, puntos de servicio; cuotas y rotación de puntos) | Nueva | Que Sin Sesgo ofrezca y opere esta modalidad |
| 5 | Modalidad «En línea a tus clientes» (envío a bases propias, seguimiento de la tasa de respuesta) | Nueva | Capacidad y plataforma para encuestas en línea |
| 6 | «Probamos el cuestionario antes de salir a campo» | Nueva | Que la prueba piloto sea práctica habitual |
| 7 | «Revisamos una parte de las entrevistas» (verificación) y «pruebas de consistencia, rangos y duplicados» | Nueva | Que sean procesos reales del control de calidad |
| 8 | Técnicas: disposición a pagar, NPS, top of mind, embudo de marca, mapa perceptual, regresión, análisis de conglomerados, pruebas de significancia | Nueva | Que el equipo las aplique y pueda entregarlas |
| 9 | Cruces por nivel socioeconómico | Nueva | Qué criterio de nivel socioeconómico se usaría (por ejemplo, la regla AMAI); la página no menciona ninguno |
| 10 | Entregables «Tablero interactivo» y «Modelos de factores de compra o satisfacción» (según el alcance) | Nueva | Que se ofrezcan |
| 11 | Atención a instituciones (gobiernos, universidades, organizaciones) y a agencias como proveedor de campo y análisis, con confidencialidad frente al cliente final | Nueva | Que sea una línea comercial deseada |
| 12 | Respuesta sobre encuestar a bases de clientes («siempre que tu organización pueda contactarlos conforme a su aviso de privacidad») | Nueva | Revisión legal de la redacción en materia de protección de datos |
| 13 | Ficha metodológica, base de datos anonimizada y tabulados en cada estudio | Adaptada de `/encuestas-electorales` | Que apliquen igual a estudios de mercado |
| 14 | Uso de datos de la ENVIPE 2026 (INEGI) procesados por Sin Sesgo como ejemplo comercial, con intervalos de confianza propios rotulados como no oficiales | Investigación 002 publicada | Que se acepte usarla como demostración comercial |
| 15 | Ficha metodológica ilustrativa («Ponderación: edad y sexo») | Nueva, ficticia | Que represente la práctica habitual |

La página no menciona clientes, casos de éxito de mercados, certificaciones, cobertura operativa, precios ni plazos. Las pruebas lo verifican.

## Verificación

```
python3 tools/build_publicaciones.py && python3 tools/build_paginas.py
node --test tests/*.mjs
AXE=/ruta/axe.min.js python3 tests/mercados_navegador.py
```

## Contenido comercial (texto de la página, generado del HTML)

Inicio›Servicios›Investigación de mercados

**Investigación · Estrategia · Datos** ·

# Investigación de mercados en México

Entiende a tu consumidor. Decide con evidencia.

[Botón: Cotiza][Botón: WhatsApp]

¿Qué determina una compra?
_[Gráfica: Gráfica ilustrativa: factores que determinan una compra. Precio 76 %, calidad 65 %, marca 49 %, servicio 31 % y ubicación 21 %.]_

Ilustrativo · datos ficticios · % que menciona cada factor

Un consumidor, distintos hábitos.
_[Gráfica: Gráfica ilustrativa: canal de compra principal. Supermercado 40 %, tienda de conveniencia 25 %, en línea 20 % y tianguis 15 %.]_

Ilustrativo · datos ficticios · canal de compra principal

**Trayectoria** ·

## Veinte años midiendo a México.

Nacimos en la investigación electoral y de opinión pública. El mismo método sostiene nuestros estudios de mercado.

- **20+:** años de investigación electoral y de opinión pública

- **18k+:** entrevistas presenciales en vivienda

- **21k+:** entrevistas telefónicas automatizadas

- **5k+:** personas en campo

Cifras acumuladas de Sin Sesgo en proyectos electorales y de opinión pública, no de mercados. Detalle en encuestas electorales.

**Servicios** ·

## ¿Qué necesitas conocer?

Seis líneas de investigación de mercado. Cada pieza muestra un resultado tipo.

_[Gráfica: Ejemplo ilustrativo: intención de compra por región, de 62 % en el Centro a 38 % en el Sur-sureste.]_

### Estudios de mercado

Demanda, precio y oportunidades.
_Desplegable «Qué resuelve»:_

- **Decide:** Si entrar a una región o categoría, qué producto lanzar y a qué precio.

- **Mide:** Intención de compra, disposición a pagar, competencia y canales.Ilustrativo · datos ficticios

_[Gráfica: Ejemplo ilustrativo: frecuencia de compra por grupo de edad; la compra semanal baja de 38 % entre jóvenes a 22 % entre mayores de 45.]_

### Perfil y comportamiento del consumidor

Hábitos de consumo y preferencias.
_Desplegable «Qué resuelve»:_

- **Decide:** A qué segmentos dirigirte y con qué mensajes y canales.

- **Mide:** Perfil del consumidor por edad, sexo, nivel socioeconómico y región; segmentación.Ilustrativo · datos ficticios

_[Gráfica: Ejemplo ilustrativo: la satisfacción sube de 64 % a 83 % y la recomendación de 41 % a 64 % en ocho trimestres.]_

### Encuestas de satisfacción al cliente

Experiencia y lealtad.
_Desplegable «Qué resuelve»:_

- **Decide:** Qué procesos corregir primero y si la experiencia mejora entre mediciones.

- **Mide:** Escalas de satisfacción, índice de recomendación (NPS) y factores que la explican.Ilustrativo · datos ficticios

_[Gráfica: Ejemplo ilustrativo: mapa perceptual en el que «Tu marca» combina calidad alta y precio accesible frente a cuatro competidores.]_

### Estudios de posicionamiento de marca

Percepción y competencia.
_Desplegable «Qué resuelve»:_

- **Decide:** Cómo diferenciarte y qué atributos comunicar.

- **Mide:** Conocimiento espontáneo y asistido, embudo de marca y mapa perceptual.Ilustrativo · datos ficticios

_[Gráfica: Ejemplo ilustrativo: avance de levantamiento por cuota de edad; 84 de 100 entrevistas completas y 16 pendientes.]_

### Levantamiento de encuestas

Trabajo de campo con control de cuotas.
_Desplegable «Qué resuelve»:_

- **Decide:** Alimentar con datos de campo un estudio que tu equipo ya diseñó.

- **Mide:** Encuestadores capacitados, supervisión, cuotas y base validada.Ilustrativo · datos ficticios

_[Gráfica: Ejemplo real, ENVIPE 2026: porcentaje de la población adulta que menciona seis preocupaciones en ocho entidades.]_

### Investigación cuantitativa y análisis estadístico

Datos, modelos e interpretación.
_Desplegable «Qué resuelve»:_

- **Decide:** Qué factores priorizar y si una diferencia entre grupos es real.

- **Mide:** Ponderación, regresión, conglomerados y pruebas de significancia.Datos reales · ENVIPE 2026, INEGI

¿Tu pregunta no está aquí? La diseñamos contigo.[Botón: Cotiza][Botón: WhatsApp]

**Un resultado real** ·

## ¿Qué preocupa a México?

Así entregamos un hallazgo: dato, contexto y fuente. Esta es una de nuestras investigaciones públicas.
Ver la investigación completa ↗

Principales preocupaciones de la población adulta, 2026
_[Gráfica: Datos reales, ENVIPE 2026: principales preocupaciones de la población adulta en México. Inseguridad 60.7 %, salud 36.7 % y aumento de precios 33.8 %.]_

Uno de cada tres adultos menciona el aumento de precios entre sus preocupaciones (33.8%).
Fuente: INEGI, ENVIPE 2026. Procesamiento de Sin Sesgo.

**Modalidades de investigación y levantamiento** ·

## ¿A quién necesitas escuchar?

- 
Población general

### Presencial en vivienda

Muestra probabilística de manzanas y viviendas

- 
Quien ya compra la categoría

### En puntos de afluencia

Tiendas, plazas y puntos de servicio, por cuotas

- 
Respuestas rápidas y breves

### Telefónica automatizada

Números al azar y preguntas grabadas

- 
Tus propios clientes

### En línea

Envío a las bases de tu organización

**Metodología y control de calidad** ·

## Calidad que se puede revisar.

- 
### Diseño muestral

Probabilístico o por cuotas, según el objetivo

- 
### Cuestionario probado

Sin preguntas que induzcan respuestas

- 
### Campo supervisado

Registro de rechazos y no respuesta

- 
### Verificación

Revisión de una parte de las entrevistas

- 
### Validación de la base

Consistencia, rangos y duplicados

- 
### Ponderación y precisión

Márgenes de error e intervalos

Más muestra, menos error
_[Gráfica: Margen de error teórico al 95 % de confianza según el tamaño de muestra: ±4.9 puntos con 400 entrevistas, ±3.1 con 1,000 y ±2.2 con 2,000.]_

Margen de error teórico al 95 %, en puntos: 1.96 × √(0.25 / n). El efectivo depende del diseño.

Cada cifra, con su margen
_[Gráfica: Datos reales, ENVIPE 2026: estimaciones nacionales con su intervalo de confianza al 95 %; por ejemplo, inseguridad 60.7 % (de 60.2 a 61.2).]_

ENVIPE 2026, nacional. Intervalos al 95 % calculados por Sin Sesgo; no son cifras oficiales del INEGI.

**Entregables** ·

## Qué recibes.

1
Informe ejecutivo
Estudio de hábitos de consumo
Hallazgos y recomendaciones

2
Gráficas
Supermercado41%
Conveniencia24%
En línea19%
Tianguis11%

3
Tabulados por segmento
| | 18–29 | 30–49 | 50+
| Satisfecho | 68% | 72% | 79%
| Neutral | 19% | 17% | 13%
| Insatisfecho | 13% | 11% | 8%

4
Ficha metodológica

- **Muestra:** 1,000

- **Margen:** ±3.1

- **Confianza:** 95%

- **Ponderación:** Edad y sexo

5
Base de datos anonimizada
| id | edad | p1 | p2 | pond
| 0001 | 34 | 4 | 2 | 0.97
| 0002 | 52 | 5 | 1 | 1.12
| 0003 | 27 | 3 | 3 | 0.88
| 0004 | 61 | 4 | 2 | 1.05

Ejemplos ilustrativos con datos ficticios.

Según el alcance:Presentación de resultadosTablero interactivoSegmentaciónModelos de factoresComparación entre medicionesSeguimiento periódico

**Soluciones** ·

## Para empresas, instituciones y agencias.

Trabajamos como agencia de investigación de mercados en México y como aliado de campo y análisis de otras empresas de estudios de mercado.

### Empresas

Del problema de negocio a la presentación ante tu equipo directivo.
LanzamientosExperiencia de clienteMarca

### Instituciones

Encuestas a población y a usuarios de servicios, con documentación metodológica.
Satisfacción de usuariosDiagnósticos

### Agencias y consultoras

Campo, procesamiento o análisis para otras empresas de estudios de mercado, con confidencialidad.
Solo campoEstudio completo

**Experiencia institucional** ·

## Experiencia que se puede comprobar.

Proyectos electorales y de opinión pública de Sin Sesgo: evidencia de diseño, campo y análisis. No son estudios de mercado.

- **5k+:** personas en campo

- **2:** investigaciones públicas en México, en datos

Entrevistas o cuestionarios por estudio
_[Gráfica: Proyectos de Sin Sesgo: encuesta de salida de 2021 en Zacatecas con 7,200 cuestionarios y tres encuestas municipales de 2024 con 600 entrevistas cada una.]_

Fuente: Sin Sesgo. Encuesta de salida con remuestreo bootstrap; municipales con muestreo polietápico estratificado.

**Preguntas frecuentes** ·

## Antes de contratar.

### ¿Cuánto cuesta un estudio de mercado?

Depende del objetivo, la población que hay que entrevistar, la cobertura, el tamaño de muestra, la modalidad y el plazo. Con esa información te enviamos una propuesta con alcance y costo detallados.

### ¿Cuánto tarda una investigación de mercados?

El plazo se define en cada propuesta según el tamaño de muestra, la modalidad y la cobertura. Si tienes una fecha límite, cuéntanos desde el principio.

### ¿Qué tamaño de muestra necesito?

El que te dé la precisión suficiente para tu decisión. Si quieres comparar segmentos, regiones o marcas, la muestra debe crecer. Lo definimos contigo en el diseño.

### ¿Estudio de mercado o encuesta de satisfacción?

El estudio de mercado mira hacia fuera: demanda, consumidores y competencia. La encuesta de satisfacción mira hacia dentro: la experiencia de quienes ya son tus clientes.

### ¿Pueden encuestar a mis propios clientes?

Sí, siempre que tu organización pueda contactarlos conforme a su aviso de privacidad. Acordamos contigo el envío, el uso de los datos y la confidencialidad.

### ¿Trabajan con agencias de investigación?

Sí. Podemos hacer solo el levantamiento, el procesamiento y análisis o el estudio completo, con la confidencialidad que tu proyecto requiera.

### ¿Dónde pueden levantar encuestas?

La cobertura se define en cada propuesta según dónde está la población que necesitas entrevistar. Indícanos las ciudades, estados o regiones de tu interés.

### ¿Los resultados son confidenciales?

Sí. El estudio es tuyo: no publicamos resultados ni mencionamos a quien nos contrata sin autorización.

**México, en datos** ·

## Así trabajamos los datos.
Ver todas las publicaciones ↗

México, en datos · Economía y sociedad
### ¿Qué preocupa a México?

Inseguridad, salud y precios encabezan las preocupaciones del país, pero el orden cambia de un estado a otro: 13 temas en las 32 entidades.

México, en datos · Electoral
### Elecciones México 2027: qué se elige, dónde y con qué reglas

500 diputaciones federales, 17 gubernaturas y 19,288 cargos locales: el mapa de lo que se vota el 6 de junio.

## Cotiza tu investigación.

Cuéntanos qué decisión necesitas tomar, a quién quieres entender y para cuándo.

[Botón: Cotiza][Botón: WhatsApp]

