"""«¿Qué preocupa a México?» (Investigación 002). La pieza protagonista es el explorador: una matriz de
13 preocupaciones × (Nacional + 32 entidades) con la escala uniforme aprobada. Las cifras vienen tal cual de
explorador.json (porcentajes sin redondear e intervalos de confianza) y se cotejan aquí contra la base validada
(envipe2026_base_validada.csv) y la matriz redondeada (envipe2026_matriz.csv) del paquete de investigación;
ninguna cifra se recalcula ni se escribe a mano."""
import csv, io, json, os, sys, unicodedata
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
from pubkit import esc, svg, text, serif, INK, MINERAL, BLUE  # noqa: E402

AQUI = os.path.dirname(os.path.abspath(__file__))
MARFIL = '#F3F0E9'
# Escala uniforme aprobada (límite superior abierto, salvo el último tramo)
TRAMOS = [(10, '0–<10'), (20, '10–<20'), (30, '20–<30'), (45, '30–<45'), (60, '45–<60'), (100, '60–100')]
CORTO = {'Difusión de información falsa o engañosa a través de internet': 'Información falsa en internet',
         'Violencia o delitos cometidos a través de internet': 'Violencia o delitos en internet'}


def tramo(v):
    for i, (lim, _) in enumerate(TRAMOS):
        if v < lim or lim == 100:
            return i


def llave(s):
    """Orden alfabético en español (sin distinguir acentos)."""
    return unicodedata.normalize('NFD', s).encode('ascii', 'ignore').decode().lower()


def slug_tema(t):
    return '-'.join(llave(CORTO.get(t, t)).replace(',', '').split())


def cargar(ENT):
    X = json.load(open(os.path.join(AQUI, 'explorador.json'), encoding='utf-8'))
    data, prec, temas = X['data'], X['precision'], X['topics']
    estados = sorted([k for k in data if k != 'Nacional'], key=llave)
    nombre_a_ent = {e['nombre']: (c, e) for c, e in ENT['entidades'].items()}

    # ---- Validación contra la base validada y la matriz del paquete (sin recalcular) ----
    assert len(temas) == 13 and len(estados) == 32 and set(estados) == set(nombre_a_ent), 'entidades del explorador'
    base = list(csv.DictReader(open(os.path.join(AQUI, 'envipe2026_base_validada.csv'), encoding='utf-8-sig')))
    assert len(base) == 528, 'la base validada debe tener 33 × 16 filas'
    por = {(r['cve_ent'], r['problema']): r for r in base}
    cve = {'Nacional': '00', **{n: e['clave_inegi'] for n, (c, e) in nombre_a_ent.items()}}
    celdas = 0
    for n in ['Nacional'] + estados:
        for t in temas:
            r = por[(cve[n], t)]
            assert r['visible'] == 'True'
            assert float(r['porcentaje']) == data[n][t], (n, t)
            p = prec[n][t]
            # IC y CV: la base CSV y el JSON difieren solo en la última cifra de la representación decimal
            assert abs(float(r['ic95_inferior']) - p['ic'][0]) < 1e-9 and abs(float(r['ic95_superior']) - p['ic'][1]) < 1e-9, (n, t)
            assert abs(float(r['cv_pct']) - p['cv']) < 1e-9 and r['precision'] == p['precision'], (n, t)
            celdas += 1
    assert celdas == 429
    mat = list(csv.reader(open(os.path.join(AQUI, 'envipe2026_matriz.csv'), encoding='utf-8-sig')))
    assert [f[0] for f in mat[1:]] == temas, 'orden de filas de la matriz'
    col = {h: i for i, h in enumerate(mat[0])}
    inegi = {r['cve_ent']: r['entidad'] for r in base}
    for f in mat[1:]:
        for n in ['Nacional'] + estados:
            assert f[col[inegi[cve[n]]]] == '%.1f' % data[n][f[0]], (n, f[0])
    # Las filas siguen el orden nacional (de mayor a menor)
    assert all(data['Nacional'][a] >= data['Nacional'][b] for a, b in zip(temas, temas[1:]))
    mods = [(n, t) for n in estados for t in temas if prec[n][t]['precision'] != 'alta']
    assert mods == [('Sonora', 'Desastres naturales')] and prec['Sonora']['Desastres naturales']['precision'] == 'moderada'
    assert all(prec['Nacional'][t]['precision'] == 'alta' for t in temas)

    # ---- Afirmaciones del texto editorial, comprobadas con los datos ----
    f1 = lambda n, t: '%.1f' % data[n][t]
    primero = {n: max(temas, key=lambda t: data[n][t]) for n in estados}
    assert sum(1 for n in estados if primero[n] == 'Inseguridad') == 31 and primero['Oaxaca'] == 'Salud'
    assert (f1('Oaxaca', 'Salud'), f1('Oaxaca', 'Inseguridad')) == ('49.6', '44.2')
    assert (f1('Baja California Sur', 'Escasez de agua'), f1('Nacional', 'Escasez de agua')) == ('46.7', '25.4')
    assert f1('Tabasco', 'Desempleo') == '44.0' and max(estados, key=lambda n: data[n]['Desempleo']) == 'Tabasco'
    assert f1('Morelos', 'Inseguridad') == '75.5' and max(estados, key=lambda n: data[n]['Inseguridad']) == 'Morelos'
    assert [f1('Nacional', t) for t in temas[:3]] == ['60.7', '36.7', '33.8']
    return data, prec, temas, estados, nombre_a_ent, inegi, cve


