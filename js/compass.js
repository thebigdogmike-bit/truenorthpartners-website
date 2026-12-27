/* Compass Thread core (Nehemiah, 2026-12-21). No library: ~2 KB, CSS does the motion.
   Purpose: the header compass points the way. It leans toward each step of "How it works" (Know, Reply, Talk, Measure)
   and, at the end of the page, swings and settles on the "Let's talk" button. Only transform + opacity ever move.
   Reduced motion ("still"): no movement; the needle simply points at the button, steps light up with a 200 ms fade. */
(function(){
var d=document,r=d.documentElement,n=d.getElementById('n');
if(!n)return;
var btn=d.querySelector('header.top .btn'),cmp=d.querySelector('.cmp'),th=d.querySelector('.thread'),
    lab=d.querySelector('.bearing'),route=d.querySelector('.route'),steps=[].slice.call(d.querySelectorAll('.route li')),
    endEl=d.getElementById('contact')||d.getElementById('talk')||d.querySelector('footer'),
    NAMES=['Know','Reply','Talk','Measure'],BEAR=[-32,28,-14,18],
    still=window.matchMedia('(prefers-reduced-motion: reduce)').matches,
    settled=false,cur=-2,tick=false;
r.classList.add(still?'still':'live');
function aim(deg){n.style.setProperty('--a',deg+'deg')}
function target(){ // clockwise degrees from "up" to the button
  var a=cmp.getBoundingClientRect(),b=btn.getBoundingClientRect();
  return Math.round(Math.atan2((b.left+b.width/2)-(a.left+a.width/2),-((b.top+b.height/2)-(a.top+a.height/2)))*180/Math.PI);
}
function show(i){
  steps.forEach(function(s,k){s.classList.toggle('on',k===i)});
  if(lab){lab.textContent=i>=0?'Bearing '+(i+1)+' of 4 · '+NAMES[i]:'';lab.classList.toggle('on',i>=0)}
}
function found(){
  settled=true;show(-1);n.classList.add('settle');aim(target());
  btn.classList.remove('found');void btn.offsetWidth;btn.classList.add('found');
}
function place(){
  var y=innerHeight*0.6,idx=-1;
  steps.forEach(function(s,k){if(s.getBoundingClientRect().top<y)idx=k});
  var inRoute=steps.length>0&&idx>=0&&route.getBoundingClientRect().bottom>0;
  if(endEl.getBoundingClientRect().top<innerHeight*0.7){if(!settled)found();return}
  var want=inRoute?idx:-1;
  if(settled||want!==cur){settled=false;cur=want;n.classList.remove('settle');show(want);aim(want>=0?BEAR[want]:0)}
}
function progress(){
  var h=r.scrollHeight-innerHeight;
  th.style.setProperty('--p',h>0?Math.min(1,Math.max(0,scrollY/h)):0);
  if(route){var R=route.getBoundingClientRect();route.style.setProperty('--f',Math.min(1,Math.max(0,(innerHeight*0.6-R.top)/R.height)))}
}
if(still){
  aim(target());
  addEventListener('resize',function(){aim(target())},{passive:true});
  if('IntersectionObserver' in window){
    var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting)steps.forEach(function(s){s.classList.toggle('on',s===e.target)})})},{rootMargin:'-40% 0px -50% 0px'});
    steps.forEach(function(s){io.observe(s)});
  }
  return;
}
function onScroll(){if(!tick){tick=true;requestAnimationFrame(function(){tick=false;progress();place()})}}
addEventListener('scroll',onScroll,{passive:true});
addEventListener('resize',function(){if(settled)aim(target())},{passive:true});
progress();place();
})();
