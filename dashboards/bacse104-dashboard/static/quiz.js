(function(){
 var Q=QUIZ.questions,back=QUIZ.back,N=Q.length,META=window.META;
 var S=Q.map(function(q){return{sel:null,flag:false,time:0,right:q.options[q.answer]}});
 var cur=0,t0=Date.now(),qs=Date.now(),done=false,order=[];
 var $=function(i){return document.getElementById(i)};
 function esc(s){return String(s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
 function shuffle(a){a=a.slice();for(var i=a.length-1;i>0;i--){var j=Math.floor(Math.random()*(i+1));var t=a[i];a[i]=a[j];a[j]=t}return a}
 function fmt(s){s=Math.round(s);return Math.floor(s/60)+':'+('0'+s%60).slice(-2)}
 function leave(){S[cur].time+=(Date.now()-qs)/1000;qs=Date.now()}
 function go(j){if(j<0||j>=N||(!back&&j<cur))return;leave();cur=j;render()}
 function render(){
  var q=Q[cur],s=S[cur];order[cur]=shuffle(q.options);   // options reshuffled each time the question appears
  $('prog').textContent='Question '+(cur+1)+' of '+N;
  $('qmeta').textContent=(META.subs[q.subtopic]||q.subtopic)+' \u00b7 '+q.bloom;
  $('qtext').textContent=q.question;
  var oc=$('qcode');if(oc)oc.remove();
  if(q.code){var pre=document.createElement('pre');pre.id='qcode';pre.className='code'+(q.lang==='cpp'?' cpp':'');pre.textContent=q.code;$('qtext').after(pre)}
  var h='';order[cur].forEach(function(o,i){h+='<button class="opt'+(s.sel===o?' sel':'')+'" data-i="'+i+'">'+String.fromCharCode(65+i)+'. '+esc(o)+'</button>'});
  $('opts').innerHTML=h;
  [].forEach.call($('opts').children,function(b){b.onclick=function(){var o=order[cur][+b.dataset.i];S[cur].sel=(S[cur].sel===o)?null:o;render2()}});
  $('prev').disabled=!back||cur===0;$('next').disabled=cur===N-1;
  $('flag').textContent=(s.flag?'\u2691 Unflag':'\u2691 Flag for review');
  pal();
 }
 function render2(){[].forEach.call($('opts').children,function(b){b.className='opt'+(order[cur][+b.dataset.i]===S[cur].sel?' sel':'')});pal()}
 function pal(){var h='';for(var i=0;i<N;i++){h+='<button data-j="'+i+'" class="'+(S[i].sel!==null?'answered ':'')+(S[i].flag?'flagged ':'')+(i===cur?'cur':'')+'"'+((!back&&i<cur)?' disabled':'')+'>'+(i+1)+'</button>'}
  $('pal').innerHTML=h;[].forEach.call($('pal').children,function(b){b.onclick=function(){go(+b.dataset.j)}})}
 $('prev').onclick=function(){go(cur-1)};$('next').onclick=function(){go(cur+1)};
 $('clear').onclick=function(){S[cur].sel=null;render2()};
 $('flag').onclick=function(){S[cur].flag=!S[cur].flag;$('flag').textContent=S[cur].flag?'\u2691 Unflag':'\u2691 Flag for review';pal()};
 $('submit').onclick=function(){var un=S.filter(function(x){return x.sel===null}).length;if(un&&!confirm(un+' question(s) unanswered. Submit anyway?'))return;finish()};
 setInterval(function(){if(!done)$('timer').textContent=fmt((Date.now()-t0)/1000)},1000);
 function bars(title,map,labelOf){
  var h='<div class="qbox" style="margin:1rem 0"><b>'+title+'</b>';
  Object.keys(map).forEach(function(k){var v=map[k],p=v.t?Math.round(100*v.c/v.t):0;
   h+='<div class="rrow"><span class="l">'+esc(labelOf(k))+'</span><span class="bar" style="flex:1"><i style="width:'+p+'%"></i></span><span class="v">'+p+'% ('+v.c+'/'+v.t+')</span></div>'});
  return h+'</div>'}
 function finish(){
  leave();done=true;var secs=Math.round((Date.now()-t0)/1000);
  var c=0,w=0,sk=0,topic={},mod={},bl={},sub={};
  var res=Q.map(function(q,i){var s=S[i],st=s.sel===null?-1:(s.sel===s.right?1:0);
   if(st===1)c++;else if(st===0)w++;else sk++;
   [[topic,q.topic],[mod,'M'+q.module],[bl,q.bloom],[sub,q.subtopic]].forEach(function(p){var m=p[0],k=p[1];m[k]=m[k]||{t:0,c:0};m[k].t++;if(st===1)m[k].c++});
   return st});
  var h='<div class="card"><h1 style="margin:0">Results</h1><div class="stats">'+
   '<div class="stat"><b>'+c+' / '+N+'</b>correct</div><div class="stat"><b>'+Math.round(100*c/N)+'%</b>accuracy</div>'+
   '<div class="stat"><b>'+w+'</b>wrong</div><div class="stat"><b>'+sk+'</b>skipped</div>'+
   '<div class="stat"><b>'+fmt(secs)+'</b>total time</div><div class="stat"><b>'+fmt(secs/N)+'</b>avg per question</div></div>'+
   '<a class="btn primary" href="'+SETUP_URL+'">New quiz</a></div>';
  h+=bars('Accuracy by topic',topic,function(k){return META.topics[k]||k});
  h+=bars('Accuracy by module (find weak modules)',mod,function(k){return 'Module '+k.slice(1)+' \u00b7 '+(META.modules[k.slice(1)]||'')});
  var bo={};['Remember','Understand','Apply','Analyze','Evaluate','Create'].forEach(function(b){if(bl[b])bo[b]=bl[b]});
  h+=bars('Accuracy by Bloom level',bo,function(k){return k});
  var slow=Q.map(function(q,i){return{i:i,t:S[i].time}}).sort(function(a,b){return b.t-a.t}).slice(0,5);
  h+='<div class="qbox" style="margin:1rem 0"><b>Time analysis</b><p>Total '+fmt(secs)+' \u00b7 average '+fmt(secs/N)+' per question. Slowest questions:</p><ol>'+
   slow.map(function(x){return '<li>Q'+(x.i+1)+' \u2014 '+fmt(x.t)+' \u2014 '+esc(Q[x.i].question.slice(0,80))+(Q[x.i].question.length>80?'\u2026':'')+'</li>'}).join('')+'</ol></div>';
  h+='<div class="toolbar"><b>Review:</b>'+['all','correct','wrong','skipped','flagged'].map(function(f){return '<button data-f="'+f+'">'+f+'</button>'}).join('')+'</div><div id="rev"></div>';
  $('runbox').hidden=true;$('results').hidden=false;$('results').innerHTML=h;
  function review(f){var o='';Q.forEach(function(q,i){var st=res[i],s=S[i];
    if(f==='correct'&&st!==1||f==='wrong'&&st!==0||f==='skipped'&&st!==-1||f==='flagged'&&!s.flag)return;
    o+='<div class="rev '+(st===1?'c':st===0?'w':'s')+'"><div style="font-size:.8rem;color:var(--mute)">Q'+(i+1)+' \u00b7 '+esc(META.subs[q.subtopic]||q.subtopic)+' \u00b7 '+q.bloom+(s.flag?' \u00b7 \u2691 flagged':'')+'</div>'+
     '<div class="qtext" style="font-size:1rem">'+esc(q.question)+'</div>'+(q.code?'<pre class="code'+(q.lang==='cpp'?' cpp':'')+'">'+esc(q.code)+'</pre>':'')+
     '<div>Your answer: <b>'+(s.sel===null?'(skipped)':esc(s.sel))+'</b></div>'+(st!==1?'<div>Correct answer: <b>'+esc(s.right)+'</b></div>':'')+
     (q.explanation?'<div class="why">'+esc(q.explanation)+'</div>':'')+'</div>'});
   $('rev').innerHTML=o||'<p>Nothing in this filter.</p>'}
  [].forEach.call(document.querySelectorAll('[data-f]'),function(b){b.onclick=function(){review(b.dataset.f)}});review('all');
  try{var acc=JSON.parse(localStorage.getItem('bacse104:acc')||'{}');Object.keys(sub).forEach(function(k){var a=acc[k]||{t:0,c:0};a.t+=sub[k].t;a.c+=sub[k].c;acc[k]=a});localStorage.setItem('bacse104:acc',JSON.stringify(acc))}catch(e){}
  try{if(window.hubRecord)hubRecord({secs:secs,rows:Q.map(function(q,i){return[META.subs[q.subtopic]||q.subtopic,q.bloom,res[i]]})})}catch(e){}
  window.scrollTo(0,0);
 }
 render();
})();
