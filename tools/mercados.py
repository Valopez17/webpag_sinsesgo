"""Contenido y gráficas de /investigacion-de-mercados (lo usa tools/build_paginas.py).

Gráficas con lenguaje de periodismo de datos: título, subtítulo, etiquetas directas, una sola serie destacada en
azul mineral y nota de fuente. Las de los servicios y el héroe son ILUSTRATIVAS (datos ficticios, rotuladas así).
Las de metodología (margen de error teórico) y experiencia (proyectos de Sin Sesgo) usan datos reales.
Paleta comercial: tinta, azul mineral, azul claro y gris; el coral solo en una línea de tendencia (sistema visual).
"""
import math
import random

INK, MIN, BLUE, MINL, MUTE, GRID, CORAL = '#17212B', '#3458A4', '#C4D7E4', '#DDE5F2', '#55606B', '#E1E6EB', '#F26D6D'
MID = '#7F9CCB'  # tono intermedio entre mineral y azul claro (escala secuencial)


def esc(s):
    return str(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')


def t(x, y, s, size=11, w=600, fill=MUTE, anchor='start', extra=''):
    return '<text x="%s" y="%s" font-size="%s" font-weight="%s" fill="%s" text-anchor="%s"%s>%s</text>' % (
        _n(x), _n(y), size, w, fill, anchor, extra, esc(s))


def _n(v):
    return ('%.1f' % v).rstrip('0').rstrip('.') if isinstance(v, float) else str(v)


def tarjeta(titulo, sub, svg, fuente='Ilustrativo · datos ficticios', cls=''):
    """Tarjeta de gráfica (decorativa: el texto del servicio está en el HTML)."""
    svg = svg.replace('class="mk-draw"', 'pathLength="1" class="mk-draw"')
    return ('<figure class="mk-chart%s" aria-hidden="true"><figcaption><b>%s</b><span>%s</span></figcaption>%s'
            '<p class="mk-src"><span>%s</span><span class="mk-mark">Sin Sesgo</span></p></figure>') % (
        (' ' + cls) if cls else '', esc(titulo), esc(sub), svg, esc(fuente))


def svg(w, h, body):
    return '<svg viewBox="0 0 %d %d" role="presentation" focusable="false">%s</svg>' % (w, h, body)


# ---------------------------------------------------------------- héroe: gráfica de cuadros (waffle)
SEGMENTOS = [('Leales a la marca', 34, MIN), ('Sensibles al precio', 28, INK), ('Exploradores', 23, MID), ('Ocasionales', 15, BLUE)]


def heroe():
    assert sum(v for _, v, _ in SEGMENTOS) == 100
    cols = []
    for _, v, c in SEGMENTOS:
        cols += [c] * v
    cel, gap, out = 26, 5, []
    for k, c in enumerate(cols):          # se llena por columnas, de izquierda a derecha
        x, y = (k // 10) * (cel + gap), (k % 10) * (cel + gap)
        out.append('<rect x="%d" y="%d" width="%d" height="%d" rx="2" fill="%s" style="--k:%d"/>' % (x, y, cel, cel, c, k))
    lado = 10 * cel + 9 * gap
    ley = ''.join('<li><i style="background:%s"></i><span>%s</span><b>%d %%</b></li>' % (c, esc(n), v) for n, v, c in SEGMENTOS)
    return ('<figure class="mk-hero-viz" aria-hidden="true"><figcaption><b>Segmentos de consumidores</b><span>Cada cuadro representa el 1 %% de una muestra</span></figcaption>'
            '<div class="mk-waffle-w"><svg class="mk-waffle" viewBox="0 0 %d %d" role="presentation" focusable="false">%s</svg><ul class="mk-ley">%s</ul></div>'
            '<p class="mk-src"><span>Visualización ilustrativa · datos ficticios</span><span class="mk-mark">Sin Sesgo</span></p></figure>') % (lado, lado, ''.join(out), ley)


# ---------------------------------------------------------------- 1. estudios de mercado: demanda según precio
def g_demanda():
    W, H, L, R, T, B = 320, 190, 34, 14, 22, 30
    pts = [(49, 72), (69, 61), (89, 47), (109, 31), (129, 18)]
    ingreso = [p * v for p, v in pts]
    mejor = ingreso.index(max(ingreso))
    X = lambda p: L + (p - 49) / 80 * (W - L - R)
    Y = lambda v: T + (1 - v / 80) * (H - T - B)
    o = []
    for v in (0, 20, 40, 60, 80):
        o.append('<line x1="%d" x2="%d" y1="%.1f" y2="%.1f" stroke="%s"/>' % (L, W - R, Y(v), Y(v), GRID))
        o.append(t(L - 6, Y(v) + 3.5, '%d %%' % v if v else '0', 9.5, 600, MUTE, 'end'))
    o.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="2.5" stroke-linejoin="round" class="mk-draw"/>' % (
        ' '.join('%.1f,%.1f' % (X(p), Y(v)) for p, v in pts), MIN))
    for k, (p, v) in enumerate(pts):
        on = k == mejor
        o.append('<circle cx="%.1f" cy="%.1f" r="%s" fill="%s" stroke="#fff" stroke-width="2"/>' % (X(p), Y(v), 6 if on else 4, MIN if on else '#fff'))
        if not on:
            o.append('<circle cx="%.1f" cy="%.1f" r="3" fill="none" stroke="%s" stroke-width="2"/>' % (X(p), Y(v), MIN))
        o.append(t(X(p), H - B + 16, '$%d' % p, 9.5, 700 if on else 600, INK if on else MUTE, 'middle'))
    p, v = pts[mejor]
    o.append(t(X(p) + 10, Y(v) - 10, '%d %% compraría' % v, 10.5, 800, INK))
    o.append(t(X(p) + 10, Y(v) + 3, 'mayor ingreso esperado', 9.5, 600, MUTE))
    return tarjeta('Intención de compra según precio', '% que compraría el producto a cada precio', svg(W, H, ''.join(o)))