def explorador(data, prec, temas, estados, nombre_a_ent, base_url):
    """Matriz accesible: tabla real (indexable y legible sin JavaScript) cuyas columnas reordena
    publicaciones.js. Cada celda lleva su valor sin redondear (data-v), su IC 95 %, CV y precisión."""
    cols = ['Nacional'] + estados
    top = ''.join('<div><dt><span>#%d</span> %s</dt><dd>%s<small>%%</small></dd></div>' % (i + 1, esc(t), '%.1f' % data['Nacional'][t])
                  for i, t in enumerate(temas[:3]))
    opt_tema = ''.join('<option value="%s">%s</option>' % (slug_tema(t), esc(CORTO.get(t, t))) for t in temas)
    opt_ent = ''.join('<option value="%s">%s</option>' % (nombre_a_ent[n][1]['slug'], esc(n)) for n in estados)
    ley = ''.join('<li><i class="mx-b%d"></i>%s %%</li>' % (i, r) for i, (_, r) in enumerate(TRAMOS))
    th = ['<th scope="col" class="mx-c1">Preocupación</th><th scope="col" class="mx-c2" data-ent="nacional">Nacional</th>']
    for i, n in enumerate(estados):
        th.append('<th scope="col" data-ent="%s" data-i="%d">%s</th>' % (nombre_a_ent[n][1]['slug'], i, esc(n)))
    filas = []
    for t in temas:
        celdas = []
        for n in cols:
            v, p = data[n][t], prec[n][t]
            slug = 'nacional' if n == 'Nacional' else nombre_a_ent[n][1]['slug']
            mod = p['precision'] != 'alta'
            celdas.append('<td%s data-ent="%s" data-v="%r" data-ic="%.1f–%.1f" data-cv="%.1f" data-p="%s" tabindex="-1">%s%s</td>' % (
                ' class="mx-c2"' if n == 'Nacional' else ' class="mx-b%d%s"' % (tramo(v), ' is-mod' if mod else ''),
                slug, v, p['ic'][0], p['ic'][1], p['cv'], p['precision'], '%.1f' % v, '<sup aria-hidden="true">†</sup>' if mod else ''))
        filas.append('<tr data-tema="%s"><th scope="row" class="mx-c1"><button type="button" data-mx-tema="%s" aria-pressed="false">%s<span aria-hidden="true"></span></button></th>%s</tr>' % (
            slug_tema(t), slug_tema(t), esc(CORTO.get(t, t)), ''.join(celdas)))
    return ('<section class="pub-mx" aria-labelledby="explorador" data-pub-matriz>'
            '<h2 id="explorador">Principales preocupaciones de la población adulta por entidad federativa, 2026</h2>'
            '<dl class="pub-mx-top" aria-label="Las tres preocupaciones más mencionadas en el país">%s</dl>'
            '<div class="pub-mx-ctl">'
            '<label>Ordenar entidades por<select data-mx-orden><option value="">Orden alfabético</option>%s</select></label>'
            '<label>Destacar entidad<select data-mx-destacar><option value="">Ninguna</option>%s</select></label>'
            '<div class="pub-mx-act"><button type="button" class="pub-t" data-mx-restablecer>Restablecer</button>'
            '<button type="button" class="pub-t" data-mx-compartir>Compartir enlace</button>'
            '<details class="pub-t-dl"><summary class="pub-t">Descargar</summary><div class="pub-t-menu">'
            '<a href="%senvipe2026_matriz.csv" download data-ev="descarga" data-loc="pub-explorador">Matriz (CSV, 13 × 33)</a>'
            '<a href="%senvipe2026_base_validada.csv" download data-ev="descarga" data-loc="pub-explorador">Base completa con intervalos (CSV)</a></div></details></div>'
            '</div>'
            '<p class="pub-mx-est" aria-live="polite" data-mx-estado>Entidades en orden alfabético. Elige una preocupación, o toca su nombre en la tabla, para ordenarlas de mayor a menor.</p>'
            '<div class="pub-mx-ley"><p>Porcentaje de personas de 18 años y más que la mencionan</p><ul>%s</ul>'
            '<p class="pub-mx-nota"><span class="mx-nac">Nacional</span> columna fija, sin escala de color · <sup>†</sup> precisión moderada (CV de 15 %% a 30 %%)</p></div>'
            '<div class="pub-mx-det" data-mx-detalle aria-live="polite"><p>Selecciona una celda, con el ratón, el teclado o un toque, para ver su intervalo de confianza al 95 %% y su precisión.</p></div>'
            '<div class="pub-mx-s" role="region" aria-label="Matriz: porcentaje que menciona cada preocupación, por entidad" tabindex="0">'
            '<table class="pub-mx-t" role="grid" aria-describedby="explorador-ayuda"><caption id="explorador-ayuda">Filas: 13 preocupaciones en orden nacional. Columnas: Nacional y las 32 entidades. '
            'Las flechas recorren la tabla; Intro sobre el nombre de una preocupación ordena las entidades.</caption>'
            '<thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>'
            '<p class="pub-fig-ref">Fuente: elaboración de Sin Sesgo con microdatos de la <a href="#fuente-inegi-envipe-2026">ENVIPE 2026 del INEGI</a>, pregunta 4.2. '
            'Respuestas múltiples: los porcentajes no suman 100 %%. Ordenamientos descriptivos, sin pruebas de significancia. Intervalos de confianza: cálculo propio. <span class="pub-sig">· <a class="pub-dom" href="https://sinsesgo.com"><b>sinsesgo.com</b></a></span></p>'
            '</section>') % (top, opt_tema, opt_ent, base_url, base_url, ley, ''.join(th), ''.join(filas))


