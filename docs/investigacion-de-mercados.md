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

## Identidad visual (dirección aprobada: periodismo de datos)

La dirección inspirada en Latinometrics quedó aprobada el 14 dic 2026. Esta versión la consolida sin rediseñarla. **Los cambios aplican solo a esta página** (`body.mk` y `assets/css/mercados.css`).

- **Base:**
  - fondo marfil `#F3F0E9`;
  - titulares Instrument Serif en azul mineral;
  - lectura en Source Serif 4; interfaz y datos en Manrope;
  - bordes finos.
- **Paleta complementaria solo para gráficas:** petróleo `#377D86`, jade `#82AD9A`, ámbar `#E2AD73`, lavanda `#9989B5` y terracota `#BF7563`. El coral queda para «Cotiza» y el verde para WhatsApp.
- **Visualizaciones principales (5):** cada una lleva titular narrativo con punto final, subtítulo, anotación en caja de tinta cuando aporta, nota de fuente o «Ejemplo ilustrativo · Datos ficticios», y la firma «Sin Sesgo». Cada gráfica tiene una versión compacta para móvil (`svg.mk-m`) con la misma información y etiquetas legibles.
- **Héroe compacto, solo con datos reales (INEGI, ENG 2025):** gasto rural frente a urbano y distribución del gasto mensual de los hogares. El borde inferior de las gráficas queda a 643 px con 1280 × 720, a 654 px con 1366 × 768 y a 661 px con 1440 × 900.
- **Servicios:** galería de seis piezas con el desplegable «Qué resuelve». En móvil es una galería deslizable con aviso «Desliza…». Las seis piezas son ilustrativas.
- **Trayectoria y experiencia en una sola sección:** cifras institucionales (20+ años, 18k+ y 21k+ entrevistas, investigaciones publicadas) y la gráfica de proyectos publicados.
- **Modalidades y metodología en una sola sección:** árbol de decisión compacto, seis controles y dos gráficas reales (margen de error teórico con sus supuestos e intervalos de la ENVIPE 2026).
- **Entregables:** cinco piezas numeradas, ilustrativas. En móvil se omite la base de datos de ejemplo.
- **«¿Qué preocupa a México?»:** aparece una sola vez, en «México, en datos». Se retiró la sección «Un resultado real» y la matriz ENVIPE de la galería. Los intervalos ENVIPE de metodología se presentan como demostración de precisión.
- Preguntas frecuentes cerradas al inicio. Sin fotografías.
- **Longitud:** escritorio 7,408 px a 1440 (antes 9,269); móvil 9,013 px a 390 (antes 13,588).

### Datos reales y verificación