# ---------------------------------------------------------------- 2. perfil del consumidor: frecuencia por edad
def g_perfil():
    W, H, L, R = 320, 190, 52, 8
    cats = [('Semanal', MIN), ('Quincenal', MID), ('Mensual', BLUE), ('Ocasional', MINL)]
    filas = [('18 a 29', [38, 27, 22, 13]), ('30 a 44', [31, 30, 24, 15]), ('45 y más', [22, 26, 31, 21])]
    o, y0, h, g = [], 40, 30, 14
    x = L
    for n, c in cats:  # leyenda
        o.append('<rect x="%d" y="6" width="9" height="9" rx="1.5" fill="%s"/>' % (x, c))
        o.append(t(x + 13, 14.5, n, 9.5, 600, MUTE))
        x += 13 + len(n) * 5.6 + 12
    for i, (lab, vals) in enumerate(filas):
        assert sum(vals) == 100
        y, x = y0 + i * (h + g), L
        o.append(t(L - 8, y + h / 2 + 4, lab, 10, 700, INK, 'end'))
        for k, v in enumerate(vals):
            w = v / 100 * (W - L - R)
            o.append('<rect x="%.1f" y="%d" width="%.1f" height="%d" fill="%s" class="mk-grow" style="--j:%d"/>' % (x, y, w - 1.5, h, cats[k][1], i))
            if v >= 15:
                o.append(t(x + 6, y + h / 2 + 4, '%d %%' % v, 9.5, 800, '#fff' if k < 2 else INK))
            x += w
    return tarjeta('Frecuencia de compra por edad', 'Distribución de cada grupo, en %', svg(W, H, ''.join(o)))


