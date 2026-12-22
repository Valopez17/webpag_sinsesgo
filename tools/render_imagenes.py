"""Renderiza las piezas de imagen de una publicación con Chrome (Playwright):
- <fig>-redes.png  1080×1350 (vertical para Instagram, LinkedIn y X), autocontenida: hallazgo como titular,
                   gráfica a todo el ancho, fuente, URL y firma institucional.
- portada.jpg      1200×630 (Open Graph, biblioteca e inicio): titular y gráfica; fondo tinta por omisión o el color
                   de portada de la investigación (registro.json → "portada").
Las tipografías se cargan desde tools/fonts (OFL), así que el resultado no depende de la red.
Lo llama tools/build_publicaciones.py --imagenes."""
import os, re, tempfile
from pubkit import esc, INK, MARFIL, BLUE

CSS = """
@font-face{font-family:'Manrope';src:url('file://%(f)s/Manrope-wght.ttf') format('truetype');font-weight:200 800}
@font-face{font-family:'Instrument Serif';src:url('file://%(f)s/InstrumentSerif-Regular.ttf') format('truetype')}
@font-face{font-family:'Instrument Serif';font-style:italic;src:url('file://%(f)s/InstrumentSerif-Italic.ttf') format('truetype')}
*{box-sizing:border-box;margin:0}
body{font-family:Manrope,sans-serif;-webkit-font-smoothing:antialiased}
.pz{display:flex;flex-direction:column;padding:64px 64px 0}
.k{font:800 21px/1 Manrope;display:flex;gap:14px;align-items:center}
.k b{font:700 18px/1 Manrope;border:2px solid currentColor;border-radius:999px;padding:8px 15px;color:var(--acc)}
.k .n{margin-left:auto;font-weight:700;opacity:.65}
h1{font:400 90px/.94 'Instrument Serif',serif;letter-spacing:-.02em;margin-top:30px;-webkit-text-stroke:.6px currentColor}
.s{font:500 27px/1.36 Manrope;margin-top:20px;opacity:.86;max-width:940px}
.c{flex:1;min-height:0;display:flex;align-items:center;justify-content:center;padding:28px 0}
.c svg{width:100%%;height:100%%}
.f{margin:0 -64px;padding:24px 64px 30px;display:flex;justify-content:space-between;align-items:center;gap:28px;background:var(--pie);color:var(--pietxt)}
.f p{font:500 21px/1.4 Manrope}
.f p b{font-weight:800}
.f img{height:52px;width:auto}
.f .dominio{margin-left:auto;font:800 28px/52px Manrope,sans-serif;white-space:nowrap;letter-spacing:-.02em}
/* sistema editorial 2026: encabezado con la diana, titular con el hallazgo en itálica coral, pie con filete y logotipo */
.ed{width:1080px;height:1350px;background:#F3F0E9;color:#17212B;padding:58px 64px 46px;display:flex;flex-direction:column}
.ed-k{display:flex;align-items:center;gap:12px;font:800 16px/1 Manrope;letter-spacing:.16em;text-transform:uppercase}
.ed-k svg{width:28px;height:28px}
.ed-k span{font-weight:600;letter-spacing:.02em;text-transform:none;color:#55606B}
.ed-k b{margin-left:auto;font:400 24px/1 'Instrument Serif',serif;font-style:italic;letter-spacing:0;text-transform:none}
.ed h1{font:400 82px/.97 'Instrument Serif',serif;letter-spacing:-.012em;margin-top:28px;-webkit-text-stroke:0}
.ed h1 em{font-style:italic;color:#B83A3A}
.ed .s{font:500 22px/1.4 Manrope;color:#55606B;margin-top:16px;opacity:1;max-width:900px}
.ed .c{padding:22px 0 18px}
.ed .c svg{width:100%%;height:auto;max-height:100%%}
.ed-f{display:flex;justify-content:space-between;align-items:flex-end;gap:24px;border-top:2px solid #17212B;padding-top:18px}
.ed-f p{font:500 16px/1.5 Manrope;color:#55606B}.ed-f p b{color:#17212B;font-weight:700}
.ed-f img{height:54px;width:auto}.ed-f .dominio{margin-left:auto;font:800 30px/54px Manrope,sans-serif;color:#17212B;white-space:nowrap;letter-spacing:-.025em}
"""
GLIFO = ('<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="10.5" fill="none" stroke="#17212B" stroke-width="1.4"/>'
         '<circle cx="12" cy="12" r="7.6" fill="none" stroke="#17212B" stroke-width="1.4"/><circle cx="12" cy="12" r="5" fill="#17212B"/></svg>')


