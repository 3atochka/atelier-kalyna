(()=>{
const $=id=>document.getElementById(id);
const N=6,SIZE=42,KEY='atelier-kalyna-v3';

/* ---------- дані: серії, ланцюжки, предмети ---------- */
const SER=['Краса','Мода','Дарунки','Кав’ярня','Море'];
const SERAT=[0,0,0,6,14];
const SIDE=0.22; /* шанс, що зі скрині випаде додатковий (другий) предмет серії */
const CH=[
 {name:'Макіяж',col:'#f28fa9',items:['Спонж','Пензлик','Туш','Помада','Пудреничка','Палетка','Косметичка']},
 {name:'Парфуми',col:'#e58be6',items:['Крапля','Флакон','Спрей','Набір','Графин']},
 {name:'Одяг',col:'#a898f5',items:['Ґудзик','Футболка','Спідниця','Блуза','Сукня','Вечірня сукня','Весільна сукня']},
 {name:'Аксесуари',col:'#5fd0c8',items:['Окуляри','Шарф','Капелюх','Туфлі','Сумочка','Валіза']},
 {name:'Коштовності',col:'#f1c45c',items:['Перлина','Сережки','Каблучка','Намисто','Діадема','Корона','Скриня скарбів']},
 {name:'Квіти',col:'#8fd67a',items:['Насінина','Паросток','Троянда','Букет','Кошик','Квітковий візок']},
 {name:'Кава',col:'#c1865a',items:['Зерно','Пакет зерна','Паперовий стакан','Чашка','Кавник','Кавомашина']},
 {name:'Десерти',col:'#ff9f6b',items:['Цукерка','Печиво','Морозиво','Кекс','Тістечко','Торт']},
 {name:'Мешканці моря',col:'#4fa9ff',items:['Морська зірка','Рибка','Восьминіг','Дельфін','Кит']},
 {name:'Мушлі',col:'#7fd3f0',items:['Мушля','Равлик','Мушля з перлиною','Корал','Підводний скарб']},
 {name:'Скриня краси',col:'#f28fa9',gen:1,items:['Шкатулка','Скриня','Велика скриня']},
 {name:'Скриня моди',col:'#a898f5',gen:1,items:['Шкатулка','Скриня','Велика скриня']},
 {name:'Скриня дарунків',col:'#f1c45c',gen:1,items:['Шкатулка','Скриня','Велика скриня']},
 {name:'Скриня кав’ярні',col:'#c1865a',gen:1,items:['Шкатулка','Скриня','Велика скриня']},
 {name:'Скриня моря',col:'#4fa9ff',gen:1,items:['Шкатулка','Скриня','Велика скриня']}
];
const LEN=c=>CH[c].items.length;
const serOf=c=>c<10?c>>1:c-10;
const SC=[0,1,2,3,4].map(k=>CH[10+k].col);
const isGen=x=>x&&x.c>=10;

const {EMB,CROWN}=KalynaIcons,IC=KalynaIcons.build(SC),icon=(c,l)=>IC[c][l-1];
const P=KalynaPeople,FX=KalynaFX,GOLD=['#f3c13f','#ffe9a8','#ffffff'];
const fxq=[]; /* спалахи, що чекають на відмальовування поля */

const NAMES=P.names;
const CHAP=[0,3,8,15,25,40,60];
const STORY=[
 ['Ключ і вивіска','Тітка Ліда залишила Мирославі ключ від ательє, вицвілу вивіску з калиною й коробку нитяних котушок. У приміщенні пахло пилом і лавандою. Перші клієнтки вже чекали під дверима.'],
 ['Ожила вітрина','Після перших замовлень вітрина ожила. У шухляді під касою Мирослава знайшла тітчин блокнот. На кожній сторінці були ескіз і підпис: «Для тієї, хто приходить по пораду, а не по моду».'],
 ['Двійник блокнота','Клієнтка Дарина розповіла, що бачила такий самий блокнот у майстерні на іншому кінці міста. Хтось змальовував Лідині ескізи, і навіть підписи там були ті самі.'],
 ['Слід від голки','Мирослава пішла за цим слідом і знайшла стару майстриню Соломію. Виявилося, що вони з Лідою ще замолоду разом малювали ці ескізи, а потім посварилися через дрібницю й роками не бачилися.'],
 ['Спільна колекція','Соломія запропонувала зробити колекцію вдвох: Лідині лінії та її власний крій. Ательє вперше за багато років світилося допізна, бо до показу лишалося кілька днів.'],
 ['Тихий показ','Показ вийшов камерним і теплим. Після останнього виходу Мирослава повісила на дверях нову вивіску: ту саму калину, але вже зі свіжою фарбою.'],
 ['Нова сторінка','Тепер блокнот лежить на вітрині, відкритий на чистій сторінці. Кожен, хто заходить, може залишити там власний ескіз. Ательє Калина працює далі.']
];
const MAST=[
 {k:'lucky',n:'Щасливий крій',d:'Додатковий шанс, що скриня видасть предмет 2 рівня.',step:6,base:40},
 {k:'twin',n:'Подвійна нитка',d:'Додатковий шанс, що скриня видасть одразу два предмети.',step:5,base:60}
];
const MAXR=5;

let S,sel=null,drag=null,ghost=null,tab=null,collS=0,msg='',msgT=null,confirmReset=false,pendImp=null,setNote='',storyTab='ch',cliOpen=null;
const pop=new Set();
const rnd=n=>Math.floor(Math.random()*n);
const sellVal=l=>Math.max(1,2**(l-2));
const nm=(c,l)=>CH[c].items[l-1];
const hue=s=>[...s].reduce((a,ch)=>a+ch.charCodeAt(0)*37,0)%360;
const canMerge=(a,b)=>a&&b&&a.c===b.c&&a.l===b.l&&a.l<LEN(a.c);

/* ---------- стан ---------- */
function fresh(){
  const g=Array(SIZE).fill(null);
  [37,39,41].forEach((p,i)=>{g[p]={c:10+i,l:1}});
  const free=[...Array(SIZE).keys()].filter(i=>!g[i]).sort(()=>Math.random()-.5);
  [0,2,4].forEach(c=>{g[free.pop()]={c,l:1};g[free.pop()]={c,l:1}});
  g[free.pop()]={c:rnd(6),l:2};g[free.pop()]={c:rnd(6),l:2};
  return {v:3,grid:g,ser:3,coins:0,served:0,orders:[],mast:{lucky:0,twin:0},seen:{},chap:1,chapSeen:0,daily:null,streak:{n:0,last:''},cli:{},cliSeen:{}};
}
const valid=s=>s&&s.v===3&&Array.isArray(s.grid)&&s.grid.length===SIZE&&Array.isArray(s.orders)&&s.mast;
/* збереження відкладене (400 мс), щоб серія тапів давала один запис; миттєво при згортанні/закритті */
let saveT=null;
function flush(){clearTimeout(saveT);saveT=null;S.t=Date.now();try{localStorage.setItem(KEY,JSON.stringify(S))}catch(e){}}
/* Друга вкладка чи встановлений застосунок могли зберегти новіший прогрес: підхоплюємо його, щоб старий стан у пам’яті його не затер. */
function adoptNewer(raw){
  if(saveT)return; /* власні незбережені зміни важливіші за чужі */
  let n;try{n=JSON.parse(raw!==undefined?raw:localStorage.getItem(KEY))}catch(e){return}
  if(!valid(n)||!((n.t||0)>(S.t||0)))return;
  abortDrag();S=n;repair(S);ensureDay();sel=null;render();
}
function save(){clearTimeout(saveT);saveT=setTimeout(flush,400)}
document.addEventListener('visibilitychange',()=>{if(document.hidden&&saveT)flush()});
window.addEventListener('pagehide',()=>{if(saveT)flush()});
function load(){try{const s=JSON.parse(localStorage.getItem(KEY));return valid(s)?s:null}catch(e){return null}}
const key=x=>x.c+'-'+x.l;
const tally=a=>{const m={};a.forEach(x=>{const k=key(x);m[k]=(m[k]||0)+1});return m};
function mark(x){const k=key(x);if(S.seen[k])return false;S.seen[k]=1;return true}

/* ---------- замовлення ---------- */
function makeOrder(){
  const d=S.served,maxL=Math.min(7,2+Math.floor(d/6));
  const taken=S.orders.map(o=>o.name);let name;
  do{name=NAMES[rnd(NAMES.length)]}while(taken.includes(name)&&taken.length<NAMES.length);
  const n=1+(d>=3&&Math.random()<.5?1:0)+(d>=12&&Math.random()<.4?1:0);
  const fav=P.has(name)?P.get(name).aff:-1; /* кожна клієнтка охочіше замовляє свою серію, якщо вона вже відкрита */
  const need=[];
  for(let i=0;i<n;i++){const k=i===0&&fav>=0&&fav<S.ser&&Math.random()<.6?fav:rnd(S.ser),c=2*k+(Math.random()<0.3?1:0),top=Math.min(LEN(c),maxL),lo=Math.max(1,top-2);need.push({c,l:lo+rnd(top-lo+1)})}
  need.sort((a,b)=>a.c-b.c||a.l-b.l);
  return {name,need};
}
function unlockSeries(){
  if(S.ser>=SER.length||S.served<SERAT[S.ser])return '';
  for(let i=SIZE-1;i>=0;i--)if(!S.grid[i]){
    S.grid[i]={c:10+S.ser,l:1};pop.add(i);mark(S.grid[i]);
    const n=SER[S.ser];S.ser++;return 'Нова серія: '+n+'. Скриня вже на вітрині.';
  }
  return '';
}
/* Купець: якщо на вітрині є 3 однакові предмети максимального рівня, приходить особливий клієнт і купує їх */
function vipOrder(){
  const m=tally(S.grid.filter(x=>x&&!isGen(x)&&x.l===LEN(x.c)));
  const ks=Object.keys(m).filter(k=>m[k]>=3).sort((a,b)=>(+b.split('-')[0])-(+a.split('-')[0]));
  if(!ks.length)return null;
  const [c,l]=ks[0].split('-').map(Number);
  return {name:'Купець',vip:1,need:[{c,l},{c,l},{c,l}]};
}
const vipReward=o=>Math.round(reward(o)*1.5);
let lastVip=null;
const reward=o=>o.need.reduce((a,n)=>a+3*2**(n.l-1),0);
const have=()=>tally(S.grid.filter(Boolean));
function canServe(o){
  const h=have(),u=tally(o.need);
  return Object.keys(u).every(k=>(h[k]||0)>=u[k]);
}
const lvl=n=>P.THR.filter(t=>n>=t).length;
const cliUnseen=()=>P.names.some(n=>lvl(S.cli[n]||0)>(S.cliSeen[n]||0));
function serve(oi){
  const vip=oi==='vip',o=vip?vipOrder():S.orders[oi];if(!o||!canServe(o))return;
  o.need.forEach(n=>{const i=S.grid.findIndex(x=>x&&x.c===n.c&&x.l===n.l);S.grid[i]=null});
  const r=vip?vipReward(o):reward(o);S.coins+=r;S.served++;if(!vip)S.orders[oi]=makeOrder();
  const who=!vip&&P.has(o.name)?o.name:null;let fr='';
  if(who){const k=S.cli[who]=(S.cli[who]||0)+1,li=P.THR.indexOf(k);if(li>=0){S.coins+=P.PRIZE[li];fr=who+': нова історія дружби (вкладка «Клієнти»). Подарунок: +'+P.PRIZE[li]+' монет.'}}
  if(sel!=null&&!S.grid[sel])sel=null;
  const nc=CHAP.filter(t=>t<=S.served).length,ns=unlockSeries(),newCh=nc>S.chap;
  S.chap=Math.max(S.chap,nc);
  if(ns)say(ns);else if(fr)say(fr);else if(newCh)say('Відкрилась нова глава історії.');
  else say(who?who+': «'+P.get(who).thanks[S.cli[who]%3]+'» +'+r+' монет.':'Замовлення виконано: +'+r+' монет.');
  FX.play('serve');fxq.push({id:'coins',cols:GOLD,n:12});progress('serve',1);
  save();render();
}
function swapOrder(oi){if(S.coins<5)return;S.coins-=5;S.orders[oi]=makeOrder();FX.play('coin');save();render()}

/* ---------- щоденні завдання та бонус за вхід ---------- */
const pad=n=>String(n).padStart(2,'0');
const ymd=d=>d.getFullYear()+'-'+pad(d.getMonth()+1)+'-'+pad(d.getDate());
const today=()=>ymd(new Date());
const dayBefore=t=>{const [y,m,d]=t.split('-').map(Number),x=new Date(y,m-1,d);x.setDate(x.getDate()-1);return ymd(x)};
const BONUS=[10,15,20,25,30,40,60]; /* нагорода за вхід залежить від серії днів поспіль */
const QT={ /* тип: підпис, ціль і нагорода від рівня прогресу (tier 0..3) */
  merge:{t:'Обʼєднай предмети',n:t=>10+4*t,r:t=>18+6*t},
  serve:{t:'Обслужи клієнтів',n:t=>2+t,r:t=>25+10*t},
  spawn:{t:'Дістань предмети зі скринь',n:t=>12+4*t,r:t=>15+5*t},
  big:{t:'Створи предмет 4 рівня або вище',n:t=>1+t,r:t=>22+8*t}
};
const ALL_BONUS=30;
const dni=n=>n%10===1&&n%100!==11?'день':[2,3,4].includes(n%10)&&![12,13,14].includes(n%100)?'дні':'днів';
function makeQuests(){
  const tier=Math.min(3,Math.floor(S.served/10)),pool=Object.keys(QT);
  const out=[];while(out.length<3){const t=pool.splice(rnd(pool.length),1)[0];out.push({t,n:QT[t].n(tier),p:0,r:QT[t].r(tier),c:0})}
  return out;
}
/* новий день: нові завдання (виклик безпечний будь-коли) */
function ensureDay(){
  const t=today();
  if(S.daily&&S.daily.d===t)return false;
  S.daily={d:t,bonus:0,all:0,q:makeQuests()};return true;
}
function progress(type,n){
  ensureDay();
  const q=S.daily.q.find(x=>x.t===type);
  if(!q||q.p>=q.n)return;
  q.p=Math.min(q.n,q.p+n);
  if(q.p>=q.n){FX.play('coin');say('Завдання дня виконано: забери нагороду.')}
}
const streakNow=()=>{const t=today();return S.streak.last===t||S.streak.last===dayBefore(t)?S.streak.n:0};
const loginNext=()=>{const t=today();return S.streak.last===t?S.streak.n:streakNow()+1};
const loginAmount=()=>BONUS[Math.min(loginNext(),BONUS.length)-1];
const dailyReady=()=>!!S.daily&&(!S.daily.bonus||S.daily.q.some(q=>q.p>=q.n&&!q.c));
function claimLogin(){
  ensureDay();if(S.daily.bonus)return;
  const a=loginAmount();S.streak={n:loginNext(),last:today()};S.daily.bonus=1;S.coins+=a;
  FX.play('coin');fxq.push({id:'coins',cols:GOLD,n:10});say('Бонус за вхід: +'+a+' монет.');save();render();
}
function claimQuest(i){
  ensureDay();const q=S.daily.q[i];if(!q||q.c||q.p<q.n)return;
  q.c=1;S.coins+=q.r;let extra=0;
  if(!S.daily.all&&S.daily.q.every(x=>x.c)){S.daily.all=1;extra=ALL_BONUS;S.coins+=extra}
  FX.play('serve');fxq.push({id:'coins',cols:GOLD,n:12});
  say('Нагорода: +'+(q.r+extra)+' монет'+(extra?' (разом із бонусом за всі три)':'')+'.');save();render();
}

/* ---------- дії на вітрині ---------- */
function spawnFrom(i){
  const g=S.grid[i],s=g.c-10,l=g.l,r0=Math.floor(i/N),c0=i%N;
  const empty=[];S.grid.forEach((x,j)=>{if(!x)empty.push({j,d:Math.abs(Math.floor(j/N)-r0)+Math.abs(j%N-c0)+Math.random()*.9})});
  if(!empty.length){say('Вітрина повна. Обʼєднай або продай щось.');FX.play('no');render();return}
  empty.sort((a,b)=>a.d-b.d);
  const n=(empty.length>1&&Math.random()<(l-1)*.12+S.mast.twin*.05)?2:1;
  let fresh2=null;
  for(let k=0;k<n;k++){
    const p=empty[k].j,c=2*s+(Math.random()<SIDE?1:0),lv=Math.random()<(l-1)*.1+S.mast.lucky*.06?2:1;
    S.grid[p]={c,l:lv};pop.add(p);fxq.push({i:p,cols:[SC[s],'#ffffff'],n:5});if(mark(S.grid[p]))fresh2=S.grid[p];
  }
  progress('spawn',n);FX.play('spawn');
  if(fresh2)say('Нова знахідка: '+nm(fresh2.c,fresh2.l)+'.');
  save();render();
}
function act(from,to){
  if(from===to)return;
  const a=S.grid[from],b=S.grid[to];if(!a)return;
  if(!b){S.grid[to]=a;S.grid[from]=null;pop.add(to);FX.play('drop')}
  else if(canMerge(a,b)){
    const r={c:a.c,l:a.l+1},top=r.l===LEN(r.c),col=SC[serOf(r.c)];S.grid[to]=r;S.grid[from]=null;pop.add(to);
    fxq.push({i:to,cols:top?GOLD.concat(col):[col,'#ffffff',GOLD[0]],n:top?20:6+r.l,big:top});FX.play('merge',r.l,top);
    progress('merge',1);if(r.l>=4)progress('big',1);
    if(mark(r))say('Нова знахідка: '+nm(r.c,r.l)+'.');
  }else{S.grid[from]=b;S.grid[to]=a;pop.add(to);pop.add(from);FX.play('drop')}
  save();
}
function sellAt(i){
  const x=S.grid[i];if(!x)return;
  if(isGen(x)){say('Скриню не можна продати: з неї виходять предмети.');FX.play('no');return}
  const v=sellVal(x.l);S.coins+=v;S.grid[i]=null;sel=null;
  say('Продано: '+nm(x.c,x.l)+' (+'+v+').');FX.play('coin');save();
}
function tap(i){
  const x=S.grid[i],a=sel!=null?S.grid[sel]:null;
  if(isGen(x)&&!canMerge(a,x)){sel=null;spawnFrom(i);return}
  if(sel==null){if(x){sel=i;FX.play('tick')}}
  else if(sel===i){sel=null}
  else if(!a){sel=x?i:null}
  else if(!x||canMerge(a,x)){act(sel,i);sel=null}
  else sel=i;
  render();
}

/* ---------- відмальовування ---------- */
const cls=(...a)=>a.filter(Boolean).join(' ');
const esc=t=>String(t).replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';');
function itemHTML(c,l,extra){
  const n=LEN(c),max=l===n,gen=CH[c].gen,k=serOf(c);
  return `<div class="${cls('item',max&&'max',gen&&'chest',extra)}" style="--c:${SC[k]};--p:${14+Math.round(26*l/n)}">${gen?'':`<i class="sb">${EMB[k]}</i>`}${icon(c,l)}<i class="pips">${'<b></b>'.repeat(l)}</i>${max?CROWN:''}${gen?'<i class="tapb">+</i>':''}</div>`;
}
function renderHeader(){$('served').textContent=`Обслужено клієнтів: ${S.served}`;$('coins').textContent=S.coins}
function chip(n,ok){
  const t=`${nm(n.c,n.l)}, рівень ${n.l}`;
  return `<div class="${cls('mini',ok&&'ok')}" title="${t}" aria-label="${t}${ok?', є на вітрині':''}">${itemHTML(n.c,n.l)}</div>`;
}
function renderOrders(){
  const h=have(),v=vipOrder();
  const list=S.orders.map((o,oi)=>({o,oi}));
  if(v)list.unshift({o:v,oi:'vip'});
  const vk=v?key(v.need[0]):null;
  if(vk&&vk!==lastVip){lastVip=vk;$('orders').scrollLeft=0;msg=`Прийшов купець: бере 3 × ${nm(v.need[0].c,v.need[0].l)} з бонусом.`;clearTimeout(msgT);msgT=setTimeout(()=>{msg='';renderStatus()},3600)}
  else if(!vk)lastVip=null;
  $('orders').innerHTML=list.map(({o,oi})=>{
    const u={},ready=canServe(o),vip=o.vip;
    const chips=o.need.map(n=>{const k=key(n);u[k]=(u[k]||0)+1;return chip(n,(h[k]||0)>=u[k])}).join('');
    const bg=vip?'#f3c13f':`hsl(${hue(String(o.name))} 55% 72%)`,av=!vip&&P.has(o.name);
    return `<div class="${cls('ord',ready&&'ready',vip&&'vip')}"><div class="who"><span class="${cls('av',av&&'face')}" style="background:${bg}">${vip?'★':av?P.face(o.name):esc([...o.name][0]||'?')}</span><span class="nm">${esc(o.name)}</span><span class="rw">+${vip?vipReward(o):reward(o)}<i class="coin"></i></span></div><div class="needs">${chips}</div><div class="oa"><button type="button" class="serve" data-o="${oi}"${ready?'':' disabled'}>${vip?'Продати':ready?'Здати':'Бракує'}</button>${vip?'':`<button type="button" class="swap" data-s="${oi}" aria-label="Замінити замовлення за 5 монет"${S.coins>=5?'':' disabled'}>↻ 5</button>`}</div></div>`;
  }).join('');
}
function renderBoard(){
  const sx=sel!=null?S.grid[sel]:null,sa=sx&&!isGen(sx)?serOf(sx.c):-1;
  const vv=vipOrder(),nd=new Set();
  S.orders.concat(vv?[vv]:[]).forEach(o=>o.need.forEach(n=>nd.add(key(n))));
  $('board').innerHTML=S.grid.map((x,i)=>{
    const gen=x&&isGen(x);
    const inner=x?itemHTML(x.c,x.l,cls(pop.has(i)&&'pop',gen&&serOf(x.c)===sa&&'hint',!gen&&nd.has(key(x))&&'need')):'';
    const a11y=x?` tabindex="0" role="button" aria-label="${nm(x.c,x.l)}, рівень ${x.l}${gen?'. Торкнись, щоб отримати предмет':''}"`:'';
    return `<div class="${cls('cell',i===sel&&'sel')}" data-i="${i}"${a11y}>${inner}</div>`;
  }).join('');
  pop.clear();
}
function renderStatus(){
  const free=S.grid.filter(x=>!x).length,a=sel!=null?S.grid[sel]:null;
  const t=msg||(a
    ?`${nm(a.c,a.l)} · ${SER[serOf(a.c)]}, рівень ${a.l} з ${LEN(a.c)}. ${a.l===LEN(a.c)?'Найвищий рівень: для замовлень або на продаж.':'Торкнись такого самого, щоб обʼєднати.'}`
    :S.served<3?'Торкнись скрині, щоб отримати предмет. Однакові предмети перетягуй один на одного.':'Торкнись предмета, щоб побачити назву.');
  $('st').textContent=t;$('free').textContent=`Вільно: ${free}`;
}
function renderSell(){
  const a=sel!=null?S.grid[sel]:null;
  $('sellTxt').textContent=a&&!isGen(a)?`Продати +${sellVal(a.l)}`:'Продати';
}
function renderBar(){$('dot').hidden=!(S.chap>S.chapSeen||cliUnseen());$('dlyDot').hidden=!dailyReady()}
function render(){renderHeader();renderOrders();renderBoard();renderStatus();renderSell();renderBar();if(tab)renderSheet();
  while(fxq.length){const f=fxq.shift(),el=f.id?$(f.id):board.children[f.i];if(el)FX.burst(el.getBoundingClientRect(),f.cols,f.n,f.big)}}
function say(t){msg=t;clearTimeout(msgT);msgT=setTimeout(()=>{msg='';renderStatus()},3200);renderStatus()}

/* ---------- панелі ---------- */
function openSheet(t){tab=t;confirmReset=false;document.body.classList.add('sheet-open');renderSheet();$('sheet').scrollTop=0;
  if(t==='story'){if(S.chap>S.chapSeen)storyTab='ch';else if(cliUnseen())storyTab='cl';markCli();S.chapSeen=S.chap;save();renderBar();renderSheet()}}
function markCli(){if(storyTab!=='cl')return;P.names.forEach(n=>{const l=lvl(S.cli[n]||0);if(l)S.cliSeen[n]=l})}
function closeSheet(){tab=null;confirmReset=false;pendImp=null;setNote='';document.body.classList.remove('sheet-open')}
function renderSheet(){
  let title,body;
  if(tab==='story'){
    title='Історія';
    const seg=`<div class="seg" role="tablist">${[['ch','Глави'],['cl','Клієнти']].map(([k,t])=>`<button type="button" role="tab" aria-selected="${storyTab===k}" class="${cls(storyTab===k&&'on')}" data-sg="${k}">${t}${k==='cl'&&cliUnseen()?'<i class="dot2"></i>':''}</button>`).join('')}</div>`;
    if(storyTab==='cl'){
      body=seg+P.names.map(n=>{
        const w=P.get(n),c=S.cli[n]||0,L=lvl(c),open=cliOpen===n;
        return `<div class="${cls('cl',open&&'open')}"><button type="button" class="clh" data-cl="${n}" aria-expanded="${open}"><span class="av big">${P.face(n)}</span><span class="clt"><b>${n}</b><small>${w.trait}</small></span><span class="hearts" aria-label="Дружба: ${L} з 3">${[0,1,2].map(i=>`<i class="${i<L?'on':''}"></i>`).join('')}</span></button>`
          +(open?`<div class="clb"><p class="clc">Обслужено: ${c}. ${L<3?`Наступна історія після ${P.THR[L]} замовлень (ще ${P.THR[L]-c}).`:'Усі історії відкрито.'}</p>${w.story.slice(0,L).map((t,i)=>`<article class="ch"><h3>Історія ${i+1}</h3><p>${t}</p></article>`).join('')}</div>`:'')+`</div>`;
      }).join('');
    }else body=seg+STORY.map(([t,d],i)=>i<S.chap?`<article class="ch"><h3>Глава ${i+1}. ${t}</h3><p>${d}</p></article>`
      :i===S.chap?`<p class="lock">Глава ${i+1} відкриється після ${CHAP[i]} клієнтів. Ще ${CHAP[i]-S.served}.</p>`:'').join('');
  }else if(tab==='coll'){
    const total=CH.reduce((a,c)=>a+c.items.length,0),found=(c,l)=>S.seen[key({c,l})];
    title=`Колекція · ${Object.keys(S.seen).length} з ${total}`;
    const tabs=SER.map((n,i)=>`<button type="button" class="${cls('stab',i===collS&&'on',i>=S.ser&&'lk')}" data-ser="${i}"><div class="ico">${itemHTML(2*i,4)}</div><span>${n}</span></button>`).join('');
    const chain=c=>{
      const it=CH[c].items,got=it.filter((_,li)=>found(c,li+1)).length;
      const cells=it.map((name,li)=>found(c,li+1)?`<button type="button" class="ct" data-n="${c}-${li+1}" aria-label="${name}"><div>${itemHTML(c,li+1)}</div></button>`:'<div class="ct unseen" aria-label="Ще не знайдено">?</div>').join('');
      return `<div class="chbar"><span>${CH[c].name}</span><b>${got}/${it.length}</b></div><div class="col">${cells}</div>`;
    };
    body=`<div class="stabs">${tabs}</div><p id="colInfo">Торкнись предмета, щоб побачити назву.</p>${[2*collS,2*collS+1,10+collS].map(chain).join('')}`;
  }else if(tab==='daily'){
    ensureDay();title='Завдання дня';
    const d=S.daily,st=streakNow(),nx=loginNext();
    const week=BONUS.map((a,i)=>`<span class="${cls('wd',i<(d.bonus?nx:st)&&'on',!d.bonus&&i===nx-1&&'cur')}"><b>${a}</b></span>`).join('');
    body=`<div class="ms"><h3>Бонус за вхід</h3><p>${st||d.bonus?`Серія: ${d.bonus?nx:st} ${dni(d.bonus?nx:st)}${d.bonus?' поспіль':'. Не перерви її'}.`:'Заходь щодня, і нагорода зростатиме.'}</p><div class="week">${week}</div>`
      +`<button type="button" class="buy" data-d="login"${d.bonus?' disabled':''}>${d.bonus?'Сьогодні вже отримано':'Забрати +'+loginAmount()}<i class="coin"></i></button></div>`
      +d.q.map((q,i)=>`<div class="ms"><h3>${QT[q.t].t}</h3><div class="qbar" role="progressbar" aria-valuemin="0" aria-valuemax="${q.n}" aria-valuenow="${q.p}"><i style="width:${Math.round(100*q.p/q.n)}%"></i><span>${q.p} з ${q.n}</span></div>`
        +`<button type="button" class="buy" data-d="${i}"${q.c||q.p<q.n?' disabled':''}>${q.c?'Забрано':q.p<q.n?'Нагорода +'+q.r:'Забрати +'+q.r}<i class="coin"></i></button></div>`).join('')
      +`<p class="note">${d.all?'Усі три завдання виконано: бонус отримано.':`Усі три завдання: ще +${ALL_BONUS} монет. `}Нові завдання зʼявляться завтра.</p>`;
  }else if(tab==='set'){
    title='Налаштування';
    const tg=(k,t)=>`<button type="button" class="${cls('tg',FX.get(k)&&'on')}" data-o="${k}" aria-pressed="${FX.get(k)}">${t}: ${FX.get(k)?'увімкнено':'вимкнено'}</button>`;
    body=`<div class="ms"><h3>Звук і вібрація</h3><div class="tgs">${tg('snd','Звук')}${FX.canVib()?tg('vib','Вібрація'):''}</div></div>`
      +`<div class="ms"><h3>Резервна копія</h3><p>Прогрес живе у браузері цього пристрою і зникне, якщо очистити дані сайту. Збережи копію у файл, щоб її можна було відновити.</p>`
      +`<button type="button" class="buy" id="exp">Зберегти копію</button><button type="button" class="buy" id="imp">Відновити з файлу…</button><input type="file" id="impf" accept=".json,application/json" hidden>`
      +(setNote?`<p class="note" role="status">${setNote}</p>`:'')
      +(pendImp?`<p>У файлі: клієнтів ${pendImp.served}, монет ${pendImp.coins}. Зараз у грі: клієнтів ${S.served}, монет ${S.coins}. Замінити поточний прогрес?</p><button type="button" class="buy" id="impok">Так, замінити</button><button type="button" class="rst" id="impno">Скасувати</button>`:'')
      +`</div><p class="ver">Версія гри: ${window.BUILD||'локальна'}</p>`;
  }else{
    title='Майстерність';
    body=MAST.map(m=>{
      const r=S.mast[m.k],cost=m.base*2**r,max=r>=MAXR;
      return `<div class="ms"><h3>${m.n}</h3><p>${m.d}</p><div class="rank">${Array.from({length:MAXR},(_,i)=>`<b class="${i<r?'on':''}"></b>`).join('')}<span>&nbsp;Бонус: ${r*m.step}%</span></div><button type="button" class="buy" data-m="${m.k}"${max||S.coins<cost?' disabled':''}>${max?'Максимум':`Покращити · ${cost} <i class="coin"></i>`}</button></div>`;
    }).join('')+`<button type="button" class="${cls('rst',confirmReset&&'sure')}" id="rst">${confirmReset?'Точно? Увесь прогрес зникне':'Почати спочатку'}</button>`;
  }
  $('sheet').innerHTML=`<div class="sh"><h2>${title}</h2><button type="button" class="x" id="closeX">Закрити</button></div>${body}`;
}

/* Лагодить збереження, яке пройшло перевірку форми, але має дивні значення (інакше гра могла б назавжди зависнути на ньому). */
function repair(s){
  const it=x=>x&&Number.isInteger(x.c)&&x.c>=0&&x.c<CH.length&&Number.isInteger(x.l)&&x.l>=1&&x.l<=LEN(x.c);
  const num=(v,d)=>Number.isFinite(v)&&v>=0?Math.floor(v):d;
  s.grid=s.grid.map(x=>it(x)?{c:x.c,l:x.l}:null);
  s.coins=num(s.coins,0);s.served=num(s.served,0);s.chapSeen=num(s.chapSeen,0);
  s.ser=Math.min(SER.length,Math.max(3,Number.isInteger(s.ser)?s.ser:3));
  s.mast={lucky:Math.min(MAXR,num(s.mast&&s.mast.lucky,0)),twin:Math.min(MAXR,num(s.mast&&s.mast.twin,0))};
  s.orders=s.orders.filter(o=>o&&typeof o.name==='string'&&o.name.length>0&&Array.isArray(o.need)&&o.need.length>0&&o.need.every(n=>it(n)&&n.c<2*s.ser))
    .slice(0,3).map(o=>({name:o.name.slice(0,24),need:o.need.map(n=>({c:n.c,l:n.l}))}));
  const sn={};if(s.seen&&typeof s.seen==='object')Object.keys(s.seen).forEach(k=>{const m=/^(\d+)-(\d+)$/.exec(k);if(m&&it({c:+m[1],l:+m[2]}))sn[k]=1});
  s.seen=sn;
  const cl={},cs={};P.names.forEach(n=>{const a=s.cli&&s.cli[n],b=s.cliSeen&&s.cliSeen[n];if(Number.isInteger(a)&&a>0)cl[n]=Math.min(a,99999);if(Number.isInteger(b)&&b>0)cs[n]=Math.min(b,3)});
  s.cli=cl;s.cliSeen=cs;
  const dd=s.daily,okq=q=>q&&QT[q.t]&&Number.isInteger(q.n)&&q.n>0&&q.n<=999&&Number.isInteger(q.p)&&q.p>=0&&Number.isInteger(q.r)&&q.r>=0&&q.r<=9999;
  s.daily=dd&&typeof dd.d==='string'&&/^\d{4}-\d\d-\d\d$/.test(dd.d)&&Array.isArray(dd.q)&&dd.q.length===3&&dd.q.every(okq)&&new Set(dd.q.map(q=>q.t)).size===3
    ?{d:dd.d,bonus:dd.bonus?1:0,all:dd.all?1:0,q:dd.q.map(q=>({t:q.t,n:q.n,p:Math.min(q.p,q.n),r:q.r,c:q.c?1:0}))}:null;
  const sk=s.streak;s.streak=sk&&Number.isInteger(sk.n)&&sk.n>=0&&sk.n<=9999&&typeof sk.last==='string'&&/^(\d{4}-\d\d-\d\d)?$/.test(sk.last)?{n:sk.n,last:sk.last}:{n:0,last:''};
}

/* ---------- резервна копія ---------- */
function sane(s){
  if(!valid(s))return false;
  const it=x=>x&&Number.isInteger(x.c)&&x.c>=0&&x.c<CH.length&&Number.isInteger(x.l)&&x.l>=1&&x.l<=LEN(x.c);
  return s.grid.every(x=>x===null||it(x))&&s.orders.every(o=>o&&Array.isArray(o.need)&&o.need.length>0&&o.need.every(it))
    &&s.orders.length<=3&&s.orders.every(o=>typeof o.name==='string'&&o.name.length>0&&o.name.length<=24)
    &&Number.isInteger(s.ser)&&s.ser>=3&&s.ser<=SER.length
    &&Number.isFinite(s.coins)&&s.coins>=0&&Number.isFinite(s.served)&&s.served>=0
    &&['lucky','twin'].every(k=>Number.isInteger(s.mast[k])&&s.mast[k]>=0&&s.mast[k]<=MAXR);
}
async function exportSave(){
  flush();
  const name='kalyna-'+new Date().toISOString().slice(0,10)+'.json';
  const file=new File([JSON.stringify({app:'atelier-kalyna',saved:new Date().toISOString(),state:S})],name,{type:'application/json'});
  try{
    if(navigator.canShare&&navigator.canShare({files:[file]})){
      await navigator.share({files:[file],title:'Ательє Калина: копія'});
      setNote='Копію збережено.';renderSheet();return;
    }
  }catch(e){if(e&&e.name==='AbortError')return}
  const a=document.createElement('a');a.href=URL.createObjectURL(file);a.download=name;
  document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),4000);
  setNote='Копію збережено у файл '+name+'.';renderSheet();
}
function readSave(f){
  pendImp=null;
  if(!f)return;
  if(f.size>1e6){setNote='Файл завеликий для копії гри.';renderSheet();return}
  f.text().then(t=>{
    let d;try{d=JSON.parse(t);if(d&&d.state)d=d.state}catch(e){d=null}
    if(sane(d)){pendImp=d;setNote=''}else setNote='Це не схоже на копію гри: файл не прочитано, прогрес не змінено.';
    renderSheet();
  }).catch(()=>{setNote='Не вдалося прочитати файл.';renderSheet()});
}

