"""Contenido y gráficas de /investigacion-de-mercados (lo usa tools/build_paginas.py).

Dirección creativa: periodismo de datos (referencia Latinometrics). Fondo marfil, titulares serif en azul mineral,
gráficas con título, etiquetas directas y nota de fuente. Paleta de visualización complementaria, solo para gráficas:
petróleo, jade, ámbar, lavanda y terracota, además de mineral, celeste y tinta. El coral queda para la conversión.

Cada gráfica dice qué tipo de resultado producimos para un cliente. Las ilustrativas llevan «Ilustrativo · datos
ficticios»; las reales citan su fuente (ENVIPE 2026 procesada en «¿Qué preocupa a México?», proyectos ya publicados en
/encuestas-electorales y la fórmula del margen de error).
"""
import json
import math
import os

AQUI = os.path.dirname(os.path.abspath(__file__))
INK, MIN, CEL, MUTE = '#17212B', '#3458A4', '#C4D7E4', '#5E6670'
PET, JADE, AMB, LAV, TER = '#377D86', '#82AD9A', '#E2AD73', '#9989B5', '#BF7563'
LINE, GRID = '#CFC8BA', '#E2DCD0'
ILUS = 'Ilustrativo · datos ficticios'


def esc(s):
    return str(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')


def _n(v):
    return ('%.1f' % v).rstrip('0').rstrip('.') if isinstance(v, float) else str(v)


def t(x, y, s, size=12, w=600, fill=INK, anchor='start', extra=''):
    return '<text x="%s" y="%s" font-size="%s" font-weight="%s" fill="%s" text-anchor="%s"%s>%s</text>' % (
        _n(x), _n(y), size, w, fill, anchor, extra, esc(s))


def svg(w, h, body, label):
    """SVG accesible: role=img con una descripción breve del resultado que muestra."""
    body = body.replace('class="mk-draw"', 'pathLength="1" class="mk-draw"')
    return '<svg viewBox="0 0 %d %d" role="img" aria-label="%s" focusable="false">%s</svg>' % (w, h, esc(label), body)


# ---------------------------------------------------------------- datos reales: ENVIPE 2026 (investigación 002)
def envipe():
    X = json.load(open(os.path.join(AQUI, 'publicaciones', 'que-preocupa-a-mexico', 'explorador.json'), encoding='utf-8'))
    return X['data'], X['precision'], X['topics']


# mismas abreviaturas que la investigación publicada (figuras.py de que-preocupa-a-mexico)
CORTO = {'Difusión de información falsa o engañosa a través de internet': 'Información falsa en internet',
         'Violencia o delitos cometidos a través de internet': 'Violencia o delitos en internet'}


def corto(t_):
    return CORTO.get(t_, t_)


# ================================================================ HÉROE (ilustrativas)
def heroe_barras():
    W, H, L = 400, 244, 96
    filas = [('Precio', 76, MIN), ('Calidad', 65, PET), ('Marca', 49, '#8FB0BC'), ('Servicio', 31, AMB), ('Ubicación', 21, TER)]
    o = []
    for i, (n, v, c) in enumerate(filas):
        y = 6 + i * 48
        o.append(t(0, y + 22, n, 15, 600, INK))
        o.append('<rect x="%d" y="%d" width="%.1f" height="32" fill="%s" stroke="%s" stroke-width="1" class="mk-grow" style="--j:%d"/>' % (L, y, (W - L - 52) * v / 80, c, INK, i))
        o.append(t(L + (W - L - 52) * v / 80 + 8, y + 22, '%d%%' % v, 15, 600, INK))
    return svg(W, H, ''.join(o), 'Gráfica ilustrativa: factores que determinan una compra. Precio 76 %, calidad 65 %, marca 49 %, servicio 31 % y ubicación 21 %.')


def heroe_burbujas():
    W, H = 400, 244
    burb = [('Supermercado', 40, MIN, 128, 112, '#fff'), ('Conveniencia', 25, PET, 300, 78, '#fff'), ('En línea', 20, AMB, 282, 190, INK), ('Tianguis', 15, TER, 58, 210, '#fff')]
    k = 66 / math.sqrt(40)
    o = []
    for n, v, c, x, y, tc in burb:
        r = k * math.sqrt(v)
        o.append('<circle cx="%d" cy="%d" r="%.1f" fill="%s" stroke="%s" stroke-width="1" class="mk-pop"/>' % (x, y, r, c, INK))
        o.append(t(x, y + 2, '%d%%' % v, 32 if v >= 30 else 23 if v >= 20 else 18, 400, tc, 'middle', ' class="mk-num"'))
        o.append(t(x, y + (22 if v >= 30 else 17 if v >= 20 else 15), n, 11 if v >= 20 else 9.5, 700, tc, 'middle'))
    return svg(W, H, ''.join(o), 'Gráfica ilustrativa: canal de compra principal. Supermercado 40 %, tienda de conveniencia 25 %, en línea 20 % y tianguis 15 %.')


# ================================================================ GALERÍA DE SERVICIOS
GW, GH = 360, 220


def g_mercado():
    filas = [('Centro', 62, MIN), ('Bajío', 54, PET), ('Norte', 47, AMB), ('Sur-sureste', 38, TER)]
    o = [t(0, 14, 'Intención de compra por región', 11.5, 800, MUTE)]
    for i, (n, v, c) in enumerate(filas):
        y = 30 + i * 46
        o.append('<rect x="0" y="%d" width="%.1f" height="30" fill="%s" class="mk-grow" style="--j:%d"/>' % (y, 290 * v / 70, c, i))
        o.append(t(8, y + 20, n, 12, 700, '#fff' if c != AMB else INK))
        o.append(t(290 * v / 70 + 8, y + 20, '%d%%' % v, 13, 700, INK))
    return svg(GW, GH, ''.join(o), 'Ejemplo ilustrativo: intención de compra por región, de 62 % en el Centro a 38 % en el Sur-sureste.')


def g_perfil():
    cats = [('Semanal', MIN), ('Quincenal', PET), ('Mensual', AMB), ('Ocasional', CEL)]
    filas = [('18–29', [38, 27, 22, 13]), ('30–44', [31, 30, 24, 15]), ('45+', [22, 26, 31, 21])]
    o = [t(0, 14, 'Frecuencia de compra por edad', 11.5, 800, MUTE)]
    x = 0
    for n, c in cats:
        o.append('<rect x="%d" y="26" width="10" height="10" fill="%s"/>' % (x, c))
        o.append(t(x + 14, 35, n, 10.5, 600, MUTE))
        x += 14 + len(n) * 6.2 + 14
    for i, (lab, vals) in enumerate(filas):
        y, x = 52 + i * 54, 44
        o.append(t(0, y + 24, lab, 12, 700, INK))
        for k, v in enumerate(vals):
            w = v / 100 * (GW - 44)
            o.append('<rect x="%.1f" y="%d" width="%.1f" height="38" fill="%s" class="mk-grow" style="--j:%d"/>' % (x, y, w - 2, cats[k][1], i))
            if v >= 18:
                o.append(t(x + 6, y + 24, '%d%%' % v, 11.5, 700, '#fff' if k < 2 else INK))
            x += w
    return svg(GW, GH, ''.join(o), 'Ejemplo ilustrativo: frecuencia de compra por grupo de edad; la compra semanal baja de 38 % entre jóvenes a 22 % entre mayores de 45.')


def g_satisfaccion():
    sat = [64, 67, 66, 72, 70, 76, 79, 83]
    rec = [41, 45, 43, 50, 49, 55, 59, 64]
    L, R, T, B = 6, 40, 28, 26
    X = lambda i: L + i * (GW - L - R) / 7
    Y = lambda v: T + (1 - (v - 30) / 60) * (GH - T - B)
    o = [t(0, 14, 'Satisfacción y recomendación, por trimestre', 11.5, 800, MUTE)]
    for v in (40, 60, 80):
        o.append('<line x1="%d" x2="%d" y1="%.1f" y2="%.1f" stroke="%s" stroke-dasharray="3 4"/>' % (L, GW - R, Y(v), Y(v), LINE))
    for s, c, tc, nom in ((sat, MIN, MIN, 'Satisfacción'), (rec, AMB, '#9A6A2E', 'Recomendación')):
        o.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="3" stroke-linejoin="round" class="mk-draw"/>' % (' '.join('%.1f,%.1f' % (X(i), Y(v)) for i, v in enumerate(s)), c))
        o.append(t(X(7) + 7, Y(s[-1]) + 4, '%d%%' % s[-1], 12, 800, tc))
        o.append(t(X(0), Y(s[0]) + (-9 if c == MIN else 18), nom, 10.5, 700, tc))
    for i, lab in ((0, 'T1 2025'), (4, 'T1 2026'), (7, 'T4')):
        o.append(t(X(i), GH - 6, lab, 10, 600, MUTE, 'start' if i == 0 else 'middle'))
    return svg(GW, GH, ''.join(o), 'Ejemplo ilustrativo: la satisfacción sube de 64 % a 83 % y la recomendación de 41 % a 64 % en ocho trimestres.')


def g_marca():
    L, B = 16, 22
    X = lambda v: L + v * (GW - L - 4)
    Y = lambda v: 26 + (1 - v) * (GH - 26 - B)
    o = [t(0, 14, 'Mapa perceptual de marcas', 11.5, 800, MUTE),
         '<line x1="%.1f" x2="%.1f" y1="26" y2="%d" stroke="%s" stroke-dasharray="4 4" stroke-width="1.5"/>' % (X(.5), X(.5), GH - B, INK),
         '<line x1="%d" x2="%d" y1="%.1f" y2="%.1f" stroke="%s" stroke-dasharray="4 4" stroke-width="1.5"/>' % (L, GW - 4, Y(.5), Y(.5), INK),
         t(GW - 4, GH - 6, 'Precio accesible →', 10, 700, MUTE, 'end'),
         '<text x="8" y="%d" font-size="10" font-weight="700" fill="%s" transform="rotate(-90 8 %d)">Calidad →</text>' % (GH - B, MUTE, GH - B)]
    for n, x, y, c, r in [('Tu marca', .70, .78, MIN, 15), ('Marca A', .22, .80, AMB, 13), ('Marca B', .22, .26, PET, 11), ('Marca C', .74, .22, TER, 10), ('Marca D', .52, .55, LAV, 9)]:
        o.append('<circle cx="%.1f" cy="%.1f" r="%d" fill="%s" class="mk-pop"/>' % (X(x), Y(y), r, c))
        o.append(t(X(x) + r + 5, Y(y) + 4, n, 11.5 if n == 'Tu marca' else 10.5, 800 if n == 'Tu marca' else 600, INK if n == 'Tu marca' else MUTE))
    return svg(GW, GH, ''.join(o), 'Ejemplo ilustrativo: mapa perceptual en el que «Tu marca» combina calidad alta y precio accesible frente a cuatro competidores.')


def g_campo():
    grupos = [('18–29', 24, MIN), ('30–44', 26, PET), ('45–59', 20, AMB), ('60+', 14, LAV), ('Pendientes', 16, CEL)]
    cols = []
    for _, v, c in grupos:
        cols += [c] * v
    o = [t(0, 14, 'Avance de cuotas: 84 de 100 entrevistas', 11.5, 800, MUTE)]
    for k, c in enumerate(cols):
        x, y = 8 + (k % 20) * 18, 38 + (k // 20) * 28
        o.append('<circle cx="%d" cy="%d" r="7.4" fill="%s" class="mk-pop" style="--k:%d"/>' % (x, y, c, k))
    x = 0
    for n, v, c in grupos:
        lab = '%s %d' % (n, v)
        o.append('<circle cx="%d" cy="%d" r="5" fill="%s"/>' % (x + 5, GH - 18, c))
        o.append(t(x + 13, GH - 14, lab, 10, 600, MUTE))
        x += 13 + len(lab) * 5.6 + 10
    return svg(GW, GH, ''.join(o), 'Ejemplo ilustrativo: avance de levantamiento por cuota de edad; 84 de 100 entrevistas completas y 16 pendientes.')


# mismos tramos y colores que la matriz interactiva publicada (publicaciones.css, .mx-b0 … .mx-b5)
ESC_MX = ['#E4EDF1', '#C4D7E4', '#93ADC5', '#5578AA', MIN, INK]
TRAMOS = [10, 20, 30, 45, 60]


def tramo(v):
    return sum(v >= lim for lim in TRAMOS)


def g_analisis():
    """Ejemplo real: matriz de la ENVIPE 2026 (6 preocupaciones × 8 entidades)."""
    data, _, temas = envipe()
    ents = [('Baja California', 'BC'), ('Chihuahua', 'CHIH'), ('Ciudad de México', 'CDMX'), ('Guanajuato', 'GTO'),
            ('Jalisco', 'JAL'), ('Nuevo León', 'NL'), ('Oaxaca', 'OAX'), ('Yucatán', 'YUC')]
    o = [t(0, 14, 'Preocupaciones por entidad, % de adultos', 11.5, 800, MUTE)]
    L, cw, ch = 116, 30, 27
    for j, (_, a) in enumerate(ents):
        o.append(t(L + j * cw + cw / 2, 38, a, 9, 700, MUTE, 'middle'))
    for i, tm in enumerate(temas[:6]):
        y = 46 + i * ch
        o.append(t(0, y + 18, corto(tm), 10.5, 600, INK))
        for j, (e, _) in enumerate(ents):
            v = data[e][tm]
            b = tramo(v)
            o.append('<rect x="%d" y="%d" width="%d" height="%d" fill="%s" stroke="#F3F0E9" stroke-width="2"/>' % (L + j * cw, y, cw, ch, ESC_MX[b]))
            o.append(t(L + j * cw + cw / 2, y + 18, '%.0f' % v, 9.5, 700, '#fff' if b >= 3 else INK, 'middle'))
    return svg(GW, GH, ''.join(o), 'Ejemplo real, ENVIPE 2026: porcentaje de la población adulta que menciona seis preocupaciones en ocho entidades.')


# ================================================================ EJEMPLOS REALES
def real_nacional():
    data, _, temas = envipe()
    W, L = 500, 200
    vals = [(tm, data['Nacional'][tm]) for tm in temas]
    H = 8 + len(vals) * 25
    ancho = lambda v: (W - L - 56) * v / 62
    o = []
    for i, (tm, v) in enumerate(vals):
        y = 4 + i * 25
        on = tm == 'Aumento de precios'
        o.append(t(L - 10, y + 14, corto(tm), 12.5, 800 if on else 600, INK if on else '#3B4550', 'end'))
        o.append('<rect x="%d" y="%d" width="%.1f" height="18" fill="%s" class="mk-grow" style="--j:%d"/>' % (L, y, ancho(v), AMB if on else '#C9D3E0', min(i, 8)))
        o.append(t(L + ancho(v) + 6, y + 14, '%.1f%%' % v, 12, 800 if on else 600, INK))
    v = data['Nacional']['Aumento de precios']
    return svg(W, H, ''.join(o), 'Datos reales, ENVIPE 2026: principales preocupaciones de la población adulta en México. Inseguridad %.1f %%, salud %.1f %% y aumento de precios %.1f %%.' % (
        data['Nacional']['Inseguridad'], data['Nacional']['Salud'], v))


def real_hallazgo():
    v = envipe()[0]['Nacional']['Aumento de precios']
    return 'Uno de cada tres adultos menciona el aumento de precios entre sus preocupaciones (%.1f%%).' % v


def real_intervalos():
    """Intervalos de confianza al 95 % calculados por Sin Sesgo (no oficiales) para seis preocupaciones nacionales."""
    data, prec, temas = envipe()
    W, H, L, R = 440, 214, 132, 70
    X = lambda v: L + v / 70 * (W - L - R)
    o = []
    for v in (0, 20, 40, 60):
        o.append('<line x1="%.1f" x2="%.1f" y1="0" y2="%d" stroke="%s"/>' % (X(v), X(v), H - 22, GRID))
        o.append(t(X(v), H - 6, '%d%%' % v, 10.5, 600, MUTE, 'middle'))
    for i, tm in enumerate(temas[:6]):
        y = 16 + i * 30
        a, b = prec['Nacional'][tm]['ic']
        v = data['Nacional'][tm]
        o.append(t(L - 10, y + 4, corto(tm), 11.5, 600, INK, 'end'))
        o.append('<line x1="%.2f" x2="%.2f" y1="%d" y2="%d" stroke="%s" stroke-width="11" stroke-linecap="round" opacity=".35"/>' % (X(a), X(b), y, y, PET))
        o.append('<circle cx="%.2f" cy="%d" r="5" fill="%s"/>' % (X(v), y, PET))
        o.append(t(X(b) + 10, y + 4, '%.1f–%.1f' % (a, b), 10.5, 700, MUTE))
    a, b = prec['Nacional']['Inseguridad']['ic']
    return svg(W, H, ''.join(o), 'Datos reales, ENVIPE 2026: estimaciones nacionales con su intervalo de confianza al 95 %%; por ejemplo, inseguridad %.1f %% (de %.1f a %.1f).' % (
        data['Nacional']['Inseguridad'], a, b))


def moe(n):
    return 1.96 * math.sqrt(.25 / n) * 100


def real_margen():
    W, H, L, R, T, B = 440, 214, 34, 14, 12, 30
    X = lambda n: L + (n - 100) / 2900 * (W - L - R)
    Y = lambda v: T + (1 - v / 10) * (H - T - B)
    o = []
    for v in (0, 5, 10):
        o.append('<line x1="%d" x2="%d" y1="%.1f" y2="%.1f" stroke="%s"/>' % (L, W - R, Y(v), Y(v), GRID))
        o.append(t(L - 6, Y(v) + 4, '±%d' % v if v else '0', 10.5, 600, MUTE, 'end'))
    for n in (100, 1000, 2000, 3000):
        o.append(t(X(n), H - 10, '{:,}'.format(n), 10.5, 600, MUTE, 'middle'))
    o.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="3" class="mk-draw"/>' % (' '.join('%.1f,%.1f' % (X(n), Y(moe(n))) for n in range(100, 3001, 25)), MIN))
    for n in (400, 1000, 2000):
        o.append('<circle cx="%.1f" cy="%.1f" r="5" fill="%s" stroke="#F3F0E9" stroke-width="2"/>' % (X(n), Y(moe(n)), MIN))
        o.append(t(X(n) + 8, Y(moe(n)) - 8, '{:,}: ±{:.1f}'.format(n, moe(n)), 11.5, 800, INK))
    return svg(W, H, ''.join(o), 'Margen de error teórico al 95 %% de confianza según el tamaño de muestra: ±%.1f puntos con 400 entrevistas, ±%.1f con 1,000 y ±%.1f con 2,000.' % (
        moe(400), moe(1000), moe(2000)))


# ================================================================ EXPERIENCIA (real, publicada en /encuestas-electorales)
PROYECTOS = [('Encuesta de salida · Gubernatura de Zacatecas', '2021', 7200, 'cuestionarios en 120 casillas'),
             ('Encuesta municipal · Fresnillo', '2024', 600, 'entrevistas en vivienda'),
             ('Encuesta municipal · Villanueva', '2024', 600, 'entrevistas en vivienda'),
             ('Encuesta municipal · Zacatecas (capital)', '2024', 600, 'entrevistas telefónicas')]


def experiencia():
    W = 560
    H = len(PROYECTOS) * 52
    o = []
    for i, (n, a, v, d) in enumerate(PROYECTOS):
        y = i * 52
        o.append(t(0, y + 16, n, 12.5, 800, INK))
        o.append(t(0, y + 33, '%s · %s' % (a, d), 10.5, 600, MUTE))
        w = max(6, v / 7200 * 160)
        o.append('<rect x="326" y="%d" width="%.1f" height="24" fill="%s" class="mk-grow" style="--j:%d"/>' % (y + 6, w, MIN if i == 0 else PET, i))
        o.append(t(326 + w + 10, y + 25, '{:,}'.format(v), 20, 400, INK, 'start', ' class="mk-num"'))
    return svg(W, H, ''.join(o), 'Proyectos de Sin Sesgo: encuesta de salida de 2021 en Zacatecas con 7,200 cuestionarios y tres encuestas municipales de 2024 con 600 entrevistas cada una.')


# ================================================================ CONTENIDO (texto mínimo; el detalle va en desplegables)
# id, nombre (H3 y JSON-LD), descriptor breve, gráfica, ¿es real?, decisiones, método
SERVICIOS = [
    ('estudios-de-mercado', 'Estudios de mercado', 'Demanda, precio y oportunidades.', g_mercado, False,
     'Si entrar a una región o categoría, qué producto lanzar y a qué precio.', 'Intención de compra, disposición a pagar, competencia y canales.'),
    ('perfil-del-consumidor', 'Perfil y comportamiento del consumidor', 'Hábitos de consumo y preferencias.', g_perfil, False,
     'A qué segmentos dirigirte y con qué mensajes y canales.', 'Perfil del consumidor por edad, sexo, nivel socioeconómico y región; segmentación.'),
    ('satisfaccion-del-cliente', 'Encuestas de satisfacción al cliente', 'Experiencia y lealtad.', g_satisfaccion, False,
     'Qué procesos corregir primero y si la experiencia mejora entre mediciones.', 'Escalas de satisfacción, índice de recomendación (NPS) y factores que la explican.'),
    ('posicionamiento-de-marca', 'Estudios de posicionamiento de marca', 'Percepción y competencia.', g_marca, False,
     'Cómo diferenciarte y qué atributos comunicar.', 'Conocimiento espontáneo y asistido, embudo de marca y mapa perceptual.'),
    ('levantamiento-de-encuestas', 'Levantamiento de encuestas', 'Trabajo de campo con control de cuotas.', g_campo, False,
     'Alimentar con datos de campo un estudio que tu equipo ya diseñó.', 'Encuestadores capacitados, supervisión, cuotas y base validada.'),
    ('analisis-estadistico', 'Investigación cuantitativa y análisis estadístico', 'Datos, modelos e interpretación.', g_analisis, True,
     'Qué factores priorizar y si una diferencia entre grupos es real.', 'Ponderación, regresión, conglomerados y pruebas de significancia.'),
]

MODOS = [  # condición → modalidad, nota, icono
    ('Población general', 'Presencial en vivienda', 'Muestra probabilística de manzanas y viviendas', 'casa'),
    ('Quien ya compra la categoría', 'En puntos de afluencia', 'Tiendas, plazas y puntos de servicio, por cuotas', 'tienda'),
    ('Respuestas rápidas y breves', 'Telefónica automatizada', 'Números al azar y preguntas grabadas', 'tel'),
    ('Tus propios clientes', 'En línea', 'Envío a las bases de tu organización', 'pantalla'),
]

ICONOS = {
    'casa': '<path d="M4 15 L16 5 L28 15 M8 12 V27 H24 V12 M13 27 V19 H19 V27"/>',
    'tienda': '<path d="M5 11 L7 5 H25 L27 11 Z M5 11 V14 H27 V11 M7 14 V27 H25 V14 M13 27 V20 H19 V27"/>',
    'tel': '<path d="M9 4 H13 L15 10 L12 12 C13.5 15.5 16.5 18.5 20 20 L22 17 L28 19 V23 C28 25.5 26 27 24 27 C14 26 6 18 5 8 C5 5.8 6.8 4 9 4 Z"/>',
    'pantalla': '<path d="M4 6 H28 V21 H4 Z M12 27 H20 M16 21 V27 M9 12 H17 M9 16 H22"/>',
}

CALIDAD = [
    ('Diseño muestral', 'Probabilístico o por cuotas, según el objetivo'),
    ('Cuestionario probado', 'Sin preguntas que induzcan respuestas'),
    ('Campo supervisado', 'Registro de rechazos y no respuesta'),
    ('Verificación', 'Revisión de una parte de las entrevistas'),
    ('Validación de la base', 'Consistencia, rangos y duplicados'),
    ('Ponderación y precisión', 'Márgenes de error e intervalos'),
]

ALCANCE = ['Presentación de resultados', 'Tablero interactivo', 'Segmentación', 'Modelos de factores', 'Comparación entre mediciones', 'Seguimiento periódico']

SOLUCIONES = [
    ('Empresas', 'Del problema de negocio a la presentación ante tu equipo directivo.', ['Lanzamientos', 'Experiencia de cliente', 'Marca']),
    ('Instituciones', 'Encuestas a población y a usuarios de servicios, con documentación metodológica.', ['Satisfacción de usuarios', 'Diagnósticos']),
    ('Agencias y consultoras', 'Campo, procesamiento o análisis para otras empresas de estudios de mercado, con confidencialidad.', ['Solo campo', 'Estudio completo']),
]

FAQ = [
    ('¿Cuánto cuesta un estudio de mercado?', 'Depende del objetivo, la población que hay que entrevistar, la cobertura, el tamaño de muestra, la modalidad y el plazo. Con esa información te enviamos una propuesta con alcance y costo detallados.'),
    ('¿Cuánto tarda una investigación de mercados?', 'El plazo se define en cada propuesta según el tamaño de muestra, la modalidad y la cobertura. Si tienes una fecha límite, cuéntanos desde el principio.'),
    ('¿Qué tamaño de muestra necesito?', 'El que te dé la precisión suficiente para tu decisión. Si quieres comparar segmentos, regiones o marcas, la muestra debe crecer. Lo definimos contigo en el diseño.'),
    ('¿Estudio de mercado o encuesta de satisfacción?', 'El estudio de mercado mira hacia fuera: demanda, consumidores y competencia. La encuesta de satisfacción mira hacia dentro: la experiencia de quienes ya son tus clientes.'),
    ('¿Pueden encuestar a mis propios clientes?', 'Sí, siempre que tu organización pueda contactarlos conforme a su aviso de privacidad. Acordamos contigo el envío, el uso de los datos y la confidencialidad.'),
    ('¿Trabajan con agencias de investigación?', 'Sí. Podemos hacer solo el levantamiento, el procesamiento y análisis o el estudio completo, con la confidencialidad que tu proyecto requiera.'),
    ('¿Dónde pueden levantar encuestas?', 'La cobertura se define en cada propuesta según dónde está la población que necesitas entrevistar. Indícanos las ciudades, estados o regiones de tu interés.'),
    ('¿Los resultados son confidenciales?', 'Sí. El estudio es tuyo: no publicamos resultados ni mencionamos a quien nos contrata sin autorización.'),
]
