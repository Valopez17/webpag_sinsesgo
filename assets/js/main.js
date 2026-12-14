/* Sin Sesgo — comportamiento del sitio
   1) Entradas animadas  2) Menú, acordeón y formulario  3) Hero: fotografías y encabezado */

// 0) Eventos de conversión para Google Tag Manager (dataLayer).
//    whatsapp_click, email_click, quote_start, quote_step y generate_lead (solo con respuesta correcta del servidor).
//    Parámetros: page_path, cta_location, form_id, step y, cuando el CTA o el formulario la indican,
//    state_code (clave de la entidad federativa, p. ej. ZAC). Nunca se envían nombre, correo, teléfono,
//    mensaje ni respuestas del formulario.
(function(){
 window.dataLayer=window.dataLayer||[];
 window.SSTrack=function(name,params){
  var d={event:name,page_path:location.pathname};for(var k in params)if(params[k]!=null&&params[k]!=='')d[k]=params[k];
  try{window.dataLayer.push(d);document.dispatchEvent(new CustomEvent('ss:track',{detail:d}))}catch(e){}};
 document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href]');if(!a)return;
  var h=a.getAttribute('href')||'',loc=a.dataset.loc||'sin-ubicacion';
  if(/^https:\/\/wa\.me\//.test(h))window.SSTrack('whatsapp_click',{cta_location:loc,state_code:a.dataset.entidad});
  else if(/^mailto:/.test(h))window.SSTrack('email_click',{cta_location:loc});
  else if(a.dataset.ev==='servicio')window.SSTrack('service_link_click',{cta_location:loc,link_url:h})},true);
 // ubicación (y entidad, si la hay) del último CTA «Cotiza» usado, para atribuir quote_start y generate_lead
 window.SSLoc='';window.SSEnt='';
 document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('[data-modal]');if(a){window.SSLoc=a.dataset.loc||'sin-ubicacion';window.SSEnt=a.dataset.entidad||'';window.SSSvc=a.dataset.servicio||''}},true);
})();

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

})();

(function(){
 var hd=document.querySelector('header'),hero=document.getElementById('hero');
 if(!hero){hd.classList.add('solid');return} // páginas interiores: cabecera sólida, sin carrusel
 function sc(){hd.classList.toggle('solid',scrollY>hero.offsetHeight-90)}addEventListener('scroll',sc,{passive:true});addEventListener('resize',sc);sc();
 var S=[].slice.call(hero.querySelectorAll('.s')),W=['México','la Gen Z','el electorado'],V=['decide','decide','decide'],vw=document.getElementById('vw'),vb=document.getElementById('vb'),w4=hero.querySelector('.w4'),pz=document.getElementById('pz'),i=0,paused=false,t;
 function go(){var n=(i+1)%S.length;S[i].classList.remove('on');S[n].classList.add('on');
  var ch=vb.textContent!==V[n];vw.classList.add('out');if(ch)vb.classList.add('out');
  setTimeout(function(){vw.textContent=W[n];w4.classList.toggle('lg',n===2);vw.classList.remove('out');vw.classList.add('pre');
   if(ch){vb.textContent=V[n];vb.classList.remove('out');vb.classList.add('pre')}
   void vw.offsetWidth;vw.classList.remove('pre');vb.classList.remove('pre')},280);i=n}
 function warm(){S.forEach(function(s){s.classList.add('rdy')});var b=document.querySelector('.band');if(b)b.classList.add('rdy')}
 if(document.readyState==='complete')setTimeout(warm,600);else addEventListener('load',function(){setTimeout(warm,600)});
 function loop(){clearTimeout(t);if(paused||document.hidden)return;t=setTimeout(function(){if(S[(i+1)%S.length].classList.contains('rdy'))go();loop()},4500)}
 pz.onclick=function(){paused=!paused;pz.textContent=paused?'▶':'❚❚';pz.setAttribute('aria-label',paused?'Reanudar la secuencia de fotografías':'Pausar la secuencia de fotografías');loop()};
 document.addEventListener('visibilitychange',loop);loop();
})();

