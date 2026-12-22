/* Sin Sesgo — Publicaciones («México, en datos»)
   1) Biblioteca: filtro por categoría (solo aparece con dos o más categorías con contenido).
   2) Índice: lateral (≥1280 px) y desplegable compacto; marca la sección activa durante la lectura.
   3) Barra de cada gráfica: ampliar, datos, descargar, copiar enlace y citar.
   4) Tabla de entidades: plegada, con búsqueda y ordenamiento.
   5) Móvil: la barra de contacto se oculta al bajar y reaparece al subir.
   7) Matriz interactiva (data-pub-matriz): ordena las entidades por la preocupación elegida (de mayor a menor, valor sin
      redondear, empate alfabético) con la columna nacional fija; destaca una entidad; muestra IC 95 % y precisión con
      ratón, teclado o toque; comparte el estado en la URL (?orden=…&entidad=…).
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
   var src=fig.querySelector('.v-w .pub-svg')||fig.querySelector('.v-w .pub-html');if(!src)return;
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
   [].slice.call(fig.querySelectorAll('.pub-fig-note,.pub-fig-ref')).filter(function(n){return !n.parentElement.closest('.pub-fig-note')}).forEach(function(n){x.appendChild(n.cloneNode(true))});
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
 // 7) Matriz interactiva
 [].slice.call(document.querySelectorAll('[data-pub-matriz]')).forEach(function(mx){
  var tabla=mx.querySelector('table'),hr=tabla.tHead.rows[0],filas=[].slice.call(tabla.tBodies[0].rows);
  var selO=mx.querySelector('[data-mx-orden]'),selD=mx.querySelector('[data-mx-destacar]'),est=mx.querySelector('[data-mx-estado]'),det=mx.querySelector('[data-mx-detalle]');
  var scroll=mx.querySelector('.pub-mx-s'),nombres={};
  [].slice.call(hr.cells).forEach(function(th){var e=th.getAttribute('data-ent');if(e)nombres[e]=th.textContent});
  var alfa=[].slice.call(hr.cells).filter(function(th){return th.hasAttribute('data-i')}).map(function(th){return th.getAttribute('data-ent')});
  var col=function(fila,ent){return fila.querySelector('td[data-ent="'+ent+'"]')};
  var estado={orden:'',destacar:''};
  var temaTxt=function(t){var o=selO.querySelector('option[value="'+t+'"]');return o?o.textContent:''};
  function ordenar(tema){
   var ents=alfa.slice();
   if(tema){var f=tabla.querySelector('tr[data-tema="'+tema+'"]');if(!f)return;
    ents.sort(function(a,b){var d=parseFloat(col(f,b).getAttribute('data-v'))-parseFloat(col(f,a).getAttribute('data-v'));
     return d!==0?d:nombres[a].localeCompare(nombres[b],'es')})}
   // reordena las columnas: Nacional queda fija en segundo lugar
   ents.forEach(function(e){hr.appendChild(hr.querySelector('th[data-ent="'+e+'"]'))});
   filas.forEach(function(r){ents.forEach(function(e){r.appendChild(col(r,e))})});
   filas.forEach(function(r){var b=r.querySelector('[data-mx-tema]'),on=r.getAttribute('data-tema')===tema;b.setAttribute('aria-pressed',on?'true':'false');r.classList.toggle('is-orden',on)});
   estado.orden=tema||'';selO.value=estado.orden;
   est.textContent=tema?'Entidades ordenadas de mayor a menor por «'+temaTxt(tema)+'». Nacional permanece fija.':'Entidades en orden alfabético. Elige una preocupación, o toca su nombre en la tabla, para ordenarlas de mayor a menor.';
  }
  function destacar(ent){
   [].slice.call(tabla.querySelectorAll('.is-dest')).forEach(function(c){c.classList.remove('is-dest')});
   estado.destacar=ent||'';selD.value=estado.destacar;
   if(ent){[].slice.call(tabla.querySelectorAll('[data-ent="'+ent+'"]')).forEach(function(c){c.classList.add('is-dest')});
    var th=hr.querySelector('th[data-ent="'+ent+'"]'),fijo=hr.cells[0].offsetWidth+hr.cells[1].offsetWidth;
    if(th)scroll.scrollLeft=Math.max(0,th.offsetLeft-fijo-24)}
  }
  function url(){var q=[];if(estado.orden)q.push('orden='+estado.orden);if(estado.destacar)q.push('entidad='+estado.destacar);
   return location.origin+location.pathname+(q.length?'?'+q.join('&'):'')+'#explorador'}
  function guardar(){try{history.replaceState(null,'',url().replace(location.origin,'').replace(/#explorador$/,location.hash))}catch(e){}}
  selO.addEventListener('change',function(){ordenar(selO.value);scroll.scrollLeft=0;guardar();track('matrix_sort',{topic:selO.value||'alfabetico',source:'selector'})});
  selD.addEventListener('change',function(){destacar(selD.value);guardar();track('matrix_highlight',{state:selD.value||'ninguna'})});
  tabla.addEventListener('click',function(e){var b=e.target.closest('[data-mx-tema]');if(b){var t=b.getAttribute('data-mx-tema');ordenar(estado.orden===t?'':t);scroll.scrollLeft=0;guardar();track('matrix_sort',{topic:estado.orden||'alfabetico',source:'fila'});return}
   var c=e.target.closest('td');if(c)enfocar(c)});
  mx.querySelector('[data-mx-restablecer]').addEventListener('click',function(){ordenar('');destacar('');scroll.scrollLeft=0;guardar();detalle(null);track('matrix_reset',{})});
  mx.querySelector('[data-mx-compartir]').addEventListener('click',function(){copiar(url(),this,'Enlace copiado');track('matrix_share',{topic:estado.orden||'alfabetico',state:estado.destacar||'ninguna'})});
  // Detalle de la celda: IC 95 %, CV y precisión (teclado, ratón y toque)
  function detalle(c){
   if(!c){det.innerHTML='<p>Selecciona una celda, con el ratón, el teclado o un toque, para ver su intervalo de confianza al 95\u00a0% y su precisión.</p>';return}
   var ent=c.getAttribute('data-ent'),tema=c.parentNode.querySelector('[data-mx-tema]').textContent,p=c.getAttribute('data-p');
   det.innerHTML='<p><b>'+nombres[ent]+' · '+tema+'</b> <span class="v">'+c.firstChild.textContent+'\u00a0%</span>'+
    '<span>IC 95\u00a0%: '+c.getAttribute('data-ic')+'\u00a0%</span><span>CV: '+c.getAttribute('data-cv')+'\u00a0%</span>'+
    '<span class="p'+(p!=='alta'?' is-mod':'')+'">Precisión '+p+'</span></p>'+
    (ent!=='nacional'?'<a href="/encuestas-electorales#'+ent+'" data-ev="servicio" data-loc="pub-explorador">Encuestas en '+nombres[ent]+' →</a>':'');
  }
  // Recorrido con teclado (índice móvil): flechas, Inicio/Fin; Intro o espacio sobre una celda muestra su detalle
  var activa=null;
  function enfocar(c){if(activa)activa.tabIndex=-1;activa=c;c.tabIndex=0;c.focus({preventScroll:false});detalle(c)}
  var primera=filas[0].querySelector('td');primera.tabIndex=0;activa=primera;
  tabla.addEventListener('focusin',function(e){var c=e.target.closest('td');if(c&&c!==activa)enfocar(c);else if(c)detalle(c)});
  tabla.addEventListener('keydown',function(e){
   var c=e.target.closest('td,th');if(!c)return;var r=c.parentNode,i=[].indexOf.call(r.cells,c),fs=[].slice.call(tabla.rows),j=fs.indexOf(r),dst=null;
   if(e.key==='ArrowRight')dst=r.cells[i+1];else if(e.key==='ArrowLeft')dst=i>1?r.cells[i-1]:(r.cells[0].querySelector('button')||null);
   else if(e.key==='ArrowDown')dst=fs[j+1]&&fs[j+1].cells[i];else if(e.key==='ArrowUp')dst=j>1?fs[j-1].cells[i]:null;
   else if(e.key==='Home')dst=r.cells[1];else if(e.key==='End')dst=r.cells[r.cells.length-1];
   if(c.tagName==='TH'&&e.key==='ArrowRight')dst=r.cells[1];
   if(dst){e.preventDefault();if(dst.tagName==='TD')enfocar(dst);else if(dst.focus)dst.focus()}
  });
  // Estado inicial desde la URL (?orden=…&entidad=…)
  var q=new URLSearchParams(location.search),o=q.get('orden'),d=q.get('entidad');
  if(o&&selO.querySelector('option[value="'+o+'"]'))ordenar(o);
  if(d&&selD.querySelector('option[value="'+d+'"]'))destacar(d);
  // En pantallas anchas la matriz aprovecha el espacio a la derecha de la columna de lectura
  function ancho(){mx.style.removeProperty('--mx-extra');var r=mx.getBoundingClientRect(),pad=parseFloat(getComputedStyle(document.querySelector('.pub-art')).paddingRight)||24;
   var extra=Math.max(0,document.documentElement.clientWidth-pad-r.right);mx.style.setProperty('--mx-extra',extra+'px')}
  ancho();window.addEventListener('resize',ancho);
 });
})();

/* 8) Firma del artículo: «me gusta» y compartir con contador.
   Contadores en /api/reacciones (Durable Object del Worker). El «me gusta» de cada navegador se recuerda en
   localStorage (ss_like:<slug>) para poder quitarlo; no se guarda ni se envía ningún dato personal.
   Si la API no responde, los botones siguen funcionando y los contadores no se muestran. */
