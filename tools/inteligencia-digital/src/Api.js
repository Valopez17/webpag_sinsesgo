/**
 * Llamadas a las APIs oficiales con el token OAuth del propio script (ScriptApp.getOAuthToken).
 * - Google Analytics Data API v1beta (runReport, metadata)
 * - Search Console API v3 (searchAnalytics.query, sites.list)
 * Reintentos con espera exponencial ante 429 y 5xx; sin reintento ante errores de permisos o cuota diaria agotada.
 */

var GA4_API = 'https://analyticsdata.googleapis.com/v1beta/properties/';
var GSC_API = 'https://www.googleapis.com/webmasters/v3/sites'; // sites.list = GET /sites
var GA4_LIMITE_FILAS = 100000;   // máximo por página de runReport
var GSC_LIMITE_FILAS = 25000;    // máximo por página de searchAnalytics.query
var MAX_INTENTOS = 5;

function llamarApi_(url, cuerpo, etiqueta) {
  var opciones = {
    method: cuerpo ? 'post' : 'get',
    contentType: 'application/json',
    headers: { Authorization: 'Bearer ' + ScriptApp.getOAuthToken() },
    muteHttpExceptions: true
  };
  if (cuerpo) opciones.payload = JSON.stringify(cuerpo);
  for (var intento = 1; intento <= MAX_INTENTOS; intento++) {
    var r = UrlFetchApp.fetch(url, opciones);
    var codigo = r.getResponseCode();
    var texto = r.getContentText();
    if (codigo >= 200 && codigo < 300) return JSON.parse(texto || '{}');
    var mensaje = resumirError_(texto);
    // Cuota diaria agotada: no tiene sentido reintentar hoy
    var cuotaDiaria = codigo === 429 && /per day|por día|tokensPerDay/i.test(mensaje);
    var reintentable = (codigo === 429 || codigo >= 500) && !cuotaDiaria;
    if (!reintentable || intento === MAX_INTENTOS) {
      throw new Error(etiqueta + ': HTTP ' + codigo + ' — ' + mensaje);
    }
    Utilities.sleep(Math.min(60000, 2000 * Math.pow(2, intento - 1)) + Math.floor(Math.random() * 1000));
  }
}

function resumirError_(texto) {
  try {
    var j = JSON.parse(texto);
    return (j.error && (j.error.message || j.error.status)) || texto.slice(0, 300);
  } catch (e) {
    return String(texto).slice(0, 300);
  }
}

/* ---------------------------------- GA4 ---------------------------------- */

/** Dimensiones disponibles en la propiedad, incluidas las personalizadas registradas (customEvent:...). */
function ga4DimensionesDisponibles_() {
  var cache = ga4DimensionesDisponibles_.cache;
  if (cache) return cache;
  var r = llamarApi_(GA4_API + cfg('GA4_PROPIEDAD') + '/metadata', null, 'GA4 metadata');
  var set = {};
  (r.dimensions || []).forEach(function (d) { set[d.apiName] = true; });
  ga4DimensionesDisponibles_.cache = set;
  return set;
}

/**
 * Ejecuta un informe paginado. Devuelve filas como objetos {nombreApi: valor},
 * la zona horaria de la propiedad, metadatos y el estado de la cuota.
 */
function ga4Informe_(cuerpo) {
  var url = GA4_API + cfg('GA4_PROPIEDAD') + ':runReport';
  var filas = [], offset = 0, total = 0, meta = {}, cuota = null;
  do {
    var b = JSON.parse(JSON.stringify(cuerpo));
    b.limit = String(GA4_LIMITE_FILAS);
    b.offset = String(offset);
    b.returnPropertyQuota = true;
    var r = llamarApi_(url, b, 'GA4 runReport');
    meta = r.metadata || meta;
    cuota = r.propertyQuota || cuota;
    total = r.rowCount || 0;
    var dims = (r.dimensionHeaders || []).map(function (h) { return h.name; });
    var mets = (r.metricHeaders || []).map(function (h) { return h.name; });
    (r.rows || []).forEach(function (row) {
      var o = {};
      dims.forEach(function (n, i) { o[n] = row.dimensionValues[i].value; });
      mets.forEach(function (n, i) { o[n] = Number(row.metricValues[i].value); });
      filas.push(o);
    });
    offset += GA4_LIMITE_FILAS;
  } while (offset < total);
  if (meta.timeZone && meta.timeZone !== cfg('GA4_ZONA')) guardarCfg('GA4_ZONA', meta.timeZone);
  return { filas: filas, zona: meta.timeZone || cfg('GA4_ZONA'), meta: meta, cuota: cuota };
}

function ga4CuotaTexto_(cuota) {
  if (!cuota || !cuota.tokensPerDay) return '';
  return 'tokens día: ' + cuota.tokensPerDay.remaining + ' · hora: ' + (cuota.tokensPerHour ? cuota.tokensPerHour.remaining : '?');
}

/* ----------------------------- Search Console ----------------------------- */

function gscSitios_() {
  var r = llamarApi_(GSC_API, null, 'Search Console sites.list');
  return (r.siteEntry || []).filter(function (s) { return s.permissionLevel !== 'siteUnverifiedUser'; }).map(function (s) { return s.siteUrl; });
}

/** Consulta paginada de rendimiento web. dataState 'final' (por defecto) excluye datos aún no consolidados. */
function gscConsulta_(desde, hasta, dimensiones, dataState) {
  var sitio = cfg('GSC_SITIO');
  if (!sitio) throw new Error('Falta GSC_SITIO: ejecuta instalar() o defínelo en Propiedades del script.');
  var url = GSC_API + '/' + encodeURIComponent(sitio) + '/searchAnalytics/query';
  var filas = [], inicio = 0, pagina;
  do {
    var r = llamarApi_(url, {
      startDate: desde, endDate: hasta, dimensions: dimensiones, type: 'web',
      dataState: dataState || 'final', rowLimit: GSC_LIMITE_FILAS, startRow: inicio
    }, 'Search Console query');
    pagina = r.rows || [];
    pagina.forEach(function (row) {
      var o = { clicks: row.clicks, impressions: row.impressions, ctr: row.ctr, position: row.position };
      dimensiones.forEach(function (d, i) { o[d] = row.keys[i]; });
      filas.push(o);
    });
    inicio += GSC_LIMITE_FILAS;
  } while (pagina.length === GSC_LIMITE_FILAS);
  return filas;
}