// 3b) Envío de formularios: Cloudflare Turnstile + POST /api/contact (Worker "sinsesgo")
//     La Site Key es pública. El secreto (TURNSTILE_SECRET_KEY) vive solo en Cloudflare.
(function(){
 var KEY='0x4AAAAAAGnyKYaHKOpj60kl',ACTION='contact',loading=null;
 var NET='No pudimos enviar tu mensaje. Revisa tu conexión e inténtalo de nuevo, o escríbenos a contacto@sinsesgo.com.';
 var CHK='No pudimos completar la verificación de seguridad. Recarga la página e inténtalo de nuevo, o escríbenos a contacto@sinsesgo.com.';
 function load(){
  if(window.turnstile)return Promise.resolve();
  if(!loading)loading=new Promise(function(res,rej){var s=document.createElement('script');s.src='https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit';s.async=true;s.onload=res;s.onerror=function(){loading=null;rej(new Error('turnstile'))};document.head.appendChild(s)});
  return loading}
 function Widget(box){
  var id=null,tok='',waiting=[],self=this;
  function flush(v){var w=waiting;waiting=[];w.forEach(function(f){f(v)})}
  self.ensure=function(){
   if(id!==null)return Promise.resolve();
   return load().then(function(){
    if(id!==null)return;
    id=window.turnstile.render(box,{sitekey:KEY,action:ACTION,theme:'light',size:'flexible',language:'es',appearance:'interaction-only',
     callback:function(t){tok=t;flush(t)},
     'expired-callback':function(){tok=''},
     'timeout-callback':function(){tok=''},
     'error-callback':function(){tok=''}})})};
  // Cada token es de un solo uso: tras cada intento (éxito o error) se pide uno nuevo con reset().
  self.reset=function(){tok='';if(id!==null&&window.turnstile)window.turnstile.reset(id)};
  self.token=function(){
   if(tok)return Promise.resolve(tok);
   return self.ensure().then(function(){
    if(tok)return tok;
    return new Promise(function(res){var done=false,to=setTimeout(function(){if(!done){done=true;res(null)}},20000);
     waiting.push(function(v){if(!done){done=true;clearTimeout(to);res(v)}})})
   }).catch(function(){return null})}}
 // ui: { status(msg), busy(bool, sent), success() }
 function submit(w,payload,ui){
  ui.busy(true);ui.status('Verificando…');
  return w.token().then(function(t){
   if(!t){ui.status(CHK);return false}
   ui.status('Enviando…');payload.turnstileToken=t;
   var ac=new AbortController(),to=setTimeout(function(){ac.abort()},20000);
   return fetch('/api/contact',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload),signal:ac.signal,credentials:'same-origin'})
    .then(function(r){clearTimeout(to);return r.json().catch(function(){return null}).then(function(d){return {r:r,d:d}})})
    .then(function(x){
     if(x.r.ok&&x.d&&x.d.ok===true){ui.success();return true}
     var m=x.d&&x.d.message;
     if(x.d&&x.d.fields){var k=Object.keys(x.d.fields)[0];if(k)m=x.d.fields[k]}
     ui.status(m||NET);return false})
  }).catch(function(){ui.status(NET);return false})
  .then(function(ok){w.reset();ui.busy(false,ok);return ok})}
 window.SSForm={Widget:Widget,submit:submit};

 // Formulario de la sección de contacto
 var cf=document.getElementById('cf');if(!cf)return;
 var ok=document.getElementById('ok'),btn=cf.querySelector('button[type=submit]'),cw=new Widget(document.getElementById('ts-cf'));
 var started=false;cf.addEventListener('focusin',function(){if(!started){started=true;window.SSTrack('quote_start',{form_id:'contacto',cta_location:'formulario-contacto'})}});
 if('IntersectionObserver' in window){new IntersectionObserver(function(en,o){if(en[0].isIntersecting){cw.ensure().catch(function(){});o.disconnect()}},{rootMargin:'600px'}).observe(cf)}
 var busy=false;
 cf.onsubmit=function(e){e.preventDefault();if(busy)return;
  if(!cf.n.value.trim()||!/\S+@\S+\.\S+/.test(cf.e.value)){ok.textContent='Escribe tu nombre y un correo válido para continuar.';return}
  submit(cw,{name:cf.n.value,email:cf.e.value,interest:cf.s.value,message:cf.m.value,website:cf.website.value},
   {status:function(m){ok.textContent=m},busy:function(b){busy=b;btn.disabled=b},
    success:function(){window.SSTrack('generate_lead',{form_id:'contacto',cta_location:'formulario-contacto'});started=false;cf.reset();if(window.SSThanks&&window.SSThanks.show())ok.textContent='';else ok.textContent='Gracias. Recibimos tu mensaje.'}})}
})();

// 3c) Confirmación de envío (ventana independiente)
(function(){
 var t=document.getElementById('thx');
 if(!t||typeof t.showModal!=='function')return;
 var b=document.getElementById('thx-b');
 t.addEventListener('close',function(){if(!document.querySelector('dialog[open]'))document.documentElement.classList.remove('mdl-open')});
 t.addEventListener('click',function(e){if(!e.target.closest('.thx-card'))t.close()});
 b.onclick=function(){t.close();var r=matchMedia('(prefers-reduced-motion:reduce)').matches;window.scrollTo({top:0,behavior:r?'auto':'smooth'})};
 window.SSThanks={show:function(){document.documentElement.classList.add('mdl-open');if(!t.open)t.showModal();b.focus({preventScroll:true});return true}};
})();

