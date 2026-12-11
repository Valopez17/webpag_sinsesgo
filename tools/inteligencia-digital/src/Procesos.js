/**
 * Procesos programables:
 *  - actualizacionDiaria(): activador diario; reprocesa los últimos DIAS_REPROCESO días de cada fuente.
 *  - cargarHistorial(): ejecución manual única; avanza mes por mes y se reanuda sola si se acerca al
 *    límite de 6 minutos por ejecución de Apps Script.
 * Ambos usan un candado para no ejecutarse dos veces a la vez y registran cada paso en _registro.
 */

var LIMITE_MS = 4.5 * 60 * 1000; // margen bajo el máximo de 6 minutos por ejecución

function actualizacionDiaria() {
  conCandado_('diaria', function () {
    var dias = Number(cfg('DIAS_REPROCESO'));
    var hoyGa4 = hoyEn(cfg('GA4_ZONA')), hoyGsc = hoyEn(ZONA_GSC);
    var ga4 = [maxIso(sumarDias(hoyGa4, -dias), cfg('FECHA_INICIO')), sumarDias(hoyGa4, -1)];
    var gsc = [maxIso(sumarDias(hoyGsc, -dias), cfg('FECHA_INICIO')), sumarDias(hoyGsc, -1)];
    var errores = [];
    paso_('diaria', 'GA4', 'ga4_*', ga4[0], ga4[1], function () { return extraerGa4_(ga4[0], ga4[1]); }, errores);
    paso_('diaria', 'GA4', 'ga4_usuarios_mensuales', ga4[0].slice(0, 7), ga4[1].slice(0, 7), function () { return extraerGa4Mensual_(ga4[0].slice(0, 7), ga4[1].slice(0, 7)); }, errores);
    paso_('diaria', 'Search Console', 'gsc_*', gsc[0], gsc[1], function () { return extraerGsc_(gsc[0], gsc[1]); }, errores);
    if (errores.length) falla_('Actualización diaria con errores', errores);
  });
}

function cargarHistorial() {
  var inicio = Date.now();
  conCandado_('historial', function () {
    var props = PropertiesService.getScriptProperties();
    var hoyGa4 = hoyEn(cfg('GA4_ZONA')), hoyGsc = hoyEn(ZONA_GSC);
    var limiteGsc = sumarDias(hoyGsc, -486); // Search Console conserva ~16 meses
    var fin = sumarDias(hoyGa4, -1);
    var cursor = props.getProperty('HISTORIAL_CURSOR') || cfg('FECHA_INICIO');
    var errores = [];
    while (cursor <= fin && Date.now() - inicio < LIMITE_MS) {
      var hasta = minIso(finDeMes(cursor), fin);
      var c = cursor;
      paso_('historial', 'GA4', 'ga4_*', c, hasta, function () { return extraerGa4_(c, hasta); }, errores);
      paso_('historial', 'GA4', 'ga4_usuarios_mensuales', c.slice(0, 7), c.slice(0, 7), function () { return extraerGa4Mensual_(c.slice(0, 7), c.slice(0, 7)); }, errores);
      var gDesde = maxIso(c, limiteGsc), gHasta = minIso(hasta, sumarDias(hoyGsc, -1));
      if (gDesde <= gHasta) paso_('historial', 'Search Console', 'gsc_*', gDesde, gHasta, function () { return extraerGsc_(gDesde, gHasta); }, errores);
      if (errores.length) break; // no avanzar el cursor si el mes falló: se reintenta en la reanudación
      cursor = sumarDias(hasta, 1);
      props.setProperty('HISTORIAL_CURSOR', cursor);
    }
    borrarActivadores_('cargarHistorial');
    if (errores.length) {
      falla_('Carga de historial detenida en ' + cursor, errores);
    } else if (cursor <= fin) {
      ScriptApp.newTrigger('cargarHistorial').timeBased().after(60 * 1000).create();
      registrar_('historial', '-', '-', cursor, fin, '', 'continúa', 'se reanuda en 1 minuto');
    } else {
      props.deleteProperty('HISTORIAL_CURSOR');
      registrar_('historial', '-', '-', cfg('FECHA_INICIO'), fin, '', 'completo', 'historial cargado');
    }
  });
}

/** Reinicia la carga de historial desde FECHA_INICIO (no borra datos: los periodos se reemplazan). */
function reiniciarHistorial() {
  PropertiesService.getScriptProperties().deleteProperty('HISTORIAL_CURSOR');
  cargarHistorial();
}

/* ------------------------------ auxiliares ------------------------------ */

function paso_(proceso, fuente, tabla, desde, hasta, fn, errores) {
  try {
    var r = fn() || {};
    registrar_(proceso, fuente, tabla, desde, hasta, r.filas, 'ok', r.detalle);
  } catch (e) {
    registrar_(proceso, fuente, tabla, desde, hasta, '', 'error', e.message);
    errores.push(fuente + ' ' + tabla + ' ' + desde + '…' + hasta + ': ' + e.message);
  }
}

function conCandado_(nombre, fn) {
  var lock = LockService.getScriptLock();
  if (!lock.tryLock(30000)) {
    registrar_(nombre, '-', '-', '', '', '', 'omitido', 'otra ejecución estaba en curso');
    if (nombre === 'historial') { // que el historial no quede detenido: se reintenta en 5 minutos
      borrarActivadores_('cargarHistorial');
      ScriptApp.newTrigger('cargarHistorial').timeBased().after(5 * 60 * 1000).create();
    }
    return;
  }
  try {
    fn();
  } catch (e) {
    if (e.notificado) throw e;
    registrar_(nombre, '-', '-', '', '', '', 'error', e.message);
    falla_('Error en ' + nombre, [e.message]);
  } finally {
    lock.releaseLock();
  }
}

function falla_(asunto, errores) {
  var destino = cfg('NOTIFICAR_A');
  var cuerpo = errores.join('\n\n') + '\n\nRevisa la pestaña _registro de «' + NOMBRE_HOJA_CALCULO + '».\n' + libro_().getUrl();
  if (destino) {
    try { MailApp.sendEmail(destino, '[Sin Sesgo · Inteligencia Digital] ' + asunto, cuerpo); } catch (e) { /* sin cuota de correo: queda en _registro */ }
  }
  var error = new Error(asunto + ': ' + errores.join(' | ')); // además, Apps Script avisa al propietario de los activadores que fallan
  error.notificado = true;
  throw error;
}

function borrarActivadores_(funcion) {
  ScriptApp.getProjectTriggers().forEach(function (t) {
    if (t.getHandlerFunction() === funcion) ScriptApp.deleteTrigger(t);
  });
}