/* ---------- події ---------- */
$('orders').addEventListener('click',e=>{
  const s=e.target.closest('.serve'),w=e.target.closest('.swap');
  if(s&&!s.disabled)serve(s.dataset.o==='vip'?'vip':+s.dataset.o);else if(w&&!w.disabled)swapOrder(+w.dataset.s);
});
$('sell').addEventListener('click',()=>{if(sel!=null&&S.grid[sel]){sellAt(sel);render()}else say('Обери предмет або перетягни його сюди.')});
document.querySelector('.bar').addEventListener('click',e=>{const b=e.target.closest('[data-t]');if(b)openSheet(b.dataset.t)});
$('back').addEventListener('click',closeSheet);
$('gear').addEventListener('click',()=>{pendImp=null;setNote='';openSheet('set')});
$('dly').addEventListener('click',()=>openSheet('daily'));
/* повернулись до гри наступного дня: оновлюємо завдання */
document.addEventListener('visibilitychange',()=>{if(document.hidden||!S)return;adoptNewer();if(ensureDay()){save();render()}});
$('sheet').addEventListener('change',e=>{if(e.target.id==='impf'){readSave(e.target.files[0]);e.target.value=''}});
window.addEventListener('pointerdown',()=>FX.unlock(),{passive:true});
$('sheet').addEventListener('click',e=>{
  if(e.target.closest('#closeX'))return closeSheet();
  const sg=e.target.closest('[data-sg]');
  if(sg){storyTab=sg.dataset.sg;markCli();save();renderBar();renderSheet();return}
  const cl=e.target.closest('[data-cl]');
  if(cl){cliOpen=cliOpen===cl.dataset.cl?null:cl.dataset.cl;renderSheet();return}
  const og=e.target.closest('[data-o]');
  if(og){FX.set(og.dataset.o,!FX.get(og.dataset.o));FX.play('tick');renderSheet();return}
  const dc=e.target.closest('[data-d]');
  if(dc){if(dc.dataset.d==='login')claimLogin();else claimQuest(+dc.dataset.d);return}
  if(e.target.closest('#exp'))return exportSave();
  if(e.target.closest('#imp')){$('impf').click();return}
  if(e.target.closest('#impno')){pendImp=null;setNote='';renderSheet();return}
  if(e.target.closest('#impok')){
    const d=pendImp;pendImp=null;setNote='';start(d);flush();sel=null;closeSheet();render();say('Прогрес відновлено з копії.');return}
  const sr=e.target.closest('[data-ser]');
  if(sr){collS=+sr.dataset.ser;renderSheet();return}
  const m=e.target.closest('[data-m]');
  if(m){const d=MAST.find(x=>x.k===m.dataset.m),r=S.mast[d.k],cost=d.base*2**r;
    if(r<MAXR&&S.coins>=cost){S.coins-=cost;S.mast[d.k]++;FX.play('coin');save();render()}return}
  const n=e.target.closest('[data-n]');
  if(n){const [c,l]=n.dataset.n.split('-').map(Number);$('colInfo').textContent=nm(c,l)+', рівень '+l+' з '+LEN(c)+'.';return}
  if(e.target.closest('#rst')){
    if(!confirmReset){confirmReset=true;renderSheet();return}
    S=fresh();ensureDay();S.orders.push(makeOrder(),makeOrder(),makeOrder());S.grid.forEach(x=>x&&mark(x));sel=null;save();closeSheet();render();
  }
});
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&tab)closeSheet()});

