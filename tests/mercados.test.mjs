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

test('Estructura: secciones pedidas, seis servicios con decisiones y método, y gráficas rotuladas', () => {
  for (const id of ['h-t', 'tr-t', 's-t', 'mo-t', 'q-t', 'd-t', 'so-t', 'x-t', 'f-t', 'p-t', 'ct-t']) assert.ok(p.includes(`id="${id}"`), id);
  const svcs = [...p.matchAll(/<article class="mk-svc" id="([^"]+)"[\s\S]*?<\/article>/g)];
  assert.equal(svcs.length, 6);
  for (const s of svcs) {
    assert.match(s[0], /<h4>Decisiones que apoya<\/h4><ul>(<li>[^<]+<\/li>){3}<\/ul>/, s[1]);
    assert.match(s[0], /<h4>Cómo lo medimos<\/h4><ul>(<li>[^<]+<\/li>){3}<\/ul>/, s[1]);
    assert.match(s[0], /<figure class="mk-chart" aria-hidden="true">/, s[1]);
    assert.match(s[0], /Ilustrativo · datos ficticios/, s[1]);
  }
  // seis micrográficas distintas (títulos únicos)
  const titulos = svcs.map((s) => s[0].match(/<figcaption><b>([^<]+)<\/b>/)[1]);
  assert.equal(new Set(titulos).size, 6);
  assert.match(p, /Visualización ilustrativa · datos ficticios/);
  assert.match(p, /Ejemplos ilustrativos con datos ficticios/);
  assert.equal((p.match(/<div class="svc" data-open=/g) || []).length, 8, 'ocho preguntas frecuentes');
});

test('Sin afirmaciones inventadas: ni precios, ni plazos, ni clientes, ni certificaciones', () => {
  assert.ok(!/\$\s?\d[\d,.]*\s?(MXN|pesos|USD)|desde \$|precio(s)? desde/i.test(texto), 'sin precios');
  assert.ok(!/\b\d+\s?(días|semanas)\s?(hábiles)?\b(?! 1| 5| 10)/i.test(texto.replace(/Día \d+/g, '')), 'sin plazos');
  assert.ok(!/certificad|ISO\s?\d|AMAI|ESOMAR|clientes como|confían en nosotros|casos? de éxito/i.test(texto), 'sin certificaciones ni clientes');
  // cifras institucionales: solo las ya publicadas en /encuestas-electorales
  const ee = read('encuestas-electorales.html');
  for (const c of ['18', '21', '5']) assert.match(ee, new RegExp(`data-count="${c}"`));
  for (const c of ['7,200', '600']) assert.ok(ee.includes(c), c);
  assert.match(texto, /no son estudios de mercado/);
});

test('Conversión: Cotiza con el servicio preseleccionado, WhatsApp con código IM y barra móvil', () => {
  const cot = [...p.matchAll(/<a [^>]*data-modal[^>]*>/g)].map((m) => m[0]);
  assert.ok(cot.length >= 6);
  for (const a of cot) { assert.match(a, /data-servicio="Investigación de mercados"/, a); assert.match(a, /data-ev="cotiza"/); assert.match(a, /data-loc="[a-z-]+"/); }
  for (const loc of ['im-hero', 'im-medio', 'im-faq', 'im-cierre']) assert.ok(p.includes(`data-loc="${loc}"`), loc);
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
  for (const pub of reg.publicaciones.filter((x) => x.estado === 'publicada')) assert.ok(p.includes(`href="/publicaciones/${pub.slug}"`), pub.slug);
  assert.match(p, /href="\/publicaciones"/); assert.match(p, /href="\/encuestas-electorales"/);
  for (const m of p.matchAll(/(?:src|href|srcset)="(\/assets\/[^" ]+)"/g)) assert.ok(fs.existsSync(path.join(root, m[1])), m[1]);
  assert.match(p, /<link rel="stylesheet" href="\/assets\/css\/mercados\.css">/);
  assert.ok(!/class="[^"]*pub-lectura|--marfil|#F3F0E9/.test(p + read('assets/css/mercados.css')), 'sin el sistema editorial marfil');
  assert.match(read('sitemap.xml'), /<loc>https:\/\/sinsesgo\.com\/investigacion-de-mercados<\/loc>/);
});
