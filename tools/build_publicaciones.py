"""Genera la sección de publicaciones «México, en datos».

Uso (desde la raíz del repositorio):
  python3 tools/build_publicaciones.py                 sitio publicable: solo publicaciones con estado «publicada»
  python3 tools/build_publicaciones.py --vista-previa  incluye borradores en la biblioteca y en el inicio (para revisión)
  python3 tools/build_publicaciones.py --imagenes      además renderiza PNG para redes e imagen social (requiere Playwright + Chrome)

Entradas
  tools/publicaciones/registro.json            biblioteca: categorías y fichas de cada publicación
  tools/publicaciones/<slug>/datos.json        cifras con fuente (cada cifra lleva la clave de su fuente)
  tools/publicaciones/<slug>/figuras.py        gráficas SVG calculadas desde los datos (usa tools/pubkit.py)
  tools/publicaciones/<slug>/articulo.html     cuerpo editorial con marcadores {{fig-*}}, {{CIFRAS}}, {{TABLA}}, {{METODO}}
  (el bloque comercial y la continuidad editorial los añade la plantilla al final del contenido)
  tools/plantillas/publicacion.html, publicaciones.html
Salidas
  publicaciones.html (/publicaciones), publicaciones/<slug>.html (/publicaciones/<slug>)
  assets/publicaciones/<slug>/  SVG y CSV descargables (+ PNG e imagen social con --imagenes)
  index.html: bloque «Últimas investigaciones» entre los marcadores <!-- publicaciones:inicio/fin -->
  sitemap.xml: /publicaciones y cada publicación con estado «publicada»

Un borrador siempre se genera con noindex, una marca visible de «Borrador» y fuera del sitemap.
Después de este script, ejecutar tools/build_paginas.py si cambió la cabecera o el pie de index.html.
"""
import csv, importlib.util, io, json, os, re, sys
from datetime import date

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(root, 'tools'))
from pubkit import esc, num, fecha_corta, referencias  # noqa: E402

VISTA = '--vista-previa' in sys.argv
IMAGENES = '--imagenes' in sys.argv
SITE = 'https://sinsesgo.com'
TPL = os.path.join(root, 'tools', 'plantillas')
REG = json.load(open(os.path.join(root, 'tools/publicaciones/registro.json'), encoding='utf-8'))
ENT = json.load(open(os.path.join(root, 'assets/data/entidades-mx.json'), encoding='utf-8'))
GEO = json.load(open(os.path.join(root, 'assets/data/mx-entidades.json'), encoding='utf-8'))
CATS = {c['slug']: c for c in REG['categorias']}
MESES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre']


def fecha_larga(iso):
    y, m, d = map(int, iso.split('-'))
    return '%d de %s de %d' % (d, MESES[m - 1], y)


def publicada(p):
    return p['estado'] == 'publicada' and p.get('fecha_publicacion')


for p in REG['publicaciones']:
    assert p['categoria'] in CATS, 'categoría desconocida: ' + p['categoria']
    assert re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*', p['slug']), 'slug no válido: ' + p['slug']
    assert p['estado'] in ('borrador', 'publicada'), p['estado']
    assert p['estado'] == 'borrador' or p.get('fecha_publicacion'), 'una publicación «publicada» necesita fecha_publicacion: ' + p['slug']
    assert len(p['descripcion']) <= 160, 'descripción SEO de más de 160 caracteres: ' + p['slug']

visibles = [p for p in REG['publicaciones'] if publicada(p) or VISTA]
visibles.sort(key=lambda p: p.get('fecha_publicacion') or p['fecha_actualizacion'], reverse=True)

# ---- Cabecera, pie, barra móvil y ventanas de cotización: se toman de index.html (una sola fuente) ----
idx = open(os.path.join(root, 'index.html'), encoding='utf-8').read()
cut = lambda a, b, s=idx: s[s.index(a):s.index(b, s.index(a)) + len(b)]
HEAD_TAGS = cut('<!-- Consentimiento', '<!-- End Google Tag Manager -->')
GTM_NS = cut('<!-- Google Tag Manager (noscript) -->', '<!-- End Google Tag Manager (noscript) -->')
header, footer = cut('<header>', '</header>'), cut('<footer>', '</footer>')
mbar = idx[idx.index('<!-- Barra fija'):idx.index('</aside>', idx.index('<!-- Barra fija')) + 8]
dialogs = idx[idx.index('<dialog class="mdl"'):idx.rindex('</dialog>') + 9]


def fix(s, code):
    s = s.replace('href="#inicio"', 'href="/"').replace('src="assets/', 'src="/assets/').replace('srcset="assets/', 'srcset="/assets/')
    for a in ['#servicios', '#nosotros', '#metodologia', '#contacto']:
        s = s.replace('href="' + a + '"', 'href="/' + a + '"')
    return s.replace('%5BWEB-', '%5B' + code + '-')