const board=$('board');
board.addEventListener('pointerdown',e=>{
  if(e.button!==0||drag)return; /* один жест за раз: другий палець ігноруємо */
  const cell=e.target.closest('.cell');if(!cell)return;
  drag={i:+cell.dataset.i,x:e.clientX,y:e.clientY,on:false,id:e.pointerId};
});
board.addEventListener('keydown',e=>{
  if(e.key!=='Enter'&&e.key!==' ')return;
  const cell=e.target.closest('.cell');if(!cell)return;
  e.preventDefault();const i=+cell.dataset.i;tap(i);
  const c=board.children[i];if(c)c.focus();
});
function startGhost(){
  const cell=board.children[drag.i],r=cell.getBoundingClientRect();
  dropBox={sell:$('sell').getBoundingClientRect(),cells:[...board.children].map(c=>{const q=c.getBoundingClientRect();return {cx:q.left+q.width/2,cy:q.top+q.height/2,w:q.width}})};
  ghost=document.createElement('div');ghost.className='ghost';
  ghost.style.width=r.width+'px';ghost.style.height=r.height+'px';
  ghost.innerHTML=cell.innerHTML.replace(' pop','');
  document.body.appendChild(ghost);
  const it=cell.querySelector('.item');if(it)it.classList.add('lift');
  const dx=S.grid[drag.i];
  if(dx&&!isGen(dx))[...board.children].forEach((c,j)=>{const y=S.grid[j];if(y&&isGen(y)&&serOf(y.c)===serOf(dx.c)){const t=c.querySelector('.item');if(t)t.classList.add('hint')}});
}
function clearOver(){document.querySelectorAll('.over').forEach(n=>n.classList.remove('over','mg'))}
/* Куди впаде предмет: рахуємо від центру «привида» (він висить на 18 px вище пальця), а не від самого пальця.
   Береться найближча клітинка в межах 0.75 її ширини, тож проміжки між клітинками не заважають;
   клітинка, з якою предмет зіллється, «притягує» трохи сильніше. */
