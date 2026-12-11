/* Sin Sesgo — Páginas de servicio (componentes sv-)
   1) Campo de puntos generativo del héroe  2) Contadores  3) Rejilla de 120 casillas
   Todo respeta prefers-reduced-motion y se detiene fuera de pantalla. */
(function(){
 var RM=matchMedia('(prefers-reduced-motion:reduce)').matches;

 // 1) Campo de puntos: hogares abstractos sobre un territorio; el círculo es una unidad de muestreo.
 var cv=document.getElementById('sv-field');
 if(cv&&cv.getContext){
  var ctx=cv.getContext('2d'),W=0,H=0,dpr=Math.min(window.devicePixelRatio||1,2),pts=[],t=0,run=false,raf=0,last=0;
  var C={ink:'23,33,43',gray:'139,150,160',min:'52,88,164',coral:'242,109,109'};
  // ruido de valor determinista
  function h(x,y){var s=Math.sin(x*127.1+y*311.7)*43758.5453;return s-Math.floor(s)}
  function n(x,y){var i=Math.floor(x),j=Math.floor(y),fx=x-i,fy=y-j,u=fx*fx*(3-2*fx),v=fy*fy*(3-2*fy);
   return (h(i,j)*(1-u)+h(i+1,j)*u)*(1-v)+(h(i,j+1)*(1-u)+h(i+1,j+1)*u)*v}
  function build(){
   var r=cv.getBoundingClientRect();W=r.width;H=r.height;cv.width=W*dpr;cv.height=H*dpr;ctx.setTransform(dpr,0,0,dpr,0,0);
   pts=[];var g=Math.max(16,Math.min(26,W/30));
   for(var y=g/2;y<H;y+=g)for(var x=g/2;x<W;x+=g){
    var nx=x/W,ny=y/H;
    // territorio: dos masas que se tocan + borde irregular
    var m=Math.exp(-((nx-.33)*(nx-.33)/.05+(ny-.42)*(ny-.42)/.09))+Math.exp(-((nx-.7)*(nx-.7)/.045+(ny-.55)*(ny-.55)/.1))+ (n(nx*4,ny*4)-.5)*.7;
    if(m<.42)continue;
    var c=n(nx*3+7,ny*3+3),col=c>.58?'min':c>.42?'gray':'ink';
    pts.push({x:x,y:y,s:(.28+.52*Math.min(1,m))*g*.5,c:col,a:.55+.45*n(nx*9,ny*9),p:h(x,y)*6.28});
   }
  }
  function draw(){
   ctx.clearRect(0,0,W,H);
   var lx=W*(.62+.16*Math.sin(t*.00023)),ly=H*(.42+.14*Math.sin(t*.00031+1)),lr=Math.min(W,H)*.17;
   for(var i=0;i<pts.length;i++){var q=pts[i],dx=q.x-lx,dy=q.y-ly,inL=dx*dx+dy*dy<lr*lr;
    var s=q.s*(1+.08*Math.sin(t*.0012+q.p));
    ctx.beginPath();ctx.arc(q.x,q.y,inL?s*.72:s,0,6.283);
    ctx.fillStyle='rgba('+(inL?C.ink:C[q.c])+','+(inL?.95:q.a)+')';ctx.fill()}
   // tendencia (línea discontinua)
   ctx.setLineDash([9,9]);ctx.lineWidth=2;ctx.strokeStyle='rgba('+C.coral+',.9)';ctx.beginPath();
   for(var x=0;x<=W;x+=8){var y=H*(.82-.5*(x/W))+Math.sin(x/W*5+t*.0004)*H*.05;x?ctx.lineTo(x,y):ctx.moveTo(x,y)}
   ctx.stroke();ctx.setLineDash([]);
   // lente de muestreo
   ctx.lineWidth=1.5;ctx.strokeStyle='rgba('+C.ink+',1)';ctx.beginPath();ctx.arc(lx,ly,lr,0,6.283);ctx.stroke();
   ctx.beginPath();ctx.moveTo(lx-lr,ly);ctx.lineTo(lx+lr,ly);ctx.moveTo(lx,ly-lr);ctx.lineTo(lx,ly+lr);ctx.stroke();
  }
  function loop(ts){if(!run)return;if(ts-last>33){t=ts;draw();last=ts}raf=requestAnimationFrame(loop)}
  function start(){if(RM||run)return;run=true;raf=requestAnimationFrame(loop)}
  function stop(){run=false;cancelAnimationFrame(raf)}
  build();t=12000;draw();
  addEventListener('resize',function(){build();draw()});
  if('IntersectionObserver' in window)new IntersectionObserver(function(e){e[0].isIntersecting?start():stop()}).observe(cv);else start();
  document.addEventListener('visibilitychange',function(){document.hidden?stop():start()});
 }

 // 2) Contadores: el número final ya está en el HTML; solo se anima si hay movimiento.
 var cs=[].slice.call(document.querySelectorAll('[data-count]'));
 function fmt(v){return Math.round(v).toLocaleString('en-US')}
 function count(el){var to=+el.dataset.count,d=1400,t0=performance.now();
  (function f(n){var k=Math.min(1,(n-t0)/d),e=1-Math.pow(1-k,3);el.textContent=fmt(to*e);if(k<1)requestAnimationFrame(f)})(t0)}
 if(!RM&&'IntersectionObserver' in window){
  var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){count(e.target);io.unobserve(e.target)}})},{threshold:.6});
  cs.forEach(function(el){io.observe(el)})}

 // 3) Rejilla de 120 casillas
 var g=document.getElementById('sv-casillas');
 if(g){var f=document.createDocumentFragment();for(var i=0;i<120;i++){var s=document.createElement('i');s.style.setProperty('--k',i);f.appendChild(s)}g.appendChild(f)}
})();
