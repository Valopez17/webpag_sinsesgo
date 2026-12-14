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

## Identidad visual

- Misma identidad comercial que `/encuestas-electorales`: papel `#F8F9FA`, tinta, azul mineral, azul claro, coral solo en conversión (botón «Cotiza», franja de cierre y una línea de tendencia) y verde de WhatsApp.
- No usa el sistema editorial marfil de las publicaciones.
- Dirección «periodismo de datos» (referencia: Latinometrics): tarjetas de gráfica con título, subtítulo, etiquetas directas, una sola serie destacada en mineral y nota de fuente con la marca «Sin Sesgo».
- Las gráficas de servicios, héroe y entregables son **ilustrativas, con datos ficticios** y están rotuladas así.
- La gráfica de margen de error usa la fórmula real (1.96·√(0.25/n)).
- La gráfica de experiencia usa los proyectos ya publicados en `/encuestas-electorales`.
- **Componentes** (prefijo `mk-`, en `assets/css/mercados.css`, que solo carga esta página): `mk-chart`, `mk-hero-viz` (gráfica de cuadros), `mk-svc` (servicio con micrográfica), `mk-modes`, `mk-qa` (calidad), `mk-solc`, `mk-xpl` (experiencia), `mk-k`, `mk-pub`.
- **Componentes reutilizados** de `servicios.css`: `sv-hero`, `sv-stats`, `sv-modes`, `sv-photo`, `sv-steps`, `sv-mid`, `sv-deliver`, `doc`, `sv-cases` y `sv-cta`.

## Archivos

- `tools/plantillas/investigacion-de-mercados.html`: plantilla de la página.
- `tools/mercados.py`: contenido comercial (servicios, modalidades, calidad, entregables, soluciones, preguntas frecuentes) y gráficas SVG.
- `tools/build_paginas.py`: genera `investigacion-de-mercados.html` con la cabecera, el pie, la barra móvil y el modal de `index.html`. Las investigaciones de «México, en datos» se toman de `tools/publicaciones/registro.json` (solo las publicadas).
- `assets/css/mercados.css`: estilos `mk-`.
- `tests/mercados.test.mjs`: pruebas estáticas.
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
| 14 | Fotografía «Entrevista en vivienda» (encuestadora con uniforme de Sin Sesgo), rotulada «Fotografía ilustrativa» | Ya publicada | Que su uso en mercados sea adecuado |

La página no menciona clientes, casos de éxito de mercados, certificaciones, cobertura operativa, precios ni plazos. Las pruebas lo verifican.

## Verificación

```
python3 tools/build_publicaciones.py && python3 tools/build_paginas.py
node --test tests/*.mjs
AXE=/ruta/axe.min.js python3 tests/mercados_navegador.py
```

## Contenido comercial (texto de la página, generado del HTML)

Inicio›Servicios›Investigación de mercados

**Servicio · Investigación de mercados** ·

# Investigación de mercados en México

Estudios de mercado y encuestas a la medida para conocer a tus consumidores, medir la satisfacción de tus clientes y evaluar tu marca. Diseño muestral, levantamiento supervisado y análisis estadístico para decidir con datos.

[Botón: Cotiza][Botón: WhatsApp]

_[Visualización ilustrativa del héroe: segmentos de consumidores, gráfica de cuadros]_

**Trayectoria** ·

## Veinte años midiendo a México.

Sin Sesgo nació en la investigación electoral y de opinión pública: diseñar muestras, levantar entrevistas en vivienda y por teléfono y analizar resultados que deben resistir el escrutinio público. Ese mismo método es la base de nuestra investigación de mercado.

Cifras acumuladas de Sin Sesgo en México, en proyectos de investigación electoral y de opinión pública. Detalle en encuestas electorales.

- **20+** Años de investigación electoral y de opinión pública

- **18k+** Entrevistas presenciales en vivienda

- **21k+** Entrevistas telefónicas automatizadas

- **5k+** Personas en campo

**Servicios** ·

## Seis formas de investigar tu mercado.

Cada estudio parte de una decisión de negocio. Estas son nuestras líneas de investigación; muchas se combinan en un mismo proyecto.

_[Gráfica ilustrativa: Intención de compra según precio — % que compraría el producto a cada precio]_

01
### Estudios de mercado

