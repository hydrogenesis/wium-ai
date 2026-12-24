'use strict';
(()=>{
const $=id=>document.getElementById(id), all=q=>Array.from(document.querySelectorAll(q));
const doc=document.documentElement, segments=all('article section'), targets=all('[data-target]');
const fmt=n=>n.toLocaleString('en-US',{maximumFractionDigits:4});
let en=doc.lang==='en',reverse=false,guessed=false;
const tr=(z,e)=>en?e:z;
const write=(id,text)=>{$(id).textContent=text};
const pressed=(el,on)=>el.setAttribute('aria-pressed',String(on));
const closeMenu=()=>{$('smallnav').hidden=true;$('menu').setAttribute('aria-expanded','false')};
$('menu').onclick=()=>{const show=$('smallnav').hidden;$('smallnav').hidden=!show;$('menu').setAttribute('aria-expanded',String(show))};
document.addEventListener('keydown',ev=>{if(ev.key==='Escape'&&!$('smallnav').hidden){closeMenu();$('menu').focus()}});
document.addEventListener('click',ev=>{if(!ev.target.closest('#menu'))closeMenu()});

const mode={capacity:0,expiry:0,schedule:0,half:0};
let east=0, west=3;
const money=value=>tr(String(value)+' 刀','$'+value);
function receipt(){
 write('initialBill',money(100));
 write('lineOne',reverse?tr('先付一半','Half of 100'):tr('定额抵扣','Fixed credit'));
 write('lineTwo',reverse?tr('定额抵扣','Fixed credit'):tr('替你付 80 的一半','Half of 80'));
 write('partOne',reverse?'−50':'−20');
 write('partTwo',reverse?'−20':'−40');
 write('due',money(reverse?30:40));
 all('[data-bill]').forEach(b=>pressed(b,guessed && Number(b.dataset.bill)===Number(reverse)));
 write('verdict',reverse?tr('这样少掏 10 刀。付一半的那家多付了 10 刀。','You save $10. The half-price sponsor pays that extra $10.'):tr('先减半再减 20 刀，你还能少掏 10 刀。','Try half off first and you will pay $10 less.'));

}
all('[data-bill]').forEach(b=>b.onclick=()=>{
 guessed=true;reverse=Boolean(Number(b.dataset.bill));
 document.querySelector('.unsigned').hidden=true;
 document.querySelector('.slipanswer').hidden=false;
 receipt();refresh();
});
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
 write('whyCharge',cap===2?tr('先充电会白白浪费一度电。傍晚每度电抵 1 刀，先洗衣就能多得 1 刀。','Charging first wastes 1 kWh. At $1 per kWh in the evening, washing first earns one more dollar.'):tr('两种顺序都能存下两度电。','The larger battery leaves 2 kWh either way.'));
 for(let i=0;i<2;i++)write('meal'+i,(mode.expiry||i===mode.schedule)?tr('收饭票 · ','Pass · ')+money(20):tr('收现金 · ','Cash · ')+money(12));
 write('whyMeal',mode.expiry?tr('日期可换，两张票都能包两顿饭。','Both passes cover both meals when dates are flexible.'):tr('选对日期能省 20 刀，比收 12 刀现金多得 8 刀。','The matching pass saves $20, eight more than the cash payment.'));
 write('gain0',money(((q-50)*.2).toFixed(2)));write('gain1',money(((q-50)*.08).toFixed(2)));
 write('whyGain',tr('每 100 次比固定顺序多排对 '+(q-50)+' 次。每次多抵 20 刀，但原本可选 12 刀现金，实际多得 8 刀。','Compared with a fixed order, '+(q-50)+' more passes match per 100 offers. Each new match adds $20 in credit and $8 above the cash alternative.'));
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
 write('whyOrder',tr('三种排法的库存都是 (2, 1)。减半券从第一张移到第三张，你的自付金额依次为 '+balances.join('、')+' 刀。','Every order has inventory (2, 1). With the half-price voucher first, second or third, you pay '+balances.join(', ')+' dollars, respectively.'));
 write('whyCost',tr('只问这笔账的余额，需要 '+d+' 种标记，定长编码用 '+Math.ceil(Math.log2(d))+' 位。单位等边三角形上的共享权重为 '+cost+'。','The balance needs '+d+(d===1?' label':' labels')+' and '+Math.ceil(Math.log2(d))+' fixed-width '+(d===2?'bit':'bits')+'. The weight on a unit equilateral triangle is '+cost+'.'));
 drawGrid();more();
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


function feedback(box){
 const btn=box.querySelector('[aria-pressed="true"][data-pick]');
 const expected=box.querySelector('[data-pick="'+box.dataset.right+'"]');
 const label=expected.querySelector('[lang="'+doc.lang+'"]')?.textContent || expected.textContent;
 box.querySelector('.feedback').textContent=btn===expected?tr('猜对了。看看怎么算。','Exactly. Here is the arithmetic.'):tr('答案是「'+label+'」。我们算一遍。','The answer is “'+label+'”. Let’s work it through.');
}
all('.quiz').forEach(box=>{
 const bs=Array.from(box.querySelectorAll('[data-pick]'));
 bs.forEach(btn=>btn.addEventListener('click',()=>{
  bs.forEach(b=>{
   pressed(b,b===btn);
   b.classList.toggle('good',b.dataset.pick===box.dataset.right);
   b.classList.toggle('bad',b===btn&&b.dataset.pick!==box.dataset.right);
   b.setAttribute('aria-expanded','true');
  });
  box.classList.add('solved');feedback(box);refresh();
 }));
 bs.forEach(b=>b.setAttribute('aria-expanded','false'));
});
all('.matrix4 tbody tr').forEach(r=>Array.from(r.cells).forEach((c,i)=>{
 const heading=c.closest('table').tHead.rows[0].cells[i];
 c.dataset.en=heading.querySelector('[lang=en]').textContent;
 c.dataset.zh=heading.querySelector('[lang=zh-CN]').textContent;
}));
const value=k=>Number($(k).value);
function paint(k,num,a,b,why){
 write(k+'Out',num);write(k+'A',a);write(k+'B',b);write(k+'Why',why);
}
const thirds=n=>n%3===0?String(n/3):String(n)+'/3';
function more(){
 const d=value('traffic'),lo=Math.max(0,-d),g=thirds(Math.min(5,lo));
 const fix=d> -5?tr('东线','East'):d===-5?tr('两者相同','Tie'):tr('西线','West');
 paint('traffic',(d>0?'+':'')+d,fix,g,
  d>=0?tr('这三种消息下东线从不吃亏。买这条消息不能提高收益。','East never loses under these three reports. Buying this report adds no value.'):
  tr('东线占优的加权额是 5/3，西线是 '+thirds(lo)+'。看消息可补回 '+g+' 刀。','East has a weighted advantage of 5/3 and West has '+thirds(lo)+'. The smaller amount is '+g+' per trip.'));
 const h=value('credit');
 $('limitmark').style.left=h+'%';
 paint('credit',money(h),h>=80?tr('能付','Covered'):tr('差 ','Short ')+money(80-h),h>=10?tr('能付','Covered'):tr('差 ','Short ')+money(10-h),h<10?tr('两种次序都缺钱。','Neither order can clear.'):h<80?tr('先把 70 刀收进来，就能付出 100 刀。','Collect $70 first and the $100 payment can clear.'):tr('两种次序都可行，但途中借款峰值不同。','Either order clears. Their peak borrowing needs still differ.'));
 const u=value('relief'),l=104-u,r=104+1.5*u;
 paint('relief',money(u),money(l),money(r),
  l>102?tr('弱时最多可付 102 刀，还差 '+(l-102)+' 刀。','Weak-state funds are capped at $102. Shortfall is $'+(l-102)+'.'):r>108?tr('强时最多可付 108 刀，还差 '+(r-108)+' 刀。','Strong-state funds are capped at $108. Shortfall is $'+(r-108)+'.'):tr('弱时有 102 刀，强时有 108 刀。这组给付都能兑现。','The weak and strong budgets of $102 and $108 both cover the proposed payments.'));
 const j=20+value('extra'),a=20+Math.min(j,100)*0.2;
 paint('extra',money(j-20),money(a),money(a-24),tr('已核验 '+j+' 刀，其他股东共分 '+(100-a)+' 刀。'+(j>=100?'已达到分红上限。':'两类股东合计仍是 100 刀。'),'Verified income is $'+j+'. Other holders receive $'+(100-a)+'. '+(j>=100?'The cap binds.':'Together they still receive $100.')));
 const pct=value('accuracy'), saved=12*(pct-50), remaining=saved-200;
 paint('accuracy',pct+'%',money(saved),(remaining<0?'−':'')+money(Math.abs(remaining)),
 remaining>0?tr('每次多保住的产出足以支付 200 刀成本。把成功率调到 66% 再试试。','The extra output covers the $200 cost. Try a success rate of 66%.'):
 tr('多保住的产出还不够支付成本。成功率超过三分之二才划算。','Extra output falls short of cost. The success rate must exceed two thirds to pay for the service.'));
 const days=value('days'),units=120*(2-days),net=units*5-200;
 paint('days',days,units,(net<0?'−':'')+money(fmt(Math.abs(net))),tr('多交 '+units+' 件，按每件 5 刀折算，再扣 200 刀核验成本。','Extra output of '+units+' units at $5 each, less $200 in verification costs.'));
}
for(const id of ['traffic','credit','relief','extra','days','accuracy'])$(id).addEventListener('input',more);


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
 
 targets.forEach(link=>{
   const active=link.dataset.target===id;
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
 const meta=document.querySelector('meta[name="description"]');
 if(!meta.dataset.english) meta.dataset.english=meta.content;
 meta.content=tr('Jia Tian 的非交换货币理论交互专著，从一笔 100 刀的修车费讲到国债与股票。',meta.dataset.english);
 document.title=tr('AI 货币：非交换货币理论','AI Money: Noncommutative Monetary Theory')+' · Jia Tian · Wium.ai';
 document.querySelector('meta[property="og:title"]').content=tr('AI 货币：非交换货币理论','AI Money: Noncommutative Monetary Theory');
 $('menu').setAttribute('aria-label',tr('目录','Contents'));
 pressed($('enBtn'),en);pressed($('zhBtn'),!en);
 closeMenu();update();all('.solved').forEach(feedback);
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
window.addEventListener('hashchange',openHash);
function openHash(){
 let id=location.hash.slice(1);
 const legacy={tensor:'geometry',observe:'field',sharp:'field',example:'field',limits:'field',bounds:'field',scope:'output'};
 const re=Object.hasOwn(legacy,id);
 if(re) id=legacy[id];
 if(id==='symbols'||id==='sources'||re){
  const a=$(id);
  if(['symbols','sources'].includes(id)) a.querySelector('details').open=true;
  if(['sharp','example','limits'].includes(location.hash.slice(1))) a.querySelector('details:last-of-type').open=true;
  requestAnimationFrame(()=>a.scrollIntoView({block:'start'}));
 }
 refresh();
}
all('a[href="#symbols"],a[href="#sources"]').forEach(a=>a.addEventListener('click',()=>{$(a.hash.slice(1)).querySelector('details').open=true;}));
all('details').forEach(d=>d.addEventListener('toggle',refresh));
openHash();

})();

