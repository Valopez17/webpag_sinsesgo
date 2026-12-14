"""Genera las páginas que comparten cabecera, pie, barra móvil y ventana de cotización con index.html.

Uso:  python3 tools/build_paginas.py            (desde la raíz del repositorio)

- encuestas-electorales.html  ← tools/plantillas/encuestas-electorales.html
- 404.html                    ← tools/plantillas/404.html
- investigacion-de-mercados.html ← tools/plantillas/investigacion-de-mercados.html + tools/mercados.py
El mapa por entidad se prerenderiza en el HTML con assets/js/tilemap.js (Node) a partir de
assets/data/mx-entidades.json y assets/data/mapa-encuestas-electorales.json.
"""
import json, os, re, subprocess, sys
root = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TPL = os.path.join(root, 'tools', 'plantillas')
idx = open(root + '/index.html', encoding='utf-8').read()
header = idx[idx.index('<header>'):idx.index('</header>') + 9]
footer = idx[idx.index('<footer>'):idx.index('</footer>') + 9]
mstart = idx.index('<!-- Barra fija')
mbar = idx[mstart:idx.index('</aside>', mstart) + 8]
dialogs = idx[idx.index('<dialog class="mdl"'):idx.rindex('</dialog>') + 9]


def fix(s):
    s = s.replace('href="#inicio"', 'href="/"').replace('src="assets/', 'src="/assets/').replace('srcset="assets/', 'srcset="/assets/')
    for a in ['#servicios', '#nosotros', '#metodologia']:
        s = s.replace('href="' + a + '"', 'href="/' + a + '"')
    return s.replace('%5BWEB-', '%5BEE-')


header, footer, mbar, dialogs = map(fix, (header, footer, mbar, dialogs))
IC = re.search(r'<svg class="wa-ic".*?</svg>', idx).group(0)
WA = 'https://wa.me/971528903027?text=Hola%2C%20quiero%20cotizar%20una%20encuesta%20electoral.%20%5BEE-CODE%5D'


def wa(code, cls='btn wa'):
    return ('<a class="' + cls + '" href="' + WA.replace('CODE', code) + '" rel="noopener" target="_blank" data-ev="whatsapp" data-loc="ee-'
            + code.lower() + '">' + IC + 'WhatsApp</a>')


def cot(loc, cls='btn solid'):
    return '<a class="' + cls + '" href="/#contacto" data-modal data-ev="cotiza" data-loc="ee-' + loc + '">Cotiza <i>→</i></a>'


faq = [("¿Cuánto cuesta una encuesta electoral?", "Cada estudio se cotiza según su cobertura, tamaño de muestra, modalidad y plazo. Cuéntanos qué necesitas medir y te enviamos una propuesta detallada."),
       ("¿Qué tamaño de muestra necesito?", "El que te dé la precisión suficiente para tu decisión. Si quieres comparar zonas o segmentos, la muestra debe crecer. Lo definimos contigo en el diseño."),
       ("¿Presencial o telefónica?", "La presencial llega mejor a zonas con poca cobertura telefónica y permite usar boleta simulada; la telefónica es más rápida. Recomendamos según el territorio y el objetivo."),
       ("¿Hacen encuestas para definir candidaturas?", "Sí. Medimos conocimiento, opinión y competitividad de aspirantes frente a distintos rivales."),
       ("¿Los resultados son confidenciales?", "Sí. El estudio es tuyo: no publicamos resultados ni mencionamos a quien nos contrata sin autorización."),
       ("¿Puedo publicar los resultados?", "Sí. Publicar una encuesta electoral implica obligaciones ante la autoridad electoral, como entregar el estudio completo y respetar la veda. Te acompañamos en el proceso."),
       ("¿En qué se diferencia de una encuesta de salida?", "La encuesta electoral mide preferencias antes de la elección; la de salida pregunta por el voto ya emitido el día de la jornada.")]
faqh = ''
for i, (q, a) in enumerate(faq):
    o = 'true' if i == 0 else 'false'
    faqh += ('<div class="svc" data-open="%s"><button aria-expanded="%s" aria-controls="q%d" id="qb%d"><h3>%s</h3><span class="pm" aria-hidden="true">+</span></button>'
             '<div class="panel" id="q%d" role="region" aria-labelledby="qb%d"><div><div class="in"><p>%s</p></div></div></div></div>\n') % (o, o, i, i, q, i, i, a)
