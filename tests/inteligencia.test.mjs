// Pruebas del MVP de Apps Script (tools/inteligencia-digital/src) con servicios de Google simulados.
// Ejecuta el código real en un contexto vm con SpreadsheetApp, UrlFetchApp, etc. falsos.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';
import { fileURLToPath } from 'node:url';

const SRC = path.join(path.dirname(fileURLToPath(import.meta.url)), '..', 'tools', 'inteligencia-digital', 'src');

const iso = (d) => d.toISOString().slice(0, 10);
function fechaEn(zona, offsetDias = 0) {
  const s = new Intl.DateTimeFormat('en-CA', { timeZone: zona, year: 'numeric', month: '2-digit', day: '2-digit' }).format(new Date());
  const d = new Date(s + 'T00:00:00Z');
  d.setUTCDate(d.getUTCDate() + offsetDias);
  return iso(d);
}

/* ------------------------------ hoja de cálculo falsa ------------------------------ */
function crearLibro() {
  const hojas = new Map();
  const hoja = (nombre) => {
    const filas = []; // matriz de valores
    const sh = {
      nombre, filas, congeladas: 0,
      getLastRow: () => { let n = filas.length; while (n > 0 && filas[n - 1].every((v) => v === '' || v == null)) n--; return n; },
      getRange: (r, c, nr = 1, nc = 1) => {
        if (typeof r === 'string') return { setNumberFormat() { return this; } };
        const rg = {
          getValues: () => Array.from({ length: nr }, (_, i) => Array.from({ length: nc }, (_, j) => (filas[r - 1 + i] || [])[c - 1 + j] ?? '')),
          setValues: (v) => { v.forEach((fila, i) => { filas[r - 1 + i] = filas[r - 1 + i] || []; fila.forEach((x, j) => { filas[r - 1 + i][c - 1 + j] = x; }); }); return rg; },
          clearContent: () => { for (let i = 0; i < nr; i++) if (filas[r - 1 + i]) for (let j = 0; j < nc; j++) filas[r - 1 + i][c - 1 + j] = ''; return rg; },
          setNumberFormat: () => rg, setFontWeight: () => rg
        };
        return rg;
      },
      appendRow: (v) => { filas.splice(sh.getLastRow(), 0, v.slice()); },
      setFrozenRows: (n) => { sh.congeladas = n; },
      clear: () => { filas.length = 0; }
    };
    return sh;
  };
  const libro = {
    hojas, nombre: 'Sin título', zona: null,
    getSheetByName: (n) => hojas.get(n) || null,
    insertSheet: (n) => { const s = hoja(n); hojas.set(n, s); return s; },
    getSheets: () => [...hojas.values()], deleteSheet: (s) => hojas.delete(s.nombre),
    rename: (n) => { libro.nombre = n; }, setSpreadsheetTimeZone: (z) => { libro.zona = z; },
    getUrl: () => 'https://docs.google.com/spreadsheets/d/prueba'
  };
  return libro;
}

