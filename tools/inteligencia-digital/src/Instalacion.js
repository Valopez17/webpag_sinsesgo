/**
 * Instalación, menú y diagnóstico. Ejecutar instalar() una vez desde el editor de Apps Script.
 */

function onOpen() {
  SpreadsheetApp.getUi().createMenu('Inteligencia Digital')
    .addItem('Actualizar ahora (últimos días)', 'actualizacionDiaria')
    .addItem('Cargar o continuar historial', 'cargarHistorial')
    .addItem('Probar conexión', 'probarConexion')
    .addSeparator()
    .addItem('Instalar o reparar', 'instalar')
    .addToUi();
}

function instalar() {
  var ss = libro_();
  ss.rename(NOMBRE_HOJA_CALCULO);
  ss.setSpreadsheetTimeZone(ZONA_OPERATIVA);
  crearTablas_();
  escribirLeeme_();
  var props = PropertiesService.getScriptProperties();
  Object.keys(CFG_DEFECTO).forEach(function (k) { if (props.getProperty(k) === null) props.setProperty(k, CFG_DEFECTO[k]); });

  var diag = probarConexion();
  borrarActivadores_('actualizacionDiaria');
  ScriptApp.newTrigger('actualizacionDiaria').timeBased().everyDays(1).atHour(Number(cfg('HORA_DIARIA'))).nearMinute(15).inTimezone(ZONA_OPERATIVA).create();
  registrar_('instalar', '-', '-', '', '', '', 'ok', 'activador diario ~' + cfg('HORA_DIARIA') + ':15 ' + ZONA_OPERATIVA + ' · ' + diag);
  avisar_('Instalación completa.\n\n' + diag + '\n\nSiguiente paso: menú Inteligencia Digital › Cargar o continuar historial.');
}

/** Comprueba acceso de lectura a GA4 y Search Console, y detecta la propiedad de Search Console. */
function probarConexion() {
  var partes = [];
  var disp = ga4DimensionesDisponibles_();
  var faltan = ['cta_location', 'form_id', 'step', 'link_url', 'map_id', 'interaction', 'state_code'].filter(function (k) { return !disp['customEvent:' + k]; });
  partes.push('GA4 ' + cfg('GA4_PROPIEDAD') + ': acceso correcto' + (faltan.length ? ' (sin registrar: ' + faltan.join(', ') + ')' : ' (todas las dimensiones personalizadas registradas)'));

  var sitios = gscSitios_();
  var elegido = cfg('GSC_SITIO');
  if (!elegido || sitios.indexOf(elegido) < 0) {
    elegido = ['sc-domain:sinsesgo.com', 'https://sinsesgo.com/', 'https://www.sinsesgo.com/'].filter(function (s) { return sitios.indexOf(s) >= 0; })[0] || '';
    if (!elegido) throw new Error('Esta cuenta no tiene acceso a sinsesgo.com en Search Console. Propiedades visibles: ' + (sitios.join(', ') || 'ninguna'));
    guardarCfg('GSC_SITIO', elegido);
  }
  partes.push('Search Console ' + elegido + ': acceso correcto');
  var texto = partes.join(' · ');
  registrar_('probar', '-', '-', '', '', '', 'ok', texto);
  return texto;
}

/** Quita el activador diario y el de reanudación (no borra datos). */
function desinstalarActivadores() {
  borrarActivadores_('actualizacionDiaria');
  borrarActivadores_('cargarHistorial');
  registrar_('desinstalar', '-', '-', '', '', '', 'ok', 'activadores eliminados');
}

function avisar_(texto) {
  try { SpreadsheetApp.getUi().alert(texto); } catch (e) { Logger.log(texto); }
}

function escribirLeeme_() {
  var ss = libro_();
  var sh = ss.getSheetByName('_leeme') || ss.insertSheet('_leeme', 0);
  var filas = [
    ['Tabla', 'Qué contiene', 'Clave única', 'Zona horaria de la fecha', 'Notas'],
    ['gsc_resumen_diario', 'Totales diarios de Google Search (web)', 'fecha', 'America/Los_Angeles', 'Incluye consultas anonimizadas. estado: final o pendiente. Promediar posición con posicion_x_impresiones / impresiones.'],
    ['gsc_consultas', 'Clics e impresiones por consulta', 'fecha + consulta', 'America/Los_Angeles', 'Sin consultas anonimizadas: no suma igual que el resumen.'],
    ['gsc_paginas', 'Clics e impresiones por URL', 'fecha + pagina', 'America/Los_Angeles', ''],
    ['gsc_consultas_paginas', 'Consulta por URL', 'fecha + consulta + pagina', 'America/Los_Angeles', 'Google puede omitir filas poco frecuentes.'],
    ['ga4_resumen_diario', 'Totales diarios del sitio', 'fecha', 'zona de la propiedad GA4', 'estado: final, provisional (GA4 aún procesa) o pendiente (sin datos todavía). Vacío ≠ 0.'],
    ['ga4_usuarios_mensuales', 'Usuarios únicos por mes según GA4', 'mes', 'zona de la propiedad GA4', 'Usar esta tabla para usuarios del mes; no sumar usuarios_activos_dia.'],
    ['ga4_paginas', 'Vistas y usuarios por ruta', 'fecha + ruta', 'zona de la propiedad GA4', 'usuarios_activos_dia no se suma entre días.'],
    ['ga4_adquisicion', 'Sesiones por canal, fuente, medio, campaña y página de entrada', 'fecha + canal + fuente + medio + campana + pagina_entrada', 'zona de la propiedad GA4', ''],
    ['ga4_geografia', 'Sesiones por país, región y ciudad', 'fecha + pais + region + ciudad', 'zona de la propiedad GA4', ''],
    ['ga4_conversiones', 'Eventos comerciales (WhatsApp, correo, cotización, solicitud, enlaces de servicio), con la entidad cuando el CTA o el formulario la indican', 'fecha + evento + ruta + cta_location + form_id + paso + link_url + entidad', 'zona de la propiedad GA4', '(no registrada) = falta registrar la dimensión en GA4.'],
    ['ga4_mapa', 'Interacciones con el mapa y el directorio por entidad', 'fecha + map_id + interaccion + entidad', 'zona de la propiedad GA4', 'interaccion: first_use, select (mapa o buscador), directory_open (acordeón), anchor (llegada con #entidad), open (página estatal).'],
    ['_registro', 'Bitácora de cada ejecución', '-', 'America/Mexico_City', 'resultado: ok, error, omitido, continúa, completo.']
  ];
  sh.clear();
  sh.getRange(1, 1, filas.length, filas[0].length).setValues(filas);
  sh.getRange(1, 1, 1, filas[0].length).setFontWeight('bold');
  sh.setFrozenRows(1);
}
