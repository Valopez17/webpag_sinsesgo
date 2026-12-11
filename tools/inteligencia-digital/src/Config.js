/**
 * Sin Sesgo | Inteligencia Digital — configuración y utilidades de fechas.
 *
 * Los valores editables se guardan en «Configuración del proyecto › Propiedades del script».
 * Aquí solo están los valores por defecto. Ningún secreto vive en este código: la autorización
 * es OAuth de la cuenta que instala el script, con permisos de solo lectura para GA4 y Search Console.
 */

var NOMBRE_HOJA_CALCULO = 'Sin Sesgo | Inteligencia Digital';

var CFG_DEFECTO = {
  GA4_PROPIEDAD: '569364121',      // ID numérico de la propiedad (no el G-SPRL9KR22Z)
  GA4_ZONA: 'America/Mexico_City', // se sustituye por la zona que devuelve la API en cada informe
  GSC_SITIO: '',                   // 'sc-domain:sinsesgo.com' o 'https://sinsesgo.com/'; instalar() lo detecta
  FECHA_INICIO: '2025-01-01',      // límite inferior del historial; Search Console solo guarda ~16 meses
  DIAS_REPROCESO: '7',             // días que se vuelven a pedir cada día para incorporar datos tardíos
  DIAS_PROVISIONAL_GA4: '2',       // GA4 puede seguir procesando los últimos días; se marcan «provisional»
  HORA_DIARIA: '6',                // hora local (America/Mexico_City) de la actualización diaria
  NOTIFICAR_A: ''                  // correo para avisos de fallo; vacío = solo registro y aviso de Apps Script
};

var ZONA_OPERATIVA = 'America/Mexico_City';
var ZONA_GSC = 'America/Los_Angeles'; // Search Console expresa las fechas en hora del Pacífico (PT)

// Eventos comerciales que envía sinsesgo.com (docs/analitica.md). El mapa va en su propia tabla.
var EVENTOS_COMERCIALES = ['whatsapp_click', 'email_click', 'quote_start', 'quote_step', 'generate_lead', 'service_link_click'];
var EVENTO_MAPA = 'map_interaction';

function cfg(clave) {
  var v = PropertiesService.getScriptProperties().getProperty(clave);
  return v !== null && v !== '' ? v : CFG_DEFECTO[clave];
}

function guardarCfg(clave, valor) {
  PropertiesService.getScriptProperties().setProperty(clave, String(valor));
}

/* ---------- Fechas como texto ISO 'AAAA-MM-DD' (sin horas, sin conversiones de zona) ---------- */

function isoAUtc_(iso) {
  var p = iso.split('-');
  return Date.UTC(+p[0], +p[1] - 1, +p[2]);
}

function utcAIso_(ms) {
  var d = new Date(ms);
  return d.getUTCFullYear() + '-' + ('0' + (d.getUTCMonth() + 1)).slice(-2) + '-' + ('0' + d.getUTCDate()).slice(-2);
}

function sumarDias(iso, n) {
  return utcAIso_(isoAUtc_(iso) + n * 86400000);
}

function rangoFechas(desde, hasta) {
  var r = [];
  for (var d = desde; d <= hasta; d = sumarDias(d, 1)) r.push(d);
  return r;
}

function hoyEn(zona, ahora) {
  return Utilities.formatDate(ahora || new Date(), zona, 'yyyy-MM-dd');
}

function finDeMes(iso) {
  var p = iso.split('-');
  return utcAIso_(Date.UTC(+p[0], +p[1], 0));
}

function minIso(a, b) { return a < b ? a : b; }
function maxIso(a, b) { return a > b ? a : b; }

/** GA4 devuelve 'AAAAMMDD'; Search Console ya usa 'AAAA-MM-DD'. */
function normalizarFecha_(v) {
  return /^\d{8}$/.test(v) ? v.slice(0, 4) + '-' + v.slice(4, 6) + '-' + v.slice(6, 8) : v;
}

function ahoraTexto_() {
  return Utilities.formatDate(new Date(), ZONA_OPERATIVA, "yyyy-MM-dd'T'HH:mm:ss");
}
