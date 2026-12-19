"""«¿En qué gastan los hogares de cada estado?» (ENIGH 2024) — gráficas y bloques.

Todas las cifras vienen de datos.json, generado desde los microdatos oficiales por
procesamiento/enigh_procesar.py y procesamiento/construir_datos.py. Nada se escribe a mano.
"""
import csv
import io
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
from pubkit import (INK, MINERAL, MUTE, LINE, CORAL, esc, svg, text, r, num,  # noqa: E402
                    figura, hallazgos, referencias)
from vizkit import (cartograma, mapa_areas, figura_ed, social_ed, titulo_plano, lienzo, diana, T,  # noqa: E402
                    CALIDOS, FRIOS, CIELO, MINERAL, OCRE, SALVIA, LAVANDA, ARENA, CORAL_D, LINEA, TINTA, MARFIL)
from vizkit import MUTE as MUTE_, CORAL_TEXTO as CORAL_T  # noqa: E402

MARFIL_C, BLUE_C, GRID_OSC = '#F3F0E9', '#C4D7E4', '#3A4651'
W = {'ancho': 960, 'movil': 400}
CORTO = {'alimentos': 'Alimentos', 'transporte': 'Transporte', 'educacion': 'Educación', 'vivienda': 'Vivienda',
         'personales': 'Cuidado personal', 'limpieza': 'Limpieza y hogar', 'vestido': 'Vestido', 'salud': 'Salud',
         'transferencias': 'Transferencias'}


def p1(v):
    return '%.1f' % v


def pesos(v):
    return num(int(round(v)))


# ------------------------------------------------------------------ encabezado: franja de 32 entidades
NUMERO, TEMA = '05', 'Gasto de los hogares · 2024'
FUENTE = 'INEGI, ENIGH 2024. Estimaciones de Sin Sesgo'
RUBRO = {'alimentos': ('Alimentos, bebidas y tabaco', CORAL_D), 'transporte': ('Transporte y comunicaciones', MINERAL),
         'educacion': ('Educación y esparcimiento', OCRE), 'vivienda': ('Vivienda y servicios', SALVIA),
         'personales': ('Cuidados personales', LAVANDA), 'limpieza': ('Limpieza y enseres', CIELO),
         'vestido': ('Vestido y calzado', '#EDCB86'), 'salud': ('Salud', '#C3B8E2'), 'transferencias': ('Transferencias y otros', ARENA)}


