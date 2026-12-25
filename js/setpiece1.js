/* Set piece 1 (Nehemiah, 2026-12-22): "Customers, Not Leads". Scroll position scrubs the picture:
   phone-number dots -> most fade -> a few turn copper -> they travel onto the calendar and fill a slot.
   Only sets CSS variables; CSS moves transform + opacity. Reduced motion: stays on the finished picture, nothing moves. */
(function(){
var sec=document.getElementById('customers');
if(!sec||matchMedia('(prefers-reduced-motion: reduce)').matches)return;
var track=sec.querySelector('.track'),pin=sec.querySelector('.pin'),st=sec.querySelector('.stage'),dots=st.querySelector('.dots'),
    ws=[].slice.call(dots.querySelectorAll('.w')),sl=[].slice.call(st.querySelectorAll('.slot.b')),ph=[].slice.call(sec.querySelectorAll('.phases li')),
    cur=-1,tick=false;
sec.classList.add('sp-on');
function cl(v){return v<0?0:v>1?1:v}
function measure(){
  var D=dots.getBoundingClientRect();
  ws.forEach(function(w){var s=sl[+w.getAttribute('data-s')].getBoundingClientRect();
    w.style.setProperty('--dx',(s.left+s.width/2-(D.left+w.offsetLeft+w.offsetWidth/2))+'px');
    w.style.setProperty('--dy',(s.top+s.height/2-(D.top+w.offsetTop+w.offsetHeight/2))+'px')});
}
function set(k,v){st.style.setProperty(k,v)}
function update(){
  var R=track.getBoundingClientRect(),top=parseFloat(getComputedStyle(pin).top)||0,span=R.height-pin.offsetHeight,
      p=span>0?cl((top-R.top)/span):0,t=cl((p-.45)/.4),f=cl((p-.12)/.3);
  set('--f',f);set('--c',f);
  set('--ex',1-Math.pow(1-t,3));                                   // sideways: fast, then eases in
  set('--ey',t<.5?4*t*t*t:1-Math.pow(-2*t+2,3)/2);                 // down: slow start, so the path curves
  set('--s',cl((p-.85)/.1));set('--g',cl((p-.84)/.06));
  var i=p<.15?0:p<.45?1:p<.85?2:3;
  if(i!==cur){cur=i;ph.forEach(function(li,k){li.classList.toggle('on',k===i)})}
}
function onScroll(){if(!tick){tick=true;requestAnimationFrame(function(){tick=false;update()})}}
addEventListener('scroll',onScroll,{passive:true});
addEventListener('resize',function(){measure();update()},{passive:true});
measure();update();
})();
