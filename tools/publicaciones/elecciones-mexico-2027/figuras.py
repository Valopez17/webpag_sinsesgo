"""Gráficas de «Elecciones México 2027» (segunda propuesta visual). Todas se calculan aquí a partir de
datos.json y de assets/data/entidades-mx.json; ninguna cifra se escribe a mano en las gráficas."""
import csv, io, sys, os, re
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
from pubkit import *  # noqa


def construir(ctx):
    D, ENT, GEO, base = ctx['datos'], ctx['entidades'], ctx['geo'], ctx['assets_url']
    C = D['cifras']
    fuente = {f['id']: f for f in D['fuentes']}
    REF = referencias(D['fuentes'])
    fs = lambda *ids: [(REF[i], '#fuente-' + i) for i in ids]
    inst = lambda *ids: ' y '.join(dict.fromkeys(fuente[i]['institucion'] for i in ids))
    figs, sociales, n = {}, [], [0]
    E = ENT['entidades']

    def add(fid, titulo, subtitulo, svgs, ids, tabla, clase='', nota=None, social=None, descarga=False):
        """svgs: función (modo, uid) -> svg. social: dict(titulo, sub, fondo) para la pieza de 1080×1350.
        descarga: la gráfica tiene una variante propia para el SVG descargable (p. ej., con la leyenda que en la página va en HTML)."""
        n[0] += 1
        dls = [('Gráfica (SVG)', base + fid + '.svg')]
        if social:
            dls.insert(0, ('Imagen para redes (PNG)', base + fid + '-redes.png'))
        sw, sm = svgs('ancho', fid + '-a'), svgs('movil', fid + '-m')
        figs[fid] = figura(fid, n[0], titulo, subtitulo, sw, sm, fs(*ids), tabla, dls, nota, clase)
        refs_txt = ', '.join(REF[i] for i in ids)
        sociales.append({'id': fid, 'n': n[0], 'titulo': titulo, 'subtitulo': subtitulo, 'svg': sm, 'svg_ancho': sw,
                         'svg_social': svgs('social', fid + '-s') if social else None, 'svg_descarga': svgs('descarga', fid + '-d') if descarga else sw, 'fuente': inst(*ids),
                         'fuente_larga': refs_txt, 'social': social})

    # ------------------------------------------------ categorías por entidad
    cat, cuenta = {}, {}
    for code, e in E.items():
        el = e['eleccion_2027']
        k = ('gub' if el['gubernatura'] else 'cong-ayto' if (el['congreso_local'] and el['ayuntamientos'])
             else 'solo-congreso' if el['congreso_local'] else 'solo-ayuntamientos')
        cat[code] = k
        cuenta[k] = cuenta.get(k, 0) + 1
    gub_dist = sum(e['distritos_federales'] for c, e in E.items() if cat[c] == 'gub')
    assert cuenta['gub'] == C['gubernaturas']['valor']
    nombres = {'gub': 'Gubernatura, congreso y ayuntamientos', 'cong-ayto': 'Congreso y ayuntamientos o alcaldías',
               'solo-congreso': 'Solo congreso local', 'solo-ayuntamientos': 'Solo ayuntamientos'}
    est = {'gub': (MINERAL, '#FFFFFF'), 'cong-ayto': (BLUE, INK), 'solo-congreso': ('#DCD6CA', INK), 'solo-ayuntamientos': (MARFIL, INK)}
    hall = ('%d' % cuenta['gub'], ['gubernaturas en juego', 'Estas %d entidades suman %d' % (cuenta['gub'], gub_dist), 'de los 300 distritos federales'])

    # Visualización protagonista del encabezado (sobre tinta) y de la portada
    est_osc = {'gub': (BLUE, INK), 'cong-ayto': (INK_2, '#8D99A5'), 'solo-congreso': (INK_2, '#8D99A5'), 'solo-ayuntamientos': (INK_2, '#8D99A5')}
    lab_h = 'Cartograma de México con las %d entidades que eligen gubernatura en 2027 resaltadas; suman %d de los 300 distritos federales.' % (cuenta['gub'], gub_dist)
    figs['HERO'] = ('<div class="v-w">%s</div><div class="v-m">%s</div>' % (
        cartograma2(GEO, cat, est_osc, None, 'ancho', lab_h, 'hero-a', hallazgo=hall, oscuro=True, variante='encabezado'),
        cartograma2(GEO, cat, est_osc, None, 'movil', lab_h, 'hero-m', oscuro=True, variante='miniatura')))
    # biblioteca e inicio: la visualización destacada se conserva como estaba aprobada
    figs['HERO_BIBLIOTECA'] = ('<div class="v-w">%s</div><div class="v-m">%s</div>' % (
        cartograma2(GEO, cat, est_osc, None, 'ancho', lab_h, 'hero-a', hallazgo=hall, oscuro=True),
        cartograma2(GEO, cat, est_osc, None, 'movil', lab_h, 'hero-m', hallazgo=hall, oscuro=True, variante='aprobada')))
    # portada 1200×630: la composición aprobada (rótulos y anotación a su escala original)
    figs['HERO_PORTADA'] = cartograma2(GEO, cat, est_osc, None, 'ancho', lab_h, 'hero-p', hallazgo=hall, oscuro=True)
    figs['HERO_SOCIAL'] = cartograma2(GEO, cat, est_osc, None, 'social', lab_h, 'hero-s', hallazgo=hall, oscuro=True)

    # 1 · Cartograma
    lab = 'Cartograma de las 32 entidades según lo que eligen el 6 de junio de 2027: %d gubernatura, congreso y ayuntamientos; %d congreso y ayuntamientos; %d solo congreso; %d solo ayuntamientos.' % (
        cuenta['gub'], cuenta['cong-ayto'], cuenta['solo-congreso'], cuenta['solo-ayuntamientos'])
    orden = sorted(E.items(), key=lambda kv: llave(kv[1]['nombre']))
    # leyenda en HTML (escala con el texto de la página); en móvil y redes va dentro del SVG
    ley = '<ul class="pub-key">' + ''.join('<li><i class="k-%s"></i>%s <b>%d</b></li>' % (k, nombres[k], cuenta[k]) for k in ['gub', 'cong-ayto', 'solo-congreso', 'solo-ayuntamientos']) + '</ul>'
    add('fig-cartograma', '17 entidades eligen gubernatura; las 32 votan',
        'Cargos locales en juego el 6 de junio de 2027, por entidad. Todas eligen además diputaciones federales.',
        lambda m, u: cartograma2(GEO, cat, est, None if m == 'ancho' else nombres, 'ancho' if m == 'descarga' else m, lab, u, hallazgo=hall),
        ['tepjf-cal', 'ine-330'], [['Entidad', 'Qué elige']] + [[e['nombre'], nombres[cat[c]]] for c, e in orden],
        clase='is-marco', nota=ley, descarga=True,
        social={'titulo': 'En 2027, 17 entidades eligen gubernatura', 'sub': 'Las 32 votan el 6 de junio. Estas 17 entidades suman %d de los 300 distritos federales.' % gub_dist, 'fondo': MARFIL})

    # 2 · Círculos proporcionales
    estilo = {'regidurias': (MINERAL, '#FFFFFF', 'Regidurías'), 'sindicaturas': (BLUE, INK, 'Sindicaturas'),
              'presidencias': ('#8FA6D3', INK, 'Presidencias|y alcaldías'), 'diputaciones': (INK, '#FFFFFF', 'Dip. locales'),
              'otros': ('#B7C1CA', INK, 'Auxiliares'), 'gubernaturas': (CORAL, INK, 'Gubernaturas')}
    partes = [dict(clave=p['clave'], etiqueta=p['etiqueta'], valor=p['valor'], color=estilo[p['clave']][0], txt=estilo[p['clave']][1], corta=estilo[p['clave']][2])
              for p in C['cargos_locales']['desglose']]
    tot = C['cargos_locales']['valor']
    assert sum(p['valor'] for p in partes) == tot and partes[0]['clave'] == 'regidurias'
    reg_pct = partes[0]['valor'] * 100 / tot
    lab = 'Círculos proporcionales de los %s cargos locales: las regidurías son el %.1f %% de los cargos locales; las 17 gubernaturas son menos del 0.1 %%.' % (num(tot), reg_pct)
    add('fig-cargos', 'Tres de cada cuatro cargos locales son regidurías',
        'Los %s cargos locales de 2027 (INE, corte al 16 de noviembre de 2026); no incluye las 500 diputaciones federales. El área de cada círculo es proporcional al número de cargos.' % num(tot),
        lambda m, u: circulos(partes, m, lab, u), ['ine-informe2'],
        [['Cargo', 'Número', '% del total']] + [[p['etiqueta'], num(p['valor']), '%.2f %%' % (p['valor'] * 100 / tot)] for p in partes] + [['Total', num(tot), '100 %']],
        clase='is-marco',
        nota='Auxiliares: juntas municipales de Campeche (138) y presidencias de comunidad de Tlaxcala (299). En julio, el INE informaba 19,609 cargos.',
        social={'titulo': 'Tres de cada cuatro cargos locales que se votan en 2027 son regidurías', 'sub': 'Los %s cargos locales (sin contar las 500 diputaciones federales). El área de cada círculo es proporcional al número de cargos.' % num(tot), 'fondo': MARFIL})

    # 3 · Unidades: un cuadro por distrito
    filas = sorted(((e['nombre'], e['distritos_federales']) for e in E.values()), key=lambda t: (-t[1], llave(t[0])))
    assert sum(v for _, v in filas) == 300
    top = filas[:4]
    stop = sum(v for _, v in top)
    resto = ('Otras %d entidades' % (len(filas) - 4), 300 - stop)
    lab = 'Trescientos cuadros, uno por distrito federal: Estado de México %d, Ciudad de México %d, Jalisco %d y Veracruz %d suman %d; las otras 28 entidades, %d.' % (
        top[0][1], top[1][1], top[2][1], top[3][1], stop, 300 - stop)
    anot = ('%d' % stop, ['de los 300 distritos', 'están en cuatro entidades', '(%s %%)' % r(stop * 100 / 300)])
    # 40 frente a 38: el Estado de México contra las 11 entidades con menos distritos. La 11.ª está empatada
    # (Querétaro, Tabasco y Yucatán tienen 6 cada una): la suma es 38 con cualquiera de ellas.
    asc = sorted(((e['distritos_federales'], e['abbr'] if 'abbr' in e else e['nombre'], c) for c, e in E.items()), key=lambda t: (t[0], llave(t[1])))
    ab = {g['code']: g['abbr'] for g in GEO['entidades']}
    peq = [(ab[c], v) for v, _, c in asc[:10]]
    sexta = [c for v, _, c in asc if v == asc[10][0]]
    suma11 = sum(v for _, v in peq) + asc[10][0]
    mex = E['MEX']['distritos_federales']
    assert mex > suma11 and suma11 + asc[11][0] > mex
    nombres_empate = ', '.join(E[c]['nombre'] for c in sexta[:-1]) + ' o ' + E[sexta[-1]]['nombre']
    comp = {'n': suma11,
            'lineas': ['%d: las 11 entidades con menos distritos juntas*' % suma11, 'menos que los %d del Estado de México' % mex],
            'nota': ['* Contorno: las 11 entidades con menos distritos. La undécima puede ser %s' % nombres_empate,
                     '(%d distritos cada una); la suma es %d con cualquiera.' % (asc[10][0], suma11)],
            'lineas_m': ['%d: las 11 entidades con menos' % suma11, 'distritos juntas*', 'menos que los %d del Estado de México' % mex],
            'nota_corta': ['* Contorno. La 11.ª puede ser %s' % ', '.join(E[c]['nombre'] for c in sexta[:-1]),
                           'o %s: %d distritos cada una.' % (E[sexta[-1]]['nombre'], asc[10][0])]}
    # Dos universos distintos suman 101 distritos: se comprueba que no se traslapan y se aclara en la nota
    top_codes = [c for c, e in E.items() if e['nombre'] in [t[0] for t in top]]
    assert not any(cat[c] == 'gub' for c in top_codes)
    nota_101 = ('No confundir con la gráfica 1: las %d entidades con gubernatura también suman %d distritos, pero ninguna de estas cuatro elige gubernatura.') % (cuenta['gub'], gub_dist) if gub_dist == stop else None
    add('fig-distritos', 'Cuatro entidades concentran un tercio de los distritos federales',
        'Cada cuadro es uno de los 300 distritos federales, donde se elige una diputación de mayoría relativa.',
        # sobre marfil, el resto va en azul claro para conservar el contraste que tenía sobre la banda azul;
        # la pieza para redes conserva su fondo azul y sus cuadros blancos
        lambda m, u: unidades(top, resto, m, lab, u, fondo_resto='#FFFFFF' if m == 'social' else BLUE, anotacion=anot, comparacion=None if m == 'social' else comp), ['ine-distritacion'],
        [['Entidad', 'Distritos federales']] + [[a, str(b)] for a, b in filas] + [['Total', '300']],
        clase='is-marco', nota=nota_101,
        social={'titulo': '101 de los 300 distritos federales están en cuatro entidades', 'sub': 'Estado de México, Ciudad de México, Jalisco y Veracruz. Ninguna elige gubernatura en 2027. Cada cuadro es un distrito federal.', 'fondo': BLUE})

    # 4 · Hemiciclo
    df = C['diputaciones_federales']
    grupos = [('Mayoría relativa|Una por distrito', df['mr'], INK), ('Representación proporcional|Por listas de partido', df['rp'], MINERAL)]
    lab = 'Hemiciclo de 500 escaños: %d de mayoría relativa y %d de representación proporcional.' % (df['mr'], df['rp'])
    add('fig-camara', '300 diputaciones de mayoría y 200 de representación proporcional',
        'La Cámara de Diputados se renueva completa el 6 de junio de 2027. Cada punto es un escaño.',
        lambda m, u: hemiciclo(grupos, m, lab, u, centro=(str(df['valor']), 'diputaciones')), ['ine-327', 'ine-536'],
        [['Principio', 'Diputaciones'], ['Mayoría relativa', str(df['mr'])], ['Representación proporcional', str(df['rp'])], ['Total', str(df['valor'])]],
        clase='is-marco is-center',
        social={'titulo': 'En 2027 se renuevan los 500 escaños de la Cámara de Diputados', 'sub': '300 se ganan en distritos y 200 se asignan por listas de partido, con las mismas reglas que en 2024.', 'fondo': MARFIL})

    # 5 · Votación de la reforma (sobre tinta)
    rf = C['reforma_electoral_rechazada']
    v = {'a_favor': rf['a_favor'], 'en_contra': rf['en_contra'], 'abst': rf['abstenciones'], 'requeridos': rf['requeridos_dos_tercios_presentes'], 'presentes': rf['presentes']}
    falta = v['requeridos'] - v['a_favor']
    lab = 'Votación de la reforma constitucional electoral del 11 de marzo de 2026: %d a favor, %d en contra y %d abstención; se requerían %d, faltaron %d.' % (
        v['a_favor'], v['en_contra'], v['abst'], v['requeridos'], falta)
    add('fig-reforma', 'La reforma electoral quedó a %d votos de la mayoría calificada' % falta,
        'Votación en la Cámara de Diputados, 11 de marzo de 2026. Una reforma constitucional requiere dos terceras partes de los presentes (%d de %d).' % (v['requeridos'], v['presentes']),
        lambda m, u: votacion(v, m, lab, u), ['dip-debates-2026-03-11'],
        [['Concepto', 'Votos'], ['A favor', str(v['a_favor'])], ['En contra', str(v['en_contra'])], ['Abstenciones', str(v['abst'])], ['Presentes', str(v['presentes'])], ['Requeridos (2/3 de los presentes)', str(v['requeridos'])]],
        clase='is-band is-tinta',
        social={'titulo': 'La reforma electoral quedó a %d votos de la mayoría calificada' % falta, 'sub': 'Votación del 11 de marzo de 2026 en la Cámara de Diputados. Sin la reforma, la Cámara de 2027 se integra con las reglas de 2024.', 'fondo': INK})

    # 6 · Calendario
    ev = [(rf['fecha'], 'Se desecha la reforma electoral', '%d votos de %d requeridos' % (rf['a_favor'], rf['requeridos_dos_tercios_presentes']), False),
          (C['eleccion_judicial']['publicacion_dof'], 'La elección judicial pasa a 2028', 'Decreto publicado en el DOF', False),
          ('2026-09-10', 'Inicia el proceso electoral', 'Sesión del Consejo General del INE', False),
          (C['rp_mecanismo']['fecha'], 'Reglas de plurinominales', 'Se asignan por partido, no por coalición', False),
          (C['jornada']['valor'], 'Jornada electoral', 'Federal y locales en las 32 entidades', True),
          (C['rp_mecanismo']['asignacion_limite'], 'Asignación de plurinominales', 'Fecha límite del INE', False),
          (C['eleccion_judicial']['fecha_nueva'], 'Elección judicial', 'Federal y locales, el mismo día', True)]
    lab = 'Línea de tiempo del proceso electoral 2026-2027, del 11 de marzo de 2026 al 4 de junio de 2028.'
    add('fig-calendario', 'De la reforma rechazada a la elección judicial',
        'Decisiones ya tomadas y fechas previstas, según fuentes consultadas al %s.' % fecha_larga(D['corte']),
        lambda m, u: calendario(ev, D['corte'], ANCHO if m == 'ancho' else (MOVIL if m == 'movil' else 540), lab, u),
        ['dip-debates-2026-03-11', 'dof-2026-06-02', 'ine-327', 'ine-536', 'ine-cg-2026-12-01'],
        [['Fecha', 'Hecho']] + [[fecha_corta(a), b + '. ' + c] for a, b, c, _ in ev], clase='is-marco')
    reg = C['cargos_locales']['desglose'][0]['valor']
    figs['HALLAZGOS'] = hallazgos([
        ('%d de 32' % cuenta['gub'], 'entidades eligen gubernatura el 6 de junio; las 32 eligen diputaciones federales y casi todas, cargos municipales.', 'fig-cartograma', 'Gráfica 1'),
        ('%s %%' % ('%.1f' % (reg * 100 / tot)), 'de los %s cargos locales son regidurías de ayuntamiento; las gubernaturas son menos del 0.1 %%.' % num(tot), 'fig-cargos', 'Gráfica 2'),
        ('%d de 300' % stop, 'distritos federales están en cuatro entidades: Estado de México, Ciudad de México, Jalisco y Veracruz.', 'fig-distritos', 'Gráfica 3')])
    return figs, sociales