uses = [("Intención de voto", "Por partido y por candidatura, con escenarios de competencia."), ("Perfiles competitivos", "Quién es conocido, quién gusta y quién gana frente a cada rival."),
        ("Rechazo", "Los límites de crecimiento de cada aspirante."), ("Agenda ciudadana", "Los problemas que pesan en el voto de ese territorio."),
        ("Evaluación de gobierno", "Municipal, estatal o federal."), ("Segmentos y zonas", "Edad, sexo, zona urbana o rural y, si la muestra lo permite, por distrito.")]
usesh = ''.join('<div><h3>%s</h3><p>%s</p></div>' % u for u in uses)
specs = [("Municipal", "400–800", "±4.9 a ±3.5"), ("Distrital", "600–1,200", "±4.0 a ±2.8"), ("Estatal", "1,000–3,000", "±3.1 a ±1.8"), ("Gran escala", "3,000+", "±1.8 o menos")]
specsh = ''.join('<tr><th scope="row">%s</th><td class="num">%s</td><td class="num sm">%s <span>pts</span></td></tr>' % s for s in specs)
inc = ["Diseño metodológico y muestral", "Cuestionario a la medida", "Levantamiento y supervisión", "Procesamiento estadístico", "Informe ejecutivo con gráficas y tabulados", "Ficha metodológica", "Base de datos anonimizada"]
opt = ["Presentación de resultados", "Cruces avanzados", "Análisis territorial y cartografía", "Tablero interactivo", "Comparación con mediciones anteriores", "Seguimiento periódico"]
cases = [("2021", "7,200", "cuestionarios", "Encuesta de salida · Gubernatura, estado de Zacatecas", "En casilla", "120 casillas en muestra; estimación con remuestreo bootstrap."),
         ("2024", "600", "entrevistas", "Encuesta municipal · Fresnillo, Zacatecas", "Presencial en vivienda", "Muestreo polietápico estratificado, levantado en una jornada."),
         ("2024", "600", "entrevistas", "Encuesta municipal · Villanueva, Zacatecas", "Presencial en vivienda", "20 encuestadores y 5 supervisores en campo."),
         ("2024", "600", "entrevistas", "Encuesta municipal · Zacatecas (capital)", "Telefónica automatizada", "Voz sintética y filtrado automático de contestadoras; dos jornadas.")]
casesh = ''.join('<article class="case"><p class="yr">%s · %s</p><p class="fig">%s<span>%s</span></p><h3>%s</h3><p>%s</p></article>' % (c[0], c[4], c[1], c[2], c[3], c[5]) for c in cases)


import random
rnd = random.Random(7)
rows_d = [("Municipal", "400–800", 4.9, 3.5), ("Distrital", "600–1,200", 4.0, 2.8), ("Estatal", "1,000–3,000", 3.1, 1.8), ("Gran escala", "3,000+", 1.8, None)]
ROWS = ''
for k, n, a, b in rows_d:
    w2 = '<span class="w w2" style="--a:%s"></span>' % b if b else ''
    rng = ('±%s a ±%s <span>pts</span>' % (a, b)) if b else ('±%s o menos <span>pts</span>' % a)
    ROWS += ('<div class="sv-row" data-r><span class="k">%s</span><span class="n">%s</span><span class="sv-ci" aria-hidden="true"><span class="w w1" style="--a:%s"></span>%s<span class="ax"></span></span><span class="m">%s</span></div>\n' % (k, n, a, w2, rng))
