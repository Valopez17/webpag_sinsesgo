"""«¿Cuánto trabajan realmente los mexicanos?» (Investigación 003, ENOE 3T 2026).

Todas las cifras vienen tal cual de agregados.json (el objeto de datos del HTML editorial aprobado, v8). Este módulo
no recalcula ninguna estimación: solo las formatea, las dibuja y comprueba que cada cifra del texto coincide con
los agregados (y que el universo cuadra con el cuadro 2 del comunicado 703/26 del INEGI).

Diez gráficas numeradas + un histograma explorable (sin número, dentro de un desplegable, como en el original):
  01 barra apilada al 100 % (dos familias: menos de 45 h / 45 h o más)   06 barras apiladas: trabajo económico + hogar
  02 retícula de 100 puntos (más de 40 h)                                   07 formal frente a informal, dos cortes
  03 nueve divisiones (SINCO)                                               08 tramos por formalidad
  04 tres ocupaciones con jornadas más largas                               09 jornada por ingreso
  05 diez ocupaciones (con IC en la tabla de datos)                         10 dispersión interactiva (107 ocupaciones)
Las gráficas de barras son HTML (texto real, se adaptan al ancho sin reducir la letra); la retícula, el histograma
y la dispersión son SVG (dos tamaños cuando el texto lo requiere). La interacción está en /assets/js/pub-jornadas.js.
"""
import csv, io, json, math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
from pubkit import esc, figura, hallazgos, text, INK, MUTE  # noqa: E402

AQUI = os.path.dirname(os.path.abspath(__file__))
# ---- Paleta de la investigación (dentro de la paleta editorial de Sin Sesgo) ----
FRIO = ['#DCE5F0', '#A9BEDA', '#3E62A8']          # menos de 45 h (de claro a azul mineral)
CALIDO = ['#F3B7A6', '#DE7560', '#9E3A2E']        # 45 h o más (de coral claro a terracota profundo)
RAMPA = ['#F2CDA6', '#E48E66', '#C4553D', '#7E2B22']  # más de 40 h: 41–47, 48, 49–59, 60+
NEUTRO = '#DDD8CC'
# Paleta editorial de la serie (complementaria al coral institucional)
CORAL, TURQUESA, VIOLETA, AZUL, AMARILLO, TINTA = '#E56A59', '#14867F', '#7864B0', '#538BC5', '#E7A632', '#202C38'
CORAL_T, TURQUESA_T, VIOLETA_T = '#B8463A', '#0F6B65', '#5E4B94'   # versiones de texto (contraste AA sobre marfil)
# Color propio de cada división del SINCO: se repite en las gráficas 3, 4 y 5 para que el lector la reconozca
DIV_COL = {'8': TURQUESA, '1': CORAL, '4': AMARILLO, '5': VIOLETA, '3': AZUL, '7': '#5FB3A9', '2': '#D98B5F', '6': '#A493CF', '9': '#8DB3DD'}
RANGOS4 = [TURQUESA, AMARILLO, CORAL, VIOLETA]   # más de 40 h: 41–47, 48, 49–59, 60+
TERRA, PIZARRA, PIZARRA_L = '#C4553D', '#7A8A99', '#C3CAD1'
PETROLEO, MINERAL, MOSTAZA = '#397C85', '#3458A4', '#C9962B'
SERIF = "'Instrument Serif',Georgia,serif"

DIVISIONES = {
    '1': ('Funcionarios, directores y jefes', 'Gerentes de hotel y directores de escuela'),
    '2': ('Profesionistas y técnicos', 'Médicos, docentes y mecánicos automotrices'),
    '3': ('Trabajadores auxiliares en actividades administrativas', 'Recepcionistas, cajeros y capturistas'),
    '4': ('Comerciantes, empleados en ventas y agentes de ventas', 'Tenderos y vendedores de mostrador'),
    '5': ('Trabajadores en servicios personales y vigilancia', 'Policías, agentes de tránsito, guardias de seguridad y meseros'),
    '6': ('Trabajadores en actividades agrícolas, ganaderas, forestales, caza y pesca', 'Agricultores, ganaderos y pescadores'),
    '7': ('Trabajadores artesanales, en la construcción y otros oficios', 'Albañiles, carpinteros y herreros'),
    '8': ('Operadores de maquinaria industrial, ensambladores, choferes y conductores de transporte', 'Ensambladores de autopartes, taxistas y traileros'),
    '9': ('Trabajadores en actividades elementales y de apoyo', 'Ayudantes de albañil y personal de limpieza'),
}
EJEMPLOS_TOP = ['Policías municipales y agentes de tránsito', 'Veladores de fábricas y guardias de tiendas',
                'Taxistas, conductores de plataforma y choferes de autobús', 'Choferes que venden y cobran mercancía en ruta',
                'Traileros y choferes de camiones repartidores', 'Gerentes de hotel y administradores de taquerías',
                'Amas de llaves y supervisores de estacionamiento', 'Encargados de tienda y supervisores de ventas',
                'Repartidores de comida en moto y mototaxistas', 'Hojalateros automotrices y pintores de carrocerías']
RANGOS = [('1-19', '1 a 19 h'), ('20-34', '20 a 34 h'), ('35-44', '35 a 44 h'), ('45-48', '45 a 48 h'), ('49-59', '49 a 59 h'), ('60-168', '60 h o más')]
INGRESO = [('6', 'Sin ingresos'), ('1', 'Hasta 1 SM'), ('2', 'Más de 1 y hasta 2 SM'), ('3', 'Más de 2 y hasta 3 SM'), ('4', 'Más de 3 y hasta 5 SM'), ('5', 'Más de 5 SM')]
DESTACADAS = [('5313', 'A', 'Vigilantes y guardias'), ('8342', 'B', 'Conductores de pasajeros'), ('5312', 'C', 'Policías y agentes de tránsito'),
              ('8341', 'D', 'Conductores de carga'), ('4111', 'E', 'Comerciantes en establecimientos')]
OMITIDAS = {'2172', '2332'}  # excluidas de la vista por decisión editorial (siguen en la referencia nacional)

f1 = lambda x: '%.1f' % x
pct = lambda x, n=1: ('%.' + str(n) + 'f%%') % (x * 100)
mill = lambda x: '%.1f millones' % (x / 1e6)
miles = lambda n: '{:,}'.format(int(n))
pesos = lambda x: '$%.2f' % x