def chrome(code, actual):
    h = fix(header, code).replace('<header>', '<header class="solid">', 1)
    h = h.replace('<li><a href="/publicaciones">Publicaciones</a></li>', '<li><a href="/publicaciones" aria-current="%s">Publicaciones</a></li>' % actual, 1)
    return h, fix(footer, code), fix(mbar, code), dialogs


IC = re.search(r'<svg class="wa-ic".*?</svg>', idx).group(0)


def wa(code, texto='Hola%2C%20quiero%20cotizar%20una%20encuesta%20electoral.', loc='pub'):
    return ('<a class="btn wa" href="https://wa.me/971528903027?text=%s%%20%%5BPUB-%s%%5D" rel="noopener" target="_blank" data-ev="whatsapp" data-loc="%s">%sWhatsApp</a>'
            % (texto, code, loc, IC))


BLOQUES_COMERCIALES = {
    'electoral': {
        'kicker': 'Para medir 2027', 'titulo': '¿Necesitas datos propios de tu entidad o distrito?',
        'texto': 'Esta investigación usa solo información pública. Para conocer preferencias, evaluación de gobierno o competitividad en un territorio concreto, diseñamos encuestas a la medida.',
        'servicio': None, 'wa_texto': 'Hola%2C%20quiero%20cotizar%20una%20encuesta%20electoral.', 'wa_codigo': '2027',
        'enlaces': [('/encuestas-electorales', 'Encuestas electorales'), ('/encuestas-electorales#directorio', 'Directorio de las 32 entidades'),
                    ('/#servicios', 'Encuestas de entrada y de salida'), ('/#servicios', 'Conteos rápidos')]},
    'mercados': {
        'kicker': 'Para decidir con datos', 'titulo': '¿Necesitas conocer a tus clientes o a tu mercado?',
        'texto': 'Esta investigación usa solo información pública. Para medir tu mercado, tu marca o la experiencia de tus clientes en un territorio o segmento concreto, diseñamos estudios a la medida.',
        'servicio': 'Investigación de mercados', 'wa_texto': 'Hola%2C%20quiero%20cotizar%20una%20investigaci%C3%B3n%20de%20mercados.', 'wa_codigo': 'IM',
        'enlaces': [('/investigacion-de-mercados#estudios-de-mercado', 'Estudios de mercado'),
                    ('/investigacion-de-mercados#perfil-del-consumidor', 'Perfil del consumidor'),
                    ('/investigacion-de-mercados#satisfaccion-del-cliente', 'Satisfacción del cliente'),
                    ('/investigacion-de-mercados#levantamiento-de-encuestas', 'Levantamiento de encuestas')]},
}


def tipo_bloque(p):
    t = p.get('bloque_comercial') or ('mercados' if p['categoria'] == 'mercados' else 'electoral')
    assert t in BLOQUES_COMERCIALES, 'bloque_comercial no válido: %s (%s)' % (t, p['slug'])
    return t


def servicios(p):
    b = BLOQUES_COMERCIALES[tipo_bloque(p)]
    serv = (' data-servicio="%s"' % esc(b['servicio'])) if b['servicio'] else ''
    lis = ''.join('<li><a href="%s" data-ev="servicio" data-loc="pub-servicios">%s <span aria-hidden="true">→</span></a></li>' % (u, esc(t)) for u, t in b['enlaces'])
    return ('<section class="pub-svc" aria-labelledby="svc-t"><div class="wrap pub-svc-g"><div class="pub-svc-a"><span class="kicker">%s</span>'
            '<h2 id="svc-t">%s</h2><p>%s</p>'
            '<div class="ctas"><a class="btn primary" href="/#contacto" data-modal%s data-ev="cotiza" data-loc="pub-%s">Cotiza <i>→</i></a>%s</div></div>'
            '<ul class="pub-svc-l">%s</ul></div></section>') % (
        esc(b['kicker']), esc(b['titulo']), esc(b['texto']), serv, p['slug'], wa(b['wa_codigo'], texto=b['wa_texto'], loc='pub-' + p['slug']), lis)


