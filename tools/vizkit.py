"""vizkit · biblioteca de componentes gráficos editoriales de «México, en datos».

Generaliza los componentes aprobados en las investigaciones 001–003 (rankings con referencia, barra al 100 % con
marcador, retícula de puntos, tarjetas «top 3», nota oscura de hallazgo, escala anotada) y añade los que faltaban
(brecha entre dos grupos, escalera de grupos ordenados, franja de 32 entidades). Criterios: docs/identidad-visual.md.

Principios que el código hace cumplir:
- El dato es protagonista: etiquetas directas sobre los datos, sin leyendas cuando se puede evitar.
- Un acento por investigación (`tema()`), coral solo para el hallazgo principal y una vez por gráfica.
- HTML + CSS (clases `vk-`) para que todo sea responsivo; SVG solo donde la geometría lo exige, en dos tamaños.
- Rigor visible: unidades en cada valor, referencia nacional rotulada, grupos estadísticamente indistinguibles
  marcados, intervalos de confianza opcionales.
"""
from __future__ import annotations

from html import escape

# Paleta institucional (docs/publicaciones.md) + familias de acento aprobadas en producción (003)
TINTA, MARFIL, MINERAL, AZUL_CLARO, CORAL = '#17212B', '#F3F0E9', '#3458A4', '#C4D7E4', '#F26D6D'
CORAL_TEXTO = '#B83A3A'                 # coral con contraste AA sobre marfil (texto)
NEUTRO, PISTA, GRIS = '#DDD8CC', '#E7E2D7', '#7A8A99'
ACENTOS = {   # nombre: (relleno, texto AA sobre marfil, claro)
    'mineral': ('#3458A4', '#3458A4', '#C4D7E4'),
    'turquesa': ('#14867F', '#0F6B65', '#BFE0DC'),
    'violeta': ('#7864B0', '#5E4B94', '#D9D1EC'),
    'terracota': ('#C4553D', '#9E3A2E', '#F3CFC4'),
    'mostaza': ('#C9962B', '#8A6413', '#F1E0B5'),
    'petroleo': ('#397C85', '#2B6068', '#C7DEE1'),
}
# Acentos que pueden convivir con el coral del hallazgo en una misma gráfica. Validados con el validador de paletas
# (dataviz, superficie marfil): mineral y violeta pasan la separación para daltonismo; petróleo queda en la banda 6–8,
# legal porque el hallazgo siempre lleva rótulo directo. Turquesa, terracota y mostaza se confunden con el coral
# (protanopia/deuteranopia): solo en gráficas sin coral.
ACENTOS_CON_CORAL = {'mineral', 'violeta', 'petroleo'}


def _check_coral(acento, hay_hallazgo):
    if hay_hallazgo and acento not in ACENTOS_CON_CORAL:
        raise ValueError(f'El acento «{acento}» no se distingue del coral con daltonismo; usa {sorted(ACENTOS_CON_CORAL)} o quita el hallazgo')


PALETA_PERMITIDA = {TINTA, MARFIL, MINERAL, AZUL_CLARO, CORAL, CORAL_TEXTO, NEUTRO, PISTA, GRIS, '#FFFFFF', '#3A4651', '#55606B',
                    '#E4EDF1', '#93ADC5', '#5578AA', '#A9B4BE', '#3A4651'} | {c for v in ACENTOS.values() for c in v}


def esc(s):
    return escape(str(s), quote=True)


def fmt(v, dec=1, unidad=''):
    if v is None:
        return '—'
    s = f'{v:,.{dec}f}'
    return s + unidad


def tema(acento='mineral'):
    """Atributo style con las variables de color de la investigación. Úsese en el contenedor del componente."""
    f, t, c = ACENTOS[acento]
    return f'--vk-acc:{f};--vk-acc-t:{t};--vk-acc-l:{c}'


def _wrap(clase, cuerpo, acento, aria=None):
    acento, _, extra = acento.partition('|')
    a = f' role="img" aria-label="{esc(aria)}"' if aria else ''
    return f'<div class="pub-html vk {clase}" style="{tema(acento)}{extra}"{a}>{cuerpo}</div>'


# ---------------------------------------------------------------- 1. Ranking anotado (comparar entidades o categorías)
def ranking(filas, unidad=' %', dec=1, referencia=None, grupo=None, destacar=(), hallazgo=None, anotaciones=None,
            vmax=None, acento='mineral', aria='', mostrar_ic=False, compacto=False, columnas=1, ancho_etiqueta=None):
    """filas: [{'clave', 'etiqueta', 'sub'?, 'valor', 'ic'?: (inf, sup)}] ya ordenadas.
    referencia: (valor, 'Nacional 37.3 %') → línea vertical rotulada. grupo: (claves, 'texto') → filas indistinguibles
    marcadas con una llave. destacar: claves en acento. hallazgo: clave única en coral (el dato del titular).
    anotaciones: {clave: 'texto breve junto al dato'}."""
    anotaciones = anotaciones or {}
    _check_coral(acento, hallazgo is not None)
    vmax = vmax or max(max(f['valor'] for f in filas), (referencia[0] if referencia else 0)) * 1.04
    if columnas == 2:   # dos columnas en escritorio, una en móvil; misma escala en ambas
        mitad = (len(filas) + 1) // 2
        kw = dict(unidad=unidad, dec=dec, referencia=referencia, grupo=grupo, destacar=destacar, hallazgo=hallazgo, anotaciones=anotaciones,
                  vmax=vmax, acento=acento, mostrar_ic=mostrar_ic, compacto=compacto, ancho_etiqueta=ancho_etiqueta)
        partes = [ranking(filas[:mitad], **kw).replace('class="pub-html vk ', 'class="vk ', 1),
                  ranking(filas[mitad:], **kw).replace('class="pub-html vk ', 'class="vk ', 1)]
        return _wrap('vk-rk-cols', ''.join(partes), acento, aria)
    pos = lambda v: max(0, min(100, v / vmax * 100))
    gset = set(grupo[0]) if grupo else set()
    rows = []
    if referencia:
        rows.append(f'<div class="vk-rk-r vk-rk-ax" aria-hidden="true"><span></span><div class="vk-rk-b"><s style="left:{pos(referencia[0]):.2f}%">'
                    f'{esc(referencia[1])}</s></div><span></span></div>')
    abierto = False
    for f in filas:
        k = f['clave']
        if grupo and k in gset and not abierto:
            rows.append(f'<div class="vk-rk-grp" role="note"><span>{esc(grupo[1])}</span></div>')
            abierto = True
        cls = ' is-hallazgo' if k == hallazgo else ' is-hi' if k in destacar else ''
        cls += ' is-grp' if k in gset else ''
        ic = ''
        if mostrar_ic and f.get('ic'):
            ic = f'<em style="left:{pos(f["ic"][0]):.2f}%;width:{pos(f["ic"][1]) - pos(f["ic"][0]):.2f}%" title="IC 95 %"></em>'
        ref = f'<s style="left:{pos(referencia[0]):.2f}%"></s>' if referencia else ''
        an = f'<small class="vk-rk-an">{esc(anotaciones[k])}</small>' if k in anotaciones else ''
        sub = f'<small>{esc(f["sub"])}</small>' if f.get('sub') else ''
        rows.append(f'<div class="vk-rk-r{cls}"><div class="vk-rk-l"><b>{esc(f["etiqueta"])}</b>{sub}</div>'
                    f'<div class="vk-rk-b"><i style="width:{pos(f["valor"]):.2f}%"></i>{ic}{ref}</div>'
                    f'<span class="vk-rk-v">{fmt(f["valor"], dec, unidad)}</span>{an}</div>')
    estilo = f';--vk-l:{ancho_etiqueta}px' if ancho_etiqueta else ''
    return _wrap('vk-rk' + (' is-compacto' if compacto else ''), ''.join(rows), acento + '|' + estilo if estilo else acento, aria)


