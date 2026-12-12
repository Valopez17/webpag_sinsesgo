/* Sin Sesgo — Publicaciones
   1) Biblioteca: filtro por categoría (sin JS se ven todas; el filtro no crea URLs nuevas, solo ancla #categoria).
   2) Artículo: marca en el índice la sección visible.
   3) Gráficas: copiar enlace directo (#fig-…) y cita.
   4) Tabla de entidades: abierta en escritorio, cerrada en móvil.
   5) Móvil: la barra de contacto se oculta al bajar y reaparece al subir. */
(function(){
 // 1) Filtro de la biblioteca
 var bar=document.querySelector('[data-pub-filtro]');
 if(bar){
  var cards=[].slice.call(document.querySelectorAll('[data-pub-cat]')),btns=[].slice.call(bar.querySelectorAll('button[data-cat]'));
  var empties=[].slice.call(document.querySelectorAll('[data-pub-vacio]'));
  function aplicar(cat,origen){
   btns.forEach(function(b){b.setAttribute('aria-pressed',b.getAttribute('data-cat')===cat?'true':'false')});
   var n=0;cards.forEach(function(c){var ok=cat==='todas'||c.getAttribute('data-pub-cat')===cat;c.hidden=!ok;if(ok)n++});
   empties.forEach(function(e){e.hidden=!(n===0&&e.getAttribute('data-pub-vacio')===cat)});
   if(origen){try{history.replaceState(null,'',cat==='todas'?location.pathname:'#'+cat)}catch(e){}
    if(window.SSTrack)window.SSTrack('publications_filter',{category:cat})}
  }
  btns.forEach(function(b){b.addEventListener('click',function(){aplicar(b.getAttribute('data-cat'),true)})});
  var h=location.hash.slice(1);if(h&&bar.querySelector('button[data-cat="'+h+'"]'))aplicar(h,false);
 }
 // 2) Índice del artículo
 var toc=document.querySelector('.pub-idx');
 if(toc&&'IntersectionObserver' in window){
  var links={};[].slice.call(toc.querySelectorAll('a[href^="#"]')).forEach(function(a){links[a.getAttribute('href').slice(1)]=a});
  var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting&&links[e.target.id]){
   Object.keys(links).forEach(function(k){links[k].removeAttribute('aria-current')});links[e.target.id].setAttribute('aria-current','true')}})},{rootMargin:'-20% 0px -70% 0px'});
  Object.keys(links).forEach(function(id){var el=document.getElementById(id);if(el)io.observe(el)});
 }
 // 3) Copiar enlace y cita de cada gráfica
 var aviso;
 function avisar(t){if(!aviso){aviso=document.createElement('div');aviso.className='pub-cita';aviso.setAttribute('role','status');aviso.setAttribute('aria-live','polite');document.body.appendChild(aviso)}
  aviso.textContent=t;aviso.classList.add('on');clearTimeout(aviso._t);aviso._t=setTimeout(function(){aviso.classList.remove('on')},2200)}
 function copiar(texto,btn){
  var ok=function(){btn.setAttribute('data-ok','');var o=btn.textContent;btn.textContent='Copiado';avisar(btn.getAttribute('data-copiar')==='cita'?'Cita copiada':'Enlace copiado');setTimeout(function(){btn.removeAttribute('data-ok');btn.textContent=o},1800)};
  if(navigator.clipboard&&window.isSecureContext){navigator.clipboard.writeText(texto).then(ok,function(){window.prompt('Copia el texto:',texto)})}
  else{window.prompt('Copia el texto:',texto)}
 }
 var canon=(document.querySelector('link[rel="canonical"]')||{}).href||location.href.split('#')[0];
 var tituloArt=(document.querySelector('h1')||{}).textContent||document.title;
 var pubMeta=document.querySelector('meta[property="article:published_time"]');
 var anio=pubMeta?pubMeta.content.slice(0,4):String(new Date().getFullYear());
 [].slice.call(document.querySelectorAll('.pub-cp')).forEach(function(b){
  b.addEventListener('click',function(){
   var id=b.getAttribute('data-fig'),url=canon+'#'+id;
   var t=b.getAttribute('data-copiar')==='cita'
    ?'Sin Sesgo ('+anio+'). '+b.getAttribute('data-cita')+'. En «'+tituloArt.trim()+'». México, en datos. '+url
    :url;
   copiar(t,b);
   if(window.SSTrack)window.SSTrack('chart_'+(b.getAttribute('data-copiar')==='cita'?'cite':'link'),{chart:id});
  });
 });
 // 4) Tabla desplegable
 var tbl=document.querySelector('.pub-tbl-d');
 if(tbl&&window.matchMedia&&window.matchMedia('(max-width:640px)').matches&&location.hash!=='#tabla')tbl.removeAttribute('open');
 // 5) Barra de contacto discreta en móvil
 var mb=document.querySelector('.mbar');
 if(mb&&document.body.classList.contains('pub')){
  var y0=window.scrollY,raf=0;
  window.addEventListener('scroll',function(){if(raf)return;raf=requestAnimationFrame(function(){raf=0;var y=window.scrollY;
   if(y>480&&y>y0+6)mb.classList.add('is-oculta');else if(y<y0-6||y<480)mb.classList.remove('is-oculta');y0=y})},{passive:true});
 }
})();
