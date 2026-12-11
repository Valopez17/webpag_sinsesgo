# Sin Sesgo | Inteligencia Digital — guía de instalación y mantenimiento

MVP gratuito que guarda cada día, en una hoja de Google Sheets, informes **agregados** de Google Analytics 4 y Search Console de sinsesgo.com. Usa solo Apps Script, Sheets y las APIs oficiales. No requiere facturación, tarjeta ni servicios de pago.

| Dato | Valor |
| --- | --- |
| Propiedad GA4 | `569364121` (ID de medición `G-SPRL9KR22Z`) |
| Search Console | `sinsesgo.com`; el script detecta si es propiedad de dominio o de prefijo de URL |
| Zona operativa | `America/Mexico_City` |
| Código | `tools/inteligencia-digital/src/` (este repositorio; no se publica en el sitio) |
| Esquema de tablas | [`ESQUEMA.md`](ESQUEMA.md) |

## Qué hace

1. **Historial:** carga los datos disponibles desde `FECHA_INICIO`, mes por mes. Search Console solo conserva unos 16 meses. Si se acerca al límite de 6 minutos por ejecución, guarda dónde iba y se reanuda sola al minuto siguiente.
2. **Actualización diaria** (alrededor de las 6:15, hora de Ciudad de México): vuelve a pedir los últimos 7 días de cada fuente y reemplaza esos días, así que incorpora datos tardíos sin duplicar filas.
3. **Usuarios únicos por mes:** se piden directamente a GA4 por mes; nunca se suman los usuarios diarios.
4. **Estados por día:** distingue datos finales, provisionales, pendientes (celdas vacías) y ceros reales.
5. **Errores:** reintenta ante errores temporales (429 y 5xx) con espera creciente, pagina GA4 cada 100,000 filas y Search Console cada 25,000, y registra la cuota restante de GA4. Cada paso queda en la pestaña `_registro`; si algo falla, envía un correo a `NOTIFICAR_A`.

Permisos que pide, todos de lectura salvo la hoja propia:

| Permiso | Para qué |
| --- | --- |
| `analytics.readonly` | Leer informes de GA4. No escribe ni envía nada a Analytics. |
| `webmasters.readonly` | Leer el rendimiento de Search Console |
| `spreadsheets.currentonly` | Escribir solo en la hoja a la que está vinculado el script |
| `script.external_request` | Llamar a las dos APIs |
| `script.scriptapp` | Crear el activador diario y la reanudación del historial |
| `script.send_mail` | Avisar por correo si una ejecución falla |

No hay contraseñas, llaves ni tokens en el código ni en GitHub. Apps Script guarda la autorización OAuth de la cuenta que instala el script.

## Requisitos

- Una cuenta de Google con acceso de **Lector** (o superior) a la propiedad GA4 569364121 y acceso de **usuario completo o propietario** a sinsesgo.com en Search Console.
- No hace falta tarjeta ni facturación. El proyecto de Google Cloud del paso 3 es gratuito y no se vincula a ninguna cuenta de facturación.

## Instalación paso a paso

### 1. Crear la hoja y el proyecto de Apps Script

1. En Google Drive, crea una hoja de cálculo nueva. El script le pondrá el nombre «Sin Sesgo | Inteligencia Digital».
2. En la hoja: **Extensiones › Apps Script**. Nombra el proyecto «Sin Sesgo Inteligencia Digital».
3. En el editor: **Configuración del proyecto** (engrane) › activa **Mostrar el archivo de manifiesto «appsscript.json» en el editor**.

### 2. Copiar el código

1. Abre `appsscript.json` en el editor y reemplaza todo su contenido por `src/appsscript.json`.
2. Borra el archivo `Código.gs` y crea seis archivos de secuencia de comandos con estos nombres, pegando en cada uno el contenido del archivo correspondiente de `src/`:
   - `Config`
   - `Api`
   - `Tablas`
   - `Extraccion`
   - `Procesos`
   - `Instalacion`
3. Guarda (Ctrl/Cmd + S).