/* --------------------------------- APIs falsas --------------------------------- */
function crearApis(opts = {}) {
  const llamadas = [];
  const ga4Fechas = opts.ga4Fechas || new Set();            // días con datos en GA4
  const gscFinal = opts.gscFinal || new Set();               // días consolidados con datos en Search Console
  const dimsRegistradas = opts.dimsRegistradas ?? ['customEvent:cta_location', 'customEvent:form_id', 'customEvent:step', 'customEvent:link_url', 'customEvent:map_id', 'customEvent:interaction', 'customEvent:state_code'];
  const fallos = opts.fallos || []; // [{patron, codigo, veces, mensaje}]
  const filasPorFechaGsc = opts.filasPorFechaGsc || 2;
  const valorDim = (d, fecha) => ({ pagePath: '/encuestas-electorales', sessionDefaultChannelGroup: 'Organic Search', sessionSource: 'google', sessionMedium: 'organic', sessionCampaignName: '(organic)', landingPage: '/', country: 'Mexico', region: 'Zacatecas', city: 'Zacatecas', eventName: 'quote_start', 'customEvent:cta_location': 'ee-hero', 'customEvent:form_id': 'modal', 'customEvent:step': '2', 'customEvent:link_url': '(not set)', 'customEvent:map_id': 'encuestas-entidades', 'customEvent:interaction': 'select', 'customEvent:state_code': 'ZAC' })[d] ?? 'x';
  function responder(url, o) {
    const cuerpo = o.payload ? JSON.parse(o.payload) : null;
    llamadas.push({ url, cuerpo });
    for (const f of fallos) if (f.veces > 0 && url.includes(f.patron)) { f.veces--; return { getResponseCode: () => f.codigo, getContentText: () => JSON.stringify({ error: { message: f.mensaje || 'fallo' } }) }; }
    let r;
    if (url.endsWith('/metadata')) r = { dimensions: ['date', 'pagePath', ...dimsRegistradas].map((apiName) => ({ apiName })) };
    else if (url.includes(':runReport')) {
      const dims = cuerpo.dimensions.map((d) => d.name), mets = cuerpo.metrics.map((m) => m.name);
      const { startDate, endDate } = cuerpo.dateRanges[0];
      let base = [];
      if (dims[0] === 'yearMonth') {
        const meses = new Set([...ga4Fechas].filter((d) => d >= startDate && d <= endDate).map((d) => d.slice(0, 7).replace('-', '')));
        base = [...meses].map((m) => ({ dims: [m], mets: mets.map((n) => (n === 'activeUsers' ? 7 : 3)) })); // 7 únicos en el mes, no la suma diaria
      } else {
        for (const d of [...ga4Fechas].sort()) if (d >= startDate && d <= endDate) {
          const n = opts.filasGa4PorFecha || 1;
          for (let k = 0; k < n; k++) base.push({ dims: dims.map((x) => (x === 'date' ? d.replace(/-/g, '') : valorDim(x, d) + (k ? '-' + k : ''))), mets: mets.map(() => 2) });
        }
      }
      const off = Number(cuerpo.offset || 0), lim = Number(cuerpo.limit);
      r = {
        dimensionHeaders: dims.map((name) => ({ name })), metricHeaders: mets.map((name) => ({ name })),
        rows: base.slice(off, off + lim).map((b) => ({ dimensionValues: b.dims.map((value) => ({ value })), metricValues: b.mets.map((v) => ({ value: String(v) })) })),
        rowCount: base.length, metadata: { timeZone: 'America/Mexico_City' },
        propertyQuota: { tokensPerDay: { remaining: 199000 }, tokensPerHour: { remaining: 39000 } }
      };
    } else if (url === 'https://www.googleapis.com/webmasters/v3/sites') r = { siteEntry: [{ siteUrl: 'sc-domain:sinsesgo.com', permissionLevel: 'siteOwner' }, { siteUrl: 'https://otro.com/', permissionLevel: 'siteUnverifiedUser' }] };
    else if (url.includes('searchAnalytics/query')) {
      const dims = cuerpo.dimensions;
      const filas = [];
      for (const d of [...gscFinal].sort()) if (d >= cuerpo.startDate && d <= cuerpo.endDate) {
        const n = dims.length === 1 ? 1 : filasPorFechaGsc;
        for (let k = 0; k < n; k++) filas.push({ keys: dims.map((x) => (x === 'date' ? d : x + '-' + k)), clicks: 1, impressions: 10, ctr: 0.1, position: 4 });
      }
      r = { rows: filas.slice(cuerpo.startRow, cuerpo.startRow + cuerpo.rowLimit) };
      if (!r.rows.length) delete r.rows;
    } else throw new Error('URL no simulada ' + url);
    return { getResponseCode: () => 200, getContentText: () => JSON.stringify(r) };
  }
  return { llamadas, responder };
}