Un estudio de mercado estima cuántas personas podrían comprar tu producto o servicio, a qué precio, en qué canales y frente a qué competidores.

**Decisiones que apoya**

- Si conviene entrar a una ciudad, región o categoría
- Qué producto, presentación o paquete lanzar
- En qué rango de precio competir

**Cómo lo medimos**

- Encuesta a la población objetivo, con muestra diseñada para el mercado que se evalúa
- Intención de compra y disposición a pagar
- Competencia, canales y motivos de compra

_[Gráfica ilustrativa: Frecuencia de compra por edad — Distribución de cada grupo, en %]_

02
### Perfil y comportamiento del consumidor

Construimos el perfil del consumidor: quién es, qué compra, con qué frecuencia, dónde y por qué. Describimos sus hábitos de consumo y lo que motiva cada decisión.

**Decisiones que apoya**

- A qué segmentos dirigirte primero
- Qué mensajes y canales usar con cada perfil
- Cómo adaptar la oferta a cada segmento

**Cómo lo medimos**

- Hábitos, frecuencia, gasto y canales de compra
- Cruces por edad, sexo, nivel socioeconómico y región
- Segmentación de consumidores con análisis estadístico

_[Gráfica ilustrativa: Satisfacción por atributo — % de clientes; sin respuestas neutrales]_

03
### Encuestas de satisfacción al cliente

Medimos la experiencia de tus clientes y encontramos qué la mejora o la deteriora: atención, tiempos, precio o producto.

**Decisiones que apoya**

- Qué procesos corregir primero
- Dónde invertir en servicio y atención
- Si la satisfacción mejora entre una medición y otra

**Cómo lo medimos**

- Escalas de satisfacción e índice de recomendación (NPS)
- Análisis de los factores que explican la satisfacción
- Mediciones periódicas comparables entre sí

_[Gráfica ilustrativa: Mapa de posicionamiento — Cómo percibe el consumidor a cada marca]_

04
### Estudios de posicionamiento de marca

Qué tan conocida es tu marca, cómo la perciben frente a la competencia y qué atributos la distinguen en la mente del consumidor.

**Decisiones que apoya**

- Cómo diferenciarte de cada competidor
- Qué atributos comunicar
- Si una campaña movió el conocimiento o la preferencia

**Cómo lo medimos**

- Conocimiento espontáneo (top of mind) y asistido
- Embudo de conocimiento, consideración y preferencia
- Mapa perceptual de marcas y atributos

_[Gráfica ilustrativa: Avance de campo frente a la cuota — Entrevistas completas acumuladas, % de la meta]_

05
### Levantamiento de encuestas

Hacemos el trabajo de campo de tu estudio: entrevistas en vivienda, en puntos de afluencia o por teléfono, con supervisión y control de cuotas.

**Decisiones que apoya**

- Alimentar con datos de campo un estudio que tu equipo ya diseñó
- Avanzar un proyecto sin formar un equipo de encuestadores
- Comparar regiones o segmentos con la misma calidad de campo

**Cómo lo medimos**

- Capacitación y supervisión de encuestadores
- Control de cuotas y registro de rechazos
- Base de datos validada y documentada

_[Gráfica ilustrativa: Qué explica la recomendación — Calificación del servicio frente a probabilidad de recomendar]_

06
### Investigación cuantitativa y análisis estadístico

Convertimos encuestas y bases de datos en conclusiones medibles: qué variables pesan, qué diferencias son reales y qué segmentos existen.

**Decisiones que apoya**

- Qué factores priorizar
- Si una diferencia entre grupos es real o es ruido
- Cómo segmentar a tus clientes

**Cómo lo medimos**

- Diseño muestral y ponderación
- Modelos de regresión y análisis de conglomerados
- Pruebas de significancia y márgenes de error

Las gráficas de esta sección son ilustrativas, con datos ficticios: muestran el tipo de resultado de cada estudio, no a un cliente real.

¿Tienes una decisión de negocio que necesita datos? Cotizamos según objetivo, población, cobertura y plazo. Cuéntanos qué necesitas investigar.
[Botón: Cotiza][Botón: WhatsApp]

Entrevista en vivienda · Fotografía ilustrativa

**Modalidades de investigación y levantamiento** ·

## Donde está tu consumidor.

Elegimos la modalidad de levantamiento de encuestas según a quién hay que entrevistar, el plazo y el tipo de pregunta.

