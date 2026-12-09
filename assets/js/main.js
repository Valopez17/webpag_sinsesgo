/* Sin Sesgo — comportamiento del sitio
   1) Entradas animadas  2) Menú, acordeón y formulario  3) Hero: fotografías y encabezado */

// 1) Entradas animadas (titulares por palabra, bloques y grupos en cascada)
//    Si algo falla, se retira la clase "js" y todo el contenido queda visible.
(function(){
 window.__ss=1;
 var root=document.documentElement;
 if(matchMedia('(prefers-reduced-motion:reduce)').matches){root.classList.remove('js');return}
 try{
  var splitWords=function(el){var i=0;
   (function walk(n){Array.prototype.slice.call(n.childNodes).forEach(function(c){
    if(c.nodeType===3){var f=document.createDocumentFragment();
     c.textContent.split(/(\s+)/).forEach(function(t){
      if(!t)return;if(/^\s+$/.test(t)){f.appendChild(document.createTextNode(' '));return}
      var w=document.createElement('span');w.className='sw';w.setAttribute('aria-hidden','true');
      var s=document.createElement('span');s.textContent=t;s.style.setProperty('--i',i++);w.appendChild(s);f.appendChild(w)});
     c.parentNode.replaceChild(f,c)}
    else if(c.nodeType===1)walk(c)})})(el)};
  document.querySelectorAll('[data-split]').forEach(function(el){el.setAttribute('aria-label',el.textContent.replace(/\s+/g,' ').trim());splitWords(el)});
  document.querySelectorAll('[data-stagger]').forEach(function(g){Array.prototype.forEach.call(g.children,function(c,i){c.style.setProperty('--i',i)})});
  var tg=Array.prototype.slice.call(document.querySelectorAll('[data-split],[data-r],[data-stagger]'));
  // retraso escalonado (100 ms) entre elementos hermanos: kicker, título, descripción…
  tg.forEach(function(el){var p=el.parentNode,n=p.__n||0;p.__n=n+1;el.style.setProperty('--d',Math.min(n,3)*100+'ms')});
  if('IntersectionObserver' in window){
   var io=new IntersectionObserver(function(es){es.forEach(function(e){
    if(e.isIntersecting||e.boundingClientRect.top<0){e.target.classList.add('is-in');io.unobserve(e.target)}})},{threshold:.15,rootMargin:'0px 0px -6% 0px'});
   tg.forEach(function(el){io.observe(el)})}
  else tg.forEach(function(el){el.classList.add('is-in')});
 }catch(err){root.classList.remove('js')}
})();

// 2) Interfaz
(function(){
 var mb=document.querySelector('.menu-btn'),ul=document.getElementById('menu');
 function setMenu(o){ul.classList.toggle('open',o);mb.setAttribute('aria-expanded',o);mb.textContent=o?'Cerrar':'Menú';document.body.style.overflow=o?'hidden':''}
 mb.onclick=function(){setMenu(!ul.classList.contains('open'))};
 ul.onclick=function(e){if(e.target.closest('a'))setMenu(false)};
 addEventListener('keydown',function(e){if(e.key==='Escape')setMenu(false)});
 document.querySelectorAll('.svc>button').forEach(function(b){b.onclick=function(){var s=b.parentElement,o=s.dataset.open!=='true';s.dataset.open=o;b.setAttribute('aria-expanded',o)}});
 // form (prototype, no network)
 document.getElementById('cf').onsubmit=function(e){e.preventDefault();var f=e.target,ok=document.getElementById('ok');
  if(!f.n.value.trim()||!/\S+@\S+\.\S+/.test(f.e.value)){ok.textContent='Escribe tu nombre y un correo válido para continuar.';return}
  ok.textContent='Este formulario todavía no envía mensajes. Escríbenos a contacto@sinsesgo.com.'};

})();

