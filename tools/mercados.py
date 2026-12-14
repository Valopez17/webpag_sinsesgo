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


# ================================================================ MARCO DE GRÁFICA (titular narrativo, subtítulo, nota y firma)
def marco(titulo, sub, svg_, nota_, real=False, cls='', svg_m=None, fuentes=()):
    """svg_m: versión compacta para móvil (≤ 600 px), con la misma información y etiquetas legibles.
    fuentes: [(texto, url)] enlaces directos a las fuentes oficiales, al final de la nota."""
    if svg_m:
        svg_ = svg_.replace('<svg ', '<svg class="mk-d" ', 1) + svg_m.replace('<svg ', '<svg class="mk-m" ', 1)
    enl = ''.join(' <a href="%s" rel="noopener" target="_blank">%s</a>' % (esc(u), esc(tx)) for tx, u in fuentes)
    return ('<figure class="mk-fr%s" data-r><figcaption><b>%s</b><span>%s</span></figcaption>%s'
            '<p class="mk-firma"><span class="mk-nota%s">%s%s</span><span class="mk-sig" aria-label="Sin Sesgo">Sin Sesgo</span></p></figure>') % (
        (' ' + cls) if cls else '', esc(titulo), esc(sub), svg_, ' is-real' if real else '', esc(nota_), enl)


def anotacion(x, y, w, lineas, x0, y0, lado='arriba'):
    """Caja de anotación en tinta con texto claro y una curva punteada hacia el dato (x0, y0)."""
    h = 16 + 17 * len(lineas)
    o = ['<rect x="%d" y="%d" width="%d" height="%d" rx="4" fill="%s"/>' % (x, y, w, h, INK)]
    for k, l in enumerate(lineas):
        o.append(t(x + w / 2, y + 22 + 17 * k, l, 13, 600, '#F3F0E9', 'middle'))
    cx = x + w / 2
    sy = y if lado == 'arriba' else y + h
    o.append('<path d="M%.1f %.1f C %.1f %.1f, %.1f %.1f, %.1f %.1f" fill="none" stroke="%s" stroke-width="1.6" stroke-dasharray="4 4"/>' % (
        cx, sy - 4 if lado == 'arriba' else sy + 4, cx + 10, (sy + y0) / 2, x0 + 14, y0 + (10 if lado == 'arriba' else -10), x0 + 4, y0 + (6 if lado == 'arriba' else -6), INK))
    return ''.join(o)


# ================================================================ HÉROE
# ENG 2025, INEGI, Comunicado de prensa 93/26 (30 sep 2026), p. 2: participación de cada rubro en el gasto corriente
# monetario de los hogares, por tipo de localidad (porcentajes publicados por el INEGI).
ENG_CP = 'https://www.inegi.org.mx/contenidos/saladeprensa/boletines/2026/eng/ENG2025_CP.pdf#page=2'
RURAL_URBANO = [('Alimentos, bebidas y tabaco', 40.3, 33.9), ('Educación y esparcimiento', 5.8, 9.0), ('Vivienda y servicios', 5.2, 8.4)]


def rural_urbano(m=False):
    """Datos reales: % del gasto corriente monetario por rubro en hogares rurales y urbanos (puntos unidos)."""
    W, H, L, R = (380, 164, 0, 34) if m else (560, 150, 196, 40)
    X = lambda v: (L if not m else 8) + v / 45 * (W - (L if not m else 8) - R)
    o = []
    # leyenda
    lx = (W - 190) if not m else 8
    o.append('<circle cx="%d" cy="8" r="6" fill="%s"/>' % (lx, TER)); o.append(t(lx + 11, 12, 'Rural', 12, 700, INK))
    o.append('<circle cx="%d" cy="8" r="6" fill="%s"/>' % (lx + 74, MIN)); o.append(t(lx + 85, 12, 'Urbano', 12, 700, INK))
    for v in (0, 20, 40):
        o.append('<line x1="%.1f" x2="%.1f" y1="24" y2="%d" stroke="%s"/>' % (X(v), X(v), H - 16, GRID))
        o.append(t(X(v), H - 2, '%d%%' % v, 10.5, 600, MUTE, 'middle'))
    for i, (n, ru, ur) in enumerate(RURAL_URBANO):
        y = (46 if not m else 50) + i * (36 if not m else 40)
        if m:
            o.append(t(8, y - 12, n, 11.5, 700, INK))
        else:
            o.append(t(L - 14, y + 4, n, 13, 700, INK, 'end'))
        o.append('<line x1="%.1f" x2="%.1f" y1="%d" y2="%d" stroke="%s" stroke-width="3"/>' % (X(min(ru, ur)), X(max(ru, ur)), y, y, '#B9B3A7'))
        for v, c, izq in ((ru, TER, ru < ur), (ur, MIN, ur < ru)):
            o.append('<circle cx="%.1f" cy="%d" r="7" fill="%s" stroke="#F3F0E9" stroke-width="1.5" class="mk-pop"/>' % (X(v), y, c))
            o.append(t(X(v) + (-11 if izq else 11), y + 4, '%.1f%%' % v, 12, 800, INK, 'end' if izq else 'start'))
    if not m:
        d = RURAL_URBANO[0][1] - RURAL_URBANO[0][2]
        o.append(anotacion(360, 82, 176, ['%.1f puntos más en' % d, 'los hogares rurales'], X(37.1), 52))
    return svg(W, H, ''.join(o), 'Datos reales, INEGI ENG 2025: participación en el gasto corriente monetario de los hogares rurales y urbanos. Alimentos, bebidas y tabaco 40.3 %% y 33.9 %%; educación y esparcimiento 5.8 %% y 9.0 %%; vivienda y servicios 5.2 %% y 8.4 %%.')


