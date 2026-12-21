"""«¿Quién compra por internet en México?» (ENDUTIH 2025) — gráficas y bloques.

Todas las cifras vienen de datos.json (procesamiento/procesar.py → construir_datos.py). Nada se escribe a mano.
"""
import csv
import io
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
from pubkit import num, figura, hallazgos, referencias  # noqa: E402
from vizkit import (cartograma, columnas, cuadriculas, barras, figura_ed, social_ed, titulo_plano,  # noqa: E402
                    CALIDOS, FRIOS, CIELO, MINERAL, OCRE, SALVIA, CORAL_D)

CORTO = {'Ropa, accesorios y artículos de uso personal': 'Ropa y accesorios', 'Higiene personal, belleza y cosméticos': 'Higiene y belleza',
         'Desconfía de la seguridad del pago o sus datos': 'Desconfía del pago', 'Desconfía de la calidad del producto': 'Desconfía del producto',
         'No tiene tarjeta ni banca en línea': 'Sin tarjeta ni banca', 'No le interesa o no lo necesita': 'No le interesa',
         'Prefiere comprar en persona': 'Prefiere en persona', 'Celulares o accesorios': 'Celulares', 'Transporte por plataforma': 'Transporte por app',
         'Artículos para el hogar': 'Hogar', 'Alimentos y bebidas': 'Alimentos y bebidas', 'Entradas a eventos': 'Eventos',
         'Artículos de salud': 'Salud', 'Aparatos electrónicos': 'Electrónicos'}


def p1(v):
    return '%.1f' % v


NUMERO, TEMA = '06', 'Compras por internet · 2025'
FUENTE = 'INEGI, ENDUTIH 2025. Estimaciones de Sin Sesgo'


