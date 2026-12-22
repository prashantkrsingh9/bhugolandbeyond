(function(){
  var units=[].slice.call(document.querySelectorAll('details.unit'));
  if(location.hash){var t=document.querySelector(location.hash);if(t&&t.tagName==='DETAILS')t.open=true;}
  window.addEventListener('hashchange',function(){var t=document.querySelector(location.hash);if(t&&t.tagName==='DETAILS')t.open=true;});
  var o=document.querySelector('[data-open]'),c=document.querySelector('[data-close]');
  if(o)o.onclick=function(){units.forEach(function(u){u.open=true;});};
  if(c)c.onclick=function(){units.forEach(function(u){u.open=false;});};
  var f=document.querySelector('[data-filter]'),empty=document.querySelector('.empty');
  if(!f)return;
  f.addEventListener('input',function(){
    var q=f.value.trim().toLowerCase(),any=false;
    units.forEach(function(u){
      var title=u.querySelector('summary').textContent.toLowerCase(),hit=0;
      u.querySelectorAll('.topics li').forEach(function(li){
        var m=!q||title.indexOf(q)>-1||li.textContent.toLowerCase().indexOf(q)>-1;
        li.hidden=!m; if(m)hit++;
      });
      u.hidden=q&&!hit; if(!u.hidden)any=true;
      if(q)u.open=hit>0;
    });
    document.querySelectorAll('h2.paper').forEach(function(h){
      var n=h.nextElementSibling,vis=false;
      while(n&&n.tagName==='DETAILS'){if(!n.hidden)vis=true;n=n.nextElementSibling;}
      h.hidden=!vis;
    });
    if(empty)empty.hidden=any;
  });
})();