const GHOST_UP=18;
let dropBox=null;
function dropAt(x,y,from){
  const gx=x,gy=y-GHOST_UP,sr=dropBox.sell,m=14,a=S.grid[from];
  const inSell=(px,py)=>px>=sr.left-m&&px<=sr.right+m&&py>=sr.top-m&&py<=sr.bottom+m;
  if(inSell(x,y)||inSell(gx,gy))return {sell:1};
  let best=null,bd=1e9;
  dropBox.cells.forEach((r,j)=>{
    let d=Math.hypot(gx-r.cx,gy-r.cy);
    if(d>r.w*.75)return;
    if(j!==from&&canMerge(a,S.grid[j]))d*=.7;
    if(d<bd){bd=d;best=j}
  });
  return best==null?null:{cell:best};
}
function endDrag(){if(ghost){ghost.remove();ghost=null}clearOver()}
window.addEventListener('pointermove',e=>{
  if(!drag||e.pointerId!==drag.id)return;
  if(!drag.on){
    if(Math.hypot(e.clientX-drag.x,e.clientY-drag.y)<8)return;
    if(!S.grid[drag.i]){drag=null;return}
    drag.on=true;startGhost();
  }
  ghost.style.left=e.clientX+'px';ghost.style.top=(e.clientY-GHOST_UP)+'px';
  clearOver();
  const t=dropAt(e.clientX,e.clientY,drag.i);
  if(t&&t.sell)$('sell').classList.add('over');
  else if(t&&t.cell!=null&&t.cell!==drag.i){const c=board.children[t.cell];c.classList.add('over');if(canMerge(S.grid[drag.i],S.grid[t.cell]))c.classList.add('mg')}
});
window.addEventListener('pointerup',e=>{
  if(!drag||e.pointerId!==drag.id)return;
  const d=drag;drag=null;
  if(!d.on){tap(d.i);return}
  const t=dropAt(e.clientX,e.clientY,d.i);
  endDrag();
  if(t&&t.sell)sellAt(d.i);else if(t&&t.cell!=null)act(d.i,t.cell);
  sel=null;render();
});
function abortDrag(){if(!drag)return;const on=drag.on;drag=null;if(on){endDrag();render()}}
window.addEventListener('pointercancel',e=>{if(drag&&e.pointerId===drag.id)abortDrag()});
window.addEventListener('blur',abortDrag);
window.addEventListener('storage',e=>{if(e.key===KEY&&e.newValue)adoptNewer(e.newValue)});
document.addEventListener('visibilitychange',()=>{if(document.hidden)abortDrag()});

