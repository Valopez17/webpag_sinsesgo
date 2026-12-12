/**
 * Extracción por ventana de fechas. Cada función pide días completos a la API y reemplaza
 * esos días en sus tablas (ver Tablas.js). Solo datos agregados: ninguna tabla contiene
 * datos personales, y nada de esto escribe en Google Analytics.
 */

var NO_REGISTRADA = '(no registrada)';

/* ================================ GA4 ================================ */

function extraerGa4_(desde, hasta) {
  var ahora = ahoraTexto_();
  var total = 0;

  // 1. Resumen diario, con estado por día: final, provisional (GA4 aún procesando) o pendiente (sin datos todavía)
  var r = ga4Informe_({
    dateRanges: [{ startDate: desde, endDate: hasta }],
    dimensions: [{ name: 'date' }],
    metrics: ['activeUsers', 'newUsers', 'sessions', 'engagedSessions', 'screenPageViews', 'eventCount', 'keyEvents'].map(metrica_)
  });
  var zona = r.zona;
  var hoy = hoyEn(zona);
  var desdeProvisional = sumarDias(hoy, -Number(cfg('DIAS_PROVISIONAL_GA4')));
  var porFecha = {};
  r.filas.forEach(function (f) { porFecha[normalizarFecha_(f.date)] = f; });
  var primer = actualizarPrimerDia_('GA4_PRIMER_DIA', Object.keys(porFecha));
  var resumen = rangoFechas(desde, hasta).filter(function (d) { return primer && d >= primer; }).map(function (d) {
    var f = porFecha[d], provisional = d >= desdeProvisional;
    if (f) return [d, f.activeUsers, f.newUsers, f.sessions, f.engagedSessions, f.screenPageViews, f.eventCount, f.keyEvents, provisional ? 'provisional' : 'final', zona, ahora];
    if (provisional) return [d, '', '', '', '', '', '', '', 'pendiente', zona, ahora];
    return [d, 0, 0, 0, 0, 0, 0, 0, 'final', zona, ahora]; // día consolidado sin actividad: cero real
  });
  total += reemplazarRango_('ga4_resumen_diario', resumen, desde, hasta);
  var cuota = ga4CuotaTexto_(r.cuota);

  // 2. Páginas
  var p = ga4Informe_({
    dateRanges: [{ startDate: desde, endDate: hasta }],
    dimensions: [{ name: 'date' }, { name: 'pagePath' }],
    metrics: ['screenPageViews', 'activeUsers', 'userEngagementDuration', 'keyEvents'].map(metrica_)
  });
  total += reemplazarRango_('ga4_paginas', p.filas.map(function (f) {
    return [normalizarFecha_(f.date), f.pagePath, f.screenPageViews, f.activeUsers, Math.round(f.userEngagementDuration), f.keyEvents, zona, ahora];
  }), desde, hasta);

  // 3. Adquisición (atribución de sesión)
  var a = ga4Informe_({
    dateRanges: [{ startDate: desde, endDate: hasta }],
    dimensions: ['date', 'sessionDefaultChannelGroup', 'sessionSource', 'sessionMedium', 'sessionCampaignName', 'landingPage'].map(dimension_),
    metrics: ['sessions', 'engagedSessions', 'activeUsers', 'keyEvents'].map(metrica_)
  });
  total += reemplazarRango_('ga4_adquisicion', a.filas.map(function (f) {
    return [normalizarFecha_(f.date), f.sessionDefaultChannelGroup, f.sessionSource, f.sessionMedium, f.sessionCampaignName, f.landingPage, f.sessions, f.engagedSessions, f.activeUsers, f.keyEvents, zona, ahora];
  }), desde, hasta);

  // 4. Geografía
  var g = ga4Informe_({
    dateRanges: [{ startDate: desde, endDate: hasta }],
    dimensions: ['date', 'country', 'region', 'city'].map(dimension_),
    metrics: ['sessions', 'activeUsers'].map(metrica_)
  });
  total += reemplazarRango_('ga4_geografia', g.filas.map(function (f) {
    return [normalizarFecha_(f.date), f.country, f.region, f.city, f.sessions, f.activeUsers, zona, ahora];
  }), desde, hasta);

  // 5. Conversiones comerciales, con las dimensiones personalizadas que estén registradas en GA4
  var disp = ga4DimensionesDisponibles_();
  var personalizadas = ['cta_location', 'form_id', 'step', 'link_url', 'state_code'];
  var c = ga4Informe_({
    dateRanges: [{ startDate: desde, endDate: hasta }],
    dimensions: ['date', 'eventName', 'pagePath'].concat(personalizadas.filter(function (k) { return disp['customEvent:' + k]; }).map(function (k) { return 'customEvent:' + k; })).map(dimension_),
    metrics: [metrica_('eventCount')],
    dimensionFilter: { filter: { fieldName: 'eventName', inListFilter: { values: EVENTOS_COMERCIALES } } }
  });
  var valor = function (f, k) { return disp['customEvent:' + k] ? f['customEvent:' + k] : NO_REGISTRADA; };
  total += reemplazarRango_('ga4_conversiones', c.filas.map(function (f) {
    return [normalizarFecha_(f.date), f.eventName, f.pagePath, valor(f, 'cta_location'), valor(f, 'form_id'), valor(f, 'step'), valor(f, 'link_url'), valor(f, 'state_code'), f.eventCount, zona, ahora];
  }), desde, hasta);

  // 6. Interacciones con el mapa por entidad
  var mapaDims = ['map_id', 'interaction', 'state_code'];
  var m = ga4Informe_({
    dateRanges: [{ startDate: desde, endDate: hasta }],
    dimensions: ['date'].concat(mapaDims.filter(function (k) { return disp['customEvent:' + k]; }).map(function (k) { return 'customEvent:' + k; })).map(dimension_),
    metrics: [metrica_('eventCount')],
    dimensionFilter: { filter: { fieldName: 'eventName', stringFilter: { matchType: 'EXACT', value: EVENTO_MAPA } } }
  });
  total += reemplazarRango_('ga4_mapa', m.filas.map(function (f) {
    return [normalizarFecha_(f.date), valor(f, 'map_id'), valor(f, 'interaction'), valor(f, 'state_code'), f.eventCount, zona, ahora];
  }), desde, hasta);

  var sinRegistrar = personalizadas.concat(mapaDims.filter(function (k) { return personalizadas.indexOf(k) < 0; })).filter(function (k) { return !disp['customEvent:' + k]; });
  var avisos = [];
  if (sinRegistrar.length) avisos.push('dimensiones sin registrar en GA4: ' + sinRegistrar.join(', '));
  [r, p, a, g, c, m].forEach(function (x) { if (x.meta && x.meta.subjectToThresholding) avisos.push('umbral de privacidad aplicado en algún informe'); });
  return { filas: total, zona: zona, detalle: [cuota].concat(avisos).filter(String).join(' · ') };
}

