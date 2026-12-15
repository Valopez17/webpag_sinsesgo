"""Bloques de /encuestas-electorales (rediseño editorial): composición del héroe, catálogo de estudios,
seis visualizaciones de «Qué medimos», experiencia documentada, metodología y entregables, y «México, en datos».

Lo usa tools/build_paginas.py. Todo se prerenderiza en el HTML (SVG estático, sin JavaScript).
Reglas:
- Las visualizaciones de «Qué medimos» son ILUSTRATIVAS (datos ficticios) y así se rotulan una por una.
- Candidaturas y personas sin nombre ni color partidista: una sola tinta (petróleo) para opciones de voto.
- Experiencia: solo proyectos ya documentados por Sin Sesgo (encuesta de salida 2021 y tres municipales 2024).
- Coral solo para CTA; la paleta complementaria solo en gráficas.
"""
import json, math, os

# Paleta institucional y complementaria (solo visualización)
INK, MINERAL, CORAL = '#17212B', '#3458A4', '#F26D6D'
MARFIL, BLANCO = '#F3F0E9', '#F8F9FA'
MOSTAZA, VERDE, LAVANDA, TERRACOTA = '#D9B34C', '#629B91', '#A39AC5', '#CC927A'
OLIVA, NIEBLA, ROSA, PETROLEO = '#A6B56D', '#B1C8DB', '#D8A8B5', '#397C85'
MUTE, RULE, SOFT = '#5E6670', '#C9CED3', '#E4E0D6'
FT = "'Inter Tight',Manrope,Arial,sans-serif"