/* без масштабування жестами і з фіксацією портретної орієнтації (де система дозволяє) */
['gesturestart','gesturechange','gestureend','dblclick'].forEach(t=>document.addEventListener(t,e=>e.preventDefault(),{passive:false}));
try{if(screen.orientation&&screen.orientation.lock)screen.orientation.lock('portrait').catch(()=>{})}catch(e){}

/* TEMP-UPDATE: скидає кеш офлайн-версії і завантажує свіжу гру (прогрес не чіпає) */
if(/github\.io$/.test(location.hostname)){$('upd').hidden=false;document.body.classList.add('hasupd')}
$('upd').addEventListener('click',async()=>{
  say('Оновлюю…');
  try{
    if('serviceWorker' in navigator){const rs=await navigator.serviceWorker.getRegistrations();await Promise.all(rs.map(r=>r.unregister()))}
    if(window.caches){const ks=await caches.keys();await Promise.all(ks.map(k=>caches.delete(k)))}
  }catch(e){}
  location.replace(location.pathname+'?u='+Date.now());
});

/* ---------- старт ---------- */
function start(d){
  S=valid(d)?d:(load()||fresh());
  repair(S);
  if(ensureDay())save(); /* завдання дня й нова гра фіксуються одразу, щоб перезавантаження не міняло їх */
  S.chap=CHAP.filter(t=>t<=S.served).length;
  S.grid.forEach(x=>x&&mark(x));
  unlockSeries();
  while(S.orders.length<3)S.orders.push(makeOrder());
  render();
}
const hot=window.claude&&window.claude.hot;
if(hot&&hot.snapshot)hot.snapshot(()=>S);
if(hot&&hot.ready)hot.ready(start);else start(hot&&hot.data);
})();