def construir(ctx):
    D, geo = ctx['datos'], ctx['geo']['entidades']
    C = D['cifras']
    ent = D['entidades']
    REF = referencias(D['fuentes'])
    fs = lambda *ids: [(REF[i], '#fuente-' + i) for i in ids]
    figs, sociales, n = {}, [], [0]
    nac = C['compra']['valor']
    val = {e['code']: e['compra']['valor'] for e in ent}
    nom = {e['code']: e['entidad'] for e in ent}
    ic = {e['code']: 'IC 95 %%: %s–%s' % (p1(e['compra']['ic95'][0]), p1(e['compra']['ic95'][1])) for e in ent}
    sup = C['grupo_superior']['codigos']

    def add(fid, titulo, sub, dibujar, ids, tabla, nota=None, metodo=None, sub_redes=None):
        n[0] += 1
        figs[fid] = figura_ed(figura, fid, n[0], titulo, sub, dibujar('ancho', fid + '-a'), dibujar('movil', fid + '-m'), fs(*ids), tabla,
                              [('Gráfica (SVG)', ctx['assets_url'] + fid + '.svg'), ('Lámina para redes (PNG)', ctx['assets_url'] + fid + '-redes.png')], nota, metodo)
        red = dibujar('redes', fid + '-r')
        sociales.append({'id': fid, 'n': n[0], 'titulo': titulo_plano(titulo), 'subtitulo': sub, 'svg': red, 'svg_ancho': red, 'svg_social': red,
                         'svg_descarga': red, 'fuente': FUENTE, 'fuente_larga': ', '.join(REF[i] for i in ids),
                         'social': social_ed(titulo, sub_redes or sub, NUMERO, TEMA)})

    # 1 · cartograma
    cortes = [25, 30, 35, nac, 40, 43, 46]
    colores = CALIDOS + FRIOS
    lab = 'Compras por internet por entidad: %s %% en la Ciudad de México y %s %% en Chiapas; nacional %s %%' % (p1(val['CDMX']), p1(val['CHIS']), p1(nac))

    def cart(modo, uid, oscuro=False):
        notas = [] if oscuro else [
            {'clave': 'CDMX', 'cifra': p1(val['CDMX']) + ' %', 'lineas': ['Ciudad de México', 'y otras cinco entidades que no', 'se distinguen de ella (borde punteado)'] if modo != 'movil' else ['Ciudad de México', 'y cinco más que no se', 'distinguen (borde punteado)']},
            {'clave': 'CHIS', 'cifra': p1(val['CHIS']) + ' %', 'zona': 'sur', 'lineas': ['Chiapas', 'la única que se distingue', 'de todas las demás']}]
        return cartograma(geo, val, nom, modo, cortes=cortes, colores=colores, referencia=nac, ref_txt='Nacional %s' % p1(nac),
                          hallazgo='CHIS', grupo=(sup, ''), notas=notas, leyenda='% que compró en línea', uid=uid, aria=lab, oscuro=oscuro, detalle=ic)
    orden = sorted(ent, key=lambda e: -e['compra']['valor'])
    add('fig-entidades', 'En la capital se compra en línea *más del doble* que en Chiapas',
        'Personas usuarias de internet que compraron en línea en los últimos 12 meses, por entidad, 2025 (%)',
        cart, ['inegi-endutih-micro'],
        [['Entidad', '% que compra', 'IC 95 %', 'CV (%)']] +
        [[e['entidad'], p1(e['compra']['valor']), '%s–%s' % (p1(e['compra']['ic95'][0]), p1(e['compra']['ic95'][1])), p1(e['compra']['cv'])] for e in orden],
        nota='Cada cuadro es una entidad; la posición es aproximada.',
        metodo='Estimaciones de Sin Sesgo con los microdatos de la ENDUTIH 2025, con factor de expansión y diseño muestral (estratos y '
               'unidades primarias de muestreo). Todas tienen precisión alta (coeficiente de variación menor a 15 %). Las seis entidades con borde '
               'punteado no se distinguen estadísticamente entre sí; Chiapas es la única que se distingue de todas las demás (pruebas de '
               'diferencia al 95 %). El intervalo de confianza de cada entidad está en la tabla de datos.',
        sub_redes='Personas usuarias de internet que compraron en línea en los últimos 12 meses (%). Cada cuadro es una entidad.')

    # 2 · edad
    edad_k = ('6 a 17', '18 a 24', '25 a 34', '35 a 44', '45 a 54', '55 a 64', '65 y más')
    ed = C['edad']
    add('fig-edad', 'Comprar en línea alcanza su *máximo entre los 18 y los 34 años*',
        'Personas usuarias de internet que compraron en línea en los últimos 12 meses, por edad en años, 2025 (%)',
        lambda modo, uid: columnas([(k, ed[k]['valor']) for k in edad_k], modo, colores=[OCRE, MINERAL, MINERAL, CIELO, CIELO, CIELO, OCRE],
                                   vmax=66, diana_en=1, uid=uid,
                                   aria='Compras por internet por edad: %s %% entre 18 y 24 años y %s %% a partir de 65' % (p1(ed['18 a 24']['valor']), p1(ed['65 y más']['valor']))),
        ['inegi-endutih-micro'],
        [['Edad', '% que compra', 'IC 95 %', 'CV (%)']] + [[k, p1(ed[k]['valor']), '%s–%s' % (p1(ed[k]['ic95'][0]), p1(ed[k]['ic95'][1])), p1(ed[k]['cv'])] for k in edad_k],
        nota='En ocre, los dos grupos que menos compran.',
        metodo='Diferencias descriptivas entre grupos de edad de la misma población, sin prueba formal entre pares. Intervalos de confianza en la tabla de datos.')

    # 3 · estrato
    est_k = ('Bajo', 'Medio bajo', 'Medio alto', 'Alto')
    est = C['estrato']
    veces = est['Alto']['valor'] / est['Bajo']['valor']
    add('fig-estrato', 'En el estrato alto se compra en línea *casi tres veces más* que en el bajo',
        'Personas usuarias de internet que compraron en línea en los últimos 12 meses, por estrato socioeconómico de la vivienda, 2025 (%)',
        lambda modo, uid: cuadriculas([(k, est[k]['valor']) for k in est_k], modo, colores=[CORAL_D, OCRE, SALVIA, MINERAL],
                                      factor=('%s×' % p1(veces), 'compra en línea el estrato alto respecto del bajo'), uid=uid,
                                      aria='Compras por internet por estrato: %s %% en el bajo y %s %% en el alto' % (p1(est['Bajo']['valor']), p1(est['Alto']['valor']))),
        ['inegi-endutih-micro'],
        [['Estrato', '% que compra', 'IC 95 %', 'CV (%)']] + [[k, p1(est[k]['valor']), '%s–%s' % (p1(est[k]['ic95'][0]), p1(est[k]['ic95'][1])), p1(est[k]['cv'])] for k in est_k],
        nota='Cada cuadrícula representa 100 personas usuarias de internet.',
        metodo='Estrato socioeconómico de la vivienda definido por el INEGI en el diseño muestral. Las celdas se redondean al entero; la cifra escrita es la estimación.')

    # 4 · productos
    prods = C['productos']['filas'][:10]
    add('fig-productos', '*Tres de cada cuatro* compradores en línea adquirieron ropa o accesorios',
        'Quienes compraron en línea en los últimos 12 meses: porcentaje que adquirió cada tipo de producto o servicio, 2025',
        lambda modo, uid: barras([(CORTO.get(x['nombre'], x['nombre']), x['valor']) for x in prods], modo, colores=[CORAL_D] + [CIELO] * (len(prods) - 1),
                                 vmax=82, diana_en=0, uid=uid, aria='Productos comprados por internet: %s %s %%' % (prods[0]['nombre'], p1(prods[0]['valor']))),
        ['inegi-endutih-micro', 'inegi-endutih-rr'],
        [['Producto o servicio', '% de compradores', 'CV (%)']] + [[x['nombre'], p1(x['valor']), p1(x['cv'])] for x in C['productos']['filas']],
        nota='Respuesta múltiple: los porcentajes no suman 100.')

    # 5 · razones
    raz = C['razones']['filas']
    nosabe = next(i for i, x in enumerate(raz) if x['nombre'] == 'No sabe cómo hacerlo')
    cols = [MINERAL if i == 0 else CORAL_D if i == nosabe else CIELO for i in range(len(raz))]
    add('fig-razones', 'Quien no compra en línea *prefiere hacerlo en persona*',
        'Personas usuarias de internet que no compraron en línea en los últimos 12 meses: razones, 2025 (%)',
        lambda modo, uid: barras([(CORTO.get(x['nombre'], x['nombre']), x['valor']) for x in raz], modo, colores=cols, vmax=40, diana_en=nosabe,
                                 notas={CORTO.get(raz[nosabe]['nombre'], raz[nosabe]['nombre']): 'Una barrera de experiencia, no de conexión'},
                                 uid=uid, aria='Razones para no comprar por internet: %s %s %%' % (raz[0]['nombre'], p1(raz[0]['valor']))),
        ['inegi-endutih-micro'],
        [['Razón', '% de usuarios que no compran', 'CV (%)']] + [[x['nombre'], p1(x['valor']), p1(x['cv'])] for x in raz],
        nota='Respuesta múltiple.')

    figs['HERO'] = '<div class="v-w">%s</div><div class="v-m">%s</div>' % (cart('movil', 'hero-a', True), cart('movil', 'hero-m', True))
    figs['HERO_PORTADA'] = cart('movil', 'portada-006', True)
    figs['HERO_BIBLIOTECA'] = cart('movil', 'bib-006', False).replace(' data-vk-hero', '')
    figs['HALLAZGOS'] = hallazgos([
        (p1(nac) + ' %', 'de las personas usuarias de internet compró en línea en el último año; en la Ciudad de México, %s %%, y en Chiapas, %s %%.' % (
            p1(val['CDMX']), p1(val['CHIS'])), 'fig-entidades', 'Ver gráfica 1'),
        (p1(ed['18 a 24']['valor']) + ' %', 'de quienes tienen entre 18 y 24 años compra por internet, frente a %s %% de quienes tienen 65 o más.' % p1(ed['65 y más']['valor']),
         'fig-edad', 'Ver gráfica 2'),
        (p1(raz[nosabe]['valor']) + ' %', 'de quienes usan internet y no compran en línea dice que no sabe cómo hacerlo.', 'fig-razones', 'Ver gráfica 5'),
    ])
    return figs, sociales


