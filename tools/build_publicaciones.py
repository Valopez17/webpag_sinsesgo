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
import datetime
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
    y, m, d = map(int, iso[:10].split('-'))  # acepta fecha (AAAA-MM-DD) o fecha y hora ISO 8601
    return '%d de %s de %d' % (d, MESES[m - 1], y)


def publicada(p):
    return p['estado'] == 'publicada' and p.get('fecha_publicacion')


ISO_FECHA_HORA = re.compile(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(Z|[+-]\d{2}:\d{2})')


def fecha_hora(p, campo):
    """Fechas de publicación y actualización: ISO 8601 con hora y zona horaria (AAAA-MM-DDThh:mm:ss±hh:mm),
    como piden los resultados enriquecidos de Google para datePublished y dateModified. La hora de publicación
    es la real del despliegue a producción (fecha_publicacion_fuente); nunca se inventa ni se redondea."""
    v = p.get(campo)
    assert v and ISO_FECHA_HORA.fullmatch(v), '%s debe ser ISO 8601 con hora y zona horaria (p. ej., 2026-12-12T16:12:51-06:00): %s' % (campo, p['slug'])
    return datetime.datetime.fromisoformat(v.replace('Z', '+00:00'))


for p in REG['publicaciones']:
    if p['estado'] == 'publicada':
        pub, act = fecha_hora(p, 'fecha_publicacion'), fecha_hora(p, 'fecha_actualizacion')
        assert act >= pub, 'fecha_actualizacion anterior a la publicación: ' + p['slug']
        assert p.get('fecha_publicacion_fuente'), 'indicar de dónde sale la hora de publicación (fecha_publicacion_fuente): ' + p['slug']
    elif p.get('fecha_actualizacion') and 'T' in p['fecha_actualizacion']:
        fecha_hora(p, 'fecha_actualizacion')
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
    C = D['cifras']
    url = '%s/publicaciones/%s' % (SITE, slug)

    # Franja de cifras (solo cifras con fuente en datos.json)
    CIFRAS = ('<dl class="pub-stats">'
              '<div><dt>6 jun</dt><dd>Jornada electoral federal y locales, 2027</dd></div>'
              '<div><dt>%d</dt><dd>Diputaciones federales: %d de mayoría y %d plurinominales</dd></div>'
              '<div><dt>%s</dt><dd>Cargos locales en las 32 entidades</dd></div>'
              '<div><dt>%s</dt><dd>Casillas que prevé instalar el INE</dd></div></dl>') % (
        C['diputaciones_federales']['valor'], C['diputaciones_federales']['mr'], C['diputaciones_federales']['rp'],
        num(C['cargos_locales']['valor']), num(C['casillas']['valor']))
    assert C['jornada']['valor'] == '2027-06-06'

    # Tabla por entidad (datos de entidades-mx.json + diputaciones locales del TEPJF)
    DL = D['diputaciones_locales']['valores']
    REFS = referencias(D['fuentes'])
    si = lambda b, t='Sí': '<span class="pub-yes">%s</span>' % t if b else '<span class="pub-no" aria-label="No">—</span>'
    filas, tot = [], [0, 0, 0, 0]
    orden = sorted(ENT['entidades'].items(), key=lambda kv: kv[1]['nombre'].replace('Á', 'A').replace('É', 'E'))
    for code, e in orden:
        el = e['eleccion_2027']
        dl = DL.get(code)
        assert (dl is not None) == el['congreso_local'], 'diputaciones locales sin congreso o al revés: ' + code
        tot[0] += el['gubernatura']; tot[1] += dl or 0; tot[2] += el['ayuntamientos']; tot[3] += e['distritos_federales']
        filas.append(('<tr data-nombre="%s"><th scope="row" data-v="%s"><a href="/encuestas-electorales#%s" data-ev="servicio" data-loc="pub-tabla">%s</a></th><td data-v="%d">%s</td>'
                      '<td class="n" data-v="%d">%s</td><td data-v="%d">%s</td><td class="n" data-v="%d">%d</td></tr>') % (
            esc(e['nombre']), esc(e['nombre']), e['slug'], esc(e['nombre']), el['gubernatura'], si(el['gubernatura']), dl or 0, num(dl) if dl else si(False),
            el['ayuntamientos'], si(el['ayuntamientos'], 'Alcaldías' if code == 'CDMX' else 'Sí'), e['distritos_federales'], e['distritos_federales']))
    assert tot[1] == 1098 and tot[3] == 300 and tot[0] == C['gubernaturas']['valor']
    th = lambda i, t, tipo, cls='': '<th scope="col"%s aria-sort="none"><button type="button" class="pub-sort" data-col="%d" data-tipo="%s">%s<span aria-hidden="true"></span></button></th>' % (
        (' class="%s"' % cls) if cls else '', i, tipo, t)
    TABLA = ('<details class="pub-tbl-d" id="tabla-entidades"><summary>Ver la tabla de las 32 entidades <small>Buscar y ordenar por cargos y distritos</small></summary>'
             '<div class="pub-tbl-tools"><label for="tbl-q">Buscar entidad</label><input id="tbl-q" type="search" placeholder="Ej. Jalisco" autocomplete="off" data-tbl-q>'
             '<p class="pub-tbl-n" aria-live="polite" data-tbl-n>32 entidades</p></div>'
             '<div class="pub-tbl" tabindex="0" role="region" aria-label="Tabla: qué se elige en cada entidad"><table class="pub-table" data-ordenable>'
             '<caption>Fuentes: <a href="#fuente-tepjf-cal">%s</a>; <a href="#fuente-ine-distritacion">%s</a>. Diputaciones locales: mayoría relativa más representación proporcional.</caption>' % (REFS['tepjf-cal'], REFS['ine-distritacion']) +
             '<thead><tr>' + th(0, 'Entidad', 'txt') + th(1, 'Gubernatura', 'num') + th(2, 'Diputaciones locales', 'num', 'n') + th(3, 'Ayuntamientos', 'num') + th(4, 'Distritos federales', 'num', 'n') + '</tr></thead>'
             '<tbody>%s</tbody><tfoot><tr><th scope="row">Total</th><td>%d entidades</td><td class="n">%s</td><td>%d entidades</td><td class="n">%d</td></tr></tfoot></table></div></details>') % (
        ''.join(filas), tot[0], num(tot[1]), tot[2], tot[3])

    # Bloque comercial: sección propia a ancho completo, después de todo el contenido editorial
    SERVICIOS = ('<section class="pub-svc" aria-labelledby="svc-t"><div class="wrap pub-svc-g"><div class="pub-svc-a"><span class="kicker">Para medir 2027</span>'
                 '<h2 id="svc-t">¿Necesitas datos propios de tu entidad o distrito?</h2>'
                 '<p>Esta investigación usa solo información pública. Para conocer preferencias, evaluación de gobierno o competitividad en un territorio concreto, diseñamos encuestas a la medida.</p>'
                 '<div class="ctas"><a class="btn primary" href="/#contacto" data-modal data-ev="cotiza" data-loc="pub-%s">Cotiza <i>→</i></a>%s</div></div>'
                 '<ul class="pub-svc-l"><li><a href="/encuestas-electorales" data-ev="servicio" data-loc="pub-servicios">Encuestas electorales <span aria-hidden="true">→</span></a></li>'
                 '<li><a href="/encuestas-electorales#directorio" data-ev="servicio" data-loc="pub-servicios">Directorio de las 32 entidades <span aria-hidden="true">→</span></a></li>'
                 '<li><a href="/#servicios" data-ev="servicio" data-loc="pub-servicios">Encuestas de entrada y de salida <span aria-hidden="true">→</span></a></li>'
                 '<li><a href="/#servicios" data-ev="servicio" data-loc="pub-servicios">Conteos rápidos <span aria-hidden="true">→</span></a></li></ul>'
                 '</div></section>') % (slug, wa('2027', loc='pub-' + slug))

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

    # Descargas: CSV por entidad + SVG/PNG de cada gráfica
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(['clave', 'entidad', 'gubernatura_2027', 'congreso_local_2027', 'diputaciones_locales', 'ayuntamientos_2027', 'distritos_federales'])
    for code, e in orden:
        el = e['eleccion_2027']
        w.writerow([code, e['nombre'], int(el['gubernatura']), int(el['congreso_local']), DL.get(code, 0), int(el['ayuntamientos']), e['distritos_federales']])
    open(os.path.join(root, assets_rel, 'elecciones-2027-por-entidad.csv'), 'w', encoding='utf-8', newline='').write('﻿' + buf.getvalue())
    for s in sociales:
        # SVG autónomo: título, subtítulo, gráfica y fuente, con tipografías declaradas
        inner = re.sub(r'^<svg[^>]*>', '', s['svg_descarga'])[:-6]
        vb = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', s['svg_descarga']).groups()
        cw, ch = float(vb[0]), float(vb[1])
        W, H = cw + 80, ch + 210
        alone = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d">'
                 '<rect width="100%%" height="100%%" fill="#FFFFFF"/>'
                 '<text x="40" y="66" font-family="\'Instrument Serif\',Georgia,serif" font-size="40" fill="#17212B">%s</text>'
                 '<text x="40" y="98" font-family="Manrope,Arial,sans-serif" font-size="15" fill="#3A4651">%s</text>'
                 '<g transform="translate(40 130)">%s</g>'
                 '<text x="40" y="%d" font-family="Manrope,Arial,sans-serif" font-size="12" fill="#55606B">Fuente: %s</text>'
                 '<text x="%d" y="%d" text-anchor="end" font-family="\'Instrument Serif\',Georgia,serif" font-size="16" fill="#17212B">Sin Sesgo · México, en datos · sinsesgo.com</text></svg>') % (
            W, H, W, H, esc(s['titulo']), esc(re.sub('<[^>]+>', '', s['subtitulo'])), inner, H - 36, esc(s['fuente'][:150]), W - 40, H - 36)
        open(os.path.join(root, assets_rel, s['id'] + '.svg'), 'w', encoding='utf-8').write(alone)
    ARCH = [('elecciones-2027-por-entidad.csv', 'Datos por entidad (CSV)', '32 entidades · cargos locales, congreso y distritos')]
    ARCH += [(s['id'] + '-redes.png', 'Gráfica %d para redes (PNG)' % s['n'], s['titulo']) for s in sociales if s['social']]
    files = ''.join('<li><a href="/%s%s" download data-ev="descarga" data-loc="pub-archivos"><b>%s</b><span>%s</span></a></li>' % (assets_rel, f, esc(t), esc(d)) for f, t, d in ARCH)

    autor = p['autor']['nombre']
    hoy = D['corte']
    fpub = p.get('fecha_publicacion')
    cita = 'Sin Sesgo (%s). <em>%s</em>. México, en datos. %s. Consultado el [fecha].' % (fpub[:4] if fpub else 's. f.', esc(p['titulo']), url)
    ru = REG.get('reutilizacion')
    REUSO = ''
    # Las condiciones de reutilización solo se publican aprobadas; en vista previa se muestran como propuesta
    if ru and (ru['estado'] == 'aprobada' or VISTA):
        REUSO = ('<h3 id="reutilizacion">Reutilización de gráficas y datos%s</h3>' % (' <span class="pub-draft">Propuesta pendiente de aprobación</span>' if ru['estado'] != 'aprobada' else '')
                 + ''.join('<p>%s</p>' % esc(t) for t in ru['texto']))
    METODO = ('<section class="pub-method" aria-labelledby="metodo"><h2 id="metodo">Metodología y fuentes</h2>'
              '<p>Esta investigación reúne únicamente información pública de autoridades electorales: comunicados y sesiones del INE, el Calendario Electoral Local del TEPJF, '
              'el Diario de los Debates de la Cámara de Diputados y el Diario Oficial de la Federación. No incluye encuestas, pronósticos ni datos de partidos o candidaturas.</p>'
              '<p>Cada cifra se registró con su fuente y se comprobó contra una segunda referencia cuando existe. Los totales se concilian entre sí: la suma de regidurías, '
              'sindicaturas y presidencias municipales coincide con los 17,736 cargos de ayuntamiento del Segundo Informe del INE (corte al 16 de noviembre de 2026), que actualiza la cifra de julio (19,609 cargos locales; la diferencia, 321, está en regidurías y sindicaturas y no tiene desglose oficial por entidad); la suma de diputaciones locales por congreso del TEPJF coincide con las 1,098 '
              'del INE, y los distritos por entidad coinciden con el Acuerdo INE/CG130/2023 (300 en total). El umbral de votación de la reforma se calculó como dos terceras partes de los legisladores presentes. '
              'Los porcentajes de la gráfica 2 se refieren solo a los 19,288 cargos locales; no incluyen las 500 diputaciones federales.</p>'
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
    for k, v in [kv for kv in figs.items() if not kv[0].startswith('HERO')] + [('TABLA', TABLA), ('METODO', METODO)]:
        assert '{{%s}}' % k in body, 'falta el marcador {{%s}} en articulo.html' % k
        body = body.replace('{{%s}}' % k, v)
    assert '{{' not in body, 'marcador sin resolver en ' + slug
    toc = ''.join('<li><a href="#%s">%s</a></li>' % (i, re.sub('<[^>]+>', '', t)) for i, t in re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', body) if i not in ('svc-t', 'hall-t'))

    ld = {'@context': 'https://schema.org', '@graph': [
        ORG,
        {'@type': 'Article', '@id': url + '#article', 'headline': p['titulo'], 'description': p['descripcion'], 'inLanguage': 'es-MX',
         'mainEntityOfPage': url, 'url': url, 'image': {'@type': 'ImageObject', 'url': SITE + img_social(p), 'width': 1200, 'height': 630},
         'author': {'@type': p['autor']['tipo'], 'name': autor, **({'url': SITE + '/'} if p['autor']['tipo'] == 'Organization' else {})},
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
    meta = ('<ul class="pub-meta"><li>Por <b>%s</b></li><li>%s</li><li>Fuentes consultadas al <time datetime="%s">%s</time></li><li>%d min de lectura</li>'
            '<li><a href="#descargas">Datos y gráficas descargables</a></li></ul>') % (
        esc(autor), ('Publicado el <time datetime="%s">%s</time>' % (fpub, fecha_larga(fpub))) if fpub else 'Borrador para revisión', hoy, fecha_larga(hoy), p['lectura_min'])
    page = TPL_ART
    for k, v in {'{{HEAD}}': head(p['titulo_seo'], p['descripcion'], url, SITE + img_social(p), p['imagen_alt'], ld, robots=None if publicada(p) else 'noindex, nofollow', extra=extra),
                 '{{GTM_NS}}': GTM_NS, '{{HEADER}}': H, '{{FOOTER}}': F, '{{MBAR}}': M, '{{DIALOGS}}': DG,
                 '{{CAT_URL}}': '/publicaciones#' + p['categoria'], '{{CAT}}': esc(CATS[p['categoria']]['nombre']), '{{TITULO_CORTO}}': esc(p['titulo'].split(':')[0]),
                 '{{KICKER}}': kicker(p), '{{H1}}': esc(p['titulo']), '{{DEK}}': esc(p['entradilla']), '{{META}}': meta, '{{TOC}}': toc, '{{BODY}}': body,
                 '{{HERO}}': figs['HERO'], '{{HERO_CAP}}': esc(p.get('hero_pie', '')), '{{CIFRAS}}': CIFRAS,
                 '{{SERVICIOS}}': SERVICIOS, '{{CONTINUIDAD}}': CONTINUIDAD}.items():
        assert k in page, k
        page = page.replace(k, v)
    page = page.replace('<li><a href="/publicaciones" aria-current="false">Publicaciones</a></li>', '<li><a href="/publicaciones">Publicaciones</a></li>')
    os.makedirs(os.path.join(root, 'publicaciones'), exist_ok=True)
    open(os.path.join(root, 'publicaciones', slug + '.html'), 'w', encoding='utf-8').write(page)
    print('publicaciones/%s.html' % slug, len(page), 'publicada' if publicada(p) else 'BORRADOR (noindex)')
    if publicada(p):
        sitemap_pubs.append(('/publicaciones/' + slug, p['fecha_actualizacion'][:10]))
    p['_sociales'] = sociales
    p['_hero'] = figs.get('HERO_BIBLIOTECA', figs['HERO'])
    p['_cifras'] = C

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
    Cd = d['_cifras']
    DESTACADA = ('<section class="pub-feat" aria-labelledby="ft-t" data-pub-cat="%s"><div class="pub-x">'
                 '<div><p class="tag">Investigación destacada · 001 <span class="pub-cat">%s</span>%s</p>'
                 '<h2 id="ft-t"><a href="/publicaciones/%s">%s</a></h2><p class="pub-dek">%s</p>'
                 '<a class="btn" href="/publicaciones/%s" data-ev="publicacion" data-loc="biblioteca-destacada">Leer la investigación <i>→</i></a>%s</div>'
                 '<figure class="pub-feat-v">%s</figure>'
                 '<dl class="pub-stats"><div><dt>%d</dt><dd>Gubernaturas en juego</dd></div><div><dt>%d</dt><dd>Diputaciones federales</dd></div>'
                 '<div><dt>%s</dt><dd>Cargos locales</dd></div><div><dt>32</dt><dd>Entidades con elección</dd></div></dl>'
                 '</div></section>') % (
        d['categoria'], esc(CATS[d['categoria']]['nombre']), '<span class="pub-draft">Borrador · no publicado</span>' if not publicada(d) else '',
        d['slug'], esc(d['titulo']), esc(d['entradilla']), d['slug'], ficha_meta(d),
        d['_hero'].replace('id="hero-', 'id="ft-hero-').replace('aria-labelledby="hero-', 'aria-labelledby="ft-hero-'),
        Cd['gubernaturas']['valor'], Cd['diputaciones_federales']['valor'], num(Cd['cargos_locales']['valor']))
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