# ---------------------------------------------------------------- 2. Brecha entre dos grupos (dumbbell)
def brecha(filas, nombre_a, nombre_b, unidad=' %', dec=1, vmin=0, vmax=100, acento='mineral', aria='', hallazgo=None):
    """filas: [{'clave','etiqueta','a','b'}]. Dibuja dos puntos unidos y rotula la diferencia en puntos."""
    _check_coral(acento, hallazgo is not None)
    pos = lambda v: (v - vmin) / (vmax - vmin) * 100
    ley = (f'<p class="vk-br-ley"><span class="is-a"><i></i>{esc(nombre_a)}</span><span class="is-b"><i></i>{esc(nombre_b)}</span></p>')
    rows = []
    for f in filas:
        lo, hi = sorted((f['a'], f['b']))
        d = f['a'] - f['b']
        cls = ' is-hallazgo' if f['clave'] == hallazgo else ''
        rows.append(f'<div class="vk-br-r{cls}"><b class="vk-br-l">{esc(f["etiqueta"])}</b><div class="vk-br-t">'
                    f'<span class="vk-br-seg" style="left:{pos(lo):.2f}%;width:{pos(hi) - pos(lo):.2f}%"></span>'
                    f'<i class="is-b" style="left:{pos(f["b"]):.2f}%" title="{esc(nombre_b)}: {fmt(f["b"], dec, unidad)}"></i>'
                    f'<i class="is-a" style="left:{pos(f["a"]):.2f}%" title="{esc(nombre_a)}: {fmt(f["a"], dec, unidad)}"></i>'
                    f'<em style="left:{pos(f["b"]):.2f}%">{fmt(f["b"], dec, unidad)}</em><em class="is-a" style="left:{pos(f["a"]):.2f}%">{fmt(f["a"], dec, unidad)}</em>'
                    f'</div><span class="vk-br-d">{"+" if d >= 0 else "−"}{fmt(abs(d), dec)} pts</span></div>')
    return _wrap('vk-br', ley + ''.join(rows), acento, aria)


# ---------------------------------------------------------------- 3. Escalera (grupos ordenados: estrato, edad, decil)
def escalera(items, unidad=' %', dec=1, factor=None, hallazgo=-1, destacar=(), acento='mineral', aria='', vmax=None):
    """items: [(etiqueta, valor, nota?)] en su orden natural. hallazgo: índice en coral (por omisión, el último).
    destacar: índices en el color de acento. factor: (cifra, texto) del salto entre extremos, p. ej. ('2.9×', 'más en el alto que en el bajo')."""
    vmax = vmax or max(v for _, v, *_ in items) * 1.06
    _check_coral(acento, hallazgo is not None)
    hallazgo = hallazgo % len(items) if hallazgo is not None else None
    cols = []
    for i, it in enumerate(items):
        et, v = it[0], it[1]
        nota = it[2] if len(it) > 2 else ''
        cls = ' is-hallazgo' if i == hallazgo else ' is-hi' if i in destacar else ''
        cols.append(f'<li class="vk-es-c{cls}"><div class="vk-es-p"><b>{fmt(v, dec)}<span class="u">{esc(unidad)}</span></b><i style="--h:{v / vmax * 100:.2f}%"></i></div>'
                    f'<span>{esc(et)}</span>{f"<small>{esc(nota)}</small>" if nota else ""}</li>')
    fac = f'<p class="vk-es-f"><b>{esc(factor[0])}</b>{esc(factor[1])}</p>' if factor else ''
    return _wrap('vk-es' + (' is-denso' if len(items) > 5 else ''), f'<ol class="vk-es-l" style="--n:{len(items)}">{"".join(cols)}</ol>{fac}', acento, aria)


# ---------------------------------------------------------------- 4. Contraste de dos cifras (el «47.7 % vs 52.3 %» de la 003)
def contraste(a, b, acento='mineral', aria=''):
    """a, b: (cifra, etiqueta, proporcion 0–1 o None). La segunda es el hallazgo (coral)."""
    barra = ''
    if a[2] is not None and b[2] is not None:
        barra = f'<div class="vk-ct-bar"><i style="flex-basis:{a[2] * 100:.2f}%"></i><i class="is-h" style="flex-basis:{b[2] * 100:.2f}%"></i></div>'
    return _wrap('vk-ct', f'<div class="vk-ct-g"><p><b>{esc(a[0])}</b><span>{esc(a[1])}</span></p>'
                          f'<p class="is-h"><b>{esc(b[0])}</b><span>{esc(b[1])}</span></p></div>{barra}', acento, aria)


