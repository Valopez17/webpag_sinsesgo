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
  assert.deepEqual(locs, ['https://sinsesgo.com/', 'https://sinsesgo.com/encuestas-electorales', 'https://sinsesgo.com/aviso-de-privacidad']);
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
  for (const f of ['wrangler.jsonc', 'src/worker.js']) {
    const diff = execSync(`git diff --stat HEAD -- ${f}`, { cwd: root }).toString().trim();
    assert.equal(diff, '', `${f} no debe modificarse`);
  }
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