# Portada de la investigación 002: fondo coral editorial, texto tinta y elementos gráficos en marfil (ver registro.json → "portada")
PORTADA_CORAL = {'texto': INK, 'barra': MARFIL, 'enfasis': INK}


def ranking_svg(data, temas, w=620, colores=None):
    """Las 13 preocupaciones a nivel nacional (barras proporcionales). Por defecto sobre tinta (biblioteca);
    con colores=PORTADA_CORAL, para la portada 1200×630 sobre coral."""
    c = colores or {'texto': MARFIL, 'barra': BLUE, 'enfasis': '#FFFFFF'}
    out, y, lab, bw = [], 6, 300, w - 300 - 74
    for t in temas:
        v = data['Nacional'][t]
        out.append(text(lab - 12, y + 17, CORTO.get(t, t), size=17, weight=600, fill=c['texto'], anchor='end'))
        out.append('<rect x="%d" y="%d" width="%.1f" height="24" rx="2" fill="%s"/>' % (lab, y, bw * v / 100, c['barra'] if t != 'Inseguridad' else c['enfasis']))
        out.append(text(lab + bw * v / 100 + 8, y + 18, '%.1f %%' % v, size=17, weight=800, fill=c['texto']))
        y += 37
    return svg(w, y, ''.join(out), 'Las 13 preocupaciones a nivel nacional, 2026', 'portada-002')


def matriz_encabezado(data, temas, estados):
    """Resumen gráfico del encabezado: la matriz de la investigación en miniatura, en formato horizontal.
    13 filas (preocupaciones, en orden nacional, como en la matriz interactiva) × 32 columnas (entidades, en orden
    alfabético). Cada celda es una estimación real: usa el mismo tramo de color que la matriz interactiva, expresado
    como intensidad de azul claro sobre tinta (ver .pub-hero-mx en publicaciones.css). Sin texto dentro."""
    filas = ''.join('<div>%s</div>' % ''.join('<i class="h%d"></i>' % tramo(data[e][t]) for e in estados) for t in temas)
    return ('<div class="pub-hero-mx" role="img" aria-label="Matriz de %d preocupaciones (filas) por %d entidades federativas '
            '(columnas): a mayor intensidad, mayor porcentaje de la población adulta que menciona el tema.">%s</div>') % (len(temas), len(estados), filas)


