// Página /investigacion-de-mercados: SEO, contenido, conversión, analítica y enlaces.
// Ejecutar: node --test tests/mercados.test.mjs (después de python3 tools/build_paginas.py)
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';

const root = path.resolve(import.meta.dirname, '..');
const read = (f) => fs.readFileSync(path.join(root, f), 'utf8');
const p = read('investigacion-de-mercados.html');
const index = read('index.html');
const attr = (h, re) => (h.match(re) || [])[1];
const meta = (h, k, v = 'name') => attr(h, new RegExp(`<meta ${v}="${k}" content="([^"]*)"`));
const texto = p.replace(/<script[\s\S]*?<\/script>|<style[\s\S]*?<\/style>|<svg[\s\S]*?<\/svg>/g, ' ').replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ');
const U = 'https://sinsesgo.com/investigacion-de-mercados';
const D = 'Estudios de mercado, perfil del consumidor, encuestas de satisfacción y análisis estadístico. Investigación a medida para empresas en México.';

test('SEO: title, description, canonical, H1, indexable y metadatos sociales', () => {
  assert.match(p, /<html lang="es-MX">/);
  assert.equal(attr(p, /<title>([^<]*)<\/title>/), 'Investigación de mercados en México | Sin Sesgo');
  assert.equal(meta(p, 'description'), D);
  assert.ok(D.length <= 160);
  assert.equal(attr(p, /<link rel="canonical" href="([^"]*)"/), U);
  assert.ok(!/noindex/.test(p));
  const h1 = p.match(/<h1[^>]*>([\s\S]*?)<\/h1>/g);
  assert.equal(h1.length, 1);
  assert.equal(h1[0].replace(/<[^>]+>/g, '').replace(/\s+/g, ' ').trim(), 'Investigación de mercados en México');
  assert.equal(meta(p, 'og:url', 'property'), U);
  assert.equal(meta(p, 'og:title', 'property'), 'Investigación de mercados en México | Sin Sesgo');
  assert.equal(meta(p, 'og:description', 'property'), D);
  assert.equal(meta(p, 'twitter:card'), 'summary_large_image');
  const img = meta(p, 'og:image', 'property');
  assert.ok(fs.existsSync(path.join(root, new URL(img).pathname)), img);
  // jerarquía: h2 por bloque, sin saltar de h1 a h3 ni de h2 a h4 fuera de las tarjetas de servicio
  const niveles = [...p.matchAll(/<h([1-4])[\s>]/g)].map((m) => +m[1]);
  for (let i = 1; i < niveles.length; i++) assert.ok(niveles[i] <= niveles[i - 1] + 1, 'salto de encabezado en la posición ' + i);
});

test('Palabras clave: presentes de forma natural y sin repetición forzada', () => {
  const t = texto.toLowerCase();
  for (const k of ['investigación de mercados', 'investigación de mercado', 'estudios de mercado', 'perfil del consumidor', 'comportamiento del consumidor',
    'hábitos de consumo', 'encuestas de satisfacción al cliente', 'investigación cuantitativa', 'levantamiento de encuestas']) assert.ok(t.includes(k), k);
  const n = (k) => (t.match(new RegExp(k, 'g')) || []).length;
  assert.ok(n('investigación de mercados') <= 8, 'sin relleno de «investigación de mercados»: ' + n('investigación de mercados'));
  assert.ok(n('estudios? de mercado') <= 10, 'sin relleno de «estudio de mercado»');
});

test('Datos estructurados: Service con catálogo de las seis líneas y BreadcrumbList', () => {
  const ld = JSON.parse(p.match(/<script type="application\/ld\+json">\s*([\s\S]*?)\s*<\/script>/)[1]);
  assert.deepEqual(ld['@graph'].map((n) => n['@type']), ['Service', 'BreadcrumbList']);
  const s = ld['@graph'][0];
  assert.equal(s.url, U); assert.equal(s.provider['@id'], 'https://sinsesgo.com/#organization'); assert.equal(s.areaServed.name, 'México');
  const nombres = s.hasOfferCatalog.itemListElement.map((o) => o.itemOffered.name);
  assert.deepEqual(nombres, ['Estudios de mercado', 'Perfil y comportamiento del consumidor', 'Encuestas de satisfacción al cliente',
    'Estudios de posicionamiento de marca', 'Levantamiento de encuestas', 'Investigación cuantitativa y análisis estadístico']);
  for (const o of s.hasOfferCatalog.itemListElement) {
    assert.ok(!('price' in o) && !('priceSpecification' in o), 'sin precios');
    assert.ok(p.includes(`id="${o.itemOffered.url.split('#')[1]}"`), 'ancla ' + o.itemOffered.url);
  }
  assert.ok(!/aggregateRating|"review"/.test(p), 'sin reseñas ni calificaciones inventadas');
  assert.equal(ld['@graph'][1].itemListElement[1].item, U);
});