def cargar():
    D = json.load(open(os.path.join(AQUI, 'agregados.json'), encoding='utf-8'))
    P = D['horas_por_ocupacion']['pais']
    T = D['distribucion_y_top3']
    U = D['umbrales']
    # ---- Universo: coincide con el cuadro 2 del comunicado 703/26 (seis categorías de duración de la jornada) ----
    cuadro2 = [1626263, 3915612, 9838979, 30039379, 13976474, 765735]
    assert sum(cuadro2) == D['controles'][1] == 60162442 and U['mas48']['personas'] == cuadro2[4]
    assert D['controles'] == [186521, 60162442, 178355, 57770444] and P['N'] == 57770444
    # ---- Cifras del texto, comprobadas contra los agregados ----
    assert D['mediana_horas'] == 45 and f1(D['promedio']['estimacion']) == '42.0'
    assert pct(P['under45'] / P['N']) == '47.7%' and pct(P['ge45'] / P['N']) == '52.3%' and mill(P['ge45']) == '30.2 millones'
    assert [pct(T[k]['estimacion']) for k, _ in RANGOS] == ['10.5%', '13.3%', '23.9%', '28.1%', '13.0%', '11.1%']
    assert sum(T[k]['personas'] for k, _ in RANGOS) == P['N']
    assert pct(U['mas40']['estimacion']) == '54.2%' and pct(U['almenos48']['estimacion']) == '41.7%' and mill(D['controles'][1]) == '60.2 millones'
    assert mill(U['mas40']['personas']) == '32.6 millones' and mill(U['almenos48']['personas']) == '25.1 millones'
    assert U['almenos48']['personas'] / U['mas40']['personas'] > .75
    assert [pct(D['tramos'][k]['estimacion']) for k in ('41', '48', '49', '60')] == ['12.5%', '18.4%', '12.5%', '10.7%']
    assert mill(U['almenos60']['personas']) == '6.4 millones' and pct(T['tres']['estimacion']) == '4.3%' and pct(T['tres_60']['estimacion']) == '18.8%'
    R = sorted(D['ranking'].items(), key=lambda kv: -kv[1]['estimacion'])
    assert len(R) == 171 and [k for k, _ in R[:3]] == ['5312', '5313', '8342'] and sum(1 for _, v in R if v['estimacion'] > 48) == 14
    assert [f1(v['estimacion']) for _, v in R[:3]] == ['64.6', '58.3', '57.1'] and f1(D['ranking']['8341']['estimacion']) == '52.1'
    C = D['completa']
    assert (f1(C['1']['hogar']), f1(C['2']['hogar']), f1(C['1']['media']['estimacion']), f1(C['2']['media']['estimacion'])) == ('7.9', '22.1', '52.7', '60.4')
    assert f1(C['1']['economico'] - C['2']['economico']) == '6.6' and f1(C['2']['media']['estimacion'] - C['1']['media']['estimacion']) == '7.6'
    F = D['comparacion_formalidad']
    assert (f1(F['todas']['formal']['media_horas']['valor']), f1(F['todas']['informal']['media_horas']['valor'])) == ('46.1', '38.8')
    assert (f1(F['desde35']['formal']['media_horas']['valor']), f1(F['desde35']['informal']['media_horas']['valor'])) == ('48.1', '49.9')
    assert round(F['todas']['informal']['menos35']['valor'] * 100) == 36 and round(F['todas']['formal']['menos35']['valor'] * 100) == 9
    assert (pct(F['todas']['informal']['subocupacion']['valor']), pct(F['todas']['formal']['subocupacion']['valor'])) == ('10.3%', '2.8%')
    TF = D['tramos_formales_e_informales']
    assert [pct(x) for x in TF['2']] == ['15.1%', '25.1%', '24.3%'] and [pct(x) for x in TF['1']] == ['11.4%', '14.5%', '24.1%']
    I = D['ingreso']
    assert [f1(I[k]['estimacion']) for k, _ in INGRESO] == ['33.0', '38.6', '46.4', '46.3', '45.5', '46.5']
    assert pct(I['7']['N'] / P['N']) == '8.5%'
    Q = D['dispersion']
    assert len(Q) == 107 and not (OMITIDAS & set(Q)) and abs(D['referencia']['mediana'] - 52.08333) < 1e-6
    assert (f1(Q['8342']['horas']), f1(Q['8341']['horas']), pesos(Q['8342']['mediana']), pesos(Q['8341']['mediana'])) == ('57.7', '52.3', '$50.00', '$59.20')
    return D


# ------------------------------------------------------------------ componentes
def h(n):
    return ('%.1f' % n) + ' h'


def filas_barras(filas, vmax, linea=40, clase='', pre=''):
    """Barras horizontales en HTML. filas: [dict(nombre, ej, valor, color, hi)]. La línea discontinua marca 40 horas."""
    lp = linea / vmax * 100
    ax = '<div class="pj-r pj-ax" aria-hidden="true"><span></span><div class="pj-b"><s style="left:%.2f%%">%d horas</s></div><span></span></div>' % (lp, linea)
    out = []
    for r in filas:
        out.append('<div class="pj-r%s"><div class="pj-l"><b>%s</b>%s</div><div class="pj-b"><i style="width:%.2f%%;background:%s"></i><s style="left:%.2f%%"></s></div>'
                   '<span class="pj-v">%s</span></div>' % (' is-hi' if r.get('hi') else '', esc(r['nombre']), ('<small>Ej. %s.</small>' % esc(r['ej'])) if r.get('ej') else '',
                                                           r['valor'] / vmax * 100, r['color'], lp, h(r['valor'])))
    return '<div class="pub-html pj-rows%s">%s%s%s</div>' % ((' ' + clase) if clase else '', pre, ax, ''.join(out))


def tabla(enc, filas):
    return [enc] + filas


# ------------------------------------------------------------------ 01 · barra apilada al 100 %
def fig01(D, refs, au):
    P, T = D['horas_por_ocupacion']['pais'], D['distribucion_y_top3']
    seg = ''
    for i, (k, lab) in enumerate(RANGOS):
        col = (FRIO + CALIDO)[i]
        claro = i in (0, 1, 3)
        seg += ('<div class="pj-seg%s" style="flex-basis:%.4f%%;background:%s"><b>%s</b></div>' % (' is-claro' if claro else '', T[k]['estimacion'] * 100, col, pct(T[k]['estimacion'])))
    eje = ''.join('<span style="flex-basis:%.4f%%">%s</span>' % (T[k]['estimacion'] * 100, lab.replace(' h', '').replace(' a ', '–').replace('60 o más', '60+')) for k, lab in RANGOS)
    ley = ''.join('<li><i style="background:%s"></i><span>%s</span><b>%s</b><small>%s</small></li>' % (
        (FRIO + CALIDO)[i], lab, pct(T[k]['estimacion']), mill(T[k]['personas'])) for i, (k, lab) in enumerate(RANGOS))
    debajo = P['under45'] / P['N']
    html = ('<div class="pub-html pj-f1">'
            '<div class="pj-f1-g"><p class="pj-g is-frio"><b>%s</b><span>Menos de 45 h</span></p><p class="pj-g is-calido"><b>%s</b><span>45 h o más</span></p></div>'
            '<div class="pj-f1-bar" style="--m:%.4f%%" role="img" aria-label="Barra al 100%%: 1 a 19 h, 10.5%%; 20 a 34 h, 13.3%%; 35 a 44 h, 23.9%%; 45 a 48 h, 28.1%%; 49 a 59 h, 13.0%%; 60 h o más, 11.1%%. La mediana, 45 horas, separa el 47.7%% del 52.3%%.">'
            '<div class="pj-segs">%s</div><span class="pj-med"><b>45 h</b><i>mediana</i></span></div>'
            '<div class="pj-f1-eje" aria-hidden="true">%s</div><p class="pj-f1-ex" aria-hidden="true">Horas trabajadas por semana</p>'
            '<ul class="pj-f1-ley">%s</ul>'
            '<dl class="pj-kpi"><div><dt>%s</dt><dd>Promedio semanal</dd></div><div><dt class="is-calido">%s</dt><dd>Personas trabajaron 45 horas o más</dd></div></dl>'
            '</div>') % (pct(debajo), pct(1 - debajo), debajo * 100, seg, eje, ley,
                         '%d h' % round(D['promedio']['estimacion']), mill(P['ge45']).replace(' millones', ' millones'))
    return figura('grafica-01', 1, 'La jornada mediana en México fue de 45 horas',
                  'Distribución de las personas ocupadas según las horas que trabajaron en la semana, julio a septiembre de 2026.',
                  html, '', refs['micro'],
                  tabla(['Horas semanales', 'Personas', 'Porcentaje'], [[lab, miles(T[k]['personas']), pct(T[k]['estimacion'])] for k, lab in RANGOS] +
                        [['Menos de 45 h', miles(P['under45']), pct(debajo)], ['45 h o más', miles(P['ge45']), pct(1 - debajo)]]),
                  [('Datos agregados (JSON)', au + 'jornadas-003-datos.json')],
                  nota='Base: 57.8 millones de personas ocupadas con horas válidas. La mediana fue de 45 horas y el promedio, 42. Los porcentajes se redondean por separado.',
                  clase='is-marco is-html')