# ---------------------------------------------------------------- 5. Podio (las tres principales, con cifra grande)
def podio(items, unidad='', acento='mineral', aria=''):
    """items: [{'titulo','sub'?, 'valor_txt', 'unidad_txt', 'proporcion' 0–1, 'nota'?}] (máx. 3)."""
    li = ''.join(f'<li><span class="vk-po-n">{i + 1}</span><b class="vk-po-t">{esc(x["titulo"])}</b>'
                 f'{f"<small>{esc(x[chr(115) + chr(117) + chr(98)])}</small>" if x.get("sub") else ""}'
                 f'<p class="vk-po-v">{esc(x["valor_txt"])}</p><p class="vk-po-u">{esc(x["unidad_txt"])}</p>'
                 f'<div class="vk-po-bar"><i style="width:{x["proporcion"] * 100:.1f}%"></i></div>'
                 f'{f"<p class=vk-po-nota>{esc(x[chr(110) + chr(111) + chr(116) + chr(97)])}</p>" if x.get("nota") else ""}</li>'
                 for i, x in enumerate(items[:3]))
    return _wrap('vk-po', f'<ol>{li}</ol>', acento, aria)


# ---------------------------------------------------------------- 6. Nota de hallazgo (banda tinta con la cifra en coral)
def hallazgo(cifra, texto_html, proporcion=None, acento='mineral'):
    barra = f'<div class="vk-ha-bar"><i style="width:{proporcion * 100:.2f}%"></i></div>' if proporcion is not None else ''
    return _wrap('vk-ha', f'<p><b>{esc(cifra)}</b> {texto_html}</p>{barra}', acento)


# ---------------------------------------------------------------- 7. Distribución al 100 % con marcador
def distribucion(segmentos, marcador=None, acento='mineral', aria=''):
    """segmentos: [(etiqueta, proporcion 0–1, color, texto_claro: bool)]. marcador: (proporcion acumulada, 'título', 'subtítulo')."""
    segs = ''.join(f'<div class="vk-di-s{" is-claro" if c else ""}" style="flex-basis:{p * 100:.3f}%;background:{col}"><b>{p * 100:.1f} %</b></div>'
                   for _, p, col, c in segmentos)
    eje = ''.join(f'<span style="flex-basis:{p * 100:.3f}%">{esc(e)}</span>' for e, p, _, _ in segmentos)
    mk = (f'<span class="vk-di-m" style="left:{marcador[0] * 100:.2f}%"><b>{esc(marcador[1])}</b><i>{esc(marcador[2])}</i></span>' if marcador else '')
    return _wrap('vk-di', f'<div class="vk-di-bar"><div class="vk-di-segs">{segs}</div>{mk}</div><div class="vk-di-eje" aria-hidden="true">{eje}</div>', acento, aria)


# ---------------------------------------------------------------- 8. Retícula de puntos («x de cada 100»)
def puntos(categorias, total=100, columnas=10, acento='mineral', aria=''):
    """categorias: [(etiqueta, n_puntos, color)]; el resto, neutro. Los puntos se redondean: decirlo en la nota."""
    celdas, usados = [], 0
    for _, n, col in categorias:
        celdas += [f'<i style="background:{col}"></i>'] * n
        usados += n
    celdas += ['<i></i>'] * max(0, total - usados)
    ley = ''.join(f'<li><i style="background:{col}"></i><span>{esc(e)}</span><b>{n}</b></li>' for e, n, col in categorias)
    return _wrap('vk-pu', f'<div class="vk-pu-g" style="--c:{columnas}">{"".join(celdas)}</div><ul class="vk-pu-ley">{ley}</ul>', acento, aria)