# ---------------------------------------------------------------- 3. satisfacción: barras divergentes
def g_satisfaccion():
    W, H, C = 320, 190, 198
    filas = [('Producto', 9, 81), ('Atención', 12, 74), ('Precio', 27, 49), ('Tiempo de espera', 41, 38)]
    o = [t(C - 6, 14, 'Insatisfecho', 9.5, 700, MUTE, 'end'), t(C + 6, 14, 'Satisfecho', 9.5, 700, MIN)]
    esc_ = (W - C - 14) / 90
    o.append('<line x1="%d" x2="%d" y1="22" y2="%d" stroke="%s" stroke-width="1.2"/>' % (C, C, H - 8, INK))
    for i, (lab, neg, pos) in enumerate(filas):
        y = 30 + i * 38
        peor = lab == 'Tiempo de espera'
        o.append(t(14, y + 15, lab, 10, 800 if peor else 700, INK))
        o.append('<rect x="%.1f" y="%d" width="%.1f" height="22" fill="%s"/>' % (C - neg * esc_, y, neg * esc_, INK if peor else '#9AA5AF'))
        o.append('<rect x="%d" y="%d" width="%.1f" height="22" fill="%s" class="mk-grow" style="--j:%d"/>' % (C, y, pos * esc_, MIN, i))
        o.append(t(C - neg * esc_ - 4, y + 15, '%d' % neg, 9.5, 700, INK, 'end'))
        o.append(t(C + pos * esc_ + 4, y + 15, '%d' % pos, 9.5, 700, INK))
    return tarjeta('Satisfacción por atributo', '% de clientes; sin respuestas neutrales', svg(W, H, ''.join(o)))


# ---------------------------------------------------------------- 4. posicionamiento: mapa perceptual
def g_posicionamiento():
    W, H, L, B = 320, 190, 22, 24
    marcas = [('Tu marca', .70, .74, True), ('Marca A', .28, .80, False), ('Marca B', .36, .32, False), ('Marca C', .80, .30, False), ('Marca D', .55, .52, False)]
    X = lambda v: L + v * (W - L - 12)
    Y = lambda v: 10 + (1 - v) * (H - B - 10)
    o = ['<rect x="%d" y="10" width="%d" height="%d" fill="none" stroke="%s"/>' % (L, W - L - 12, H - B - 10, GRID),
         '<line x1="%.1f" x2="%.1f" y1="10" y2="%d" stroke="%s" stroke-dasharray="3 3"/>' % (X(.5), X(.5), H - B, '#B9C2CA'),
         '<line x1="%d" x2="%d" y1="%.1f" y2="%.1f" stroke="%s" stroke-dasharray="3 3"/>' % (L, W - 12, Y(.5), Y(.5), '#B9C2CA'),
         t(W - 12, H - 8, 'Precio accesible →', 9.5, 700, MUTE, 'end'),
         '<text x="12" y="%d" font-size="9.5" font-weight="700" fill="%s" transform="rotate(-90 12 %d)" text-anchor="start">Calidad percibida →</text>' % (H - B, MUTE, H - B)]
    for n, x, y, yo in marcas:
        if yo:
            o.append('<circle cx="%.1f" cy="%.1f" r="16" fill="%s" opacity=".18"/>' % (X(x), Y(y), MIN))
        o.append('<circle cx="%.1f" cy="%.1f" r="%d" fill="%s"/>' % (X(x), Y(y), 7 if yo else 5, MIN if yo else '#9AA5AF'))
        o.append(t(X(x) + (12 if yo else 9), Y(y) + 4, n, 10.5 if yo else 9.5, 800 if yo else 600, INK if yo else MUTE))
    return tarjeta('Mapa de posicionamiento', 'Cómo percibe el consumidor a cada marca', svg(W, H, ''.join(o)))