def head(titulo, desc, canon, og_img, og_alt, ld, og_type='article', robots=None, extra=''):
    return ('<!DOCTYPE html>\n<html lang="es-MX">\n<head>\n<meta charset="utf-8">\n' + HEAD_TAGS + '\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
            '<title>%s</title>\n<meta name="description" content="%s">\n<link rel="canonical" href="%s">\n'
            '%s<meta name="theme-color" content="#17212B">\n'
            '<meta property="og:type" content="%s">\n<meta property="og:site_name" content="Sin Sesgo">\n<meta property="og:locale" content="es_MX">\n'
            '<meta property="og:url" content="%s">\n<meta property="og:title" content="%s">\n<meta property="og:description" content="%s">\n'
            '<meta property="og:image" content="%s">\n<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n'
            '<meta property="og:image:alt" content="%s">\n%s'
            '<meta name="twitter:card" content="summary_large_image">\n<meta name="twitter:title" content="%s">\n<meta name="twitter:description" content="%s">\n'
            '<meta name="twitter:image" content="%s">\n<meta name="twitter:image:alt" content="%s">\n'
            '<script type="application/ld+json">\n%s\n</script>\n'
            '<link rel="icon" type="image/png" href="/assets/img/favicon.png">\n<link rel="icon" href="/favicon.ico" sizes="48x48">\n'
            '<link rel="apple-touch-icon" href="/assets/img/apple-touch-icon.png">\n'
            '<link rel="preconnect" href="https://fonts.googleapis.com">\n<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
            '<link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Inter+Tight:wght@400;500&family=Manrope:wght@400;500;700;800&display=swap" rel="stylesheet">\n'
            '<script>document.documentElement.classList.add("js");setTimeout(function(){if(!window.__ss)document.documentElement.classList.remove("js")},3000)</script>\n'
            '<link rel="stylesheet" href="/assets/css/styles.css">\n<link rel="stylesheet" href="/assets/css/publicaciones.css">\n</head>\n') % (
        esc(titulo), esc(desc), canon, ('<meta name="robots" content="%s">\n' % robots) if robots else '', og_type, canon, esc(titulo), esc(desc),
        og_img, esc(og_alt), extra, esc(titulo), esc(desc), og_img, esc(og_alt), json.dumps(ld, ensure_ascii=False, indent=1))


ORG = {'@type': 'Organization', '@id': SITE + '/#organization', 'name': 'Sin Sesgo', 'legalName': 'Sin Sesgo Consulting, S.C.', 'url': SITE + '/',
       'logo': {'@type': 'ImageObject', 'url': SITE + '/assets/img/logo-ink.png', 'width': 1882, 'height': 648}}


def ficha_meta(p, cls='pub-meta'):
    f = p.get('fecha_publicacion')
    fecha = ('<time datetime="%s">%s</time>' % (f, fecha_larga(f))) if f else 'Sin publicar'
    return '<ul class="%s"><li>%s</li><li>%d min de lectura</li></ul>' % (cls, fecha, p['lectura_min'])


def kicker(p, enlace=True, borrador=True):
    c = CATS[p['categoria']]
    cat = ('<a class="pub-cat" href="/publicaciones#%s">%s</a>' % (c['slug'], esc(c['nombre']))) if enlace else '<span class="pub-cat">%s</span>' % esc(c['nombre'])
    d = '<span class="pub-draft">Borrador · no publicado</span>' if (borrador and not publicada(p)) else ''
    return '<p class="pub-k"><span class="serie">México, en datos</span>%s%s</p>' % (cat, d)


def autores(p):
    """Autoría de una publicación: un objeto o una lista de objetos {tipo, nombre, foto?}."""
    a = p['autor']
    return a if isinstance(a, list) else [a]


def firma(p):
    """Firma del artículo (encima del cuerpo): fotos, «Por …», fecha y botones de «me gusta» y compartir.
    Los contadores los carga publicaciones.js desde /api/reacciones; sin JavaScript solo se ve la firma."""
    A = autores(p)
    fotos = ''.join(('<picture><source type="image/webp" srcset="/assets/img/autores/{f}-96.webp 1x, /assets/img/autores/{f}-192.webp 2x">'
                     '<img src="/assets/img/autores/{f}-96.jpg" srcset="/assets/img/autores/{f}-192.jpg 2x" width="56" height="56" alt="" decoding="async"></picture>').format(f=a['foto'])
                    for a in A if a.get('foto'))
    nombres = [esc(a['nombre']) for a in A]
    quien = nombres[0] if len(nombres) == 1 else ', '.join(nombres[:-1]) + ' y ' + nombres[-1]
    f = p.get('fecha_publicacion')
    fecha = ('<time datetime="%s">%s</time>' % (f, fecha_larga(f))) if publicada(p) else 'Borrador para revisión'
    corazon = ('<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M12 20.3 4.4 13a4.9 4.9 0 0 1 0-7 4.8 4.8 0 0 1 6.9 0l.7.7.7-.7a4.8 4.8 0 0 1 6.9 0 '
               '4.9 4.9 0 0 1 0 7z"/></svg>')
    compartir = ('<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><circle cx="18" cy="5.5" r="2.6"/><circle cx="6" cy="12" r="2.6"/><circle cx="18" cy="18.5" r="2.6"/>'
                 '<path d="m8.3 10.8 7.4-4.1M8.3 13.2l7.4 4.1"/></svg>')
    return ('<div class="firma" data-firma="%s">'
            '<div class="firma-a">%s<p><span class="firma-por">Por %s</span><span class="firma-fecha">%s</span></p></div>'
            '<div class="firma-acc">'
            '<button type="button" class="firma-b is-like" data-firma-like aria-pressed="false">%s<span class="firma-vh">Me gusta</span><span class="firma-n" data-firma-n="likes" hidden></span></button>'
            '<button type="button" class="firma-b" data-firma-share>%s<span class="firma-vh">Compartir</span><span class="firma-n" data-firma-n="shares" hidden></span></button>'
            '<span class="firma-msg" role="status" aria-live="polite"></span>'
            '</div></div>') % (esc(p['slug']), ('<span class="firma-fotos">%s</span>' % fotos) if fotos else '', quien, fecha, corazon, compartir)


