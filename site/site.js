(function(){
var root=document.documentElement,btn=document.querySelector('.menu'),nav=document.querySelector('.side nav');
if(btn&&nav)btn.addEventListener('click',function(){var o=nav.classList.toggle('open');btn.setAttribute('aria-expanded',o)});

var box=document.querySelector('.plot');if(!box)return;
var raw=JSON.parse(document.getElementById('pos-data').textContent);
var MON=['янв','фев','мар','апр','май','июн','июл','авг','сен','окт','ноя','дек'];
var D=function(s){return Date.parse(s+'T00:00:00Z')};
var rows=raw.map(function(r){return{t:D(r[0]),d:r[0],a:r[1],b:r[2],c:r[3]}});
var S=[['a','#257de0','saloncascabel.com, топ-10'],['b','#f47230','saloncascabel.com, топ-3'],['c','#00b894','casinoteca.es, топ-10']];
var EV=[[1,'2025-07-08'],[2,'2025-11-25'],[3,'2025-12-11','2025-12-30'],[4,'2026-01-20','2026-03-04'],[5,'2026-02-24','2026-05-07'],[6,'2026-05-14','2026-05-26'],[7,'2026-09-10']];
var T0=D('2025-03-01'),T1=D('2026-12-31'),YM=640,tip,cur=null,geo;
function ru(d){return d.slice(8)+'.'+d.slice(5,7)+'.'+d.slice(0,4)}
function draw(){
 var W=box.clientWidth,small=W<620,H=small?340:430,L=34,R=8,B=40,T=small?56:40;
 var X=function(t){return L+(t-T0)/(T1-T0)*(W-L-R)},Y=function(v){return T+(1-v/YM)*(H-T-B)},o='';
 [0,200,400,600].forEach(function(v){o+='<line x1="'+L+'" x2="'+(W-R)+'" y1="'+Y(v)+'" y2="'+Y(v)+'" stroke="'+(v?'#e4e6ea':'#b9bec7')+'"/><text x="'+(L-7)+'" y="'+(Y(v)+4)+'" text-anchor="end">'+v+'</text>'});
 for(var y=2025,m=2;y<2027;m++){if(m>11){m=0;y++;if(y>2026)break}
  if(m%(small?3:W<800?2:1)===0){var x=X(Date.UTC(y,m,1));if(x>W-R-14)continue;o+='<text x="'+x+'" y="'+(H-B+18)+'" text-anchor="middle">'+MON[m]+'</text>';if(m===0||(y===2025&&m===(small?3:2)))o+='<text x="'+x+'" y="'+(H-B+34)+'" text-anchor="middle">'+y+'</text>'}}
 var last=[-99,-99];
 EV.forEach(function(e){var x1=X(D(e[1])),x2=e[2]?X(D(e[2])):x1,x=(x1+x2)/2;
  if(e[2])o+='<rect x="'+x1+'" y="'+T+'" width="'+(x2-x1)+'" height="'+(H-T-B)+'" fill="#6a4ce2" opacity=".09"/>';
  else o+='<line x1="'+x+'" x2="'+x+'" y1="'+T+'" y2="'+(H-B)+'" stroke="#9aa0aa" stroke-dasharray="3 3"/>';
  var r=x-last[0]<23?1:0;if(!small)r=0;last[r]=x;var cy=small?(r?36:12):18;
  o+='<circle cx="'+x+'" cy="'+cy+'" r="10.5" fill="#5b5f66"/><text x="'+x+'" y="'+(cy+4.5)+'" text-anchor="middle" style="fill:#fff;font-weight:600">'+e[0]+'</text>'});
 S.forEach(function(s){var p='';rows.forEach(function(r){if(r[s[0]]===null)return;p+=(p?'L':'M')+X(r.t).toFixed(1)+' '+Y(r[s[0]]).toFixed(1)});
  o+='<path d="'+p+'" fill="none" stroke="'+s[1]+'" stroke-width="2.25" stroke-linejoin="round" stroke-linecap="round"/>'});
 [['2025-07-07','a','592 — пик',11,2],['2025-07-09','a','223 через двое суток',12,-10],['2026-10-02','c','31',0,-12]].forEach(function(k){
  var r=rows.filter(function(q){return q.d===k[0]})[0],x=X(r.t),yy=Y(r[k[1]]),c=k[1]==='a'?S[0][1]:S[2][1];
  o+='<circle cx="'+x+'" cy="'+yy+'" r="4.5" fill="'+c+'" stroke="#fff" stroke-width="2"/><text class="lbl" x="'+(x+k[3])+'" y="'+(yy+k[4])+'"'+(k[3]?'':' text-anchor="middle"')+'>'+k[2]+'</text>'});
 o+='<g class="cur" visibility="hidden"><line y1="'+T+'" y2="'+(H-B)+'" stroke="#191919" stroke-opacity=".45"/>'+S.map(function(s){return'<circle r="4.5" fill="'+s[1]+'" stroke="#fff" stroke-width="2"/>'}).join('')+'</g>';
 box.innerHTML='<svg viewBox="0 0 '+W+' '+H+'" height="'+H+'" role="img" aria-label="График: число ключей сайта в топ-10 и топ-3 Google Испании, март 2025 – декабрь 2026. Данные есть в таблице ниже.">'+o+'</svg><div class="tip" aria-live="polite"></div>';
 tip=box.querySelector('.tip');geo={X:X,Y:Y,W:W};if(cur!==null)show(cur);
}
function show(i){cur=i;var r=rows[i],g=box.querySelector('.cur'),x=geo.X(r.t);g.setAttribute('visibility','visible');
 var ln=g.querySelector('line');ln.setAttribute('x1',x);ln.setAttribute('x2',x);
 S.forEach(function(s,k){var c=g.querySelectorAll('circle')[k],v=r[s[0]];c.setAttribute('visibility',v===null?'hidden':'inherit');if(v!==null){c.setAttribute('cx',x);c.setAttribute('cy',geo.Y(v))}});
 tip.innerHTML='<b>'+ru(r.d)+'</b>'+S.filter(function(s){return r[s[0]]!==null}).map(function(s){return'<span><i style="background:'+s[1]+'"></i>'+s[2]+': '+r[s[0]]+'</span>'}).join('');
 tip.style.visibility='visible';var w=tip.offsetWidth,l=x+14;if(l+w>geo.W)l=x-w-14;if(l<0)l=Math.max(0,Math.min(geo.W-w,x-w/2));
 tip.style.transform='translate('+l+'px,'+(geo.W<620?150:90)+'px)'}
function hide(){cur=null;box.querySelector('.cur').setAttribute('visibility','hidden');tip.style.visibility='hidden'}
function at(e){var px=e.clientX-box.getBoundingClientRect().left,b=0,m=1e9;rows.forEach(function(r,i){var d=Math.abs(geo.X(r.t)-px);if(d<m){m=d;b=i}});show(b)}
box.addEventListener('pointermove',at);box.addEventListener('pointerdown',at);box.addEventListener('pointerleave',hide);
box.addEventListener('blur',hide);
box.addEventListener('keydown',function(e){var k={ArrowRight:1,ArrowLeft:-1}[e.key];if(e.key==='Escape')return hide();if(!k)return;e.preventDefault();show(Math.max(0,Math.min(rows.length-1,(cur===null?(k>0?-1:rows.length):cur)+k)))});
draw();var w0=box.clientWidth;new ResizeObserver(function(){if(box.clientWidth!==w0){w0=box.clientWidth;draw()}}).observe(box);
})();
