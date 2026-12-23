'use strict';
(()=>{
const $=id=>document.getElementById(id), all=q=>Array.from(document.querySelectorAll(q));
const doc=document.documentElement, segments=all('article section,#downloads'), targets=all('[data-target]');
const fmt=n=>n.toLocaleString('en-US',{maximumFractionDigits:4});
let en=true,reverse=false;
const tr=(z,e)=>en?e:z;
const write=(id,text)=>{$(id).textContent=text};
const pressed=(el,on)=>el.setAttribute('aria-pressed',String(on));
const closeMenu=()=>{$('smallnav').hidden=true;$('menu').setAttribute('aria-expanded','false')};
$('menu').onclick=()=>{const show=$('smallnav').hidden;$('smallnav').hidden=!show;$('menu').setAttribute('aria-expanded',String(show))};
document.addEventListener('keydown',ev=>{if(ev.key==='Escape'&&!$('smallnav').hidden){closeMenu();$('menu').focus()}});
document.addEventListener('click',ev=>{if(!ev.target.closest('#menu'))closeMenu()});

const mode={capacity:0,expiry:0,schedule:0,half:0};
let east=0, west=3;
const money=value=>tr(String(value)+' 刀','¥'+value);
function receipt(){
 write('initialBill',money(100));
 write('lineOne',reverse?tr('先付一半','Half of 100'):tr('定额抵扣','Fixed credit'));
 write('lineTwo',reverse?tr('定额抵扣','Fixed credit'):tr('替你付 80 的一半','Half of 80'));
 write('partOne',reverse?'−50':'−20');
 write('partTwo',reverse?'−20':'−40');
 write('due',money(reverse?30:40));
}
$('swap').onclick=()=>{reverse=!reverse;receipt()};
function update(){
 receipt();
 const c=Number($('cash').value),q=Number($('rate').value);
 write('cashOut',money(c));
 write('rateOut',q+'%');
 for (const [i,v] of [60,70].entries())write('take'+i,c<=v?tr('收联券','Voucher'):tr('收现金','Cash'));
 write('whyCash',c<=60?tr('两张联券都值得收。刚好打平时，约定收券。','Either voucher works. At a tie Lina takes the voucher.'):c>70?tr('现金比两张联券都值钱。','The cash beats both vouchers.'):tr('同样的现金报价，换了次序，小林就改了主意。','At this cash offer, changing the order changes Lina’s choice.'));
 const cap=2+mode.capacity,afterSun=Math.min(3,cap);
 write('charge0','1 → 0 → 2'); write('charge1','1 → '+afterSun+' → '+(afterSun-1));
 write('whyCharge',cap===2?tr('先充电会白白浪费一度电。傍晚每度电抵 1 刀，先洗衣就能多得 1 刀。','Charging first wastes 1 kWh. At one yuan per kWh in the evening, washing first earns one more yuan.'):tr('两种顺序都能存下两度电。','The larger battery leaves 2 kWh either way.'));
 for(let i=0;i<2;i++)write('meal'+i,(mode.expiry||i===mode.schedule)?tr('收饭票 · ','Pass · ')+money(20):tr('收现金 · ','Cash · ')+money(12));
 write('whyMeal',mode.expiry?tr('日期可换，两张票都能包两顿饭。','Both passes cover both meals when dates are flexible.'):tr('选对日期能省 20 刀，比收 12 刀现金多得 8 刀。','The matching pass saves 20 yuan, eight more than the cash payment.'));
 write('gain0',money(((q-50)*.2).toFixed(2)));write('gain1',money(((q-50)*.08).toFixed(2)));
 write('whyGain',tr('每 100 次比固定顺序多排对 '+(q-50)+' 次。每次多抵 20 刀，但原本可选 12 刀现金，实际多得 8 刀。','Compared with a fixed order, '+(q-50)+' more passes match per 100 offers. Each new match adds 20 yuan in credit and 8 above the cash alternative.'));
 const x=Number($('amount').value);
 write('amountOut',money(x));
 let v=x, row='<b>'+x+'</b>';
 for(let i=0;i<3;i++){
   const half=mode.half===i;
   v=half?v/2:Math.max(0,v-20);
   row+='<span'+(half?' class="chosen"':'')+'>'+(half?'÷ 2':'− 20')+'</span><b>'+v+'</b>';
 }
 $('sequence').innerHTML=row;
 write('endBill0',money(v));write('endBill1',money(x-v));
 const balances=[0,1,2].map(i=>Math.max(0,x/2-40+10*i)), d=new Set(balances).size;
 const cost=(1.5*Math.log2(d)).toFixed(3);
 write('whyOrder',tr('三种排法的库存都是 (2, 1)。减半券从第一张移到第三张，你的自付金额依次为 '+balances.join('、')+' 刀。','Every order has inventory (2, 1). With the half-price voucher first, second or third, you pay '+balances.join(', ')+' yuan, respectively.'));
 write('whyCost',tr('只问这笔账的余额，需要 '+d+' 种标记，定长编码用 '+Math.ceil(Math.log2(d))+' 位。单位等边三角形上的共享权重为 '+cost+'。','For this bill alone, D = '+d+'. Fixed-width bits = '+Math.ceil(Math.log2(d))+'. Shared weight on a unit equilateral triangle = '+cost+'.'));
 drawGrid();
}
function drawGrid(){
 const grid=$('grid');
 if(!grid.childElementCount){
  for(let y=4;y>=0;y--){
   let side=document.createElement('span');side.textContent=y;grid.append(side);
   for(let x=0;x<=4;x++){
    const point=document.createElement('button');
    point.dataset.x=x;point.dataset.y=y;
    point.onclick=()=>{east=x;west=y;drawGrid()};
    point.textContent=x<=3&&y<=2?'✓':'×';
    point.className=x<=3&&y<=2?'possible':'short';
    grid.append(point);
   }
  }
  for(const l of ['',0,1,2,3,4]){
   const axis=document.createElement('span');axis.textContent=l;grid.append(axis);
  }
 }
 all('#grid button').forEach(b=>{
  const x=Number(b.dataset.x),y=Number(b.dataset.y);
  pressed(b,east===x&&west===y);
  b.setAttribute('aria-label',tr('东店 '+x+' 份，西店 '+y+' 份','East '+x+', West '+y));
 });
 const lack=Math.max(east-3,0)+Math.max(west-2,0);
 write('whyGrid',tr('东店 '+east+' 份，西店 '+west+' 份。'+(lack?'缺 '+lack+' 份，不能全兑。':'可以全兑。'),'East '+east+', West '+west+'. '+(lack?'Short by '+lack+(lack>1?' meals.':' meal.'):'The order can be filled.')));
}
all('[data-seg]').forEach(g=>{
 const buttons=Array.from(g.children);
 buttons.forEach((b,i)=>b.onclick=()=>{
  mode[g.dataset.seg]=i;
  buttons.forEach((p,k)=>pressed(p,i===k));update();
 });
});
for(const key of ['rate','cash','amount'])$(key).oninput=update;
$('amount').step='2';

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
 const group=index<0?'':index<3?'bill':index<6?'axioms':index<9?'bill':index<13?'lattice':index<21?'observe':'downloads';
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
 const mark=[$('hero'),...segments].filter(a=>{
   const r=a.getBoundingClientRect();return r.top<=y&&r.bottom>y;
 }).pop();
 const rect=mark?.getBoundingClientRect(), f=rect?(y-rect.top)/rect.height:0;
 en=english;
 doc.lang=tr('zh-CN','en');
 document.title=tr('AI 货币：非交换货币理论','AI Money: Noncommutative Monetary Theory')+' · Jia Tian · Wium.ai';
 $('menu').setAttribute('aria-label',tr('目录','Contents'));
 pressed($('enBtn'),en);pressed($('zhBtn'),!en);
 closeMenu();update();
 if(keep){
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
language(start!=='zh'&&start!=='zh-CN',false);
window.addEventListener('scroll',refresh,{passive:true});
window.addEventListener('resize',refresh);
window.addEventListener('pageshow',refresh);
})();