/* --------------------------------- contexto Apps Script --------------------------------- */
function cargar(opts = {}) {
  const libro = crearLibro();
  const apis = crearApis(opts);
  const props = new Map(Object.entries(opts.props || {}));
  const activadores = [], correos = [];
  let reloj = 0;
  const ctx = {
    console,
    PropertiesService: { getScriptProperties: () => ({ getProperty: (k) => (props.has(k) ? props.get(k) : null), setProperty: (k, v) => props.set(k, String(v)), deleteProperty: (k) => props.delete(k) }) },
    Utilities: {
      sleep: () => {},
      formatDate: (d, zona, fmt) => {
        const p = Object.fromEntries(new Intl.DateTimeFormat('en-CA', { timeZone: zona, year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit', second: '2-digit', hourCycle: 'h23' }).formatToParts(d).map((x) => [x.type, x.value]));
        return fmt === 'yyyy-MM-dd' ? `${p.year}-${p.month}-${p.day}` : `${p.year}-${p.month}-${p.day}T${p.hour}:${p.minute}:${p.second}`;
      }
    },
    ScriptApp: {
      getOAuthToken: () => 'token-prueba',
      getProjectTriggers: () => activadores.slice(),
      deleteTrigger: (t) => activadores.splice(activadores.indexOf(t), 1),
      newTrigger: (fn) => { const t = { fn, getHandlerFunction: () => fn }; const b = { timeBased: () => b, after: () => b, everyDays: () => b, atHour: () => b, nearMinute: () => b, inTimezone: () => b, create: () => { activadores.push(t); return t; } }; return b; }
    },
    UrlFetchApp: { fetch: (u, o) => apis.responder(u, o) },
    SpreadsheetApp: { getActiveSpreadsheet: () => libro, getUi: () => { throw new Error('sin interfaz'); } },
    LockService: { getScriptLock: () => ({ tryLock: () => !opts.candadoOcupado, releaseLock: () => {} }) },
    MailApp: { sendEmail: (...a) => correos.push(a) },
    Logger: { log: () => {} }
  };
  if (opts.relojRapido) ctx.Date = class extends Date { static now() { reloj += opts.relojRapido; return reloj; } };
  vm.createContext(ctx);
  for (const f of ['Config.js', 'Api.js', 'Tablas.js', 'Extraccion.js', 'Procesos.js', 'Instalacion.js']) vm.runInContext(fs.readFileSync(path.join(SRC, f), 'utf8'), ctx, { filename: f });
  const tabla = (n) => { const sh = libro.getSheetByName(n); return sh ? sh.filas.slice(1, sh.getLastRow()) : []; };
  return { ctx, libro, apis, props, activadores, correos, tabla };
}

/* ---------------------------------------- pruebas ---------------------------------------- */

test('Manifiesto: solo permisos de lectura para GA4 y Search Console y hoja actual', () => {
  const m = JSON.parse(fs.readFileSync(path.join(SRC, 'appsscript.json'), 'utf8'));
  assert.equal(m.timeZone, 'America/Mexico_City');
  assert.deepEqual(m.oauthScopes.filter((s) => /analytics|webmasters|spreadsheets|drive/.test(s)).sort(), [
    'https://www.googleapis.com/auth/analytics.readonly', 'https://www.googleapis.com/auth/spreadsheets.currentonly', 'https://www.googleapis.com/auth/webmasters.readonly']);
  const todo = fs.readdirSync(SRC).map((f) => fs.readFileSync(path.join(SRC, f), 'utf8')).join('\n');
  assert.ok(!/client_secret|refresh_token|AIza[0-9A-Za-z_-]{20,}|private_key/.test(todo), 'sin credenciales en el código');
  assert.ok(!/google-analytics\.com\/(g\/)?collect|measurement_protocol|mp\/collect/.test(todo), 'no envía datos a GA4');
});

test('Instalación: nombra la hoja, crea tablas, detecta Search Console y programa el activador diario', () => {
  const s = cargar();
  s.ctx.instalar();
  assert.equal(s.libro.nombre, 'Sin Sesgo | Inteligencia Digital');
  assert.equal(s.libro.zona, 'America/Mexico_City');
  for (const t of ['gsc_resumen_diario', 'gsc_consultas', 'gsc_paginas', 'gsc_consultas_paginas', 'ga4_resumen_diario', 'ga4_usuarios_mensuales', 'ga4_paginas', 'ga4_adquisicion', 'ga4_geografia', 'ga4_conversiones', 'ga4_mapa', '_registro', '_leeme']) assert.ok(s.libro.getSheetByName(t), t);
  assert.equal(s.props.get('GSC_SITIO'), 'sc-domain:sinsesgo.com');
  assert.deepEqual(s.activadores.map((t) => t.fn), ['actualizacionDiaria']);
  s.ctx.instalar(); // repetir no duplica el activador
  assert.deepEqual(s.activadores.map((t) => t.fn), ['actualizacionDiaria']);
});

test('Diaria: reprocesar dos veces la misma ventana no duplica filas y conserva lo anterior a la ventana', () => {
  const hoy = fechaEn('America/Mexico_City');
  const ga4Fechas = new Set(Array.from({ length: 20 }, (_, i) => fechaEn('America/Mexico_City', -20 + i)));
  const gscFinal = new Set(Array.from({ length: 18 }, (_, i) => fechaEn('America/Los_Angeles', -21 + i)));
  const s = cargar({ ga4Fechas, gscFinal, props: { GSC_SITIO: 'sc-domain:sinsesgo.com', FECHA_INICIO: '2020-01-01' } });
  s.ctx.cargarHistorial();
  const antes = Object.fromEntries(['ga4_paginas', 'ga4_conversiones', 'ga4_mapa', 'gsc_consultas', 'gsc_resumen_diario', 'ga4_resumen_diario'].map((t) => [t, s.tabla(t).length]));
  s.ctx.actualizacionDiaria();
  s.ctx.actualizacionDiaria();
  for (const [t, n] of Object.entries(antes)) assert.equal(s.tabla(t).length, n, `${t} sin duplicados`);
  const fechas = s.tabla('ga4_paginas').map((f) => f[0]);
  assert.equal(new Set(fechas).size, fechas.length, 'una fila por día y ruta');
  assert.ok(fechas.includes(fechaEn('America/Mexico_City', -20)), 'conserva días fuera de la ventana de 7 días');
  assert.ok(s.tabla('_registro').some((f) => f[1] === 'diaria' && f[7] === 'ok'));
  assert.ok(hoy);
});

test('Estados: día consolidado sin datos = 0 final; días recientes sin datos = pendiente (vacío); antes del primer dato no se escribe nada', () => {
  const z = 'America/Mexico_City';
  const conDatos = [-6, -5, -3, -2].map((o) => fechaEn(z, o)); // -4 sin actividad (cero); -1 aún sin datos (pendiente)
  const gscFinal = new Set([-7, -6, -4].map((o) => fechaEn('America/Los_Angeles', o))); // -5 cero consolidado; -3..-1 pendientes
  const s = cargar({ ga4Fechas: new Set(conDatos), gscFinal, props: { GSC_SITIO: 'sc-domain:sinsesgo.com', FECHA_INICIO: '2020-01-01' } });
  s.ctx.actualizacionDiaria();
  const ga = Object.fromEntries(s.tabla('ga4_resumen_diario').map((f) => [f[0], f]));
  assert.ok(!ga[fechaEn(z, -7)], 'antes del primer día con datos no hay filas');
  assert.equal(ga[fechaEn(z, -4)][3], 0); assert.equal(ga[fechaEn(z, -4)][8], 'final');
  assert.equal(ga[fechaEn(z, -6)][8], 'final');
  assert.equal(ga[fechaEn(z, -2)][8], 'provisional');
  assert.equal(ga[fechaEn(z, -1)][3], ''); assert.equal(ga[fechaEn(z, -1)][8], 'pendiente');
  const g = Object.fromEntries(s.tabla('gsc_resumen_diario').map((f) => [f[0], f]));
  const p = (o) => g[fechaEn('America/Los_Angeles', o)];
  assert.equal(p(-5)[2], 0); assert.equal(p(-5)[6], 'final');
  assert.equal(p(-2)[2], ''); assert.equal(p(-2)[6], 'pendiente');
  assert.equal(p(-6)[5], 40, 'posicion_x_impresiones = 4 × 10');
  assert.ok(s.tabla('gsc_resumen_diario').every((f) => f[7] === 'America/Los_Angeles'));
  assert.ok(s.tabla('ga4_resumen_diario').every((f) => f[9] === 'America/Mexico_City'));
});

test('Usuarios mensuales: se toman de GA4 por mes, no de la suma de usuarios diarios', () => {
  const z = 'America/Mexico_City';
  const s = cargar({ ga4Fechas: new Set(Array.from({ length: 5 }, (_, i) => fechaEn(z, -6 + i))), props: { GSC_SITIO: 'sc-domain:sinsesgo.com', FECHA_INICIO: '2020-01-01' } });
  s.ctx.actualizacionDiaria();
  const m = s.tabla('ga4_usuarios_mensuales');
  assert.ok(m.length >= 1);
  assert.equal(m.find((f) => f[0] === fechaEn(z, -2).slice(0, 7))[1], 7, 'valor deduplicado de GA4 por mes');
  const dia = s.ctx.extraerGa4Mensual_.toString();
  assert.match(dia, /yearMonth/);
  assert.equal(m.find((f) => f[0] === fechaEn(z, -1).slice(0, 7))[5], 'parcial', 'el mes en curso queda parcial');
  const llamada = s.apis.llamadas.find((l) => l.cuerpo && l.cuerpo.dimensions && l.cuerpo.dimensions[0].name === 'yearMonth');
  assert.ok(llamada.cuerpo.dateRanges[0].startDate.endsWith('-01') || llamada.cuerpo.dateRanges[0].startDate === '2020-01-01', 'pide el mes completo desde el día 1');
});

test('Paginación: Search Console por bloques de 25,000 filas y GA4 por bloques de 100,000', () => {
  const ayer = fechaEn('America/Los_Angeles', -3);
  const s = cargar({ gscFinal: new Set([ayer]), filasPorFechaGsc: 25010, props: { GSC_SITIO: 'sc-domain:sinsesgo.com' } });
  const filas = s.ctx.gscConsulta_(ayer, ayer, ['date', 'query']);
  assert.equal(filas.length, 25010);
  const starts = s.apis.llamadas.filter((l) => l.url.includes('searchAnalytics')).map((l) => l.cuerpo.startRow);
  assert.equal(s.apis.llamadas[0].url, 'https://www.googleapis.com/webmasters/v3/sites/sc-domain%3Asinsesgo.com/searchAnalytics/query');
  assert.deepEqual(starts, [0, 25000]);
  const g = cargar({ ga4Fechas: new Set([fechaEn('America/Mexico_City', -3)]), filasGa4PorFecha: 100005 });
  const r = g.ctx.ga4Informe_({ dateRanges: [{ startDate: '2020-01-01', endDate: '2030-01-01' }], dimensions: [{ name: 'date' }, { name: 'pagePath' }], metrics: [{ name: 'screenPageViews' }] });
  assert.equal(r.filas.length, 100005);
  assert.deepEqual(g.apis.llamadas.filter((l) => l.url.includes(':runReport')).map((l) => l.cuerpo.offset), ['0', '100000']);
  assert.equal(g.apis.llamadas[0].cuerpo.returnPropertyQuota, true);
});

test('Errores: reintenta 429 y 5xx; no reintenta permisos ni cuota diaria agotada', () => {
  const s = cargar({ fallos: [{ patron: 'metadata', codigo: 503, veces: 2 }, { patron: 'webmasters/v3/sites', codigo: 429, veces: 1 }] });
  assert.ok(s.ctx.ga4DimensionesDisponibles_()['customEvent:cta_location']);
  assert.equal(s.apis.llamadas.filter((l) => l.url.endsWith('/metadata')).length, 3);
  assert.deepEqual([...s.ctx.gscSitios_()], ['sc-domain:sinsesgo.com'], 'omite propiedades no verificadas');
  const p = cargar({ fallos: [{ patron: 'metadata', codigo: 403, veces: 9, mensaje: 'User does not have sufficient permissions' }] });
  assert.throws(() => p.ctx.ga4DimensionesDisponibles_(), /HTTP 403.*permissions/);
  assert.equal(p.apis.llamadas.length, 1);
  const q = cargar({ fallos: [{ patron: ':runReport', codigo: 429, veces: 9, mensaje: 'Exhausted property tokens per day' }] });
  assert.throws(() => q.ctx.ga4Informe_({ dateRanges: [{ startDate: '2026-01-01', endDate: '2026-01-02' }], dimensions: [{ name: 'date' }], metrics: [{ name: 'sessions' }] }), /429/);
  assert.equal(q.apis.llamadas.length, 1);
});

test('Fallo de una fuente: la otra se actualiza, se registra el error y se notifica una sola vez', () => {
  const z = 'America/Los_Angeles';
  const s = cargar({ gscFinal: new Set([fechaEn(z, -4)]), fallos: [{ patron: ':runReport', codigo: 403, veces: 99, mensaje: 'sin acceso' }], props: { GSC_SITIO: 'sc-domain:sinsesgo.com', NOTIFICAR_A: 'contacto@sinsesgo.com', FECHA_INICIO: '2020-01-01' } });
  assert.throws(() => s.ctx.actualizacionDiaria(), /errores/);
  assert.ok(s.tabla('gsc_resumen_diario').length > 0, 'Search Console sí se actualizó');
  assert.ok(s.tabla('_registro').some((f) => f[2] === 'GA4' && f[7] === 'error' && /sin acceso/.test(f[8])));
  assert.equal(s.correos.length, 1);
  assert.equal(s.correos[0][0], 'contacto@sinsesgo.com');
});

test('Dimensiones personalizadas: se usan si están registradas; si no, se marcan «(no registrada)» sin pedirlas', () => {
  const z = 'America/Mexico_City';
  const s = cargar({ ga4Fechas: new Set([fechaEn(z, -4)]), dimsRegistradas: ['customEvent:cta_location'], props: { GSC_SITIO: 'sc-domain:sinsesgo.com', FECHA_INICIO: '2020-01-01' } });
  s.ctx.actualizacionDiaria();
  const conv = s.tabla('ga4_conversiones')[0];
  assert.equal(conv[3], 'ee-hero');
  assert.equal(conv[4], '(no registrada)');
  assert.equal(conv[7], '(no registrada)', 'entidad sin registrar');
  const pedidas = s.apis.llamadas.filter((l) => l.cuerpo && l.cuerpo.dimensions).flatMap((l) => l.cuerpo.dimensions.map((d) => d.name));
  assert.ok(!pedidas.includes('customEvent:form_id'));
  const filtro = s.apis.llamadas.find((l) => l.cuerpo && l.cuerpo.dimensionFilter && l.cuerpo.dimensionFilter.filter.inListFilter);
  assert.deepEqual(filtro.cuerpo.dimensionFilter.filter.inListFilter.values, ['whatsapp_click', 'email_click', 'quote_start', 'quote_step', 'generate_lead', 'service_link_click']);
  assert.ok(s.tabla('_registro').some((f) => /sin registrar en GA4: form_id/.test(f[8])));
});

test('Historial: se detiene antes del límite de tiempo, guarda el punto y se reanuda sola hasta terminar', () => {
  const z = 'America/Mexico_City';
  const inicio = fechaEn(z, -95).slice(0, 7) + '-01';
  const s = cargar({ ga4Fechas: new Set([fechaEn(z, -90), fechaEn(z, -10)]), relojRapido: 70 * 1000, props: { GSC_SITIO: 'sc-domain:sinsesgo.com', FECHA_INICIO: inicio } });
  s.ctx.cargarHistorial();
  const cursor = s.props.get('HISTORIAL_CURSOR');
  assert.ok(cursor && cursor > inicio, 'guardó el avance');
  assert.deepEqual(s.activadores.map((t) => t.fn), ['cargarHistorial'], 'programó la reanudación');
  for (let i = 0; i < 10 && s.props.has('HISTORIAL_CURSOR'); i++) s.ctx.cargarHistorial();
  assert.ok(!s.props.has('HISTORIAL_CURSOR'), 'terminó');
  assert.equal(s.activadores.length, 0, 'sin activadores de reanudación pendientes');
  assert.ok(s.tabla('_registro').some((f) => f[7] === 'completo'));
  assert.equal(s.props.get('GA4_PRIMER_DIA'), fechaEn(z, -90));
});

test('Candado: si otra ejecución está en curso, no se duplica el trabajo y el historial se reprograma', () => {
  const s = cargar({ candadoOcupado: true, props: { GSC_SITIO: 'sc-domain:sinsesgo.com' } });
  s.ctx.actualizacionDiaria();
  s.ctx.cargarHistorial();
  assert.equal(s.apis.llamadas.length, 0);
  assert.equal(s.tabla('_registro').filter((f) => f[7] === 'omitido').length, 2);
  assert.deepEqual(s.activadores.map((t) => t.fn), ['cargarHistorial']);
});
