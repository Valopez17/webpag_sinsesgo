"""Prueba funcional en navegador de la matriz interactiva de «¿Qué preocupa a México?».

Uso (desde la raíz, después de `python3 tools/build_publicaciones.py --vista-previa`):
  python3 tests/matriz_navegador.py
Requiere Playwright y Google Chrome. Levanta un servidor local, abre la página en 320, 375, 768, 1440 y 1920 px y
comprueba: 429 celdas y 32 entidades; Nacional fija; orden alfabético inicial; los 13 ordenamientos (de mayor a menor
con el valor sin redondear y empate alfabético), por selector y por clic en la fila; filas en orden nacional;
entidad destacada independiente del orden; restablecer; estado en la URL; recorrido con teclado y detalle de IC 95 %;
precisión moderada solo en Sonora · Desastres naturales; descargas; columnas fijas sin ocultar las cifras;
sin desbordamiento horizontal de la página."""
import json, os, subprocess, sys, time, unicodedata
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = 'http://127.0.0.1:8766/publicaciones/que-preocupa-a-mexico.html'
X = json.load(open(os.path.join(ROOT, 'tools/publicaciones/que-preocupa-a-mexico/explorador.json'), encoding='utf-8'))
TEMAS = X['topics']
llave = lambda s: unicodedata.normalize('NFD', s).encode('ascii', 'ignore').decode().lower()
ESTADOS = sorted([k for k in X['data'] if k != 'Nacional'], key=llave)
fallas = []


def ok(cond, msg):
    if not cond:
        fallas.append(msg)
        print('  FALLA:', msg)