WAVE = ''.join('<i style="--k:%d;--h:%.2f"></i>' % (i, rnd.random()) for i in range(28))
DOTS = '<i></i>' * 36
bars = [("Seguridad", 34), ("Empleo", 21), ("Agua", 17), ("Servicios", 12), ("Salud", 9), ("Otro", 7)]
BARS = ''.join('<div><span>%s</span><b style="--v:%d;--j:%d"></b><span>%d%%</span></div>' % (l, v, i, v) for i, (l, v) in enumerate(bars))
cells = ''
shades = ['#F8F9FA', '#DDE5F2', '#8FA6D3', '#3458A4', '#17212B']
for r in range(7):
    for c in range(10):
        x = c * 26 + (13 if r % 2 else 0) + 14; y = r * 22 + 14
        if (c == 0 and r in (0, 6)) or (c == 9 and r in (0, 1, 6)):
            continue
        col = shades[min(4, int(rnd.random() * 3 + (c / 9) * 2.2))]
        pts = ' '.join('%.1f,%.1f' % (x + 13 * __import__('math').cos(__import__('math').pi / 3 * k + __import__('math').pi / 6), y + 13 * __import__('math').sin(__import__('math').pi / 3 * k + __import__('math').pi / 6)) for k in range(6))
        cells += '<polygon points="%s" fill="%s" stroke="#fff" stroke-width="2"/>' % (pts, col)
HEX = '<svg viewBox="0 0 290 170" aria-hidden="true">%s</svg>' % cells
PEOPLE = '<i></i>' * 20 + '<i class="s"></i>' * 5
# ---- Mapa por entidad: datos separados de la presentación; SVG prerenderizado (rastreable y sin JS) ----
GEO = json.load(open(os.path.join(root, 'assets/data/mx-entidades.json'), encoding='utf-8'))
MAPDATA = json.load(open(os.path.join(root, 'assets/data/mapa-encuestas-electorales.json'), encoding='utf-8'))
for code, v in MAPDATA.get('valores', {}).items():
    url = v.get('url')
    if url:  # solo se enlaza una entidad si su página existe de verdad en el sitio
        assert url.startswith('/') and os.path.exists(os.path.join(root, url.strip('/') + '.html')), 'página estatal inexistente: ' + url
node = ("const t=require(process.argv[1]);const g=require(process.argv[2]);const d=require(process.argv[3]);"
        "process.stdout.write(t.svg(g,d,{layout:'hex',title:d.titulo}))")
TILEMAP_SVG = subprocess.run(['node', '-e', node, os.path.join(root, 'assets/js/tilemap.js'), os.path.join(root, 'assets/data/mx-entidades.json'),
                              os.path.join(root, 'assets/data/mapa-encuestas-electorales.json')], capture_output=True, text=True, check=True).stdout
con_pagina = sum(1 for v in MAPDATA.get('valores', {}).values() if v.get('estado') == 'pagina' and v.get('url'))
# Leyenda solo cuando exista al menos una página estatal publicada
LEGEND = ('<ul class="tm-legend"><li class="p"><i></i>Página disponible</li><li><i></i>Sin página propia</li><li class="s"><i></i>Seleccionada</li></ul>' if con_pagina else '')

# ---- Directorio territorial: fichas en el HTML inicial (indexables), con ancla por entidad ----
ENT = json.load(open(os.path.join(root, 'assets/data/entidades-mx.json'), encoding='utf-8'))
FUENTE_TE = [f['url'] for f in ENT['fuentes'] if f['dato'] == 'eleccion_2027'][0]