# ---------------------------------------------------------------- 9. Franja de entidades (SVG; encabezado, portada y redes)
def franja_svg(puntos_, referencia, etiqueta_ref, extremos, modo='ancho', uid='vk-fr', aria='', lo=None, hi=None, unidad=' %',
               oscuro=False, rotulo=None, hallazgo=None, acento='mineral'):
    """Enjambre de puntos sobre una escala (p. ej., 32 entidades): cada punto es una entidad; los que se tocarían se apilan.
    Rotula la referencia nacional y dos extremos; `hallazgo` (clave) va en coral y el otro extremo en tinta/marfil.
    puntos_: [(clave, nombre, valor)]. modo: ancho 520×300 · movil 380×240 · social 960×560 · portada 600×360."""
    w, h = {'ancho': (520, 380), 'movil': (380, 310), 'social': (960, 760), 'portada': (600, 400), 'biblioteca': (520, 320)}[modo]
    fs = {'ancho': 40, 'movil': 32, 'social': 44, 'portada': 38, 'biblioteca': 34}[modo]
    _check_coral(acento, hallazgo is not None and not oscuro)
    txt, mute, grid = (MARFIL, '#A9B4BE', '#3A4651') if oscuro else (TINTA, '#55606B', '#B9B3A6')
    base = AZUL_CLARO if oscuro else ACENTOS[acento][0]
    vals = [v for *_, v in puntos_]
    lo = lo if lo is not None else min(vals) - (max(vals) - min(vals)) * .1
    hi = hi if hi is not None else max(vals) + (max(vals) - min(vals)) * .1
    L = R = fs * .5
    X = lambda v: L + (w - L - R) * (v - lo) / (hi - lo)
    top = fs * 3.0 if rotulo else fs * 1.4
    bottom = h - fs * 2.2
    rr = fs * (.4 if modo == 'social' else .26)
    # enjambre: posición vertical por capas alternas para evitar traslapes
    colocados = []
    for k, nom, v in sorted(puntos_, key=lambda p: p[2]):
        x, n = X(v), 0
        while True:
            dy = ((n + 1) // 2) * (2 * rr + 2) * (1 if n % 2 else -1)
            if all(abs(x - x2) >= 2 * rr + 1.5 or abs(dy - d2) >= 2 * rr + 1.5 for x2, d2, *_ in colocados):
                break
            n += 1
        colocados.append((x, dy, k, nom, v))
    ext_y = max(abs(d) for _, d, *_ in colocados) + rr
    # el centro deja sitio arriba para el rótulo nacional (bajo el subtítulo) y abajo para los extremos
    ref_h = max(12, fs * .46) * 1.3
    cy = max((top + bottom) / 2, (fs * 2.35 if rotulo else 0) + ref_h + ext_y + 16)
    cy = min(cy, h - fs * 1.75 - ext_y)
    out = []
    if rotulo:
        out.append(f'<text x="{L:.1f}" y="{fs * .95:.1f}" font-family="Instrument Serif,Georgia,serif" font-size="{fs}" fill="{txt}">{esc(rotulo[0])}</text>')
        out.append(f'<text x="{L:.1f}" y="{fs * 1.95:.1f}" font-family="Manrope,sans-serif" font-size="{max(12, fs * .5):.0f}" fill="{mute}">{esc(rotulo[1])}</text>')
    out.append(f'<line x1="{L:.1f}" x2="{w - R:.1f}" y1="{cy:.1f}" y2="{cy:.1f}" stroke="{grid}" stroke-width="1.5"/>')
    if modo in ('social', 'portada'):   # escala explícita en las piezas que circulan solas
        paso = 10 if hi - lo > 20 else 5
        t0 = int(lo // paso + 1) * paso
        for t in range(t0, int(hi) + 1, paso):
            out.append(f'<line x1="{X(t):.1f}" x2="{X(t):.1f}" y1="{cy - 4:.1f}" y2="{cy + 4:.1f}" stroke="{grid}" stroke-width="1.5"/>')
            out.append(f'<text x="{X(t):.1f}" y="{h - fs * .2:.1f}" text-anchor="middle" font-family="Manrope,sans-serif" font-size="{max(12, fs * .42):.0f}" fill="{mute}">{t}{esc(unidad)}</text>')
    nx = X(referencia)
    out.append(f'<line x1="{nx:.1f}" x2="{nx:.1f}" y1="{cy - ext_y - 6:.1f}" y2="{cy + ext_y + 6:.1f}" stroke="{mute}" stroke-width="2" stroke-dasharray="5 5"/>')
    out.append(f'<text x="{nx:.1f}" y="{cy - ext_y - 12:.1f}" text-anchor="middle" font-family="Manrope,sans-serif" font-weight="600" font-size="{max(12, fs * .46):.0f}" fill="{mute}">{esc(etiqueta_ref)}</text>')
    for x, dy, k, nom, v in colocados:
        if k == hallazgo:
            col, op, rad = CORAL, 1, rr * 1.35
        elif k in extremos:
            col, op, rad = (MARFIL if oscuro else TINTA), 1, rr * 1.35
        else:
            col, op, rad = base, .9, rr
        out.append(f'<circle cx="{x:.1f}" cy="{cy + dy:.1f}" r="{rad:.1f}" fill="{col}" fill-opacity="{op}"><title>{esc(nom)}: {fmt(v, 1, unidad)}</title></circle>')
    for k in extremos[:2]:
        x, dy, _, nom, v = next(c for c in colocados if c[2] == k)
        anchor = 'end' if x > w * .55 else 'start'
        y = cy + ext_y + fs * .95
        col = CORAL if (k == hallazgo and oscuro) else (CORAL_TEXTO if k == hallazgo else txt)
        out.append(f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-family="Manrope,sans-serif" font-weight="800" '
                   f'font-size="{fs * .56:.0f}" fill="{col}">{esc(nom)}</text>')
        out.append(f'<text x="{x:.1f}" y="{y + fs * .8:.1f}" text-anchor="{anchor}" font-family="Manrope,sans-serif" font-weight="600" '
                   f'font-size="{max(12, fs * .5):.0f}" fill="{col}">{fmt(v, 1, unidad)}</text>')
        out.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{cy + dy + rr * 1.5:.1f}" y2="{y - fs * .5:.1f}" stroke="{col}" stroke-width="1.5"/>')
    hero = ' data-vk-hero' if modo in ('ancho', 'movil') else ''
    return (f'<svg class="pub-svg"{hero} viewBox="0 0 {w} {h}" role="img" aria-labelledby="{uid}-t" xmlns="http://www.w3.org/2000/svg">'
            f'<title id="{uid}-t">{esc(aria)}</title>{"".join(out)}</svg>')


# ---------------------------------------------------------------- Pieza social: configuración estándar
def social(titulo, sub, fondo='marfil', serie=''):
    """Diccionario que tools/render_imagenes.py convierte en PNG 1080×1350. `titulo` = el hallazgo, no el tema."""
    f = {'marfil': MARFIL, 'azul': AZUL_CLARO, 'tinta': TINTA}[fondo]
    return {'titulo': titulo, 'sub': sub, 'fondo': f, 'serie': serie}


CATALOGO = {   # tipo de hallazgo → componente recomendado (docs/identidad-visual.md)
    'comparar entidades o categorías (≥ 8)': 'ranking (con referencia nacional y grupos indistinguibles)',
    'diferencia entre dos grupos en varias filas': 'brecha',
    'gradiente por grupo ordenado (estrato, edad, decil)': 'escalera',
    'una proporción dividida en dos': 'contraste (+ distribucion si hay tramos)',
    'composición de un total': 'distribucion o puntos',
    'las tres principales': 'podio',
    'una cifra que resume la investigación': 'hallazgo (nota oscura) o escala anotada en el encabezado',
    'dispersión de 32 entidades alrededor del nacional': 'franja_svg (encabezado, portada y redes)',
    'geografía con hallazgo territorial': 'pubkit.cartograma2',
    'tendencia en el tiempo': 'pubkit.linea_tiempo o SVG propio con anotaciones de eventos',
}


# ======================================================================================================
# Sistema editorial 2026 (aprobado el 18 dic 2026): láminas y gráficas SVG con la firma de Sin Sesgo
# — la diana del logotipo marca el hallazgo; titulares en Instrument Serif con el hallazgo en itálica coral;
#   paleta institucional (marfil, tinta, mineral, coral) + secundarios validados para daltonismo.
# Cada gráfica se dibuja en tres tamaños: 'ancho' (escritorio, 952), 'redes' (lámina 1080×1350, 952) y 'movil' (400).
# Criterios: docs/identidad-visual.md
# ======================================================================================================
import math as _m

CORAL_D, OCRE, OCRE_T, LAVANDA, SALVIA, CIELO, ARENA, LINEA = ('#E8604C', '#E2A93B', '#8A6413', '#9A80C9', '#4F9A8A',
                                                               '#93BCE0', '#DDD3C0', '#CFC8BA')
MUTE = '#55606B'
# Validados con el validador de paletas sobre marfil, todos los pares: ΔE daltonismo ≥ 8.6 y visión normal ≥ 16.
SECUNDARIOS = [CORAL_D, MINERAL, OCRE, LAVANDA, SALVIA, CIELO]
CALIDOS = ['#C2412D', '#E8604C', '#F2A28B', '#F7D2C3']     # de lejos a cerca de la referencia
FRIOS = ['#CAD7EC', '#93B0DC', '#4A6BAE', '#2C4C92']       # de cerca a lejos de la referencia
PALETA_PERMITIDA |= {CORAL_D, OCRE, OCRE_T, LAVANDA, SALVIA, CIELO, ARENA, LINEA, MUTE, '#EDCB86', '#C3B8E2'} | set(CALIDOS) | set(FRIOS)
# 'redes' se dibuja más angosto para que, a 952 px de la lámina, todo crezca ~1.4× y se lea en el teléfono
ANCHO = {'ancho': 952, 'redes': 680, 'movil': 400}


def _lum(h):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    c = [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c]
    return .2126 * c[0] + .7152 * c[1] + .0722 * c[2]


def sobre(fondo):
    """Tinta o marfil sobre un relleno: el de mayor contraste."""
    lf = _lum(fondo)
    return TINTA if (lf + .05) / (_lum(TINTA) + .05) >= (_lum(MARFIL) + .05) / (lf + .05) else MARFIL


def T(x, y, s, size, fill=TINTA, w=600, a='start', serif=False, it=False):
    fam = "'Instrument Serif',Georgia,serif" if serif else 'Manrope,sans-serif'
    st = ' font-style="italic"' if it else ''
    wt = '' if serif else f' font-weight="{w}"'
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="{fam}" font-size="{size:.1f}"{wt}{st} fill="{fill}" '
            f'text-anchor="{a}">{esc(s)}</text>')


def diana(cx, cy, r, col=CORAL_TEXTO, sw=3):
    """La firma: los anillos de la «O» del logotipo rodean el hallazgo (uno por gráfica)."""
    return (f'<g class="vk-diana" fill="none" stroke="{col}" stroke-width="{sw:.1f}"><circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}"/>'
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * 1.26:.1f}"/></g>')


def lienzo(w, h, cuerpo, aria, uid, hero=False):
    hh = ' data-vk-hero' if hero else ''
    return (f'<svg class="pub-svg"{hh} viewBox="0 0 {w:.0f} {h:.0f}" role="img" aria-labelledby="{uid}-t" xmlns="http://www.w3.org/2000/svg">'
            f'<title id="{uid}-t">{esc(aria)}</title>{cuerpo}</svg>')


def _partir(s, n):
    lineas, cur = [], ''
    for p in s.split():
        if len(cur) + len(p) + 1 > n and cur:
            lineas.append(cur)
            cur = p
        else:
            cur = (cur + ' ' + p).strip()
    return lineas + [cur]


def _tinta(oscuro):
    return (MARFIL, '#A9B4BE', '#3A4651') if oscuro else (TINTA, MUTE, LINEA)


# ---------------------------------------------------------------- cartograma de cuadros (32 entidades)
def cartograma(geo, valores, nombres, modo, *, cortes, colores, referencia=None, ref_txt='', hallazgo=None, grupo=None,
               notas=(), leyenda='', fmt=None, uid='cart', aria='', oscuro=False, detalle=None):
    """geo: entidades de assets/data/mx-entidades.json (posición 'sq' en una retícula de 10 × 6).
    cortes/colores: clases ascendentes (len(colores) = len(cortes) + 1); `referencia` se marca en la leyenda.
    hallazgo: clave con la diana. grupo: (claves, texto) que no se distinguen entre sí (borde punteado).
    notas: [{'clave', 'cifra', 'lineas': [...], 'zona': 'golfo'|'sur'}] — en móvil se apilan bajo el mapa.
    detalle: {clave: texto} para el título accesible de cada cuadro (p. ej., el intervalo de confianza)."""
    fmt = fmt or (lambda v: f'{v:.1f}')
    detalle = detalle or {}
    txt, mute, _ = _tinta(oscuro)
    movil = modo == 'movil'
    W = ANCHO[modo]
    cell = W / 10
    gap = 2 if movil else 4
    out = []
    pos = {e['code']: (e['sq'][0], e['sq'][1], e['abbr']) for e in geo}

    def color(v):
        return colores[sum(v >= c for c in cortes)]
    gset = set(grupo[0]) if grupo else set()
    for k, (c, f, _) in pos.items():
        v = valores[k]
        x, y = c * cell, f * cell
        col = color(v)
        tc = sobre(col)
        out.append(f'<rect x="{x + gap / 2:.1f}" y="{y + gap / 2:.1f}" width="{cell - gap:.1f}" height="{cell - gap:.1f}" fill="{col}">'
                   f'<title>{esc(nombres[k])}: {fmt(v)}{(" · " + detalle[k]) if k in detalle else ""}</title></rect>')
        if k in gset:
            i = 4 if movil else 7
            out.append(f'<rect x="{x + i:.1f}" y="{y + i:.1f}" width="{cell - 2 * i:.1f}" height="{cell - 2 * i:.1f}" fill="none" '
                       f'stroke="{tc}" stroke-width="{1.4 if movil else 2:.1f}" stroke-dasharray="{"3 3" if movil else "5 4"}"/>')
        if movil:
            tl = f' textLength="{cell - 7:.0f}" lengthAdjust="spacingAndGlyphs"' if len(k) >= 4 else ''
            out.append(T(x + cell / 2, y + 16, k, 13.5, tc, 800, 'middle').replace('<text ', f'<text{tl} ', 1))
            out.append(T(x + cell / 2, y + 34.5, fmt(v), 15.5, tc, a='middle', serif=True))
        else:
            out.append(T(x + cell * .12, y + cell * .28, k, cell * .158, tc, 800))
            out.append(T(x + cell / 2, y + cell * .83, fmt(v), cell * .36, tc, a='middle', serif=True))
    if hallazgo:
        c, f, _ = pos[hallazgo]
        out.append(diana((c + .5) * cell, (f + .5) * cell, cell * .46, CORAL if oscuro else CORAL_TEXTO, 2.2 if movil else 3.2))
    H = 6.32 * cell
    fc = lambda v: (f'{v:g}' if float(v).is_integer() else fmt(v))
    if not movil:
        kf = cell / 95.2   # notas y leyenda a escala del cuadro (escritorio 1, lámina ~0.71 × 1.4 de ampliación)
        for nta in notas:
            c, f, _ = pos[nta['clave']]
            col = (CORAL if oscuro else CORAL_TEXTO) if nta['clave'] == hallazgo else (AZUL_CLARO if oscuro else MINERAL)
            if nta.get('zona') == 'sur':     # a la izquierda del cuadro, en la fila libre de abajo
                ax, ay, an = c * cell - cell * .55 - 6 * kf, (f + .5) * cell, 'end'
                out.append(f'<line x1="{ax + 8 * kf:.1f}" x2="{c * cell - cell * .14:.1f}" y1="{ay - 11 * kf:.1f}" y2="{ay - 11 * kf:.1f}" stroke="{col}" stroke-width="1.6"/>')
            elif nta.get('zona') == 'golfo2':  # golfo, más abajo (filas 2 y 3, columnas 7 a 9)
                ax, ay, an = 7.1 * cell, 2.15 * cell, 'start'
            else:                             # golfo: arriba a la derecha
                ax, ay, an = 6.1 * cell, .55 * cell, 'start'
            out.append(T(ax, ay, nta['cifra'], 46 * kf, col, a=an, serif=True, it=True))
            for j, l in enumerate(nta['lineas']):
                out.append(T(ax, ay + (32 + j * 22) * kf, l, 16.5 * kf, txt if j == 0 else mute, 700 if j == 0 else 600, an))
        # leyenda vertical en el Pacífico (abajo a la izquierda)
        lx, ly = 0, 4.05 * cell
        out.append(T(lx, ly, leyenda, 15 * kf, txt, 800))
        sh = 17 * kf
        y = ly + 14 * kf
        marcas = list(cortes)
        for i, col in enumerate(reversed(colores)):
            out.append(f'<rect x="{lx}" y="{y:.1f}" width="{26 * kf:.1f}" height="{sh - 2:.1f}" fill="{col}"/>')
            if i < len(marcas):
                v = list(reversed(marcas))[i]
                es_ref = referencia is not None and abs(v - referencia) < 1e-9
                if es_ref:
                    out.append(f'<line x1="{lx - 2}" x2="{lx + 34 * kf:.1f}" y1="{y + sh - 1:.1f}" y2="{y + sh - 1:.1f}" stroke="{txt}" stroke-width="2.4"/>')
                out.append(T(lx + 40 * kf, y + sh + 4 * kf, ref_txt if es_ref else fc(v), 13.5 * kf, txt if es_ref else mute, 800 if es_ref else 600))
            y += sh
    else:
        # notas apiladas bajo el mapa (izquierda y derecha) y leyenda horizontal
        H = 6 * cell
        y0 = H + 32
        lados = [n for n in notas]
        for j, nta in enumerate(lados[:2]):
            col = (CORAL if oscuro else CORAL_TEXTO) if nta['clave'] == hallazgo else (AZUL_CLARO if oscuro else MINERAL)
            x, an = (0, 'start') if j == 0 else (W, 'end')
            out.append(T(x, y0, nta['cifra'], 26, col, a=an, serif=True, it=True))
            for i, l in enumerate(nta['lineas'][:3]):
                out.append(T(x, y0 + 21 + i * 16.5, l, 13.5, txt if i == 0 else mute, 700 if i == 0 else 600, an))
        ly = y0 + 19 + 3 * 16.5 + 26 if notas else H + 34
        out.append(T(0, ly, leyenda, 13.5, txt, 800))
        sw = W / len(colores)
        for i, col in enumerate(colores):
            out.append(f'<rect x="{i * sw:.1f}" y="{ly + 10:.1f}" width="{sw - 2:.1f}" height="12" fill="{col}"/>')
        for i, v in enumerate(cortes):
            es_ref = referencia is not None and abs(v - referencia) < 1e-9
            x = (i + 1) * sw - 1
            if es_ref:
                out.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{ly + 4:.1f}" y2="{ly + 28:.1f}" stroke="{txt}" stroke-width="2.4"/>')
                out.append(T(x, ly + 58, ref_txt, 14, txt, 800, 'middle'))
            else:
                out.append(T(x, ly + 40, fc(v), 14, mute, 600, 'middle'))
        H = ly + 66
    return lienzo(W, H, ''.join(out), aria, uid, hero=oscuro)


# ---------------------------------------------------------------- mapa de áreas (treemap)
def _squarify(vals, x, y, w, h):
    total = sum(vals)
    items = [(i, v * w * h / total) for i, v in enumerate(vals)]
    out, fila = [], []

    def peor(fila, lado):
        s = sum(a for _, a in fila)
        return max(max(lado * lado * a / (s * s), (s * s) / (lado * lado * a)) for _, a in fila)

    def colocar(fila, x, y, w, h):
        s = sum(a for _, a in fila)
        if w >= h:
            cw, yy = s / h, y
            for i, a in fila:
                out.append((i, x, yy, cw, a / cw))
                yy += a / cw
            return x + cw, y, w - cw, h
        rh, xx = s / w, x
        for i, a in fila:
            out.append((i, xx, y, a / rh, rh))
            xx += a / rh
        return x, y + rh, w, h - rh
    while items:
        c = items[0]
        if not fila or peor(fila + [c], min(w, h)) <= peor(fila, min(w, h)):
            fila.append(items.pop(0))
            continue
        x, y, w, h = colocar(fila, x, y, w, h)
        fila = []
    if fila:
        colocar(fila, x, y, w, h)
    return out


def mapa_areas(items, modo, *, hallazgo=None, uid='areas', aria='', oscuro=False, alto=None):
    """items: [{'clave','nombre','valor' (%),'pie' (texto corto, p. ej. «$5,994 al mes»),'color'}], ordenados de mayor a menor.
    Las cifras mandan: su tamaño crece con el bloque. Los bloques sin espacio para el nombre lo llevan en una línea al pie."""
    movil = modo == 'movil'
    W = ANCHO[modo]
    H = alto or (470 if movil else 640)
    g = 3
    rects = _squarify([it['valor'] for it in items], 0, 0, W, H)
    out, sin_nombre = [], []
    for i, x, y, w, h in rects:
        it = items[i]
        col = it['color']
        tc = sobre(col)
        sub = tc
        out.append(f'<rect x="{x + g / 2:.1f}" y="{y + g / 2:.1f}" width="{w - g:.1f}" height="{h - g:.1f}" fill="{col}">'
                   f'<title>{esc(it["nombre"])}: {it["valor"]:.1f} % · {esc(it.get("pie", ""))}</title></rect>')
        pad = 9 if movil else 16
        cifra = f'{it["valor"]:.1f} %'
        big = min((w - 2 * pad) / (len(cifra) * .44), h * .46, 84 if movil else 190)
        nombre_px = 13.5 if movil else max(15, min(24, big * .2))
        cabe_nombre = max(len(p) for p in it['nombre'].split()) * nombre_px * .62 < w - 2 * pad
        if big >= (24 if movil else 34) and w > (80 if movil else 120) and cabe_nombre:
            out.append(T(x + pad - 2, y + pad + big * .78, cifra, big, tc, serif=True))
            yy = y + pad + big * .78 + nombre_px + 6
            lineas = _partir(it['nombre'], max(8, int((w - 2 * pad) / (nombre_px * .6))))
            for l in lineas[:3]:
                out.append(T(x + pad, yy, l, nombre_px, tc, 800))
                yy += nombre_px * 1.2
            pie_px = 14 if movil else max(15, min(26, big * .2))
            if it.get('pie') and y + h - pad - (yy - pie_px) > pie_px * 1.4 and len(it['pie']) * pie_px * .58 < w - 2 * pad:
                serif_pie = it['clave'] == hallazgo
                out.append(T(x + pad, y + h - pad - 2, it['pie'], pie_px * (1.5 if serif_pie else 1), sub, 700, serif=serif_pie, it=serif_pie))
        else:
            out.append(T(x + 6, y + 6 + min(h * .45, 22 if movil else 30), cifra.replace(' %', '%'), min(h * .45, 20 if movil else 28), tc, serif=True))
            sin_nombre.append(f'{it["nombre"]} {cifra}')
    if hallazgo:
        i, x, y, w, h = next(r for r in rects if items[r[0]]['clave'] == hallazgo)
        r = min(w, h) * (.1 if movil else .11)
        out.append(diana(x + w - r * 1.8, y + h - r * 1.8, r, MARFIL if sobre(items[i]['color']) == MARFIL else TINTA, 2 if movil else 3))
    txt, mute, _ = _tinta(oscuro)
    Ht = H
    if sin_nombre:   # nombres de los bloques angostos, en líneas que caben en el ancho
        px = 14 if movil else 16
        lineas = _partir(' · '.join(sin_nombre).replace(' · ', '\u00a0·\u00a0').replace(' ', '\u2002').replace('\u2002', ' '), int(W / (px * .52)))
        for i, l in enumerate(lineas):
            out.append(T(0, H + 22 + i * px * 1.35, l.replace('\u00a0', ' '), px, mute, 600))
        Ht += 12 + len(lineas) * px * 1.35
    return lienzo(W, Ht, ''.join(out), aria, uid, hero=oscuro)


# ---------------------------------------------------------------- barras horizontales anotadas
def barras(items, modo, *, colores, vmax, diana_en=None, notas=None, uid='barras', aria='', unidad=' %'):
    """items: [(etiqueta, valor)]; colores: uno por fila (base cielo, acento para la historia, coral profundo para el hallazgo).
    En móvil la etiqueta va sobre la barra para darle todo el ancho al dato."""
    notas = notas or {}
    movil = modo == 'movil'
    W = ANCHO[modo]
    out = []
    lab = 0 if movil else (300 if W > 900 else 230)
    vw = 70 if movil else 118
    bw = W - lab - vw
    y = 0
    for i, (et, v) in enumerate(items):
        col = colores[i]
        fuerte = col != CIELO
        if movil:
            out.append(T(0, y + 15, et, 14, TINTA, 800 if fuerte else 600))
            yb = y + 22
        else:
            yb = y + 4
            out.append(T(lab - 18, yb + 22, et, 17, TINTA, 800 if fuerte else 600, 'end'))
        hb = 18 if movil else 30
        out.append(f'<rect x="{lab}" y="{yb:.1f}" width="{bw * v / vmax:.1f}" height="{hb}" fill="{col}"><title>{esc(et)}: {v:.1f}{unidad}</title></rect>')
        punta = lab + bw * v / vmax
        rd = hb * .62
        vx = punta + 10 + (rd * 1.3 if i == diana_en else 0)
        if i == diana_en:
            out.append(diana(punta, yb + hb / 2, rd, CORAL_TEXTO, 2 if movil else 2.6))
        out.append(T(vx, yb + hb - (1 if movil else 3), f'{v:.1f}{unidad}', 22 if movil else 34, CORAL_TEXTO if col == CORAL_D else TINTA, serif=True, it=col == CORAL_D))
        y = yb + hb + (12 if movil else 16)
        if et in notas:
            out.append(T(lab, y + (8 if movil else 12), notas[et], 14 if movil else 16, MUTE, 600))
            y += 26 if movil else 32
    return lienzo(W, y, ''.join(out), aria, uid)


# ---------------------------------------------------------------- columnas (grupos ordenados)
def columnas(items, modo, *, colores, vmax, diana_en=None, uid='col', aria='', unidad=' %', nota=None):
    movil = modo == 'movil'
    W = ANCHO[modo]
    H = 300 if movil else 440
    base = H - (38 if movil else 50)
    n = len(items)
    paso = W / n
    bw = paso * (.72 if movil else .62)
    out = [f'<line x1="0" x2="{W}" y1="{base:.1f}" y2="{base:.1f}" stroke="{TINTA}" stroke-width="2"/>']
    for i, (et, v) in enumerate(items):
        x = i * paso + (paso - bw) / 2
        h = (base - (40 if movil else 64)) * v / vmax
        out.append(f'<rect x="{x:.1f}" y="{base - h:.1f}" width="{bw:.1f}" height="{h:.1f}" fill="{colores[i]}"><title>{esc(et)}: {v:.1f}{unidad}</title></rect>')
        vs = f'{v:.1f}' if movil else f'{v:.1f}{unidad}'
        rd = bw * .16
        sube = rd * 1.35 if i == diana_en else 0
        if i == diana_en:
            out.append(diana(x + bw / 2, base - h, rd, CORAL_TEXTO, 2 if movil else 2.8))
        out.append(T(x + bw / 2, base - h - 8 - sube, vs, 19 if movil else min(36, paso * .33), CORAL_TEXTO if i == diana_en else TINTA, a='middle', serif=True, it=i == diana_en))
        out.append(T(x + bw / 2, base + (20 if movil else 28), et.replace(' a ', '–') if movil else et, 14 if movil else 17, TINTA, 700, 'middle'))
    if nota:
        out.append(T(W, H - 4, nota, 13 if movil else 15, MUTE, 600, 'end'))
    return lienzo(W, H + (6 if nota else 0), ''.join(out), aria, uid)


# ---------------------------------------------------------------- cuadrículas de 100 (una por grupo)
def cuadriculas(items, modo, *, colores, factor=None, uid='cuad', aria=''):
    """items: [(etiqueta, valor %)]. Cada cuadrícula es «de cada 100»: se rellenan round(valor) celdas.
    factor: (cifra, texto) que une el primer y el último grupo, p. ej. ('2.9×', 'más en el estrato alto que en el bajo')."""
    movil = modo == 'movil'
    W = ANCHO[modo]
    n = len(items)
    cols = 2 if movil else n
    filas = _m.ceil(n / cols)
    caja = W / cols
    lado = caja * (.8 if movil else .78)
    c = lado / 10
    alto_bloque = lado + (78 if movil else 104)
    top = (90 if not movil else 64) if factor else 0
    out = []
    for i, (et, v) in enumerate(items):
        cx0 = (i % cols) * caja + (caja - lado) / 2
        cy0 = top + (i // cols) * alto_bloque + (36 if movil else 52)
        out.append(T(cx0, cy0 - (10 if movil else 14), f'{v:.1f} %', 30 if movil else 48, TINTA, serif=True))
        lleno = round(v)
        for k in range(100):
            fila, col = divmod(k, 10)
            on = (99 - k) < lleno       # se llena de abajo hacia arriba
            out.append(f'<rect x="{cx0 + col * c + .8:.1f}" y="{cy0 + fila * c + .8:.1f}" width="{c - 1.6:.1f}" height="{c - 1.6:.1f}" '
                       f'fill="{colores[i] if on else "#E4DED2"}"/>')
        out.append(T(cx0, cy0 + lado + (20 if movil else 30), et, 14 if movil else 19, TINTA, 800))
    if factor:
        x1 = (caja - lado) / 2
        out.append(T(0, 44 if not movil else 34, factor[0], 56 if not movil else 38, CORAL_TEXTO, serif=True, it=True))
        fx = len(factor[0]) * (56 if not movil else 38) * .44 + 14
        out.append(T(fx, 40 if not movil else 30, factor[1], 17 if not movil else 13.5, TINTA, 700))
    H = top + filas * alto_bloque
    return lienzo(W, H, ''.join(out), aria, uid)


def titulo_html(t):
    """«*texto*» → <em>texto</em> (el hallazgo en itálica coral)."""
    partes = t.split('*')
    return ''.join(esc(p) if i % 2 == 0 else f'<em>{esc(p)}</em>' for i, p in enumerate(partes))


def titulo_plano(t):
    return t.replace('*', '')


def nota_metodo(nota, metodo):
    """Nota breve visible y metodología ampliada en un desplegable."""
    m = f'<details class="vk-met"><summary>Metodología</summary><p>{metodo}</p></details>' if metodo else ''
    return f'<p class="pub-fig-note">{esc(nota)}</p>{m}' if nota else m


def figura_ed(figura, fid, n, titulo, subtitulo, sw, sm, refs, tabla, descargas, nota=None, metodo=None):
    """pubkit.figura con titular de hallazgo (*itálica coral*) y metodología desplegable."""
    html = figura(fid, n, titulo_plano(titulo), esc(subtitulo), sw, sm, refs, tabla, descargas,
                  nota_metodo(nota, metodo) if (nota or metodo) else None, 'is-marco is-ed')
    return html.replace(f'<h3 id="{fid}-t">{esc(titulo_plano(titulo))}</h3>', f'<h3 id="{fid}-t">{titulo_html(titulo)}</h3>', 1)


def social_ed(titulo, sub, numero, tema_txt):
    """Configuración de la lámina 1080×1350 del sistema editorial (tools/render_imagenes.py → estilo 'editorial')."""
    return {'estilo': 'editorial', 'titulo': titulo_plano(titulo), 'titulo_html': titulo_html(titulo), 'sub': sub,
            'numero': numero, 'tema': tema_txt, 'fondo': MARFIL}
