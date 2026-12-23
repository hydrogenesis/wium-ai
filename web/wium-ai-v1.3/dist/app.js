'use strict';
// Exact integer thresholds. p and q use percentage points, prices use silver coins.
function market(p,q,c) {
  const high = 1000000-(100-p)*10, low = 1000000-p*10;
  function totals(x){
    const a=high>=100*c?x:0, b=low>=100*c?(100-x):0;
    const direct=(a*p+b*(100-p))/100;
    return [a+b,direct, a+b-direct, 100-a-b,(a*(high-100*c)+b*(low-100*c))/10000];
  }
  const base=totals(50),forecast=totals(q);
  return {base,forecast,hi:high/100,lo:low/100,save:(q-50)*(high-low)/10000,plus:forecast[4]-base[4]};
}
if (typeof module!=='undefined' && module.exports) module.exports=market;
if (typeof document!=='undefined') (()=>{
const $=id=>document.getElementById(id), all=q=>Array.from(document.querySelectorAll(q));
const doc=document.documentElement, segments=all('article section,#downloads'), targets=all('[data-target]');
const fmt=n=>n.toLocaleString('en-US',{maximumFractionDigits:4});
let en=false,reverse=false,stop='A';
const tr=(z,e)=>en?e:z;
const write=(id,text)=>{$(id).textContent=text};
const pressed=(el,on)=>el.setAttribute('aria-pressed',String(on));
const closeMenu=()=>{$('smallnav').hidden=true;$('menu').setAttribute('aria-expanded','false')};
$('menu').onclick=()=>{const show=$('smallnav').hidden;$('smallnav').hidden=!show;$('menu').setAttribute('aria-expanded',String(show))};
document.addEventListener('keydown',ev=>{if(ev.key==='Escape'&&!$('smallnav').hidden){closeMenu();$('menu').focus()}});
document.addEventListener('click',ev=>{if(!ev.target.closest('#menu'))closeMenu()});
function truck(){
  const door=reverse?'A':'P',ok=stop===door;
  const fruit=door==='A'?tr('苹果','Apples'):tr('梨','Pears');
  const summary=tr('门口是'+fruit+'，'+(ok?'开门就能卸货。':'得多搬一次。'),fruit+' at the door. '+(ok?'Unload directly.':'Extra handling required.'));
  $('haul').classList.toggle('reverse',reverse);
  all('[data-stop]').forEach(btn=>pressed(btn,btn.dataset.stop===stop));
  all('.truck [data-zh]').forEach(label=>label.textContent=label.dataset[en?'en':'zh']);
  write('door',summary);write('truck-desc',summary);write('fee',ok?'0':'10');write('credit',ok?'10,000':'9,990');
}
$('swap').onclick=()=>{reverse=!reverse;truck()};
all('[data-stop]').forEach(btn=>btn.onclick=()=>{stop=btn.dataset.stop;truck()});
function lab(){
 const c=+$('cash').value,p=+$('p').value,q=+$('q').value;
 const {base,forecast,hi,lo,save,plus}=market(p,q,c);
 write('pv',p+'%');write('qv',q+'%');write('cashv',fmt(c));
 all('[data-quote]').forEach(btn=>pressed(btn,+btn.dataset.quote===c));
 write('regime',c<=lo?tr('两种装法都收单','Both orders accepted'):c<=hi?tr('只收顺路的单','Only matches accepted'):tr('两种装法都收现金','Cash in both cases'));
 write('bounds',tr('两种单的均值为 ','Expected credits of ')+fmt(lo)+tr(' 和 ',' and ')+fmt(hi));
 [base,forecast].forEach((row,i)=>{
   for(let j=0;j<4;j++)write((i?'a':'b')+j,fmt(row[j]));
   const bar=$('bar'+i);
   if(!bar.children.length) for(let k=0;k<3;k++) bar.append(document.createElement('i'));
   for(let k=0;k<3;k++)bar.children[k].style.width=row[k+1]+'%';
 });
 write('save',fmt(save));write('plus',fmt(plus));
}
all('input[type=range]').forEach(slider=>slider.oninput=lab);
all('[data-quote]').forEach(btn=>btn.onclick=()=>{$('cash').value=btn.dataset.quote; lab()});
$('reset').onclick=()=>{all('input[type=range]').forEach(slider=>slider.value=slider.defaultValue);lab()};
let last='',scheduled=false;
function tick(){
 scheduled=false;
 const room=doc.scrollHeight-innerHeight, fraction=room>0?Math.min(1,Math.max(0,scrollY/room)):0;
 $('progress').style.transform='scaleX('+fraction+')';
 let index=segments.findLastIndex(el=>el.getBoundingClientRect().top<Math.max(125,innerHeight*.24));
 if(fraction>=.996)index=segments.length-1;
 const id=index<0?'':segments[index].id;
 if(last===id)return;
 last=id;
 const group=index<0?'':index<5?'price':index===5?'lab':index<14?'order':'downloads';
 targets.forEach(link=>{
   const active=link.dataset.target===(link.closest('.topbar')?group:id);
   link.classList.toggle('active',active);
   if(active)link.setAttribute('aria-current','location');else link.removeAttribute('aria-current');
 });
 const link=document.querySelector('aside .active'), box=document.querySelector('aside');
 if(link && box.offsetHeight){
  if(link.offsetTop<box.scrollTop)box.scrollTop=link.offsetTop-24;
  else if(link.offsetTop+link.offsetHeight>box.scrollTop+box.offsetHeight)box.scrollTop=link.offsetTop+link.offsetHeight-box.offsetHeight+24;
 }
}
function refresh(){if(!scheduled){scheduled=true;requestAnimationFrame(tick)}}
function language(english,keep){
 const y=Math.min(innerHeight*.38,270);
 const mark=[$('hero'),...segments,$('haul'),$('experiment')].filter(a=>{
   const r=a.getBoundingClientRect();return r.top<=y&&r.bottom>y;
 }).pop();
 const rect=mark?.getBoundingClientRect(), f=rect?(y-rect.top)/rect.height:0;
 en=english;
 doc.lang=tr('zh-CN','en');
 document.title=tr('AI 货币：非交换货币理论','AI Money: Noncommutative Monetary Theory')+' · Jia Tian · Wium.ai';
 $('menu').setAttribute('aria-label',tr('目录','Contents'));
 pressed($('enBtn'),en);pressed($('zhBtn'),!en);
 closeMenu();truck();lab();
 if(keep){
   try{localStorage.setItem('wium.language',doc.lang)}catch(_){}
   try{const url=new URL(location.href);url.searchParams.set('lang',en?'en':'zh');history.replaceState(null,'',url.href)}catch(_){}
   if(mark&&scrollY>5){
    const after=mark.getBoundingClientRect();
    scrollBy(0,after.top+after.height*f-y);
   }
 }
 last='?';tick();
}
$('zhBtn').onclick=()=>language(false,true);
$('enBtn').onclick=()=>language(true,true);
let start=new URLSearchParams(location.search).get('lang');
try{if(!start)start=localStorage.getItem('wium.language')}catch(_){}
language(start==='en',false);
window.addEventListener('scroll',refresh,{passive:true});
window.addEventListener('resize',refresh);
window.addEventListener('pageshow',refresh);
})();

