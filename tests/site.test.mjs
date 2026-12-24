// Pruebas estáticas del sitio: SEO, aviso de privacidad, sitemap/robots y archivos publicados.
// Ejecutar: node --test tests/site.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { execSync } from 'node:child_process';

const root = path.resolve(import.meta.dirname, '..');
const read = (f) => fs.readFileSync(path.join(root, f), 'utf8');
const index = read('index.html');
const aviso = read('aviso-de-privacidad.html');
const attr = (html, re) => (html.match(re) || [])[1];
const meta = (html, key, v = 'name') => attr(html, new RegExp(`<meta ${v}="${key}" content="([^"]*)"`));

test('SEO de la página principal: title, description, canonical e idioma', () => {
  assert.match(index, /<html lang="es-MX">/);
  assert.equal(attr(index, /<title>([^<]*)<\/title>/), 'Sin Sesgo | Investigación Electoral y Opinión Pública en México');
  assert.equal(meta(index, 'description'), 'Consultora especializada en investigación electoral, encuestas preelectorales, opinión pública y análisis político en México. 20 años de experiencia.');
  assert.equal(attr(index, /<link rel="canonical" href="([^"]*)"/), 'https://sinsesgo.com/');
});

test('Open Graph y Twitter/X Cards completos, con imagen absoluta que existe', () => {
  for (const html of [index, aviso]) {
    for (const k of ['og:type', 'og:site_name', 'og:locale', 'og:url', 'og:title', 'og:description', 'og:image', 'og:image:width', 'og:image:height', 'og:image:alt']) assert.ok(meta(html, k, 'property'), k);
    for (const k of ['twitter:card', 'twitter:title', 'twitter:description', 'twitter:image', 'twitter:image:alt']) assert.ok(meta(html, k), k);
    assert.equal(meta(html, 'twitter:card'), 'summary_large_image');
    const img = meta(html, 'og:image', 'property');
    assert.match(img, /^https:\/\/sinsesgo\.com\/assets\/img\/og-sin-sesgo\.jpg$/);
    assert.equal(meta(html, 'twitter:image'), img);
  }
  assert.equal(meta(index, 'og:url', 'property'), 'https://sinsesgo.com/');
  assert.equal(meta(aviso, 'og:url', 'property'), 'https://sinsesgo.com/aviso-de-privacidad');
  const st = fs.statSync(path.join(root, 'assets/img/og-sin-sesgo.jpg'));
  assert.ok(st.size > 10_000 && st.size < 5 * 1024 * 1024);
});

test('Favicon con el logo existente', () => {
  assert.match(index, /<link rel="icon" type="image\/png" href="\/assets\/img\/favicon\.png">/);
  assert.match(index, /<link rel="icon" href="\/favicon\.ico"/);
  assert.match(index, /<link rel="apple-touch-icon" href="\/assets\/img\/apple-touch-icon\.png">/);
  for (const f of ['favicon.ico', 'assets/img/favicon.png', 'assets/img/apple-touch-icon.png']) assert.ok(fs.existsSync(path.join(root, f)), f);
});

test('JSON-LD: Organization y WebSite válidos, solo con datos institucionales proporcionados', () => {
  const m = index.match(/<script type="application\/ld\+json">\s*([\s\S]*?)\s*<\/script>/);
  const data = JSON.parse(m[1]);
  const g = Object.fromEntries(data['@graph'].map((n) => [n['@type'], n]));
  assert.ok(g.Organization && g.WebSite);
  assert.equal(g.Organization.legalName, 'Sin Sesgo Consulting, S.C.');
  assert.equal(g.Organization.email, 'contacto@sinsesgo.com');
  assert.equal(g.Organization.url, 'https://sinsesgo.com/');
  assert.deepEqual(g.Organization.address, { '@type': 'PostalAddress', streetAddress: 'Calle del Embudo 101, Colonia Zacatecas Centro', postalCode: '98000', addressLocality: 'Zacatecas', addressRegion: 'Zacatecas', addressCountry: 'MX' });
  assert.equal(g.WebSite.url, 'https://sinsesgo.com/'); assert.equal(g.WebSite.inLanguage, 'es-MX');
  assert.equal(g.WebSite.publisher['@id'], g.Organization['@id']);
  for (const k of ['telephone', 'sameAs', 'aggregateRating', 'review', 'award', 'foundingDate', 'hasCredential', 'contactPoint', 'potentialAction']) assert.ok(!(k in g.Organization) && !(k in g.WebSite), `no debe inventar ${k}`);
});