# ---------------------------------------------------------------- 5. levantamiento: avance de campo frente a la cuota
def g_campo():
    W, H, L, R, T, B = 320, 190, 34, 16, 22, 30
    av = [9, 20, 32, 44, 55, 66, 77, 87, 95, 100]
    X = lambda d: L + (d - 1) / 9 * (W - L - R)
    Y = lambda v: T + (1 - v / 100) * (H - T - B)
    o = []
    for v in (0, 50, 100):
        o.append('<line x1="%d" x2="%d" y1="%.1f" y2="%.1f" stroke="%s"%s/>' % (L, W - R, Y(v), Y(v), INK if v == 100 else GRID, ' stroke-dasharray="4 3"' if v == 100 else ''))
        o.append(t(L - 6, Y(v) + 3.5, '%d %%' % v if v else '0', 9.5, 600, MUTE, 'end'))
    o.append(t(L + 2, Y(100) - 6, 'Cuota completa', 9.5, 800, INK))
    area = ' '.join('%.1f,%.1f' % (X(d + 1), Y(v)) for d, v in enumerate(av))
    o.append('<polygon points="%.1f,%.1f %s %.1f,%.1f" fill="%s"/>' % (X(1), Y(0), area, X(10), Y(0), MINL))
    o.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="2.5" class="mk-draw"/>' % (area, MIN))
    for d in (1, 5, 10):
        o.append(t(X(d), H - B + 16, 'Día %d' % d, 9.5, 600, MUTE, 'middle'))
    o.append('<circle cx="%.1f" cy="%.1f" r="5" fill="%s" stroke="#fff" stroke-width="2"/>' % (X(10), Y(100), MIN))
    o.append(t(X(5) + 6, Y(55) + 18, '55 % al día 5', 9.5, 700, INK))
    return tarjeta('Avance de campo frente a la cuota', 'Entrevistas completas acumuladas, % de la meta', svg(W, H, ''.join(o)))


# ---------------------------------------------------------------- 6. análisis estadístico: dispersión con recta de regresión
def g_regresion():
    W, H, L, R, T, B = 320, 190, 30, 12, 14, 30
    rnd = random.Random(11)
    xs = [rnd.uniform(1.2, 9.6) for _ in range(34)]
    ys = [max(.5, min(9.7, 1.2 + .78 * x + rnd.gauss(0, 1.05))) for x in xs]
    n = len(xs); mx, my = sum(xs) / n, sum(ys) / n
    sxy = sum((a - mx) * (b - my) for a, b in zip(xs, ys)); sxx = sum((a - mx) ** 2 for a in xs); syy = sum((b - my) ** 2 for b in ys)
    m = sxy / sxx; c = my - m * mx; r = sxy / math.sqrt(sxx * syy)
    X = lambda v: L + v / 10 * (W - L - R)
    Y = lambda v: T + (1 - v / 10) * (H - T - B)
    o = []
    for v in (0, 5, 10):
        o.append('<line x1="%d" x2="%d" y1="%.1f" y2="%.1f" stroke="%s"/>' % (L, W - R, Y(v), Y(v), GRID))
        o.append(t(L - 6, Y(v) + 3.5, str(v), 9.5, 600, MUTE, 'end'))
        o.append(t(X(v), H - B + 15, str(v), 9.5, 600, MUTE, 'middle'))
    for a, b in zip(xs, ys):
        o.append('<circle cx="%.1f" cy="%.1f" r="3.6" fill="%s" opacity=".85"/>' % (X(a), Y(b), MIN))
    o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="2.5" class="mk-draw"/>' % (X(.8), Y(c + m * .8), X(9.8), Y(c + m * 9.8), CORAL))
    o.append(t(X(.6), T + 8, 'r = %.2f' % r, 10.5, 800, INK))
    o.append(t(W - R, H - 4, 'Calificación del servicio (0–10) →', 9, 700, MUTE, 'end'))
    return tarjeta('Qué explica la recomendación', 'Calificación del servicio frente a probabilidad de recomendar', svg(W, H, ''.join(o)))


# ---------------------------------------------------------------- metodología: margen de error teórico (datos reales: fórmula)
def moe(n):
    return 1.96 * math.sqrt(.25 / n) * 100


