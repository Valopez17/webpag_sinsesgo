// Pruebas de la sección /publicaciones («México, en datos»): menú, biblioteca, plantilla, SEO,
// datos estructurados, sitemap, borradores y conciliación de cifras.
// Ejecutar: node --test tests/publicaciones.test.mjs   (después de python3 tools/build_publicaciones.py)
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';

const root = path.resolve(import.meta.dirname, '..');
const read = (f) => fs.readFileSync(path.join(root, f), 'utf8');
const exists = (f) => fs.existsSync(path.join(root, f));
const reg = JSON.parse(read('tools/publicaciones/registro.json'));
const index = read('index.html');
const lib = read('publicaciones.html');
const sitemap = read('sitemap.xml');
const ld = (html) => [...html.matchAll(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/g)].map((m) => JSON.parse(m[1]));
const publicada = (p) => p.estado === 'publicada' && p.fecha_publicacion;

test('«Publicaciones» está en el menú principal y en el pie de todas las páginas con cabecera', () => {
  for (const f of ['index.html', 'encuestas-electorales.html', '404.html', 'publicaciones.html', ...reg.publicaciones.map((p) => `publicaciones/${p.slug}.html`)]) {
    const html = read(f);
    const nav = html.slice(html.indexOf('<nav aria-label="Principal">'), html.indexOf('</nav>', html.indexOf('<nav aria-label="Principal">')));
    assert.match(nav, /<a href="\/publicaciones"( aria-current="page")?>Publicaciones<\/a>/, f);
    assert.match(html.slice(html.indexOf('<footer>')), /<a href="\/publicaciones">Publicaciones<\/a>/, f);
  }
  assert.match(lib, /<a href="\/publicaciones" aria-current="page">Publicaciones<\/a>/);
});

test('El hero del inicio no cambia y el bloque de publicaciones vive entre sus marcadores, antes del cierre', () => {
  const a = index.indexOf('<!-- publicaciones:inicio -->'), b = index.indexOf('<!-- publicaciones:fin -->');
  assert.ok(a > index.indexOf('id="nosotros"') && b > a && b < index.indexOf('<section class="cta" id="contacto"'));
  assert.ok(index.indexOf('<div class="hero2" id="hero">') < a);
  const bloque = index.slice(a, b);
  // las tres más recientes por fecha de publicación (no por orden del registro)
  const vis = reg.publicaciones.filter(publicada).sort((x, y) => (y.fecha_publicacion > x.fecha_publicacion ? 1 : -1));
  if (!vis.length) assert.equal(bloque.trim(), '<!-- publicaciones:inicio -->');
  else {
    assert.match(bloque, /<a class="btn" href="\/publicaciones">Ver todas las publicaciones/);
    for (const p of vis.slice(0, 3)) assert.match(bloque, new RegExp(`<a href="/publicaciones/${p.slug}"`));
    assert.ok((bloque.match(/<li>/g) || []).length <= 3);
  }
  for (const p of reg.publicaciones.filter((p) => !publicada(p))) assert.doesNotMatch(index, new RegExp(`/publicaciones/${p.slug}"`), 'borrador enlazado en el inicio: ' + p.slug);
});

test('Biblioteca: destacada a ancho completo, enlaces HTML rastreables y sin relleno', () => {
  assert.deepEqual(reg.categorias.map((c) => c.nombre), ['Electoral', 'Mercados', 'Economía y sociedad']);
  const vis = reg.publicaciones.filter(publicada).sort((a, b) => (b.fecha_publicacion > a.fecha_publicacion ? 1 : -1));
  const enlaces = [...new Set([...lib.matchAll(/href="\/publicaciones\/([a-z0-9-]+)"/g)].map((m) => m[1]))];
  assert.deepEqual(enlaces.sort(), vis.map((p) => p.slug).sort(), 'la biblioteca solo enlaza publicaciones publicadas');
  for (const s of enlaces) assert.ok(exists(`publicaciones/${s}.html`), s);
  if (vis.length) {
    assert.match(lib, new RegExp(`<section class="pub-feat"[\\s\\S]*?<a href="/publicaciones/${vis[0].slug}">`));
    // destacada: su portada si tiene color propio (registro.json → portada); si no, su gráfica
    if (vis[0].portada) assert.match(lib, new RegExp(`<figure class="pub-feat-v"><img class="pub-feat-img" src="/assets/publicaciones/${vis[0].slug}/portada.jpg" alt="[^"]+" width="1200" height="630">`));
    else assert.match(lib, /<figure class="pub-feat-v">[\s\S]*?<svg class="pub-svg"[^>]*role="img"/);
  }
  // sin categorías vacías: el filtro solo aparece con dos o más categorías con contenido, y nunca con botones vacíos
  for (const [, cat] of lib.matchAll(/<button type="button" data-cat="([^"]+)"/g)) if (cat !== 'todas') assert.ok(vis.some((p) => p.categoria === cat), 'categoría vacía en el filtro: ' + cat);
  assert.doesNotMatch(lib, /pub-empty/);
  assert.equal(lib.match(/<link rel="canonical" href="([^"]*)"/)[1], 'https://sinsesgo.com/publicaciones');
  assert.equal((lib.match(/<h1[ >]/g) || []).length, 1);
  const g = ld(lib)[0]['@graph'];
  assert.ok(g.some((n) => n['@type'] === 'CollectionPage') && g.some((n) => n['@type'] === 'BreadcrumbList'));
});