/**
 * Usuarios únicos por mes calculados por GA4 (no la suma de usuarios diarios).
 * Siempre pide meses completos desde el día 1 (o desde FECHA_INICIO) hasta ayer.
 */
function extraerGa4Mensual_(mesDesde, mesHasta) {
  var zona = cfg('GA4_ZONA');
  var hoy = hoyEn(zona), ayer = sumarDias(hoy, -1);
  var desdeProvisional = sumarDias(hoy, -Number(cfg('DIAS_PROVISIONAL_GA4')));
  var inicio = maxIso(mesDesde + '-01', cfg('FECHA_INICIO'));
  var fin = minIso(finDeMes(mesHasta + '-01'), ayer);
  if (inicio > fin) return { filas: 0 };
  var r = ga4Informe_({
    dateRanges: [{ startDate: inicio, endDate: fin }],
    dimensions: [dimension_('yearMonth')],
    metrics: ['activeUsers', 'totalUsers', 'newUsers', 'sessions'].map(metrica_)
  });
  var ahora = ahoraTexto_();
  var filas = r.filas.map(function (f) {
    var mes = f.yearMonth.slice(0, 4) + '-' + f.yearMonth.slice(4, 6);
    var parcial = finDeMes(mes + '-01') >= desdeProvisional;
    return [mes, f.activeUsers, f.totalUsers, f.newUsers, f.sessions, parcial ? 'parcial' : 'final', r.zona, ahora];
  });
  return { filas: reemplazarRango_('ga4_usuarios_mensuales', filas, mesDesde, mesHasta) };
}