def page(body, w, h, fonts):
    return ('<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><style>' + (CSS % {'f': fonts}) +
            'html,body{width:%dpx;height:%dpx;overflow:hidden}' % (w, h) + '</style></head><body>' + body + '</body></html>')


def cargar(pg, html):
    # Se abre desde un archivo local: una página en blanco no puede leer tipografías ni el logotipo con file://
    fd, path = tempfile.mkstemp(suffix='.html')
    with os.fdopen(fd, 'w', encoding='utf-8') as f:
        f.write(html)
    pg.goto('file://' + path, wait_until='load')
    pg.evaluate('document.fonts.ready')
    os.remove(path)


JS_FIRMA = '''(sel) => { const f = document.querySelector(sel); if (!f) return null;
    const d = f.querySelector('.dominio'), l = f.querySelector('img'), p = f.querySelector('p'); if (!d || !l) return null;
    const r = d.getBoundingClientRect(), rl = l.getBoundingClientRect();
    return {texto: d.textContent.trim(), peso: +getComputedStyle(d).fontWeight, px: parseFloat(getComputedStyle(d).fontSize),
            visible: r.width > 0 && r.top >= 0 && r.bottom <= 1350, junto_logo: Math.abs(rl.left - r.right) < 80, pie: p ? p.textContent : ''} }'''


def firmar(pg, sel, s, url, out, laminas):
    """Requisito permanente de toda lámina PNG: sinsesgo.com visible y en negrita junto al logotipo,
    además de la fuente y la URL del artículo. Si no se cumple, el build se detiene."""
    firma = pg.evaluate(JS_FIRMA, sel)
    if not firma or firma['texto'] != 'sinsesgo.com' or firma['peso'] < 700 or firma['px'] < 24 or not firma['visible'] \
            or not firma['junto_logo'] or url not in firma['pie'] or 'Fuente' not in firma['pie']:
        raise SystemExit('La lámina %s no cumple la firma: sinsesgo.com en negrita junto al logotipo, fuente y URL (%r)' % (s['id'], firma))
    laminas.append({'archivo': s['id'] + '-redes.png', 'ancho': 1080, 'alto': 1350, 'dominio': firma['texto'],
                    'dominio_peso': firma['peso'], 'dominio_px': firma['px'], 'junto_logo': firma['junto_logo'], 'url': url,
                    'fuente': s['fuente']})
    pg.screenshot(path=os.path.join(out, s['id'] + '-redes.png'))
    print('  ', s['id'] + '-redes.png')