def esc(s):
    return str(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')


def eleccion_local(code, e):
    el = e['eleccion_2027']
    partes = []
    if el['gubernatura']: partes.append('gubernatura')
    if el['congreso_local']: partes.append('congreso local')
    if el['ayuntamientos']: partes.append('16 alcaldías' if code == 'CDMX' else 'ayuntamientos')
    texto = partes[0] if len(partes) == 1 else ', '.join(partes[:-1]) + ' y ' + partes[-1]
    return texto[0].upper() + texto[1:]


def ficha(code, e):
    filas = []
    if e['capital']: filas.append(('Capital', e['capital']))
    filas.append(('Distritos electorales federales', str(e['distritos_federales'])))
    filas.append(('Elección local, 6 de junio de 2027', eleccion_local(code, e)))
    dl = '<dl class="dir-fx">' + ''.join('<div><dt>' + esc(a) + '</dt><dd>' + esc(b) + '</dd></div>' for a, b in filas) + '</dl>'
    tag = '<span class="dir-tag">Gubernatura 2027</span>' if e['eleccion_2027']['gubernatura'] else ''
    return ('<details class="dir-e" id="' + e['slug'] + '" name="entidades" data-ficha="' + code + '">'
            '<summary><h3>' + esc(e['nombre']) + '</h3>' + tag + '</summary>'
            '<div class="dir-b">' + dl + '<a class="dir-cta" href="/#contacto" data-modal data-ev="cotiza" data-loc="ee-directorio" data-entidad="' + code + '">'
            'Cotizar una encuesta en ' + esc(e['nombre']) + ' <i>→</i></a></div></details>')


orden = sorted(ENT['entidades'].items(), key=lambda kv: kv[1]['nombre'].replace('Á', 'A').replace('É', 'E'))
n_gub = sum(1 for _, e in orden if e['eleccion_2027']['gubernatura'])
DIRECTORIO = ('<div class="tm-dir" id="directorio">'
              '<div class="dir-h"><span class="kicker">Directorio por entidad</span>'
              '<p>El 6 de junio de 2027 se eligen 500 diputaciones federales y hay elecciones locales en las 32 entidades; en ' + str(n_gub) + ' se renueva la gubernatura. '
              'En cualquiera de ellas puedes cotizar encuestas preelectorales, de entrada o de salida, a escala estatal, distrital o municipal.</p></div>'
              '<div class="dir-g">' + ''.join(ficha(c, e) for c, e in orden) + '</div>'
              '<p class="dir-src">Fuentes: <a href="' + FUENTE_TE + '" rel="noopener" target="_blank">calendario electoral local 2026–2027 del Tribunal Electoral del Poder Judicial de la Federación</a> '
              '(actualización del 10 de noviembre de 2026) y distritación federal del INE de 2023 (Acuerdo INE/CG875/2022).</p></div>')
WA_ENT = 'https://wa.me/971528903027?text=Hola%2C%20quiero%20cotizar%20una%20encuesta%20electoral%20en%20{name}.%20%5BEE-MAPA%5D'
CTA_MAPA = ('<a class="btn solid tm-alt" href="/#contacto" data-modal data-ev="cotiza" data-loc="ee-mapa" data-entidad=""><span data-lbl="Cotiza en {name}">Cotiza</span> <i>→</i></a>'
            '<a class="btn wa" href="' + WA.replace('CODE', 'MAPA') + '" data-wa="' + WA_ENT + '" rel="noopener" target="_blank" data-ev="whatsapp" data-loc="ee-mapa" data-entidad="">' + IC + 'WhatsApp</a>')
TILEMAP_JSON = ('<script type="application/json" data-tm-data>' + json.dumps(MAPDATA, ensure_ascii=False, separators=(',', ':')) + '</script>').replace('</', '<\\/').replace('<\\/script>', '</script>')

page = open(os.path.join(TPL, 'encuestas-electorales.html'), encoding='utf-8').read()
for k, v in {'{{HEADER}}': header, '{{FOOTER}}': footer, '{{MBAR}}': mbar, '{{DIALOGS}}': dialogs, '{{ROWS}}': ROWS, '{{WAVE}}': WAVE, '{{DOTS}}': DOTS, '{{BARS}}': BARS, '{{HEX}}': HEX, 
             '{{INC}}': ''.join('<li>%s</li>' % x for x in inc), '{{OPT}}': ''.join('<li>%s</li>' % x for x in opt), '{{FAQ}}': faqh,
             '{{TILEMAP_SVG}}': TILEMAP_SVG, '{{TILEMAP_JSON}}': TILEMAP_JSON, '{{TILEMAP_LEGEND}}': LEGEND, '{{CTA_MAPA}}': CTA_MAPA, '{{DIRECTORIO}}': DIRECTORIO,
             '{{COT_HERO}}': cot('hero'), '{{WA_HERO}}': wa('HERO'), '{{COT_FAQ}}': cot('faq', 'btn'), '{{COT_END}}': cot('cierre'), '{{COT_MID}}': cot('medio'), '{{WA_MID}}': wa('MEDIO'), '{{WA_END}}': wa('CIERRE')}.items():
    assert k in page, k
    page = page.replace(k, v)
# Página actual: cabecera sólida y enlace del menú marcado
page = page.replace('<header>', '<header class="solid">', 1)
page = page.replace('<li><a href="/encuestas-electorales" aria-label=', '<li><a href="/encuestas-electorales" aria-current="page" aria-label=', 1)
assert 'aria-current="page" aria-label="Encuestas electorales"' in page, 'menú: página actual'
open(os.path.join(root, 'encuestas-electorales.html'), 'w', encoding='utf-8').write(page)
print('encuestas-electorales.html', len(page))

# ---- 404 ----
p404 = open(os.path.join(TPL, '404.html'), encoding='utf-8').read()
WA404 = 'https://wa.me/971528903027?text=Hola%2C%20quiero%20cotizar%20un%20estudio.%20%5BWEB-404%5D'
for k, v in {'{{HEADER}}': header.replace('<header>', '<header class="solid">', 1).replace('%5BEE-', '%5B404-'), '{{FOOTER}}': footer.replace('%5BEE-', '%5B404-'), '{{MBAR}}': mbar.replace('%5BEE-', '%5B404-'),
             '{{DIALOGS}}': dialogs, '{{COT}}': '<a class="btn solid" href="/#contacto" data-modal data-ev="cotiza" data-loc="404">Cotiza <i>→</i></a>',
             '{{WA}}': '<a class="btn wa" href="' + WA404 + '" rel="noopener" target="_blank" data-ev="whatsapp" data-loc="404">' + IC + 'WhatsApp</a>'}.items():
    assert k in p404, k
    p404 = p404.replace(k, v)
open(os.path.join(root, '404.html'), 'w', encoding='utf-8').write(p404)
print('404.html', len(p404))

# ---- Investigación de mercados (contenido y gráficas en tools/mercados.py) ----
sys.path.insert(0, os.path.join(root, 'tools'))
import mercados as MK
IM_WA = 'https://wa.me/971528903027?text=Hola%2C%20quiero%20cotizar%20una%20investigaci%C3%B3n%20de%20mercados.%20%5BIM-CODE%5D'
SVC_IM = ' data-servicio="Investigación de mercados"'


def im_parte(s):
    # piezas compartidas (ya con código EE) → código de origen IM y servicio preseleccionado en el modal
    s = s.replace('%5BEE-', '%5BIM-').replace('data-modal data-ev="cotiza"', 'data-modal' + SVC_IM + ' data-ev="cotiza"')
    # menú principal y pie: «Investigación de mercados» como página actual
    return s.replace('<li><a href="/investigacion-de-mercados"', '<li><a href="/investigacion-de-mercados" aria-current="page"')


def im_wa(code):
    return ('<a class="btn wa mk-b" href="' + IM_WA.replace('CODE', code) + '" rel="noopener" target="_blank" data-ev="whatsapp" data-loc="im-'
            + code.lower() + '">' + IC + 'WhatsApp</a>')


def im_cot(loc, txt='Cotiza tu estudio'):
    return '<a class="btn mk-b mk-cot" href="/#contacto" data-modal' + SVC_IM + ' data-ev="cotiza" data-loc="im-' + loc + '">' + txt + ' <i aria-hidden="true">↗</i></a>'


E = MK.esc
SERV = ''
for sid, nom, desc, graf, real, dec, met in MK.SERVICIOS:
    tag = ('<span class="mk-tag is-real">Datos reales · ENVIPE 2026, INEGI</span>' if real else '<span class="mk-tag">' + MK.ILUS + '</span>')
    SERV += ('   <article class="mk-g" id="%s" data-r><div class="mk-g-v">%s</div><div class="mk-g-t"><h3>%s</h3><p>%s</p>'
             '<details><summary>Qué resuelve</summary><dl><div><dt>Decide</dt><dd>%s</dd></div><div><dt>Mide</dt><dd>%s</dd></div></dl></details>%s</div></article>\n') % (
        sid, graf(), E(nom), E(desc), E(dec), E(met), tag)
MODOSH = ''.join(('   <li><p class="mk-if">%s</p><div class="mk-node"><svg viewBox="0 0 32 32" aria-hidden="true" focusable="false">%s</svg>'
                  '<h3>%s</h3><p>%s</p></div></li>\n') % (E(c), MK.ICONOS[ic], E(m), E(d)) for c, m, d, ic in MK.MODOS)
CALH = ''.join('   <li><h3>%s</h3><p>%s</p></li>\n' % (E(n), E(d)) for n, d in MK.CALIDAD)
SOLH = ''.join('   <article class="mk-solc"><h3>%s</h3><p>%s</p><p class="mk-chips">%s</p></article>\n' % (E(n), E(d), ''.join('<span>%s</span>' % E(x) for x in xs)) for n, d, xs in MK.SOLUCIONES)
FAQH = ''.join('   <details class="mk-faq"><summary><h3>%s</h3></summary><p>%s</p></details>\n' % (E(q), E(a)) for q, a in MK.FAQ)
DOC_GRAF = ''.join('<div class="mk-db"><span>%s</span><b style="--v:%d"></b><span>%d%%</span></div>' % (E(l), v, v) for l, v in
                   [('Supermercado', 41), ('Conveniencia', 24), ('En línea', 19), ('Tianguis', 11)])
DOC_BASE = '<table class="mk-base"><thead><tr><th>id</th><th>edad</th><th>p1</th><th>p2</th><th>pond</th></tr></thead><tbody>' + ''.join(
    '<tr><td>%04d</td><td>%d</td><td>%d</td><td>%d</td><td>%.2f</td></tr>' % r for r in
    [(1, 34, 4, 2, 0.97), (2, 52, 5, 1, 1.12), (3, 27, 3, 3, 0.88), (4, 61, 4, 2, 1.05)]) + '</tbody></table>'
# México, en datos: investigaciones publicadas (las más recientes primero), con su portada
REG = json.load(open(os.path.join(root, 'tools/publicaciones/registro.json'), encoding='utf-8'))
CATS = {c['slug']: c['nombre'] for c in REG['categorias']}
PUBL = sorted([p for p in REG['publicaciones'] if p.get('estado') == 'publicada'], key=lambda p: p['fecha_publicacion'], reverse=True)[:3]
PUBSH = ''.join(('   <a class="mk-pub" href="/publicaciones/%s" data-ev="servicio" data-loc="im-publicaciones"><img src="/assets/publicaciones/%s/portada.jpg" alt="%s" width="1200" height="630" loading="lazy">'
                 '<div><p class="mk-pk">México, en datos · %s</p><h3>%s</h3><p>%s</p></div></a>\n') % (
    p['slug'], p['slug'], E(p['imagen_alt']), E(CATS[p['categoria']]), E(p['titulo']), E(p['resumen_tarjeta'])) for p in PUBL)
D_IM = 'Estudios de mercado, perfil del consumidor, encuestas de satisfacción y análisis estadístico. Investigación a medida para empresas en México.'
U_IM = 'https://sinsesgo.com/investigacion-de-mercados'
LD = {'@context': 'https://schema.org', '@graph': [
    {'@type': 'Service', '@id': U_IM + '#service', 'name': 'Investigación de mercados', 'serviceType': 'Investigación de mercados', 'description': D_IM,
     'provider': {'@id': 'https://sinsesgo.com/#organization'}, 'areaServed': {'@type': 'Country', 'name': 'México'}, 'url': U_IM,
     'hasOfferCatalog': {'@type': 'OfferCatalog', 'name': 'Servicios de investigación de mercados', 'itemListElement': [
         {'@type': 'Offer', 'itemOffered': {'@type': 'Service', 'name': nom, 'description': desc + ' Decide: ' + dec, 'url': U_IM + '#' + sid}}
         for sid, nom, desc, _, _, dec, _ in MK.SERVICIOS]}},
    {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': 'Inicio', 'item': 'https://sinsesgo.com/'},
                                                    {'@type': 'ListItem', 'position': 2, 'name': 'Investigación de mercados', 'item': U_IM}]}]}