test('Jerarquía de encabezados: un solo h1 y sin saltos de nivel', () => {
  for (const [name, html] of [['index', index], ['aviso', aviso]]) {
    const hs = [...html.matchAll(/<h([1-6])[\s>]/g)].map((x) => +x[1]);
    assert.equal(hs.filter((n) => n === 1).length, 1, `${name}: un h1`);
    assert.equal(hs[0], 1);
    hs.forEach((n, i) => { if (i) assert.ok(n <= hs[i - 1] + 1, `${name}: salto h${hs[i - 1]}→h${n}`); });
  }
});

test('Imágenes: todas con atributo alt; las informativas con texto descriptivo', () => {
  for (const html of [index, aviso]) {
    for (const [tag] of html.matchAll(/<img\b[^>]*>/g)) assert.match(tag, /\salt="/, tag);
  }
  assert.match(index, /<img src="assets\/img\/photos\/plaza-caminando\.png" alt="[^"]{20,}"/);
  assert.match(index, /class="logo-img lg-ink"[^>]*alt="Sin Sesgo Consulting SC"|alt="Sin Sesgo Consulting SC"[^>]*lg-ink/);
});

test('Aviso de privacidad: contenido íntegro respecto al texto entregado', () => {
  const md = read('docs/aviso-de-privacidad.md');
  const norm = (s) => s.replace(/&amp;/g, '&').replace(/\s+/g, ' ').trim();
  const mdText = norm(md.replace(/^#+\s*/gm, '').replace(/^- /gm, '').replace(/\*\*/g, ''));
  const article = aviso.match(/<article class="prose">([\s\S]*?)<\/article>/)[1];
  const htmlText = norm(article.replace(/<\/?a\b[^>]*>/g, '').replace(/<[^>]+>/g, ' '));
  assert.equal(htmlText, mdText);
  assert.equal(attr(aviso, /<link rel="canonical" href="([^"]*)"/), 'https://sinsesgo.com/aviso-de-privacidad');
  assert.match(aviso, /<html lang="es-MX">/);
});

test('Enlaces legales: footer y avisos simplificados antes del botón de envío en ambos formularios', () => {
  assert.match(index, /<footer>[\s\S]*<a href="\/aviso-de-privacidad">Aviso de privacidad<\/a>[\s\S]*<\/footer>/);
  for (const id of ['cf', 'mf']) {
    const form = index.match(new RegExp(`<form id="${id}"[\\s\\S]*?</form>`))[0];
    const n = form.indexOf('<p class="pn">'), b = form.search(/<button[^>]*type="submit"/);
    assert.ok(n > -1 && n < b, `${id}: aviso antes del botón`);
    const notice = form.match(/<p class="pn">[\s\S]*?<\/p>/)[0];
    for (const t of ['Sin Sesgo Consulting, S.C.', 'Calle del Embudo 101, Colonia Zacatecas Centro, C.P. 98000, Zacatecas, Zacatecas, México', 'Recabamos', 'atender tu solicitud', 'limitar el uso o divulgación', 'contacto@sinsesgo.com', '«Protección de datos personales»', 'href="/aviso-de-privacidad"']) assert.ok(notice.includes(t), `${id}: ${t}`);
  }
});

test('sitemap.xml y robots.txt', () => {
  const sm = read('sitemap.xml');
  assert.match(sm, /^<\?xml version="1\.0" encoding="UTF-8"\?>/);
  const locs = [...sm.matchAll(/<loc>([^<]+)<\/loc>/g)].map((m) => m[1]);
  // páginas fijas + publicaciones (las agrega tools/build_publicaciones.py; ver tests/publicaciones.test.mjs)
  assert.deepEqual(locs.filter((u) => !u.startsWith('https://sinsesgo.com/publicaciones')), ['https://sinsesgo.com/', 'https://sinsesgo.com/encuestas-electorales', 'https://sinsesgo.com/investigacion-de-mercados', 'https://sinsesgo.com/aviso-de-privacidad']);
  const file = (u) => { const p = new URL(u).pathname; return p === '/' ? 'index.html' : p.slice(1) + '.html'; }; // html_handling por defecto: foo.html -> /foo
  for (const u of locs) assert.ok(fs.existsSync(path.join(root, file(u))), u);
  const rb = read('robots.txt');
  assert.match(rb, /^User-agent: \*$/m); assert.match(rb, /^Allow: \/$/m);
  assert.match(rb, /^Sitemap: https:\/\/sinsesgo\.com\/sitemap\.xml$/m);
  assert.ok(!/^Disallow: \/\s*$/m.test(rb), 'no debe bloquear todo el sitio');
});

test('Archivos publicados (.assetsignore): web pública sí; código, pruebas, docs y configuración no', () => {
  const ign = read('.assetsignore').split('\n').map((l) => l.trim()).filter((l) => l && !l.startsWith('#')).map((l) => l.replace(/\/$/, ''));
  const pub = [];
  (function walk(d) {
    for (const e of fs.readdirSync(path.join(root, d), { withFileTypes: true })) {
      const p = path.posix.join(d, e.name).replace(/^\.\//, '');
      if (e.name === '.git') continue;
      if (ign.some((i) => p === i || p.startsWith(i + '/'))) continue;
      e.isDirectory() ? walk(p) : pub.push(p);
    }
  })('.');
  for (const f of ['index.html', 'aviso-de-privacidad.html', 'sitemap.xml', 'robots.txt', 'favicon.ico', 'assets/css/styles.css', 'assets/js/main.js', 'assets/img/og-sin-sesgo.jpg', 'assets/img/apple-touch-icon.png', 'assets/img/favicon.png']) assert.ok(pub.includes(f), `debe publicarse ${f}`);
  for (const f of ['wrangler.jsonc', 'README.md', 'src/worker.js', 'tests/worker.test.mjs', 'docs/aviso-de-privacidad.md', '.assetsignore']) assert.ok(!pub.includes(f), `no debe publicarse ${f}`);
  for (const f of pub) assert.ok(fs.statSync(path.join(root, f)).size < 25 * 1024 * 1024, f);
});

test('Sin rastreadores ni secretos; configuración del Worker intacta', () => {
  const all = [index, aviso, read('assets/js/main.js'), read('assets/css/styles.css')].join('\n');
  // Única analítica permitida: Google Tag Manager (GTM-NGPRJS52) con consentimiento por defecto; sin GA4 directo ni otros rastreadores.
  for (const bad of ['gtag/js?id=', 'google-analytics.com/analytics.js', 'fbq(', 'hotjar', 'clarity.ms', 'plausible', 'segment.com']) assert.ok(!all.toLowerCase().includes(bad), bad);
  const pages = fs.readdirSync(root).filter((f) => f.endsWith('.html'));
  assert.ok(pages.length >= 3);
  for (const f of pages) {
    const h = read(f);
    if (f === 'equipo-interno.html') {
      assert.doesNotMatch(h, /googletagmanager|google-analytics|gtag\(|<script[^>]+src=/);
      assert.match(h, /name="robots" content="noindex,nofollow"/);
      assert.doesNotMatch(read('sitemap.xml'), /equipo-interno/);
      continue;
    }
    assert.equal((h.match(/googletagmanager\.com\/gtm\.js\?id=/g) || []).length, 1, `${f}: un solo GTM`);
    assert.match(h, /'dataLayer','GTM-NGPRJS52'\)/, `${f}: contenedor GTM`);
    assert.match(h, /<body[^>]*>\n<!-- Google Tag Manager \(noscript\) -->\n<noscript><iframe src="https:\/\/www\.googletagmanager\.com\/ns\.html\?id=GTM-NGPRJS52"/, `${f}: noscript tras <body>`);
    const c = h.indexOf("gtag('consent','default'"), g = h.indexOf('googletagmanager.com/gtm.js');
    assert.ok(c > -1 && c < g, `${f}: consentimiento antes de GTM`);
    assert.match(h, /ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied'/, `${f}: publicidad desactivada`);
    assert.ok(h.indexOf('googletagmanager.com/gtm.js') < h.indexOf('</head>'), `${f}: GTM en <head>`);
  }
  const w = read('wrangler.jsonc');
  assert.ok(!/TURNSTILE_SECRET_KEY\s*["']?\s*[:=]/.test(w), 'sin secreto en wrangler.jsonc');
  assert.ok(!/(1x0000|0x4AAAAAAA[\w-]{30,}\b.*secret)/i.test(w));
  // El Worker no cambia; en wrangler.jsonc solo se admite la configuración de assets aprobada
  // El Worker solo cambia con pruebas propias (tests/worker.test.mjs); aquí se verifica la lista de entidades
  const wk = read('src/worker.js');
  const ent = JSON.parse(read('assets/data/entidades-mx.json')).entidades;
  for (const e of Object.values(ent)) assert.ok(wk.includes(`'${e.nombre}'`), `Worker acepta ${e.nombre}`);
  assert.match(w, /"run_worker_first":\s*\["\/api\/\*"\]/, 'solo /api/* pasa primero por el Worker');
  assert.match(w, /"not_found_handling":\s*"404-page"/, '404.html con estado 404');
  assert.match(w, /"destination_address":\s*"contacto@sinsesgo.com"/);
  assert.ok(!/html_handling/.test(w), 'html_handling por defecto');
});

test('404: página propia con estado 404, noindex, fuera del sitemap y con enlaces a servicios', () => {
  const p = read('404.html');
  assert.match(p, /<meta name="robots" content="noindex">/);
  assert.ok(!/rel="canonical"/.test(p), 'sin canonical');
  assert.ok(!read('sitemap.xml').includes('404'), 'no va en el sitemap');
  assert.match(p, /<h1[^>]*>Esta página <em>no existe\.<\/em><\/h1>/);
  assert.match(p, /<a class="nf-lk" href="\/encuestas-electorales"/);
  assert.match(p, /<a class="nf-lk" href="\/">/);
  assert.match(p, /data-modal data-ev="cotiza" data-loc="404"/);
  assert.match(p, /wa\.me\/971528903027\?text=[^"]*%5BWEB-404%5D/);
  for (const m of p.matchAll(/(?:href|src)="([^"#:]+)"/g)) assert.ok(m[1].startsWith('/') || m[1].startsWith('https'), `ruta absoluta en 404: ${m[1]}`);
});

test('Redirecciones: 301 en un solo salto hacia URLs canónicas que existen', () => {
  const lines = read('_redirects').split('\n').map((l) => l.trim()).filter((l) => l && !l.startsWith('#'));
  const sources = new Set();
  for (const l of lines) {
    const [src, dst, code] = l.split(/\s+/);
    assert.equal(code, '301', `${src} debe ser permanente`);
    assert.ok(!sources.has(src), `regla duplicada ${src}`); sources.add(src);
    const file = dst === '/' ? 'index.html' : dst.slice(1) + '.html';
    assert.ok(fs.existsSync(path.join(root, file)), `${dst} debe existir`);
    assert.ok(!lines.some((x) => x.split(/\s+/)[0] === dst), `cadena: ${dst} vuelve a redirigir`);
  }
  for (const u of ['/index.html', '/encuestas-electorales.html', '/encuestas-electorales/', '/aviso-de-privacidad.html', '/aviso-de-privacidad/']) assert.ok(sources.has(u), u);
  assert.ok(!/^_redirects$/m.test(read('.assetsignore')), '_redirects debe publicarse');
});

test('Mapa por entidad: SVG prerenderizado, datos separados y sin entidades marcadas sin página publicada', () => {
  const p = read('encuestas-electorales.html');
  const geo = JSON.parse(read('assets/data/mx-entidades.json'));
  const data = JSON.parse(read('assets/data/mapa-encuestas-electorales.json'));
  assert.equal(geo.entidades.length, 32);
  assert.equal(new Set(geo.entidades.map((e) => e.hex.join(','))).size, 32, 'una celda por entidad');
  const svg = p.match(/<svg class="tm-svg tm-hex"[\s\S]*?<\/svg>/);
  assert.ok(svg, 'SVG hexagonal en el HTML');
  assert.equal((svg[0].match(/data-code="/g) || []).length, 32);
  // Solo se marca o enlaza una entidad cuando su página existe en el repositorio
  for (const m of svg[0].matchAll(/<a href="([^"]+)"[^>]*class="tm-t/g)) assert.ok(fs.existsSync(path.join(root, m[1].slice(1) + '.html')), m[1]);
  for (const [code, v] of Object.entries(data.valores || {})) if (v.estado === 'pagina') assert.ok(v.url && fs.existsSync(path.join(root, v.url.slice(1) + '.html')), code);
  if (!Object.values(data.valores || {}).some((v) => v.estado === 'pagina')) {
    assert.ok(!/is-pagina/.test(svg[0]), 'ninguna entidad como disponible');
    assert.ok(!/Página disponible<\/li>/.test(p), 'sin leyenda de páginas disponibles');
  }
  assert.match(p, /s\.src='\/assets\/js\/tilemap\.js'/, 'JS del mapa cargado al acercarse');
  assert.match(p, /<script type="application\/json" data-tm-data>/);
  assert.equal((svg[0].match(/data-name="/g) || []).length, 32);
  const js = read('assets/js/tilemap.js');
  assert.match(js, /SSTrack\('map_interaction', \{ map_id: o\.mapId, interaction: interaction, state_code: code \}\)/);
  assert.ok(!/pointerover[^\n]*track\(/.test(js), 'el hover no se mide');
});

test('Rendimiento: imágenes optimizadas publicadas, originales conservados, preload y caché', () => {
  const css = read('assets/css/styles.css');
  const pub = fs.readdirSync(path.join(root, 'assets/img/opt'));
  assert.ok(pub.length >= 10);
  // todo recurso optimizado referenciado existe y se publica (no está en .assetsignore)
  const refs = new Set([...(index + css + aviso).matchAll(/img\/opt\/([\w.\-]+\.(?:avif|webp))/g)].map((m) => m[1]));
  assert.ok(refs.size >= 14);
  for (const f of refs) assert.ok(pub.includes(f), `falta ${f}`);
  const ign = read('.assetsignore');
  assert.ok(!/assets\/img\/opt/.test(ign) && /^tools$/m.test(ign), 'opt se publica; tools no');
  // originales intactos en el repositorio
  for (const f of ['zocalo.jpg', 'jovenes.jpg', 'calle.jpg', 'plaza-caminando.png']) assert.ok(fs.existsSync(path.join(root, 'assets/img/photos', f)), f);
  for (const f of ['logo-ink.png', 'logo-ivory.png']) assert.ok(fs.existsSync(path.join(root, 'assets/img', f)), f);
  // preload de la primera foto (móvil y escritorio) con prioridad alta y URL idéntica a la del CSS
  const pre = [...index.matchAll(/<link rel="preload" as="image" href="([^"]+)"[^>]*fetchpriority="high"[^>]*>/g)].map((m) => m[1].replace(/^\//, ''));
  assert.equal(pre.length, 2);
  for (const u of pre) assert.ok(css.includes(u.replace('assets/img/', '../img/')), `el preload ${u} debe coincidir con el CSS`);
  // las fotos 2 y 3 y la banda no se piden en la carga inicial
  assert.ok(/\.js \.slides \.s:not\(\.on\):not\(\.rdy\)/.test(css));
  // caché larga solo para archivos con hash en el nombre
  const hd = read('_headers');
  assert.ok(/\/assets\/img\/opt\/\*\s+Cache-Control: public, max-age=31536000, immutable/.test(hd));
  for (const f of pub) assert.ok(/\.[0-9a-f]{8}\.(avif|webp)$/.test(f), `${f} debe llevar hash`);
  // la analítica de Cloudflare no se duplica ni se agrega otra
  assert.ok(!/cloudflareinsights|beacon\.min\.js/.test(index + aviso + read('assets/js/main.js')));
});

test('Conversión: CTA «Cotiza», WhatsApp activo con código de origen y barra móvil', () => {
  assert.ok(!/>Hablemos/.test(index), 'sin CTA «Hablemos»');
  assert.ok((index.match(/data-ev="cotiza"/g) || []).length >= 4);
  const wa = [...index.matchAll(/href="(https:\/\/wa\.me\/[^"]+)"/g)].map((m) => m[1]);
  assert.ok(wa.length >= 5, 'enlaces de WhatsApp');
  for (const u of wa) {
    assert.match(u, /^https:\/\/wa\.me\/971528903027\?text=/);
    assert.match(decodeURIComponent(u), /\[WEB-[A-Z]+\]$/);
  }
  assert.ok(!/data-wa hidden/.test(index), 'WhatsApp ya no está oculto');
  assert.match(index, /<aside class="mbar"/);
  const js = read('assets/js/main.js');
  for (const ev of ['whatsapp_click', 'email_click', 'quote_start', 'quote_step', 'generate_lead', 'service_link_click']) assert.ok(js.includes(ev), ev);
  assert.ok(read('assets/js/tilemap.js').includes('map_interaction'));
  // Enlace editorial rastreable a encuestas electorales en el hero de inicio
  assert.match(read('index.html'), /<div class="h2-svc">\s*<a class="h2-lk" href="\/encuestas-electorales" data-ev="servicio"/);
  for (const ev of ['cta_cotiza_click', 'form_start', 'form_step']) assert.ok(!js.includes("'" + ev + "'"), `sin evento antiguo ${ev}`);
  // generate_lead solo dentro de success (respuesta correcta del servidor)
  for (const m of js.matchAll(/window\.SSTrack\('generate_lead'/g)) assert.match(js.slice(Math.max(0, m.index - 30), m.index), /success:function\(\)\{$/);
  // los eventos nunca llevan datos personales del formulario
  for (const m of js.matchAll(/SSTrack\('[^']+',\{([^}]*)\}/g)) assert.ok(!/\.value|servicio|ambito|interest|scope/.test(m[1]), m[1]);
});

test('Página /encuestas-electorales: SEO, enlaces y conversión', () => {
  const p = read('encuestas-electorales.html');
  assert.equal(attr(p, /<title>([^<]*)<\/title>/), 'Encuestas electorales en México desde 2006 | Sin Sesgo');
  assert.ok(meta(p, 'description').length <= 160);
  assert.equal(attr(p, /<link rel="canonical" href="([^"]*)"/), 'https://sinsesgo.com/encuestas-electorales');
  assert.ok(!/noindex/.test(p), 'indexable');
  assert.equal((p.match(/<h1[\s>]/g) || []).length, 1);
  const ld = JSON.parse(p.match(/<script type="application\/ld\+json">\s*([\s\S]*?)\s*<\/script>/)[1]);
  assert.deepEqual(ld['@graph'].map((n) => n['@type']), ['Service', 'BreadcrumbList']);
  for (const u of [...p.matchAll(/href="https:\/\/wa\.me\/([^"]+)"/g)]) assert.match(u[1], /^971528903027\?text=.*%5BEE-[A-Z]+%5D$/);
  // recursos locales referenciados existen
  for (const m of p.matchAll(/(?:src|href|srcset)="(\/assets\/[^" ]+)"/g)) assert.ok(fs.existsSync(path.join(root, m[1])), m[1]);
  assert.ok(!/Por confirmar|BORRADOR/.test(p));
  assert.match(index, /href="\/encuestas-electorales"/, 'enlace desde el inicio');
});

test('GTM: el archivo importable cubre exactamente los eventos del sitio y no duplica la etiqueta de Google', () => {
  const c = JSON.parse(read('docs/gtm/sinsesgo-eventos-comerciales.json')).containerVersion;
  const js = read('assets/js/main.js') + read('assets/js/tilemap.js');
  const site = [...new Set([...js.matchAll(/SSTrack\('([a-z_]+)'/g)].map((m) => m[1]))].sort();
  const trig = c.trigger.map((t) => t.customEventFilter[0].parameter[1].value).sort();
  assert.deepEqual(trig, site);
  assert.deepEqual(c.tag.map((t) => t.type), ['gaawe'], 'solo una etiqueta de evento GA4; ninguna etiqueta de Google');
  const tag = c.tag[0];
  assert.equal(tag.parameter.find((p) => p.key === 'measurementIdOverride').value, 'G-SPRL9KR22Z');
  assert.deepEqual([...tag.firingTriggerId].sort(), c.trigger.map((t) => t.triggerId).sort());
  for (const v of c.variable) assert.ok(!/nombre|correo|email|tel|phone|mensaje/i.test(v.parameter.find((p) => p.key === 'name').value), v.name);
});

test('SEO geográfico: directorio de 32 entidades en el HTML inicial, con anclas, una sola canónica y sin URLs nuevas en el sitemap', () => {
  const p = read('encuestas-electorales.html');
  const ent = JSON.parse(read('assets/data/entidades-mx.json')).entidades;
  const fichas = [...p.matchAll(/<details class="dir-e" id="([a-z-]+)" name="entidades" data-ficha="([A-Z]+)"><summary><h3>([^<]+)<\/h3>/g)];
  assert.equal(fichas.length, 32);
  for (const [, id, code, nombre] of fichas) {
    assert.equal(ent[code].slug, id); assert.equal(ent[code].nombre, nombre);
    assert.equal((p.match(new RegExp(`id="${id}"`, 'g')) || []).length, 1, `id único ${id}`);
  }
  assert.equal((p.match(/<link rel="canonical"/g) || []).length, 1);
  assert.match(p, /<link rel="canonical" href="https:\/\/sinsesgo\.com\/encuestas-electorales">/);
  assert.ok(!read('sitemap.xml').includes('#'), 'el sitemap no lleva anclas');
  assert.equal((p.match(/class="dir-tag">Gubernatura 2027</g) || []).length, 17);
  assert.match(p, /href="https:\/\/www\.te\.gob\.mx\/media\/files\/calendarioElectoral\/Calendario_Electoral_Local\.pdf"/);
  // Sin afirmaciones de cobertura, oficinas o experiencia por entidad, y sin textos retirados
  const dir = p.slice(p.indexOf('id="directorio"'), p.indexOf('</section>', p.indexOf('id="directorio"')));
  assert.ok(!/oficina|sucursal|presencia en|cobertura en|hemos realizado|experiencia en/i.test(dir));
  assert.ok(!/Cuando una tenga página propia|Todavía no tenemos una página/.test(p + read('assets/data/mapa-encuestas-electorales.json')));
  // El formulario permite preseleccionar la entidad; el Worker la valida
  assert.equal((read('index.html').match(/<option value="[^"]+" data-c="[A-Z]+">/g) || []).length, 32);
});

test('Formulario de cotización: el panel tiene alto acotado y se desplaza, para que «Enviar» quede siempre a la vista', () => {
  const css = fs.readFileSync(path.join(root, 'assets/css/styles.css'), 'utf8');
  assert.match(css, /\.mdl-main\{display:flex;min-height:0;max-height:calc\(100dvh - 32px\);overflow-y:auto\}/);
  assert.match(css, /\.mdl-main\{max-height:100dvh\}/);
  assert.match(css, /\.mdl-foot\{position:sticky;bottom:0/);
});

test('Exclusión por navegador antes del consentimiento y de GTM en cada página pública', async () => {
  const vm = await import('node:vm');
  const archivos = ['404.html', ...[...read('sitemap.xml').matchAll(/<loc>([^<]+)<\/loc>/g)].map(m => (new URL(m[1]).pathname.slice(1) || 'index') + '.html')];
  for (const f of archivos) {
    const h = read(f);
    const scripts = [...h.split('</head>')[0].matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m=>m[1]);
    const gtm = scripts.findIndex(s=>s.includes('googletagmanager.com/gtm.js'));
    const guard = scripts.findIndex(s=>s.includes('__Host-ss_interno'));
    const consent = scripts.findIndex(s=>s.includes("gtag('consent','default'"));
    assert.ok(guard >= 0 && guard < consent && consent < gtm, f);
    for (const cookie of ['', 'otra=1; __Host-ss_interno=1', '__Host-ss_interno=10', null]) {
      let insertados = 0;
      const context = {addEventListener(){}, document: {
        addEventListener(){}, get cookie(){ if(cookie===null) throw Error('sin acceso'); return cookie; },
        createElement(){return {};}, getElementsByTagName(){return [{parentNode:{insertBefore(){insertados++;}}}];}
      }};
      context.window=context;
      vm.createContext(context);
      for (const i of [guard,consent,gtm]) vm.runInContext(scripts[i],context);
      const excluido = cookie === 'otra=1; __Host-ss_interno=1';
      assert.equal(Boolean(context['ga-disable-G-SPRL9KR22Z']),excluido,f);
      assert.equal(insertados,excluido ? 0 : 1,f);
    }
  }
});