def render(root, p, sociales, assets_rel, cats, figs):
    from playwright.sync_api import sync_playwright
    fonts = os.path.join(root, 'tools', 'fonts')
    logo_ink = 'file://' + os.path.join(root, 'assets', 'img', 'logo-ink.png')
    logo_ivory = 'file://' + os.path.join(root, 'assets', 'img', 'logo-ivory.png')
    out = os.path.join(root, assets_rel)
    cat = cats[p['categoria']]['nombre']
    url = 'sinsesgo.com/publicaciones/' + p['slug']
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path='/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else None)
        pg = b.new_page(viewport={'width': 1080, 'height': 1350}, device_scale_factor=1)
        total = sum(1 for x in sociales if x['social'])
        laminas = []
        for s in sociales:
            if not s['social']:
                continue
            so = s['social']
            if so.get('estilo') == 'editorial':
                body = ('<article class="ed"><p class="ed-k">%sMéxico, en datos<span>%s</span><b>N.º %s</b></p>'
                        '<h1>%s</h1><p class="s">%s</p><div class="c">%s</div>'
                        '<footer class="ed-f"><p><b>Fuente: %s</b><br>%s</p><strong class="dominio">sinsesgo.com</strong><img src="%s" alt=""></footer></article>') % (
                    GLIFO, esc(so['tema']), esc(so['numero']), so['titulo_html'], esc(so['sub']), s['svg_social'], esc(s['fuente']), url, logo_ink)
                pg.set_viewport_size({'width': 1080, 'height': 1350})
                cargar(pg, page(body, 1080, 1350, fonts))
                alto = pg.evaluate("document.querySelector('.ed').scrollHeight")
                if alto > 1350:
                    raise SystemExit('La lámina %s no cabe en 1080×1350 (%d px de alto)' % (s['id'], alto))
                # requisito permanente: sinsesgo.com visible y en negrita junto al logotipo, además de la fuente y la URL del artículo
                firmar(pg, '.ed-f', s, url, out, laminas)
                continue
            oscuro = so['fondo'] == INK
            txt = MARFIL if oscuro else INK
            acc = BLUE if oscuro else '#3458A4'
            # pie: tinta sobre fondos claros, marfil sobre tinta
            pie, pietxt, logo = (MARFIL, INK, logo_ink) if oscuro else (INK, MARFIL, logo_ivory)
            body = ('<div class="pz" style="width:1080px;height:1350px;background:%s;color:%s;--acc:%s;--pie:%s;--pietxt:%s">'
                    '<p class="k">México, en datos <b>%s</b><span class="n">%s</span></p>'
                    '<h1>%s</h1><p class="s">%s</p><div class="c">%s</div>'
                    '<div class="f"><p>Fuente: <b>%s</b><br>%s</p><strong class="dominio">sinsesgo.com</strong><img src="%s" alt=""></div></div>') % (
                so['fondo'], txt, acc, pie, pietxt, esc(cat),
                esc((so.get('serie') or 'Elecciones 2027') + (' · %d/%d' % (min(s['n'], total), total) if total > 1 else '')), esc(so['titulo']), esc(so['sub']),
                s['svg_social'], esc(s['fuente']), url, logo)
            pg.set_viewport_size({'width': 1080, 'height': 1350})
            cargar(pg, page(body, 1080, 1350, fonts))
            firmar(pg, '.f', s, url, out, laminas)
        # Portada 1200×630: banda tinta, titular y cartograma con el hallazgo
        mapa = figs.get('HERO_PORTADA') or figs['HERO'].split('<div class="v-m">')[0].replace('<div class="v-w">', '')
        # Color de portada por investigación (registro.json → "portada"), dentro de la paleta editorial institucional.
        # Sin ese campo: fondo tinta, texto marfil y acento azul (la portada original de la serie).
        pc = p.get('portada') or {}
        fondo, txt = pc.get('fondo', INK), pc.get('texto', MARFIL)
        oscuro = fondo == INK
        acc = BLUE if oscuro else txt
        logo = logo_ivory if txt == MARFIL else logo_ink
        body = ('<div style="width:1200px;height:630px;background:%s;color:%s;display:grid;grid-template-columns:470px 1fr;gap:36px;padding:52px 56px 44px;align-items:stretch">'
                '<div style="display:flex;flex-direction:column"><p class="k" style="--acc:%s">México, en datos <b>%s</b></p>'
                '<h1 style="font-size:60px;margin-top:28px">%s</h1><div style="flex:1"></div>'
                '<img src="%s" alt="" style="height:48px;width:auto;align-self:flex-start"></div>'
                '<div class="c" style="padding:0">%s</div></div>') % (fondo, txt, acc, esc(cat), esc(p['titulo']), logo, mapa)
        pg.set_viewport_size({'width': 1200, 'height': 630})
        cargar(pg, page(body, 1200, 630, fonts))
        pg.screenshot(path=os.path.join(out, 'portada.jpg'), type='jpeg', quality=88)
        if laminas:   # registro de láminas que revisa el control de calidad visual
            import json
            with open(os.path.join(out, 'laminas.json'), 'w', encoding='utf-8') as fh:
                json.dump({'publicacion': p['slug'], 'laminas': laminas}, fh, ensure_ascii=False, indent=1)
        print('   portada.jpg')
        b.close()
