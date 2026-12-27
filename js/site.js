/* Menu toggle + sticky call bar visibility (Nehemiah, 2026-12-23). Plain JS, about 1 KB, no library. */
(function(){
var d=document,r=d.documentElement;r.classList.add('js');
var b=d.querySelector('.menubtn'),m=d.getElementById('menu');
if(b&&m){
  var set=function(o){m.classList.toggle('open',o);b.setAttribute('aria-expanded',o?'true':'false')};
  b.addEventListener('click',function(){set(!m.classList.contains('open'))});
  d.addEventListener('keydown',function(e){if(e.key==='Escape'&&m.classList.contains('open')){set(false);b.focus()}});
  m.addEventListener('click',function(e){if(e.target.tagName==='A')set(false)});
  d.addEventListener('click',function(e){if(m.classList.contains('open')&&!m.contains(e.target)&&!b.contains(e.target))set(false)});
}
var bar=d.getElementById('callbar'),end=d.getElementById('contact')||d.getElementById('talk')||d.querySelector('footer');
if(bar&&end&&'IntersectionObserver' in window){
  new IntersectionObserver(function(es){bar.classList.toggle('away',es[0].isIntersecting)},{threshold:.15}).observe(end);
}
})();
