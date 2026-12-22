"""pubkit — componentes de la plantilla editorial «México, en datos».

Gráficas SVG originales, generadas en Python desde los datos de cada publicación.
- Cada gráfica se dibuja dos veces: «ancho» (escritorio, 960 px de diseño) y «movil» (400 px),
  para que el texto conserve su tamaño en cualquier pantalla. El CSS muestra solo una.
- Colores del sistema visual (docs/sistema-visual.md): tinta, gris y mineral codifican datos;
  el coral solo marca un umbral o una línea por gráfica y nunca una categoría.
- Sin dependencias: texto plano de SVG, legible sin JavaScript.
"""
import math
import re

INK, PAPER, MUTE = '#17212B', '#F8F9FA', '#55606B'
MINERAL, MINERAL_M, MINERAL_L = '#3458A4', '#8FA6D3', '#DDE5F2'
BLUE, BLUE_L, GRAY, LINE, CORAL = '#C4D7E4', '#E8EFF4', '#B7C1CA', '#D5DBE1', '#F26D6D'
SANS = "Manrope,system-ui,sans-serif"
SERIF = "'Instrument Serif',Georgia,serif"
ANCHO, MOVIL = 960, 400


def esc(s):
    return str(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')


def num(n):
    """Número con separador de miles (convención de México)."""
    return '{:,}'.format(n)


def r(n):
    return ('%.1f' % n).rstrip('0').rstrip('.')


def svg(w, h, body, label, uid):
    # role=img + <title>: el nombre accesible resume la gráfica; los datos completos van en la tabla «Ver los datos»
    return ('<svg class="pub-svg" viewBox="0 0 %s %s" role="img" aria-labelledby="%s" xmlns="http://www.w3.org/2000/svg">'
            '<title id="%s">%s</title>%s</svg>') % (r(w), r(h), uid, uid, esc(label), body)


def text(x, y, s, size=14, weight=500, fill=INK, anchor='start', family=SANS, extra=''):
    return '<text x="%s" y="%s" font-family="%s" font-size="%s" font-weight="%s" fill="%s" text-anchor="%s"%s>%s</text>' % (
        r(x), r(y), family, r(size), weight, fill, anchor, extra, esc(s))


# ---------------------------------------------------------------- cartograma hexagonal
def cartograma(geo, categoria, estilos, w, label, uid):
    """geo: assets/data/mx-entidades.json · categoria: {code: clave} · estilos: {clave: (relleno, color_texto)}."""
    S3 = math.sqrt(3)
    pts = []
    for e in geo['entidades']:
        c, f = e['hex']
        pts.append((e, S3 * (c + (0.5 if f % 2 else 0)) + S3 / 2, 1 + f * 1.5))
    gw = max(p[1] for p in pts) + S3 / 2
    gh = max(p[2] for p in pts) + 1
    k = w / gw
    h = gh * k
    out = []
    for e, x, y in pts:
        cat = categoria[e['code']]
        fill, tc = estilos[cat]
        rr = 0.94 * k
        poly = ' '.join('%s,%s' % (r(x * k + rr * math.cos(math.radians(60 * i - 90))), r(y * k + rr * math.sin(math.radians(60 * i - 90)))) for i in range(6))
        stroke = ' stroke="%s" stroke-width="%s"' % (INK, r(k * .06)) if cat == 'solo-ayuntamientos' else ''
        out.append('<g><title>%s</title><polygon points="%s" fill="%s"%s/>' % (esc(e['name']), poly, fill, stroke))
        lab = e['abbr'] if w >= 600 else e['code']
        out.append(text(x * k, y * k + k * .12, lab, size=k * (.34 if w >= 600 else .44), weight=700, fill=tc, anchor='middle') + '</g>')
    return svg(w, h, ''.join(out), label, uid)


# ---------------------------------------------------------------- retícula de 100 cuadros (waffle)
def reticula(partes, w, label, uid, nota=None):
    """partes: [(etiqueta, valor, color)] en orden. Cada cuadro = 1 % del total (redondeo por restos mayores)."""
    total = sum(p[1] for p in partes)
    exact = [p[1] * 100 / total for p in partes]
    cuad = [int(math.floor(x)) for x in exact]
    for i in sorted(range(len(partes)), key=lambda i: -(exact[i] - cuad[i]))[:100 - sum(cuad)]:
        cuad[i] += 1
    ancho = w >= 600
    side = (w * .46) if ancho else w
    gap = side * .012
    cell = (side - gap * 9) / 10
    out, idx = [], 0
    colores = []
    for (lab, v, col), n in zip(partes, cuad):
        colores += [col] * n
    for i, col in enumerate(colores):
        # se llena por columnas, de abajo arriba, como una barra apilada que crece
        cx, cy = i // 10, 9 - i % 10
        out.append('<rect x="%s" y="%s" width="%s" height="%s" rx="%s" fill="%s"/>' % (r(cx * (cell + gap)), r(cy * (cell + gap)), r(cell), r(cell), r(cell * .08), col))
    # leyenda con valores
    lx, ly = (side + w * .06, 6) if ancho else (0, side + 34)
    fs = 15 if ancho else 17
    rowh = (side - 12) / len(partes) if ancho else 54
    for j, ((lab, v, col), n) in enumerate(zip(partes, cuad)):
        y = ly + j * rowh
        out.append('<rect x="%s" y="%s" width="14" height="14" rx="2" fill="%s"/>' % (r(lx), r(y + 2), col))
        out.append(text(lx + 24, y + 14, lab, size=fs, weight=600))
        pct = v * 100 / total
        pct_s = ('%.1f %%' % pct) if pct >= 1 else 'menos de 0.1 %' if pct < .1 else ('%.1f %%' % pct)
        out.append(text(lx + 24, y + 14 + fs * 1.35, '%s  ·  %s' % (num(v), pct_s), size=fs - 1, weight=500, fill=MUTE))
    h = side if ancho else ly + len(partes) * rowh
    if nota:
        h += 8
    return svg(w, h + 4, ''.join(out), label, uid)


# ---------------------------------------------------------------- barras horizontales ordenadas
def barras(filas, w, label, uid, destacar=(), corchete=None, unidad=''):
    """filas: [(etiqueta, valor)] ya ordenadas. destacar: etiquetas en mineral. corchete: (n_primeras, texto) anotación."""
    ancho = w >= 600
    fs = 14 if ancho else 15
    rowh = 24 if ancho else 26
    labw = 150 if ancho else 128
    right = 210 if (ancho and corchete) else 44
    vmax = max(v for _, v in filas)
    bw = w - labw - right
    out = []
    for i, (lab, v) in enumerate(filas):
        y = i * rowh
        col = MINERAL if lab in destacar else GRAY
        out.append(text(labw - 10, y + rowh * .68, lab, size=fs, weight=600 if lab in destacar else 500, anchor='end'))
        out.append('<rect x="%s" y="%s" width="%s" height="%s" fill="%s"/>' % (labw, r(y + 4), r(max(1, v / vmax * bw)), r(rowh - 8), col))
        out.append(text(labw + v / vmax * bw + 6, y + rowh * .68, num(v) + unidad, size=fs - 1, weight=700 if lab in destacar else 500, fill=INK if lab in destacar else MUTE))
    h = len(filas) * rowh
    if corchete:
        n, msg = corchete
        y0, y1 = 4, n * rowh - 4
        if ancho:
            x = labw + filas[0][1] / vmax * bw + 52
            out.append('<path d="M%s %sh8V%sh-8" fill="none" stroke="%s" stroke-width="1.5"/>' % (r(x), r(y0), r(y1), INK))
            for k, line in enumerate(msg):
                out.append(text(x + 18, (y0 + y1) / 2 - (len(msg) - 1) * 10 + k * 20 + 5, line, size=15 if k == 0 else 13, weight=700 if k == 0 else 500, fill=INK if k == 0 else MUTE))
        else:
            # en móvil la anotación va debajo de la cuarta barra, alineada con las barras
            pass
    return svg(w, h + 2, ''.join(out), label, uid)


# ---------------------------------------------------------------- escaños (500 puntos) + votación con umbral
def camara(grupos, w, label, uid, votacion=None):
    """grupos: [(etiqueta, n, color)]. votacion: dict(a_favor, en_contra, abst, requeridos, titulo)."""
    ancho = w >= 600
    total = sum(g[1] for g in grupos)
    cols = 25 if ancho else 20
    rows = int(math.ceil(total / cols))
    gw = w * (.56 if ancho else 1)
    step = gw / cols
    rad = step * .38
    out = []
    colores = []
    for lab, n, col in grupos:
        colores += [col] * n
    for i, col in enumerate(colores):
        c, f = i // rows, i % rows
        out.append('<circle cx="%s" cy="%s" r="%s" fill="%s"/>' % (r(c * step + step / 2), r(f * step + step / 2), r(rad), col))
    gh = rows * step
    # leyenda
    lx, ly = (gw + w * .05, 8) if ancho else (0, gh + 26)
    y = ly
    for lab, n, col in grupos:
        out.append('<circle cx="%s" cy="%s" r="7" fill="%s"/>' % (r(lx + 7), r(y + 9), col))
        out.append(text(lx + 24, y + 14, num(n), size=24 if ancho else 22, weight=400, family=SERIF))
        out.append(text(lx + 24 + (52 if n >= 100 else 34), y + 14, lab, size=14, weight=600))
        y += 40
    h = max(gh, y) if ancho else y
    if votacion:
        v = votacion
        vy = (y + 18) if ancho else (y + 12)
        vx, vw = lx, (w - lx - 8)
        out.append(text(vx, vy, v['titulo'], size=14, weight=700))
        out.append(text(vx, vy + 19, v['subtitulo'], size=13, weight=500, fill=MUTE))
        by = vy + 34
        total_p = v['a_favor'] + v['en_contra'] + v['abst']
        sx = vw / total_p
        tx = vx + v['requeridos'] * sx
        by += 22
        out.append('<rect x="%s" y="%s" width="%s" height="22" fill="%s"/>' % (r(vx), r(by), r(v['a_favor'] * sx), MINERAL))
        out.append('<rect x="%s" y="%s" width="%s" height="22" fill="%s"/>' % (r(vx + v['a_favor'] * sx), r(by), r((v['en_contra'] + v['abst']) * sx), GRAY))
        out.append('<path d="M%s %sV%s" stroke="%s" stroke-width="2.5"/>' % (r(tx), r(by - 8), r(by + 30), CORAL))
        out.append(text(tx, by - 13, 'Requeridos: %s' % v['requeridos'], size=13, weight=700, anchor='middle'))
        out.append(text(vx, by + 46, '%s a favor' % v['a_favor'], size=13, weight=700, fill=MINERAL))
        out.append(text(vx + vw, by + 46, '%s en contra · %s abst.' % (v['en_contra'], v['abst']), size=12, weight=500, fill=MUTE, anchor='end'))
        h = max(h, by + 56)
    return svg(w, h + 4, ''.join(out), label, uid)


# ---------------------------------------------------------------- línea de tiempo
MESES = ['ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic']


def fecha_corta(iso):
    y, m, d = map(int, iso.split('-'))
    return '%d %s %d' % (d, MESES[m - 1], y)


def calendario(eventos, hoy, w, label, uid):
    """eventos: [(iso, titulo, detalle, destacado)] en orden. Escritorio: eje horizontal proporcional al tiempo;
    móvil: lista vertical. La fecha de corte («hoy») se marca con la única línea coral."""
    from datetime import date
    D = lambda s: date(*map(int, s.split('-')))
    ancho = w >= 600
    out = []
    if ancho:
        t0, t1 = D(eventos[0][0]), D(eventos[-1][0])
        span = (t1 - t0).days
        x = lambda s: 24 + (D(s) - t0).days / span * (w - 48)
        ay = 206
        out.append('<path d="M14 %sH%s" stroke="%s" stroke-width="2"/>' % (ay, w - 14, INK))
        for yr in range(t0.year + 1, t1.year + 1):
            xx = x('%d-01-01' % yr)
            out.append('<path d="M%s %sV%s" stroke="%s"/>' % (r(xx), ay - 6, ay + 6, INK))
            out.append(text(xx + 6, ay - 9, str(yr), size=15, weight=700, fill=MUTE))
        hx = x(hoy)
        out.append('<path d="M%s %sV%s" stroke="%s" stroke-width="2.5"/>' % (r(hx), ay - 10, ay + 10, CORAL))
        out.append(text(hx, ay + 30, 'Consulta de fuentes', size=15, weight=700, fill=INK, anchor='middle'))
        # carriles: arriba (1, 2) y abajo (-1, -2); cada etiqueta va al primer carril donde no se encime
        carriles = {1: [], -1: [], 2: [], -2: []}
        for i, (iso, tit, det, dest) in enumerate(eventos):
            xx = x(iso)
            wl = max(len(tit) * 9.9, len(det) * 8.2, 90)
            anchor = 'start' if xx - wl / 2 < 0 else ('end' if xx + wl / 2 > w else 'middle')
            x0 = xx if anchor == 'start' else (xx - wl if anchor == 'end' else xx - wl / 2)
            orden = [1, -1, 2, -2] if i % 2 == 0 else [-1, 1, -2, 2]
            lane = next(l for l in orden if all(x0 + wl + 16 < a or x0 > b + 16 for a, b in carriles[l]))
            carriles[lane].append((x0, x0 + wl))
            base = ay - 44 - (abs(lane) - 1) * 76 if lane > 0 else ay + 66 + (abs(lane) - 1) * 76
            ly1 = base + 18 if lane > 0 else base - 30
            out.append('<path d="M%s %sV%s" stroke="%s"/>' % (r(xx), ay, r(ly1), INK if dest else GRAY))
            out.append('<circle cx="%s" cy="%s" r="%s" fill="%s" stroke="%s" stroke-width="2"/>' % (r(xx), ay, 7 if dest else 5, MINERAL if dest else PAPER, MINERAL if dest else INK))
            ty = base - 30 if lane > 0 else base - 4
            out.append(text(xx, ty - 16, fecha_corta(iso), size=15, weight=700, fill=MINERAL if dest else MUTE, anchor=anchor))
            out.append(text(xx, ty + 5, tit, size=17, weight=700, anchor=anchor))
            out.append(text(xx, ty + 25, det, size=15, weight=500, fill=MUTE, anchor=anchor))
        h = ay + 178
    else:
        y = 6
        out.append('<path d="M9 10V%s" stroke="%s" stroke-width="2"/>' % (len(eventos) * 84 - 58, INK))
        for iso, tit, det, dest in eventos:
            out.append('<circle cx="9" cy="%s" r="%s" fill="%s" stroke="%s" stroke-width="2"/>' % (y + 8, 7 if dest else 5, MINERAL if dest else PAPER, MINERAL if dest else INK))
            out.append(text(28, y + 13, fecha_corta(iso), size=14, weight=700, fill=MINERAL if dest else MUTE))
            out.append(text(28, y + 35, tit, size=17, weight=700))
            out.append(text(28, y + 56, det, size=14, weight=500, fill=MUTE))
            y += 84
        h = y - 12
    return svg(w, h, ''.join(out), label, uid)


# ---------------------------------------------------------------- envoltura editorial de una figura
IC = {  # iconos de la barra de herramientas (trazo 1.6, 16×16)
    'ampliar': '<path d="M9.5 2.5h4v4M6.5 13.5h-4v-4M13.5 2.5 9 7M2.5 13.5 7 9"/>',
    'datos': '<path d="M2.5 3.5h11v9h-11zM2.5 6.5h11M2.5 9.5h11M6.5 3.5v9"/>',
    'descargar': '<path d="M8 2.5v8M4.5 7 8 10.5 11.5 7M3 13.5h10"/>',
    'enlace': '<path d="M6.8 9.2a2.6 2.6 0 0 0 3.7 0l2.2-2.2a2.6 2.6 0 0 0-3.7-3.7l-.9.9M9.2 6.8a2.6 2.6 0 0 0-3.7 0L3.3 9a2.6 2.6 0 0 0 3.7 3.7l.9-.9"/>',
    'citar': '<path d="M3 9.5c0-3 1.2-4.6 3.2-5.5M3 9.5h3v3.5H3zM9 9.5c0-3 1.2-4.6 3.2-5.5M9 9.5h3v3.5H9z"/>',
}


def icono(k):
    return '<svg class="pub-ic" viewBox="0 0 16 16" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">%s</svg>' % IC[k]


def referencias(fuentes):
    """Referencias abreviadas «Institución (año + letra)» en el orden de la lista de fuentes."""
    grupos = {}
    for f in fuentes:
        grupos.setdefault((f['institucion'], 's. f.' if f['fecha'].startswith('s') else f['fecha'][:4]), []).append(f['id'])
    out = {}
    for (inst, y), ids in grupos.items():
        for i, fid in enumerate(ids):
            out[fid] = '%s (%s%s)' % (inst, y, 'abcdefghijklmnopqrstuvwxyz'[i] if len(ids) > 1 else '')
    return out


# Firma del pie de cada gráfica: «Fuente: … · sinsesgo.com», con el dominio en negritas y enlazado.
# Requisito permanente (dic 2026): cualquier captura o gráfica compartida debe llevar a la página.
DOMINIO = 'sinsesgo.com'
FIRMA = '<a class="pub-dom" href="https://sinsesgo.com"><b>sinsesgo.com</b></a>'


def firma_pie():
    """« · sinsesgo.com» para pies de gráfica escritos a mano (explorador, histogramas)."""
    return ' <span class="pub-sig">· %s</span>' % FIRMA


def figura(fid, n, titulo, subtitulo, svg_ancho, svg_movil, refs, tabla, descargas, nota=None, clase=''):
    """Bloque <figure> completo: título y subtítulo en HTML (indexables), gráfica en dos tamaños, nota,
    referencias abreviadas enlazadas a las fuentes completas y una barra compacta de herramientas:
    ampliar, datos (tabla accesible), descargar, copiar enlace y citar. Sin JavaScript, la tabla de datos
    queda visible y los enlaces de descarga funcionan."""
    th = ''.join('<th scope="col">%s</th>' % esc(c) for c in tabla[0])
    tb = ''.join('<tr>' + ''.join(('<th scope="row">%s</th>' if j == 0 else '<td>%s</td>') % esc(c) for j, c in enumerate(fila)) + '</tr>' for fila in tabla[1:])
    dl = ''.join('<a href="%s" download data-ev="descarga" data-loc="pub-%s">%s</a>' % (esc(u), fid, esc(t)) for t, u in descargas)
    ref = ', '.join('<a href="%s">%s</a>' % (esc(h), esc(t)) for t, h in refs)
    # proporción del dibujo de escritorio: la caja interna (título, gráfica y pie) toma el ancho que el dibujo
    # ocupará con el alto aprobado, para que los tres compartan medida y el conjunto quede centrado en el marco
    vb = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', svg_ancho)
    ar = float(vb.group(1)) / float(vb.group(2)) if vb else 1.6
    return ('<figure class="pub-fig%s" id="%s" aria-labelledby="%s-t" style="--ar:%.3f"><div class="pub-fig-i">'
            '<div class="pub-fig-h"><a class="pub-fig-n" href="#%s">Gráfica %d</a><h3 id="%s-t">%s</h3><p class="pub-fig-s">%s</p></div>'
            '<div class="pub-fig-c"><div class="v-w">%s</div><div class="v-m">%s</div></div>'
            '%s'
            '<figcaption class="pub-fig-bar"><p class="pub-fig-ref">%s: %s <span class="pub-sig">· <a class="pub-dom" href="https://sinsesgo.com"><b>sinsesgo.com</b></a></span></p>'
            '<div class="pub-tools" role="group" aria-label="Herramientas de la gráfica %d">'
            '<button type="button" class="pub-t" data-accion="ampliar" data-fig="%s">%s<span>Ampliar</span></button>'
            '<button type="button" class="pub-t" data-accion="datos" aria-expanded="false" aria-controls="%s-datos">%s<span>Datos</span></button>'
            '<details class="pub-t-dl"><summary class="pub-t">%s<span>Descargar</span></summary><div class="pub-t-menu">%s</div></details>'
            '<button type="button" class="pub-t pub-cp" data-copiar="enlace" data-fig="%s">%s<span>Enlace</span></button>'
            '<button type="button" class="pub-t pub-cp" data-copiar="cita" data-fig="%s" data-cita="%s">%s<span>Citar</span></button>'
            '</div></figcaption>'
            '<div class="pub-data" id="%s-datos"><div class="pub-tw"><table><caption>Datos de la gráfica %d</caption><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div></div>'
            '</div></figure>') % (
        (' ' + clase) if clase else '', fid, fid, ar, fid, n, fid, esc(titulo), subtitulo, svg_ancho, svg_movil,
        (('<div class="pub-fig-note">%s</div>' if nota.lstrip().startswith('<') else '<p class="pub-fig-note">%s</p>') % nota) if nota else '',
        'Fuentes' if len(refs) > 1 else 'Fuente', ref, n,
        fid, icono('ampliar'), fid, icono('datos'), icono('descargar'), dl,
        fid, icono('enlace'), fid, esc('Gráfica %d. %s' % (n, titulo)), icono('citar'),
        fid, n, th, tb)


def hallazgos(items):
    """Resumen inicial: [(cifra, texto, ancla, etiqueta_enlace)]."""
    li = ''.join('<li><b class="pub-hall-n">%s</b><span>%s <a href="#%s">%s</a></span></li>' % (esc(c), t, a, esc(e)) for c, t, a, e in items)
    return '<section class="pub-hall" aria-labelledby="hall-t"><h2 id="hall-t">En resumen</h2><ol>%s</ol></section>' % li


# =====================================================================================
# Segunda versión visual (dic 2026): composiciones con cifra protagonista y anotación directa.
# Modos: «ancho» (escritorio y figuras de ancho completo), «movil» y «social» (pieza 1080×1350).
# Fondos: claro (marfil, blanco, azul claro) u oscuro (tinta). El coral solo enfatiza.
# =====================================================================================
MARFIL = '#F3F0E9'
INK_2, INK_3 = '#2A3744', '#3A4651'
ANCHOS = {'ancho': 1040, 'movil': 380, 'social': 600}


def tema(oscuro=False):
    if oscuro:
        return {'txt': MARFIL, 'mute': '#A9B4BE', 'line': '#3A4651', 'fondo': INK}
    return {'txt': INK, 'mute': MUTE, 'line': '#C9C4B8', 'fondo': MARFIL}


def serif(x, y, s, size, fill=INK, anchor='start', italic=False):
    extra = ' letter-spacing="-0.02em"' + (' font-style="italic"' if italic else '')
    return text(x, y, s, size=size, weight=400, fill=fill, anchor=anchor, family=SERIF, extra=extra)


def wrap_lines(x, y, lines, size, lh, **kw):
    return ''.join(text(x, y + i * lh, l, size=size, **kw) for i, l in enumerate(lines))


# ---------------------------------------------------------------- círculos proporcionales (área ∝ valor)
def circulos(partes, modo, label, uid):
    """partes: [dict(clave, etiqueta, corta, valor, color, txt)] con la mayor primero.
    El área de cada círculo es proporcional a su valor: r = R·√(v / v_max)."""
    tot = sum(p['valor'] for p in partes)
    vmax = partes[0]['valor']
    pct = lambda v: '%.1f %%' % (v * 100 / tot) if v * 100 / tot >= .1 else 'menos del 0.1 %'
    L = {
        'ancho': dict(w=1040, h=600, R=280, c0=(300, 300), pos=[(712, 118), (915, 160), (716, 376), (898, 380), (968, 548)], big=128, f=18),
        'social': dict(w=600, h=572, R=205, c0=(208, 262), pos=[(505, 76), (505, 228), (505, 364), (505, 462), (36, 540)], big=96, f=14),
        'movil': dict(w=380, h=0, R=158, c0=(190, 160), pos=None, big=74, f=14),
    }[modo]
    R, (cx, cy) = L['R'], L['c0']
    out = []
    p0 = partes[0]
    out.append('<circle cx="%s" cy="%s" r="%s" fill="%s"/>' % (cx, cy, R, p0['color']))
    out.append(serif(cx, cy + L['big'] * .05, '%.1f%%' % (p0['valor'] * 100 / tot), L['big'], fill='#FFFFFF', anchor='middle'))
    out.append(text(cx, cy + L['big'] * .2 + L['f'] * 2.3, 'de los cargos locales', size=L['f'] + 3, weight=600, fill='#FFFFFF', anchor='middle'))
    out.append(text(cx, cy + L['big'] * .2 + L['f'] * 4.0, 'son %s' % p0['etiqueta'].lower(), size=L['f'] + 6, weight=800, fill='#FFFFFF', anchor='middle'))
    out.append(text(cx, cy + L['big'] * .2 + L['f'] * 5.6, num(p0['valor']) + ' cargos', size=L['f'] + 1, weight=500, fill='#FFFFFF', anchor='middle', extra=' opacity=".85"'))
    rs = [R * math.sqrt(p['valor'] / vmax) for p in partes]
    if modo == 'movil':
        # dos columnas: cada círculo con su cifra y etiqueta debajo (área proporcional, misma escala)
        y = cy + R + 26
        resto = list(zip(partes[1:], rs[1:]))
        for i in range(0, len(resto), 2):
            fila = resto[i:i + 2]
            rmax = max(max(r_, 4) for _, r_ in fila)
            for k, (p, r_) in enumerate(fila):
                xc = 98 + k * 186 if len(fila) == 2 else 190
                r_c = max(r_, 4)
                yc = y + rmax
                out.append('<circle cx="%s" cy="%s" r="%s" fill="%s"/>' % (r(xc), r(yc), r(r_c), p['color']))
                gub = p['clave'] == 'gubernaturas'
                out.append(text(xc, y + 2 * rmax + 26, num(p['valor']) + (' gubernaturas' if gub else ''), size=19, weight=800, fill=INK, anchor='middle'))
                out.append(text(xc, y + 2 * rmax + 45, (p['corta'].replace('|', ' ') + ' · ' + pct(p['valor'])) if not gub else 'Menos del 0.1 % de los cargos', size=13, weight=600, fill=MUTE, anchor='middle'))
            y += 2 * rmax + 66
        h = y
    else:
        for p, r_, (x, y) in zip(partes[1:], rs[1:], L['pos']):
            gub = p['clave'] == 'gubernaturas'
            out.append('<circle cx="%s" cy="%s" r="%s" fill="%s"/>' % (x, y, r(r_), p['color']))
            f = L['f']
            if gub:
                # cifra minúscula: anotación con línea directa
                if modo == 'ancho':
                    out.append('<path d="M%s %sH%s" stroke="%s" stroke-width="1.5"/>' % (r(x - r_ - 6), y, r(x - 96), INK))
                    out.append(text(x - 104, y - 6, '%d gubernaturas' % p['valor'], size=f + 5, weight=800, anchor='end'))
                    out.append(text(x - 104, y + 16, 'Menos del 0.1 % de los cargos', size=f, weight=500, fill=MUTE, anchor='end'))
                else:
                    out.append('<path d="M%s %sH%s" stroke="%s" stroke-width="1.5"/>' % (r(x + r_ + 6), y, r(x + 50), INK))
                    out.append(text(x + 58, y - 4, '%d gubernaturas' % p['valor'], size=f + 5, weight=800))
                    out.append(text(x + 58, y + 17, 'Menos del 0.1 % de los cargos', size=f, weight=500, fill=MUTE))
            elif r_ >= 50:
                lines = p['corta'].split('|')
                out.append(text(x, y - 4 - (len(lines) - 1) * 8, num(p['valor']), size=f + 9, weight=800, fill=p['txt'], anchor='middle'))
                lines = lines + [pct(p['valor'])]
                for i, l in enumerate(lines):
                    out.append(text(x, y + 18 + i * (f + 2) - (len(lines) - 2) * 8, l, size=f - 1, weight=600 if i < len(lines) - 1 else 500, fill=p['txt'], anchor='middle', extra='' if i < len(lines) - 1 else ' opacity=".75"'))
            else:
                out.append(text(x, y + 6, num(p['valor']), size=f + 3, weight=800, fill=p['txt'], anchor='middle'))
                out.append(text(x, y + r_ + 20, p['corta'].replace('|', ' ') + ' · ' + pct(p['valor']), size=f - 1, weight=600, fill=MUTE, anchor='middle'))
        h = L['h']
    return svg(L['w'], h, ''.join(out), label, uid)


# ---------------------------------------------------------------- cartograma con hallazgo
def cartograma2(geo, categoria, estilos, nombres, modo, label, uid, hallazgo=None, oscuro=False, variante=None):
    """Cartograma hexagonal con anotación protagonista en el hueco del golfo (arriba a la derecha)
    y leyenda con conteos abajo a la izquierda (océano Pacífico). hallazgo: (cifra, [líneas]).
    variante: 'encabezado' (se ve a escala reducida: claves cortas y textos mayores para conservar ≥12 px),
    'miniatura' (sin rótulos; se usa en el encabezado móvil, donde la gráfica 1 da el detalle)
    o 'aprobada' (rótulos con la escala original; biblioteca e inicio no cambian)."""
    T = tema(oscuro)
    S3 = math.sqrt(3)
    W = ANCHOS[modo]
    pts = []
    for e in geo['entidades']:
        c, f = e['hex']
        pts.append((e, S3 * (c + (0.5 if f % 2 else 0)) + S3 / 2, 1 + f * 1.5))
    gw = max(p[1] for p in pts) + S3 / 2
    gh = max(p[2] for p in pts) + 1
    k = W / gw
    top = 0
    out = []
    if modo == 'movil' and hallazgo:
        # en móvil la cifra va arriba del mapa
        out.append(serif(70, 64, hallazgo[0], 76, fill=MINERAL if not oscuro else BLUE, anchor='end'))
        out += [text(84, 30 + i * 19, l, size=14, weight=700 if i == 0 else 500, fill=T['txt'] if i == 0 else T['mute']) for i, l in enumerate(hallazgo[1])]
        top = 92
    cuenta = {}
    for e, x, y in pts:
        cat = categoria[e['code']]
        cuenta[cat] = cuenta.get(cat, 0) + 1
        fill, tc = estilos[cat]
        rr = 0.95 * k
        poly = ' '.join('%s,%s' % (r(x * k + rr * math.cos(math.radians(60 * i - 90))), r(top + y * k + rr * math.sin(math.radians(60 * i - 90)))) for i in range(6))
        stroke = ' stroke="%s" stroke-width="%s"' % (T['txt'], r(max(1.2, k * .05))) if fill in ('none', T['fondo']) else ''
        out.append('<g><title>%s</title><polygon points="%s" fill="%s"%s/>' % (esc(e['name']), poly, fill, stroke))
        if variante == 'miniatura':
            out.append('</g>')
            continue
        lab = e['abbr'] if modo == 'ancho' and variante != 'encabezado' else e['code']
        if variante == 'encabezado':
            fsz, dy, peso, ls = k * .47, k * .47 * .36, 800, ''
        elif modo == 'movil' and variante != 'aprobada':
            # rótulos del cartograma móvil: los más grandes que caben en el hexágono
            fsz, dy, peso, ls = k * .44, k * .44 * .36, 800, ' letter-spacing="-.02em"'
        else:
            fsz, dy, peso, ls = k * (.32 if modo == 'ancho' else .40), k * .13, 700, ''
        out.append(text(x * k, top + y * k + dy, lab, size=fsz, weight=peso, fill=tc, anchor='middle', extra=ls) + '</g>')
    h = top + gh * k
    if hallazgo and modo == 'ancho':
        # hueco superior derecho: columnas 5–8 de las filas 0–1
        # bloque propio en el hueco del golfo (arriba a la derecha), a ~1.4 hexágonos de Nuevo León y Tamaulipas:
        # cifra arriba y texto debajo, alineados a un mismo margen izquierdo
        ax = S3 * 6.45 * k
        fs = 128
        out.append(serif(ax - 4, fs * .76, hallazgo[0], fs, fill=MINERAL if not oscuro else BLUE))
        out.append('<path d="M%s %sH%s" stroke="%s" stroke-width="1.5"/>' % (r(ax), r(fs * .76 + 18), r(min(W - 4, ax + 300)), T['txt']))
        big = variante == 'encabezado'
        for i, l in enumerate(hallazgo[1]):
            out.append(text(ax, fs * .76 + (56 if big else 48) + i * (36 if big else 27), l, size=(34 if i == 0 else 27) if big else (24 if i == 0 else 19), weight=800 if i == 0 else 500, fill=T['txt'] if i == 0 else T['mute']))
    if nombres:
        # leyenda con conteos
        orden = [c for c in nombres if c in cuenta]
        if modo in ('movil', 'social'):
            ly = h + 20
            for i, c in enumerate(orden):
                fill, _ = estilos[c]
                st = ' stroke="%s" stroke-width="1.5"' % T['txt'] if fill in ('none', T['fondo']) else ''
                out.append('<rect x="0" y="%s" width="14" height="14" rx="2" fill="%s"%s/>' % (r(ly + i * 24), fill, st))
                out.append(text(22, ly + i * 24 + 12, '%s  %d' % (nombres[c], cuenta[c]), size=13, weight=600, fill=T['txt']))
            h = ly + len(orden) * 24
        else:
            fs = 18 if modo == 'ancho' else 13
            ly = top + 8.75 * k
            for i, c in enumerate(orden):
                fill, _ = estilos[c]
                st = ' stroke="%s" stroke-width="1.5"' % T['txt'] if fill in ('none', T['fondo']) else ''
                yy = ly + i * (fs + 11)
                out.append('<rect x="0" y="%s" width="%s" height="%s" rx="2" fill="%s"%s/>' % (r(yy - fs + 2), fs, fs, fill, st))
                out.append(text(fs + 9, yy, nombres[c], size=fs, weight=600, fill=T['txt']))
                out.append(text(fs + 9 + len(nombres[c]) * fs * .55 + 8, yy, str(cuenta[c]), size=fs, weight=800, fill=T['txt']))
    return svg(W, h + 4, ''.join(out), label, uid)


# ---------------------------------------------------------------- unidades: un cuadro = un distrito
def unidades(grupos, resto, modo, label, uid, fondo_resto='#FFFFFF', anotacion=None, comparacion=None):
    """grupos: [(etiqueta, n)] destacados en mineral; resto: (etiqueta, n) en el color de fondo_resto.
    Cada cuadro es una unidad (fidelidad exacta). comparacion: dict(n, lineas, nota) marca con contorno de tinta
    los últimos n cuadros del resto (el resto va ordenado de mayor a menor, así que son las entidades más
    pequeñas) y los anota, para compararlos con la primera fila destacada."""
    W = ANCHOS[modo]
    out = []
    marca = comparacion['n'] if comparacion else 0
    if modo == 'ancho':
        labw, per, gap = 210, 40, 3
        cell = (W - labw - gap * (per - 1)) / per
        y = 0
        if anotacion:
            out.append(serif(194, 100, anotacion[0], 132, fill=MINERAL, anchor='end'))
            out += [text(210, 46 + i * 27, l, size=22 if i == 0 else 19, weight=800 if i == 0 else 500, fill=INK if i == 0 else MUTE) for i, l in enumerate(anotacion[1])]
            y = 140
        for i, (lab, n) in enumerate(grupos + [resto]):
            dest = i < len(grupos)
            rows = int(math.ceil(n / per))
            if i == len(grupos):
                y += 16
            out.append(text(labw - 16, y + 17, lab, size=18, weight=800 if dest else 600, anchor='end', fill=INK))
            out.append(text(labw - 16, y + 38, num(n) + ' distritos', size=16, weight=700 if dest else 500, anchor='end', fill=MINERAL if dest else MUTE))
            for j in range(n):
                cx, cy = labw + (j % per) * (cell + gap), y + (j // per) * (cell + gap)
                st = ' stroke="%s" stroke-width="1.6"' % INK if (not dest and j >= n - marca) else ''
                out.append('<rect x="%s" y="%s" width="%s" height="%s" rx="1.5" fill="%s"%s/>' % (r(cx + (.8 if st else 0)), r(cy + (.8 if st else 0)), r(cell - (1.6 if st else 0)), r(cell - (1.6 if st else 0)), MINERAL if dest else fondo_resto, st))
            y += max(rows * (cell + gap), 46) + 8
        if comparacion:
            # llave bajo los cuadros marcados y texto de comparación
            last = resto[1]
            j0 = last - marca
            x0 = labw + (j0 % per) * (cell + gap); x1 = labw + ((last - 1) % per) * (cell + gap) + cell
            out.append('<path d="M%s %sv6H%sv-6" fill="none" stroke="%s" stroke-width="1.6"/>' % (r(x0), r(y - 4), r(x1), INK))
            for k, l in enumerate(comparacion['lineas']):
                out.append(text(x1, y + 22 + k * 22, l, size=18 if k == 0 else 16, weight=800 if k == 0 else 500, fill=INK if k == 0 else MUTE, anchor='end'))
            y += 22 + len(comparacion['lineas']) * 22
            for l in (comparacion['nota'] if isinstance(comparacion['nota'], list) else [comparacion['nota']]):
                out.append(text(0, y + 14, l, size=16, weight=500, fill=MUTE))
                y += 22
            y += 2
        h = y
    else:
        per = 20 if modo == 'movil' else 30
        gap = 3
        cell = (W - gap * (per - 1)) / per
        y = 0
        if anotacion and modo == 'movil':
            out.append(serif(136, 70, anotacion[0], 84, fill=MINERAL, anchor='end'))
            out += [text(150, 32 + i * 19, l, size=14, weight=800 if i == 0 else 500, fill=INK if i == 0 else MUTE) for i, l in enumerate(anotacion[1])]
            y = 96
        for i, (lab, n) in enumerate(grupos + [resto]):
            dest = i < len(grupos)
            fs = 14 if modo == 'movil' else 15
            out.append(text(0, y + fs, lab, size=fs, weight=800 if dest else 600, fill=INK))
            out.append(text(W, y + fs, num(n), size=fs, weight=800 if dest else 600, fill=MINERAL if dest else MUTE, anchor='end'))
            y += fs + 8
            rows = int(math.ceil(n / per))
            for j in range(n):
                cx, cy = (j % per) * (cell + gap), y + (j // per) * (cell + gap)
                st = ' stroke="%s" stroke-width="1.4"' % INK if (not dest and j >= n - marca) else ''
                out.append('<rect x="%s" y="%s" width="%s" height="%s" rx="1.5" fill="%s"%s/>' % (r(cx), r(cy), r(cell), r(cell), MINERAL if dest else fondo_resto, st))
            y += rows * (cell + gap) + 12
        if comparacion and modo == 'movil':
            lm = comparacion.get('lineas_m', comparacion['lineas'])
            for k, l in enumerate(lm):
                fuerte = k < len(lm) - 1
                out.append(text(0, y + 8 + k * 20, l, size=15 if fuerte else 14, weight=800 if fuerte else 500, fill=INK if fuerte else MUTE))
            y += 8 + len(lm) * 20
            for k, l in enumerate(comparacion['nota_corta'] if isinstance(comparacion['nota_corta'], list) else [comparacion['nota_corta']]):
                out.append(text(0, y + 8 + k * 18, l, size=13.5, weight=500, fill=MUTE))
                y += 18
        h = y
    return svg(W, h, ''.join(out), label, uid)


# ---------------------------------------------------------------- hemiciclo de escaños
def hemiciclo(grupos, modo, label, uid, centro=None):
    """grupos: [(etiqueta, n, color)] de izquierda a derecha. Disposición clásica de hemiciclo:
    filas concéntricas con escaños proporcionales al radio; los escaños se ordenan por ángulo."""
    total = sum(g[1] for g in grupos)
    W = {'ancho': 760, 'movil': 380, 'social': 600}[modo]
    filas = {'ancho': 14, 'movil': 12, 'social': 13}[modo]
    R = W / 2 * .975
    r0 = R * .38
    radios = [r0 + (R - r0) * i / (filas - 1) for i in range(filas)]
    suma = sum(radios)
    exact = [total * ri / suma for ri in radios]
    n = [int(math.floor(e)) for e in exact]
    for i in sorted(range(filas), key=lambda i: -(exact[i] - n[i]))[:total - sum(n)]:
        n[i] += 1
    sp = (R - r0) / (filas - 1)
    seats = []
    for ri, ni in zip(radios, n):
        for j in range(ni):
            a = math.pi * (1 - j / (ni - 1)) if ni > 1 else math.pi / 2
            seats.append((a, ri))
    seats.sort(key=lambda s: (-s[0], s[1]))
    cols = []
    for lab, k, col in grupos:
        cols += [col] * k
    rad = min(sp * .42, math.pi * radios[0] / max(n[0] - 1, 1) * .42)
    cx, cy = W / 2, R + rad + 2
    out = ['<circle cx="%s" cy="%s" r="%s" fill="%s"/>' % (r(cx + ri * math.cos(a)), r(cy - ri * math.sin(a)), r(rad), c) for (a, ri), c in zip(seats, cols)]
    if centro:
        fs = {'ancho': 110, 'movil': 50, 'social': 92}[modo]
        out.append(serif(cx, cy - 6, centro[0], fs, anchor='middle'))
        out.append(text(cx, cy + fs * .22 + (4 if modo == 'movil' else 0), centro[1], size=fs * .15 + 4 if modo != 'movil' else 15, weight=700, anchor='middle', fill=MUTE))
    h = cy + 10
    # etiquetas directas bajo cada extremo
    fs = 15 if modo != 'movil' else 14
    y = h + 26
    for i, (lab, k, col) in enumerate(grupos):
        x = 0 if i == 0 else W
        anc = 'start' if i == 0 else 'end'
        out.append(serif(x, y + 22, num(k), 44 if modo != 'movil' else 34, fill=col, anchor=anc))
        lines = lab.split('|')
        for j, l in enumerate(lines):
            out.append(text(x, y + 46 + j * (fs + 4), l, size=fs, weight=700 if j == 0 else 500, fill=INK if j == 0 else MUTE, anchor=anc))
    h = y + 46 + 2 * (fs + 4)
    return svg(W, h, ''.join(out), label, uid)


# ---------------------------------------------------------------- votación con umbral (sobre tinta)
def votacion(v, modo, label, uid, oscuro=True):
    T = tema(oscuro)
    W = ANCHOS[modo] if modo != 'social' else 440
    favor, contra, abst, req, pres = v['a_favor'], v['en_contra'], v['abst'], v['requeridos'], v['presentes']
    falta = req - favor
    out = []
    sx = W / pres
    bh = {'ancho': 54, 'movil': 40, 'social': 56}[modo]
    y0 = {'ancho': 58, 'movil': 56, 'social': 62}[modo]
    cf = BLUE if oscuro else MINERAL
    out.append('<rect x="0" y="%s" width="%s" height="%s" fill="%s"/>' % (y0, r(favor * sx), bh, cf))
    out.append('<rect x="%s" y="%s" width="%s" height="%s" fill="%s"/>' % (r(favor * sx + 2), y0, r((contra + abst) * sx - 2), bh, INK_3 if oscuro else GRAY))
    # tramo faltante: rayado, entre los votos a favor y el umbral
    out.append('<defs><pattern id="%s-h" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="7" height="7" fill="none"/><path d="M0 0V7" stroke="%s" stroke-width="2.2"/></pattern></defs>' % (uid, CORAL))
    out.append('<rect x="%s" y="%s" width="%s" height="%s" fill="url(#%s-h)" opacity=".9"/>' % (r(favor * sx + 2), y0, r(falta * sx - 2), bh, uid))
    tx = req * sx
    out.append('<path d="M%s %sV%s" stroke="%s" stroke-width="3"/>' % (r(tx), y0 - 16, y0 + bh + 16, CORAL))
    fs = {'ancho': 17, 'movil': 14, 'social': 15}[modo]
    out.append(text(tx, y0 - 24, 'Mayoría calificada: %d' % req, size=fs, weight=800, fill=T['txt'], anchor='middle' if modo != 'movil' else 'end'))
    out.append(text(favor * sx + falta * sx / 2, y0 + bh + 34, '%d votos' % falta, size=fs + 1, weight=800, fill=CORAL, anchor='middle'))
    yb = y0 + bh + 64
    cols = [(num(favor), 'a favor', cf), (num(contra), 'en contra', T['txt']), (str(abst), 'abstención', T['mute'])]
    cw = W / 3
    for i, (n_, l, c) in enumerate(cols):
        x = i * cw
        out.append(serif(x, yb + 44, n_, {'ancho': 60, 'movil': 42, 'social': 50}[modo], fill=c))
        out.append(text(x, yb + 68, l, size=fs, weight=600, fill=T['mute']))
    out.append(text(0, y0 + bh + 34, '%d presentes' % pres, size=fs, weight=500, fill=T['mute']) if modo == 'ancho' else '')
    return svg(W, yb + 78, ''.join(out), label, uid)