/* =========================== Search Console =========================== */

function extraerGsc_(desde, hasta) {
  var ahora = ahoraTexto_();
  var total = 0;
  var ultimaFinal = gscUltimaFechaFinal_();

  // 1. Resumen diario: incluye las consultas anonimizadas, que no aparecen en la tabla de consultas
  var res = gscConsulta_(desde, hasta, ['date']);
  var porFecha = {};
  res.forEach(function (f) { porFecha[f.date] = f; });
  var primer = actualizarPrimerDia_('GSC_PRIMER_DIA', Object.keys(porFecha));
  var resumen = rangoFechas(desde, hasta).filter(function (d) { return primer && d >= primer; }).map(function (d) {
    var f = porFecha[d];
    if (f) return [d, f.clicks, f.impressions, f.ctr, f.position, f.position * f.impressions, 'final', ZONA_GSC, ahora];
    if (ultimaFinal && d <= ultimaFinal) return [d, 0, 0, 0, '', 0, 'final', ZONA_GSC, ahora]; // consolidado sin impresiones
    return [d, '', '', '', '', '', 'pendiente', ZONA_GSC, ahora];
  });
  total += reemplazarRango_('gsc_resumen_diario', resumen, desde, hasta);

  // 2-4. Detalle (solo datos consolidados; Google puede omitir filas poco frecuentes al agrupar por consulta o página)
  var fila = function (f, claves) {
    return [f.date].concat(claves.map(function (k) { return f[k]; })).concat([f.clicks, f.impressions, f.ctr, f.position, f.position * f.impressions, ZONA_GSC, ahora]);
  };
  total += reemplazarRango_('gsc_consultas', gscConsulta_(desde, hasta, ['date', 'query']).map(function (f) { return fila(f, ['query']); }), desde, hasta);
  total += reemplazarRango_('gsc_paginas', gscConsulta_(desde, hasta, ['date', 'page']).map(function (f) { return fila(f, ['page']); }), desde, hasta);
  total += reemplazarRango_('gsc_consultas_paginas', gscConsulta_(desde, hasta, ['date', 'query', 'page']).map(function (f) { return fila(f, ['query', 'page']); }), desde, hasta);
  return { filas: total, detalle: ultimaFinal ? 'último día consolidado: ' + ultimaFinal : 'sin datos consolidados recientes' };
}

/** Último día con datos consolidados en Search Console (hora del Pacífico). */
function gscUltimaFechaFinal_() {
  var hoy = hoyEn(ZONA_GSC);
  var filas = gscConsulta_(sumarDias(hoy, -30), hoy, ['date'], 'final');
  if (!filas.length) return null;
  return filas.map(function (f) { return f.date; }).sort().pop();
}

/* ============================== utilidades ============================== */

function metrica_(n) { return { name: n }; }
function dimension_(n) { return { name: n }; }

/**
 * Primer día con datos de cada fuente. Antes de esa fecha no se escriben ceros:
 * no es que no hubiera visitas, es que todavía no se medía.
 */
function actualizarPrimerDia_(clave, fechasConDatos) {
  var actual = PropertiesService.getScriptProperties().getProperty(clave);
  if (!fechasConDatos.length) return actual;
  var min = fechasConDatos.slice().sort()[0];
  if (!actual || min < actual) { guardarCfg(clave, min); return min; }
  return actual;
}
