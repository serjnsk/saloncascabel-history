(function(){
var root=document.documentElement,btn=document.querySelector('.menu'),nav=document.querySelector('.side nav');
if(btn&&nav)btn.addEventListener('click',function(){var o=nav.classList.toggle('open');btn.setAttribute('aria-expanded',o)});

document.querySelectorAll('.pos').forEach(function(fig){
var box=fig.querySelector('.plot'),C=JSON.parse(fig.querySelector('.pos-data').textContent);
var MON=['янв','фев','мар','апр','май','июн','июл','авг','сен','окт','ноя','дек'];
var D=function(s){return Date.parse(s+'T00:00:00Z')};
var rows=C.rows.map(function(r){var o={t:D(r[0]),d:r[0]};C.series.forEach(function(q,i){o['s'+i]=r[i+1]});return o});
var S=C.series.map(function(q,i){return['s'+i,q.color,q.label]});
var EV=C.events.map(function(e,i){return[i+1,e.from,e.to]});
var T0=D(C.start),T1=D(C.end),Y0=+C.start.slice(0,4),M0=+C.start.slice(5,7)-1,Y1=+C.end.slice(0,4),YM=C.ymax,tip,cur=null,geo;
function ru(d){return d.slice(8)+'.'+d.slice(5,7)+'.'+d.slice(0,4)}
function draw(){
 var W=box.clientWidth,small=W<620,H=small?340:430,L=34,R=8,B=40,T=small?56:40;
 var X=function(t){return L+(t-T0)/(T1-T0)*(W-L-R)},Y=function(v){return T+(1-v/YM)*(H-T-B)},o='';
 C.ticks.forEach(function(v){o+='<line x1="'+L+'" x2="'+(W-R)+'" y1="'+Y(v)+'" y2="'+Y(v)+'" stroke="'+(v?'#e4e6ea':'#b9bec7')+'"/><text x="'+(L-7)+'" y="'+(Y(v)+4)+'" text-anchor="end">'+v+'</text>'});
 var first=true;for(var y=Y0,m=M0;y<=Y1;m++){if(m>11){m=0;y++;if(y>Y1)break}
  if(m%(small?3:W<800?2:1)===0){var x=X(Date.UTC(y,m,1));if(x<L-1||x>W-R-14)continue;o+='<text x="'+x+'" y="'+(H-B+18)+'" text-anchor="middle">'+MON[m]+'</text>';if(m===0||first)o+='<text x="'+x+'" y="'+(H-B+34)+'" text-anchor="middle">'+y+'</text>';first=false}}
 var last=[-99,-99];
 EV.forEach(function(e){var x1=X(D(e[1])),x2=e[2]?X(D(e[2])):x1,x=(x1+x2)/2;
  if(e[2])o+='<rect x="'+x1+'" y="'+T+'" width="'+(x2-x1)+'" height="'+(H-T-B)+'" fill="#6a4ce2" opacity=".09"/>';
  else o+='<line x1="'+x+'" x2="'+x+'" y1="'+T+'" y2="'+(H-B)+'" stroke="#9aa0aa" stroke-dasharray="3 3"/>';
  var r=x-last[0]<23?1:0;if(!small)r=0;last[r]=x;var cy=small?(r?36:12):18;
  o+='<circle cx="'+x+'" cy="'+cy+'" r="10.5" fill="#5b5f66"/><text x="'+x+'" y="'+(cy+4.5)+'" text-anchor="middle" style="fill:#fff;font-weight:600">'+e[0]+'</text>'});
 S.forEach(function(s){var p='';rows.forEach(function(r){if(r[s[0]]===null)return;p+=(p?'L':'M')+X(r.t).toFixed(1)+' '+Y(r[s[0]]).toFixed(1)});
  o+='<path d="'+p+'" fill="none" stroke="'+s[1]+'" stroke-width="2.25" stroke-linejoin="round" stroke-linecap="round"/>'});
 C.marks.forEach(function(k){
  var r=rows.filter(function(q){return q.d===k[0]})[0];if(!r)return;var x=X(r.t),yy=Y(r['s'+k[1]]),c=S[k[1]][1];
  o+='<circle cx="'+x+'" cy="'+yy+'" r="4.5" fill="'+c+'" stroke="#fff" stroke-width="2"/><text class="lbl" x="'+(x+k[3])+'" y="'+(yy+k[4])+'"'+(k[3]?'':' text-anchor="middle"')+'>'+k[2]+'</text>'});
 o+='<g class="cur" visibility="hidden"><line y1="'+T+'" y2="'+(H-B)+'" stroke="#191919" stroke-opacity=".45"/>'+S.map(function(s){return'<circle r="4.5" fill="'+s[1]+'" stroke="#fff" stroke-width="2"/>'}).join('')+'</g>';
 box.innerHTML='<svg viewBox="0 0 '+W+' '+H+'" height="'+H+'" role="img" aria-label="'+C.aria+'">'+o+'</svg><div class="tip" aria-live="polite"></div>';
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
});
})();