def engel(ent, nac, modo, uid, label, rr):
    """Dispersión: gasto del hogar (x) y parte destinada a comida (y). Color = el mismo del cartograma (arriba o abajo del nacional)."""
    movil = modo == 'movil'
    w = {'movil': 400, 'redes': 680, 'ancho': 952}[modo]
    h = 360 if movil else (500 if modo == 'redes' else 520)
    L, R, Tp, B = (44, 12, 22, 52) if movil else (70, 26, 26, 64)
    xlo, xhi, ylo, yhi = 8000, 24000, 30, 48
    X = lambda v: L + (w - L - R) * (v - xlo) / (xhi - xlo)
    Y = lambda v: Tp + (h - Tp - B) * (1 - (v - ylo) / (yhi - ylo))
    fs = 14 if movil else 16
    out = []
    for g in range(30, 46, 5 if movil else 3):
        out.append(f'<line x1="{L}" x2="{w - R}" y1="{Y(g):.1f}" y2="{Y(g):.1f}" stroke="{LINEA}"/>')
        out.append(T(L - 8, Y(g) + 5, f'{g} %', fs, MUTE_, 600, 'end'))
    for g in ((8000, 16000, 24000) if w < 700 else (8000, 12000, 16000, 20000, 24000)):
        out.append(T(X(g), h - B + 24, '$' + num(g), fs, MUTE_, 600, 'start' if g == 8000 else 'end' if g == 24000 else 'middle'))
    out.append(T(w - R, h - 6, 'gasto mensual promedio por hogar (pesos)', fs, MUTE_, 700, 'end'))
    out.append(T(L - 8, Tp - 8, '% del gasto en comida', fs, MUTE_, 700))
    # referencia nacional
    out.append(f'<line x1="{L}" x2="{w - R}" y1="{Y(nac):.1f}" y2="{Y(nac):.1f}" stroke="{TINTA}" stroke-width="1.6" stroke-dasharray="6 5"/>')
    out.append(T(w - R, Y(nac) - 7, f'Nacional {p1(nac)} %', fs, TINTA, 800, 'end'))
    marcar = {'CHIS': 'Chiapas', 'GRO': 'Guerrero', 'CDMX': 'Ciudad de México', 'COAH': 'Coahuila', 'QRO': 'Querétaro'}
    for e in sorted(ent, key=lambda e: e['code'] in marcar):
        x, y = X(e['gasto']['valor']), Y(e['alimentos']['valor'])
        v = e['alimentos']['valor']
        col = CALIDOS[1] if v >= nac else FRIOS[2]
        on = e['code'] in marcar
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{(6 if movil else 9) if on else (4.5 if movil else 6.5)}" fill="{col}" fill-opacity="{1 if on else .7}" '
                   f'stroke="{MARFIL}" stroke-width="1.5"><title>{esc(e["entidad"])}: {pesos(e["gasto"]["valor"])} pesos, {p1(v)} %</title></circle>')
        if on:
            lab = e['code'] if movil else marcar[e['code']]
            izq = e['code'] in ('CDMX',) and not movil
            dx = 26 if e['code'] == 'CHIS' else 12
            if e['code'] == 'QRO':
                out.append(T(x, y + 26, lab, fs, TINTA, 800, 'middle'))
            else:
                out.append(T(x + (-13 if izq else dx), y + 5, lab, fs, TINTA, 800, 'end' if izq else 'start'))
    ch = next(e for e in ent if e['code'] == 'CHIS')
    out.append(diana(X(ch['gasto']['valor']), Y(ch['alimentos']['valor']), 13 if movil else 18, CORAL_T, 2 if movil else 2.6))
    out.append(T(w - R, Y(46.3), f'Correlación entre entidades: {rr:.2f}'.replace('-', '−'), fs, TINTA, 700, 'end'))
    return lienzo(w, h, ''.join(out), label, uid)