(function(){
 var hd=document.querySelector('header'),hero=document.getElementById('hero');
 function sc(){hd.classList.toggle('solid',scrollY>hero.offsetHeight-90)}addEventListener('scroll',sc,{passive:true});addEventListener('resize',sc);sc();
 var S=[].slice.call(hero.querySelectorAll('.s')),W=['México','la Gen Z','los compradores'],V=['decide','decide','deciden'],vw=document.getElementById('vw'),vb=document.getElementById('vb'),w4=hero.querySelector('.w4'),pz=document.getElementById('pz'),i=0,paused=false,t;
 function go(){var n=(i+1)%S.length;S[i].classList.remove('on');S[n].classList.add('on');
  var ch=vb.textContent!==V[n];vw.classList.add('out');if(ch)vb.classList.add('out');
  setTimeout(function(){vw.textContent=W[n];w4.classList.toggle('lg',n===2);vw.classList.remove('out');vw.classList.add('pre');
   if(ch){vb.textContent=V[n];vb.classList.remove('out');vb.classList.add('pre')}
   void vw.offsetWidth;vw.classList.remove('pre');vb.classList.remove('pre')},280);i=n}
 function loop(){clearTimeout(t);if(paused||document.hidden)return;t=setTimeout(function(){go();loop()},4500)}
 pz.onclick=function(){paused=!paused;pz.textContent=paused?'▶':'❚❚';pz.setAttribute('aria-label',paused?'Reanudar la secuencia de fotografías':'Pausar la secuencia de fotografías');loop()};
 document.addEventListener('visibilitychange',loop);loop();
})();

// 4) Modal "Hablemos" (por pasos; prototipo sin envío)
(function(){
 var d=document.getElementById('mdl');
 if(!d||typeof d.showModal!=='function')return;
 var f=document.getElementById('mf'),panes=[].slice.call(d.querySelectorAll('.mdl-pane')),n=document.getElementById('mdl-n'),
  q=document.getElementById('mdl-q'),sub=document.getElementById('mdl-sub'),nx=document.getElementById('mdl-next'),bk=document.getElementById('mdl-back'),ok=document.getElementById('mdl-ok'),
  Q=['¿Qué quieres entender?','¿Para qué ámbito?','¿Cómo te contactamos?'],step=0,last=null;
 function valid(){
  if(step<2)return !!f.querySelector('.mdl-pane[data-step="'+(step+1)+'"] input:checked');
  return !!f.n.value.trim()&&/\S+@\S+\.\S+/.test(f.e.value)}
 function show(i,focus){step=i;panes.forEach(function(p,k){p.hidden=k!==i});
  n.textContent=(i+1)+' DE 3';q.textContent=Q[i];sub.hidden=i>0;ok.textContent='';
  bk.hidden=i===0;nx.firstChild.nodeValue=i===2?'Enviar ':'Continuar ';nx.disabled=!valid();
  if(focus)q.focus()}
 function open(){last=document.activeElement;f.reset();show(0,false);d.showModal();document.documentElement.classList.add('mdl-open');q.focus()}
 function close(){d.close()}
 d.addEventListener('close',function(){document.documentElement.classList.remove('mdl-open');if(last&&last.focus)last.focus()});
 d.addEventListener('click',function(e){if(e.target===d||!e.target.closest('.mdl-card'))close()});
 document.getElementById('mdl-x').onclick=close;
 document.querySelectorAll('[data-modal]').forEach(function(a){a.addEventListener('click',function(e){e.preventDefault();open()})});
 f.addEventListener('input',function(){nx.disabled=!valid()});
 f.addEventListener('change',function(){nx.disabled=!valid()});
 bk.onclick=function(){show(step-1,true)};
 f.onsubmit=function(e){e.preventDefault();if(!valid()){ok.textContent='Escribe tu nombre y un correo válido para continuar.';return}
  if(step<2){show(step+1,true);return}
  ok.textContent='Este formulario todavía no envía mensajes. Escríbenos a contacto@sinsesgo.com.'}
})();