srv = subprocess.Popen([sys.executable, '-m', 'http.server', '8766', '--bind', '127.0.0.1'], cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1)
try:
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path='/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else None)
        for w, h, movil in [(1440, 900, False), (1920, 1080, False), (768, 1024, True), (375, 812, True), (320, 640, True)]:
            print('— %d × %d' % (w, h))
            pg = b.new_page(viewport={'width': w, 'height': h}, is_mobile=movil, has_touch=movil)
            pg.route('**/*', lambda rt: rt.abort() if not rt.request.url.startswith('http://127.0.0.1') else rt.continue_())
            errores = []
            pg.on('pageerror', lambda e: errores.append(str(e)))
            pg.goto(URL, wait_until='networkidle')
            cab = lambda: pg.evaluate("[...document.querySelectorAll('.pub-mx-t thead th')].map(t=>t.textContent)")
            c = cab()
            ok(c[:2] == ['Preocupación', 'Nacional'] and c[2:] == ESTADOS, 'orden inicial alfabético con Nacional fija')
            ok(pg.evaluate("document.querySelectorAll('.pub-mx-t tbody td').length") == 429, '429 celdas')
            filas = pg.evaluate("[...document.querySelectorAll('.pub-mx-t tbody tr')].map(r=>r.querySelector('[data-mx-tema]').textContent)")
            ok(len(filas) == 13, '13 filas')
            # los 13 ordenamientos por selector
            for t in TEMAS:
                val = pg.evaluate("(i)=>document.querySelectorAll('[data-mx-orden] option')[i+1].value", TEMAS.index(t))
                pg.select_option('[data-mx-orden]', val)
                esperado = sorted(ESTADOS, key=lambda n: (-X["data"][n][t], llave(n)))
                c = cab()
                ok(c[1] == 'Nacional' and c[2:] == esperado, 'orden por %s' % t)
                vals = pg.evaluate("(v)=>[...document.querySelector('tr[data-tema=\"'+v+'\"]').querySelectorAll('td')].map(d=>+d.dataset.v)", val)
                ok(all(vals[i] >= vals[i + 1] for i in range(1, 32)), 'valores descendentes en %s' % t)
                ok(pg.evaluate("[...document.querySelectorAll('.pub-mx-t tbody tr')].map(r=>r.querySelector('[data-mx-tema]').textContent)") == filas, 'filas fijas en orden nacional (%s)' % t)
            # clic en la fila (y segundo clic vuelve al alfabético)
            pg.click('[data-mx-tema="escasez-de-agua"]')
            ok(cab()[2] == 'Baja California Sur', 'clic en fila ordena (Escasez de agua → Baja California Sur primero)')
            ok(pg.get_attribute('[data-mx-tema="escasez-de-agua"]', 'aria-pressed') == 'true', 'aria-pressed en la fila ordenada')
            pg.click('[data-mx-tema="escasez-de-agua"]')
            ok(cab()[2:] == ESTADOS, 'segundo clic restaura el orden alfabético')
            # destacar, independiente del orden; URL; restablecer
            pg.select_option('[data-mx-orden]', 'desempleo')
            pg.select_option('[data-mx-destacar]', 'tabasco')
            ok(cab()[2] == 'Tabasco', 'Tabasco encabeza Desempleo')
            ok(pg.evaluate("document.querySelectorAll('.pub-mx-t .is-dest').length") == 14, 'entidad destacada: encabezado + 13 celdas')
            ok('orden=desempleo' in pg.url and 'entidad=tabasco' in pg.url, 'estado en la URL')
            pg.select_option('[data-mx-orden]', 'inseguridad')
            ok(pg.evaluate("document.querySelectorAll('.pub-mx-t .is-dest').length") == 14 and cab()[2] == 'Morelos', 'destacado se conserva al cambiar el orden')
            pg.click('[data-mx-restablecer]')
            ok(cab()[2:] == ESTADOS and pg.evaluate("document.querySelectorAll('.pub-mx-t .is-dest').length") == 0, 'restablecer')
            # carga con estado en la URL
            pg.goto(URL + '?orden=salud&entidad=oaxaca', wait_until='networkidle')
            ok(cab()[2] == 'Oaxaca' and pg.evaluate("document.querySelector('[data-mx-destacar]').value") == 'oaxaca', 'estado inicial desde la URL')
            # teclado: Tab hasta la tabla, flechas, detalle con IC
            pg.goto(URL, wait_until='networkidle')
            pg.focus('.pub-mx-t tbody td')
            pg.keyboard.press('ArrowRight'); pg.keyboard.press('ArrowDown')
            foco = pg.evaluate("[document.activeElement.dataset.ent, document.activeElement.parentNode.dataset.tema]")
            ok(foco == ['aguascalientes', 'salud'], 'flechas recorren la tabla (%s)' % foco)
            det = pg.inner_text('[data-mx-detalle]')
            ok('Aguascalientes · Salud' in det and 'IC 95' in det and 'Precisión alta' in det, 'detalle con IC 95 % y precisión al usar el teclado')
            pg.keyboard.press('Home')
            ok(pg.evaluate("document.activeElement.dataset.ent") == 'nacional', 'Inicio lleva a Nacional')
            # toque / clic en la celda de precisión moderada
            td = pg.locator('tr[data-tema="desastres-naturales"] td[data-ent="sonora"]')
            td.scroll_into_view_if_needed(); td.click()
            det = pg.inner_text('[data-mx-detalle]')
            ok('Sonora · Desastres naturales' in det and 'Precisión moderada' in det and '2.8–5.4' in det, 'Sonora · Desastres: precisión moderada e IC')
            ok(pg.evaluate("document.querySelectorAll('.pub-mx-t td.is-mod').length") == 1, 'una sola celda con precisión moderada')
            # descargas
            for f in ['envipe2026_matriz.csv', 'envipe2026_base_validada.csv']:
                r = pg.request.get('http://127.0.0.1:8766/assets/publicaciones/que-preocupa-a-mexico/' + f)
                ok(r.status == 200 and len(r.body()) > 1000, 'descarga %s' % f)
            # columnas fijas: quedan cifras de entidades visibles y la página no se desborda
            vis = pg.evaluate("""(()=>{const s=document.querySelector('.pub-mx-s').getBoundingClientRect();const c2=document.querySelector('.pub-mx-t thead .mx-c2').getBoundingClientRect();
              return [Math.round(s.right-c2.right), document.documentElement.scrollWidth, innerWidth]})()""")
            ok(vis[0] >= 120, 'al menos dos columnas de entidades visibles junto a las fijas (%d px)' % vis[0])
            ok(vis[1] <= vis[2], 'sin desbordamiento horizontal de la página (%d > %d)' % (vis[1], vis[2]))
            ok(not errores, 'sin errores de JavaScript: %s' % errores)
            pg.close()
        b.close()
finally:
    srv.terminate()
print('OK' if not fallas else '%d fallas' % len(fallas))
sys.exit(1 if fallas else 0)