def construir(ctx):
    D, geo = ctx['datos'], ctx['geo']['entidades']
    C = D['cifras']
    ent = D['entidades']
    REF = referencias(D['fuentes'])
    fs = lambda *ids: [(REF[i], '#fuente-' + i) for i in ids]
    figs, sociales, n = {}, [], [0]

    def add(fid, titulo, sub, dibujar, ids, tabla, nota=None, metodo=None, sub_redes=None):
        n[0] += 1
        figs[fid] = figura_ed(figura, fid, n[0], titulo, sub, dibujar('ancho', fid + '-a'), dibujar('movil', fid + '-m'), fs(*ids), tabla,
                              [('Gráfica (SVG)', ctx['assets_url'] + fid + '.svg'), ('Lámina para redes (PNG)', ctx['assets_url'] + fid + '-redes.png')], nota, metodo)
        red = dibujar('redes', fid + '-r')
        sociales.append({'id': fid, 'n': n[0], 'titulo': titulo_plano(titulo), 'subtitulo': sub, 'svg': red, 'svg_ancho': red, 'svg_social': red,
                         'svg_descarga': red, 'fuente': FUENTE, 'fuente_larga': ', '.join(REF[i] for i in ids),
                         'social': social_ed(titulo, sub_redes or sub, NUMERO, TEMA)})

    filas = C['rubros_nacional']['filas']
    gnac = C['gasto_nacional']['valor']
    items = [{'clave': f['clave'], 'nombre': RUBRO[f['clave']][0], 'valor': f['pct']['valor'], 'color': RUBRO[f['clave']][1],
              'pie': '$%s al mes' % pesos(f['pesos']['valor'])} for f in filas]
    lab_r = 'Mapa de áreas del gasto de los hogares: alimentos %s %%, transporte %s %%' % (p1(filas[0]['pct']['valor']), p1(filas[1]['pct']['valor']))
    areas = lambda modo, uid, oscuro=False: mapa_areas(items, modo, hallazgo='alimentos', uid=uid, aria=lab_r, oscuro=oscuro)
    add('fig-rubros', 'Casi *dos de cada cinco pesos* del hogar se van en comida',
        'Gasto corriente monetario de los hogares por rubro, México, 2024 (%%). Promedio: $%s al mes por hogar.' % pesos(gnac),
        areas, ['inegi-enigh-micro', 'inegi-enigh-cp'],
        [['Rubro', '% del gasto monetario', 'Pesos al mes por hogar', 'CV (%)']] +
        [[f['nombre'], p1(f['pct']['valor']), pesos(f['pesos']['valor']), p1(f['pct']['cv'])] for f in filas],
        nota='El área de cada bloque es proporcional a su parte del gasto.',
        metodo='Gasto corriente monetario: lo que el hogar paga en dinero; no incluye autoconsumo, regalos ni la renta imputada de la vivienda '
               'propia. Estimaciones de Sin Sesgo con los microdatos de la ENIGH 2024 (tabla concentradohogar), que reproducen las cifras publicadas '
               'por el INEGI. Las áreas usan la participación sin redondear.')

    orden = sorted(ent, key=lambda e: -e['alimentos']['valor'])
    nac = filas[0]['pct']['valor']
    pr = C['pruebas']
    val = {e['code']: e['alimentos']['valor'] for e in ent}
    nom = {e['code']: e['entidad'] for e in ent}
    ic = {e['code']: 'IC 95 %%: %s–%s' % (p1(e['alimentos']['ic95'][0]), p1(e['alimentos']['ic95'][1])) for e in ent}
    ultimos = [orden[-1]['code'], orden[-2]['code']] if not pr['alim_ult_vs_penult']['significativa'] else []
    chis, coah = orden[0], orden[-1]
    lab_a = 'Proporción del gasto destinada a alimentos por entidad: %s %% en %s y %s %% en %s; nacional %s %%' % (
        p1(chis['alimentos']['valor']), chis['entidad'], p1(coah['alimentos']['valor']), coah['entidad'], p1(nac))

    def cart(modo, uid, oscuro=False):
        notas = [] if oscuro else [
            {'clave': coah['code'], 'cifra': p1(coah['alimentos']['valor']) + ' %', 'lineas': [coah['entidad'], 'la proporción más baja, junto con', '%s (no se distinguen)' % orden[-2]['entidad']]},
            {'clave': chis['code'], 'cifra': p1(chis['alimentos']['valor']) + ' %', 'zona': 'sur', 'lineas': [chis['entidad'], 'se distingue de %s,' % orden[1]['entidad'], 'la siguiente']}]
        return cartograma(geo, val, nom, modo, cortes=[33, 35, 36.5, nac, 39, 41, 43], colores=FRIOS[::-1] + CALIDOS[::-1], referencia=nac,
                          ref_txt='Nacional %s' % p1(nac), hallazgo=chis['code'] if pr['alim_1_vs_2']['significativa'] else None,
                          grupo=(ultimos, ''), notas=notas, leyenda='% del gasto en comida', uid=uid, aria=lab_a, oscuro=oscuro, detalle=ic)
    add('fig-alimentos', 'En Chiapas, *casi la mitad del gasto* es comida; en el norte, menos de un tercio',
        'Parte del gasto corriente monetario del hogar destinada a alimentos, bebidas y tabaco, por entidad, 2024 (%)',
        cart, ['inegi-enigh-micro'],
        [['Entidad', '% en alimentos', 'IC 95 %', 'CV (%)']] +
        [[e['entidad'], p1(e['alimentos']['valor']), '%s–%s' % (p1(e['alimentos']['ic95'][0]), p1(e['alimentos']['ic95'][1])), p1(e['alimentos']['cv'])] for e in orden],
        nota='Cada cuadro es una entidad; la posición es aproximada.',
        metodo='Estimaciones de Sin Sesgo con los microdatos de la ENIGH 2024, con factor de expansión y diseño muestral; todas con coeficiente de '
               'variación menor a 3 %. Chiapas se distingue de Guerrero, la siguiente (prueba de diferencia al 95 %); Coahuila y Sonora, las más bajas, '
               'no se distinguen entre sí (borde punteado). El intervalo de confianza de cada entidad está en la tabla de datos.',
        sub_redes='Parte del gasto monetario del hogar destinada a alimentos, bebidas y tabaco, 2024 (%). Cada cuadro es una entidad.')

    rr = C['correlacion_gasto_alimentos']['valor']
    lab_e = 'Relación entre el gasto del hogar y la proporción destinada a alimentos en las 32 entidades (correlación %.2f)' % rr
    add('fig-engel', 'Donde se gasta menos, *la comida pesa más*',
        'Gasto monetario promedio mensual por hogar y parte destinada a alimentos, 32 entidades, 2024',
        lambda m, u: engel(ent, nac, m, u, lab_e, rr), ['inegi-enigh-micro'],
        [['Entidad', 'Gasto mensual (pesos)', '% en alimentos']] +
        [[e['entidad'], pesos(e['gasto']['valor']), p1(e['alimentos']['valor'])] for e in sorted(ent, key=lambda e: -e['gasto']['valor'])],
        nota='Cada punto es una entidad.',
        metodo='La correlación se calcula entre los promedios de las 32 entidades; describe una asociación entre entidades, no el comportamiento '
               'de cada hogar (falacia ecológica). Es la relación que en economía se conoce como ley de Engel.')

    figs['HERO'] = '<div class="v-w">%s</div><div class="v-m">%s</div>' % (cart('movil', 'hero-a', True), cart('movil', 'hero-m', True))
    figs['HERO_PORTADA'] = cart('movil', 'portada-005', True)
    figs['HERO_BIBLIOTECA'] = cart('movil', 'bib-005').replace(' data-vk-hero', '')
    figs['HALLAZGOS'] = hallazgos([
        (p1(nac) + ' %', 'del gasto monetario de los hogares se destina a alimentos, bebidas y tabaco: %s pesos de %s al mes.' % (
            pesos(filas[0]['pesos']['valor']), pesos(gnac)), 'fig-rubros', 'Ver gráfica 1'),
        (p1(chis['alimentos']['valor']) + ' %', 'es la proporción en %s, la más alta del país; en %s es de %s %%.' % (
            chis['entidad'], coah['entidad'], p1(coah['alimentos']['valor'])), 'fig-alimentos', 'Ver gráfica 2'),
        ('%.2f' % rr, 'es la correlación entre el gasto de los hogares de cada entidad y la parte que destinan a comer.', 'fig-engel', 'Ver gráfica 3'),
    ])
    return figs, sociales


