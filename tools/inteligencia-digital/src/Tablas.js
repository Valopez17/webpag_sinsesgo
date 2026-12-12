/**
 * Esquema de las tablas (una pestaña por tabla) y escritura sin duplicados.
 *
 * Regla de escritura: cada actualización vuelve a pedir días completos y REEMPLAZA en la tabla
 * todas las filas cuyo periodo (columna 1: fecha o mes) cae dentro de la ventana pedida.
 * Así, repetir una carga o reprocesar los últimos 7 días nunca duplica filas.
 *
 * Fechas guardadas como texto 'AAAA-MM-DD' (meses 'AAAA-MM') para que Sheets no las convierta a la
 * zona de la hoja. La columna zona_horaria dice en qué zona está expresada cada fecha.
 */

var TABLAS = {
  gsc_resumen_diario: ['fecha', 'clics', 'impresiones', 'ctr', 'posicion_media', 'posicion_x_impresiones', 'estado', 'zona_horaria', 'actualizado_en'],
  gsc_consultas: ['fecha', 'consulta', 'clics', 'impresiones', 'ctr', 'posicion_media', 'posicion_x_impresiones', 'zona_horaria', 'actualizado_en'],
  gsc_paginas: ['fecha', 'pagina', 'clics', 'impresiones', 'ctr', 'posicion_media', 'posicion_x_impresiones', 'zona_horaria', 'actualizado_en'],
  gsc_consultas_paginas: ['fecha', 'consulta', 'pagina', 'clics', 'impresiones', 'ctr', 'posicion_media', 'posicion_x_impresiones', 'zona_horaria', 'actualizado_en'],
  ga4_resumen_diario: ['fecha', 'usuarios_activos_dia', 'usuarios_nuevos', 'sesiones', 'sesiones_con_interaccion', 'vistas', 'eventos', 'eventos_clave', 'estado', 'zona_horaria', 'actualizado_en'],
  ga4_usuarios_mensuales: ['mes', 'usuarios_activos_mes', 'usuarios_totales_mes', 'usuarios_nuevos', 'sesiones', 'estado', 'zona_horaria', 'actualizado_en'],
  ga4_paginas: ['fecha', 'ruta', 'vistas', 'usuarios_activos_dia', 'tiempo_interaccion_seg', 'eventos_clave', 'zona_horaria', 'actualizado_en'],
  ga4_adquisicion: ['fecha', 'canal', 'fuente', 'medio', 'campana', 'pagina_entrada', 'sesiones', 'sesiones_con_interaccion', 'usuarios_activos_dia', 'eventos_clave', 'zona_horaria', 'actualizado_en'],
  ga4_geografia: ['fecha', 'pais', 'region', 'ciudad', 'sesiones', 'usuarios_activos_dia', 'zona_horaria', 'actualizado_en'],
  ga4_conversiones: ['fecha', 'evento', 'ruta', 'cta_location', 'form_id', 'paso', 'link_url', 'entidad', 'eventos', 'zona_horaria', 'actualizado_en'],
  ga4_mapa: ['fecha', 'map_id', 'interaccion', 'entidad', 'eventos', 'zona_horaria', 'actualizado_en'],
  _registro: ['ejecutado_en', 'proceso', 'fuente', 'tabla', 'desde', 'hasta', 'filas', 'resultado', 'detalle']
};

function libro_() {
  return SpreadsheetApp.getActiveSpreadsheet();
}

/** Devuelve la pestaña; si no existe, la crea con encabezados y la columna 1 en formato de texto. */
function hoja_(nombre) {
  var ss = libro_();
  var sh = ss.getSheetByName(nombre);
  var cols = TABLAS[nombre];
  if (!sh) {
    sh = ss.insertSheet(nombre);
    sh.getRange(1, 1, 1, cols.length).setValues([cols]).setFontWeight('bold');
    sh.setFrozenRows(1);
    sh.getRange('A:A').setNumberFormat('@');
  }
  return sh;
}

/**
 * Reemplaza las filas del periodo [desde, hasta] (comparando la columna 1) por las nuevas.
 * Devuelve cuántas filas se escribieron para ese periodo.
 */
function reemplazarRango_(nombre, nuevas, desde, hasta) {
  var sh = hoja_(nombre);
  var cols = TABLAS[nombre].length;
  var n = sh.getLastRow() - 1;
  var existentes = n > 0 ? sh.getRange(2, 1, n, cols).getValues() : [];
  var conservar = existentes.filter(function (f) {
    var k = String(f[0]);
    return k < desde || k > hasta;
  });
  nuevas.forEach(function (f) {
    if (f.length !== cols) throw new Error(nombre + ': la fila tiene ' + f.length + ' columnas y la tabla ' + cols);
  });
  var todas = conservar.concat(nuevas);
  todas.sort(function (a, b) { return String(a[0]) < String(b[0]) ? -1 : String(a[0]) > String(b[0]) ? 1 : 0; });
  if (todas.length) {
    sh.getRange(2, 1, todas.length, 1).setNumberFormat('@');
    sh.getRange(2, 1, todas.length, cols).setValues(todas);
  }
  if (n > todas.length) sh.getRange(todas.length + 2, 1, n - todas.length, cols).clearContent();
  return nuevas.length;
}

function registrar_(proceso, fuente, tabla, desde, hasta, filas, resultado, detalle) {
  var sh = hoja_('_registro');
  sh.appendRow([ahoraTexto_(), proceso, fuente, tabla, desde, hasta, filas, resultado, String(detalle || '').slice(0, 1000)]);
}

function crearTablas_() {
  Object.keys(TABLAS).forEach(hoja_);
  var hoja1 = libro_().getSheetByName('Hoja 1') || libro_().getSheetByName('Sheet1');
  if (hoja1 && hoja1.getLastRow() === 0 && libro_().getSheets().length > 1) libro_().deleteSheet(hoja1);
}