def bloques(ctx):
    D = ctx['datos']
    C = D['cifras']
    orden = sorted(D['entidades'], key=lambda e: -e['compra']['valor'])
    CIFRAS = ('<dl class="pub-stats">'
              '<div><dt>%s %%</dt><dd>De las personas usuarias de internet compró en línea en 12 meses</dd></div>'
              '<div><dt>%s %%</dt><dd>En el estrato alto; %s %% en el bajo</dd></div></dl>'
              '<p class="pub-hero-src">Fuente: ENDUTIH 2025, INEGI. Estimaciones de Sin Sesgo.</p>') % (
        p1(C['compra']['valor']), p1(C['estrato']['Alto']['valor']), p1(C['estrato']['Bajo']['valor']))
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(['entidad', 'clave_inegi', 'personas_muestra', 'compra_pct_usuarios', 'compra_ic95_inf', 'compra_ic95_sup', 'compra_cv',
                'usuarios_internet_pct', 'usuarios_cv'])
    for e in sorted(D['entidades'], key=lambda e: e['entidad']):
        w.writerow([e['entidad'], e['cve'], e['n'], round(e['compra']['valor'], 3), round(e['compra']['ic95'][0], 3), round(e['compra']['ic95'][1], 3),
                    round(e['compra']['cv'], 2), round(e['usuarios']['valor'], 3), round(e['usuarios']['cv'], 2)])
    conc = C['conciliacion']
    metodo = ('<p>Las cifras son estimaciones de Sin Sesgo con los microdatos (datos abiertos) de la ENDUTIH 2025 del INEGI: la tabla de personas '
              'seleccionadas de 6 años y más, con %s personas en muestra. Se considera usuaria de internet a quien lo usó en los tres meses previos a la '
              'entrevista; la compra por internet se refiere a los 12 meses previos y se calcula entre las personas usuarias.</p>'
              '<p>Las estimaciones usan el factor de expansión y el diseño de la encuesta (estratos y unidades primarias de muestreo) para calcular '
              'errores estándar por linealización de Taylor. Las comparaciones entre entidades se comprobaron con pruebas de diferencia al 95 %%: '
              'cuando la muestra no distingue a dos entidades, el texto las presenta juntas. Las diferencias por sexo, edad y estrato se describen '
              'sin prueba formal entre grupos de la misma población.</p>'
              '<p>Conciliación: el procesamiento reproduce exactamente %d de %d cifras publicadas por INEGI en el comunicado 32/26 y el reporte de '
              'resultados 19/26 (usuarios de internet nacional, urbano, rural y en cinco entidades; compras; productos y brechas urbano-rurales).</p>') % (
        num(C['muestra']['personas']), conc['coinciden'], conc['total'])
    return {'cifras': CIFRAS, 'marcadores': {}, 'metodo': metodo,
            'archivos': [('compras-por-internet-por-entidad-2025.csv', buf.getvalue())],
            'descargas': [('compras-por-internet-por-entidad-2025.csv', 'Compras por internet por entidad (CSV)', '32 entidades · estimación, IC 95 % y CV')]}
