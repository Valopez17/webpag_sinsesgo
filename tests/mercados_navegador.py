"""Prueba funcional en navegador de /investigacion-de-mercados (Playwright + Chrome local).

Uso:  python3 tests/mercados_navegador.py   (después de python3 tools/build_paginas.py)
Comprueba: sin errores de consola, sin desbordamiento horizontal en cinco anchos, modal «Cotiza» con el servicio
preseleccionado y la pregunta de cobertura propia, eventos de dataLayer existentes (sin datos personales) y,
si está disponible AXE (ruta a axe.min.js en la variable de entorno AXE), sin infracciones de accesibilidad graves.
"""
import os, subprocess, sys, time
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = 8790
srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT)], cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1)
URL = 'http://localhost:%d/investigacion-de-mercados.html' % PORT
fallos = []


def ok(c, m):
    if not c:
        fallos.append(m)


try:
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path='/usr/bin/google-chrome')
        for w, h in [(320, 700), (390, 844), (768, 1024), (1024, 768), (1440, 900), (1920, 1080)]:
            pg = b.new_page(viewport={'width': w, 'height': h})
            errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            pg.on('console', lambda m: m.type == 'error' and 'googletagmanager' not in m.text and 'turnstile' not in m.text.lower() and errs.append(m.text))
            pg.route('**/*googletagmanager*', lambda r: r.abort())
            pg.route('**/challenges.cloudflare.com/**', lambda r: r.abort())
            pg.goto(URL); pg.wait_for_timeout(600)
            ov = pg.evaluate('document.documentElement.scrollWidth - innerWidth')
            ok(ov <= 0, '%dpx: desbordamiento horizontal de %dpx' % (w, ov))
            ok(not [e for e in errs if 'ERR_' not in e and 'Failed to load resource' not in e], '%dpx: errores de consola %s' % (w, errs))
            if w == 1440:
                pg.click('a[data-loc="im-hero"]'); pg.wait_for_timeout(300)
                st = pg.evaluate("""()=>({open:document.getElementById('mdl').open, svc:(document.querySelector('#mf input[name=s]:checked')||{}).value,
                     next:!document.getElementById('mdl-next').disabled, ev:dataLayer.filter(e=>e.event==='quote_start').pop()})""")
                ok(st['open'] and st['svc'] == 'Investigación de mercados' and st['next'], 'modal sin servicio preseleccionado: %s' % st)
                ok(st['ev'] and st['ev'].get('cta_location') == 'im-hero', 'quote_start sin ubicación im-hero: %s' % st['ev'])
                pg.click('#mdl-next'); pg.wait_for_timeout(200)
                s2 = pg.evaluate("""()=>({q:document.getElementById('mdl-q').textContent, im:!document.querySelector('[data-set=im]').hidden, ee:!document.querySelector('[data-set=ee]').hidden,
                     ev:dataLayer.filter(e=>e.event==='quote_step').pop()})""")
                ok(s2['q'] == '¿Qué cobertura necesitas?' and s2['im'] and not s2['ee'], 'paso 2 de mercados incorrecto: %s' % s2)
                ok(s2['ev'] and s2['ev'].get('step') == 2 and 'interest' not in s2['ev'] and 'scope' not in s2['ev'], 'quote_step: %s' % s2['ev'])
                pg.click('[data-set=im] input[value="Nacional"] + span'); pg.click('#mdl-back'); pg.wait_for_timeout(150)
                pg.click('#mf input[value="Encuestas preelectorales"] + span'); pg.click('#mdl-next'); pg.wait_for_timeout(150)
                s3 = pg.evaluate("""()=>({q:document.getElementById('mdl-q').textContent, ee:!document.querySelector('[data-set=ee]').hidden,
                     chk:document.querySelectorAll('[data-set=im] input:checked').length, next:!document.getElementById('mdl-next').disabled})""")
                ok(s3['q'] == '¿Para qué ámbito?' and s3['ee'] and s3['chk'] == 0 and not s3['next'], 'cambio a servicio electoral: %s' % s3)
                pg.keyboard.press('Escape'); pg.wait_for_timeout(150)
                wa = pg.evaluate("""()=>{document.querySelector('a[data-loc="im-hero"][href^="https://wa.me"]').addEventListener('click',e=>e.preventDefault(),{once:true});
                     document.querySelector('a[data-loc="im-hero"][href^="https://wa.me"]').click();return dataLayer.filter(e=>e.event==='whatsapp_click').pop()}""")
                ok(wa and wa.get('cta_location') == 'im-hero', 'whatsapp_click: %s' % wa)
                axe = os.environ.get('AXE')
                if axe and os.path.exists(axe):
                    pg.add_script_tag(path=axe)
                    r = pg.evaluate("async()=>{const r=await axe.run(document,{resultTypes:['violations']});return r.violations.filter(v=>['serious','critical'].includes(v.impact)).map(v=>v.id+': '+v.nodes.length)}")
                    ok(not r, 'axe: %s' % r)
            pg.close()
        # inicio: el modal abre sin servicio preseleccionado
        pg = b.new_page(viewport={'width': 1440, 'height': 900}); pg.route('**/*googletagmanager*', lambda r: r.abort())
        pg.goto('http://localhost:%d/index.html' % PORT); pg.wait_for_timeout(500)
        pg.click('header a[data-modal]'); pg.wait_for_timeout(200)
        ok(pg.evaluate("!document.querySelector('#mf input[name=s]:checked')"), 'inicio: el modal no debe preseleccionar servicio')
        b.close()
finally:
    srv.terminate()
print('\n'.join(fallos) if fallos else 'OK')
sys.exit(1 if fallos else 0)