test('Estructura: secciones pedidas, galería de seis servicios con desplegables y gráficas accesibles y rotuladas', () => {
  for (const id of ['h-t', 's-t', 'x-t', 'q-t', 'd-t', 'so-t', 'f-t', 'p-t', 'ct-t']) assert.ok(p.includes(`id="${id}"`), id);
  const svcs = [...p.matchAll(/<article class="mk-g" id="([^"]+)"[\s\S]*?<\/article>/g)];
  assert.equal(svcs.length, 6);
  for (const s of svcs) {
    assert.match(s[0], /<svg viewBox="[^"]+" role="img" aria-label="[^"]{30,}"/, s[1]);
    assert.match(s[0], /<details><summary>Qué resuelve<\/summary><dl><div><dt>Decide<\/dt><dd>[^<]+<\/dd><\/div><div><dt>Mide<\/dt><dd>[^<]+<\/dd><\/div><\/dl><\/details>/, s[1]);
    assert.match(s[0], /<span class="mk-tag( is-real)?">(Ilustrativo · datos ficticios|Datos reales · ENVIPE 2026, INEGI)<\/span>/, s[1]);
  }
  // cada gráfica del contenido tiene descripción accesible y nota de fuente o de carácter ilustrativo
  const main = p.slice(p.indexOf('<main'), p.indexOf('</main>'));
  for (const m of main.matchAll(/<svg viewBox[^>]*>/g)) if (!/aria-hidden="true"/.test(m[0])) assert.match(m[0], /role="img" aria-label="[^"]+"/);
  // visualizaciones principales: titular narrativo, subtítulo, nota de fuente o de datos ficticios y firma institucional
  const marcos = [...main.matchAll(/<figure class="mk-fr[^"]*" data-r>[\s\S]*?<\/figure>/g)].map((m) => m[0]);
  assert.equal(marcos.length, 5);
  for (const f of marcos) {
    assert.match(f, /<figcaption><b>[^<]+\.<\/b><span>[^<]+<\/span><\/figcaption>/);
    assert.match(f, /<p class="mk-firma"><span class="mk-nota is-real">(Datos reales · |Cálculo teórico)/);
    assert.match(f, /<span class="mk-sig" aria-label="Sin Sesgo">Sin Sesgo<\/span><\/p><\/figure>$/);
    assert.match(f, /<svg class="mk-d" [^>]*role="img"[\s\S]*<svg class="mk-m" [^>]*role="img"/, 'versión de escritorio y versión móvil');
  }
  assert.ok(!/open/.test((p.match(/<details class="mk-faq"[^>]*>/g) || []).join('')), 'preguntas frecuentes cerradas al inicio');
  assert.ok(!/5k\+|5,000 personas|personas en campo/.test(main), 'sin la cifra de personas en campo hasta validarla');
  const bloque = main.match(/<section class="mk-pubs"[\s\S]*?<\/section>/)[0];
  assert.ok(!main.replace(bloque, '').includes('que-preocupa-a-mexico'), 'la investigación 002 solo puede aparecer en México, en datos');
  for (const [,slug] of bloque.matchAll(/class="mk-pub" href="\/publicaciones\/([^"]+)"/g)) {
    assert.ok(bloque.includes(`src="/assets/publicaciones/${slug}/portada.jpg"`), slug);
    assert.equal(main.split(slug).length - 1, 2, 'solo enlace e imagen por investigación');
  }
  assert.match(p, /Ejemplos ilustrativos con datos ficticios/);
  assert.equal((p.match(/<details class="mk-faq"/g) || []).length, 8, 'ocho preguntas frecuentes');
  assert.ok(!/entrevista-vivienda|<picture|<img [^>]*opt\//.test(main), 'sin fotografías');
  assert.ok(!/<ul|<ol class="(?!mk-tree|mk-proc)/.test(main.replace(/<ol class="mk-(tree|proc)"/g, '')), 'sin listas de texto repetitivas');
});

test('Datos reales: ENG 2025 (gasto de los hogares) y ENVIPE 2026 sin modificar; intervalos coherentes con su error estándar', () => {
  // ENG 2025, INEGI, comunicado 93/26, p. 2, cuadro 2: gasto corriente monetario promedio MENSUAL por hogar (19,310 pesos)
  const eng = [['Alimentos, bebidas y tabaco', 6746, '34.9'], ['Transporte y comunicaciones', 3863, '20.0'], ['Educación y esparcimiento', 1634, '8.5'],
    ['Cuidados personales', 1555, '8.1'], ['Vivienda y servicios', 1524, '7.9']];
  for (const [n, v, pct] of eng) {
    assert.equal((v / 19310 * 100).toFixed(1), pct, n);
    assert.ok(p.includes(`>${pct}%</text>`), n);
  }
  assert.equal(((1324 + 925 + 901 + 839) / 19310 * 100).toFixed(1), '20.7');
  assert.ok(p.includes('>20.7%</text>'), 'otros cuatro rubros');
  assert.match(p, /promedio mensual por hogar \(19,310 pesos\)/);
  assert.ok(!/trimestral/.test(p.slice(p.indexOf('<main'), p.indexOf('</main>'))), 'la referencia es mensual');
  assert.match(p, /De cada 100 pesos de gasto corriente monetario de un hogar, 35 van a alimentos, bebidas y tabaco\./);
  assert.match(p, /Por redondeo, pueden no sumar 100/);
  // rural frente a urbano (porcentajes publicados por el INEGI)
  for (const [ru, ur] of [['40.3', '33.9'], ['5.8', '9.0'], ['5.2', '8.4']]) assert.ok(p.includes(`>${ru}%</text>`) && p.includes(`>${ur}%</text>`), ru + '/' + ur);
  assert.match(p, /6\.4 puntos más en/);
  // enlaces directos a las fuentes oficiales
  assert.equal((p.match(/href="https:\/\/www\.inegi\.org\.mx\/contenidos\/saladeprensa\/boletines\/2026\/eng\/ENG2025_CP\.pdf#page=2" rel="noopener" target="_blank"/g) || []).length, 2);
  assert.match(p, /href="https:\/\/www\.inegi\.org\.mx\/programas\/envipe\/2026\/"/);
  assert.match(p, /envipe2026_presentacion_nacional\.pdf#page=33/);
  assert.ok(!/Ejemplo ilustrativo · Datos ficticios/.test(p.slice(p.indexOf('mk-hgrid'), p.indexOf('mk-gal'))), 'héroe solo con datos reales');
  // ENVIPE 2026: cifras de la investigación publicada, sin cambios
  const X = JSON.parse(read('tools/publicaciones/que-preocupa-a-mexico/explorador.json'));
  const base = read('tools/publicaciones/que-preocupa-a-mexico/envipe2026_base_validada.csv').replace(/^﻿/, '').trim().split('\n');
  const h = base[0].split(',');
  const col = (r, k) => r.split(',')[h.indexOf(k)];
  let n = 0;
  for (const r of base.slice(1)) {
    if (col(r, 'visible') !== 'True') continue;
    const p0 = +col(r, 'porcentaje'), se = +col(r, 'error_estandar_pp'), lo = +col(r, 'ic95_inferior'), hi = +col(r, 'ic95_superior'), cv = +col(r, 'cv_pct');
    // IC al 95 % = p ± 1.96 × EE (truncado a 0–100), CV = EE / p, y la estimación queda dentro del intervalo
    assert.ok(Math.abs(lo - Math.max(0, p0 - 1.96 * se)) < 1e-6 && Math.abs(hi - Math.min(100, p0 + 1.96 * se)) < 1e-6, 'IC ' + r.slice(0, 40));
    assert.ok(Math.abs(cv - se / p0 * 100) < 1e-6 && lo <= p0 && p0 <= hi);
    n++;
  }
  assert.equal(n, 429);
  for (const t of X.topics.slice(0, 6)) {
    const [a, b] = X.precision.Nacional[t].ic;
    assert.ok(p.includes(`>${a.toFixed(1)}–${b.toFixed(1)}</text>`), 'IC ' + t);
  }
  assert.match(p, /no son cifras oficiales del INEGI/);
  assert.match(p, /linealización de Taylor/);
  // margen de error teórico y sus supuestos
  for (const [m, v] of [[400, 4.9], [1000, 3.1], [2000, 2.2]]) assert.ok(p.includes(`>${m.toLocaleString('en-US')}: ±${v}</text>`), 'margen ' + m);
  assert.match(p, /p = 0\.5\. Supone muestreo aleatorio simple, población grande y respuesta completa/);
  assert.match(p, /modifica la precisión: el margen efectivo puede ser mayor o menor que el teórico \(efecto de diseño\)/);
  // código reproducible de los intervalos ENVIPE: se conserva en el repositorio
  const cod = read('tools/publicaciones/que-preocupa-a-mexico/procesamiento/envipe2026_precision.py');
  assert.match(cod, /FAC_ELE/); assert.match(cod, /EST_DIS/); assert.match(cod, /UPM_DIS/); assert.match(cod, /1\.96\*se/);
});

test('Dirección visual: marfil, Source Serif 4, paleta complementaria solo en gráficas y solo en esta página', () => {
  const css = read('assets/css/mercados.css');
  assert.match(css, /body\.mk\{--mk-bg:#F3F0E9/);
  assert.match(css, /@font-face\{font-family:'Source Serif 4'[^}]*source-serif-4-latin-400-normal\.woff2/);
  assert.match(css, /\.mk h1,\.mk h2\{color:var\(--mineral\)/);
  const py = read('tools/mercados.py');
  for (const c of ['#377D86', '#82AD9A', '#E2AD73', '#9989B5', '#BF7563']) assert.ok(py.includes(c), c);
  assert.match(p, /<body class="pg mk">/);
  for (const f of ['index.html', 'encuestas-electorales.html', 'publicaciones.html', '404.html', 'aviso-de-privacidad.html', 'publicaciones/que-preocupa-a-mexico.html'])
    assert.ok(!read(f).includes('mercados.css'), 'mercados.css solo en esta página: ' + f);
  assert.ok(!/servicios\.css/.test(p), 'no depende de los estilos de /encuestas-electorales');
});

test('Sin afirmaciones inventadas: ni precios, ni plazos, ni clientes, ni certificaciones', () => {
  assert.ok(!/\$\s?\d[\d,.]*\s?(MXN|pesos|USD)|desde \$|precio(s)? desde/i.test(texto), 'sin precios');
  assert.ok(!/\b\d+\s?(días|semanas)\s?(hábiles)?\b(?! 1| 5| 10)/i.test(texto.replace(/Día \d+/g, '')), 'sin plazos');
  assert.ok(!/certificad|ISO\s?\d|AMAI|ESOMAR|clientes como|confían en nosotros|casos? de éxito/i.test(texto), 'sin certificaciones ni clientes');
  // cifras institucionales: solo las ya publicadas en /encuestas-electorales
  const ee = read('encuestas-electorales.html');
  for (const c of ['18', '21']) assert.match(ee, new RegExp(`data-count="${c}"`));
  for (const c of ['7,200', '600']) assert.ok(ee.includes(c), c);
  assert.match(texto, /no de estudios de mercado/);
});

test('Conversión: Cotiza con el servicio preseleccionado, WhatsApp con código IM y barra móvil', () => {
  const cot = [...p.matchAll(/<a [^>]*data-modal[^>]*>/g)].map((m) => m[0]);
  assert.ok(cot.length >= 5);
  for (const a of cot) { assert.match(a, /data-servicio="Investigación de mercados"/, a); assert.match(a, /data-ev="cotiza"/); assert.match(a, /data-loc="[a-z-]+"/); }
  for (const loc of ['im-hero', 'im-medio', 'im-cierre']) assert.ok(p.includes(`data-loc="${loc}"`), loc);
  const wa = [...p.matchAll(/href="(https:\/\/wa\.me\/[^"]+)"/g)].map((m) => m[1]);
  assert.ok(wa.length >= 6);
  for (const u of wa) assert.match(decodeURIComponent(u), /^https:\/\/wa\.me\/971528903027\?text=.*\[IM-[A-Z]+\]$/);
  assert.match(decodeURIComponent(wa.find((u) => u.includes('IM-HERO'))), /investigación de mercados/);
  assert.match(p, /<aside class="mbar"/);
  // GTM y consentimiento, sin gtag.js directo ni eventos nuevos
  assert.match(p, /GTM-NGPRJS52/); assert.match(p, /gtag\('consent','default'/); assert.match(p, /googletagmanager\.com\/ns\.html\?id=GTM-NGPRJS52/);
  assert.ok(!/gtag\/js\?id=/.test(p));
  assert.ok(!/<script>[^<]*SSTrack/.test(p), 'sin eventos propios en la página');
});

test('Formulario de cotización: opción de investigación de mercados y cobertura propia, en todas las páginas y en el Worker', () => {
  for (const f of ['index.html', 'encuestas-electorales.html', 'investigacion-de-mercados.html', 'publicaciones.html', 'publicaciones/que-preocupa-a-mexico.html', '404.html']) {
    const h = read(f);
    assert.match(h, /<input type="radio" name="s" value="Investigación de mercados">/, f);
    assert.match(h, /<div class="opts" role="radiogroup" aria-labelledby="mdl-q" data-set="im" hidden>/, f);
  }
  assert.match(index, /<option>Investigación de mercados<\/option>/);
  const w = read('src/worker.js');
  assert.match(w, /'Investigación de mercados'/);
  for (const s of ['Nacional', 'Varias entidades o regional', 'Ciudad o municipio']) assert.ok(w.includes(`'${s}'`), s);
  const js = read('assets/js/main.js');
  assert.match(js, /window\.SSSvc=a\.dataset\.servicio\|\|''/);
  assert.match(js, /QM='¿Qué cobertura necesitas\?'/);
  assert.match(read('assets/css/styles.css'), /\.opts\[hidden\]\{display:none\}/);
});

test('Enlaces internos: inicio, pie, publicaciones y recursos locales existentes', () => {
  assert.match(index, /<a class="h2-lk" href="\/investigacion-de-mercados" data-ev="servicio" data-loc="hero-servicios">/);
  assert.ok(!/Al publicar \/investigacion-de-mercados/.test(index), 'enlace activado');
  for (const f of ['index.html', 'encuestas-electorales.html', 'publicaciones.html']) assert.match(read(f), /<li><a href="\/investigacion-de-mercados">Investigación de mercados<\/a><\/li>/, f);
  assert.match(p, /<li><a href="\/investigacion-de-mercados" aria-current="page">/);
  const reg = JSON.parse(read('tools/publicaciones/registro.json'));
  const publicadas = reg.publicaciones.filter(x => x.estado === 'publicada')
    .sort((a,b) => b.fecha_publicacion.localeCompare(a.fecha_publicacion));
  const tarjetas = [...p.matchAll(/class="mk-pub" href="\/publicaciones\/([^"]+)"/g)].map(m => m[1]);
  assert.deepEqual(tarjetas, publicadas.slice(0,3).map(x => x.slug), 'tres publicaciones más recientes en orden');
  assert.ok(p.includes(`<dt>${publicadas.length}</dt><dd>investigaciones públicas`));
  for (const pub of publicadas) assert.ok(read('publicaciones.html').includes(`href="/publicaciones/${pub.slug}"`), pub.slug);
  assert.match(p, /href="\/publicaciones"/); assert.match(p, /href="\/encuestas-electorales"/);
  for (const m of p.matchAll(/(?:src|href|srcset)="(\/assets\/[^" ]+)"/g)) assert.ok(fs.existsSync(path.join(root, m[1])), m[1]);
  assert.match(p, /<link rel="stylesheet" href="\/assets\/css\/mercados\.css">/);
  assert.match(read('sitemap.xml'), /<loc>https:\/\/sinsesgo\.com\/investigacion-de-mercados<\/loc>/);
});

test('Menú principal: «Investigación de mercados» en todas las páginas, entre Encuestas y Publicaciones', () => {
  const paginas = ['index.html', 'encuestas-electorales.html', 'investigacion-de-mercados.html', '404.html', 'publicaciones.html',
    ...fs.readdirSync(path.join(root, 'publicaciones')).filter((f) => f.endsWith('.html')).map((f) => 'publicaciones/' + f)];
  for (const f of paginas) {
    const nav = (read(f).match(/<nav[\s\S]*?<\/nav>/) || [''])[0];
    const actual = f === 'investigacion-de-mercados.html' ? ' aria-current="page"' : '';
    assert.match(nav, new RegExp(`<li><a href="/investigacion-de-mercados"${actual} aria-label="Investigación de mercados"><span class="nv-l">Investigación de mercados</span><span class="nv-s">Mercados</span></a></li>`), f);
    const orden = ['/encuestas-electorales', '/investigacion-de-mercados', '/publicaciones"', '#servicios', 'Cotiza'].map((s) => nav.indexOf(s));
    assert.ok(orden.every((n, i) => n > -1 && (i === 0 || n > orden[i - 1])), f + ': orden del menú');
    assert.match(nav, /class="nav-wa"/, f + ': WhatsApp');
  }
});