def bloques(ctx):
    D = ctx['datos']
    C = D['cifras']
    ent = sorted(D['entidades'], key=lambda e: e['entidad'])
    filas = C['rubros_nacional']['filas']
    orden = sorted(D['entidades'], key=lambda e: -e['alimentos']['valor'])
    CIFRAS = ('<dl class="pub-stats">'
              '<div><dt>$%s</dt><dd>Gasto monetario promedio al mes por hogar</dd></div>'
              '<div><dt>%s %%</dt><dd>Se destina a alimentos, bebidas y tabaco</dd></div>'
              '<div><dt>%s %%</dt><dd>Proporción en alimentos en %s, la más alta</dd></div>'
              '<div><dt>%s</dt><dd>Hogares en la muestra de la ENIGH 2024</dd></div></dl>') % (
        pesos(C['gasto_nacional']['valor']), p1(filas[0]['pct']['valor']), p1(orden[0]['alimentos']['valor']), orden[0]['entidad'],
        pesos(C['muestra']['hogares']))
    cols = ['alimentos', 'transporte', 'educacion', 'vivienda', 'personales', 'limpieza', 'vestido', 'salud', 'transferencias']
    th = ''.join('<th scope="col">%s</th>' % esc(x) for x in ['Entidad', 'Gasto mensual'] + [CORTO[c] for c in cols])
    tb = ''.join('<tr><th scope="row">%s</th><td>$%s</td>%s</tr>' % (
        esc(e['entidad']), pesos(e['gasto']['valor']),
        ''.join('<td>%s%s</td>' % (p1(e[c]['valor']), '<sup>†</sup>' if e[c]['precision'] != 'alta' else '') for c in cols)) for e in ent)
    TABLA = ('<details class="pub-tabla"><summary>Ver las 32 entidades: gasto mensual y distribución por rubro (%)</summary>'
             '<div class="pub-tw"><table><thead><tr>' + th + '</tr></thead><tbody>' + tb + '</tbody></table></div>'
             '<p class="pub-fig-note"><sup>†</sup> Precisión moderada (coeficiente de variación de 15 % a 30 %): usar con cautela.</p></details>')
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(['entidad', 'clave_inegi', 'hogares_muestra', 'gasto_monetario_mensual', 'gasto_ee'] +
               sum([[c + '_pct', c + '_ic95_inf', c + '_ic95_sup', c + '_cv'] for c in cols], []))
    for e in ent:
        w.writerow([e['entidad'], e['cve'], e['n'], round(e['gasto']['valor'], 2), round(e['gasto']['ee'], 2)] +
                   sum([[round(e[c]['valor'], 3), round(e[c]['ic95'][0], 3), round(e[c]['ic95'][1], 3), round(e[c]['cv'], 2)] for c in cols], []))
    conc = C['conciliacion']
    metodo = ('<p>Las cifras son estimaciones de Sin Sesgo a partir de los microdatos de la ENIGH 2024 (tabla de concentrado por hogar, %s hogares en '
              'muestra), descargados del sitio de INEGI. Se usa el <i>gasto corriente monetario</i> trimestral y sus nueve grandes rubros, '
              'expresados al mes (entre 3), como en el comunicado oficial. Las proporciones por rubro son razones de totales ponderados con el factor de expansión.</p>'
              '<p>La precisión se calculó con el diseño muestral de la encuesta (estratos y unidades primarias de muestreo) por linealización de Taylor. '
              'Las comparaciones entre entidades que el texto destaca se comprobaron con pruebas de diferencia al 95 %%; cuando dos entidades no se '
              'distinguen estadísticamente se presentan juntas.</p>'
              '<p>Conciliación: el procesamiento reproduce exactamente %d de %d cifras publicadas por INEGI en el comunicado 112/25 (gasto monetario nacional, '
              'sus nueve rubros, dos porcentajes, el ingreso corriente nacional y el de cuatro entidades). El código y la conciliación están disponibles a solicitud.</p>') % (
        num(C['muestra']['hogares']), conc['coinciden'], conc['total'])
    return {'cifras': CIFRAS, 'marcadores': {'TABLA': TABLA}, 'metodo': metodo,
            'archivos': [('gasto-hogares-por-entidad-2024.csv', buf.getvalue())],
            'descargas': [('gasto-hogares-por-entidad-2024.csv', 'Gasto por entidad y rubro (CSV)', '32 entidades · estimación, IC 95 % y CV')]}