# ENG 2025, INEGI, Comunicado de prensa 93/26, p. 2, cuadro 2: gasto corriente monetario promedio MENSUAL por hogar, en
# pesos (total 19,310). Alimentos (34.9 %), transporte (20.0 %), educación (8.5 %) y cuidados personales (8.1 %) son
# porcentajes publicados por el INEGI; vivienda y los otros cuatro rubros se calculan con las cifras en pesos del cuadro.
ENG2025 = [('Alimentos, bebidas y tabaco', 6746), ('Transporte y comunicaciones', 3863), ('Educación y esparcimiento', 1634),
           ('Cuidados personales', 1555), ('Vivienda y servicios', 1524), ('Enseres domésticos y limpieza', 1324),
           ('Vestido y calzado', 925), ('Salud', 901), ('Transferencias y otros gastos', 839)]
ENG2025_TOTAL = 19310


def gasto_hogares(m=False):
    pct = [(n, v / ENG2025_TOTAL * 100) for n, v in ENG2025]
    grupos = pct[:5] + [('Otros cuatro rubros', sum(v for _, v in pct[5:]))]
    colores = [MIN, PET, AMB, LAV, JADE, '#C9C2B4']
    # cuadros: mayor residuo para que sumen 100
    base = [int(v) for _, v in grupos]
    for k in sorted(range(len(grupos)), key=lambda k: grupos[k][1] - base[k], reverse=True)[:100 - sum(base)]:
        base[k] += 1
    assert sum(base) == 100
    cel, gap = (11, 2) if m else (13, 2.1)
    cols = []
    for k, n in enumerate(base):
        cols += [k] * n
    o = []
    for i, k in enumerate(cols):
        x, y = (i // 10) * (cel + gap), (i % 10) * (cel + gap)
        o.append('<rect x="%.1f" y="%.1f" width="%d" height="%d" rx="1.5" fill="%s" class="mk-pop" style="--k:%d"/>' % (x, y, cel, cel, colores[k], i))
    lx = int(10 * (cel + gap)) + 22
    if m:
        lx = int(10 * (cel + gap)) + 14
    for k, (n, v) in enumerate(grupos):
        if m:  # valor antes del nombre para que quepa en 380
            y = 2 + k * 22
            o.append('<rect x="%d" y="%d" width="10" height="10" rx="1.5" fill="%s"/>' % (lx, y + 1, colores[k]))
            o.append(t(lx + 62, y + 11, '%.1f%%' % v, 13, 800 if k == 0 else 600, INK, 'end'))
            o.append(t(lx + 70, y + 11, n, 11.5, 600 if k else 800, INK))
            continue
        y = 2 + k * 25
        o.append('<rect x="%d" y="%d" width="12" height="12" rx="1.5" fill="%s"/>' % (lx, y, colores[k]))
        o.append(t(lx + 20, y + 11, n, 12.5, 600 if k else 800, INK))
        o.append(t(560, y + 12, ('%.1f%%' % v), 15, 800 if k == 0 else 600, INK, 'end'))
    return svg(380 if m else 560, 134 if m else 150, ''.join(o), 'Datos reales, INEGI ENG 2025: distribución del gasto corriente monetario promedio mensual de los hogares (19,310 pesos). Alimentos, bebidas y tabaco 34.9 %%, transporte y comunicaciones 20.0 %%, educación y esparcimiento 8.5 %%.')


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
def g_analisis():
    """Ilustrativo: matriz de correlación entre atributos de una marca (escala divergente petróleo ↔ terracota)."""
    at = ['Precio', 'Calidad', 'Servicio', 'Marca', 'Ubicación', 'Recomienda']
    R = [[1, -.32, .08, -.21, .12, -.18], [-.32, 1, .46, .58, .05, .71], [.08, .46, 1, .39, .22, .64],
         [-.21, .58, .39, 1, .02, .52], [.12, .05, .22, .02, 1, .15], [-.18, .71, .64, .52, .15, 1]]
    def col(r):
        if r >= .99:
            return '#E2DCD0'
        a = min(1, abs(r) / .75)
        c1 = (0x37, 0x7D, 0x86) if r > 0 else (0xBF, 0x75, 0x63)
        bg = (0xF3, 0xF0, 0xE9)
        return '#%02X%02X%02X' % tuple(round(bg[k] + (c1[k] - bg[k]) * a) for k in range(3))
    o = [t(0, 14, 'Qué atributos se mueven juntos (correlación)', 11.5, 800, MUTE)]
    L, cw, ch = 86, 44, 26
    for j, a in enumerate(at):
        o.append(t(L + j * cw + cw / 2, 36, a[:4] + '.', 9.5, 700, MUTE, 'middle'))
    for i, a in enumerate(at):
        y = 44 + i * ch
        o.append(t(0, y + 17, a, 10.5, 700 if a == 'Recomienda' else 600, INK))
        for j in range(len(at)):
            r = R[i][j]
            o.append('<rect x="%d" y="%d" width="%d" height="%d" fill="%s" stroke="#F3F0E9" stroke-width="2"/>' % (L + j * cw, y, cw, ch, col(r)))
            if i != j:
                o.append(t(L + j * cw + cw / 2, y + 17, ('%.2f' % r).replace('0.', '.'), 9.5, 700, '#fff' if abs(r) >= .45 else INK, 'middle'))
    return svg(GW, GH, ''.join(o), 'Ejemplo ilustrativo: matriz de correlación entre atributos; la recomendación se asocia sobre todo con la calidad (0.71) y el servicio (0.64).')


# ================================================================ METODOLOGÍA (datos reales)
def real_intervalos(m=False):
    """Intervalos de confianza al 95 % calculados por Sin Sesgo (no oficiales) para seis preocupaciones nacionales."""
    data, prec, temas = envipe()
    W, H, L, R = (360, 214, 118, 52) if m else (440, 214, 132, 160)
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
    if not m:
        o.append(anotacion(290, 112, 148, ['Inseguridad: %.1f%%,' % data['Nacional']['Inseguridad'], '± %.1f puntos al 95%%' % ((b - a) / 2)], X(data['Nacional']['Inseguridad']) - 4, 22))
    return svg(W, H, ''.join(o), 'Datos reales, ENVIPE 2026: estimaciones nacionales con su intervalo de confianza al 95 %%; por ejemplo, inseguridad %.1f %% (de %.1f a %.1f).' % (
        data['Nacional']['Inseguridad'], a, b))


def moe(n):
    return 1.96 * math.sqrt(.25 / n) * 100


def real_margen(m=False):
    W, H, L, R, T, B = (360 if m else 440), 214, 34, 14, 12, 30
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
    o.append(anotacion(W - 210, 26, 200 if m else 224, ['El doble de entrevistas no', 'reduce el error a la mitad'], X(2000) + 6, Y(moe(2000)) - 14, 'abajo'))
    return svg(W, H, ''.join(o), 'Margen de error teórico al 95 %% de confianza según el tamaño de muestra: ±%.1f puntos con 400 entrevistas, ±%.1f con 1,000 y ±%.1f con 2,000.' % (
        moe(400), moe(1000), moe(2000)))


# ================================================================ EXPERIENCIA (real, publicada en /encuestas-electorales)
PROYECTOS = [('Encuesta de salida · Gubernatura de Zacatecas', '2021', 7200, 'cuestionarios en 120 casillas'),
             ('Encuesta municipal · Fresnillo', '2024', 600, 'entrevistas en vivienda'),
             ('Encuesta municipal · Villanueva', '2024', 600, 'entrevistas en vivienda'),
             ('Encuesta municipal · Zacatecas (capital)', '2024', 600, 'entrevistas telefónicas')]


def experiencia(m=False):
    W = 360 if m else 560
    H = len(PROYECTOS) * (66 if m else 52)
    o = []
    for i, (n, a, v, d) in enumerate(PROYECTOS):
        if m:  # nombre arriba y barra debajo
            y = i * 66
            o.append(t(0, y + 14, n, 12, 800, INK))
            o.append(t(0, y + 29, '%s · %s' % (a, d), 10.5, 600, MUTE))
            w = max(6, v / 7200 * 260)
            o.append('<rect x="0" y="%d" width="%.1f" height="18" fill="%s" class="mk-grow" style="--j:%d"/>' % (y + 36, w, MIN if i == 0 else PET, i))
            o.append(t(w + 8, y + 52, '{:,}'.format(v), 18, 400, INK, 'start', ' class="mk-num"'))
            continue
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
    ('analisis-estadistico', 'Investigación cuantitativa y análisis estadístico', 'Datos, modelos e interpretación.', g_analisis, False,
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