- **ENG 2025, INEGI.** Fuente oficial verificada: [comunicado de prensa 93/26, 30 sep 2026, p. 2](https://www.inegi.org.mx/contenidos/saladeprensa/boletines/2026/eng/ENG2025_CP.pdf#page=2). Cada gráfica la enlaza directamente.
  - **Referencia:** gasto corriente monetario **promedio mensual** por hogar, 19,310 pesos (cuadro 2), no el trimestral.
  - **Porcentajes publicados por el INEGI:** alimentos, bebidas y tabaco (34.9 %), transporte y comunicaciones (20.0 %), educación y esparcimiento (8.5 %) y cuidados personales (8.1 %).
  - **Calculados por Sin Sesgo con los pesos del cuadro 2:** vivienda y servicios (1,524 / 19,310 = 7.9 %) y los otros cuatro rubros (3,989 / 19,310 = 20.7 %). Los parciales suman 19,311 por redondeo, y la nota de la gráfica lo indica.
  - **Rural frente a urbano** (porcentajes del INEGI): alimentos, bebidas y tabaco 40.3 % y 33.9 %; educación y esparcimiento 5.8 % y 9.0 %; vivienda y servicios 5.2 % y 8.4 %. La anotación «6.4 puntos más» es la diferencia 40.3 − 33.9.
  - Las pruebas verifican todas las cifras y cálculos.
- **ENVIPE 2026, intervalos de confianza:** calculados por Sin Sesgo en `procesamiento/envipe2026_precision.py`. El método es la linealización de Taylor de la razón ponderada, con estratos (`CVE_ENT` × `EST_DIS`), UPM (`UPM_DIS`) y factor `FAC_ELE`, y varianza con reemplazo de UPM dentro de cada estrato.
  - IC al 95 % = p ± 1.96 × EE, truncado a 0–100; CV = EE / p.
  - Las pruebas comprueban esa relación en las 429 celdas de la base validada y que la estimación queda dentro de su intervalo. La gráfica enlaza la página oficial de la ENVIPE 2026 y su presentación de resultados (p. 33).
  - **Limitación:** sin los microdatos (`TPer_Vic1.csv`, que no se publican) no se puede recalcular el EE desde cero en el repositorio.
  - No son cifras oficiales del INEGI, y así se rotulan.
- **Margen de error teórico:** 1.96 × √(p(1 − p) / n), con p = 0.5 y 95 % de confianza. Supone muestreo aleatorio simple, población grande y respuesta completa. Un diseño complejo (estratos, conglomerados, ponderación) **modifica** la precisión: el margen efectivo puede ser mayor o menor que el teórico (efecto de diseño). No necesariamente aumenta. La nota de la gráfica lo dice.
- **Código reproducible de los intervalos ENVIPE:** se conserva en `tools/publicaciones/que-preocupa-a-mexico/procesamiento/envipe2026_precision.py` (junto con `envipe2026_procesar.py`). Requiere los microdatos `TPer_Vic1.csv` del INEGI, que no se incluyen en el repositorio. Las pruebas comprueban que el script siga presente con su diseño muestral.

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

**Estado al 14 dic 2026: pendientes de confirmación de Sin Sesgo.** Son hechos internos (capacidades, procesos, cifras propias) que no se pueden verificar desde el repositorio ni con fuentes públicas. Cada una necesita un sí, un no o una corrección antes de fusionar. Si alguna no se confirma, se retira o se reescribe el texto correspondiente.

| # | Afirmación en la página | Origen | Qué confirmar |
|---|---|---|---|
| 1 | 20+ años de investigación electoral y de opinión pública | Ya publicada en el inicio y en `/encuestas-electorales` | Que siga vigente y pueda presentarse como trayectoria institucional en una página de mercados |
| 2 | 18k+ entrevistas presenciales y 21k+ telefónicas automatizadas | Ya publicadas en `/encuestas-electorales` | Que las cifras estén actualizadas; se presentan como experiencia electoral y de opinión pública, no de mercados |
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
| 14 | Intervalos de confianza de la ENVIPE 2026 calculados por Sin Sesgo, usados como demostración de precisión y rotulados como no oficiales | Investigación 002 publicada | Que se acepte su uso comercial |
| 15 | Ficha metodológica ilustrativa («Ponderación: edad y sexo») | Nueva, ficticia | Que represente la práctica habitual |
| 16 | **5k+ personas en campo**: retirada de esta página | Publicada en `/encuestas-electorales` | Qué cuenta exactamente (personas distintas, encuestadores o jornadas) antes de volver a usarla |
| 17 | «Nacimos en la investigación electoral y de opinión pública» y «Veinte años midiendo a México» | Adaptado del sitio | Que el origen y la antigüedad sean exactos |
| 18 | «Nuestra encuesta de salida de 2021 reunió 7,200 cuestionarios» | Ya publicado | Ninguna, salvo confirmar que puede usarse como titular comercial |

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

**En los hogares rurales, alimentos, bebidas y tabaco pesan más en el gasto.**
_% del gasto corriente monetario de los hogares, por tipo de localidad, 2025_

_[Gráfica: Datos reales, INEGI ENG 2025: participación en el gasto corriente monetario de los hogares rurales y urbanos. Alimentos, bebidas y tabaco 40.3 %% y 33.9 %%; educación y esparcimiento 5.8 %% y 9.0 %%; vivienda y servicios 5.2 %% y 8.4 %%.]_

Datos reales · INEGI, ENG 2025, comunicado 93/26, p. 2. Porcentajes publicados por el INEGI. [Fuente oficial ↗](https://www.inegi.org.mx/contenidos/saladeprensa/boletines/2026/eng/ENG2025_CP.pdf#page=2)Sin Sesgo

**De cada 100 pesos de gasto corriente monetario de un hogar, 35 van a alimentos, bebidas y tabaco.**
_Distribución del gasto corriente monetario promedio mensual por hogar (19,310 pesos), por rubro, 2025_

_[Gráfica: Datos reales, INEGI ENG 2025: distribución del gasto corriente monetario promedio mensual de los hogares (19,310 pesos). Alimentos, bebidas y tabaco 34.9 %%, transporte y comunicaciones 20.0 %%, educación y esparcimiento 8.5 %%.]_

Datos reales · INEGI, ENG 2025, comunicado 93/26, p. 2. Vivienda y otros rubros: cálculo de Sin Sesgo con los pesos del cuadro 2. Por redondeo, pueden no sumar 100. [Fuente oficial ↗](https://www.inegi.org.mx/contenidos/saladeprensa/boletines/2026/eng/ENG2025_CP.pdf#page=2)Sin Sesgo

**Servicios** ·

## ¿Qué necesitas conocer?

Seis líneas de investigación de mercado. Cada pieza muestra un resultado tipo.

Desliza para ver los seis servicios →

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

_[Gráfica: Ejemplo ilustrativo: matriz de correlación entre atributos; la recomendación se asocia sobre todo con la calidad (0.71) y el servicio (0.64).]_

### Investigación cuantitativa y análisis estadístico

Datos, modelos e interpretación.
_Desplegable «Qué resuelve»:_

- **Decide:** Qué factores priorizar y si una diferencia entre grupos es real.

- **Mide:** Ponderación, regresión, conglomerados y pruebas de significancia.Ilustrativo · datos ficticios

¿Tu pregunta no está aquí? La diseñamos contigo.[Botón: Cotiza][Botón: WhatsApp]

**Trayectoria y experiencia institucional** ·

## Veinte años midiendo a México.

Nacimos en la investigación electoral y de opinión pública. El mismo método sostiene nuestros estudios de mercado.

- **20+:** años de investigación electoral y de opinión pública

- **18k+:** entrevistas presenciales en vivienda

- **21k+:** entrevistas telefónicas automatizadas

- **2:** investigaciones públicas en México, en datos

Cifras de proyectos electorales y de opinión pública, no de estudios de mercado. Detalle en encuestas electorales.

**Nuestra encuesta de salida de 2021 reunió 7,200 cuestionarios.**
_Entrevistas o cuestionarios por estudio publicado_

_[Gráfica: Proyectos de Sin Sesgo: encuesta de salida de 2021 en Zacatecas con 7,200 cuestionarios y tres encuestas municipales de 2024 con 600 entrevistas cada una.]_

Datos reales · Sin Sesgo. Salida: remuestreo bootstrap; municipales: muestreo polietápico estratificado.Sin Sesgo

**Modalidades, metodología y control de calidad** ·

## Cómo levantamos y medimos.

¿A quién necesitas escuchar?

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

Seis controles en cada estudio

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

**Duplicar la muestra no reduce el error a la mitad.**
_Margen de error teórico al 95 % de confianza, en puntos, según número de entrevistas_

_[Gráfica: Margen de error teórico al 95 % de confianza según el tamaño de muestra: ±4.9 puntos con 400 entrevistas, ±3.1 con 1,000 y ±2.2 con 2,000.]_

Cálculo teórico: 1.96 × √(p(1 − p) / n) con p = 0.5. Supone muestreo aleatorio simple, población grande y respuesta completa. Un diseño complejo (estratos, conglomerados, ponderación) modifica la precisión: el margen efectivo puede ser mayor o menor que el teórico (efecto de diseño).Sin Sesgo

**Cada estimación tiene un margen.**
_Preocupaciones nacionales con intervalo de confianza al 95 %, ENVIPE 2026_

_[Gráfica: Datos reales, ENVIPE 2026: estimaciones nacionales con su intervalo de confianza al 95 %; por ejemplo, inseguridad 60.7 % (de 60.2 a 61.2).]_

Datos reales · INEGI, ENVIPE 2026. Intervalos calculados por Sin Sesgo con el diseño muestral (estratos, UPM y factores de expansión; linealización de Taylor); no son cifras oficiales del INEGI. [ENVIPE 2026, INEGI ↗](https://www.inegi.org.mx/programas/envipe/2026/) [Resultados nacionales, p. 33 ↗](https://www.inegi.org.mx/contenidos/programas/envipe/2026/doc/envipe2026_presentacion_nacional.pdf#page=33)Sin Sesgo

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