def esc(s):
    return str(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')


def t(x, y, s, size=12, fill=INK, w=500, anchor='start', extra=''):
    return '<text x="%s" y="%s" font-family="%s" font-size="%s" font-weight="%s" fill="%s" text-anchor="%s"%s>%s</text>' % (
        round(x, 1), round(y, 1), FT, size, w, fill, anchor, extra, esc(s))


def svg(vb_w, vb_h, body, label, cls='ee-svg'):
    return ('<svg class="%s" viewBox="0 0 %d %d" role="img" aria-label="%s" focusable="false">%s</svg>' % (cls, vb_w, vb_h, esc(label), body))


# ------------------------------------------------------------------ héroe
def heroe():
    """Anatomía de una encuesta: 80 puntos (respuestas) que pasan de muestra a evidencia. Conceptual, sin datos."""
    cols, rows, g = 10, 8, 34
    dots = ''
    for i in range(cols * rows):
        r, c = divmod(i, cols)
        f = MINERAL if i < 34 else ('#8FA6C9' if i < 58 else '#D3DDE7')
        dots += '<circle cx="%d" cy="%d" r="11" fill="%s" style="--k:%d"/>' % (c * g + 13, r * g + 13, f, i)
    pic = '<svg class="ee-dots" viewBox="0 0 %d %d" aria-hidden="true" focusable="false">%s</svg>' % (cols * g - 8, rows * g - 8, dots)
    return ('<figure class="ee-anat"><p class="ee-k2">Anatomía de una encuesta</p>'
            + pic + '<figcaption><b>Muestra · Levantamiento · Análisis</b><span>Representación conceptual</span></figcaption></figure>')


# ------------------------------------------------------------------ catálogo de estudios
def glyph(kind):
    """Pictograma de escala: 1, 3 y 7 hexágonos; línea de seguimiento; urna de casilla."""
    def hexa(cx, cy, r, fill):
        p = ' '.join('%.1f,%.1f' % (cx + r * math.cos(math.pi / 3 * k + math.pi / 6), cy + r * math.sin(math.pi / 3 * k + math.pi / 6)) for k in range(6))
        return '<polygon points="%s" fill="%s" stroke="%s" stroke-width="1.5"/>' % (p, fill, BLANCO)
    r, dx, dy = 9, 15.6, 13.5
    if kind == 'municipal':
        b = hexa(32, 28, r, MINERAL)
    elif kind == 'distrital':
        b = hexa(24, 28, r, MINERAL) + hexa(24 + dx, 28, r, MINERAL) + hexa(24 + dx / 2, 28 - dy, r, MINERAL)
    elif kind == 'estatal':
        b = ''.join(hexa(32 + x, 28 + y, r, MINERAL) for x, y in [(0, 0), (dx, 0), (-dx, 0), (dx / 2, -dy), (-dx / 2, -dy), (dx / 2, dy), (-dx / 2, dy)])
    elif kind == 'seguimiento':
        pts = [(6, 40), (20, 32), (34, 34), (48, 22), (60, 18)]
        b = '<polyline points="%s" fill="none" stroke="%s" stroke-width="2"/>' % (' '.join('%d,%d' % p for p in pts), MINERAL)
        b += ''.join('<circle cx="%d" cy="%d" r="4" fill="%s"/>' % (x, y, MINERAL) for x, y in pts)
    else:  # salida: urna con boleta
        b = ('<rect x="12" y="24" width="40" height="26" rx="2" fill="%s"/><rect x="22" y="22" width="20" height="4" fill="%s"/>'
             '<rect x="25" y="6" width="14" height="20" fill="%s" stroke="%s" stroke-width="1.5"/><path d="M29 13h6M29 17h4" stroke="%s" stroke-width="1.5"/>') % (MINERAL, INK, BLANCO, INK, INK)
    return '<svg class="ee-gl" viewBox="0 0 64 56" aria-hidden="true" focusable="false">%s</svg>' % b


ESTUDIOS = [
    ('municipal', 'Encuesta municipal', 'Un municipio o alcaldía.', '400–800 entrevistas', 'Encuestas preelectorales'),
    ('distrital', 'Encuesta distrital', 'Un distrito local o federal.', '600–1,200 entrevistas', 'Encuestas preelectorales'),
    ('estatal', 'Encuesta estatal', 'Toda la entidad; por zona si la muestra lo permite.', '1,000–3,000 entrevistas', 'Encuestas preelectorales'),
    ('seguimiento', 'Seguimiento periódico', 'Mediciones comparables en el tiempo.', 'Diseño comparable', 'Encuestas preelectorales'),
    ('salida', 'Encuesta de salida', 'El voto ya emitido, el día de la jornada.', 'En casilla', 'Encuestas de salida'),
]


def estudios():
    filas = ''
    for i, (k, n, d, meta, svc) in enumerate(ESTUDIOS, 1):
        filas += ('<li class="ee-est"><span class="ee-est-n" aria-hidden="true">%02d</span>%s<div class="ee-est-t"><h3>%s</h3><p>%s</p></div>'
                  '<span class="ee-est-m">%s</span>'
                  '<a class="ee-est-a" href="/#contacto" data-modal data-ev="cotiza" data-loc="ee-estudio-%s" data-servicio="%s">Cotizar <span class="vh">%s</span><i aria-hidden="true">→</i></a></li>') % (
            i, glyph(k), esc(n), esc(d), esc(meta), k, esc(svc), esc(n.lower()))
    return '<ol class="ee-ests">%s</ol>' % filas


# ------------------------------------------------------------------ «Qué medimos»: seis lenguajes gráficos
ILU = '<span class="ee-ilu">Ilustrativo</span>'


def v_preferencias():
    W, H = 440, 236
    data = [('Candidatura A', 38), ('Candidatura B', 29), ('Candidatura C', 14), ('Otra', 6), ('No sabe / no responde', 13)]
    x0, sc = 150, 5.8
    b = ''
    for i, (lbl, v) in enumerate(data):
        y = 14 + i * 44
        col = PETROLEO if i < 3 else '#B9C0C6'
        b += t(0, y + 17, lbl if len(lbl) < 16 else 'No sabe / no resp.', 13, INK, 600)
        b += '<rect x="%d" y="%d" width="%.1f" height="24" fill="%s"/>' % (x0, y, v * sc, col)
        if i < 3:  # margen de error ilustrativo ±3.5
            cx = x0 + v * sc
            e = 3.5 * sc
            b += '<path d="M%.1f %d h%.1f M%.1f %d v8 M%.1f %d v8" stroke="%s" stroke-width="1.5"/>' % (cx - e, y + 12, 2 * e, cx - e, y + 8, cx + e, y + 8, INK)
        b += t(x0 + v * sc + (3.5 * sc + 8 if i < 3 else 8), y + 18, '%d%%' % v, 15, INK, 500)
    b += '<path d="M%d 6 V%d" stroke="%s" stroke-width="1"/>' % (x0, H - 8, INK)
    return svg(W, H, b, 'Gráfica ilustrativa con datos ficticios: intención de voto por candidatura, con barras y su margen de error.')


def v_conocimiento():
    W, H = 360, 236
    data = [('Persona A', 82), ('Persona B', 64), ('Persona C', 47), ('Persona D', 35), ('Persona E', 21)]
    x0, x1 = 84, 340
    sc = (x1 - x0) / 100
    b = ''.join('<path d="M%.1f 8 V%d" stroke="%s" stroke-width="1" stroke-dasharray="2 3"/>' % (x0 + p * sc, H - 26, RULE) for p in (0, 50, 100))
    b += t(x0, H - 8, '0', 11, MUTE, 500, 'middle') + t(x0 + 50 * sc, H - 8, '50', 11, MUTE, 500, 'middle') + t(x1, H - 8, '100 %', 11, MUTE, 500, 'end')
    for i, (lbl, v) in enumerate(data):
        y = 24 + i * 40
        b += t(0, y + 4, lbl, 13, INK, 600)
        b += '<path d="M%d %d H%.1f" stroke="%s" stroke-width="3"/>' % (x0, y, x0 + v * sc, LAVANDA)
        b += '<circle cx="%.1f" cy="%d" r="8" fill="%s" stroke="%s" stroke-width="1.5"/>' % (x0 + v * sc, y, LAVANDA, INK)
        b += t(x0 + v * sc + (-14 if v > 75 else 14), y - 12 if v > 75 else y + 4, '%d' % v, 12, INK, 600, 'middle' if v > 75 else 'start')
    return svg(W, H, b, 'Gráfica ilustrativa con datos ficticios: porcentaje que conoce a cinco personas públicas sin nombre.')


def v_imagen():
    W, H = 340, 210
    data = [('Persona A', 32, 41), ('Persona B', 22, 35), ('Persona C', 30, 22), ('Persona D', 12, 18)]
    cx, sc = 190, 3.0
    b = t(cx - 6, 12, 'Mala', 11, MUTE, 600, 'end') + t(cx + 6, 12, 'Buena', 11, MUTE, 600)
    for i, (lbl, neg, pos) in enumerate(data):
        y = 26 + i * 44
        b += t(0, y + 18, lbl, 13, INK, 600)
        b += '<rect x="%.1f" y="%d" width="%.1f" height="26" fill="%s"/>' % (cx - neg * sc, y, neg * sc, ROSA)
        b += '<rect x="%d" y="%d" width="%.1f" height="26" fill="%s"/>' % (cx, y, pos * sc, VERDE)
        b += t(cx - neg * sc - 5, y + 18, '%d' % neg, 12, INK, 600, 'end') + t(cx + pos * sc + 5, y + 18, '%d' % pos, 12, INK, 600)
    b += '<path d="M%d 18 V%d" stroke="%s" stroke-width="1.5"/>' % (cx, H - 4, INK)
    return svg(W, H, b, 'Gráfica ilustrativa con datos ficticios: opinión buena y mala de cuatro personas públicas sin nombre.')


def v_evaluacion():
    W, H = 300, 210
    a, d = 46, 41  # aprueba, desaprueba; resto no sabe
    b = ''
    for i in range(100):
        r, c = divmod(i, 10)
        col = MOSTAZA if i < a else (NIEBLA if i < a + d else SOFT)
        b += '<rect x="%d" y="%d" width="14" height="14" rx="2" fill="%s"/>' % (c * 18, r * 18 + 14, col)
    b += '<text x="194" y="70" font-family="\'Instrument Serif\',Georgia,serif" font-size="52" fill="%s">46%%</text>' % INK
    b += t(196, 92, 'aprueba', 13, INK, 600)
    for j, (col, lbl) in enumerate([(MOSTAZA, 'Aprueba'), (NIEBLA, 'Desaprueba'), (SOFT, 'No sabe')]):
        y = 132 + j * 22
        b += '<rect x="196" y="%d" width="12" height="12" rx="2" fill="%s"/>' % (y - 10, col) + t(214, y, lbl, 12, INK, 500)
    return svg(W, H, b, 'Gráfica ilustrativa con datos ficticios: de cada 100 personas, 46 aprueban al gobierno, 41 desaprueban y 13 no saben.')


def v_problemas():
    W, H = 340, 210
    # Mapa de árbol (cortes alternos) con los mismos valores ficticios de la versión anterior de la página
    data = [('Seguridad', 34, PETROLEO, BLANCO), ('Empleo', 21, OLIVA, INK), ('Agua', 17, NIEBLA, INK), ('Servicios', 12, TERRACOTA, INK), ('Salud', 9, LAVANDA, INK), ('Otro', 7, ROSA, INK)]
    tot = sum(v for _, v, _, _ in data)
    x, y, w, h = 0.0, 0.0, float(W), float(H)
    b, vert, rest = '', True, tot
    for i, (lbl, v, col, tc) in enumerate(data):
        last = i == len(data) - 1
        if vert:
            ww = w if last else w * v / rest
            rx, ry, rw, rh = x, y, ww, h
            x += ww; w -= ww
        else:
            hh = h if last else h * v / rest
            rx, ry, rw, rh = x, y, w, hh
            y += hh; h -= hh
        rest -= v; vert = not vert
        b += '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" stroke="%s" stroke-width="2"/>' % (rx, ry, rw, rh, col, BLANCO)
        if rw > 46 and rh > 34:
            b += t(rx + 8, ry + 20, lbl, 12, tc, 600) + t(rx + 8, ry + 38, '%d%%' % v, 13, tc, 500)
        else:
            b += t(rx + rw / 2, ry + rh / 2 + 4, '%d%%' % v, 11, tc, 600, 'middle')
    return svg(W, H, b, 'Gráfica ilustrativa con datos ficticios: principal problema del municipio. Seguridad 34 %, empleo 21 %, agua 17 %, servicios 12 %, salud 9 % y otro 7 %.')


def v_evolucion():
    a = [31, 33, 34, 36, 37, 39]
    c = [30, 29, 31, 28, 29, 27]

    def dibuja(W, H, x0, x1, etq, fs, cls):
        y0, y1, lo, hi = H - 40, 16, 20, 45
        X = lambda i: x0 + i * (x1 - x0) / (len(a) - 1)
        Y = lambda v: y0 - (v - lo) * (y0 - y1) / (hi - lo)
        b = ''
        for v in (20, 30, 40):
            b += '<path d="M%d %.1f H%d" stroke="%s" stroke-width="1" stroke-dasharray="2 4"/>' % (x0, Y(v), x1, RULE) + t(x0 - 8, Y(v) + 4, '%d' % v, 11, MUTE, 500, 'end')
        band = ' '.join('%.1f,%.1f' % (X(i), Y(v + 3)) for i, v in enumerate(a)) + ' ' + ' '.join('%.1f,%.1f' % (X(i), Y(v - 3)) for i, v in reversed(list(enumerate(a))))
        b += '<polygon points="%s" fill="%s" opacity=".18"/>' % (band, PETROLEO)
        for serie, col, nombre in ((a, PETROLEO, 'favorable'), (c, TERRACOTA, 'desfavorable')):
            b += '<polyline points="%s" fill="none" stroke="%s" stroke-width="3" stroke-linejoin="round"/>' % (' '.join('%.1f,%.1f' % (X(i), Y(v)) for i, v in enumerate(serie)), col)
            b += ''.join('<circle cx="%.1f" cy="%.1f" r="4.5" fill="%s"/>' % (X(i), Y(v), col) for i, v in enumerate(serie))
            b += t(x1 + 12, Y(serie[-1]) + 5, '%d%% %s' % (serie[-1], nombre), fs, INK, 600)
        for i in range(len(a)):
            b += t(X(i), H - 14, etq(i), 11, MUTE, 500, 'middle')
        return svg(W, H, b, 'Gráfica ilustrativa con datos ficticios: evolución de la opinión favorable y desfavorable en seis mediciones, con banda de margen de error.', cls)

    return (dibuja(1000, 230, 40, 820, lambda i: 'Medición %d' % (i + 1), 14, 'ee-svg ee-d')
            + dibuja(360, 250, 26, 236, lambda i: 'M%d' % (i + 1), 12, 'ee-svg ee-mv'))


MEDIMOS = [
    ('ee-m-pref', 'Preferencias electorales', 'Intención de voto por candidatura y escenarios de competencia.', v_preferencias),
    ('ee-m-con', 'Conocimiento de figuras públicas', 'Quién es conocido y por cuánta gente.', v_conocimiento),
    ('ee-m-img', 'Imagen y opinión', 'Balance de opiniones buenas y malas.', v_imagen),
    ('ee-m-eval', 'Evaluación de gobierno', 'Aprobación municipal, estatal o federal.', v_evaluacion),
    ('ee-m-prob', 'Problemas públicos', 'Los temas que pesan en ese territorio.', v_problemas),
    ('ee-m-evo', 'Evolución de la opinión', 'Cambios entre mediciones comparables.', v_evolucion),
]


def medimos():
    return ''.join('<figure class="ee-m %s"><figcaption><h3>%s</h3></figcaption>%s%s</figure>' % (c, esc(n), f(), ILU)
                   for c, n, d, f in MEDIMOS)


# ------------------------------------------------------------------ experiencia documentada
PROYECTOS = [('Fresnillo, Zacatecas', 'Presencial en vivienda'), ('Villanueva, Zacatecas', 'Presencial en vivienda'), ('Zacatecas (capital)', 'Telefónica automatizada')]


def municipales():
    return ('<div class="ee-mun"><p class="ee-mun-k">Estudios municipales · 2024</p><ul>'
            + ''.join('<li><b>%s</b><span>600 entrevistas · %s</span></li>' % (esc(l), esc(m.lower())) for l, m in PROYECTOS)
            + '</ul><p class="ee-mun-n">Presenciales: muestreo polietápico estratificado.</p></div>')


# ------------------------------------------------------------------ metodología y entregables
# Textos tomados de la versión anterior de la página y de sus preguntas frecuentes (sin capacidades nuevas)
MODOS = [
    ('vivienda', 'Presencial en vivienda', 'Entrevista cara a cara en el domicilio, con boleta simulada para la pregunta de voto.',
     ['Secciones electorales como unidad de muestreo', 'Manzanas y viviendas al azar', 'Supervisión en campo'],
     'zonas con poca cobertura telefónica.'),
    ('telefono', 'Telefónica automatizada', 'Marcación automatizada a fijos y móviles, con preguntas grabadas en voz sintética.',
     ['Números al azar', 'Filtrado de contestadoras', 'Verificación de residencia'],
     'mediciones frecuentes y resultados rápidos.'),
    # NUEVA (indicada por Sin Sesgo el 15 dic 2026): textos pendientes de validación; no es una muestra probabilística
    ('electronica', 'Electrónica / WhatsApp', 'Cuestionario en línea que se responde desde el celular, con enlace enviado por WhatsApp.',
     ['Enlace directo al cuestionario', 'Respuesta desde cualquier dispositivo', 'Seguimiento de la tasa de respuesta'],
     'consultas ágiles a poblaciones conectadas.'),
]

# Nota de alcance (aprobada por Sin Sesgo el 15 dic 2026): el levantamiento por enlace no es probabilístico
NOTA_MODO = {'electronica': 'Nota: es una muestra no probabilística; complementa, no sustituye, a la encuesta presencial o telefónica.'}

ICONO_MODO = {
    'vivienda': '<path d="M5 15 16 6l11 9"/><path d="M8 13v13h16V13"/><path d="M13.5 26v-7h5v7"/>',
    'telefono': '<rect x="10" y="4" width="12" height="24" rx="2.5"/><path d="M14 23.5h4"/><path d="M25 10a6 6 0 0 1 0 8M28 7a10 10 0 0 1 0 14"/>',
    'electronica': '<path d="M16 5a11 11 0 0 0-9.6 16.4L5 27l5.8-1.4A11 11 0 1 0 16 5z"/><path d="M11 14h10M11 18h6"/>',
}

# Entregables adicionales: pictograma y color de acento (paleta de visualización, sobre fondo tinta)
EXTRA = {
    'Presentación de resultados': (MINERAL, '<rect x="5" y="7" width="26" height="17" rx="1.5"/><path d="M18 24v5M13 29h10"/><path d="M11 19v-3M16 19v-6M21 19v-4M26 19v-8"/>'),
    'Cruces avanzados': (PETROLEO, '<rect x="5" y="6" width="26" height="24" rx="1.5"/><path d="M5 14h26M5 22h26M14 6v24M23 6v24"/><rect x="14" y="14" width="9" height="8" fill="currentColor" stroke="none" opacity=".55"/>'),
    'Análisis territorial y cartografía': ('#B08A22', '<path d="M12 6l6 3.5v7L12 20l-6-3.5v-7z"/><path d="M24 6l6 3.5v7L24 20l-6-3.5"/><path d="M18 16.5l6 3.5v7L18 30.5l-6-3.5v-7"/>'),
    'Tablero interactivo': ('#B4644A', '<rect x="4" y="6" width="28" height="24" rx="1.5"/><path d="M4 12h28"/><path d="M9 25l5-6 4 3 6-7 4 4"/><circle cx="8" cy="9" r=".9" fill="currentColor"/>'),
    'Comparación entre mediciones': ('#22407E', '<path d="M5 29h26"/><rect x="8" y="15" width="6" height="14"/><rect x="15" y="9" width="6" height="20" fill="currentColor" stroke="none" opacity=".55"/><rect x="24" y="12" width="5" height="17"/>'),
}


def metodo():
    modos = ''
    for k, nombre, desc, xs, ideal in MODOS:
        modos += ('<article class="ee-modo ee-modo-%s">'
                  '<svg class="ee-modo-i" viewBox="0 0 32 32" aria-hidden="true" focusable="false">%s</svg>'
                  '<h3>%s</h3><p>%s</p><ul>%s</ul>%s'
                  '<p class="ee-ideal"><b>Ideal para:</b> %s</p></article>') % (
            k, ICONO_MODO[k], esc(nombre), esc(desc), ''.join('<li>%s</li>' % esc(x) for x in xs),
            ('<p class="ee-modo-nota">%s</p>' % esc(NOTA_MODO[k])) if k in NOTA_MODO else '', esc(ideal))
    return '<div class="ee-modos">' + modos + '</div>'


def _portada():
    # Matriz 8 × 6 con un grupo resaltado en mostaza (motivo gráfico, sin datos)
    hi = {2, 9, 10, 17, 18, 19, 26, 27, 35}
    pts = ''.join('<circle cx="%d" cy="%d" r="9" fill="%s"/>' % ((i % 8) * 30 + 10, (i // 8) * 26 + 10, MOSTAZA if i in hi else '#5E6B78') for i in range(48))
    return ('<figure class="ee-qr-cov"><div class="ee-qr-ch"><span>Informe ejecutivo</span><span>Sin Sesgo</span></div>'
            '<p class="ee-qr-ct">Encuesta municipal de opinión.</p>'
            '<svg viewBox="0 0 230 150" aria-hidden="true" focusable="false">' + pts + '</svg>'
            '<figcaption>Resultados, interpretación y análisis estadístico.</figcaption></figure>')


def _panel(n, titulo, cuerpo, etiqueta):
    return ('<figure class="ee-qr-p"><figcaption><span>%s / %s</span></figcaption>%s<p class="ee-qr-ilu">%s</p></figure>' % (n, esc(titulo), cuerpo, etiqueta))


def _graficas():
    filas = [('A', 100, MINERAL), ('B', 71, '#C3CAD2'), ('C', 52, '#C3CAD2'), ('D', 30, '#C3CAD2')]
    b = ''.join(t(0, 26 + i * 30, l, 14, INK, 500) + '<rect x="28" y="%d" width="%.1f" height="18" fill="%s"/>' % (12 + i * 30, w * 1.9, c) for i, (l, w, c) in enumerate(filas))
    return ('<p class="ee-qr-pt">Distribución de respuestas</p>'
            '<svg class="ee-qr-svg" viewBox="0 0 230 130" role="img" aria-label="Gráfica ilustrativa: barras de distribución de respuestas, sin datos reales." focusable="false">' + b + '</svg>')


def _ficha():
    filas = ['Universo de estudio', 'Diseño muestral', 'Levantamiento', 'Margen de error']
    return ('<ul class="ee-qr-fi">' + ''.join('<li><span>%s</span><i%s></i></li>' % (esc(f), ' class="is-hi"' if f == 'Margen de error' else '') for f in filas) + '</ul>')


def _tabulados():
    th = ''.join('<th scope="col">%s</th>' % h for h in ('18–29', '30–49', '50+'))
    rows = [('Aprueba', (41, 46, 52)), ('Desaprueba', (47, 44, 39)), ('No sabe', (12, 10, 9))]
    tb = ''.join('<tr><th scope="row">%s</th>%s</tr>' % (r, ''.join('<td%s>%d%%</td>' % (' class="is-hi"' if (r, j) == ('Aprueba', 2) else '', v) for j, v in enumerate(vs))) for r, vs in rows)
    return '<table class="ee-qr-tb"><thead><tr><th scope="col"><span class="vh">Respuesta</span></th>' + th + '</tr></thead><tbody>' + tb + '</tbody></table>'


def _base():
    cab = ('id', 'edad', 'p1', 'p2', 'pond')
    filas = [('0001', 34, 4, 2, '0.97'), ('0002', 52, 5, 1, '1.12'), ('0003', 27, 3, 3, '0.88'), ('0004', 61, 4, 2, '1.05')]
    return ('<table class="ee-qr-db"><thead><tr>' + ''.join('<th scope="col">%s</th>' % c for c in cab) + '</tr></thead><tbody>'
            + ''.join('<tr>' + ''.join('<td>%s</td>' % v for v in f) + '</tr>' for f in filas) + '</tbody></table>'
            '<p class="ee-qr-pn">Sin nombres, teléfonos ni domicilios.</p>')


def recibes(inc, opt):
    ilu = 'Ilustrativo · datos ficticios'
    comp = ('<div class="ee-qr">' + _portada()
            + '<div class="ee-qr-g">'
            + _panel('01', 'Gráficas de resultados', _graficas(), ilu)
            + _panel('02', 'Ficha metodológica', _ficha(), 'Ilustrativo')
            + _panel('03', 'Tabulados', _tabulados(), ilu)
            + _panel('04', 'Base de datos anonimizada', _base(), ilu)
            + '</div></div>')
    incl = '<div class="ee-inc-w"><h3>Incluido en cada estudio</h3><ul class="ee-inc">' + ''.join('<li>%s</li>' % esc(x) for x in inc) + '</ul></div>'
    extra = ''
    for x in opt:
        col, ic = EXTRA[x]
        extra += ('<li style="--ac:%s"><svg viewBox="0 0 36 36" aria-hidden="true" focusable="false">%s</svg><span>%s</span></li>' % (col, ic, esc(x)))
    adic = ('<div class="ee-extra"><h3>Entregables adicionales</h3><ul>' + extra + '</ul>'
            '<div class="ee-extra-f"><p>Se suman según el alcance de tu estudio.</p>'
            '<a class="ee-extra-a" href="/#contacto" data-modal data-ev="cotiza" data-loc="ee-entregables" data-servicio="Encuestas preelectorales">'
            'Cotizar con entregables <i aria-hidden="true">→</i></a></div></div>')
    return comp + '<div class="ee-qr-b">' + incl + adic + '</div>'


# ------------------------------------------------------------------ México, en datos
def mexico_en_datos(root):
    reg = json.load(open(os.path.join(root, 'tools/publicaciones/registro.json'), encoding='utf-8'))
    pubs = [p for p in reg['publicaciones'] if p.get('estado') == 'publicada'][:2]
    cards = ''
    for p in pubs:
        img = '/assets/publicaciones/%s/portada.jpg' % p['slug']
        assert os.path.exists(os.path.join(root, img.lstrip('/'))), img
        cards += ('<li><a class="ee-pub" href="/publicaciones/%s"><img src="%s" alt="%s" width="1200" height="630" loading="lazy" decoding="async">'
                  '<h3>%s</h3><span class="ee-pub-l">Leer investigación <i aria-hidden="true">↗</i></span></a></li>') % (
            p['slug'], img, esc(p['imagen_alt']), esc(p['titulo'].split(':')[0]))
    return '<ul class="ee-pubs">%s</ul>' % cards
