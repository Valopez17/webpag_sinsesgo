/* Sin Sesgo — Publicaciones («México, en datos»)
   1) Biblioteca: filtro por categoría (solo aparece con dos o más categorías con contenido).
   2) Índice: lateral (≥1280 px) y desplegable compacto; marca la sección activa durante la lectura.
   3) Barra de cada gráfica: ampliar, datos, descargar, copiar enlace y citar.
   4) Tabla de entidades: plegada, con búsqueda y ordenamiento.
   5) Móvil: la barra de contacto se oculta al bajar y reaparece al subir.
   Sin JavaScript: el índice es una lista de enlaces, la tabla de datos de cada gráfica está visible y las descargas funcionan. */
(function(){
 var track=function(n,p){if(window.SSTrack)window.SSTrack(n,p||{})};

 // 1) Filtro de la biblioteca
 var bar=document.querySelector('[data-pub-filtro]');
 if(bar){
  var cards=[].slice.call(document.querySelectorAll('[data-pub-cat]')),btns=[].slice.call(bar.querySelectorAll('button[data-cat]'));
  var aplicar=function(cat,origen){
   btns.forEach(function(b){b.setAttribute('aria-pressed',b.getAttribute('data-cat')===cat?'true':'false')});
   cards.forEach(function(c){c.hidden=!(cat==='todas'||c.getAttribute('data-pub-cat')===cat)});
   if(origen){try{history.replaceState(null,'',cat==='todas'?location.pathname:'#'+cat)}catch(e){}track('publications_filter',{category:cat})}
  };
  btns.forEach(function(b){b.addEventListener('click',function(){aplicar(b.getAttribute('data-cat'),true)})});
  var h=location.hash.slice(1);if(h&&bar.querySelector('button[data-cat="'+h+'"]'))aplicar(h,false);
 }

 // 2) Índice con sección activa
 var navs=[].slice.call(document.querySelectorAll('.pub-idx-l,.pub-idx-m'));
 if(navs.length){
  var actual=document.querySelector('[data-idx-actual]'),menu=document.querySelector('.pub-idx-m details');
  var ids=[].slice.call(navs[0].querySelectorAll('a[href^="#"]')).map(function(a){return a.getAttribute('href').slice(1)});
  var secs=ids.map(function(id){return document.getElementById(id)}).filter(Boolean);
  var marcar=function(id){
   navs.forEach(function(n){[].slice.call(n.querySelectorAll('a[href^="#"]')).forEach(function(a){
    if(a.getAttribute('href')==='#'+id)a.setAttribute('aria-current','true');else a.removeAttribute('aria-current')})});
   var s=document.getElementById(id);if(actual)actual.textContent=s?s.textContent:'';
  };
  var raf=0,onScroll=function(){if(raf)return;raf=requestAnimationFrame(function(){raf=0;
   var y=150,id=null;for(var i=0;i<secs.length;i++){if(secs[i].getBoundingClientRect().top-y<=0)id=secs[i].id;else break}
   if(id)marcar(id);else if(actual)actual.textContent=''})};
  window.addEventListener('scroll',onScroll,{passive:true});onScroll();
  if(menu)menu.addEventListener('click',function(e){if(e.target.closest('a'))menu.removeAttribute('open')});
 }

 // 3) Barra de herramientas de cada gráfica
 var aviso;
 function avisar(t){if(!aviso){aviso=document.createElement('div');aviso.className='pub-cita';aviso.setAttribute('role','status');aviso.setAttribute('aria-live','polite');document.body.appendChild(aviso)}
  aviso.textContent=t;aviso.classList.add('on');clearTimeout(aviso._t);aviso._t=setTimeout(function(){aviso.classList.remove('on')},2200)}
 function copiar(texto,btn,msg){
  var ok=function(){btn.setAttribute('data-ok','');avisar(msg);setTimeout(function(){btn.removeAttribute('data-ok')},1600)};
  if(navigator.clipboard&&window.isSecureContext){navigator.clipboard.writeText(texto).then(ok,function(){window.prompt('Copia el texto:',texto)})}
  else{window.prompt('Copia el texto:',texto)}
 }
 var canon=(document.querySelector('link[rel="canonical"]')||{}).href||location.href.split('#')[0];
 var tituloArt=((document.querySelector('h1')||{}).textContent||document.title).trim();
 var pubMeta=document.querySelector('meta[property="article:published_time"]');
 var anio=pubMeta?pubMeta.content.slice(0,4):String(new Date().getFullYear());
 var zoom=document.querySelector('.pub-zoom');
 [].slice.call(document.querySelectorAll('.pub-data')).forEach(function(d){d.hidden=true});
 document.addEventListener('click',function(e){
  var b=e.target.closest('.pub-t[data-accion],.pub-cp,[data-zoom-cerrar]');if(!b)return;
  if(b.hasAttribute('data-zoom-cerrar')){zoom.close();return}
  var fig=b.closest('.pub-fig'),id=fig&&fig.id;
  if(b.classList.contains('pub-cp')){
   var url=canon+'#'+id,cita=b.getAttribute('data-copiar')==='cita';
   copiar(cita?'Sin Sesgo ('+anio+'). '+b.getAttribute('data-cita')+'. En «'+tituloArt+'». México, en datos. '+url:url,b,cita?'Cita copiada':'Enlace copiado');
   track(cita?'chart_cite':'chart_link',{chart:id});return;
  }
  var acc=b.getAttribute('data-accion');
  if(acc==='datos'){var d=document.getElementById(b.getAttribute('aria-controls'));var abre=d.hidden;d.hidden=!abre;b.setAttribute('aria-expanded',abre?'true':'false');if(abre)track('chart_data',{chart:id});return}
  if(acc==='ampliar'&&zoom&&zoom.showModal){
   // se amplía la versión de escritorio con su contexto: subtítulo (unidades), leyenda, notas y fuentes
   var src=fig.querySelector('.v-w .pub-svg');if(!src)return;
   var v=zoom.querySelector('.pub-zoom-v'),x=zoom.querySelector('.pub-zoom-x'),esc=zoom.querySelector('[data-zoom-escala]');
   v.className='pub-zoom-v';
   if(fig.classList.contains('is-tinta'))v.classList.add('is-tinta');
   var clon=src.cloneNode(true);
   [].slice.call(clon.querySelectorAll('[id]')).concat([clon]).forEach(function(n){if(n.id)n.id='z-'+n.id});
   if(clon.getAttribute('aria-labelledby'))clon.setAttribute('aria-labelledby','z-'+clon.getAttribute('aria-labelledby'));
   [].slice.call(clon.querySelectorAll('[fill^="url(#"]')).forEach(function(n){n.setAttribute('fill',n.getAttribute('fill').replace('url(#','url(#z-'))});
   v.innerHTML='';v.appendChild(clon);
   var sub=fig.querySelector('.pub-fig-s');zoom.querySelector('.pub-zoom-s').textContent=sub?sub.textContent:'';
   x.innerHTML='';
   [].slice.call(fig.querySelectorAll('.pub-fig-note,.pub-fig-ref')).forEach(function(n){x.appendChild(n.cloneNode(true))});
   esc.setAttribute('aria-pressed','false');esc.textContent='Acercar';
   zoom.querySelector('#pub-zoom-t').textContent=(fig.querySelector('.pub-fig-n')||{}).textContent+'. '+(fig.querySelector('h3')||{}).textContent;
   zoom.showModal();zoom.querySelector('.pub-zoom-c').scrollTop=0;track('chart_zoom',{chart:id});
  }
 });
 document.addEventListener('click',function(e){
  var b=e.target.closest('[data-zoom-escala]');
  if(b){var v=zoom.querySelector('.pub-zoom-v'),on=!v.classList.contains('is-cerca');v.classList.toggle('is-cerca',on);b.setAttribute('aria-pressed',on?'true':'false');b.textContent=on?'Ajustar':'Acercar';return}
  // un enlace a la fuente cierra el diálogo y lleva a la referencia
  if(zoom&&zoom.open&&e.target.closest('.pub-zoom-x a[href^="#"]'))zoom.close();
 });
 if(zoom)zoom.addEventListener('click',function(e){if(e.target===zoom)zoom.close()});
 // cerrar el menú de descarga al elegir o al hacer clic fuera
 document.addEventListener('click',function(e){[].slice.call(document.querySelectorAll('.pub-t-dl[open]')).forEach(function(d){if(!d.contains(e.target)||e.target.closest('a'))d.removeAttribute('open')})});

 // 4) Tabla de entidades: búsqueda y ordenamiento
 var tbl=document.querySelector('table[data-ordenable]');
 if(tbl){
  var tb=tbl.tBodies[0],q=document.querySelector('[data-tbl-q]'),cnt=document.querySelector('[data-tbl-n]');
  var norm=function(s){return (s||'').normalize('NFD').replace(/[̀-ͯ]/g,'').toLowerCase()};
  if(q)q.addEventListener('input',function(){var t=norm(q.value),n=0;
   [].slice.call(tb.rows).forEach(function(r){var ok=!t||norm(r.getAttribute('data-nombre')).indexOf(t)>-1;r.hidden=!ok;if(ok)n++});
   if(cnt)cnt.textContent=n===1?'1 entidad':n+' entidades'});
  [].slice.call(tbl.querySelectorAll('.pub-sort')).forEach(function(b){b.addEventListener('click',function(){
   var col=+b.getAttribute('data-col'),num=b.getAttribute('data-tipo')==='num',th=b.parentNode;
   var dir=th.getAttribute('aria-sort')==='ascending'?'descending':(th.getAttribute('aria-sort')==='descending'?'ascending':(num?'descending':'ascending'));
   [].slice.call(tbl.querySelectorAll('thead th')).forEach(function(x){x.setAttribute('aria-sort','none')});th.setAttribute('aria-sort',dir);
   var filas=[].slice.call(tb.rows),k=function(r){var v=r.cells[col].getAttribute('data-v');return num?+v:norm(v)};
   filas.sort(function(a,c){var x=k(a),y=k(c);var o=x<y?-1:x>y?1:0;if(o===0)o=norm(a.getAttribute('data-nombre'))<norm(c.getAttribute('data-nombre'))?-1:1;return dir==='ascending'?o:-o});
   filas.forEach(function(r){tb.appendChild(r)});track('table_sort',{column:col,order:dir});
  })});
  if(location.hash==='#tabla-entidades'){var dt=document.getElementById('tabla-entidades');if(dt)dt.open=true}
 }

 // 5) Barra de contacto discreta en móvil
 var mb=document.querySelector('.mbar');
 if(mb&&document.body.classList.contains('pub')){
  var y0=window.scrollY,r2=0;
  window.addEventListener('scroll',function(){if(r2)return;r2=requestAnimationFrame(function(){r2=0;var y=window.scrollY;
   if(y>480&&y>y0+6)mb.classList.add('is-oculta');else if(y<y0-6||y<480)mb.classList.remove('is-oculta');y0=y})},{passive:true});
 }
 // 6. Enlaces con ancla: al terminar de cargar las tipografías (Source Serif 4 cambia la altura del texto)
 //    se vuelve a situar el destino, salvo que la persona ya se haya desplazado por su cuenta.
 var dest=location.hash&&document.getElementById(decodeURIComponent(location.hash.slice(1)));
 if(dest){
  var movio=false,marcar=function(){movio=true};
  ['wheel','touchstart','keydown','mousedown'].forEach(function(t){window.addEventListener(t,marcar,{once:true,passive:true})});
  var situar=function(){if(!movio)dest.scrollIntoView()};
  if(document.fonts&&document.fonts.ready)document.fonts.ready.then(situar);
  window.addEventListener('load',function(){situar();setTimeout(situar,250)});
 }
})();