### Presencial en vivienda

Entrevista cara a cara en el hogar, con selección aleatoria de manzanas y viviendas. Para estudios de población general y zonas con poca conectividad.
- Muestra probabilística
- Supervisión en campo
- Registro de rechazos

### En puntos de afluencia

Entrevistas en la salida de tiendas, plazas o puntos de servicio, para llegar a quien ya compra o usa una categoría.
- Cuotas por perfil
- Rotación de puntos y horarios
- Supervisión en campo

### Telefónica automatizada

Marcación automatizada con preguntas grabadas. La opción más rápida para mediciones breves y frecuentes.
- Números al azar
- Filtrado de contestadoras
- Cuestionarios breves

### En línea a tus clientes

Cuestionarios en línea para la base de clientes de tu organización; útil en encuestas de satisfacción y seguimiento.
- Envío a bases propias
- Seguimiento de la tasa de respuesta
- Mediciones comparables

- Definimos la decisión de negocio que el estudio debe resolver
- Diseñamos muestra y cuestionario
- Levantamos con supervisión y control de cuotas
- Analizamos y presentamos hallazgos accionables

**Metodología y control de calidad** ·

## Calidad que se puede revisar.

Cada estudio deja constancia de cómo se diseñó, cómo se levantó y cómo se procesó. Así puedes revisar el método, no solo los resultados.

- 
### Diseño muestral documentado

Probabilístico cuando se necesita inferir a una población; por cuotas cuando el objetivo es un perfil específico. Siempre explicamos cuál usamos y por qué.

- 
### Cuestionario revisado y probado

Cuidamos la redacción, el orden y las escalas para no inducir respuestas, y probamos el cuestionario antes de salir a campo.

- 
### Supervisión en campo

Encuestadores capacitados, supervisión directa y registro de rechazos y de no respuesta.

- 
### Verificación de entrevistas

Revisamos una parte de las entrevistas para confirmar que se hicieron conforme al protocolo.

- 
### Validación de la base

Pruebas de consistencia, rangos y duplicados antes del análisis.

- 
### Ponderación y precisión

Ajustamos la muestra a la población, por ejemplo por edad y sexo, y reportamos márgenes de error e intervalos de confianza.

_[Gráfica ilustrativa: Más muestra, menos error, pero cada vez menos — Margen de error teórico al 95 % de confianza, en puntos porcentuales]_

**Entregables** ·

## Qué recibes.

Resultados que se pueden explicar, defender y usar en la siguiente reunión de decisión.

### Incluido en cada estudio

- Diseño metodológico y muestral
- Cuestionario a la medida
- Levantamiento y supervisión
- Procesamiento y ponderación
- Informe ejecutivo con hallazgos
- Tabulados por segmento
- Ficha metodológica
- Base de datos anonimizada

### Según el alcance

- Presentación de resultados
- Tablero interactivo
- Segmentación de consumidores
- Modelos de factores de compra o satisfacción
- Comparación entre mediciones
- Seguimiento periódico

Informe ejecutivoSin Sesgo
Estudio de hábitos de consumo
Objetivos, metodología, hallazgos y recomendaciones

GráficasIlustrativo
Canal de compra principal

Supermercado41%
Tienda de conveniencia24%
En línea19%
Mercado o tianguis11%
Otro5%

SatisfacciónIlustrativo
¿Recomendarías la marca?

- 52%Promotores
- 31%Neutros
- 17%Detractores
+35índice de recomendación

TabuladosIlustrativo
| Satisfacción | 18–29 | 30–49 | 50+
| Satisfecho | 68% | 72% | 79%
| Neutral | 19% | 17% | 13%
| Insatisfecho | 13% | 11% | 8%

Ejemplos ilustrativos con datos ficticios; no corresponden a ningún estudio real.

**Soluciones** ·

## Para empresas, instituciones y agencias.

Trabajamos como agencia de investigación de mercados en México para empresas e instituciones, y como proveedor de campo y análisis para otras empresas de estudios de mercado.

### Empresas

Estudio completo, de la pregunta de negocio a la presentación de resultados ante tu equipo directivo.
- Lanzamientos y expansión a nuevos mercados
- Experiencia y satisfacción de clientes
- Marca, comunicación y competencia

### Instituciones

