/* Sin Sesgo · México, en datos 003 · «¿Cuánto trabajan realmente los mexicanos?»
   Interacción de dos piezas prerenderizadas (se leen sin JavaScript):
   1) Histograma de horas: cursor, toque o flechas del teclado → lectura de cada barra.
   2) Dispersión de 107 ocupaciones: selector, atajos A–E o clic en un punto → lectura de la ocupación.
   Datos en <script type="application/json" id="pj-datos"> (los mismos agregados que se descargan). */
(function(){
 var el=document.getElementById('pj-datos');if(!el)return;
 var D;try{D=JSON.parse(el.textContent)}catch(e){return}
 var num=function(n){return Math.round(n).toLocaleString('es-MX')},f=function(x,n){return x.toFixed(n===undefined?1:n)},money=function(x){return '$'+x.toFixed(2)};

 // ---------- 1) Histograma ----------
 var vals=[];for(var i=1;i<85;i++)vals.push(D.horas[i]||0);
 var resto=0;Object.keys(D.horas).forEach(function(k){if(+k>=85)resto+=D.horas[k]});vals.push(resto);
 var G={ancho:{w:900,x0:40,x1:888},movil:{w:380,x0:30,x1:372}};
 var box=document.querySelector('[data-pj-hist]'),out=document.querySelector('[data-pj-hread]'),act=47;
 function lee(i){
  act=Math.max(0,Math.min(84,i));
  out.textContent=(act===84?'85 horas o más':(act+1)+(act===0?' hora':' horas'))+'  ·  '+num(vals[act])+' personas  ·  '+f(vals[act]*100/D.base,2)+'%';
  [].slice.call(box.querySelectorAll('.pj-hb')).forEach(function(r){r.classList.toggle('is-act',+r.getAttribute('data-i')===act)});
 }
 function visible(){return [].slice.call(box.querySelectorAll('svg.pj-hist')).filter(function(s){return s.getBoundingClientRect().width>0})[0]}
 if(box&&out){
  var desde=function(e){var s=visible();if(!s)return;var g=G[s.getAttribute('data-modo')],r=s.getBoundingClientRect(),x=(e.clientX-r.left)*g.w/r.width;
   lee(Math.floor(85*(x-g.x0)/(g.x1-g.x0)))};
  box.addEventListener('pointermove',function(e){if(e.pointerType==='mouse')desde(e)});
  box.addEventListener('pointerdown',desde);
  box.addEventListener('keydown',function(e){
   var d={ArrowRight:1,ArrowLeft:-1,ArrowUp:1,ArrowDown:-1,PageUp:10,PageDown:-10}[e.key];
   if(e.key==='Home'){lee(0);e.preventDefault()}else if(e.key==='End'){lee(84);e.preventDefault()}else if(d){lee(act+d);e.preventDefault()}
  });
  lee(47);
 }

 // ---------- 2) Dispersión ----------
 var Q=D.q,pick=document.querySelector('[data-pj-pick]'),read=document.querySelector('[data-pj-read]');
 if(!pick||!read)return;
 function elige(k,foco){
  k=String(k);var d=Q[k];if(!d)return;
  pick.value=k;
  read.innerHTML='<b>'+d[0]+'</b>'+f(d[1])+' h semanales en promedio · '+money(d[2])+' por hora de mediana<small>IC 95% de la mediana de '+money(d[3])+' a '+money(d[4])+' · '+num(d[5])+' casos · Cobertura de '+f(d[6]*100)+'%</small>';
  [].slice.call(document.querySelectorAll('svg[data-pj-sc]')).forEach(function(s){
   var p=s.querySelector('.pj-pt[data-k="'+k+'"]'),c=s.querySelector('.pj-sel');
   if(p&&c){c.setAttribute('cx',p.getAttribute('cx'));c.setAttribute('cy',p.getAttribute('cy'));c.setAttribute('r',(+p.getAttribute('r')+5).toFixed(1))}
  });
  [].slice.call(document.querySelectorAll('[data-pj-elige]')).forEach(function(b){b.setAttribute('aria-pressed',b.getAttribute('data-pj-elige')===k?'true':'false')});
 }
 pick.addEventListener('change',function(){elige(pick.value)});
 document.addEventListener('click',function(e){
  var p=e.target.closest&&e.target.closest('svg[data-pj-sc] .pj-pt');if(p){elige(p.getAttribute('data-k'));return}
  var b=e.target.closest&&e.target.closest('[data-pj-elige]');if(b)elige(b.getAttribute('data-pj-elige'));
 });
 elige(pick.value||'8342');
})();
