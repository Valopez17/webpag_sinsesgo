// /encuestas-electorales (rediseño editorial): estructura aprobada, contenido conservado y conversión.
// Ejecutar: node --test tests/electorales.test.mjs (después de python3 tools/build_paginas.py)
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';

const root = path.resolve(import.meta.dirname, '..');
const read = (f) => fs.readFileSync(path.join(root, f), 'utf8');
const p = read('encuestas-electorales.html');
const main = p.slice(p.indexOf('<main'), p.indexOf('</main>'));
const sec = (id) => { const i = main.indexOf(id); return main.slice(i, main.indexOf('</section>', i)); };

test('Estructura aprobada: once bloques en orden, un solo H1 visible', () => {
  assert.equal((p.match(/<h1[\s>]/g) || []).length, 1);
  assert.match(p, /<h1 id="h-t">Encuestas electorales en México<\/h1>/);
  const orden = ['class="ee-hero"', 'class="ee-cifras"', 'id="estudios"', 'id="que-medimos"', 'class="sv-specs"', 'class="sv-map"', 'id="experiencia"', 'id="metodologia-electoral"', 'id="md-t"', 'id="preguntas"', 'id="contacto"'];
  const pos = orden.map((s) => main.indexOf(s));
  assert.ok(pos.every((n, i) => n > -1 && (i === 0 || n > pos[i - 1])), 'orden: ' + pos.join(','));
  assert.match(p, /<body class="pg ee">/);
  assert.match(p, /<link rel="stylesheet" href="\/assets\/css\/electorales\.css">/);
  for (const f of ['index.html', 'investigacion-de-mercados.html', 'publicaciones.html', '404.html', 'aviso-de-privacidad.html']) assert.ok(!read(f).includes('electorales.css'), f);
});

test('Cifras institucionales: solo las existentes, con su definición', () => {
  const c = main.match(/<dl class="ee-cifras">[\s\S]*?<\/dl>/)[0];
  assert.deepEqual([...c.matchAll(/<dd>([^<]+)<\/dd>/g)].map((m) => m[1]),
    ['Años de experiencia en investigación electoral', 'Entrevistas presenciales en vivienda', 'Entrevistas telefónicas automatizadas']);
  assert.match(c, /<dt>20\+<\/dt>/); assert.match(c, /data-count="18">18<\/span>k\+/); assert.match(c, /data-count="21">21<\/span>k\+/);
});

test('Catálogo: cinco estudios con descripción breve y acceso a cotización, sin precios ni plazos', () => {
  const s = sec('id="estudios"');
  const est = [...s.matchAll(/<li class="ee-est">[\s\S]*?<\/li>/g)].map((m) => m[0]);
  assert.deepEqual(est.map((e) => e.match(/<h3>([^<]+)<\/h3>/)[1]), ['Encuesta municipal', 'Encuesta distrital', 'Encuesta estatal', 'Seguimiento periódico', 'Encuesta de salida']);
  for (const e of est) {
    assert.match(e, /<p>[^<]{8,60}<\/p>/, 'descripción breve');
    assert.match(e, /data-modal data-ev="cotiza" data-loc="ee-estudio-[a-z]+" data-servicio="Encuestas (preelectorales|de salida)"/);
  }
  assert.ok(!/\$|pesos|MXN|días hábiles|semanas|garantiza/i.test(s), 'sin precios, plazos ni garantías');
});