Alternativa para quien use terminal: con [clasp](https://github.com/google/clasp), copia `.clasp.json.example` como `.clasp.json`, pon el ID del script (Configuración del proyecto › IDs) y ejecuta `clasp push` desde esta carpeta. `.clasp.json` y las credenciales de clasp no se suben a GitHub.

### 3. Vincular un proyecto de Google Cloud gratuito

Hace falta porque las APIs de Analytics Data y Search Console deben estar habilitadas en el proyecto de Cloud que usa el script. El proyecto predeterminado de Apps Script no permite habilitarlas a mano.

1. Entra a [console.cloud.google.com](https://console.cloud.google.com) con la misma cuenta y crea un proyecto llamado `sinsesgo-inteligencia`. **No vincules facturación.**
2. **APIs y servicios › Biblioteca**: habilita **Google Analytics Data API** y **Google Search Console API**.
3. **Google Auth Platform** (Pantalla de consentimiento de OAuth): crea la configuración con el nombre «Sin Sesgo Inteligencia Digital» y tu correo de soporte.
   - **Si la cuenta es de Google Workspace** (por ejemplo `@sinsesgo.com` en Workspace): elige el público **Interno**. No hace falta nada más.
   - **Si es una cuenta personal (@gmail.com):** elige **Externo** y, en *Público*, pulsa **Publicar app** para pasarla a *En producción*. Si se queda en *Prueba*, Google retira la autorización a los 7 días y la actualización diaria deja de funcionar. Al autorizar aparecerá «Google no verificó esta app»: es tu propia app; entra a *Configuración avanzada › Ir a Sin Sesgo Inteligencia Digital*. No hace falta enviarla a verificación para uso propio.
4. En **IAM y administración › Configuración**, copia el **Número de proyecto**.
5. En Apps Script: **Configuración del proyecto › Proyecto de Google Cloud › Cambiar proyecto**, pega el número y confirma.

### 4. Configurar

En **Configuración del proyecto › Propiedades del script**, agrega:

| Propiedad | Valor recomendado | Notas |
| --- | --- | --- |
| `NOTIFICAR_A` | `contacto@sinsesgo.com` | Correo para avisos de fallo |
| `FECHA_INICIO` | Fecha de lanzamiento del sitio, p. ej. `2025-01-01` | Límite inferior del historial |

Opcionales (tienen valor por defecto):

- `DIAS_REPROCESO` (7)
- `DIAS_PROVISIONAL_GA4` (2)
- `HORA_DIARIA` (6)
- `GA4_PROPIEDAD` (569364121)
- `GSC_SITIO`: lo detecta la instalación.

### 5. Instalar

1. En el editor, elige la función **`instalar`** y pulsa **Ejecutar**. Autoriza los permisos.
2. Al terminar:
   - la hoja se renombra;
   - se crean las 13 pestañas;
   - se detecta la propiedad de Search Console y se prueban ambos accesos;
   - se programa el activador diario.

   El resultado queda en `_registro`.
3. Recarga la hoja: aparece el menú **Inteligencia Digital**.

### 6. Cargar el historial

Menú **Inteligencia Digital › Cargar o continuar historial**. Puede tardar varias ejecuciones; se reanuda sola cada minuto. Termina cuando `_registro` muestra una fila `historial … completo`.

### 7. Revisar avisos de fallo

En Apps Script, **Activadores** › editar `actualizacionDiaria` › *Configuración de notificaciones de errores*: **Notificarme inmediatamente**. Es un aviso adicional al correo de `NOTIFICAR_A`.

### 8. Registrar las dimensiones personalizadas en GA4

Mientras no estén registradas, las columnas correspondientes dicen `(no registrada)`. En GA4 › Administrar › Definiciones personalizadas › Crear dimensión personalizada (ámbito: evento), registra:

- `cta_location`
- `form_id`
- `step`
- `link_url`
- `map_id`
- `interaction`
- `state_code`

GA4 solo llena estas dimensiones desde el día en que se registran; no recupera días anteriores.

Las tablas de conversiones y mapa también dependen de que el contenedor de GTM publique los eventos. El archivo para importarlo está en `docs/gtm/sinsesgo-eventos-comerciales.json`.

## Conectar Looker Studio

1. Looker Studio › Crear › Fuente de datos › **Google Sheets** › «Sin Sesgo | Inteligencia Digital» › una pestaña por fuente de datos, con «Usar la primera fila como encabezado».
2. Cambia `fecha` a tipo **Fecha (AAAAMMDD)** o **Fecha**, y `mes` a **Año y mes**.
3. Fórmulas recomendadas:
   - CTR: `SUM(clics) / SUM(impresiones)`
   - Posición media: `SUM(posicion_x_impresiones) / SUM(impresiones)`
   - Usuarios de un periodo: tomarlos de `ga4_usuarios_mensuales`; no sumar `usuarios_activos_dia`.
4. Para tendencias, filtra `estado` distinto de `pendiente` en los resúmenes. Puedes dejar visibles los `provisional` con otro color.
5. Las fechas de Search Console están en hora del Pacífico y las de GA4 en hora de Ciudad de México. Al compararlas día a día, puede haber desfase en las horas cercanas a la medianoche.

## Mantenimiento

| Tarea | Cómo |
| --- | --- |
| Actualizar el código | Copiar de nuevo los archivos cambiados de `src/` (o `clasp push`). Los datos no se tocan. |
| Forzar una actualización | Menú › Actualizar ahora |
| Recargar todo el historial | Ejecutar `reiniciarHistorial`. Reemplaza periodos; no duplica. |
| Cambiar hora, días de reproceso o correo | Editar las propiedades del script y ejecutar `instalar` otra vez |
| Pausar | Ejecutar `desinstalarActivadores` |
| Ver qué pasó | Pestaña `_registro` y **Ejecuciones** en Apps Script |

Límites que conviene conocer:

- **Apps Script, cuentas personales:** 6 minutos por ejecución, 90 minutos al día de activadores y 20,000 llamadas de red al día. Este MVP usa unos segundos y unas 15 llamadas al día.
- **GA4, propiedades estándar:** 200,000 tokens al día y 40,000 por hora. Cada informe consume pocos tokens; la cuota restante se anota en `_registro`.
- **Search Console:** máximo 25,000 filas por petición (el script pagina) y 50,000 filas por día y tipo de búsqueda. Las consultas anonimizadas nunca aparecen en el detalle.
- **Google Sheets:** 10 millones de celdas por archivo. A este tamaño de sitio tomará años llegar al límite. Si ocurre, se archiva un año en otra hoja.

Errores frecuentes:

| Mensaje en `_registro` | Causa y solución |
| --- | --- |
| `HTTP 403 … has not been used in project … or it is disabled` | Falta habilitar la API en el proyecto de Cloud (paso 3.2) |
| `HTTP 403 … sufficient permissions` | La cuenta no tiene acceso a GA4 o a Search Console |
| `Esta cuenta no tiene acceso a sinsesgo.com en Search Console` | Dar acceso a la cuenta en Search Console › Configuración › Usuarios y permisos |
| `HTTP 429 … per day` | Cuota diaria de GA4 agotada; se recupera sola al día siguiente |
| `invalid_grant` o «Se requiere autorización» tras una semana | La pantalla de consentimiento quedó en *Prueba*: publicarla (paso 3.3) y volver a ejecutar `instalar` |
| `omitido` | Otra ejecución estaba en curso; el historial se reprograma solo |

## Privacidad

- Solo se leen informes agregados. GA4 no entrega datos personales por esta API, y el sitio no envía nombres, correos, teléfonos, contenido de formularios ni preferencias políticas a Analytics.
- El script no escribe nada en GA4 ni en Search Console.
- El CRM y cualquier dato personal de prospectos quedan fuera de este proyecto. Cloudflare D1 sigue siendo una opción futura, no implementada.

## Pruebas

`node --test tests/inteligencia.test.mjs` ejecuta el código real con servicios de Google simulados. Las pruebas comprueban:

- reproceso sin duplicados;
- estados final, provisional y pendiente, y ceros reales;
- usuarios mensuales tomados de GA4;
- paginación y reintentos;
- fallos parciales y notificación;
- dimensiones sin registrar;
- reanudación del historial;
- permisos del manifiesto.