test('Cada publicación: URL propia, metadatos SEO, Article, autor, fecha, fuentes, metodología y servicios', () => {
  for (const p of reg.publicaciones) {
    const f = `publicaciones/${p.slug}.html`, html = read(f), url = `https://sinsesgo.com/publicaciones/${p.slug}`;
    assert.equal(html.match(/<link rel="canonical" href="([^"]*)"/)[1], url);
    assert.equal(html.match(/<title>([^<]*)<\/title>/)[1], p.titulo_seo);
    assert.ok(p.descripcion.length >= 70 && p.descripcion.length <= 160);
    assert.equal((html.match(/<h1[ >]/g) || []).length, 1, f);
    assert.doesNotMatch(html, /\{\{/, 'marcador sin resolver');
    const art = ld(html)[0]['@graph'].find((n) => n['@type'] === 'Article');
    assert.equal(art.headline, p.titulo);
    assert.equal(art.mainEntityOfPage, url);
    assert.ok(art.author?.[0]?.name && art.publisher && art.image?.url && art.citation.length >= 2);
    const conFiguras = /<figure class="pub-fig/.test(html);
    assert.ok(exists(art.image.url.replace('https://sinsesgo.com/', '')), 'falta la imagen social');
    if (publicada(p)) {
      assert.equal(art.datePublished, p.fecha_publicacion);
      if (reg.reutilizacion && reg.reutilizacion.estado !== 'aprobada') assert.doesNotMatch(html, /id="reutilizacion"/, 'condiciones de reutilización sin aprobar');
      assert.doesNotMatch(html, /<meta name="robots"/);
      assert.doesNotMatch(html, /pub-draft/);
    } else {
      assert.match(html, /<meta name="robots" content="noindex, nofollow">/, 'un borrador debe ser noindex');
      assert.ok(!art.datePublished);
    }
    assert.match(html, /<section class="pub-method"[\s\S]*<h2 id="metodo">Metodología y fuentes<\/h2>/);
    // fuentes con fechas de publicación y consulta; índice lateral y desplegable; resumen inicial
    // estándar editorial: lectura sobre marfil, gráficas claras con marco y la oscura con banda; negritas selectivas
    assert.match(html, /<main id="inicio" class="pub-lectura">/);
    const clases = [...html.matchAll(/<figure class="pub-fig ([^"]+)"/g)].map((m) => m[1]);
    assert.ok((clases.length > 0 || !conFiguras) && clases.every((c) => /\bis-marco\b/.test(c) || /\bis-band is-tinta\b/.test(c)), 'figuras: is-marco o is-band is-tinta');
    assert.doesNotMatch(html, /\bis-(azul|marfil|wide)\b/);
    const cuerpo = html.slice(html.indexOf('<div class="pub-body">'), html.indexOf('</article>'));
    const negritas = (cuerpo.match(/<strong>/g) || []).length;
    assert.ok(negritas >= 1 && negritas <= 8, 'negritas selectivas: ' + negritas);
    // fechas distinguidas: publicación de la fuente, corte de la fuente (si lo tiene) y consulta de Sin Sesgo
    assert.match(html, /<span class="pub-src-d"><span>Publicación: [^<]+<\/span>(<span class="is-corte">Corte de la fuente: [^<]+<\/span>)?<span>Consulta de Sin Sesgo: [^<]+<\/span><\/span>/);
    if (/"corte"/.test(read(`tools/publicaciones/${p.slug}/datos.json`).replace(/^\s*"corte":.*$/m, ''))) assert.match(html, /<span class="is-corte">Corte de la fuente: /);
    assert.doesNotMatch(html, /Corte de datos|corte de datos/, '«corte» se reserva para las fuentes');
    // bloque comercial después de todo el contenido editorial, fuera del artículo y del índice lateral
    const iArt = html.indexOf('</article>'), iSvc = html.indexOf('<section class="pub-svc"'), iMet = html.indexOf('<section class="pub-method"');
    assert.ok(iMet > 0 && iMet < iArt && iArt < iSvc, 'servicios tras metodología y fuera del artículo');
    assert.equal((html.match(/data-loc="pub-servicios"/g) || []).length, 4, 'cuatro enlaces de servicios');
    assert.match(html.slice(iSvc), /^<section class="pub-svc"[^>]*><div class="wrap pub-svc-g">[\s\S]*?data-modal( data-servicio="[^"]+")? data-ev="cotiza"[\s\S]*?data-ev="whatsapp"/);
    // continuidad editorial: sin contenido ficticio
    const otras = reg.publicaciones.filter((q) => q.slug !== p.slug && publicada(q));
    const next = html.slice(html.indexOf('<section class="pub-next"'), html.indexOf('</section>', html.indexOf('<section class="pub-next"')));
    assert.match(next, /href="\/publicaciones"/);
    assert.equal((next.match(/class="pub-card"/g) || []).length, Math.min(otras.length, 3));
    // pie institucional idéntico al de la página principal (salvo rutas absolutas y la etiqueta de WhatsApp)
    const pie = (h) => h.slice(h.indexOf('<footer'), h.indexOf('</footer>')).replace(/href="\/(#)/g, 'href="$1').replace(/href="\/"/g, 'href="#inicio"').replace(/src="\//g, 'src="').replace(/%5B[A-Z-]+%5D/g, '');
    assert.equal(pie(html), pie(read('index.html')), 'pie distinto al de la página principal');
    assert.match(html, /<nav class="pub-idx-l"/);
    assert.match(html, /<nav class="pub-idx-m"[\s\S]*?<details><summary>/);
    if (/\{\{HALLAZGOS\}\}/.test(read(`tools/publicaciones/${p.slug}/articulo.html`))) assert.equal((html.match(/<li><b class="pub-hall-n">/g) || []).length, 3, 'tres hallazgos iniciales');
    assert.match(html, /<dialog class="pub-zoom"/);
    // protagonista: visualización junto al encabezado, o (sin ella) una pieza interactiva al inicio del cuerpo
    if (/<figure class="pub-hero-v">/.test(html)) assert.match(html, /<div class="pub-hero">[\s\S]*?<h1>[\s\S]*?<figure class="pub-hero-v">[\s\S]*?(<svg class="pub-svg"[^>]*role="img"|<div class="pub-hero-mx" role="img")/, 'resumen gráfico junto al encabezado');
    else assert.match(html, /<div class="pub-hero-g is-solo">/);
    // bloque comercial según la temática (registro.json → bloque_comercial; por defecto, según la categoría)
    const bloque = p.bloque_comercial || (p.categoria === 'mercados' ? 'mercados' : 'electoral');
    const svc = html.slice(html.indexOf('<section class="pub-svc"'), html.indexOf('</section>', html.indexOf('<section class="pub-svc"')));
    if (bloque === 'mercados') {
      assert.match(svc, /<a href="\/investigacion-de-mercados#[a-z-]+" data-ev="servicio" data-loc="pub-servicios">/, 'enlaces a investigación de mercados');
      assert.match(svc, /data-modal data-servicio="Investigación de mercados" data-ev="cotiza"/, 'cotización preseleccionada');
      assert.match(svc, /%5BPUB-IM%5D/, 'código de origen de WhatsApp');
      assert.doesNotMatch(svc, /href="\/encuestas-electorales/, 'sin servicios electorales en una pieza de mercados');
    } else {
      assert.match(html, /<a href="\/encuestas-electorales"/, 'enlace pertinente a servicios');
    }
    assert.match(html, /data-modal( data-servicio="[^"]+")? data-ev="cotiza"/);
    // Gráficas SVG originales con nombre accesible, datos tabulares y descargas existentes
    const figs = [...html.matchAll(/<figure class="pub-fig[^"]*" id="([^"]+)"/g)].map((m) => m[1]);
    assert.ok(figs.length >= 3 || !conFiguras);
    for (const id of figs) {
      const fig = html.slice(html.indexOf(`id="${id}"`), html.indexOf('</figure>', html.indexOf(`id="${id}"`)));
      // versión de escritorio y móvil en SVG, o una sola composición HTML adaptable (texto real, legible por lectores de pantalla)
      const nSvg = (fig.match(/<svg class="pub-svg"[^>]*role="img"/g) || []).length;
      const nHtml = (fig.match(/<div class="pub-html[ "]/g) || []).length;
      assert.ok(nSvg === 2 || (nHtml === 1 && new RegExp(`<figure class="[^"]*\\bis-html\\b[^"]*" id="${id}"`).test(html)), id);
      // datos tabulares ocultos tras el botón «Datos», con su tabla
      assert.match(fig, new RegExp(`data-accion="datos"[^>]*aria-controls="${id}-datos"`), id);
      assert.match(fig, new RegExp(`<div class="pub-data" id="${id}-datos">[\\s\\S]*?<table`), id);
      for (const [, href] of fig.matchAll(/<a href="(\/assets\/publicaciones\/[^"]+)" download/g)) assert.ok(exists(href.slice(1)), href);
      // barra compacta: ancla, ampliar, descargar, enlace y cita
      assert.match(fig, new RegExp(`<a class="pub-fig-n" href="#${id}">Gráfica \\d+</a>`), id);
      assert.match(fig, /data-accion="ampliar"/, id);
      assert.match(fig, /<details class="pub-t-dl">/, id);
      assert.match(fig, new RegExp(`data-copiar="enlace" data-fig="${id}"`), id);
      assert.match(fig, new RegExp(`data-copiar="cita" data-fig="${id}" data-cita="Gráfica \\d+\\. `), id);
      // referencias abreviadas enlazadas a la fuente completa
      const refs = [...fig.matchAll(/href="#fuente-([^"]+)"/g)].map((m) => m[1]);
      assert.ok(refs.length >= 1, 'sin referencias: ' + id);
      for (const r of refs) assert.match(html, new RegExp(`<li id="fuente-${r}">`), r);
    }
    for (const [, href] of html.matchAll(/href="(\/assets\/publicaciones\/[^"]+)"/g)) assert.ok(exists(href.slice(1)), href);
  }
});

test('Sitemap y redirecciones: solo publicaciones publicadas, URL sin .html', () => {
  const vis = reg.publicaciones.filter(publicada);
  assert.equal(sitemap.includes('<loc>https://sinsesgo.com/publicaciones</loc>'), vis.length > 0);
  for (const p of reg.publicaciones) assert.equal(sitemap.includes(`<loc>https://sinsesgo.com/publicaciones/${p.slug}</loc>`), Boolean(publicada(p)), p.slug);
  assert.doesNotMatch(sitemap, /publicaciones[^<]*\.html/);
  const red = read('_redirects');
  assert.match(red, /^\/publicaciones\.html\s+\/publicaciones\s+301$/m);
  for (const p of reg.publicaciones) assert.match(red, new RegExp(`^/publicaciones/${p.slug}\\.html\\s+/publicaciones/${p.slug}\\s+301$`, 'm'));
});

test('Elecciones México 2027: las cifras concilian con sus fuentes', () => {
  const d = JSON.parse(read('tools/publicaciones/elecciones-mexico-2027/datos.json'));
  const ent = JSON.parse(read('assets/data/entidades-mx.json')).entidades;
  const ids = new Set(d.fuentes.map((f) => f.id));
  const walk = (o) => { if (o && typeof o === 'object') { for (const [k, v] of Object.entries(o)) { if (k === 'fuentes' && Array.isArray(v)) v.forEach((i) => assert.ok(ids.has(i), 'fuente sin registrar: ' + i)); else walk(v); } } };
  walk(d.cifras);
  const c = d.cifras;
  assert.equal(c.diputaciones_federales.mr + c.diputaciones_federales.rp, c.diputaciones_federales.valor);
  assert.equal(c.cargos_locales.desglose.reduce((a, x) => a + x.valor, 0), c.cargos_locales.valor);
  assert.equal(c.cargos_locales.desglose.filter((x) => ['regidurias', 'sindicaturas', 'presidencias'].includes(x.clave)).reduce((a, x) => a + x.valor, 0), 17736);
  // auxiliares: Campeche (23 + 23 + 92) + Tlaxcala (299)
  const aux = c.cargos_locales.desglose.find((x) => x.clave === 'otros');
  assert.equal(Object.values(aux.detalle).reduce((a, b) => a + b, 0), aux.valor);
  assert.equal(c.cargos_locales.valor, 19288);
  assert.equal((c.cargos_locales.desglose[0].valor * 100 / c.cargos_locales.valor).toFixed(1), '73.4');
  const dl = Object.values(d.diputaciones_locales.valores);
  assert.equal(dl.length, c.congresos_locales.valor);
  assert.equal(dl.reduce((a, b) => a + b, 0), c.cargos_locales.desglose.find((x) => x.clave === 'diputaciones').valor);
  const E = Object.values(ent);
  assert.equal(E.filter((e) => e.eleccion_2027.gubernatura).length, c.gubernaturas.valor);
  assert.equal(E.filter((e) => e.eleccion_2027.congreso_local).length, c.congresos_locales.valor);
  assert.equal(E.filter((e) => e.eleccion_2027.ayuntamientos).length, c.entidades_con_ayuntamientos.valor);
  assert.equal(E.reduce((a, e) => a + e.distritos_federales, 0), c.diputaciones_federales.mr);
  const r = c.reforma_electoral_rechazada;
  assert.equal(r.a_favor + r.en_contra + r.abstenciones, r.presentes);
  assert.equal(r.requeridos_dos_tercios_presentes, Math.ceil((r.presentes * 2) / 3));
  // Las cifras del texto coinciden con los datos
  const html = read('publicaciones/elecciones-mexico-2027.html');
  for (const s of ['19,288', '176,741', '14,148', '1,786', '1,802', '1,098', '17,736', '73.4%']) assert.ok(html.includes(s), s);
  assert.doesNotMatch(html.replace(/informaba 19,609|había informado 19,609|\(19,609 cargos locales/g, ''), /19,609|14,365|1,890|18,057|73\.3%/, 'cifras de julio fuera del contexto histórico');
  const gubDist = E.filter((e) => e.eleccion_2027.gubernatura).reduce((a, e) => a + e.distritos_federales, 0);
  assert.match(html, new RegExp(`entidades suman ${gubDist}`));
});

test('Ajustes finales: precisión editorial, tabla desplegable y consistencia CSV ↔ datos ↔ texto', () => {
  const html = read('publicaciones/elecciones-mexico-2027.html');
  // la fecha original de publicación no cambia con los ajustes de presentación
  const pe = reg.publicaciones.find((q) => q.slug === 'elecciones-mexico-2027');
  assert.equal(pe.fecha_publicacion, '2026-12-12');
  assert.match(html, /<span class="firma-fecha"><time datetime="2026-12-12">12 de diciembre de 2026<\/time><\/span>/);
  // 73.3 % se refiere solo a cargos locales
  assert.match(html, /de los cargos locales/);
  assert.match(html, /no incluye las 500 diputaciones federales/);
  // titulares sin afirmaciones inexactas
  assert.doesNotMatch(html, /un tercio de la Cámara/);
  assert.match(html, /Cuatro entidades concentran un tercio de los distritos federales/);
  // dos universos de 101 distritos, distinguidos
  assert.match(html, /No confundir con la gráfica 1/);
  // tabla de 32 entidades plegada, con búsqueda y orden
  assert.match(html, /<details class="pub-tbl-d" id="tabla-entidades"><summary>Ver la tabla de las 32 entidades/);
  assert.match(html, /<input[^>]+id="tbl-q"[^>]+data-tbl-q/);
  assert.equal((html.match(/<button type="button" class="pub-sort"/g) || []).length, 5);
  // CSV coherente con los datos
  const csv = read('assets/publicaciones/elecciones-mexico-2027/elecciones-2027-por-entidad.csv').replace(/^\ufeff/, '').trim().split(/\r?\n/).map((l) => l.split(','));
  const d = JSON.parse(read('tools/publicaciones/elecciones-mexico-2027/datos.json'));
  const ent = JSON.parse(read('assets/data/entidades-mx.json')).entidades;
  assert.equal(csv.length, 33);
  let gub = 0, dl = 0, dist = 0;
  for (const r of csv.slice(1)) {
    const e = ent[r[0]];
    assert.ok(e, r[0]);
    assert.equal(Number(r[2]), Number(e.eleccion_2027.gubernatura));
    assert.equal(Number(r[4]), d.diputaciones_locales.valores[r[0]] || 0);
    assert.equal(Number(r[6]), e.distritos_federales);
    gub += Number(r[2]); dl += Number(r[4]); dist += Number(r[6]);
  }
  assert.deepEqual([gub, dl, dist], [17, 1098, 300]);
  // registro de validación presente
  assert.ok(d.validacion && d.validacion.hallazgos.length >= 3);
  // ninguna fuente citada usa el anexo sin votación ni el .doc ilegible
  assert.doesNotMatch(JSON.stringify(d.fuentes), /260311-4\.pdf|_02jun26\.doc"/);
});


test('Estándar editorial: tipografías y estilos de la plantilla, sin selectores experimentales', () => {
  const css = read('assets/css/publicaciones.css');
  for (const w of ['400-normal', '400-italic', '600-normal', '600-italic']) {
    assert.ok(exists(`assets/fonts/source-serif-4/source-serif-4-latin-${w}.woff2`), w);
    assert.match(css, new RegExp(`url\\(/assets/fonts/source-serif-4/source-serif-4-latin-${w}\\.woff2\\)`));
  }
  assert.ok(exists('assets/fonts/source-serif-4/OFL.txt'));
  assert.match(css, /\.pub-lectura\{--lectura:'Source Serif 4'/);
  assert.match(css, /\.pub-body>p,\.pub-body>ul,\.pub-body>ol\{font-family:var\(--lectura/);
  assert.match(css, /\.pub-body>h2\{color:var\(--mineral\)/);
  assert.match(css, /\.pub-body>\.pub-fig\.is-marco\{border:1px solid var\(--ink\)/);
  assert.doesNotMatch(css, /text-align:\s*justify/);
  assert.doesNotMatch(css, /\.alt\b|\.serif\b|\.cmp\b|\bis-azul\b|\bis-wide\b|pub-dest/, 'selectores experimentales');
});

test('Enlaces con ancla: se resitúan al cargar las tipografías', () => {
  const js = read('assets/js/publicaciones.js');
  assert.match(js, /document\.fonts\.ready\.then\(situar\)/);
  assert.match(js, /if\(!movio\)dest\.scrollIntoView\(\)/);
});

test('¿Qué preocupa a México?: matriz con las cifras del paquete, sin recalcular', () => {
  const html = read('publicaciones/que-preocupa-a-mexico.html');
  const X = JSON.parse(read('tools/publicaciones/que-preocupa-a-mexico/explorador.json'));
  const p = reg.publicaciones.find((q) => q.slug === 'que-preocupa-a-mexico');
  assert.equal(p.titulo_seo, 'Principales problemas de México por estado 2026 | Sin Sesgo');
  assert.equal(p.descripcion, 'Explora los principales problemas que preocupan a los mexicanos en 2026. Compara las 32 entidades federativas con datos de la ENVIPE del INEGI.');
  assert.match(html, /<link rel="canonical" href="https:\/\/sinsesgo\.com\/publicaciones\/que-preocupa-a-mexico">/);
  // borrador: noindex, fuera del sitemap y sin fecha de publicación hasta su aprobación
  if (!publicada(p)) { assert.match(html, /noindex, nofollow/); assert.doesNotMatch(sitemap, /que-preocupa-a-mexico/); }
  // GTM y medición
  assert.match(html, /GTM-NGPRJS52/);
  const mx = html.slice(html.indexOf('data-pub-matriz'), html.indexOf('</section>', html.indexOf('data-pub-matriz')));
  const celdas = [...mx.matchAll(/<td[^>]*data-ent="([^"]+)" data-v="([^"]+)" data-ic="([^"]+)" data-cv="([^"]+)" data-p="([^"]+)"[^>]*>([\d.]+)/g)];
  assert.equal(celdas.length, 429);
  const estados = [...mx.matchAll(/<th scope="col" data-ent="([^"]+)" data-i="\d+">([^<]+)<\/th>/g)].map((m) => m[2].replace(/&amp;/g, '&'));
  assert.equal(estados.length, 32);
  const norm = (s) => s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
  assert.deepEqual(estados, [...estados].sort((a, b) => (norm(a) < norm(b) ? -1 : 1)), 'orden alfabético inicial');
  assert.match(mx, /<th scope="col" class="mx-c2" data-ent="nacional">Nacional<\/th>/);
  const filas = [...mx.matchAll(/<tr data-tema="([^"]+)">/g)];
  assert.equal(filas.length, 13);
  // cada celda: valor sin redondear igual al JSON, un decimal visible, IC y precisión
  const cols = ['Nacional', ...estados];
  let k = 0;
  for (const t of X.topics) for (const n of cols) {
    const [, , v, ic, , pr, txt] = celdas[k++];
    assert.equal(Number(v), X.data[n][t], `${n} · ${t}`);
    assert.equal(txt, X.data[n][t].toFixed(1), `${n} · ${t} un decimal`);
    assert.equal(ic, X.precision[n][t].ic.map((x) => x.toFixed(1)).join('–'));
    assert.equal(pr, X.precision[n][t].precision);
  }
  // escala uniforme de 6 tramos; Nacional sin escala de color; una sola estimación de precisión moderada
  const tramo = (v) => [10, 20, 30, 45, 60, 100].findIndex((l) => v < l || l === 100);
  for (const m of mx.matchAll(/<td class="mx-b(\d)[^"]*" data-ent="[^"]+" data-v="([^"]+)"/g)) assert.equal(Number(m[1]), tramo(Number(m[2])));
  assert.equal((mx.match(/<td class="mx-c2"/g) || []).length, 13);
  assert.equal((mx.match(/is-mod/g) || []).length, 1);
  assert.match(mx, /data-ent="sonora" data-v="[^"]+" data-ic="2\.8–5\.4" data-cv="15\.8" data-p="moderada"/);
  // descargas: matriz y base completa (archivos del paquete, sin modificar); sin microdatos individuales
  for (const f of ['envipe2026_matriz.csv', 'envipe2026_base_validada.csv']) {
    assert.equal(read(`assets/publicaciones/que-preocupa-a-mexico/${f}`), read(`tools/publicaciones/que-preocupa-a-mexico/${f}`));
    assert.match(html, new RegExp(`href="/assets/publicaciones/que-preocupa-a-mexico/${f}" download`));
  }
  assert.ok(!exists('assets/publicaciones/que-preocupa-a-mexico/TPer_Vic1.csv'));
  // texto: cifras editoriales presentes; no se presentan los errores estándar como oficiales
  for (const c of ['60.7%', '36.7%', '33.8%', '49.6%', '44.2%', '46.7%', '25.4%', '44.0%', '75.5%']) assert.ok(html.includes(c), c);
  assert.match(html, /no cifras oficiales del INEGI/);
  assert.doesNotMatch(html, /serie histórica|2025:/);
});

test('Encabezado compartido y color de portada por investigación', () => {
  const css = read('assets/css/publicaciones.css');
  assert.match(css, /--pub-hero-h:clamp\(472px,calc\(255px \+ 16\.5vw\),510px\);min-height:var\(--pub-hero-h\)/, 'altura común en escritorio (compacta)');
  assert.match(css, /\.pub-hero-t \.pub-meta\{margin-top:auto/, 'metadatos al pie de la columna del titular');
  assert.match(read('tools/plantillas/publicacion.html'), /<div class="pub-hero-t">[\s\S]*?\{\{META\}\}[\s\S]*?<div class="pub-hero-d">/);
  for (const p of reg.publicaciones) {
    const html = read(`publicaciones/${p.slug}.html`);
    // mismo componente: titular y metadatos en .pub-hero-t; visualización y cifras, si existen, en .pub-hero-d
    assert.match(html, /<div class="pub-hero-g( is-solo)?">\s*<div class="pub-hero-t">[\s\S]*?<h1>[\s\S]*?<ul class="pub-meta">[\s\S]*?<\/ul>\s*<\/div>/, p.slug);
    const img = `https://sinsesgo.com/assets/publicaciones/${p.slug}/portada.jpg`;
    for (const m of ['og:image" content', 'twitter:image" content']) assert.ok(html.includes(`${m}="${img}"`), `${p.slug}: ${m}`);
  }
  const p1 = reg.publicaciones.find((p) => p.slug === 'elecciones-mexico-2027');
  assert.match(read('publicaciones/elecciones-mexico-2027.html'), /<div class="pub-hero-d"><figure class="pub-hero-v">[\s\S]*?<\/figure><dl class="pub-stats">/, '001: cifras bajo la visualización');
  const p2 = reg.publicaciones.find((p) => p.slug === 'que-preocupa-a-mexico');
  assert.equal(p1.portada, undefined, '001 conserva la portada original (tinta)');
  // 002: resumen gráfico con datos reales (matriz 13 × 32, mismos tramos que la matriz interactiva) y tres indicadores
  const h2 = read('publicaciones/que-preocupa-a-mexico.html');
  const mx = h2.match(/<div class="pub-hero-d"><figure class="pub-hero-v"><div class="pub-hero-mx" role="img" aria-label="[^"]+">([\s\S]*?)<\/div><figcaption>/);
  assert.ok(mx, '002: matriz en la columna derecha del encabezado');
  const filasE = mx[1].split('<div>').slice(1).map((f) => [...f.matchAll(/class="h(\d)"/g)].map((c) => c[1]));
  assert.equal(filasE.length, 13); filasE.forEach((f) => assert.equal(f.length, 32));
  const filasMx = [...h2.matchAll(/<tr data-tema="[^"]+">([\s\S]*?)<\/tr>/g)].map((m) => [...m[1].matchAll(/<td class="mx-b(\d)/g)].map((c) => c[1]));
  assert.deepEqual(filasE, filasMx, 'cada celda = tramo de la estimación en la matriz interactiva');
  assert.match(h2, /<\/figure><dl class="pub-stats"><div><dt>60\.7%<\/dt><dd>Inseguridad<\/dd><\/div><div><dt>36\.7%<\/dt><dd>Salud<\/dd><\/div><div><dt>33\.8%<\/dt><dd>Aumento de precios<\/dd><\/div><\/dl><p class="pub-hero-src">Fuente: ENVIPE 2026, INEGI\.<\/p>/);
  // regla permanente: cada encabezado tiene un resumen gráfico y entre dos y cuatro indicadores
  for (const p of reg.publicaciones) {
    const html = read(`publicaciones/${p.slug}.html`);
    const hd = html.slice(html.indexOf('<div class="pub-hero-d">'), html.indexOf('class="pub-idx'));
    assert.match(hd, /^<div class="pub-hero-d"><figure class="pub-hero-v">(<div class="v-w"><svg class="pub-svg"|<div class="pub-hero-mx" role="img")/, `${p.slug}: resumen gráfico`);
    const n = (hd.match(/<dt>/g) || []).length;
    assert.ok(n >= 2 && n <= 4, `${p.slug}: ${n} indicadores`);
  }
  assert.deepEqual(p2.portada, { fondo: '#F26D6D', texto: '#17212B', grafico: '#F3F0E9' });
  // la gráfica de la portada coral usa texto tinta y barras marfil; la de la biblioteca, sin color propio, no se usa
  const fig = read('tools/publicaciones/que-preocupa-a-mexico/figuras.py');
  assert.match(fig, /PORTADA_CORAL = \{'texto': INK, 'barra': MARFIL, 'enfasis': INK\}/);
  assert.match(fig, /'HERO_PORTADA': ranking_svg\(data, temas, colores=PORTADA_CORAL\)/);
});

test('Firma: autoría con foto, fecha y botones de «me gusta» y compartir en cada publicación', () => {
  for (const p of reg.publicaciones) {
    const html = read(`publicaciones/${p.slug}.html`);
    const A = Array.isArray(p.autor) ? p.autor : [p.autor];
    const firma = (html.match(/<div class="firma" data-firma="([^"]+)">[\s\S]*?<\/div><\/div>/) || []);
    assert.equal(firma[1], p.slug, p.slug);
    for (const a of A) {
      assert.match(firma[0], new RegExp('Por [^<]*' + a.nombre));
      if (a.foto) for (const f of [`${a.foto}-96.webp`, `${a.foto}-192.webp`, `${a.foto}-96.jpg`, `${a.foto}-192.jpg`]) {
        assert.ok(firma[0].includes('/assets/img/autores/' + f) && exists('assets/img/autores/' + f), f);
      }
    }
    if (publicada(p)) assert.match(firma[0], new RegExp(`<time datetime="${p.fecha_publicacion}">`));
    assert.match(firma[0], /<button type="button" class="firma-b is-like" data-firma-like aria-pressed="false">[\s\S]*?<span class="firma-vh">Me gusta<\/span>/);
    assert.match(firma[0], /<button type="button" class="firma-b" data-firma-share>[\s\S]*?<span class="firma-vh">Compartir<\/span>/);
    // la firma va al inicio del cuerpo, no en el encabezado; el encabezado ya no repite «Por …»
    assert.match(html, /<div class="pub-body">\s*<div class="firma"/);
    assert.doesNotMatch((html.match(/<ul class="pub-meta">[\s\S]*?<\/ul>/) || [''])[0], /Por <b>/);
    const art = ld(html)[0]['@graph'].find((n) => n['@type'] === 'Article');
    assert.deepEqual(art.author.map((x) => x.name), A.map((a) => a.nombre));
  }
});

test('Pie de gráficas: «Fuente: … · sinsesgo.com», en negritas y enlazado, en la página, la vista ampliada y las descargas', () => {
  const DOM = '<a class="pub-dom" href="https://sinsesgo.com"><b>sinsesgo.com</b></a>';
  for (const p of reg.publicaciones) {
    const f = `publicaciones/${p.slug}.html`;
    if (!exists(f)) continue;
    const html = read(f);
    assert.doesNotMatch(html, /pub-sig">· Sin Sesgo</, `${f}: firma anterior «· Sin Sesgo»`);
    // cada pie de fuente (escritorio y móvil comparten el mismo HTML) termina con el dominio enlazado
    const refs = [...html.matchAll(/<p class="pub-fig-ref">([\s\S]*?)<\/p>/g)].map((m) => m[1]);
    for (const r of refs) {
      assert.match(r, /^Fuentes?:/, `${f}: el pie empieza por «Fuente»`);
      assert.ok(r.endsWith(`<span class="pub-sig">· ${DOM}</span>`), `${f}: pie sin «· sinsesgo.com» al final: ${r.slice(-120)}`);
    }
    const figs = (html.match(/<figure class="pub-fig[ "]/g) || []).length;
    assert.ok(refs.length >= figs, `${f}: ${figs} gráficas y ${refs.length} pies`);
    // descargas: SVG con «Fuente: … · sinsesgo.com» en negritas y enlazado; PNG con su registro de firma
    const dir = `assets/publicaciones/${p.slug}`;
    if (!exists(dir)) continue;
    const arch = fs.readdirSync(path.join(root, dir));
    for (const a of arch.filter((x) => /^fig-.*\.svg$/.test(x))) {
      const svg = read(`${dir}/${a}`);
      assert.match(svg, /<text[^>]*>Fuente: [^<]+ · <a href="https:\/\/sinsesgo\.com"[^>]*><tspan font-weight="800"[^>]*>sinsesgo\.com<\/tspan><\/a><\/text>/, `${dir}/${a}`);
    }
    const png = arch.filter((x) => /-redes\.png$/.test(x));
    if (png.length) {
      const lam = JSON.parse(read(`${dir}/laminas.json`)).laminas;
      for (const a of png) {
        const l = lam.find((x) => x.archivo === a);
        assert.ok(l && l.dominio === 'sinsesgo.com' && l.dominio_peso >= 700 && l.junto_logo, `${dir}/${a}: lámina sin firma verificada`);
      }
    }
  }
  // vista ampliada: copia el pie (con el enlace) de la gráfica
  assert.match(read('assets/js/publicaciones.js'), /querySelectorAll\('\.pub-fig-note,\.pub-fig-ref'\)\)\.filter\(/);
  // estilo: dominio en negritas y legible
  const css = read('assets/css/publicaciones.css');
  assert.match(css, /\.pub-fig-ref a\.pub-dom,\.pub-dom\{color:var\(--ink\);font-weight:800;[^}]*font-size:14px/);
});
