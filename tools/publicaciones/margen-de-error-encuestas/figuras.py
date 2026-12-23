"""«¿Qué significa el margen de error de una encuesta electoral?» — gráficas y bloques.

Todas las cifras vienen de datos.json (generado por procesamiento/calculos.py); aquí no se escribe
ninguna a mano. Los valores de 42 % y 38 % son un ejemplo ilustrativo, no una encuesta real.
"""
import csv
import io
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
from pubkit import num, figura, hallazgos, referencias  # noqa: E402
from vizkit import (cartograma, figura_ed, social_ed, titulo_plano, lienzo, diana, T,  # noqa: E402
                    MINERAL, OCRE, OCRE_T, LAVANDA, CORAL_D, LINEA, TINTA, MARFIL, AZUL_CLARO, CORAL)
from vizkit import MUTE as MUTE_, CORAL_TEXTO as CORAL_T  # noqa: E402

W = {'ancho': 960, 'movil': 400, 'descarga': 960}


def pts(v):
    return ('%.1f' % v)


NUMERO, TEMA = '04', 'Encuestas · margen de error'


def curva(D, modo, uid, aria, oscuro=False):
    C, cur = D['cifras'], D['curva']
    movil = modo in ('movil', 'redes')       # composición compacta (la lámina usa la del móvil, más grande)
    txt, mute, grid = (MARFIL, '#A9B4BE', '#3A4651') if oscuro else (TINTA, MUTE_, LINEA)
    W = {'movil': 400, 'redes': 640, 'ancho': 952}[modo]
    fs = 14 if modo == 'movil' else 17 if modo == 'ancho' else 16
    L, R, Tp = (40, 12, 34) if movil else (58, 26, 40)
    H = {'movil': 330, 'redes': 520, 'ancho': 520}[modo]
    Hc = H - (50 if movil else 62)
    X = lambda n: L + (W - L - R) * n / 3000
    Y = lambda v: Tp + (Hc - Tp) * (1 - v / 14)
    out = []
    for g in range(0, 15, 2 if not movil else 4):
        out.append(f'<line x1="{L}" x2="{W - R}" y1="{Y(g):.1f}" y2="{Y(g):.1f}" stroke="{grid}"/>')
        out.append(T(L - 8, Y(g) + 5, f'±{g}' if g else '0', fs, mute, 600, 'end'))
    for n in (100, 1000, 2000, 3000):
        out.append(T(X(n), Hc + fs + 10, f'{n:,}', fs, mute, 600, 'end' if n == 3000 else 'middle'))
    out.append(T(W - R, H - 4, 'entrevistas', fs, mute, 700, 'end'))
    out.append(T(L - 8, Tp - 16, 'margen de error (± puntos)', fs, mute, 700))
    up = ' '.join(f'{X(p["n"]):.1f},{Y(p["deff2"]):.1f}' for p in cur)
    dn = ' '.join(f'{X(p["n"]):.1f},{Y(p["mas"]):.1f}' for p in reversed(cur))
    out.append(f'<polygon points="{up} {dn}" fill="{OCRE}" fill-opacity=".22"/>')
    for key, col in (('deff2', OCRE), ('mas', AZUL_CLARO if oscuro else MINERAL)):
        d = ' '.join(('M' if i == 0 else 'L') + f'{X(p["n"]):.1f},{Y(p[key]):.1f}' for i, p in enumerate(cur))
        out.append(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{3.5 if movil else 4.5}" stroke-linejoin="round" stroke-linecap="round"/>')
    last = cur[-1]
    if movil:
        out.append(T(X(1400), Y(5.4), 'con efecto de diseño de 2', fs, OCRE if oscuro else OCRE_T, 800))
        out.append(T(W - R, Y(last['mas']) + 22, 'muestreo aleatorio simple', fs, AZUL_CLARO if oscuro else MINERAL, 800, 'end'))
    else:
        out.append(T(W - R, Y(last['deff2']) - 16, 'Con efecto de diseño de 2', fs, OCRE_T, 800, 'end'))
        out.append(T(W - R, Y(last['mas']) + 30, 'Muestreo aleatorio simple', fs, MINERAL, 800, 'end'))
    a, b = C['moe_1000']['valor'], C['moe_2000']['valor']
    hal = CORAL if oscuro else CORAL_T
    out.append(diana(X(1000), Y(a), 10 if movil else 13, hal, 2.2 if movil else 3))
    out.append(f'<circle cx="{X(1000):.1f}" cy="{Y(a):.1f}" r="{4 if movil else 5}" fill="{txt}"/>')
    out.append(f'<circle cx="{X(2000):.1f}" cy="{Y(b):.1f}" r="{4 if movil else 5}" fill="{txt}"/>')
    out.append(T(X(2000), Y(b) + (-10 if movil else 30), f'±{pts(b)}', fs + (4 if movil else 8), txt, a='middle', serif=True, it=True))
    if movil:
        tx, ty = X(1180), Y(11.2)
        out.append(T(tx, ty, f'±{pts(a)}', fs * 2.4, hal, serif=True, it=True))
        out.append(T(tx + fs * 4.3, ty, 'con 1,000', fs, txt, 800))
        for i, l in enumerate((f'Con 2,000, ±{pts(b)}: el margen', 'baja con la raíz cuadrada', 'del tamaño de muestra')):
            out.append(T(tx, ty + fs * 1.45 + i * fs * 1.22, l, fs - .5, txt, 600))
        out.append(f'<path d="M{tx - 6:.1f},{ty - 10:.1f} L{X(1000):.1f},{ty - 10:.1f} L{X(1000):.1f},{Y(a) - 14:.1f}" fill="none" stroke="{txt}" stroke-width="1.3"/>')
    else:
        tx, ty = X(1000) + 26, Y(a) - 112
        out.append(T(tx, ty, f'±{pts(a)}', 60, hal, serif=True, it=True))
        out.append(T(tx + 118, ty, 'con 1,000 entrevistas', fs, txt, 800))
        out.append(T(tx, ty + 32, f'Con el doble, 2,000, baja a ±{pts(b)}: el margen se reduce', fs, txt, 600))
        out.append(T(tx, ty + 56, 'con la raíz cuadrada del tamaño de muestra, no en proporción.', fs, txt, 600))
        out.append(f'<line x1="{X(1000):.1f}" y1="{Y(a) - 18:.1f}" x2="{X(1000):.1f}" y2="{ty + 70:.1f}" stroke="{txt}" stroke-width="1.4"/>')
    return lienzo(W, H, ''.join(out), aria, uid, hero=oscuro)


def ventaja(ej, modo, uid, aria):
    """Cada opción y la ventaja, con su propio intervalo. El criterio correcto es el intervalo de la diferencia (no el traslape)."""
    movil = modo in ('movil', 'redes')
    W = {'movil': 400, 'redes': 560, 'ancho': 952}[modo]
    fs = 14 if movil else 17
    lab = 0 if movil else 220
    x0, x1 = lab + (24 if movil else 0), W - (66 if movil else 150)
    out = []
    S = lambda v: x0 + (x1 - x0) * (v - 30) / 20
    y = 26
    out.append(T(0, y - 6, 'Cada opción (%)', fs + 1, TINTA, 800))
    filas = [('Opción A', ej['pA'], ej['moeA'], MINERAL), ('Opción B', ej['pB'], ej['moeB'], LAVANDA)]
    for j, (n, p, m, col) in enumerate(filas):
        yy = y + (40 if movil else 44) + j * (46 if movil else 54)
        if movil:
            out.append(T(0, yy - 14, n, fs, TINTA, 700))
        else:
            out.append(T(lab - 20, yy + 6, n, fs, TINTA, 700, 'end'))
        out.append(f'<line x1="{S(p - m):.1f}" x2="{S(p + m):.1f}" y1="{yy}" y2="{yy}" stroke="{col}" stroke-width="{10 if movil else 12}" stroke-linecap="round" stroke-opacity=".4"/>')
        out.append(f'<circle cx="{S(p):.1f}" cy="{yy}" r="{7 if movil else 9}" fill="{col}"/>')
        out.append(T(S(p + m) + 12, yy + 7, f'{p} % ±{pts(m)}', fs + (2 if movil else 4), TINTA, serif=True))
    ya = y + (40 if movil else 44) + 2 * (46 if movil else 54) - 4
    for v in (30, 35, 40, 45, 50):
        out.append(T(S(v), ya, f'{v} %', fs - (0 if movil else 1), MUTE_, 600, 'middle'))
    # la ventaja
    y2 = ya + (52 if movil else 64)
    out.append(T(0, y2, 'La ventaja de A (puntos)', fs + 1, TINTA, 800))
    D = lambda v: x0 + (x1 - x0) * (v + 5) / 20
    yv = y2 + (66 if movil else 72)
    out.append(f'<line x1="{D(0):.1f}" x2="{D(0):.1f}" y1="{yv - 30:.1f}" y2="{yv + 26:.1f}" stroke="{TINTA}" stroke-width="2"/>')
    out.append(T(D(0), yv - 36, 'empate', fs, TINTA, 700, 'middle'))
    if not movil:
        out.append(T(lab - 20, yv + 6, 'A − B', fs, TINTA, 700, 'end'))
    out.append(f'<line x1="{D(ej["dif_inf"]):.1f}" x2="{D(ej["dif_sup"]):.1f}" y1="{yv}" y2="{yv}" stroke="{CORAL_D}" stroke-width="{10 if movil else 12}" stroke-linecap="round" stroke-opacity=".45"/>')
    out.append(f'<circle cx="{D(ej["dif"]):.1f}" cy="{yv}" r="{7 if movil else 9}" fill="{CORAL_D}"/>')
    out.append(diana(D(0), yv, 12 if movil else 16, CORAL_T, 2 if movil else 2.6))
    out.append(T(D(ej['dif_sup']) + 12, yv + 7, f'+{ej["dif"]} ±{pts(ej["moe_dif"])}', fs + (2 if movil else 4), CORAL_T, serif=True, it=True))
    for v in (-5, 0, 5, 10, 15):
        if v:
            out.append(T(D(v), yv + 40, f'{v:+d}'.replace('-', '−'), fs - (0 if movil else 1), MUTE_, 600, 'middle'))
    yt = yv + (70 if movil else 82)
    if movil:
        lineas = [f'El intervalo de la ventaja va de {pts(ej["dif_inf"]).replace("-", "−")} a {pts(ej["dif_sup"])}', 'e incluye el 0: no basta para afirmar que', 'A va adelante, aunque la mayor parte', 'del intervalo queda de su lado.']
    else:
        lineas = [f'El intervalo de la ventaja va de {pts(ej["dif_inf"]).replace("-", "−")} a {pts(ej["dif_sup"])} puntos e incluye el 0: no basta para afirmar que A va adelante,',
                  'aunque la mayor parte del intervalo queda de su lado. La ventaja tiene su propio margen, mayor que el de cada opción.']
    for i, l in enumerate(lineas):
        out.append(T(0, yt + i * (18 if movil else 24), l, fs - (.5 if movil else 1), TINTA, 600))
    H = yt + len(lineas) * (18 if movil else 24)
    return lienzo(W, H, ''.join(out), aria, uid)


def construir(ctx):
    D, base, geo = ctx['datos'], ctx['assets_url'], ctx['geo']['entidades']
    C = D['cifras']
    REF = referencias(D['fuentes'])
    fs = lambda *ids: [(REF[i], '#fuente-' + i) for i in ids]
    inst = {f['id']: f['institucion'] for f in D['fuentes']}
    figs, sociales, n = {}, [], [0]

    def add(fid, titulo, sub, dibujar, ids, tabla, nota=None, metodo=None, sub_redes=None):
        n[0] += 1
        figs[fid] = figura_ed(figura, fid, n[0], titulo, sub, dibujar('ancho', fid + '-a'), dibujar('movil', fid + '-m'), fs(*ids), tabla,
                              [('Gráfica (SVG)', base + fid + '.svg'), ('Lámina para redes (PNG)', base + fid + '-redes.png')], nota, metodo)
        red = dibujar('redes', fid + '-r')
        fuente = 'Sin Sesgo con ' + ' e '.join(dict.fromkeys(inst[i] for i in ids))
        sociales.append({'id': fid, 'n': n[0], 'titulo': titulo_plano(titulo), 'subtitulo': sub, 'svg': red, 'svg_ancho': red, 'svg_social': red,
                         'svg_descarga': red, 'fuente': fuente, 'fuente_larga': ', '.join(REF[i] for i in ids),
                         'social': social_ed(titulo, sub_redes or sub, NUMERO, TEMA)})

    cur = D['curva']
    lab_c = ('Margen de error según el número de entrevistas: ±%s con 1,000 y ±%s con 2,000; con efecto de diseño de 2, ±%s con 1,000'
             % (pts(C['moe_1000']['valor']), pts(C['moe_2000']['valor']), pts(C['moe_1000_deff2']['valor'])))
    add('fig-curva', '*Duplicar* la muestra no reduce el margen a la mitad',
        'Margen de error máximo al 95 % de confianza (proporción de 50 %), según el número de entrevistas',
        lambda m, u: curva(D, m, u, lab_c), ['aapor-mose', 'pew-moe'],
        [['Entrevistas', 'Muestreo aleatorio simple (± puntos)', 'Efecto de diseño de 2 (± puntos)']] +
        [[num(p['n']), pts(p['mas']), pts(p['deff2'])] for p in cur],
        nota='La franja ocre es el margen adicional de una muestra por conglomerados.',
        metodo='Cálculo de Sin Sesgo: 1.96 × √(efecto de diseño × p × (1 − p) / n) con p = 0.5, el caso de margen máximo. El margen mide solo el error '
               'de muestreo. El efecto de diseño de 2 es un valor ilustrativo: el real depende de cada encuesta (conglomerados, estratos y ponderación).')
    ej = C['ejemplo']
    lab_v = ('Opción A 42 %% ±%s, opción B 38 %% ±%s; la ventaja de 4 puntos tiene un margen de ±%s y su intervalo, de %s a %s, incluye el cero'
             % (pts(ej['moeA']), pts(ej['moeB']), pts(ej['moe_dif']), pts(ej['dif_inf']), pts(ej['dif_sup'])))
    add('fig-ventaja', 'Una ventaja de 4 puntos *no basta* para afirmar quién va adelante',
        'Ejemplo hipotético con 1,000 entrevistas: intervalos al 95 % de cada opción y de la ventaja entre ambas',
        lambda m, u: ventaja(ej, m, u, lab_v), ['pew-moe'],
        [['Estimación', 'Valor', 'Margen (± puntos)', 'Intervalo al 95 %'],
         ['Opción A', '42 %', pts(ej['moeA']), '%s a %s %%' % (pts(42 - ej['moeA']), pts(42 + ej['moeA']))],
         ['Opción B', '38 %', pts(ej['moeB']), '%s a %s %%' % (pts(38 - ej['moeB']), pts(38 + ej['moeB']))],
         ['Ventaja de A', '4 puntos', pts(ej['moe_dif']), '%s a %s puntos' % (pts(ej['dif_inf']), pts(ej['dif_sup']))]],
        nota='Ejemplo hipotético: no corresponde a ninguna encuesta real.',
        metodo='Como A y B salen de la misma muestra, el margen de la ventaja usa la varianza de la diferencia de dos proporciones: '
               '1.96 × √((pA + pB − (pA − pB)²) / n). Que los intervalos de cada opción se traslapen no es el criterio: lo que decide es si el '
               'intervalo de la diferencia incluye el cero.')
    ent = D['entidades_en_nacional']
    zac, mex = C['zacatecas'], C['edomex']
    val = {e['code']: e['moe'] for e in ent}
    nom = {e['code']: e['entidad'] for e in ent}
    det = {e['code']: '%s entrevistas' % pts(e['entrevistas']).replace('.0', '') for e in ent}
    lab_e = ('Margen por entidad en una encuesta nacional de %s entrevistas: ±%s en el Estado de México y ±%s en Zacatecas; hasta ±%s en las entidades con dos distritos'
             % (num(zac['n_nacional']), pts(mex['moe']), pts(zac['moe']), pts(max(val.values()))))

    def cart(modo, uid):
        notas = [{'clave': 'ZAC', 'cifra': '±' + pts(zac['moe']), 'lineas': ['Zacatecas', 'le tocan %d de %s entrevistas' % (round(zac['entrevistas']), num(zac['n_nacional']))]},
                 {'clave': 'MEX', 'cifra': '±' + pts(mex['moe']), 'zona': 'golfo2', 'lineas': ['Estado de México', 'el menor margen:', '%d entrevistas' % round(mex['entrevistas'])]}]
        return cartograma(geo, val, nom, modo, cortes=[10, 15, 20, 30], colores=['#CAD7EC', '#F7D2C3', '#F2A28B', '#E8604C', '#C2412D'],
                          hallazgo='ZAC', notas=notas, leyenda='Margen (± puntos)', fmt=lambda v: '±' + pts(v), uid=uid, aria=lab_e, detalle=det)
    add('fig-entidades', 'En una encuesta nacional, *ninguna entidad* tiene un margen útil por sí sola',
        'Margen de error al 95 %% de cada entidad si una encuesta nacional de %s entrevistas se reparte según sus distritos federales' % num(zac['n_nacional']),
        cart, ['ine-distritos', 'aapor-mose'],
        [['Entidad', 'Distritos federales', 'Entrevistas', 'Margen (± puntos)']] +
        [[e['entidad'], str(e['distritos']), pts(e['entrevistas']).replace('.0', ''), pts(e['moe'])] for e in ent],
        nota='Cada cuadro es una entidad; la posición es aproximada.',
        metodo='Cálculo de Sin Sesgo. Supone un reparto proporcional al número de distritos federales (que el INE traza según la población) y '
               'muestreo aleatorio simple dentro de cada entidad, con p = 0.5. Un diseño real por conglomerados tendría márgenes mayores.')

    lab_h = 'Margen de error según el número de entrevistas: ±%s con 1,000' % pts(C['moe_1000']['valor'])
    figs['HERO'] = '<div class="v-w">%s</div><div class="v-m">%s</div>' % (curva(D, 'movil', 'hero-a', lab_h, True), curva(D, 'movil', 'hero-m', lab_h, True))
    figs['HERO_PORTADA'] = curva(D, 'movil', 'portada-004', lab_h, True)
    figs['HERO_BIBLIOTECA'] = curva(D, 'movil', 'bib-004', lab_h).replace(' data-vk-hero', '')
    figs['HALLAZGOS'] = hallazgos([
        ('±' + pts(C['moe_1000']['valor']), 'puntos es el margen de una muestra aleatoria de 1,000 entrevistas; duplicarla solo lo baja a ±%s.' % pts(C['moe_2000']['valor']), 'fig-curva', 'Ver gráfica 1'),
        ('±' + pts(ej['moe_dif']), 'puntos es el margen de la <em>ventaja</em> entre dos opciones de 42 % y 38 % en esa misma muestra: casi el doble del de cada una.', 'fig-ventaja', 'Ver gráfica 2'),
        ('%d' % round(zac['entrevistas']), 'entrevistas le tocan a Zacatecas en una encuesta nacional de %s: un margen de ±%s puntos.' % (num(zac['n_nacional']), pts(zac['moe'])), 'fig-entidades', 'Ver gráfica 3'),
    ])
    return figs, sociales


def bloques(ctx):
    D, REFS = ctx['datos'], ctx['refs']
    C = D['cifras']
    zac = C['zacatecas']
    CIFRAS = ('<dl class="pub-stats">'
              '<div><dt>±%s</dt><dd>Margen con 1,000 entrevistas (95 %% de confianza)</dd></div>'
              '<div><dt>±%s</dt><dd>Margen de una ventaja de 4 puntos en esa muestra</dd></div>'
              '<div><dt>%d</dt><dd>Datos que toda encuesta electoral publicada debe incluir (INE)</dd></div>'
              '<div><dt>±%s</dt><dd>Margen de Zacatecas dentro de una encuesta nacional de %s</dd></div></dl>') % (
        pts(C['moe_1000']['valor']), pts(C['ejemplo']['moe_dif']), C['incisos_136_7']['valor'], pts(zac['moe']), num(zac['n_nacional']))
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(['entidad', 'clave', 'distritos_federales', 'entrevistas_en_nacional_1200', 'margen_95_puntos'])
    for e in sorted(D['entidades_en_nacional'], key=lambda e: e['entidad']):
        w.writerow([e['entidad'], e['code'], e['distritos'], e['entrevistas'], e['moe']])
    buf2 = io.StringIO()
    w2 = csv.writer(buf2)
    w2.writerow(['entrevistas', 'margen_mas_puntos', 'margen_deff2_puntos'])
    for p in D['curva']:
        w2.writerow([p['n'], p['mas'], p['deff2']])
    metodo = ('<p>Esta pieza no usa encuestas reales. Todas las cifras son cálculos de Sin Sesgo con fórmulas estándar de muestreo, '
              'replicables con los archivos descargables. El margen de error al 95 %% de confianza para un porcentaje <i>p</i> estimado con <i>n</i> '
              'entrevistas es 1.96 × √(<i>p</i>(1 − <i>p</i>)/<i>n</i>); con <i>p</i> = 0.5 se obtiene el margen máximo, que es el que suele publicarse. '
              'El efecto de diseño multiplica la varianza: con un efecto de 2, una muestra rinde como una de la mitad de tamaño.</p>'
              '<p>La ventaja entre dos opciones de la misma encuesta tiene varianza (<i>p</i><sub>A</sub> + <i>p</i><sub>B</sub> − (<i>p</i><sub>A</sub> − <i>p</i><sub>B</sub>)²)/<i>n</i>, '
              'porque ambas estimaciones están correlacionadas: si una sale alta por azar, la otra tiende a salir baja. Los valores de 42 %% y 38 %% son ilustrativos.</p>'
              '<p>El margen por entidad supone que una encuesta nacional de %s entrevistas las reparte en proporción al número de distritos federales de cada entidad '
              '(300 en total; el INE los traza según la población) y que dentro de cada entidad el muestreo es aleatorio simple. Las encuestas reales usan diseños '
              'por conglomerados y ponderación, que suelen ampliar el margen.</p>'
              '<p>Las obligaciones de publicación provienen del artículo 136, numeral 7, del Reglamento de Elecciones del INE (texto vigente de octubre de 2025) y del '
              'Anexo 3, que según el micrositio del Reglamento no ha cambiado desde el Acuerdo INE/CG661/2016. Esta pieza es divulgativa y no constituye asesoría legal.</p>') % num(zac['n_nacional'])
    return {'cifras': CIFRAS, 'marcadores': {}, 'metodo': metodo,
            'archivos': [('margen-por-entidad.csv', buf.getvalue()), ('margen-por-tamano.csv', buf2.getvalue())],
            'descargas': [('margen-por-entidad.csv', 'Margen por entidad (CSV)', '32 entidades · encuesta nacional de 1,200 entrevistas'),
                          ('margen-por-tamano.csv', 'Margen según tamaño de muestra (CSV)', 'De 100 a 3,000 entrevistas')]}