Gobiernos, universidades y organizaciones que necesitan encuestas a población o a usuarios de sus servicios, con documentación metodológica completa.
- Satisfacción de usuarios de servicios
- Diagnósticos de población
- Mediciones periódicas comparables

### Agencias y consultoras

Levantamiento, procesamiento o análisis como parte de tu proyecto, con la confidencialidad que exige tu cliente final.
- Solo campo o estudio completo
- Bases y tabulados listos para tu análisis
- Confidencialidad frente a tu cliente

**Experiencia institucional** ·

## Experiencia que se puede comprobar.

Proyectos de investigación electoral y de opinión pública de Sin Sesgo. Los mostramos como evidencia de nuestra capacidad de diseño, campo y análisis; no son estudios de mercado.

Proyectos destacadosEntrevistas o cuestionarios levantados por estudio

- 
Encuesta de salida · Gubernatura de Zacatecas2021 · cuestionarios en 120 casillas
7,200
- 
Encuesta municipal · Fresnillo, Zacatecas2024 · entrevistas en vivienda
600
- 
Encuesta municipal · Villanueva, Zacatecas2024 · entrevistas en vivienda
600
- 
Encuesta municipal · Zacatecas (capital)2024 · entrevistas telefónicas
600

Fuente: Sin Sesgo. Estudio de salida estimado con remuestreo bootstrap; encuestas municipales con muestreo polietápico estratificado.Sin Sesgo

Equipo de campo
5k+
personas en campo en proyectos de Sin Sesgo en México

Investigación pública
2
investigaciones en México, en datos, con datos oficiales y metodología abierta

**Preguntas frecuentes** ·

## Antes de contratar

[Botón: Cotiza]

### ¿Cuánto cuesta un estudio de mercado?
+

Depende del objetivo, de la población que hay que entrevistar, la cobertura, el tamaño de muestra, la modalidad y el plazo. Con esa información te enviamos una propuesta con alcance y costo detallados.

### ¿Cuánto tarda una investigación de mercados?
+

El plazo se define en cada propuesta según el tamaño de muestra, la modalidad y la cobertura. Si tienes una fecha límite, cuéntanos desde el principio para diseñar un estudio que la cumpla.

### ¿Qué tamaño de muestra necesito?
+

El que te dé la precisión suficiente para tu decisión. Si quieres comparar segmentos, regiones o marcas, la muestra debe crecer. Lo definimos contigo en el diseño.

### ¿Qué diferencia hay entre un estudio de mercado y una encuesta de satisfacción?
+

El estudio de mercado mira hacia fuera: demanda, consumidores y competencia. La encuesta de satisfacción mira hacia dentro: la experiencia de quienes ya son tus clientes. Muchas empresas combinan ambos.

### ¿Pueden encuestar a mis propios clientes?
+

Sí, siempre que tu organización pueda contactarlos conforme a su aviso de privacidad. Acordamos contigo el envío, el uso de los datos y la confidencialidad.

### ¿Trabajan con agencias de investigación?
+

Sí. Podemos hacer solo el levantamiento, el procesamiento y análisis o el estudio completo, con la confidencialidad que tu proyecto requiera.

### ¿Dónde pueden levantar encuestas?
+

La cobertura se define en cada propuesta según dónde está la población que necesitas entrevistar. Indícanos las ciudades, estados o regiones de tu interés y te confirmamos cómo cubrirlos.

### ¿Los resultados son confidenciales?
+

Sí. El estudio es tuyo: no publicamos resultados ni mencionamos a quien nos contrata sin autorización.

**México, en datos** ·

## Así trabajamos los datos.

Ver todas las publicaciones →

México, en datos · Economía y sociedad
### ¿Qué preocupa a México?

Inseguridad, salud y precios encabezan las preocupaciones del país, pero el orden cambia de un estado a otro: 13 temas en las 32 entidades.

México, en datos · Electoral
### Elecciones México 2027: qué se elige, dónde y con qué reglas

500 diputaciones federales, 17 gubernaturas y 19,288 cargos locales: el mapa de lo que se vota el 6 de junio.

## Cotiza tu investigación.

Cuéntanos qué decisión necesitas tomar, a quién quieres entender y para cuándo necesitas los resultados. Te respondemos con una propuesta a la medida.

[Botón: Cotiza][Botón: WhatsApp]