def img_social(p):
    return '/assets/publicaciones/%s/portada.jpg' % p['slug']


# ======================================================================= artículos
TPL_ART = open(os.path.join(TPL, 'publicacion.html'), encoding='utf-8').read()
sitemap_pubs = []
def tarjeta(p, h='h2'):
    return ('<li data-pub-cat="%s"><a class="pub-card" href="/publicaciones/%s"><img src="%s" alt="" width="1200" height="630" loading="lazy">'
            '%s<%s>%s</%s><p>%s</p>%s</a></li>') % (p['categoria'], p['slug'], img_social(p), kicker(p, enlace=False), h, esc(p['titulo']), h, esc(p['resumen_tarjeta']), ficha_meta(p))


for p in REG['publicaciones']:
    slug = p['slug']
    base = os.path.join(root, 'tools/publicaciones', slug)
    D = json.load(open(os.path.join(base, 'datos.json'), encoding='utf-8'))
    spec = importlib.util.spec_from_file_location('fig_' + slug.replace('-', '_'), os.path.join(base, 'figuras.py'))
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    assets_rel = 'assets/publicaciones/%s/' % slug
    os.makedirs(os.path.join(root, assets_rel), exist_ok=True)
    figs, sociales = mod.construir({'datos': D, 'entidades': ENT, 'geo': GEO, 'assets_url': '/' + assets_rel})
    fuentes = D['fuentes']
    url = '%s/publicaciones/%s' % (SITE, slug)

    # Bloques propios de cada publicación (cifras del encabezado, tablas, descargas, texto de metodología...):
    # los define su módulo en bloques(ctx); la plantilla solo los coloca
    REFS = referencias(D['fuentes'])
    B = mod.bloques({'datos': D, 'entidades': ENT, 'refs': REFS, 'fecha_larga': fecha_larga, 'slug': slug, 'base': base,
                     'assets_url': '/' + assets_rel, 'vista': VISTA}) if hasattr(mod, 'bloques') else {}
    CIFRAS = B.get('cifras', '')
    MARCADORES = B.get('marcadores', {})

    # Bloque comercial: sección propia a ancho completo, después de todo el contenido editorial.
    # Se adapta a la temática: registro.json → "bloque_comercial" ("electoral" | "mercados"); si no se indica,
    # se deduce de la categoría (mercados → mercados; electoral y economía y sociedad → electoral).
    SERVICIOS = servicios(p)
    # Continuidad editorial: investigaciones relacionadas reales (misma categoría primero) o, si no hay, solo la biblioteca
    rel = sorted([q for q in visibles if q is not p and publicada(q)], key=lambda q: q.get('fecha_publicacion') or '', reverse=True)
    rel = sorted(rel, key=lambda q: q['categoria'] != p['categoria'])[:3]  # orden estable: misma categoría primero, luego las más recientes
    if rel:
        CONTINUIDAD = ('<section class="pub-next" aria-labelledby="next-t"><div class="wrap"><div class="pub-next-h"><div><p class="kicker">México, en datos</p>'
                       '<h2 id="next-t">Sigue explorando</h2></div><a class="pub-next-a" href="/publicaciones" data-ev="biblioteca" data-loc="pub-continuidad">Ver todas las investigaciones <span aria-hidden="true">→</span></a></div>'
                       '<ul class="pub-list">%s</ul></div></section>') % ''.join(tarjeta(q, 'h3') for q in rel)
    else:
        CONTINUIDAD = ('<section class="pub-next" aria-labelledby="next-t"><div class="wrap"><div class="pub-next-h"><div><p class="kicker">México, en datos</p>'
                       '<h2 id="next-t">Sigue explorando</h2><p>La biblioteca reúne las investigaciones de la serie, con sus datos y gráficas descargables.</p></div>'
                       '<a class="pub-next-a" href="/publicaciones" data-ev="biblioteca" data-loc="pub-continuidad">Ir a la biblioteca <span aria-hidden="true">→</span></a></div></div></section>')

    # Descargas: archivos propios de la publicación (CSV, bases) + SVG/PNG de cada gráfica
    for nombre, contenido in B.get('archivos', []):
        modo = 'wb' if isinstance(contenido, bytes) else 'w'
        with open(os.path.join(root, assets_rel, nombre), modo, **({} if modo == 'wb' else {'encoding': 'utf-8', 'newline': ''})) as fh:
            fh.write(contenido)
    for s in sociales:
        # SVG autónomo: título, subtítulo, gráfica y fuente, con tipografías declaradas
        inner = re.sub(r'^<svg[^>]*>', '', s['svg_descarga'])[:-6]
        vb = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', s['svg_descarga']).groups()
        cw, ch = float(vb[0]), float(vb[1])
        W, H = cw + 80, ch + 210
        alone = ('<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 %d %d" width="%d" height="%d">'
                 '<rect width="100%%" height="100%%" fill="#FFFFFF"/>'
                 '<text x="40" y="66" font-family="\'Instrument Serif\',Georgia,serif" font-size="40" fill="#17212B">%s</text>'
                 '<text x="40" y="98" font-family="Manrope,Arial,sans-serif" font-size="15" fill="#3A4651">%s</text>'
                 '<g transform="translate(40 130)">%s</g>'
                 # pie: «Fuente: … · sinsesgo.com», con el dominio en negritas y enlazado (requisito permanente, dic 2026)
                 '<text x="40" y="%d" font-family="Manrope,Arial,sans-serif" font-size="13" fill="#3A4651">Fuente: %s · '
                 '<a href="https://sinsesgo.com" xlink:href="https://sinsesgo.com"><tspan font-weight="800" fill="#17212B">sinsesgo.com</tspan></a></text>'
                 '<text x="%d" y="%d" text-anchor="end" font-family="\'Instrument Serif\',Georgia,serif" font-size="16" fill="#17212B">Sin Sesgo · México, en datos</text></svg>') % (
            W, H, W, H, esc(s['titulo']), esc(re.sub('<[^>]+>', '', s['subtitulo'])), inner, H - 58, esc(s['fuente'][:150]), W - 40, H - 30)
        open(os.path.join(root, assets_rel, s['id'] + '.svg'), 'w', encoding='utf-8').write(alone)
    ARCH = list(B.get('descargas', []))
    ARCH += [(s['id'] + '-redes.png', 'Gráfica %d para redes (PNG)' % s['n'], s['titulo']) for s in sociales if s['social']]
    files = ''.join('<li><a href="/%s%s" download data-ev="descarga" data-loc="pub-archivos"><b>%s</b><span>%s</span></a></li>' % (assets_rel, f, esc(t), esc(d)) for f, t, d in ARCH)

    autor = ' y '.join(a['nombre'] for a in autores(p))
    hoy = D['corte']
    fpub = p.get('fecha_publicacion')
    cita = 'Sin Sesgo (%s). <em>%s</em>. México, en datos. %s. Consultado el [fecha].' % (fpub[:4] if fpub else 's. f.', esc(p['titulo']), url)
    ru = REG.get('reutilizacion')
    REUSO = ''
    # Las condiciones de reutilización solo se publican aprobadas; en vista previa se muestran como propuesta
    if ru and (ru['estado'] == 'aprobada' or VISTA):
        REUSO = ('<h3 id="reutilizacion">Reutilización de gráficas y datos%s</h3>' % (' <span class="pub-draft">Propuesta pendiente de aprobación</span>' if ru['estado'] != 'aprobada' else '')
                 + ''.join('<p>%s</p>' % esc(t) for t in ru['texto']))
    METODO = ('<section class="pub-method" aria-labelledby="metodo"><h2 id="metodo">Metodología y fuentes</h2>' + B['metodo'].replace('%', '%%') +
              '<p>Fuentes consultadas al %s. Cuando una fuente oficial tiene su propia fecha de corte, se indica junto a ella. Si una autoridad actualiza una cifra, corregiremos esta página e indicaremos el cambio y su fecha.</p>'
              '<h3 id="fuentes">Fuentes</h3><ol class="pub-src-l">%s</ol>'
              '<h3 id="descargas">Descargas</h3><ul class="pub-files">%s</ul>'
              '<h3>Cómo citar</h3><p class="pub-cite">%s</p>' + REUSO +
              '<ul class="pub-tags" aria-label="Temas">%s</ul></section>') % (
        fecha_larga(hoy),
        ''.join(('<li id="fuente-%s"><b class="pub-src-k">%s</b> <a href="%s" rel="noopener" target="_blank">%s</a>'
                 '<span class="pub-src-d"><span>Publicación: %s</span>%s<span>Consulta de Sin Sesgo: %s</span></span></li>') % (
            f['id'], esc(REFS[f['id']]), esc(f['url']), esc(f['titulo']), fecha_larga(f['fecha']) if len(f['fecha']) == 10 else f['fecha'],
            ('<span class="is-corte">Corte de la fuente: %s</span>' % fecha_larga(f['corte'])) if f.get('corte') else '', fecha_larga(f['consultado'])) for f in fuentes),
        files, cita, ''.join('<li>%s</li>' % esc(t) for t in p['etiquetas']))

    body = open(os.path.join(base, 'articulo.html'), encoding='utf-8').read()
    body = re.sub(r'^<!--.*?-->\s*', '', body, flags=re.S)
    for k, v in [kv for kv in figs.items() if not kv[0].startswith('HERO')] + list(MARCADORES.items()) + [('METODO', METODO)]:
        assert '{{%s}}' % k in body, 'falta el marcador {{%s}} en articulo.html' % k
        body = body.replace('{{%s}}' % k, v)
    assert '{{' not in body, 'marcador sin resolver en ' + slug
    toc = ''.join('<li><a href="#%s">%s</a></li>' % (i, re.sub('<[^>]+>', '', t)) for i, t in re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', body) if i not in ('svc-t', 'hall-t'))

    ld = {'@context': 'https://schema.org', '@graph': [
        ORG,
        {'@type': 'Article', '@id': url + '#article', 'headline': p['titulo'], 'description': p['descripcion'], 'inLanguage': 'es-MX',
         'mainEntityOfPage': url, 'url': url, 'image': {'@type': 'ImageObject', 'url': SITE + img_social(p), 'width': 1200, 'height': 630},
         'author': [{'@type': a['tipo'], 'name': a['nombre'], **({'url': SITE + '/'} if a['tipo'] == 'Organization' else {}),
                     **({'image': SITE + '/assets/img/autores/%s-192.jpg' % a['foto']} if a.get('foto') else {})} for a in autores(p)],
         'publisher': {'@id': SITE + '/#organization'}, 'articleSection': CATS[p['categoria']]['nombre'], 'keywords': ', '.join(p['etiquetas']),
         'isPartOf': {'@type': 'CreativeWorkSeries', 'name': REG['serie'], 'url': SITE + '/publicaciones'},
         'isAccessibleForFree': True, 'citation': [f['url'] for f in fuentes],
         **({'datePublished': fpub, 'dateModified': p['fecha_actualizacion']} if fpub else {})},
        {'@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'Inicio', 'item': SITE + '/'},
            {'@type': 'ListItem', 'position': 2, 'name': 'Publicaciones', 'item': SITE + '/publicaciones'},
            {'@type': 'ListItem', 'position': 3, 'name': p['titulo'], 'item': url}]}]}
    extra = ''
    if fpub:
        extra = '<meta property="article:published_time" content="%s">\n<meta property="article:modified_time" content="%s">\n<meta property="article:section" content="%s">\n' % (
            fpub, p['fecha_actualizacion'], CATS[p['categoria']]['nombre'])
    H, F, M, DG = chrome('PUB', 'false')
    # Autoría y fecha de publicación van en la firma, encima del cuerpo del artículo
    meta = ('<ul class="pub-meta"><li>Fuentes consultadas al <time datetime="%s">%s</time></li><li>%d min de lectura</li>'
            '<li><a href="#descargas">Datos y gráficas descargables</a></li></ul>') % (hoy, fecha_larga(hoy), p['lectura_min'])
    page = TPL_ART
    for k, v in {'{{HEAD}}': head(p['titulo_seo'], p['descripcion'], url, SITE + img_social(p), p['imagen_alt'], ld, robots=None if publicada(p) else 'noindex, nofollow', extra=extra),
                 '{{GTM_NS}}': GTM_NS, '{{HEADER}}': H, '{{FOOTER}}': F, '{{MBAR}}': M, '{{DIALOGS}}': DG,
                 '{{CAT_URL}}': '/publicaciones#' + p['categoria'], '{{CAT}}': esc(CATS[p['categoria']]['nombre']), '{{TITULO_CORTO}}': esc(p['titulo'].split(':')[0]),
                 '{{KICKER}}': kicker(p), '{{H1}}': esc(p['titulo']), '{{DEK}}': esc(p['entradilla']), '{{META}}': meta, '{{TOC}}': toc, '{{FIRMA}}': firma(p), '{{BODY}}': body,
                 '{{HERO}}': figs.get('HERO', ''), '{{HERO_CAP}}': esc(p.get('hero_pie', '')), '{{CIFRAS}}': CIFRAS,
                 '{{SERVICIOS}}': SERVICIOS, '{{CONTINUIDAD}}': CONTINUIDAD}.items():
        assert k in page, k
        page = page.replace(k, v)
    page = page.replace('<li><a href="/publicaciones" aria-current="false">Publicaciones</a></li>', '<li><a href="/publicaciones">Publicaciones</a></li>')
    if not figs.get('HERO'):
        page = page.replace('<figure class="pub-hero-v"><figcaption></figcaption></figure>', '')
    if not figs.get('HERO') and not CIFRAS:
        # sin visualización ni cifras en el encabezado (la protagonista está en el cuerpo): solo la columna del titular
        page = page.replace('   <div class="pub-hero-d"></div>\n', '').replace('<div class="pub-hero-g">', '<div class="pub-hero-g is-solo">', 1)
    os.makedirs(os.path.join(root, 'publicaciones'), exist_ok=True)
    open(os.path.join(root, 'publicaciones', slug + '.html'), 'w', encoding='utf-8').write(page)
    print('publicaciones/%s.html' % slug, len(page), 'publicada' if publicada(p) else 'BORRADOR (noindex)')
    if publicada(p):
        sitemap_pubs.append(('/publicaciones/' + slug, p['fecha_actualizacion']))
    p['_sociales'] = sociales
    p['_hero'] = figs.get('HERO_BIBLIOTECA', figs.get('HERO', ''))
    if p.get('portada'):
        # investigación con color de portada propio: la biblioteca la presenta con esa misma portada
        p['_hero'] = '<img class="pub-feat-img" src="%s" alt="%s" width="1200" height="630">' % (img_social(p), esc(p['imagen_alt']))
    p['_destacada'] = B.get('destacada', '')

    # Imágenes: PNG 1080×1350 por gráfica y portada 1200×630, renderizadas con Chrome a partir de HTML
    if IMAGENES:
        sys.path.insert(0, os.path.join(root, 'tools'))
        import render_imagenes
        render_imagenes.render(root, p, sociales, assets_rel, CATS, figs)