def cifras_encabezado(data, temas):
    """Tres indicadores del encabezado (Instrument Serif, como en la 001): las tres preocupaciones nacionales
    principales, con la cifra de la investigación, y la atribución al INEGI."""
    assert temas[:3] == ['Inseguridad', 'Salud', 'Aumento de precios'], temas[:3]
    assert ['%.1f' % data['Nacional'][t] for t in temas[:3]] == ['60.7', '36.7', '33.8']
    return ('<dl class="pub-stats">%s</dl><p class="pub-hero-src">Fuente: ENVIPE 2026, INEGI.</p>' % ''.join(
        '<div><dt>%.1f%%</dt><dd>%s</dd></div>' % (data['Nacional'][t], esc(t)) for t in temas[:3]))


def construir(ctx):
    data, prec, temas, estados, nombre_a_ent, _, _ = cargar(ctx['entidades'])
    figs = {'EXPLORADOR': explorador(data, prec, temas, estados, nombre_a_ent, ctx['assets_url']),
            'HERO_PORTADA': ranking_svg(data, temas, colores=PORTADA_CORAL),
            'HERO': matriz_encabezado(data, temas, estados),
            # biblioteca (fondo tinta): la misma gráfica de las 13 preocupaciones nacionales
            'HERO_BIBLIOTECA': ranking_svg(data, temas).replace('portada-002', 'bib-002')}
    return figs, []


def bloques(ctx):
    D, REFS = ctx['datos'], ctx['refs']
    data, prec, temas, estados, nombre_a_ent, inegi, cve = cargar(ctx['entidades'])
    leer = lambda f: open(os.path.join(AQUI, f), 'rb').read()
    metodo = ('<p>Elaboración de Sin Sesgo Consulting con microdatos de la ENVIPE 2026 del INEGI, pregunta 4.2. Se analizaron 91,876 registros individuales, '
              'representativos de 98,144,570 personas de 18 años y más. El periodo de referencia es febrero–abril de 2026. Cada persona pudo mencionar hasta tres '
              'preocupaciones; los porcentajes pueden sumar más de 100%. Se utilizó FAC_ELE como factor de expansión individual y el total ponderado de adultos como '
              'denominador. Se muestran trece temas sustantivos; otro, ninguno y no especificado se conservan en la base descargable. Los intervalos de confianza al 95% '
              'son cálculos propios por linealización de Taylor, con aproximación con reemplazo, estratos y unidades primarias de muestreo. Las cifras miden '
              'preocupaciones declaradas, no incidencia objetiva de los problemas.</p>'
              '<p>Los 13 porcentajes nacionales coinciden con la <a href="#fuente-inegi-envipe-2026-pres">presentación nacional del INEGI</a> (p. 33). Los errores estándar, '
              'los intervalos de confianza y el coeficiente de variación (CV) son cálculos de Sin Sesgo, no cifras oficiales del INEGI; la precisión se clasifica como alta '
              'con un CV menor que 15 % y moderada de 15 % a 30 %. Solo una estimación tiene precisión moderada: desastres naturales en Sonora. Los ordenamientos son '
              'descriptivos y no implican necesariamente diferencias estadísticamente significativas.</p>')
    assert '91,876' in metodo and int(next(r for r in csv.DictReader(io.StringIO(leer('envipe2026_base_validada.csv').decode('utf-8-sig'))) if r['cve_ent'] == '00')['n_muestra']) == 91876
    assert int(next(r for r in csv.DictReader(io.StringIO(leer('envipe2026_base_validada.csv').decode('utf-8-sig'))) if r['cve_ent'] == '00')['poblacion_total']) == 98144570
    destacada = ('<dl class="pub-stats">%s<div><dt>32</dt><dd>Entidades comparadas</dd></div></dl>' % ''.join(
        '<div><dt>%s%%</dt><dd>%s</dd></div>' % ('%.1f' % data['Nacional'][t], esc(t)) for t in temas[:3]))
    return {'cifras': cifras_encabezado(data, temas), 'metodo': metodo, 'destacada': destacada,
            'archivos': [('envipe2026_matriz.csv', leer('envipe2026_matriz.csv')), ('envipe2026_base_validada.csv', leer('envipe2026_base_validada.csv'))],
            'descargas': [('envipe2026_matriz.csv', 'Matriz de preocupaciones (CSV)', '13 preocupaciones × Nacional y 32 entidades · un decimal'),
                          ('envipe2026_base_validada.csv', 'Base completa con intervalos (CSV)', '528 filas · porcentajes, IC 95 %, CV y precisión; incluye otro, ninguno y no especificado')]}
