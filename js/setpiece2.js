/* Set piece 2 toggle: "activity" or "customers" view of a report. Plain JS, under 1 KB. Without JS both panels show. */
(function(){
var t=document.querySelectorAll('.sp2-tab'),p=document.querySelectorAll('.sp2-panel');
if(!t.length)return;
function show(i,focus){
  for(var k=0;k<t.length;k++){var on=k===i;t[k].setAttribute('aria-selected',on?'true':'false');t[k].tabIndex=on?0:-1;p[k].hidden=!on}
  if(focus)t[i].focus();
}
for(var i=0;i<t.length;i++){(function(i){
  t[i].addEventListener('click',function(){show(i)});
  t[i].addEventListener('keydown',function(e){
    var n=null;if(e.key==='ArrowRight'||e.key==='ArrowDown')n=(i+1)%t.length;else if(e.key==='ArrowLeft'||e.key==='ArrowUp')n=(i+t.length-1)%t.length;else if(e.key==='Home')n=0;else if(e.key==='End')n=t.length-1;
    if(n!==null){e.preventDefault();show(n,true)}
  });
})(i)}
show(0);
})();