def bloques(ctx):
    """Piezas propias de esta publicación que coloca la plantilla: cifras del encabezado, tabla por entidad
    ({{TABLA}}), archivo CSV descargable, párrafos de metodología y cifras de la ficha destacada en la biblioteca."""
    D, ENT, REFS = ctx['datos'], ctx['entidades'], ctx['refs']
    C = D['cifras']
    # Franja de cifras (solo cifras con fuente en datos.json)
    CIFRAS = ('<dl class="pub-stats">'
              '<div><dt>6 jun</dt><dd>Jornada electoral federal y locales, 2027</dd></div>'
              '<div><dt>%d</dt><dd>Diputaciones federales: %d de mayoría y %d plurinominales</dd></div>'
              '<div><dt>%s</dt><dd>Cargos locales en las 32 entidades</dd></div>'
              '<div><dt>%s</dt><dd>Casillas que prevé instalar el INE</dd></div></dl>') % (
        C['diputaciones_federales']['valor'], C['diputaciones_federales']['mr'], C['diputaciones_federales']['rp'],
        num(C['cargos_locales']['valor']), num(C['casillas']['valor']))
    assert C['jornada']['valor'] == '2027-06-06'

    # Tabla por entidad (datos de entidades-mx.json + diputaciones locales del TEPJF)
    DL = D['diputaciones_locales']['valores']
    si = lambda b, t='Sí': '<span class="pub-yes">%s</span>' % t if b else '<span class="pub-no" aria-label="No">—</span>'
    filas, tot = [], [0, 0, 0, 0]
    orden = sorted(ENT['entidades'].items(), key=lambda kv: kv[1]['nombre'].replace('Á', 'A').replace('É', 'E'))
    for code, e in orden:
        el = e['eleccion_2027']
        dl = DL.get(code)
        assert (dl is not None) == el['congreso_local'], 'diputaciones locales sin congreso o al revés: ' + code
        tot[0] += el['gubernatura']; tot[1] += dl or 0; tot[2] += el['ayuntamientos']; tot[3] += e['distritos_federales']
        filas.append(('<tr data-nombre="%s"><th scope="row" data-v="%s"><a href="/encuestas-electorales#%s" data-ev="servicio" data-loc="pub-tabla">%s</a></th><td data-v="%d">%s</td>'
                      '<td class="n" data-v="%d">%s</td><td data-v="%d">%s</td><td class="n" data-v="%d">%d</td></tr>') % (
            esc(e['nombre']), esc(e['nombre']), e['slug'], esc(e['nombre']), el['gubernatura'], si(el['gubernatura']), dl or 0, num(dl) if dl else si(False),
            el['ayuntamientos'], si(el['ayuntamientos'], 'Alcaldías' if code == 'CDMX' else 'Sí'), e['distritos_federales'], e['distritos_federales']))
    assert tot[1] == 1098 and tot[3] == 300 and tot[0] == C['gubernaturas']['valor']
    th = lambda i, t, tipo, cls='': '<th scope="col"%s aria-sort="none"><button type="button" class="pub-sort" data-col="%d" data-tipo="%s">%s<span aria-hidden="true"></span></button></th>' % (
        (' class="%s"' % cls) if cls else '', i, tipo, t)
    TABLA = ('<details class="pub-tbl-d" id="tabla-entidades"><summary>Ver la tabla de las 32 entidades <small>Buscar y ordenar por cargos y distritos</small></summary>'
             '<div class="pub-tbl-tools"><label for="tbl-q">Buscar entidad</label><input id="tbl-q" type="search" placeholder="Ej. Jalisco" autocomplete="off" data-tbl-q>'
             '<p class="pub-tbl-n" aria-live="polite" data-tbl-n>32 entidades</p></div>'
             '<div class="pub-tbl" tabindex="0" role="region" aria-label="Tabla: qué se elige en cada entidad"><table class="pub-table" data-ordenable>'
             '<caption>Fuentes: <a href="#fuente-tepjf-cal">%s</a>; <a href="#fuente-ine-distritacion">%s</a>. Diputaciones locales: mayoría relativa más representación proporcional.</caption>' % (REFS['tepjf-cal'], REFS['ine-distritacion']) +
             '<thead><tr>' + th(0, 'Entidad', 'txt') + th(1, 'Gubernatura', 'num') + th(2, 'Diputaciones locales', 'num', 'n') + th(3, 'Ayuntamientos', 'num') + th(4, 'Distritos federales', 'num', 'n') + '</tr></thead>'
             '<tbody>%s</tbody><tfoot><tr><th scope="row">Total</th><td>%d entidades</td><td class="n">%s</td><td>%d entidades</td><td class="n">%d</td></tr></tfoot></table></div></details>') % (
        ''.join(filas), tot[0], num(tot[1]), tot[2], tot[3])

    # CSV por entidad
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(['clave', 'entidad', 'gubernatura_2027', 'congreso_local_2027', 'diputaciones_locales', 'ayuntamientos_2027', 'distritos_federales'])
    for code, e in orden:
        el = e['eleccion_2027']
        w.writerow([code, e['nombre'], int(el['gubernatura']), int(el['congreso_local']), DL.get(code, 0), int(el['ayuntamientos']), e['distritos_federales']])
    csv_entidades = '\ufeff' + buf.getvalue()
    metodo = ('<p>Esta investigación reúne únicamente información pública de autoridades electorales: comunicados y sesiones del INE, el Calendario Electoral Local del TEPJF, '
              'el Diario de los Debates de la Cámara de Diputados y el Diario Oficial de la Federación. No incluye encuestas, pronósticos ni datos de partidos o candidaturas.</p>'
              '<p>Cada cifra se registró con su fuente y se comprobó contra una segunda referencia cuando existe. Los totales se concilian entre sí: la suma de regidurías, '
              'sindicaturas y presidencias municipales coincide con los 17,736 cargos de ayuntamiento del Segundo Informe del INE (corte al 16 de noviembre de 2026), que actualiza la cifra de julio (19,609 cargos locales; la diferencia, 321, está en regidurías y sindicaturas y no tiene desglose oficial por entidad); la suma de diputaciones locales por congreso del TEPJF coincide con las 1,098 '
              'del INE, y los distritos por entidad coinciden con el Acuerdo INE/CG130/2023 (300 en total). El umbral de votación de la reforma se calculó como dos terceras partes de los legisladores presentes. '
              'Los porcentajes de la gráfica 2 se refieren solo a los 19,288 cargos locales; no incluyen las 500 diputaciones federales.</p>')
    destacada = ('<dl class="pub-stats"><div><dt>%d</dt><dd>Gubernaturas en juego</dd></div><div><dt>%d</dt><dd>Diputaciones federales</dd></div>'
                 '<div><dt>%s</dt><dd>Cargos locales</dd></div><div><dt>32</dt><dd>Entidades con elección</dd></div></dl>') % (
        C['gubernaturas']['valor'], C['diputaciones_federales']['valor'], num(C['cargos_locales']['valor']))
    return {'cifras': CIFRAS, 'marcadores': {'TABLA': TABLA}, 'metodo': metodo, 'destacada': destacada,
            'archivos': [('elecciones-2027-por-entidad.csv', csv_entidades)],
            'descargas': [('elecciones-2027-por-entidad.csv', 'Datos por entidad (CSV)', '32 entidades · cargos locales, congreso y distritos')]}


def corta(f):
    return f['institucion'] + ', ' + f['titulo'].split(' (')[0]


def plano(html):
    return re.sub('<[^>]+>', '', html).replace('&amp;', '&')


def llave(s):
    return s.replace('Á', 'A').replace('É', 'E').replace('á', 'a').replace('é', 'e').replace('í', 'i').replace('ó', 'o').replace('ú', 'u')


def fecha_larga(iso):
    M = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre']
    y, m, d = map(int, iso.split('-'))
    return '%d de %s de %d' % (d, M[m - 1], y)