// 4) Modal "Cotiza" (por pasos)
(function(){
 var d=document.getElementById('mdl');
 if(!d||typeof d.showModal!=='function')return;
 var f=document.getElementById('mf'),panes=[].slice.call(d.querySelectorAll('.mdl-pane')),n=document.getElementById('mdl-n'),
  q=document.getElementById('mdl-q'),sub=document.getElementById('mdl-sub'),nx=document.getElementById('mdl-next'),bk=document.getElementById('mdl-back'),ok=document.getElementById('mdl-ok'),
  Q=['¿Qué quieres entender?','¿Para qué ámbito?','¿Cómo te contactamos?'],QM='¿Qué cobertura necesitas?',step=0,last=null,busy=false,mw=window.SSForm?new window.SSForm.Widget(document.getElementById('ts-mf')):null;
 function valid(){
  if(step<2)return !!f.querySelector('.mdl-pane[data-step="'+(step+1)+'"] input:checked');
  return !!f.n.value.trim()&&/\S+@\S+\.\S+/.test(f.e.value)}
 // Entidad elegida en el formulario (opcional): clave para medición agregada, nombre para el correo
 function ent(){var o=f.ent&&f.ent.options[f.ent.selectedIndex];return o&&o.getAttribute('data-c')||''}
 // Investigación de mercados: el paso 2 pregunta por cobertura (nacional, regional, estatal, ciudad) en lugar de ámbito electoral
 function mk(){var c=f.querySelector('input[name=s]:checked');return !!c&&c.value==='Investigación de mercados'}
 function scopes(){var m=mk();[].forEach.call(f.querySelectorAll('.mdl-pane[data-step="2"] .opts[data-set]'),function(g){var on=(g.getAttribute('data-set')==='im')===m;
   if(!on)[].forEach.call(g.querySelectorAll('input:checked'),function(x){x.checked=false});g.hidden=!on})}
 function show(i,focus){step=i;scopes();if(i===2&&mw)mw.ensure().catch(function(){});panes.forEach(function(p,k){p.hidden=k!==i});
  n.textContent=(i+1)+' DE 3';q.textContent=i===1&&mk()?QM:Q[i];sub.hidden=i>0;ok.textContent='';
  bk.hidden=i===0;nx.firstChild.nodeValue=i===2?'Enviar ':'Continuar ';nx.disabled=!valid();
  if(focus)q.focus()}
 function open(){last=document.activeElement;f.reset();if(mw)mw.reset();
  if(f.ent&&window.SSEnt){var op=f.ent.querySelector('option[data-c="'+window.SSEnt+'"]');if(op)f.ent.value=op.value}
  if(window.SSSvc){var sv0=f.querySelector('input[name=s][value="'+window.SSSvc+'"]');if(sv0)sv0.checked=true}
  show(0,false);window.SSTrack('quote_start',{form_id:'modal',cta_location:window.SSLoc||'sin-ubicacion',state_code:window.SSEnt});d.showModal();document.documentElement.classList.add('mdl-open');q.focus()}
 function close(){d.close()}
 d.addEventListener('close',function(){if(!document.querySelector('dialog[open]'))document.documentElement.classList.remove('mdl-open');if(last&&last.focus)last.focus()});
 d.addEventListener('click',function(e){if(e.target===d||!e.target.closest('.mdl-card'))close()});
 document.getElementById('mdl-x').onclick=close;
 // Delegado: también funciona con CTA creados o copiados después de cargar (panel del mapa)
 document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('[data-modal]');if(a){e.preventDefault();open()}});
 f.addEventListener('input',function(){nx.disabled=busy||!valid()});
 f.addEventListener('change',function(){nx.disabled=busy||!valid()});
 bk.onclick=function(){show(step-1,true)};
 f.onsubmit=function(e){e.preventDefault();if(busy)return;if(!valid()){ok.textContent='Escribe tu nombre y un correo válido para continuar.';return}
  if(step<2){show(step+1,true);window.SSTrack('quote_step',{form_id:'modal',step:step+1,cta_location:window.SSLoc||'sin-ubicacion',state_code:ent()});return}
  var S=window.SSForm;if(!S){ok.textContent='No pudimos enviar tu mensaje. Escríbenos a contacto@sinsesgo.com.';return}
  var sv=f.querySelector('input[name=s]:checked'),av=f.querySelector('input[name=a]:checked');
  S.submit(mw,{name:f.n.value,email:f.e.value,phone:f.t.value,message:f.m.value,interest:sv?sv.value:'',scope:av?av.value:'',state:f.ent?f.ent.value:'',website:f.website.value},
   {status:function(m){ok.textContent=m},busy:function(b,sent){busy=b;nx.disabled=b||!!sent||!valid()},
    success:function(){window.SSTrack('generate_lead',{form_id:'modal',cta_location:window.SSLoc||'sin-ubicacion',state_code:ent()});f.reset();if(window.SSThanks){ok.textContent='';d.close();window.SSThanks.show()}else ok.textContent='Gracias. Recibimos tu mensaje.'}})}
})();