def g_margen():
    W, H, L, R, T, B = 460, 250, 40, 14, 20, 38
    X = lambda n: L + (n - 100) / 2900 * (W - L - R)
    Y = lambda v: T + (1 - v / 10) * (H - T - B)
    o = []
    for v in (0, 2, 4, 6, 8, 10):
        o.append('<line x1="%d" x2="%d" y1="%.1f" y2="%.1f" stroke="%s"/>' % (L, W - R, Y(v), Y(v), GRID))
        o.append(t(L - 8, Y(v) + 4, '±%d' % v if v else '0', 12, 600, MUTE, 'end'))
    for n in (100, 1000, 2000, 3000):
        o.append(t(X(n), H - B + 18, '{:,}'.format(n), 12, 600, MUTE, 'middle'))
    curva = ' '.join('%.1f,%.1f' % (X(n), Y(moe(n))) for n in range(100, 3001, 25))
    o.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="3" class="mk-draw"/>' % (curva, MIN))
    for n in (400, 1000, 2000):
        v = moe(n)
        o.append('<circle cx="%.1f" cy="%.1f" r="5.5" fill="%s" stroke="#fff" stroke-width="2"/>' % (X(n), Y(v), MIN))
        o.append(t(X(n) + 9, Y(v) - 9, '{:,}: ±{:.1f} pts'.format(n, v), 13, 800, INK))
    o.append(t(W - R, H - 2, 'Entrevistas →', 12, 700, MUTE, 'end'))
    return tarjeta('Más muestra, menos error, pero cada vez menos', 'Margen de error teórico al 95 % de confianza, en puntos porcentuales',
                   svg(W, H, ''.join(o)), 'Fórmula: 1.96 × √(0.25 / n). Muestreo aleatorio simple y máxima variabilidad; el margen efectivo depende del diseño.', 'is-wide')


# ---------------------------------------------------------------- experiencia: proyectos de Sin Sesgo (datos reales, publicados en /encuestas-electorales)
PROYECTOS = [('Encuesta de salida · Gubernatura de Zacatecas', '2021', 7200, 'cuestionarios en 120 casillas'),
             ('Encuesta municipal · Fresnillo, Zacatecas', '2024', 600, 'entrevistas en vivienda'),
             ('Encuesta municipal · Villanueva, Zacatecas', '2024', 600, 'entrevistas en vivienda'),
             ('Encuesta municipal · Zacatecas (capital)', '2024', 600, 'entrevistas telefónicas')]


def experiencia():
    mx = max(p[2] for p in PROYECTOS)
    filas = ''.join(
        '<li><div class="mk-xp-t"><b>%s</b><span>%s · %s</span></div><div class="mk-xp-b"><i class="mk-grow" style="--w:%.1f%%;--j:%d"></i><b>%s</b></div></li>' % (
            esc(n), a, esc(d), max(4, v / mx * 100), k, '{:,}'.format(v)) for k, (n, a, v, d) in enumerate(PROYECTOS))
    return filas


# ---------------------------------------------------------------- entregables (ilustrativos)
def doc_canal():
    filas = [('Supermercado', 41), ('Tienda de conveniencia', 24), ('En línea', 19), ('Mercado o tianguis', 11), ('Otro', 5)]
    return ''.join('<div><span>%s</span><b style="--v:%d;--j:%d"></b><span>%d%%</span></div>' % (esc(l), v, i, v) for i, (l, v) in enumerate(filas))


def doc_nps():
    prom, neu, det = 52, 31, 17
    nps = prom - det
    return ('<div class="mk-nps"><div class="mk-nps-bar"><i style="width:%d%%;background:%s"></i><i style="width:%d%%;background:%s"></i><i style="width:%d%%;background:%s"></i></div>'
            '<ul><li><b>%d%%</b>Promotores</li><li><b>%d%%</b>Neutros</li><li><b>%d%%</b>Detractores</li></ul>'
            '<p class="mk-nps-n"><b>+%d</b>índice de recomendación</p></div>') % (prom, MIN, neu, BLUE, det, INK, prom, neu, det, nps)