# ======================================================================= biblioteca /publicaciones
TPL_LIB = open(os.path.join(TPL, 'publicaciones.html'), encoding='utf-8').read()
cuenta = {c: sum(1 for p in visibles if p['categoria'] == c) for c in CATS}


# Destacada: la publicación más reciente, a ancho completo, con titular y visualización protagonista
DESTACADA = ''
if visibles:
    d = visibles[0]
    DESTACADA = ('<section class="pub-feat" aria-labelledby="ft-t" data-pub-cat="%s"><div class="pub-x">'
                 '<div><p class="tag">Investigación destacada · %s <span class="pub-cat">%s</span>%s</p>'
                 '<h2 id="ft-t"><a href="/publicaciones/%s">%s</a></h2><p class="pub-dek">%s</p>'
                 '<a class="btn" href="/publicaciones/%s" data-ev="publicacion" data-loc="biblioteca-destacada">Leer la investigación <i>→</i></a>%s</div>'
                 '<figure class="pub-feat-v">%s</figure>%s'
                 '</div></section>') % (
        d['categoria'], d.get('numero', '001'), esc(CATS[d['categoria']]['nombre']), '<span class="pub-draft">Borrador · no publicado</span>' if not publicada(d) else '',
        d['slug'], esc(d['titulo']), esc(d['entradilla']), d['slug'], ficha_meta(d),
        d['_hero'].replace('id="hero-', 'id="ft-hero-').replace('aria-labelledby="hero-', 'aria-labelledby="ft-hero-'), d['_destacada'])