test('Qué medimos: seis visualizaciones distintas, todas rotuladas como ilustrativas, sin coral ni nombres reales', () => {
  const s = sec('id="que-medimos"');
  const figs = [...s.matchAll(/<figure class="ee-m (ee-m-[a-z]+)">([\s\S]*?)<\/figure>/g)];
  assert.deepEqual(figs.map((f) => f[1]), ['ee-m-pref', 'ee-m-con', 'ee-m-img', 'ee-m-eval', 'ee-m-prob', 'ee-m-evo']);
  for (const [, , f] of figs) {
    assert.match(f, /<span class="ee-ilu">Ilustrativo<\/span>/);
    for (const m of f.matchAll(/<svg [^>]*role="img" aria-label="([^"]+)"/g)) assert.match(m[1], /^Gráfica ilustrativa con datos ficticios/);
  }
  assert.match(s, /datos ficticios/);
  assert.ok(!/#F26D6D/i.test(s), 'el coral se reserva a los CTA');
  assert.ok(!/(PAN|PRI|Morena|MC|PVEM|PT)\b/.test(s.replace(/<[^>]+>/g, ' ')), 'sin partidos');
});

test('Tabla de muestras y márgenes: se conserva íntegra (rangos, leyenda y nota metodológica)', () => {
  const s = sec('class="sv-specs"');
  assert.match(s, /<div class="sv-row hd"><span>Estudio<\/span><span>Entrevistas<\/span><span>Margen de error teórico al 95%<\/span><span>Rango<\/span><\/div>/);
  const filas = [...s.matchAll(/<div class="sv-row" data-r><span class="k">([^<]+)<\/span><span class="n">([^<]+)<\/span>[\s\S]*?<span class="m">([^<]+)<span>pts<\/span><\/span><\/div>/g)].map((m) => [m[1], m[2], m[3].trim()]);
  assert.deepEqual(filas, [['Municipal', '400–800', '±4.9 a ±3.5'], ['Distrital', '600–1,200', '±4.0 a ±2.8'], ['Estatal', '1,000–3,000', '±3.1 a ±1.8'], ['Gran escala', '3,000+', '±1.8 o menos']]);
  assert.match(s, /Con la muestra mínima del rango[\s\S]*Con la muestra máxima del rango/);
  assert.match(s, /<p class="note">También hacemos seguimiento periódico con diseños comparables entre mediciones\. Márgenes bajo muestreo aleatorio simple y máxima variabilidad; cada ficha metodológica reporta el margen efectivo de su diseño\.<\/p>/);
});

test('Experiencia: solo proyectos documentados', () => {
  const s = sec('id="experiencia"');
  assert.match(s, /<p class="ee-xp-n">7,200<\/p>/);
  assert.match(s, /120 casillas · Gubernatura de Zacatecas/);
  assert.equal((s.match(/<rect /g) || []).length, 120, 'una marca por casilla');
  assert.deepEqual([...s.matchAll(/<h3>([^<]+)<\/h3>/g)].map((m) => m[1]), ['Fresnillo, Zacatecas', 'Villanueva, Zacatecas', 'Zacatecas (capital)']);
  assert.equal((s.match(/<b>600<\/b> entrevistas/g) || []).length, 3);
  assert.ok(!/clientes|casos de éxito|certificad|aciert/i.test(s));
});

test('México, en datos: enlaces a las dos investigaciones con sus gráficas originales', () => {
  const s = sec('id="md-t"');
  for (const slug of ['elecciones-mexico-2027', 'que-preocupa-a-mexico']) {
    assert.match(s, new RegExp(`<a class="ee-pub" href="/publicaciones/${slug}"><img src="/assets/publicaciones/${slug}/portada\\.jpg" alt="[^"]{20,}"`));
    assert.ok(fs.existsSync(path.join(root, `assets/publicaciones/${slug}/portada.jpg`)));
  }
  assert.match(s, /href="\/publicaciones"/);
});

test('Preguntas frecuentes: acordeón accesible con las siete preguntas en el HTML', () => {
  const s = sec('id="preguntas"');
  const b = [...s.matchAll(/<button aria-expanded="(true|false)" aria-controls="q(\d)" id="qb\2">/g)];
  assert.equal(b.length, 7);
  for (const [, , i] of b) assert.match(s, new RegExp(`<div class="panel" id="q${i}" role="region" aria-labelledby="qb${i}">`));
});

test('Cierre y conversión: cotización (formulario) y WhatsApp con código EE, sin eventos propios', () => {
  const s = sec('id="contacto"');
  assert.match(s, /data-modal data-ev="cotiza" data-loc="ee-cierre"/);
  assert.match(decodeURIComponent(s.match(/href="(https:\/\/wa\.me\/[^"]+)"/)[1]), /\[EE-CIERRE\]$/);
  assert.match(main, /data-loc="ee-hero"/);
  const locs = [...main.matchAll(/data-modal data-ev="cotiza" data-loc="([^"]+)"/g)].map((m) => m[1]).filter((l) => !/directorio|mapa/.test(l));
  assert.equal(new Set(locs).size, locs.length, 'cada CTA con su propia ubicación');
  assert.ok(!/<script>[^<]*SSTrack/.test(p), 'sin eventos propios en la página');
  assert.match(p, /GTM-NGPRJS52/); assert.match(p, /gtag\('consent','default'/);
});

test('Dirección visual: sin degradados, texturas ni vidrio en los estilos nuevos', () => {
  const css = read('assets/css/electorales.css');
  assert.ok(!/gradient\(|backdrop-filter|url\(/.test(css));
  for (const c of ['#D9B34C', '#629B91', '#A39AC5', '#CC927A', '#A6B56D', '#B1C8DB', '#D8A8B5', '#397C85']) assert.ok(read('tools/electorales.py').includes(c), c);
});
