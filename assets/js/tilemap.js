/* Mapa de mosaicos por entidad (SSTileMap)
   - Geometría (posición de cada entidad) y datos (qué se muestra) llegan por separado:
     assets/data/mx-entidades.json  →  rejillas hex y cuadrada
     assets/data/mapa-*.json        →  variable a representar (estado, texto, URL por entidad)
   - SSTileMap.svg() es puro (sin DOM): sirve en el navegador y en Node para prerenderizar el SVG en el HTML.
   - SSTileMap.mount() añade la interacción: hover, selección, teclado (flechas), toque en móvil y eventos GTM.
   No envía datos personales: solo map_id, interacción y clave de entidad. */
(function (root) {
  'use strict';
  var S3 = Math.sqrt(3);

  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }

  function value(data, code) {
    var v = (data.valores && data.valores[code]) || {};
    var st = v.estado || data.porDefecto;
    var def = (data.estados && data.estados[st]) || {};
    return { estado: st, etiqueta: v.etiqueta || def.etiqueta || '', texto: v.texto || def.texto || '', url: v.url || null, accion: v.accion || def.accion || '' };
  }

  function layoutOf(geometry, layout) {
    var R = 1, tiles = [], maxX = 0, maxY = 0;
    geometry.entidades.forEach(function (e) {
      var c = layout === 'hex' ? e.hex : e.sq, x, y;
      if (layout === 'hex') { x = S3 * R * (c[0] + (c[1] % 2 ? 0.5 : 0)) + S3 * R / 2; y = R + c[1] * 1.5 * R; }
      else { x = c[0] * 1.08 + 0.5; y = c[1] * 1.08 + 0.5; }
      tiles.push({ e: e, x: x, y: y });
      maxX = Math.max(maxX, x); maxY = Math.max(maxY, y);
    });
    var pad = layout === 'hex' ? S3 / 2 : 0.5;
    return { tiles: tiles, w: maxX + pad, h: maxY + (layout === 'hex' ? R : 0.5) };
  }

  function shape(t, layout) {
    var f = function (n) { return Math.round(n * 100) / 100; };
    if (layout === 'hex') {
      var r = 0.93, p = [];
      for (var i = 0; i < 6; i++) { var a = Math.PI / 180 * (60 * i - 90); p.push(f(t.x + r * Math.cos(a)) + ',' + f(t.y + r * Math.sin(a))); }
      return '<path d="M' + p.join('L') + 'Z"/>';
    }
    var s = 0.96;
    return '<rect x="' + f(t.x - s / 2) + '" y="' + f(t.y - s / 2) + '" width="' + s + '" height="' + s + '" rx="0.06"/>';
  }

  /* Devuelve el SVG completo como texto. opts: {layout:'hex'|'sq', label:'abbr'|'code', title} */
  function svg(geometry, data, opts) {
    opts = opts || {};
    var layout = opts.layout === 'sq' ? 'sq' : 'hex', L = layoutOf(geometry, layout), out = [];
    // Orden de lectura (filas de arriba abajo, de izquierda a derecha) para teclado y lectores de pantalla
    L.tiles.sort(function (a, b) { return (a.y - b.y) || (a.x - b.x); });
    L.tiles.forEach(function (t, i) {
      var e = t.e, v = value(data, e.code), norm = function (x) { return String(x).toLowerCase().replace(/\./g, ''); },
        // El nombre accesible incluye la etiqueta visible (abreviatura o clave) para el control por voz (WCAG 2.5.3)
        vis = norm(e.abbr) === norm(e.code) ? e.abbr : e.abbr + ', ' + e.code,
        lab = esc(e.name + ', ' + vis + (v.etiqueta ? ' — ' + v.etiqueta : ''));
      // Dos etiquetas: abreviatura (pantallas amplias) y clave corta (móvil); el CSS decide cuál se ve.
      var X = Math.round(t.x * 100) / 100, Y = Math.round(t.y * 100) / 100;
      var txt = function (c, s) { return '<text class="' + c + '" x="' + X + '" y="' + Y + '">' + esc(s) + '</text>'; };
      var inner = shape(t, layout) + txt('l-a', e.abbr) + txt('l-c', e.code);
      var cls = 'tm-t is-' + esc(v.estado), attrs = ' class="' + cls + '" data-code="' + esc(e.code) + '" data-name="' + esc(e.name) + '" data-x="' + X + '" data-y="' + Y + '" aria-label="' + lab + '" tabindex="' + (i === 0 ? 0 : -1) + '"';
      out.push(v.url ? '<a href="' + esc(v.url) + '"' + attrs + '>' + inner + '</a>' : '<g role="button"' + attrs + '>' + inner + '</g>');
    });
    return '<svg class="tm-svg tm-' + layout + '" viewBox="0 0 ' + (Math.round(L.w * 1000) / 1000) + ' ' + (Math.round(L.h * 1000) / 1000) + '" role="group" aria-label="' + esc(opts.title || data.titulo || 'Mapa por entidad') + '. Usa las flechas para recorrer las entidades.">' + out.join('') + '</svg>';
  }

  /* Monta el mapa en el elemento: {geometry, data, layout, mapId, panel(elemento opcional)} */
  function mount(el, o) {
    var layout = o.layout === 'sq' ? 'sq' : 'hex';
    var host = el.querySelector('.tm-map') || el;
    if (!host.querySelector('svg.tm-svg')) host.innerHTML = svg(o.geometry, o.data, { layout: layout, title: o.title });
    // Con SVG prerenderizado, los nombres se leen del propio HTML (la geometría no hace falta en el navegador)
    var panel = o.panel || el.querySelector('.tm-panel');
    var tiles = Array.prototype.slice.call(host.querySelectorAll('.tm-t'));
    var byCode = {}, names = {}, selected = null, lastPointer = 'mouse', touched = false;
    tiles.forEach(function (t) { byCode[t.getAttribute('data-code')] = t; names[t.getAttribute('data-code')] = t.getAttribute('data-name'); });

    function track(interaction, code) {
      if (!touched) { touched = true; if (root.SSTrack) root.SSTrack('map_interaction', { map_id: o.mapId, interaction: 'first_use' }); }
      if (root.SSTrack) root.SSTrack('map_interaction', { map_id: o.mapId, interaction: interaction, state_code: code });
    }
    // Directorio territorial opcional: <details data-ficha="ZAC" id="zacatecas"> con la ficha de cada entidad en el HTML
    var dir = el.getAttribute('data-tm-dir') ? document.querySelector(el.getAttribute('data-tm-dir')) : null;
    var fichas = {};
    if (dir) Array.prototype.forEach.call(dir.querySelectorAll('details[data-ficha]'), function (d) { fichas[d.getAttribute('data-ficha')] = d; });

    function show(code) {
      if (!panel) return;
      if (!code) { panel.classList.remove('has'); return; }
      var v = value(o.data, code), name = names[code];
      panel.classList.add('has');
      panel.querySelector('.tm-name').textContent = name;
      var st = panel.querySelector('.tm-status');
      if (st) { st.textContent = v.etiqueta; st.className = 'tm-status is-' + v.estado; st.hidden = !v.etiqueta; }
      var tx = panel.querySelector('.tm-text');
      if (tx) { tx.textContent = v.texto; tx.hidden = !v.texto; }
      // Ficha territorial: se copia del directorio (una sola fuente en el HTML, sin duplicar contenido indexable)
      var det = panel.querySelector('.tm-detail'), f = fichas[code];
      if (det) det.innerHTML = f && f.querySelector('.dir-fx') ? f.querySelector('.dir-fx').outerHTML : '';
      // CTA con la entidad, para preseleccionarla en el formulario y medir el interés geográfico
      Array.prototype.forEach.call(panel.querySelectorAll('[data-entidad]'), function (a) {
        a.setAttribute('data-entidad', code);
        if (a.hasAttribute('data-wa')) a.href = a.getAttribute('data-wa').replace('{name}', encodeURIComponent(name));
        var lbl = a.querySelector('[data-lbl]'); if (lbl) lbl.textContent = lbl.getAttribute('data-lbl').replace('{name}', name);
      });
      var go = panel.querySelector('.tm-go'), alt = panel.querySelector('.tm-alt');
      if (go && v.url) { go.hidden = false; go.href = v.url; go.querySelector('span').textContent = (v.accion || 'Ver {name}').replace('{name}', name); go.setAttribute('data-state', code); if (alt) alt.hidden = true; }
      else { if (go) go.hidden = true; if (alt) alt.hidden = false; }
    }
    function setActive(t) { tiles.forEach(function (x) { x.setAttribute('tabindex', x === t ? 0 : -1); }); }
    function select(code, origen) {
      if (selected && byCode[selected]) byCode[selected].classList.remove('sel');
      selected = code; var t = byCode[code];
      if (t) { t.classList.add('sel'); setActive(t); }
      show(code);
      track(origen || 'select', code);
      var pk = panel && panel.parentNode.querySelector('.tm-pick'); if (pk && pk.value !== code) pk.value = code;
      var f = fichas[code];
      if (f) {
        if (!f.open) { sincronizando = true; f.open = true; sincronizando = false; }
        // Ancla compartible (#zacatecas) sin desplazar la página ni crear otra URL canónica
        if (root.history && root.history.replaceState && location.hash !== '#' + f.id) root.history.replaceState(null, '', '#' + f.id);
      }
    }
    var sincronizando = false;
    function nearest(t, dx, dy) {
      var x = +t.getAttribute('data-x'), y = +t.getAttribute('data-y'), best = null, bs = 1e9;
      tiles.forEach(function (u) {
        if (u === t) return;
        var ux = +u.getAttribute('data-x') - x, uy = +u.getAttribute('data-y') - y;
        var main = dx ? ux * dx : uy * dy, side = dx ? Math.abs(uy) : Math.abs(ux);
        if (main <= 0.2) return;
        var s = main + side * 1.2; if (s < bs) { bs = s; best = u; }
      });
      return best;
    }

    host.addEventListener('pointerover', function (e) { var t = e.target.closest('.tm-t'); if (t && e.pointerType === 'mouse') { t.classList.add('hov'); show(t.getAttribute('data-code')); } });
    host.addEventListener('pointerout', function (e) { var t = e.target.closest('.tm-t'); if (t) { t.classList.remove('hov'); if (e.pointerType === 'mouse') show(selected); } });
    host.addEventListener('pointerdown', function (e) { lastPointer = e.pointerType || 'mouse'; });
    host.addEventListener('click', function (e) {
      var t = e.target.closest('.tm-t'); if (!t) return;
      var code = t.getAttribute('data-code'), isLink = t.tagName.toLowerCase() === 'a';
      // En táctil, el primer toque selecciona y muestra el panel; el segundo (o el botón del panel) abre la página
      if (isLink && lastPointer !== 'mouse' && selected !== code) { e.preventDefault(); select(code); return; }
      if (isLink) { track('open', code); return; }
      select(code);
    });
    host.addEventListener('keydown', function (e) {
      var t = e.target.closest('.tm-t'); if (!t) return;
      var k = e.key, d = { ArrowRight: [1, 0], ArrowLeft: [-1, 0], ArrowDown: [0, 1], ArrowUp: [0, -1] }[k];
      if (d) { e.preventDefault(); var n = nearest(t, d[0], d[1]); if (n) { setActive(n); n.focus(); show(n.getAttribute('data-code')); } return; }
      if (k === 'Home' || k === 'End') { e.preventDefault(); var m = tiles[k === 'Home' ? 0 : tiles.length - 1]; setActive(m); m.focus(); show(m.getAttribute('data-code')); return; }
      if ((k === 'Enter' || k === ' ') && t.tagName.toLowerCase() !== 'a') { e.preventDefault(); select(t.getAttribute('data-code')); }
      if (k === 'Enter' && t.tagName.toLowerCase() === 'a') track('open', t.getAttribute('data-code'));
    });
    host.addEventListener('focusin', function (e) { var t = e.target.closest('.tm-t'); if (t) show(t.getAttribute('data-code')); });
    host.addEventListener('focusout', function (e) { if (!host.contains(e.relatedTarget)) show(selected); });
    if (panel) {
      var pick = panel.parentNode.querySelector('.tm-pick');
      if (pick && !pick.options.length) {
        pick.add(new Option('Elige una entidad', ''));
        Object.keys(names).sort(function (a, b) { return names[a].localeCompare(names[b], 'es'); }).forEach(function (c) { pick.add(new Option(names[c], c)); });
        pick.addEventListener('change', function () { if (pick.value) select(pick.value); });
      }
      var go = panel.querySelector('.tm-go');
      if (go) go.addEventListener('click', function () { track('open', go.getAttribute('data-state')); });
    }
    // Abrir una entidad en el directorio la selecciona en el mapa (y al revés, en select)
    Object.keys(fichas).forEach(function (c) {
      fichas[c].addEventListener('toggle', function () {
        if (fichas[c].open && !sincronizando && selected !== c) select(c, 'directory_open');
      });
    });
    // Entidad mostrada al cargar (data-tm-default="ZAC"): solo presentación. No envía map_interaction,
    // no abre la ficha del directorio ni cambia la URL; la primera interacción real sigue contando como first_use.
    var def = el.getAttribute('data-tm-default');
    if (def && byCode[def]) {
      selected = def; byCode[def].classList.add('sel'); setActive(byCode[def]); show(def);
      var pk0 = panel && panel.parentNode.querySelector('.tm-pick'); if (pk0) pk0.value = def;
    }
    // Llegada con ancla (#zacatecas): abre la ficha y selecciona la entidad
    var h = decodeURIComponent((location.hash || '').slice(1));
    Object.keys(fichas).forEach(function (c) { if (fichas[c].id === h) select(c, 'anchor'); });
    return { select: select, tiles: tiles };
  }

  var api = { svg: svg, mount: mount, value: value };
  if (typeof module !== 'undefined' && module.exports) { module.exports = api; return; }
  root.SSTileMap = api;
  // Montaje automático: cada [data-tilemap] lleva su geometría y sus datos como JSON dentro del propio HTML
  function auto() {
    Array.prototype.forEach.call(document.querySelectorAll('[data-tilemap]'), function (el) {
      try {
        var d = JSON.parse(el.querySelector('script[data-tm-data]').textContent);
        mount(el, { data: d, layout: el.getAttribute('data-layout'), mapId: el.getAttribute('data-map-id'), title: d.titulo });
      } catch (e) { /* sin datos válidos, el SVG prerenderizado sigue visible */ }
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', auto); else auto();
})(typeof window !== 'undefined' ? window : globalThis);
