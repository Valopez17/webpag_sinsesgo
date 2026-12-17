#!/usr/bin/env python3
"""Copia de revisión autocontenida de una publicación (un solo archivo .html).

Uso: python3 tools/copia_revision.py <slug> <salida.html>
     python3 tools/copia_revision.py investigacion-de-mercados.html <salida.html>   (otra página del sitio, por ruta)

Incluye en el propio archivo todo lo que la página necesita para verse sin conexión:
hojas de estilo, scripts, tipografías (Manrope e Instrument Serif, OFL, de tools/fonts),
logotipos e imágenes del sitio y las descargas de la publicación. Quita GTM y GA4 para no
registrar visitas de revisión. Los enlaces a otras páginas apuntan a https://sinsesgo.com.
Ejecutar después de build_publicaciones.py (con --vista-previa si se revisa un borrador).
"""
import base64
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MIME = {'png': 'image/png', 'jpg': 'image/jpeg', 'jpeg': 'image/jpeg', 'webp': 'image/webp', 'avif': 'image/avif',
        'svg': 'image/svg+xml', 'ico': 'image/x-icon', 'csv': 'text/csv', 'ttf': 'font/ttf', 'woff2': 'font/woff2'}


def data_uri(ruta):
    ext = ruta.rsplit('.', 1)[-1].lower()
    with open(os.path.join(ROOT, ruta.lstrip('/')), 'rb') as f:
        return 'data:%s;base64,%s' % (MIME[ext], base64.b64encode(f.read()).decode())


def leer(ruta):
    with open(os.path.join(ROOT, ruta.lstrip('/')), encoding='utf-8') as f:
        return f.read()


def main(slug, salida):
    pagina = slug if slug.endswith('.html') else 'publicaciones/%s.html' % slug
    s = leer(pagina)
    fuentes = os.path.join(ROOT, 'tools', 'fonts')
    fontface = ''.join("@font-face{font-family:%s;src:url(%s) format('truetype');%s}" % (fam, data_uri('tools/fonts/' + f), extra)
                       for fam, f, extra in [("'Manrope'", 'Manrope-wght.ttf', 'font-weight:200 800'),
                                             ("'Instrument Serif'", 'InstrumentSerif-Regular.ttf', ''),
                                             ("'Instrument Serif'", 'InstrumentSerif-Italic.ttf', 'font-style:italic')]
                       if os.path.exists(os.path.join(fuentes, f)))
    def css_local(texto):
        # tipografías propias referidas desde la hoja de estilos (p. ej., Source Serif 4)
        texto = re.sub(r'url\((/assets/fonts/[^)]+)\)', lambda m: 'url(%s)' % data_uri(m.group(1)), texto)
        # fotografías de fondo del sitio (solo las usa el inicio): se cargan de sinsesgo.com
        return re.sub(r'url\("?\.\./(img/[^")]+)"?\)', lambda m: 'url("https://sinsesgo.com/assets/%s")' % m.group(1), texto)
    # todas las hojas de estilo locales que use la página (no una lista fija: una página nueva no debe quedar sin estilos)
    s = re.sub(r'<link rel="stylesheet" href="/assets/css/([\w.-]+\.css)">', lambda m: '<style>%s</style>' % css_local(leer('assets/css/' + m.group(1))), s)
    assert not re.search(r'<link rel="stylesheet" href="/assets/', s), 'hoja de estilo local sin incrustar'
    s = s.replace('</head>', '<style>%s</style>\n</head>' % fontface, 1)
    # todos los scripts locales de la página (no una lista fija: una publicación nueva puede traer el suyo)
    s = re.sub(r'<script src="/assets/js/([\w.-]+\.js)"[^>]*></script>', lambda m: '<script>%s</script>' % leer('assets/js/' + m.group(1)), s)
    assert not re.search(r'<script src="/assets/', s), 'script local sin incrustar'
    # scripts que la página carga más tarde (p. ej., el mapa por entidad): se incrustan como data URI
    # Se guardan inertes en el propio HTML (<script type="text/plain">) y el cargador los ejecuta como script en línea.
    # No se usan data: URI ni URLs externas: las vistas previas aisladas (CSP sin «data:») y sin conexión los bloquean.
    diferidos = []
    def diferido(m):
        nombre = m.group(1); diferidos.append(nombre)
        return "s.text=document.getElementById('ss-js-%s').textContent" % nombre.replace('.', '-')
    s = re.sub(r"s\.src='/assets/js/([\w.-]+\.js)'", diferido, s)
    for nombre in diferidos:
        js = leer('assets/js/' + nombre)
        assert '</script' not in js.lower(), nombre
        s = s.replace('</body>', '<script type="text/plain" id="ss-js-%s">%s</script>\n</body>' % (nombre.replace('.', '-'), js), 1)
    # sin medición en la copia de revisión
    s = re.sub(r'<!-- Google Tag Manager -->.*?<!-- End Google Tag Manager -->', '', s, flags=re.S)
    s = re.sub(r'<noscript><iframe[^>]*googletagmanager.*?</noscript>', '', s, flags=re.S)
    s = re.sub(r'<script[^>]*googletagmanager[^>]*></script>', '', s)

    def recurso(m):
        attr, ruta = m.group(1), m.group(2)
        local = os.path.join(ROOT, ruta.lstrip('/').split('#')[0])
        ext = ruta.rsplit('.', 1)[-1].lower()
        if ruta.startswith('/assets/') and ext in MIME and os.path.isfile(local):
            return '%s"%s"' % (attr, data_uri(ruta))
        return '%s"https://sinsesgo.com%s"' % (attr, ruta)
    # <picture>: se conserva solo la imagen principal (incrustada); las variantes srcset no hacen falta sin conexión
    s = re.sub(r'<source [^>]*srcset="/assets/[^>]*>', '', s)
    s = re.sub(r' srcset="/assets/[^"]*"', '', s)
    s = re.sub(r'((?:href|src)=)"(/[^"/][^"]*)"', recurso, s)
    s = s.replace('href="/"', 'href="https://sinsesgo.com/"')
    s = s.replace('loading="lazy"', '')  # todo está incrustado: nada que diferir
    s = s.replace('<meta charset="utf-8">', '<!-- Copia de revisión de /%s: estilos, scripts, tipografías, imágenes y descargas incluidos; sin GTM -->\n<meta charset="utf-8">' % pagina[:-5], 1)
    with open(salida, 'w', encoding='utf-8') as f:
        f.write(s)
    print(salida, len(s))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