(function(){
 var box=document.querySelector('[data-firma]');if(!box)return;
 var slug=box.getAttribute('data-firma'),like=box.querySelector('[data-firma-like]'),share=box.querySelector('[data-firma-share]'),msg=box.querySelector('.firma-msg');
 var key='ss_like:'+slug,track=function(n,p){if(window.SSTrack)window.SSTrack(n,p||{})};
 var get=function(){try{return localStorage.getItem(key)==='1'}catch(e){return false}};
 var set=function(v){try{v?localStorage.setItem(key,'1'):localStorage.removeItem(key)}catch(e){}};
 var cuenta={likes:null,shares:null};
 var pinta=function(){
  // nombre accesible: texto oculto («Me gusta», «Compartir») + contador visible
  ['likes','shares'].forEach(function(k){
   var n=cuenta[k],b=box.querySelector('[data-firma-n="'+k+'"]');
   if(typeof n==='number'&&n>0){b.textContent=n>999?(Math.floor(n/100)/10)+'k':String(n);b.hidden=false}else b.hidden=true;
  });
  like.setAttribute('aria-pressed',get()?'true':'false');
 };
 var api=function(accion){
  return fetch('/api/reacciones'+(accion?'':'?slug='+encodeURIComponent(slug)),accion?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({slug:slug,accion:accion})}:{})
   .then(function(r){return r.ok?r.json():null}).then(function(d){if(d&&d.ok){cuenta.likes=d.likes;cuenta.shares=d.shares;pinta()}}).catch(function(){});
 };
 var aviso=function(t){msg.textContent=t;clearTimeout(aviso.t);aviso.t=setTimeout(function(){msg.textContent=''},2600)};
 pinta();api();
 like.addEventListener('click',function(){
  var on=!get();set(on);
  if(typeof cuenta.likes==='number')cuenta.likes=Math.max(0,cuenta.likes+(on?1:-1));
  pinta();
  if(on){like.classList.remove('is-pop');void like.offsetWidth;like.classList.add('is-pop');track('article_like',{item_id:slug})}
  api(on?'like':'unlike');
 });
 share.addEventListener('click',function(){
  var url=location.origin+location.pathname,titulo=document.title;
  var hecho=function(metodo){
   if(typeof cuenta.shares==='number'){cuenta.shares++;pinta()}
   track('share',{method:metodo,content_type:'article',item_id:slug});api('share');
  };
  if(navigator.share){navigator.share({title:titulo,url:url}).then(function(){hecho('nativo')},function(){});return}
  var copiado=function(){aviso('Enlace copiado');hecho('copiar_enlace')};
  if(navigator.clipboard&&window.isSecureContext){navigator.clipboard.writeText(url).then(copiado,function(){window.prompt('Copia el enlace:',url)})}
  else window.prompt('Copia el enlace:',url);
 });
})();