# ================================================================ contenido comercial
# Afirmaciones que requieren validación antes de publicar: ver docs/investigacion-de-mercados.md.
SERVICIOS = [
    ('estudios-de-mercado', 'Estudios de mercado', g_demanda,
     'Un estudio de mercado estima cuántas personas podrían comprar tu producto o servicio, a qué precio, en qué canales y frente a qué competidores.',
     ['Si conviene entrar a una ciudad, región o categoría', 'Qué producto, presentación o paquete lanzar', 'En qué rango de precio competir'],
     ['Encuesta a la población objetivo, con muestra diseñada para el mercado que se evalúa', 'Intención de compra y disposición a pagar', 'Competencia, canales y motivos de compra']),
    ('perfil-del-consumidor', 'Perfil y comportamiento del consumidor', g_perfil,
     'Construimos el perfil del consumidor: quién es, qué compra, con qué frecuencia, dónde y por qué. Describimos sus hábitos de consumo y lo que motiva cada decisión.',
     ['A qué segmentos dirigirte primero', 'Qué mensajes y canales usar con cada perfil', 'Cómo adaptar la oferta a cada segmento'],
     ['Hábitos, frecuencia, gasto y canales de compra', 'Cruces por edad, sexo, nivel socioeconómico y región', 'Segmentación de consumidores con análisis estadístico']),
    ('satisfaccion-del-cliente', 'Encuestas de satisfacción al cliente', g_satisfaccion,
     'Medimos la experiencia de tus clientes y encontramos qué la mejora o la deteriora: atención, tiempos, precio o producto.',
     ['Qué procesos corregir primero', 'Dónde invertir en servicio y atención', 'Si la satisfacción mejora entre una medición y otra'],
     ['Escalas de satisfacción e índice de recomendación (NPS)', 'Análisis de los factores que explican la satisfacción', 'Mediciones periódicas comparables entre sí']),
    ('posicionamiento-de-marca', 'Estudios de posicionamiento de marca', g_posicionamiento,
     'Qué tan conocida es tu marca, cómo la perciben frente a la competencia y qué atributos la distinguen en la mente del consumidor.',
     ['Cómo diferenciarte de cada competidor', 'Qué atributos comunicar', 'Si una campaña movió el conocimiento o la preferencia'],
     ['Conocimiento espontáneo (top of mind) y asistido', 'Embudo de conocimiento, consideración y preferencia', 'Mapa perceptual de marcas y atributos']),
    ('levantamiento-de-encuestas', 'Levantamiento de encuestas', g_campo,
     'Hacemos el trabajo de campo de tu estudio: entrevistas en vivienda, en puntos de afluencia o por teléfono, con supervisión y control de cuotas.',
     ['Alimentar con datos de campo un estudio que tu equipo ya diseñó', 'Avanzar un proyecto sin formar un equipo de encuestadores', 'Comparar regiones o segmentos con la misma calidad de campo'],
     ['Capacitación y supervisión de encuestadores', 'Control de cuotas y registro de rechazos', 'Base de datos validada y documentada']),
    ('analisis-estadistico', 'Investigación cuantitativa y análisis estadístico', g_regresion,
     'Convertimos encuestas y bases de datos en conclusiones medibles: qué variables pesan, qué diferencias son reales y qué segmentos existen.',
     ['Qué factores priorizar', 'Si una diferencia entre grupos es real o es ruido', 'Cómo segmentar a tus clientes'],
     ['Diseño muestral y ponderación', 'Modelos de regresión y análisis de conglomerados', 'Pruebas de significancia y márgenes de error']),
]

MODOS = [
    ('Presencial en vivienda', 'Entrevista cara a cara en el hogar, con selección aleatoria de manzanas y viviendas. Para estudios de población general y zonas con poca conectividad.',
     ['Muestra probabilística', 'Supervisión en campo', 'Registro de rechazos']),
    ('En puntos de afluencia', 'Entrevistas en la salida de tiendas, plazas o puntos de servicio, para llegar a quien ya compra o usa una categoría.',
     ['Cuotas por perfil', 'Rotación de puntos y horarios', 'Supervisión en campo']),
    ('Telefónica automatizada', 'Marcación automatizada con preguntas grabadas. La opción más rápida para mediciones breves y frecuentes.',
     ['Números al azar', 'Filtrado de contestadoras', 'Cuestionarios breves']),
    ('En línea a tus clientes', 'Cuestionarios en línea para la base de clientes de tu organización; útil en encuestas de satisfacción y seguimiento.',
     ['Envío a bases propias', 'Seguimiento de la tasa de respuesta', 'Mediciones comparables']),
]