# Más investigaciones: solo si existen; el filtro aparece solo con dos o más categorías con contenido
resto = visibles[1:]
MAS = ''
if resto:
    con = [c for c in CATS if any(p['categoria'] == c for p in resto)]
    filtro = ''
    if len(con) >= 2:
        filtro = '<div class="pub-filt" data-pub-filtro role="group" aria-label="Filtrar por categoría"><button type="button" data-cat="todas" aria-pressed="true">Todas <small>%d</small></button>%s</div>' % (
            len(resto), ''.join('<button type="button" data-cat="%s" aria-pressed="false">%s <small>%d</small></button>' % (c, esc(CATS[c]['nombre']), sum(1 for p in resto if p['categoria'] == c)) for c in con))
    MAS = '<section class="pub-more" aria-labelledby="mas-t"><div class="pub-x"><h2 id="mas-t" class="kicker">Más investigaciones</h2>%s<ul class="pub-list">%s</ul></div></section>' % (
        filtro, ''.join(tarjeta(p, 'h3') for p in resto))
if not visibles:
    MAS = '<section class="pub-more"><div class="pub-x"><p class="pub-dek">Muy pronto publicaremos aquí nuestra primera investigación.</p></div></section>'
pubs_ld = [p for p in visibles if publicada(p)]
lib_url = SITE + '/publicaciones'
lib_desc = 'Investigaciones de Sin Sesgo sobre elecciones, mercados, economía y sociedad en México: datos oficiales, gráficas originales y metodología abierta.'
lib_ld = {'@context': 'https://schema.org', '@graph': [
    ORG,
    {'@type': 'CollectionPage', '@id': lib_url + '#page', 'url': lib_url, 'name': 'Publicaciones · México, en datos', 'description': lib_desc, 'inLanguage': 'es-MX',
     'isPartOf': {'@id': SITE + '/#website'}, 'publisher': {'@id': SITE + '/#organization'},
     **({'mainEntity': {'@type': 'ItemList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'url': '%s/publicaciones/%s' % (SITE, p['slug']), 'name': p['titulo']} for i, p in enumerate(pubs_ld)]}} if pubs_ld else {})},
    {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': 'Inicio', 'item': SITE + '/'}, {'@type': 'ListItem', 'position': 2, 'name': 'Publicaciones', 'item': lib_url}]}]}
H, F, M, DG = chrome('PUB', 'page')
og_lib = SITE + (img_social(visibles[0]) if visibles else '/assets/img/og-sin-sesgo.jpg')
page = TPL_LIB
for k, v in {'{{HEAD}}': head('Publicaciones: México, en datos | Sin Sesgo', lib_desc, lib_url, og_lib, 'México, en datos: investigaciones de Sin Sesgo', lib_ld, og_type='website'),
             '{{GTM_NS}}': GTM_NS, '{{HEADER}}': H, '{{FOOTER}}': F, '{{MBAR}}': M, '{{DIALOGS}}': DG, '{{DESTACADA}}': DESTACADA, '{{MAS}}': MAS,
             '{{SERIE}}': esc(REG['descripcion_serie'])}.items():
    assert k in page, k
    page = page.replace(k, v)
open(os.path.join(root, 'publicaciones.html'), 'w', encoding='utf-8').write(page)
print('publicaciones.html', len(page), '%d en la biblioteca' % len(visibles))

# ======================================================================= bloque del inicio
A, B = '<!-- publicaciones:inicio -->', '<!-- publicaciones:fin -->'
assert A in idx and B in idx, 'faltan los marcadores del bloque de publicaciones en index.html'
if visibles:
    items = ''.join(('<li><a href="/publicaciones/%s" data-ev="publicacion" data-loc="inicio-publicaciones"><div>%s<h3>%s</h3><p>%s</p></div>'
                     '<img src="%s" alt="" width="1200" height="630" loading="lazy"></a></li>') % (
        p['slug'], kicker(p, enlace=False, borrador=True).replace('</p>', ('<span>%s</span></p>' % fecha_corta(p['fecha_publicacion'])) if p.get('fecha_publicacion') else '</p>'), esc(p['titulo']), esc(p['resumen_tarjeta']), img_social(p)) for p in visibles[:3])
    bloque = ('\n<section class="pubs-home" id="publicaciones" aria-labelledby="pb-t">\n <div class="wrap grid">\n'
              '  <div class="ph-h"><span class="kicker" data-r>México, en datos</span><h2 data-split id="pb-t">Últimas investigaciones</h2>'
              '<p class="ph-all" data-r><a class="btn" href="/publicaciones">Ver todas las publicaciones <i>→</i></a></p></div>\n'
              '  <ul class="ph-l" data-stagger>%s</ul>\n </div>\n</section>\n') % items
else:
    bloque = '\n'
new = idx[:idx.index(A) + len(A)] + bloque + idx[idx.index(B):]
open(os.path.join(root, 'index.html'), 'w', encoding='utf-8').write(new)
print('index.html: bloque de publicaciones con %d elemento(s)' % min(3, len(visibles)))

# ======================================================================= sitemap
sm_path = os.path.join(root, 'sitemap.xml')
sm = open(sm_path, encoding='utf-8').read()
sm = re.sub(r'\s*<url>\s*<loc>https://sinsesgo\.com/publicaciones[^<]*</loc>.*?</url>', '', sm, flags=re.S)
entradas = []
if sitemap_pubs:
    ultima = max(d for _, d in sitemap_pubs)
    entradas.append(('/publicaciones', ultima))
    entradas += sitemap_pubs
xml = ''.join('\n  <url>\n    <loc>%s%s</loc>\n    <lastmod>%s</lastmod>\n  </url>' % (SITE, u, d) for u, d in entradas)
sm = sm.replace('\n</urlset>', xml + '\n</urlset>')
open(sm_path, 'w', encoding='utf-8').write(sm)
print('sitemap.xml: %d URL de publicaciones' % len(entradas))