# ------------------------------------------------------------------ 02 · retícula de 100 puntos
def fig02(D, refs, au):
    U, TR, base = D['umbrales'], D['tramos'], D['controles'][1]
    claves = [('41', 'De 41 a 47 horas'), ('48', 'Exactamente 48 horas'), ('49', 'De 49 a 59 horas'), ('60', '60 horas o más')]
    exact = [TR[k]['estimacion'] * 100 for k, _ in claves]
    total = round(U['mas40']['estimacion'] * 100)
    n = [math.floor(x) for x in exact]
    for i in sorted(range(4), key=lambda i: -(exact[i] - n[i]))[:total - sum(n)]:
        n[i] += 1
    assert sum(n) == 54
    colores = sum(([RANGOS4[i]] * n[i] for i in range(4)), []) + [NEUTRO] * (100 - sum(n))
    cel, gap = 26, 6
    pts = ''.join('<circle cx="%d" cy="%d" r="%d" fill="%s"/>' % ((i % 10) * (cel + gap) + cel // 2, (i // 10) * (cel + gap) + cel // 2, cel // 2, c) for i, c in enumerate(colores))
    W = 10 * cel + 9 * gap
    svg = ('<svg class="pj-waffle" viewBox="0 0 %d %d" role="img" aria-label="De cada 100 personas ocupadas, 54 trabajaron más de 40 horas: 12.5 de 41 a 47, 18.4 exactamente 48, '
           '12.5 de 49 a 59 y 10.7 sesenta o más." xmlns="http://www.w3.org/2000/svg">%s</svg>') % (W, W, pts)
    ley = ''.join('<li><i style="background:%s"></i><span>%s</span><b>%s</b><small>%s</small></li>' % (RANGOS4[i], lab, pct(TR[k]['estimacion']), mill(TR[k]['personas']))
                  for i, (k, lab) in enumerate(claves))
    html = ('<div class="pub-html pj-f2"><div class="pj-f2-w">%s</div><div class="pj-f2-t">'
            '<p class="pj-big"><b>%s</b> trabajó más de 40 horas</p><ul class="pj-ley">%s</ul>'
            '<p class="pj-brk"><b>%s</b> trabajó 48 horas o más <small>(las tres últimas categorías)</small></p>'
            '<p class="pj-rest"><i></i>Resto: 40 horas o menos, ausentes temporales o sin jornada precisada</p></div></div>') % (
        svg, pct(U['mas40']['estimacion']), ley, pct(U['almenos48']['estimacion']))
    return figura('grafica-02', 2, 'El 54.2% trabajó más de 40 horas semanales', 'Base: 60.2 millones de personas ocupadas de 15 años o más.',
                  html, '', refs['micro'],
                  tabla(['Horas semanales', 'Personas', 'Porcentaje'], [[lab, miles(TR[k]['personas']), pct(TR[k]['estimacion'])] for k, lab in claves] +
                        [['Más de 40 horas', miles(U['mas40']['personas']), pct(U['mas40']['estimacion'])], ['48 horas o más', miles(U['almenos48']['personas']), pct(U['almenos48']['estimacion'])]]),
                  [('Datos agregados (JSON)', au + 'jornadas-003-datos.json')],
                  nota='Cada punto representa aproximadamente un punto porcentual; por redondeo, una categoría puede mostrar un punto más que su porcentaje. '
                       'La base incluye a quienes estuvieron temporalmente ausentes o no precisaron su jornada.',
                  clase='is-marco is-html')


# ------------------------------------------------------------------ 03 · nueve divisiones
def fig03(D, refs, au):
    dv = sorted(D['divisiones'].items(), key=lambda kv: -kv[1]['estimacion'])
    filas = [dict(nombre=DIVISIONES[k][0], ej=DIVISIONES[k][1], valor=v['estimacion'], color=DIV_COL[k], hi=i == 0)
             for i, (k, v) in enumerate(dv)]
    return figura('grafica-03', 3, 'Las nueve divisiones del trabajo en México', 'Horas semanales en promedio por división ocupacional del SINCO. La línea punteada marca 40 horas.',
                  filas_barras(filas, 60, clase='pj-f3'), '', refs['sinco'],
                  tabla(['División SINCO', 'Horas promedio', 'IC 95%'], [['%s · %s' % (k, DIVISIONES[k][0]), f1(v['estimacion']), '%s–%s' % (f1(v['inf']), f1(v['sup']))] for k, v in dv]),
                  [('Datos agregados (JSON)', au + 'jornadas-003-datos.json')], clase='is-marco is-html')


# ------------------------------------------------------------------ 04 · tres ocupaciones
def fig04(D, refs, au):
    R, HO, T = D['ranking'], D['horas_por_ocupacion'], D['distribucion_y_top3']
    tres = [('5312', 'Policías y agentes de tránsito'), ('5313', 'Vigilantes y guardias en establecimientos'), ('8342', 'Conductores de transporte de pasajeros')]
    cols = ''
    for i, (k, nom) in enumerate(tres):
        s = HO[k]['share60']
        cols += ('<li style="--c:%s"><span class="pj-rank">%d</span><h4>%s</h4><small>SINCO %s</small><p class="pj-h">%s<span>h por semana en promedio</span></p>'
                 '<div class="pj-mini" role="img" aria-label="%s llegó a 60 horas o más"><i style="width:%.2f%%"></i></div><p class="pj-mini-t"><b>%s</b> llegó a 60 horas o más</p></li>') % (
            DIV_COL[k[0]], i + 1, esc(nom), k, f1(R[k]['estimacion']), pct(s), s * 100, pct(s))
    t60 = T['tres_60']['estimacion']
    html = ('<div class="pub-html pj-f4"><ol class="pj-tres">%s</ol>'
            '<div class="pj-f4-b"><p><b>%s</b> de todas las jornadas de 60 horas o más correspondió a estas tres ocupaciones: <b class="pj-strong">casi 1 de cada 5</b>.</p>'
            '<div class="pj-f4-bar" role="img" aria-label="18.8%% de las jornadas de 60 horas o más"><i style="width:%.2f%%"></i></div></div></div>') % (cols, pct(t60), t60 * 100)
    return figura('grafica-04', 4, 'Las tres ocupaciones con jornadas más largas en México', 'Promedio semanal entre 171 ocupaciones analizadas, con al menos 150 casos cada una.',
                  html, '', refs['sinco'],
                  tabla(['Ocupación (SINCO)', 'Horas promedio', 'IC 95%', 'Llegó a 60 h o más'], [['%s · %s' % (k, R[k]['nombre']), f1(R[k]['estimacion']), '%s–%s' % (f1(R[k]['inf']), f1(R[k]['sup'])), pct(HO[k]['share60'])] for k, _ in tres] +
                        [['Las tres ocupaciones, como parte de las jornadas de 60 h o más', '', '%s–%s' % (pct(T['tres_60']['inf']), pct(T['tres_60']['sup'])), pct(t60)]]),
                  [('Datos agregados (JSON)', au + 'jornadas-003-datos.json')],
                  nota='Mínimo de 150 casos por ocupación. El orden puede variar por error muestral.', clase='is-marco is-html')


# ------------------------------------------------------------------ 05 · diez ocupaciones
def fig05(D, refs, au):
    top = sorted(D['ranking'].items(), key=lambda kv: -kv[1]['estimacion'])[:10]
    filas = [dict(nombre=v['nombre'], ej=EJEMPLOS_TOP[i], valor=v['estimacion'], color=DIV_COL[k[0]], hi=i < 3) for i, (k, v) in enumerate(top)]
    presentes = []
    for k, _ in top:
        if k[0] not in presentes:
            presentes.append(k[0])
    cuenta = {d: sum(1 for k, _ in top if k[0] == d) for d in presentes}
    presentes.sort(key=lambda d: -cuenta[d])
    corto = {'5': 'Servicios personales y vigilancia', '8': 'Operadores y conductores de transporte', '1': 'Funcionarios, directores y jefes',
             '4': 'Comerciantes y ventas', '7': 'Artesanos, construcción y oficios', '2': 'Profesionistas y técnicos', '3': 'Auxiliares administrativos',
             '6': 'Actividades agropecuarias', '9': 'Actividades elementales'}
    pre = '<ul class="pj-key pj-f5-key">%s</ul>' % ''.join('<li><i style="background:%s"></i>%s <b>%d</b></li>' % (DIV_COL[d], corto[d], cuenta[d]) for d in presentes)
    return figura('grafica-05', 5, 'Diez ocupaciones con jornadas largas',
                  'Los diez promedios más altos de 171 ocupaciones con al menos 150 casos válidos cada una. La línea punteada marca 40 horas.',
                  filas_barras(filas, 70, clase='pj-f5', pre=pre), '', refs['sinco'],
                  tabla(['Grupo SINCO', 'Casos', 'Horas promedio', 'IC 95%'], [['%s · %s' % (k, v['nombre']), miles(v['n']), f1(v['estimacion']), '%s–%s' % (f1(v['inf']), f1(v['sup']))] for k, v in top]),
                  [('Datos agregados (JSON)', au + 'jornadas-003-datos.json')],
                  nota='El color indica la división ocupacional, como en la gráfica 3; el número, cuántas de las diez ocupaciones pertenecen a ella. Los ejemplos ilustran cada categoría; el promedio corresponde al grupo completo. Las posiciones cercanas pueden variar por el error muestral: '
                       'los intervalos de confianza al 95% están en «Datos».', clase='is-marco is-html')


# ------------------------------------------------------------------ 06 · líneas cruzadas: la brecha se invierte
def cruce_svg(D, modo):
    C = D['completa']
    if modo == 'ancho':
        W, H, xa, xb, yt, yb, fn, fv, fh, fd = 760, 400, 240, 530, 78, 340, 16, 30, 15, 15
    else:
        W, H, xa, xb, yt, yb, fn, fv, fh, fd = 380, 420, 112, 268, 86, 360, 14, 26, 13, 13
    Y = lambda v: yb - (yb - yt) * (v - 35) / 30
    o = []
    for x in (xa, xb):
        o.append('<line x1="%d" x2="%d" y1="%d" y2="%d" stroke="#D6D0C4" stroke-width="2"/>' % (x, x, yt - 10, yb + 8))
    cab = [('Solo trabajo', 'económico'), ('Trabajo económico más', 'hogar y cuidados')] if modo == 'ancho' else [('Solo trabajo', 'económico'), ('Económico más', 'hogar y cuidados')]
    for x, (l1, l2) in zip((xa, xb), cab):
        o.append(text(x, 22, l1, size=fh, weight=600, fill='#3A4651', anchor='middle'))
        o.append(text(x, 22 + fh + 4, l2, size=fh, weight=600, fill='#3A4651', anchor='middle'))
    ser = [('1', 'Hombres', VIOLETA, VIOLETA_T), ('2', 'Mujeres', TURQUESA, TURQUESA_T)]
    a = {k: Y(C[k]['economico']) for k, *_ in ser}
    b = {k: Y(C[k]['media']['estimacion']) for k, *_ in ser}
    for k, nom, col, ct in ser:
        o.append('<line x1="%d" x2="%d" y1="%.1f" y2="%.1f" stroke="%s" stroke-width="%d" stroke-linecap="round"/>' % (xa, xb, a[k], b[k], col, 7 if modo == 'ancho' else 6))
    for k, nom, col, ct in ser:
        for x, y in ((xa, a[k]), (xb, b[k])):
            o.append('<circle cx="%d" cy="%.1f" r="%d" fill="%s" stroke="#FBF9F4" stroke-width="3"/>' % (x, y, 10 if modo == 'ancho' else 8, col))
    # Rótulos: a la izquierda (valor económico) y a la derecha (total), nombre arriba del valor
    for k, nom, col, ct in ser:
        ya, yb2 = a[k], b[k]
        o.append(text(xa - 18, ya - fv * .55, nom, size=fn, weight=800, fill=ct, anchor='end'))
        o.append(text(xa - 18, ya + fv * .42, h(C[k]['economico']), size=fv, weight=800, fill=ct, anchor='end'))
        o.append(text(xb + 18, yb2 - fv * .55, nom, size=fn, weight=800, fill=ct, anchor='start'))
        o.append(text(xb + 18, yb2 + fv * .42, h(C[k]['media']['estimacion']), size=fv, weight=800, fill=ct, anchor='start'))
    # Diferencias dentro de cada cuña: antes y después del cruce
    d1 = f1(C['1']['economico'] - C['2']['economico'])
    d2 = f1(C['2']['media']['estimacion'] - C['1']['media']['estimacion'])
    # Diferencias al pie de cada columna: quién trabajó más en cada comparación
    for x, txt, col in ((xa, '+%s h para ellos' % d1, VIOLETA_T), (xb, '+%s h para ellas' % d2, TURQUESA_T)):
        o.append('<rect x="%.1f" y="%d" width="%.1f" height="%d" rx="%d" fill="%s"/>' % (x - len(txt) * fd * .29, yb + 18, len(txt) * fd * .58, fd + 14, (fd + 14) // 2, '#EDE8F6' if col == VIOLETA_T else '#DCEFEC'))
        o.append(text(x, yb + 18 + fd + 3, txt, size=fd, weight=800, fill=col, anchor='middle'))
    return ('<svg class="pub-svg" viewBox="0 0 %d %d" role="img" aria-labelledby="pj-cruce-%s" xmlns="http://www.w3.org/2000/svg"><title id="pj-cruce-%s">'
            'Solo con trabajo económico, los hombres sumaron %s y las mujeres %s: %s horas más para ellos. Al sumar el trabajo doméstico y de cuidados sin pago, '
            'las mujeres llegaron a %s y los hombres a %s: %s horas más para ellas.</title>%s</svg>') % (
        W, H, modo, modo, h(C['1']['economico']), h(C['2']['economico']), d1, h(C['2']['media']['estimacion']), h(C['1']['media']['estimacion']), d2, ''.join(o))


def fig06(D, refs, au):
    C = D['completa']
    banda = ('<div class="pj-f6-b"><p>Trabajo doméstico y de cuidados sin pago, por semana</p>'
             '<dl><div><dt>Hombres</dt><dd class="is-h">%s</dd></div><div><dt>Mujeres</dt><dd class="is-m">%s</dd></div></dl></div>') % (h(C['1']['hogar']), h(C['2']['hogar']))
    return figura('grafica-06', 6, 'Al sumar el trabajo en casa, la brecha se invierte', 'Horas semanales en México entre quienes reportaron ambos tiempos.',
                  cruce_svg(D, 'ancho') + banda, cruce_svg(D, 'movil') + banda, refs['micro'],
                  tabla(['Grupo', 'Trabajo económico (h)', 'Hogar y cuidados (h)', 'Total (h)', 'IC 95% del total'],
                        [[nom, f1(C[k]['economico']), f1(C[k]['hogar']), f1(C[k]['media']['estimacion']), '%s–%s' % (f1(C[k]['media']['inf']), f1(C[k]['media']['sup']))] for k, nom in (('1', 'Hombres'), ('2', 'Mujeres'))]),
                  [('Datos agregados (JSON)', au + 'jornadas-003-datos.json')],
                  nota='Solo se consideran cuidados exclusivos. Las cifras se redondean por separado y los totales se calculan antes de redondear.', clase='is-marco pj-f6')


# ------------------------------------------------------------------ 07 · formalidad, dos cortes
def par(titulo, fv, iv, vmax, msg, quien):
    b = lambda nom, v, cls: '<div class="pj-pr"><span>%s</span><div class="pj-pr-b"><i class="%s" style="width:%.3f%%"></i></div><b>%s</b></div>' % (nom, cls, v / vmax * 100, h(v))
    return ('<div class="pj-par"><h4>%s</h4>%s%s<p class="pj-dif %s">%s</p></div>') % (titulo, b('Formal', fv, 'is-for'), b('Informal', iv, 'is-inf'), quien, msg)


def fig07(D, refs, au):
    F = D['comparacion_formalidad']
    t, d = F['todas'], F['desde35']
    html = ('<div class="pub-html pj-f7"><ul class="pj-key"><li><i class="is-for"></i>Empleo formal</li><li><i class="is-inf"></i>Empleo informal</li></ul><div class="pj-f7-g">%s%s</div></div>') % (
        par('Todas las personas con jornada válida', t['formal']['media_horas']['valor'], t['informal']['media_horas']['valor'], 55,
            'En el empleo formal se trabajaron <b>7.3 horas más</b>.', 'is-for'),
        par('Solo quienes trabajaron 35 horas o más', d['formal']['media_horas']['valor'], d['informal']['media_horas']['valor'], 55,
            'En el empleo informal se trabajaron <b>1.8 horas más</b>.', 'is-inf'))
    assert f1(-t['diferencia_informal_menos_formal']['valor']) == '7.3' and f1(d['diferencia_informal_menos_formal']['valor']) == '1.8'
    return figura('grafica-07', 7, 'La informalidad tiene dos caras', 'Horas semanales en promedio según la formalidad del empleo principal.',
                  html, '', refs['micro'],
                  tabla(['Comparación', 'Formal (h)', 'Informal (h)', 'Diferencia informal − formal (IC 95%)'],
                        [['Todas las jornadas válidas', f1(t['formal']['media_horas']['valor']), f1(t['informal']['media_horas']['valor']),
                          '%s (%s a %s)' % (f1(t['diferencia_informal_menos_formal']['valor']), f1(t['diferencia_informal_menos_formal']['ic95'][0]), f1(t['diferencia_informal_menos_formal']['ic95'][1]))],
                         ['35 horas o más', f1(d['formal']['media_horas']['valor']), f1(d['informal']['media_horas']['valor']),
                          '%s (%s a %s)' % (f1(d['diferencia_informal_menos_formal']['valor']), f1(d['diferencia_informal_menos_formal']['ic95'][0]), f1(d['diferencia_informal_menos_formal']['ic95'][1]))]]),
                  [('Datos agregados (JSON)', au + 'jornadas-003-datos.json')],
                  nota='El 36% del grupo informal y el 8.6% del formal trabajaron menos de 35 horas. La composición de los grupos cambia entre comparaciones.',
                  clase='is-marco is-html')


# ------------------------------------------------------------------ 08 · barras agrupadas: por encima de 48 horas casi coinciden
GRUPOS8 = [('De 41 a', '47 horas'), ('Exactamente', '48 horas'), ('49 horas', 'o más')]


def tramos_svg(D, modo):
    TF = D['tramos_formales_e_informales']
    if modo == 'ancho':
        W, H, x0, x1, y0, yt, bw, gp, fv, fl, fd, fa = 760, 420, 60, 744, 296, 48, 76, 8, 19, 16, 21, 14
    else:
        W, H, x0, x1, y0, yt, bw, gp, fv, fl, fd, fa = 380, 400, 38, 372, 276, 48, 44, 6, 13.5, 13, 16, 12
    Y = lambda v: y0 - (y0 - yt) * v / .30
    slot = (x1 - x0) / 3
    o = ['<rect x="%.1f" y="%d" width="%.1f" height="%d" rx="14" fill="#FCF0D6"/>' % (x0 + 2 * slot + slot * .05, yt - 36, slot * .9, y0 + fd + fl * 2 + 58 - (yt - 36))]
    for v in (0, .10, .20, .30):
        o.append('<line x1="%d" x2="%d" y1="%.1f" y2="%.1f" stroke="#D6D0C4" stroke-dasharray="4 5"/>' % (x0, x1, Y(v), Y(v)))
        o.append(text(x0 - 8, Y(v) + 5, '%d%%' % round(v * 100), size=fa, fill=MUTE, anchor='end'))
    for g in range(3):
        fv_, iv_ = TF['2'][g], TF['1'][g]
        cx = x0 + slot * (g + .5)
        for val, col, ct, dx in ((fv_, TURQUESA, TURQUESA_T, -(bw + gp) / 2), (iv_, VIOLETA, VIOLETA_T, (bw + gp) / 2)):
            x = cx + dx - bw / 2
            o.append('<rect x="%.1f" y="%.1f" width="%d" height="%.1f" rx="4" fill="%s"/>' % (x, Y(val), bw, y0 - Y(val), col))
            o.append(text(cx + dx, Y(val) - 9, pct(val), size=fv, weight=800, fill=ct, anchor='middle'))
        l1, l2 = GRUPOS8[g]
        o.append(text(cx, y0 + fl + 12, l1, size=fl, weight=600, fill=INK, anchor='middle'))
        o.append(text(cx, y0 + fl * 2 + 16, l2, size=fl, weight=600, fill=INK, anchor='middle'))
        o.append(text(cx, y0 + fl * 2 + fd + 34, '%s pp' % f1(abs(fv_ - iv_) * 100), size=fd, weight=800, fill=INK, anchor='middle'))
    return ('<svg class="pub-svg" viewBox="0 0 %d %d" role="img" aria-labelledby="pj-tr-%s" xmlns="http://www.w3.org/2000/svg"><title id="pj-tr-%s">Porcentaje de personas con jornada válida '
            'por tramo de horas, empleo formal frente a informal: de 41 a 47 horas, %s y %s; exactamente 48 horas, %s y %s; 49 horas o más, %s y %s.</title>%s</svg>') % (
        W, H, modo, modo, pct(TF['2'][0]), pct(TF['1'][0]), pct(TF['2'][1]), pct(TF['1'][1]), pct(TF['2'][2]), pct(TF['1'][2]), ''.join(o))


def fig08(D, refs, au):
    TF = D['tramos_formales_e_informales']
    assert [f1(abs(TF['2'][g] - TF['1'][g]) * 100) for g in range(3)] == ['3.7', '10.7', '0.2']   # calculadas antes de redondear (25.1% − 14.5% redondeados darían 10.6)
    assert min(TF['2'][2], TF['1'][2]) > .23 and max(TF['2'][2], TF['1'][2]) < .25   # «casi 1 de cada 4»
    grupos = ['De 41 a 47 horas', 'Exactamente 48 horas', '49 horas o más']
    ley = '<ul class="pj-key"><li><i class="is-for"></i>Empleo formal</li><li><i class="is-inf"></i>Empleo informal</li></ul>'
    banda = '<div class="pj-f8-b"><p><b>Casi 1 de cada 4</b> personas trabajó más de 48 horas, tanto en el empleo formal como en el informal.</p></div>'
    return figura('grafica-08', 8, 'Por encima de 48 horas, las cifras casi coinciden', 'Porcentaje de personas ocupadas con jornada válida, según la formalidad de su empleo.',
                  ley + tramos_svg(D, 'ancho') + banda, ley + tramos_svg(D, 'movil') + banda, refs['micro'],
                  tabla(['Horas semanales', 'Formal', 'Informal', 'Diferencia (pp)'], [[g, pct(TF['2'][i]), pct(TF['1'][i]), f1(abs(TF['2'][i] - TF['1'][i]) * 100)] for i, g in enumerate(grupos)]),
                  [('Datos agregados (JSON)', au + 'jornadas-003-datos.json')],
                  nota='pp: puntos porcentuales de diferencia entre ambos grupos, calculados antes de redondear. Los porcentajes se calculan sobre todas las personas con jornada válida de cada grupo, incluidas quienes trabajaron menos de 35 horas.',
                  clase='is-marco pj-f8')


# ------------------------------------------------------------------ 09 · columnas: jornadas parecidas, ingresos distintos
CORTO9 = {'6': ('Sin', 'ingresos'), '1': ('Hasta', '1 SM'), '2': ('>1 a', '2 SM'), '3': ('>2 a', '3 SM'), '4': ('>3 a', '5 SM'), '5': ('Más de', '5 SM')}
COL9 = {'6': AZUL, '1': AMARILLO, '2': CORAL, '3': TURQUESA, '4': TURQUESA, '5': CORAL}


def ingreso_svg(D, modo):
    I = D['ingreso']
    if modo == 'ancho':
        W, H, x0, x1, y0, yt, fv, fl, fa, bwf = 760, 400, 50, 744, 316, 44, 21, 16, 14, .66
    else:
        W, H, x0, x1, y0, yt, fv, fl, fa, bwf = 380, 370, 28, 374, 294, 40, 14.5, 13.5, 12.5, .76
    Y = lambda v: y0 - (y0 - yt) * v / 50
    slot = (x1 - x0) / 6
    bw = slot * bwf
    o = []
    for v in range(0, 51, 10):
        o.append('<line x1="%d" x2="%d" y1="%.1f" y2="%.1f" stroke="#D6D0C4" stroke-dasharray="4 5"/>' % (x0, x1, Y(v), Y(v)))
        o.append(text(x0 - 7, Y(v) + 4, str(v), size=fa, fill=MUTE, anchor='end'))
    for n, (k, _) in enumerate(INGRESO):
        v = I[k]['estimacion']
        cx = x0 + slot * (n + .5)
        o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="4" fill="%s"/>' % (cx - bw / 2, Y(v), bw, y0 - Y(v), COL9[k]))
        o.append(text(cx, Y(v) - 9, h(v), size=fv, weight=800, fill=INK, anchor='middle'))
        l1, l2 = CORTO9[k]
        o.append(text(cx, y0 + fl + 10, l1, size=fl, weight=800, fill=INK, anchor='middle'))
        o.append(text(cx, y0 + fl * 2 + 14, l2, size=fl, weight=600, fill=INK, anchor='middle'))
    return ('<svg class="pub-svg" viewBox="0 0 %d %d" role="img" aria-labelledby="pj-in-%s" xmlns="http://www.w3.org/2000/svg"><title id="pj-in-%s">Horas semanales en promedio según el ingreso '
            'mensual: %s.</title>%s</svg>') % (W, H, modo, modo, '; '.join('%s, %s' % (nom, h(I[k]['estimacion'])) for k, nom in INGRESO), ''.join(o))


def fig09(D, refs, au):
    I = D['ingreso']
    sup = [I[k]['estimacion'] for k in ('2', '3', '4', '5')]
    assert (f1(min(sup)), f1(max(sup))) == ('45.5', '46.5')
    msg = '<p class="pj-f9-c">A partir de más de un salario mínimo, las jornadas promedio oscilan entre %s y %s horas.</p>' % (f1(min(sup)), f1(max(sup)))
    return figura('grafica-09', 9, 'Jornadas parecidas, ingresos distintos', 'Horas semanales de trabajo en promedio, según el ingreso mensual en salarios mínimos (SM).',
                  ingreso_svg(D, 'ancho') + msg, ingreso_svg(D, 'movil') + msg, refs['micro'],
                  tabla(['Ingreso mensual', 'Horas promedio', 'IC 95%', 'Personas'], [[nom, f1(I[k]['estimacion']), '%s–%s' % (f1(I[k]['inf']), f1(I[k]['sup'])), miles(I[k]['N'])] for k, nom in INGRESO]),
                  [('Datos agregados (JSON)', au + 'jornadas-003-datos.json')],
                  nota='En coral, los dos grupos comparados en el texto: su diferencia estimada, 0.11 horas (IC del 95% de −1.3 a 1.5), no es estadísticamente significativa. '
                       'Se excluye al 8.5% de personas con jornada válida que no especificó su ingreso.',
                  clase='is-marco pj-f9')


# ------------------------------------------------------------------ 10 · dispersión interactiva
def dispersion_svg(D, modo, sel='8342'):
    Q, ref = D['dispersion'], D['referencia']['mediana']
    W, H, x0, x1, y0, y1, fs, r1, r2 = (760, 470, 56, 740, 430, 34, 13, 4.6, 6.2) if modo == 'ancho' else (380, 470, 40, 370, 430, 30, 11, 4, 5.4)
    X = lambda v: x0 + (x1 - x0) * (v - 10) / 60
    Y = lambda v: y0 - (y0 - y1) * v / 125
    o = ['<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#FBE3DE"/>' % (X(40), Y(ref), X(70) - X(40), y0 - Y(ref))]
    for p in (0, 25, 50, 75, 100, 125):
        o.append('<line x1="%d" x2="%d" y1="%.1f" y2="%.1f" stroke="#DAD5CB"/>' % (x0, x1, Y(p), Y(p)))
        o.append(text(x0 - 6, Y(p) + 4, '$%d' % p, size=fs, fill=MUTE, anchor='end'))
    for t in (10, 20, 30, 40, 50, 60, 70):
        o.append(text(X(t), y0 + 20, str(t), size=fs, fill=MUTE, anchor='middle'))
    o.append('<line x1="%.1f" x2="%.1f" y1="%d" y2="%d" stroke="%s" stroke-dasharray="4 4"/>' % (X(40), X(40), y1 - 6, y0, INK))
    o.append('<line x1="%d" x2="%d" y1="%.1f" y2="%.1f" stroke="%s" stroke-dasharray="4 4"/>' % (x0, x1, Y(ref), Y(ref), INK))
    o.append(text(X(40) + 6, y1 + 4, '40 horas', size=fs, weight=700, fill=INK))
    o.append(text(x0 + 6, Y(ref) - 6, ('Mediana nacional: %s por hora' if modo == 'ancho' else 'Mediana: %s') % pesos(ref), size=fs, weight=700, fill=INK))
    o.append(text(x0 - (36 if modo == 'ancho' else 30), y1 - 14, 'Mediana de ingreso por hora', size=fs, weight=700, fill=INK))
    o.append(text((x0 + x1) / 2, H - 6, 'Horas semanales en promedio', size=fs, weight=700, fill=INK, anchor='middle'))
    claves = [k for k, _, _ in DESTACADAS]
    for k in [k for k in sorted(Q) if k not in claves] + claves:
        d = Q[k]
        col = (CORAL if d['mediana'] < ref else TURQUESA) if d['horas'] > 40 else '#B5C3D3'
        es = k in claves
        o.append('<circle class="pj-pt" data-k="%s" cx="%.1f" cy="%.1f" r="%.1f" fill="%s" stroke="#fff" stroke-width=".8"><title>%s · %s · %s por hora</title></circle>' % (
            k, X(d['horas']), Y(d['mediana']), r2 if es else r1, col, esc(d['nombre']), h(d['horas']), pesos(d['mediana'])))
    off = {'5313': (10, 22), '8342': (-2, -12), '5312': (0, -12), '8341': (-8, -14), '4111': (0, 26)}
    for k, L, _ in DESTACADAS:
        d = Q[k]
        o.append(text(X(d['horas']) + off[k][0], Y(d['mediana']) + off[k][1], L, size=fs + 1, weight=800, fill=INK, anchor='middle',
                      extra=' paint-order="stroke" stroke="#FBF9F4" stroke-width="3" pointer-events="none"'))
    s = Q[sel]
    o.append('<circle class="pj-sel" cx="%.1f" cy="%.1f" r="%.1f" fill="none" stroke="%s" stroke-width="2" pointer-events="none"/>' % (X(s['horas']), Y(s['mediana']), r2 + 5, INK))
    return ('<svg class="pub-svg" data-pj-sc data-modo="%s" viewBox="0 0 %d %d" role="img" aria-labelledby="pj-sc-%s" xmlns="http://www.w3.org/2000/svg"><title id="pj-sc-%s">'
            'Dispersión de 107 ocupaciones: horas semanales promedio frente a la mediana del ingreso por hora</title>%s</svg>') % (modo, W, H, modo, modo, ''.join(o))


def fig10(D, refs, au):
    Q, ref = D['dispersion'], D['referencia']['mediana']
    s = Q['8342']
    opts = ''.join('<option value="%s"%s>%s</option>' % (k, ' selected' if k == '8342' else '', esc(Q[k]['nombre'])) for k in sorted(Q, key=lambda k: Q[k]['nombre'].lower()))
    atajos = ''.join('<button type="button" data-pj-elige="%s"><b>%s</b>%s</button>' % (k, L, esc(c)) for k, L, c in DESTACADAS)
    ley = ('<ul class="pj-key pj-sc-ley"><li><i style="background:%s"></i>Más de 40 horas y menos de %s por hora</li><li><i style="background:%s"></i>Más de 40 horas y %s por hora o más</li>'
           '<li><i style="background:#B5C3D3"></i>Hasta 40 horas</li></ul>') % (CORAL, pesos(ref), TURQUESA, pesos(ref))
    ctl = ('<div class="pj-sc-ctl"><label for="pj-pick">Elige una ocupación o selecciona un punto</label><select id="pj-pick" data-pj-pick>%s</select>'
           '<div class="pj-read" aria-live="polite" data-pj-read><b>%s</b>%s semanales en promedio · %s por hora de mediana'
           '<small>IC 95%% de la mediana de %s a %s · %s casos · Cobertura de %s</small></div>'
           '<div class="pj-atajos" role="group" aria-label="Ocupaciones destacadas">%s</div>'
           '<p class="pj-sc-n">El intervalo de confianza del 95%% indica la precisión de la mediana estimada para cada ocupación. La cobertura indica qué proporción de las personas con un solo empleo y jornada válida declaró un ingreso monetario positivo.</p></div>') % (
        opts, esc(s['nombre']), h(s['horas']), pesos(s['mediana']), pesos(s['inf']), pesos(s['sup']), miles(s['n']), pct(s['cobertura']), atajos)
    return figura('grafica-10', 10, 'Más horas no siempre significan ganar más por hora',
                  'Cada punto es una de 107 ocupaciones: su jornada promedio frente a la mediana de su ingreso por hora. Las líneas marcan 40 horas y %s por hora.' % pesos(ref),
                  ley + dispersion_svg(D, 'ancho'), ley + dispersion_svg(D, 'movil'), refs['micro'],
                  tabla(['Ocupación (SINCO)', 'Horas promedio', 'Mediana por hora', 'IC 95% de la mediana', 'Casos', 'Cobertura'],
                        [['%s · %s' % (k, Q[k]['nombre']), f1(Q[k]['horas']), pesos(Q[k]['mediana']), '%s–%s' % (pesos(Q[k]['inf']), pesos(Q[k]['sup'])), miles(Q[k]['n']), pct(Q[k]['cobertura'])]
                         for k in sorted(Q, key=lambda k: Q[k]['nombre'].lower())]),
                  [('Ocupaciones: horas e ingreso por hora (CSV)', au + 'jornadas-003-ocupaciones.csv'), ('Datos agregados (JSON)', au + 'jornadas-003-datos.json')],
                  nota=ctl, clase='is-marco pj-f10')


# ------------------------------------------------------------------ histograma explorable (sin número)
def hist_svg(D, modo):
    horas = D['horas']
    vals = [horas.get(str(i), 0) for i in range(1, 85)] + [sum(v for k, v in horas.items() if int(k) >= 85)]
    base = D['controles'][1]
    W, H, x0, x1, y0, fs = (900, 290, 40, 888, 240, 13) if modo == 'ancho' else (380, 250, 30, 372, 205, 11)
    step = (x1 - x0) / 85
    Y = lambda p: y0 - p * (y0 - 26) / 20
    o = []
    for p in (0, 5, 10, 15, 20):
        o.append('<line x1="%d" x2="%d" y1="%.1f" y2="%.1f" stroke="#DAD5CB"/>' % (x0, x1, Y(p), Y(p)))
        o.append(text(x0 - 6, Y(p) + 4, '%d%%' % p, size=fs, fill=MUTE, anchor='end'))
    for i, n in enumerate(vals):
        p = n * 100 / base
        hrs = i + 1
        col = (AZUL if hrs == 40 else '#A9C5E3') if hrs < 45 else (CORAL if hrs == 48 else '#F2B1A7')
        o.append('<rect class="pj-hb" data-i="%d" x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="%s"/>' % (i, x0 + i * step + step * .08, Y(p), step * .84, y0 - Y(p), col))
    for i in (9, 19, 29, 39, 47, 59, 69, 84):
        o.append(text(x0 + (i + .5) * step, y0 + 18, '85+' if i == 84 else str(i + 1), size=fs, fill=INK if i in (39, 47) else MUTE, weight=700 if i in (39, 47) else 500, anchor='middle'))
    for i in (39, 47):
        p = vals[i] * 100 / base
        o.append(text(x0 + (i + .5) * step + (0 if modo == 'ancho' else (-10 if i == 39 else 10)), Y(p) - 7, '%.1f%%' % p, size=fs + 1, weight=800, fill=INK, anchor='middle'))
    o.append('<line class="pj-hcur" x1="0" x2="0" y1="20" y2="%d" stroke="%s" stroke-width="1" opacity="0"/>' % (y0, INK))
    o.append(text((x0 + x1) / 2, H - 4, 'Horas trabajadas en la semana', size=fs, weight=700, fill=INK, anchor='middle'))
    return ('<svg class="pub-svg pj-hist" data-modo="%s" viewBox="0 0 %d %d" role="img" aria-label="Histograma: porcentaje de personas ocupadas por horas trabajadas en la semana. '
            'Los picos están en 48 horas (18.4%%) y 40 horas (13.4%%)." xmlns="http://www.w3.org/2000/svg">%s</svg>') % (modo, W, H, ''.join(o)), vals


def histograma(D, au):
    sw, vals = hist_svg(D, 'ancho')
    sm, _ = hist_svg(D, 'movil')
    base = D['controles'][1]
    top = sorted(((int(k), v) for k, v in D['horas'].items()), key=lambda kv: -kv[1])[:10]
    assert [k for k, _ in top] == [48, 40, 45, 60, 30, 50, 54, 36, 56, 42]
    filas = ''.join('<tr><td>%d</td><td>%d h</td><td>%s</td><td>%s</td></tr>' % (i + 1, k, miles(v), '%.1f%%' % (v * 100 / base)) for i, (k, v) in enumerate(top))
    return ('<details class="pj-hd" id="explora-horas"><summary><span>Explora cuántas personas trabajaron cada número de horas</span><i aria-hidden="true"></i></summary>'
            '<div class="pj-hd-c"><p class="pj-hd-t">Dos jornadas destacan: 48 y 40 horas</p>'
            '<p class="pj-hd-s">Porcentaje del total de personas ocupadas según las horas que trabajaron en la semana. Toca o recorre las barras con el cursor o las flechas del teclado.</p>'
            '<div class="pj-hd-g" tabindex="0" role="group" aria-label="Histograma de horas; usa las flechas izquierda y derecha para recorrerlo" data-pj-hist>'
            '<div class="v-w">%s</div><div class="v-m">%s</div></div>'
            '<p class="pj-hd-r" aria-live="polite" data-pj-hread>48 horas · 11,092,176 personas · 18.44%%</p>'
            '<p class="pj-hd-n">La última barra agrupa las jornadas de 85 horas o más. En azul, menos de 45 horas; en coral, 45 horas o más.</p>'
            '<div class="pub-tw"><table class="pj-hd-tb"><caption>Las diez jornadas más frecuentes en México</caption><thead><tr><th scope="col">Lugar</th><th scope="col">Horas semanales</th>'
            '<th scope="col">Personas estimadas</th><th scope="col">Porcentaje</th></tr></thead><tbody>%s</tbody></table></div>'
            '<p class="pub-fig-ref">Fuente: elaboración de Sin Sesgo con microdatos de la <a href="#fuente-inegi-enoe-micro">ENOE del INEGI, 3T 2026</a>. <span class="pub-sig">· <a class="pub-dom" href="https://sinsesgo.com"><b>sinsesgo.com</b></a></span></p></div></details>') % (sw, sm, filas), vals


# ------------------------------------------------------------------ encabezado, portada y biblioteca
def hero_svg(D, w=520, h=330, uid='hero-003', rotulo=True):
    """La jornada mediana (45 h) frente a la semana de 40 horas, en una regla de 35 a 50 horas."""
    assert D['mediana_horas'] == 45
    top = sorted(D['horas'].items(), key=lambda kv: -kv[1])[0][0]
    assert top == '48'
    e = w / 520
    m = 26 * e
    X = lambda v: m + (w - 2 * m) * (v - 35) / 15
    o = []
    if rotulo:
        o.append(text(m, 22 * e, 'LA SEMANA LABORAL EN MÉXICO', size=round(13 * max(e, 1.05)), weight=700, fill='#A9B4BE', extra=' letter-spacing="1.2"'))
    o.append('<text x="%.1f" y="%.1f" text-anchor="middle" font-family="%s" font-size="%.1f" fill="#FBF6EE">45<tspan font-size="%.1f" dx="%.1f">h</tspan></text>' % (
        w / 2, 168 * e, SERIF.replace("'", '&#39;'), 158 * e, 60 * e, 4 * e))
    o.append(text(w / 2, 204 * e, 'Jornada mediana semanal', size=round(19 * max(e, .95)), weight=600, fill='#C9D1D8', anchor='middle'))
    yl = 272 * e
    o.append(text((X(40) + X(45)) / 2, yl - 18 * e, '+5 horas', size=round(20 * max(e, .95)), weight=800, fill='#F2A497', anchor='middle'))
    o.append('<line x1="%.1f" x2="%.1f" y1="%.1f" y2="%.1f" stroke="#55626F" stroke-width="%.1f"/>' % (X(35), X(50), yl, yl, 3 * e))
    o.append('<line x1="%.1f" x2="%.1f" y1="%.1f" y2="%.1f" stroke="%s" stroke-width="%.1f" stroke-linecap="round"/>' % (X(40), X(45), yl, yl, CORAL, 9 * e))
    for v in (35, 40, 48, 50):
        col = '#7FD6CB' if v == 48 else '#8E9AA6'
        o.append('<line x1="%.1f" x2="%.1f" y1="%.1f" y2="%.1f" stroke="%s" stroke-width="%.1f"/>' % (X(v), X(v), yl - 12 * e, yl + 12 * e, col, 2.5 * e))
    o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" stroke="#1B2530" stroke-width="%.1f"/>' % (X(45), yl, 11 * e, CORAL, 2 * e))
    for v in (35, 40, 45, 48, 50):
        col = '#F2A497' if v == 45 else ('#7FD6CB' if v == 48 else '#A9B4BE')
        o.append(text(X(v), yl + 40 * e, str(v), size=round(22 * max(e, .9)), weight=800 if v in (45, 48) else 600, fill=col, anchor='middle'))
    return ('<svg class="pub-svg" data-pj-hero viewBox="0 0 %d %d" role="img" aria-labelledby="%s" xmlns="http://www.w3.org/2000/svg"><title id="%s">La jornada mediana '
            'semanal en México fue de 45 horas: cinco más que la semana de 40 horas. La jornada más frecuente fue de 48 horas.</title>%s</svg>') % (w, round(h), uid, uid, ''.join(o))


def construir(ctx):
    D = cargar()
    REFS = ctx.get('refs') or {}
    from pubkit import referencias
    R = referencias(ctx['datos']['fuentes'])
    au = ctx['assets_url']
    refs = {'micro': [(R['inegi-enoe-micro'], '#fuente-inegi-enoe-micro')],
            'sinco': [(R['inegi-enoe-micro'], '#fuente-inegi-enoe-micro'), (R['inegi-enoe-sinco'], '#fuente-inegi-enoe-sinco')]}
    figs = {('fig-%02d' % i): f(D, refs, au) for i, f in enumerate([fig01, fig02, fig03, fig04, fig05, fig06, fig07, fig08, fig09, fig10], 1)}
    figs['HISTOGRAMA'] = histograma(D, au)[0]
    figs['HERO'] = '<div class="v-w">%s</div><div class="v-m">%s</div>' % (hero_svg(D), hero_svg(D, w=380, h=245, uid='hero-003-m'))
    figs['HERO_PORTADA'] = hero_svg(D, w=600, h=385, uid='portada-003')
    figs['HERO_BIBLIOTECA'] = hero_svg(D, w=520, h=330, uid='bib-003', rotulo=False)
    return figs, []


def bloques(ctx):
    D = cargar()
    P, U, T = D['horas_por_ocupacion']['pais'], D['umbrales'], D['distribucion_y_top3']
    cifras = ('<dl class="pub-stats"><div class="is-t"><dt>48 h</dt><dd>Jornada más frecuente</dd></div>'
              '<div class="is-c"><dt>%s</dt><dd>Trabajó más de 40 horas</dd></div></dl><p class="pub-hero-src">Fuente: ENOE, 3T 2026, INEGI.</p>') % pct(U['mas40']['estimacion'])
    resumen = hallazgos([
        ('45 horas', 'trabajó la persona de en medio: cinco más que la semana de 40.', 'grafica-01', 'Gráfica 1'),
        ('18.8%', 'de las jornadas de 60 horas o más correspondió a policías, vigilantes y conductores de pasajeros.', 'grafica-04', 'Gráfica 4'),
        ('7.6 horas', 'más a la semana acumularon las mujeres al sumar el trabajo en casa.', 'grafica-06', 'Gráfica 6')])
    # Datos descargables: el objeto agregado tal cual y la tabla de la dispersión
    Q = D['dispersion']
    buf = io.StringIO()
    wr = csv.writer(buf)
    wr.writerow(['sinco', 'ocupacion', 'horas_promedio', 'mediana_ingreso_hora', 'ic95_inf', 'ic95_sup', 'casos', 'personas', 'cobertura'])
    for k in sorted(Q):
        d = Q[k]
        wr.writerow([k, d['nombre'], d['horas'], d['mediana'], d['inf'], d['sup'], d['n'], d['N'], d['cobertura']])
    datos_js = {'horas': D['horas'], 'base': D['controles'][1],
                'q': {k: [v['nombre'], round(v['horas'], 4), round(v['mediana'], 5), round(v['inf'], 5), round(v['sup'], 5), v['n'], round(v['cobertura'], 4)] for k, v in Q.items()}}
    script = ('<script type="application/json" id="pj-datos">%s</script><script src="/assets/js/pub-jornadas.js" defer></script>'
              % json.dumps(datos_js, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/'))
    metodo = open(os.path.join(AQUI, 'metodologia.html'), encoding='utf-8').read()
    destacada = '<dl class="pub-stats"><div><dt>45 h</dt><dd>Jornada mediana</dd></div><div><dt>42 h</dt><dd>Promedio semanal</dd></div><div><dt>%s</dt><dd>Más de 40 horas</dd></div><div><dt>6.4 M</dt><dd>Trabajaron 60 horas o más</dd></div></dl>' % pct(U['mas40']['estimacion'])
    return {'cifras': cifras, 'metodo': metodo, 'destacada': destacada,
            'marcadores': {'RESUMEN': resumen, 'SCRIPT': script},
            'archivos': [('jornadas-003-datos.json', json.dumps(D, ensure_ascii=False, indent=1)), ('jornadas-003-ocupaciones.csv', buf.getvalue())],
            'descargas': [('jornadas-003-datos.json', 'Datos agregados (JSON)', 'Todas las estimaciones de la investigación, con intervalos de confianza'),
                          ('jornadas-003-ocupaciones.csv', 'Horas e ingreso por hora de 107 ocupaciones (CSV)', 'Base de la gráfica 10: promedio de horas, mediana del ingreso por hora, IC 95 %, casos y cobertura')]}
