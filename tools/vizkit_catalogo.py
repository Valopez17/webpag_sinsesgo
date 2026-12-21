"""Catálogo visual de vizkit: una página con cada componente, para revisar la biblioteca en escritorio y móvil.

    python3 tools/vizkit_catalogo.py salida.html

Usa DATOS DE EJEMPLO (inventados y marcados como tales); no se publica ni se enlaza desde el sitio."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vizkit as v  # noqa: E402

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main(destino):
    css = open(os.path.join(RAIZ, 'assets/css/styles.css'), encoding='utf-8').read()
    css += open(os.path.join(RAIZ, 'assets/css/publicaciones.css'), encoding='utf-8').read()
    css = css.replace('url(/assets/', 'url(' + 'file://' + RAIZ + '/assets/')
    ents = [('A%02d' % i, 'Entidad %d' % i, 20 + (i * 7.3) % 28) for i in range(1, 33)]
    filas = [{'clave': k, 'etiqueta': n, 'valor': val, 'ic': (val - 2.1, val + 2.1)} for k, n, val in sorted(ents, key=lambda e: -e[2])]
    bloques = [
        ('ranking · 32 entidades en dos columnas, referencia, grupo indistinguible, IC y hallazgo',
         v.ranking(filas, referencia=(34.0, 'Nacional 34.0 %'), grupo=([f['clave'] for f in filas[:4]], 'No se distinguen entre sí'),
                   hallazgo=filas[-1]['clave'], anotaciones={filas[-1]['clave']: 'Anotación directa sobre el dato'}, mostrar_ic=True,
                   compacto=True, columnas=2, acento='violeta', vmax=52)),
        ('brecha · dos grupos por fila', v.brecha([{'clave': str(i), 'etiqueta': 'Categoría %d' % i, 'a': 30 + i * 6, 'b': 22 + i * 3} for i in range(1, 6)],
                                                  'Urbano', 'Rural', hallazgo='5', acento='mineral')),
        ('escalera · gradiente ordenado con factor', v.escalera([('Bajo', 20.0), ('Medio bajo', 33.4), ('Medio alto', 44.3), ('Alto', 58.4)],
                                                                 factor=('2.9×', 'entre el grupo más alto y el más bajo'), acento='petroleo')),
        ('contraste · una proporción partida en dos', v.contraste(('47.7 %', 'Menos de 45 h', .477), ('52.3 %', '45 h o más', .523))),
        ('podio · las tres principales', v.podio([{'titulo': 'Primera', 'valor_txt': '64.6', 'unidad_txt': 'horas por semana', 'proporcion': .62},
                                                  {'titulo': 'Segunda', 'valor_txt': '58.3', 'unidad_txt': 'horas por semana', 'proporcion': .47},
                                                  {'titulo': 'Tercera', 'valor_txt': '57.1', 'unidad_txt': 'horas por semana', 'proporcion': .47}])),
        ('hallazgo · nota tinta', v.hallazgo('18.8 %', 'de todas las jornadas de 60 horas o más correspondió a tres ocupaciones.', .188)),
        ('distribucion · composición con marcador', v.distribucion([('1–19', .105, '#DDE5F2', True), ('20–34', .133, '#C4D7E4', True),
                                                                    ('35–44', .239, '#3458A4', False), ('45–48', .281, '#F3CFC4', True),
                                                                    ('49–59', .13, '#C4553D', False), ('60+', .111, '#9E3A2E', False)],
                                                                   marcador=(.477, '45 h', 'mediana'))),
        ('puntos · x de cada 100', v.puntos([('Grupo 1', 13, '#3458A4'), ('Grupo 2', 18, '#7864B0'), ('Grupo 3', 12, '#397C85')])),
        ('franja_svg · encabezado (oscuro) y pieza social (claro)',
         '<div style="background:#17212B;padding:16px;max-width:520px">%s</div><div style="max-width:620px;margin-top:16px">%s</div>' % (
             v.franja_svg(ents, 34.0, 'Nacional 34.0 %', ['A07', 'A04'], oscuro=True, rotulo=('Título del encabezado', 'unidad, por entidad'), hallazgo='A04'),
             v.franja_svg(ents, 34.0, 'Nacional 34.0 %', ['A07', 'A04'], modo='social', hallazgo='A04', acento='mineral'))),
    ]
    geo = __import__('json').load(open(os.path.join(RAIZ, 'assets/data/mx-entidades.json'), encoding='utf-8'))['entidades']
    vals = {e['code']: 20 + (i * 7.3) % 28 for i, e in enumerate(geo)}
    noms = {e['code']: e['name'] for e in geo}
    bloques = [
        ('cartograma · sistema 2026 (escritorio y móvil)',
         v.cartograma(geo, vals, noms, 'ancho', cortes=[25, 30, 34, 38, 42, 45, 48], colores=v.CALIDOS + v.FRIOS, referencia=38, ref_txt='Referencia 38',
                      hallazgo='CHIS', grupo=(['CDMX', 'NL'], ''), notas=[{'clave': 'CDMX', 'cifra': 'Cifra', 'lineas': ['Nota en el golfo', 'segunda línea']},
                      {'clave': 'CHIS', 'cifra': 'Cifra', 'zona': 'sur', 'lineas': ['Nota sur', 'segunda línea']}], leyenda='Indicador (%)', uid='c1', aria='ejemplo')
         + '<div style="max-width:360px">' + v.cartograma(geo, vals, noms, 'movil', cortes=[25, 30, 34, 38, 42, 45, 48], colores=v.CALIDOS + v.FRIOS,
                      referencia=38, ref_txt='Referencia 38', hallazgo='CHIS', leyenda='Indicador (%)', uid='c2', aria='ejemplo') + '</div>'),
        ('mapa_areas', v.mapa_areas([{'clave': k, 'nombre': n, 'valor': x, 'color': c, 'pie': '$1,000 al mes'} for k, n, x, c in
                                     [('a', 'Primera categoría', 38, v.CORAL_D), ('b', 'Segunda', 20, v.MINERAL), ('c', 'Tercera', 12, v.OCRE),
                                      ('d', 'Cuarta', 10, v.SALVIA), ('e', 'Quinta', 9, v.LAVANDA), ('f', 'Sexta', 7, v.CIELO), ('g', 'Séptima', 4, v.ARENA)]],
                                    'ancho', hallazgo='a', uid='t1', aria='ejemplo')),
        ('barras', v.barras([('Primera', 74), ('Segunda', 51), ('Tercera', 46), ('Cuarta', 38)], 'ancho', colores=[v.CORAL_D, v.CIELO, v.CIELO, v.CIELO],
                            vmax=80, diana_en=0, notas={'Segunda': 'Anotación sobre el dato'}, uid='b1', aria='ejemplo')),
        ('columnas', v.columnas([('A', 15), ('B', 60), ('C', 58), ('D', 47), ('E', 35)], 'ancho', colores=[v.OCRE, v.MINERAL, v.MINERAL, v.CIELO, v.CIELO],
                                vmax=66, diana_en=1, uid='k1', aria='ejemplo')),
        ('cuadriculas', v.cuadriculas([('Bajo', 20.0), ('Medio bajo', 33.4), ('Medio alto', 44.3), ('Alto', 58.4)], 'ancho',
                                      colores=[v.CORAL_D, v.OCRE, v.SALVIA, v.MINERAL], factor=('2.9×', 'entre el grupo más alto y el más bajo'), uid='q1', aria='ejemplo')),
    ] + [(t + ' (sistema anterior)', h) for t, h in bloques]
    cuerpo = ''.join('<section style="margin:0 0 48px"><h2 style="font:700 15px/1.3 Manrope,sans-serif;color:#3458A4;margin:0 0 14px">%s</h2>%s</section>'
                     % (v.esc(t), html) for t, html in bloques)
    html = ('<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            '<title>vizkit · catálogo de componentes</title><style>%s body{background:#F3F0E9;margin:0}main{max-width:960px;margin:0 auto;padding:32px 20px}</style>'
            '</head><body class="pub"><main><h1 style="font:400 44px/1 Instrument Serif,serif;margin:0 0 8px">vizkit · catálogo de componentes</h1>'
            '<p style="font:600 14px/1.4 Manrope,sans-serif;color:#B83A3A;margin:0 0 36px">Datos de ejemplo, inventados: solo para revisar el diseño. '
            'Criterios en docs/identidad-visual.md.</p>%s</main></body></html>') % (css, cuerpo)
    with open(destino, 'w', encoding='utf-8') as f:
        f.write(html)
    print(destino)


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'vizkit-catalogo.html')