JSONLD = '<script type="application/ld+json">\n' + json.dumps(LD, ensure_ascii=False, separators=(',', ':')) + '\n</script>'

im = open(os.path.join(TPL, 'investigacion-de-mercados.html'), encoding='utf-8').read()
for k, v in {'{{JSONLD}}': JSONLD, '{{HEADER}}': im_parte(header).replace('<header>', '<header class="solid">', 1), '{{FOOTER}}': im_parte(footer),
             '{{MBAR}}': im_parte(mbar), '{{DIALOGS}}': dialogs, '{{H_BARRAS}}': MK.marco('En los hogares rurales, alimentos, bebidas y tabaco pesan más en el gasto.', '% del gasto corriente monetario de los hogares, por tipo de localidad, 2025', MK.rural_urbano(),
                                     'Datos reales · INEGI, ENG 2025, comunicado 93/26, p. 2. Porcentajes publicados por el INEGI.', True, svg_m=MK.rural_urbano(True),
                                     fuentes=[('Fuente oficial ↗', MK.ENG_CP)]),
             '{{H_GASTO}}': MK.marco('De cada 100 pesos de gasto corriente monetario de un hogar, 35 van a alimentos, bebidas y tabaco.',
                                     'Distribución del gasto corriente monetario promedio mensual por hogar (19,310 pesos), por rubro, 2025', MK.gasto_hogares(),
                                     'Datos reales · INEGI, ENG 2025, comunicado 93/26, p. 2. Vivienda y otros rubros: cálculo de Sin Sesgo con los pesos del cuadro 2. Por redondeo, pueden no sumar 100.',
                                     True, svg_m=MK.gasto_hogares(True), fuentes=[('Fuente oficial ↗', MK.ENG_CP)]),
             '{{SERVICIOS}}': SERV,  '{{MODOS}}': MODOSH, '{{CALIDAD}}': CALH,
             '{{MARGEN}}': MK.marco('Duplicar la muestra no reduce el error a la mitad.', 'Margen de error teórico al 95 % de confianza, en puntos, según número de entrevistas', MK.real_margen(), 'Cálculo teórico: 1.96 × √(p(1 − p) / n) con p = 0.5. Supone muestreo aleatorio simple, población grande y respuesta completa. Un diseño complejo (estratos, conglomerados, ponderación) modifica la precisión: el margen efectivo puede ser mayor o menor que el teórico (efecto de diseño).', True, svg_m=MK.real_margen(True)),
             '{{INTERVALOS}}': MK.marco('Cada estimación tiene un margen.', 'Preocupaciones nacionales con intervalo de confianza al 95 %, ENVIPE 2026', MK.real_intervalos(), 'Datos reales · INEGI, ENVIPE 2026. Intervalos calculados por Sin Sesgo con el diseño muestral (estratos, UPM y factores de expansión; linealización de Taylor); no son cifras oficiales del INEGI.', True, svg_m=MK.real_intervalos(True), fuentes=[('ENVIPE 2026, INEGI ↗', 'https://www.inegi.org.mx/programas/envipe/2026/'), ('Resultados nacionales, p. 33 ↗', 'https://www.inegi.org.mx/contenidos/programas/envipe/2026/doc/envipe2026_presentacion_nacional.pdf#page=33')]), '{{DOC_GRAF}}': DOC_GRAF, '{{DOC_BASE}}': DOC_BASE,
             '{{ALCANCE}}': ''.join('<span>%s</span>' % E(x) for x in MK.ALCANCE), '{{SOLUCIONES}}': SOLH, '{{EXPERIENCIA}}': MK.marco('Nuestra encuesta de salida de 2021 reunió 7,200 cuestionarios.', 'Entrevistas o cuestionarios por estudio publicado', MK.experiencia(), 'Datos reales · Sin Sesgo. Salida: remuestreo bootstrap; municipales: muestreo polietápico estratificado.', True, 'mk-xpc', svg_m=MK.experiencia(True)),
             '{{N_PUBS}}': str(len([p for p in REG['publicaciones'] if p.get('estado') == 'publicada'])),
             '{{FAQ}}': FAQH, '{{PUBS}}': PUBSH, '{{N_PUBG}}': str(max(2, len(PUBL))),
             '{{COT_HERO}}': im_cot('hero'), '{{WA_HERO}}': im_wa('HERO'), '{{COT_MID}}': im_cot('medio', 'Cotiza'), '{{WA_MID}}': im_wa('MEDIO'),
             '{{COT_END}}': im_cot('cierre'), '{{WA_END}}': im_wa('CIERRE')}.items():
    assert k in im, k
    im = im.replace(k, v)
assert '{{' not in im, 'marcador sin reemplazar'
open(os.path.join(root, 'investigacion-de-mercados.html'), 'w', encoding='utf-8').write(im)
print('investigacion-de-mercados.html', len(im))