CALIDAD = [
    ('Diseño muestral documentado', 'Probabilístico cuando se necesita inferir a una población; por cuotas cuando el objetivo es un perfil específico. Siempre explicamos cuál usamos y por qué.'),
    ('Cuestionario revisado y probado', 'Cuidamos la redacción, el orden y las escalas para no inducir respuestas, y probamos el cuestionario antes de salir a campo.'),
    ('Supervisión en campo', 'Encuestadores capacitados, supervisión directa y registro de rechazos y de no respuesta.'),
    ('Verificación de entrevistas', 'Revisamos una parte de las entrevistas para confirmar que se hicieron conforme al protocolo.'),
    ('Validación de la base', 'Pruebas de consistencia, rangos y duplicados antes del análisis.'),
    ('Ponderación y precisión', 'Ajustamos la muestra a la población, por ejemplo por edad y sexo, y reportamos márgenes de error e intervalos de confianza.'),
]

INCLUIDO = ['Diseño metodológico y muestral', 'Cuestionario a la medida', 'Levantamiento y supervisión', 'Procesamiento y ponderación',
            'Informe ejecutivo con hallazgos', 'Tabulados por segmento', 'Ficha metodológica', 'Base de datos anonimizada']
ALCANCE = ['Presentación de resultados', 'Tablero interactivo', 'Segmentación de consumidores', 'Modelos de factores de compra o satisfacción',
           'Comparación entre mediciones', 'Seguimiento periódico']

SOLUCIONES = [
    ('Empresas', 'Estudio completo, de la pregunta de negocio a la presentación de resultados ante tu equipo directivo.',
     ['Lanzamientos y expansión a nuevos mercados', 'Experiencia y satisfacción de clientes', 'Marca, comunicación y competencia']),
    ('Instituciones', 'Gobiernos, universidades y organizaciones que necesitan encuestas a población o a usuarios de sus servicios, con documentación metodológica completa.',
     ['Satisfacción de usuarios de servicios', 'Diagnósticos de población', 'Mediciones periódicas comparables']),
    ('Agencias y consultoras', 'Levantamiento, procesamiento o análisis como parte de tu proyecto, con la confidencialidad que exige tu cliente final.',
     ['Solo campo o estudio completo', 'Bases y tabulados listos para tu análisis', 'Confidencialidad frente a tu cliente']),
]

FAQ = [
    ('¿Cuánto cuesta un estudio de mercado?', 'Depende del objetivo, de la población que hay que entrevistar, la cobertura, el tamaño de muestra, la modalidad y el plazo. Con esa información te enviamos una propuesta con alcance y costo detallados.'),
    ('¿Cuánto tarda una investigación de mercados?', 'El plazo se define en cada propuesta según el tamaño de muestra, la modalidad y la cobertura. Si tienes una fecha límite, cuéntanos desde el principio para diseñar un estudio que la cumpla.'),
    ('¿Qué tamaño de muestra necesito?', 'El que te dé la precisión suficiente para tu decisión. Si quieres comparar segmentos, regiones o marcas, la muestra debe crecer. Lo definimos contigo en el diseño.'),
    ('¿Qué diferencia hay entre un estudio de mercado y una encuesta de satisfacción?', 'El estudio de mercado mira hacia fuera: demanda, consumidores y competencia. La encuesta de satisfacción mira hacia dentro: la experiencia de quienes ya son tus clientes. Muchas empresas combinan ambos.'),
    ('¿Pueden encuestar a mis propios clientes?', 'Sí, siempre que tu organización pueda contactarlos conforme a su aviso de privacidad. Acordamos contigo el envío, el uso de los datos y la confidencialidad.'),
    ('¿Trabajan con agencias de investigación?', 'Sí. Podemos hacer solo el levantamiento, el procesamiento y análisis o el estudio completo, con la confidencialidad que tu proyecto requiera.'),
    ('¿Dónde pueden levantar encuestas?', 'La cobertura se define en cada propuesta según dónde está la población que necesitas entrevistar. Indícanos las ciudades, estados o regiones de tu interés y te confirmamos cómo cubrirlos.'),
    ('¿Los resultados son confidenciales?', 'Sí. El estudio es tuyo: no publicamos resultados ni mencionamos a quien nos contrata sin autorización.'),
]
