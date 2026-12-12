(function(){
  var all=function(){return document.querySelectorAll('details.mod,details.topic')};
  document.getElementById('expandAll').onclick=function(){all().forEach(function(d){d.open=true})};
  document.getElementById('collapseAll').onclick=function(){all().forEach(function(d){d.open=false})};
  // open the topic that matches a #hash
  try{
    var h=(location.hash||'').slice(1); if(h){var d=document.getElementById('d-'+h); if(d){d.open=true;}}
  }catch(e){}
  // accuracy chips from localStorage (written by the quiz)
  try{
    var st=JSON.parse(localStorage.getItem('bacse104:acc')||'{}'), tot=0, ok=0;
    Object.keys(st).forEach(function(k){
      var v=st[k]; tot+=v.t; ok+=v.c;
      var el=document.querySelector('[data-chip="'+k+'"]'); if(!el||!v.t) return;
      var p=Math.round(100*v.c/v.t); el.hidden=false; el.textContent=p+'% ('+v.c+'/'+v.t+')';
      el.className='chip '+(p>=75?'good':p>=50?'mid':'bad');
    });
    if(tot) document.getElementById('overall').textContent=Math.round(100*ok/tot)+'%';
  }catch(e){}
})();
