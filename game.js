(()=>{
const $=id=>document.getElementById(id);
const N=6,SIZE=42,KEY='atelier-kalyna-v3';
/* Поле завжди 7 рядів по 6 клітинок. Додаткові клітинки купуються у коморі (STASHC). GRIDS з 48 і 54 клітинок лишились лише для міграції збережень v24–v25. */
const GRIDS=[SIZE,SIZE+N,SIZE+2*N],STASHC=[80,110,150,200,260,330,420,520,640,780,940,1100],SMAX=12,ROWREF=[0,400,1600],TOOLC={wand:1200,cut:700};

/* ---------- дані: серії, ланцюжки, предмети ---------- */
const SER=['Краса','Мода','Дарунки','Кав’ярня','Море','Книги','Музика'];
const SERAT=[0,0,0,6,14,22,34];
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
 {name:'Скриня моря',col:'#4fa9ff',gen:1,items:['Шкатулка','Скриня','Велика скриня']},
 {name:'Книги',col:'#2fa59a',items:['Закладка','Зошит','Підручник','Роман','Старовинна книга','Бібліотека']},
 {name:'Канцелярія',col:'#2fa59a',items:['Скріпка','Олівець','Ручка','Чорнильниця','Настільна лампа','Письмовий стіл']},
 {name:'Скриня книг',col:'#2fa59a',gen:1,items:['Шкатулка','Скриня','Велика скриня']},
 {name:'Інструменти',col:'#e0603c',items:['Нота','Губна гармошка','Бубон','Скрипка','Гітара','Синтезатор','Рояль']},
 {name:'Сцена',col:'#e0603c',items:['Квиток','Мікрофон','Колонка','Прожектор','Золота платівка','Сцена']},
 {name:'Скриня музики',col:'#e0603c',gen:1,items:['Шкатулка','Скриня','Велика скриня']}
];
const LEN=c=>CH[c].items.length;
/* Серія k: дві ланцюжки SERC[k] і скриня GEN[k]. Перші п’ять серій лежать підряд, шоста дописана в кінець, щоб старі збереження не змінювали сенсу. */
const SERC=[[0,1],[2,3],[4,5],[6,7],[8,9],[15,16],[18,19]],GEN=[10,11,12,13,14,17,20];
const SO=[];SERC.forEach((p,k)=>{p.forEach(c=>{SO[c]=k});SO[GEN[k]]=k});
const serOf=c=>SO[c];
const SC=GEN.map(c=>CH[c].col);
const isGen=x=>!!x&&!!CH[x.c]&&!!CH[x.c].gen;

const {EMB,CROWN}=KalynaIcons,IC=KalynaIcons.build(SC),icon=(c,l)=>IC[c][l-1];
const P=KalynaPeople,FX=KalynaFX,H=KalynaHome,GOLD=['#f3c13f','#ffe9a8','#ffffff'];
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
 {k:'lucky',n:'Щасливий крій',d:'Додатковий шанс, що скриня видасть предмет 2 рівня.',step:6,base:80},
 {k:'twin',n:'Подвійна нитка',d:'Додатковий шанс, що скриня видасть одразу два предмети.',step:5,base:120},
 {k:'pay',n:'Щедрі клієнти',d:'Клієнти платять більше за кожне замовлення.',step:3,base:100},
 {k:'sharp',n:'Гострі ножиці',d:'Шанс, що чарівна паличка чи ножиці не витратяться після застосування.',step:6,base:150}
];
const MUCH=SERC.flat(),MUF=n=>100+60*n,MUPCT=1; /* музей: по одному експонату на ланцюжок, плата зростає, кожен дає +1% до нагород */
/* реклама: одна кампанія за раз; діє на наступних cl клієнтів, додає pct% до нагороди */
const ADS=[{name:'Афіша',cost:400,cl:10,pct:30},{name:'Реклама в мережі',cost:900,cl:15,pct:40},{name:'Велика кампанія',cost:1500,cl:20,pct:50}];
/* вигляд: теми поля (0 безкоштовна) і улюбленці в кімнаті ательє; лише краса, без бонусів */
const THEMES=[{n:'Класика',c:0},{n:'Лаванда',c:600},{n:'Мʼята',c:600},{n:'Рожевий кварц',c:900},{n:'Нічне небо',c:1500},{n:'Золота шахівниця',c:2500}];
const PETS=[{n:'Кішка',c:1200},{n:'Папуга',c:1800},{n:'Песик',c:2500}];
const SLOTC=1500,ordN=()=>3+(S&&S.slot?1:0);
const MAXR=5;

let muSel=null,S,sel=null,drag=null,ghost=null,tab=null,collS=0,msg='',msgT=null,confirmReset=false,pendImp=null,setNote='',storyTab='ch',cliOpen=null,collMode='it',achFresh=new Set(),mastMode='sk',stashNote='';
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
  return {v:3,grid:g,ser:3,coins:0,served:0,orders:[],mast:{lucky:0,twin:0,pay:0,sharp:0},slot:0,mus:[],ad:null,cos:{own:[0],th:0,pown:[],pet:-1},seen:{},chap:1,chapSeen:0,daily:null,streak:{n:0,last:''},cli:{},cliSeen:{},stats:{merge:0,spawn:0,sell:0,crown:0,vip:0,quest:0,streak:0,gift:0,box:0},ach:{},achSeen:{},home:{wall:0,floor:0,light:0,plant:0,art:0,dummy:0},rank:0,stash:Array(SMAX).fill(null),sn:0,tools:{wand:0,cut:0}};
}
const valid=s=>s&&s.v===3&&Array.isArray(s.grid)&&GRIDS.includes(s.grid.length)&&Array.isArray(s.orders)&&s.mast;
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
const BOXES=[{n:'Малий сюрприз',c:300,L:[[4,70],[5,25],[6,5]]},{n:'Середній сюрприз',c:700,L:[[5,60],[6,30],[7,10]]},{n:'Великий сюрприз',c:1500,L:[[6,60],[7,40]]}];
const BOXSVG='<svg viewBox="0 0 48 48" width="30" height="30" aria-hidden="true"><rect x="8" y="22" width="32" height="20" rx="3" fill="none" stroke="currentColor" stroke-width="3"/><rect x="5" y="15" width="38" height="8" rx="3" fill="none" stroke="currentColor" stroke-width="3"/><path d="M24 15v27M24 15c-4-8-12-8-10-3 1.6 3.6 10 3 10 3zM24 15c4-8 12-8 10-3-1.6 3.6-10 3-10 3z" fill="none" stroke="currentColor" stroke-width="3" stroke-linejoin="round"/></svg>';
const TOOLSVG={wand:'<svg viewBox="0 0 48 48" width="30" height="30" aria-hidden="true"><path d="M8 40L28 20" fill="none" stroke="currentColor" stroke-width="4" stroke-linecap="round"/><path d="M34 5l2.4 6.2L42.6 13.6l-6.2 2.4L34 22.2l-2.4-6.2L25.4 13.6l6.2-2.4z" fill="currentColor"/><circle cx="14" cy="14" r="2.2" fill="currentColor"/><circle cx="40" cy="36" r="2.2" fill="currentColor"/></svg>',cut:'<svg viewBox="0 0 48 48" width="30" height="30" aria-hidden="true"><circle cx="14" cy="37" r="5.5" fill="none" stroke="currentColor" stroke-width="3"/><circle cx="34" cy="37" r="5.5" fill="none" stroke="currentColor" stroke-width="3"/><path d="M17.5 32.5L36 7M30.5 32.5L12 7" fill="none" stroke="currentColor" stroke-width="3.4" stroke-linecap="round"/></svg>'};
const tally=a=>{const m={};a.forEach(x=>{const k=key(x);m[k]=(m[k]||0)+1});return m};
function mark(x){const k=key(x);if(S.seen[k])return false;S.seen[k]=1;return true}

/* ---------- замовлення ---------- */
function makeOrder(){
  const d=S.served,maxL=Math.min(7,2+Math.floor(d/8));
  const taken=S.orders.map(o=>o.name);let name;
  do{name=NAMES[rnd(NAMES.length)]}while(taken.includes(name)&&taken.length<NAMES.length);
  const n=1+(d>=3&&Math.random()<.5?1:0)+(d>=12&&Math.random()<.4?1:0);
  const fav=P.has(name)?P.get(name).aff:-1; /* кожна клієнтка охочіше замовляє свою серію, якщо вона вже відкрита */
  const need=[];
  for(let i=0;i<n;i++){const k=i===0&&fav>=0&&fav<S.ser&&Math.random()<.6?fav:rnd(S.ser),c=SERC[k][Math.random()<0.3?1:0],top=Math.min(LEN(c),maxL),lo=Math.max(1,top-2);need.push({c,l:lo+rnd(top-lo+1)})}
  need.sort((a,b)=>a.c-b.c||a.l-b.l);
  return {name,need};
}
function unlockSeries(){
  if(S.ser>=SER.length||S.served<SERAT[S.ser])return '';
  for(let i=S.grid.length-1;i>=0;i--)if(!S.grid[i]){
    S.grid[i]={c:GEN[S.ser],l:1};pop.add(i);mark(S.grid[i]);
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
const homeBonus=()=>H.BONUS_STEP*H.HOME.reduce((a,x)=>a+((S.home&&S.home[x.k])||0),0); /* % до нагороди від декору ательє */
const payBonus=()=>3*((S.mast&&S.mast.pay)||0); /* % до нагороди від навички «Щедрі клієнти» */
const adBonus=()=>S.ad&&ADS[S.ad.t]?ADS[S.ad.t].pct:0; /* % до нагороди, поки діє рекламна кампанія */
const museumBonus=()=>MUPCT*((S.mus&&S.mus.length)||0); /* % до нагороди від експонатів музею */
const rankBonus=()=>H.RANK[Math.min(3,Math.max(0,(S.rank|0)))].bonus; /* % до нагороди від ступеня ательє */
const reward=o=>Math.round(o.need.reduce((a,n)=>a+3*2**(n.l-1),0)*(1+(homeBonus()+rankBonus()+payBonus()+museumBonus()+adBonus())/100));
const have=()=>tally(S.grid.filter(Boolean));
function canServe(o){
  const h=have(),u=tally(o.need);
  return Object.keys(u).every(k=>(h[k]||0)>=u[k]);
}
const lvl=n=>P.THR.filter(t=>n>=t).length;
const cliUnseen=()=>P.names.some(n=>lvl(S.cli[n]||0)>(S.cliSeen[n]||0));

/* ---------- досягнення ---------- */
const sumOf=o=>Object.keys(o).reduce((a,k)=>a+o[k],0);
const ACH=[
  {k:'merge',n:'Майстер обʼєднань',d:'Обʼєднуй однакові предмети.',T:[25,150,600],R:[10,30,100],v:()=>S.stats.merge},
  {k:'spawn',n:'Скарбничка',d:'Діставай предмети зі скринь.',T:[40,250,1000],R:[10,30,100],v:()=>S.stats.spawn},
  {k:'serve',n:'Улюблене ательє',d:'Обслуж клієнтів.',T:[5,30,100],R:[15,40,120],v:()=>S.served},
  {k:'crown',n:'Корони',d:'Збери найвищий рівень ланцюжка.',T:[1,10,40],R:[15,50,150],v:()=>S.stats.crown},
  {k:'collect',n:'Колекціонерка',d:'Відкрий нові предмети в колекції.',T:[15,40,70],R:[15,40,100],v:()=>Object.keys(S.seen).length},
  {k:'friends',n:'Друзі ательє',d:'Здобувай дружбу постійних клієнтів.',T:[3,10,24],R:[15,40,120],v:()=>P.names.reduce((a,n)=>a+lvl(S.cli[n]||0),0)},
  {k:'vip',n:'Купець',d:'Обслуж купця.',T:[1,5,20],R:[20,50,120],v:()=>S.stats.vip},
  {k:'daily',n:'Щодня',d:'Забирай нагороди за завдання дня.',T:[3,15,50],R:[10,30,100],v:()=>S.stats.quest},
  {k:'streak',n:'Вірність',d:'Заходь у гру кілька днів поспіль.',T:[3,7,14],R:[15,40,100],v:()=>Math.max(S.stats.streak,S.streak.n)},
  {k:'sell',n:'Торговка',d:'Продавай предмети.',T:[10,60,250],R:[5,20,60],v:()=>S.stats.sell},
  {k:'mastery',n:'Розвиток',d:'Прокачуй майстерність.',T:[1,4,10],R:[10,30,100],v:()=>sumOf(S.mast)},
  {k:'story',n:'Читачка',d:'Відкривай глави історії.',T:[3,5,7],R:[15,40,100],v:()=>S.chap},
  {k:'design',n:'Дизайнерка',d:'Купуй декор для ательє.',T:[1,6,18],R:[10,30,100],v:()=>sumOf(S.home)},
  {k:'rank',n:'Власниця',d:'Підвищуй ступінь ательє.',T:[1,2,3],R:[25,60,150],v:()=>S.rank|0},
  {k:'gift',n:'Щедра подруга',d:'Дари подарунки клієнтам.',T:[5,25,80],R:[10,30,100],v:()=>S.stats.gift},
  {k:'stash',n:'Комора',d:'Купуй клітинки у коморі.',T:[2,6,12],R:[20,60,150],v:()=>S.sn|0}
];
const TIERC=['#cfc6b0','#c98a4b','#aab3c0','#f3c13f'];
const GLY={
  merge:'<circle cx="19" cy="24" r="7"/><circle cx="29" cy="24" r="7"/>',
  spawn:'<path d="M24 11l3 8 8 3-8 3-3 8-3-8-8-3 8-3z"/>',
  serve:'<path d="M14 19h20l-2 17H16z"/><path d="M19 19v-3a5 5 0 0110 0v3" fill="none" stroke-width="2.5"/>',
  crown:'<path d="M12 33l-1-14 7 6 6-10 6 10 7-6-1 14z"/>',
  collect:'<rect x="12" y="12" width="10" height="10" rx="2"/><rect x="26" y="12" width="10" height="10" rx="2"/><rect x="12" y="26" width="10" height="10" rx="2"/><rect x="26" y="26" width="10" height="10" rx="2"/>',
  friends:'<path d="M24 36C14 29 11 24 11 19a6.500 6.500 0 0113-2 6.500 6.500 0 0113 2c0 5-3 10-13 17z"/>',
  vip:'<path d="M24 11l11 10-11 17L13 21z"/>',
  daily:'<rect x="12" y="15" width="24" height="21" rx="3"/><path d="M12 22h24" stroke-width="2.5"/><path d="M18 12v6M30 12v6" stroke-width="2.5"/>',
  streak:'<path d="M24 10c2 7 9 9 9 17a9 9 0 01-18 0c0-4 2-6 4-8 0 3 1 4 3 4 0-5-1-8 2-13z"/>',
  sell:'<circle cx="24" cy="24" r="12"/><path d="M24 17v14M20 20c0-3 8-3 8 0s-8 1-8 4 8 3 8 0" fill="none" stroke-width="2.5"/>',
  mastery:'<path d="M24 11l11 12h-7v13H20V23h-7z"/>',
  story:'<path d="M12 15c4-2 8-2 12 1 4-3 8-3 12-1v19c-4-2-8-2-12 1-4-3-8-3-12-1z"/>',
  design:'<path d="M24 11c-7 0-13 5-13 12 0 6 5 8 8 8 3 0 2 3 4 5 8 0 14-6 14-13 0-7-6-12-13-12z" fill="none" stroke-width="2.5"/><circle cx="19" cy="21" r="2.2"/><circle cx="26" cy="18" r="2.2"/><circle cx="32" cy="24" r="2.2"/>',
  rank:'<path d="M9 23L24 10l15 13z"/><rect x="14" y="23" width="20" height="15"/>',
  gift:'<rect x="11" y="21" width="26" height="17" rx="2"/><rect x="9" y="16" width="30" height="7" rx="2"/><path d="M24 16c-6-8-12-3-8 0zM24 16c6-8 12-3 8 0z"/>',
  stash:'<rect x="10" y="10" width="12" height="12" rx="2"/><rect x="26" y="10" width="12" height="12" rx="2"/><rect x="10" y="26" width="12" height="12" rx="2"/><path d="M32 27v10M27 32h10" fill="none" stroke-width="3"/>'
};
const achTier=a=>S.ach[a.k]||0;
const achUnseen=()=>ACH.some(a=>achTier(a)>(S.achSeen[a.k]||0));
function glyph(a,t){
  const f=TIERC[t],ink=t?'#fffaf0':'#8b8472';
  return `<svg viewBox="0 0 48 48" aria-hidden="true"><circle cx="24" cy="24" r="22.500" fill="${t?f:'#ece2cd'}" stroke="${t?'rgba(0,0,0,0.18)':'#d6cab0'}" stroke-width="1.500"/><g fill="${ink}" stroke="${ink}" stroke-linejoin="round" stroke-linecap="round">${GLY[a.k]}</g></svg>`;
}
/* Нагороди виплачуються автоматично й лише раз: ступінь досягнення тільки зростає. Виклик безпечний будь-коли. */
function checkAch(){
  let sum=0;const got=[];
  ACH.forEach(a=>{
    const v=a.v(),t=a.T.filter(x=>v>=x).length,was=achTier(a);
    if(t>was){for(let i=was;i<t;i++)sum+=a.R[i];S.ach[a.k]=t;got.push(a.n)}
  });
  if(!got.length)return;
  S.coins+=sum;
  say((got.length===1?'Досягнення «'+got[0]+'»':'Нові досягнення: '+got.length)+': +'+sum+' монет.');
  FX.play('coin');fxq.push({id:'coins',cols:GOLD,n:10});save();
}
function markAch(){
  if(!achUnseen())return;
  achFresh=new Set(ACH.filter(a=>achTier(a)>(S.achSeen[a.k]||0)).map(a=>a.k));
  ACH.forEach(a=>{S.achSeen[a.k]=achTier(a)});save();renderBar();
}
/* +1 бал дружби (за замовлення або подарунок); на порогах відкриває історію й дає монети. Повертає повідомлення або ''. */
function bumpCli(who){
  const k=S.cli[who]=(S.cli[who]||0)+1,li=P.THR.indexOf(k);
  if(li<0)return '';
  S.coins+=P.PRIZE[li];
  return who+': нова історія дружби (вкладка «Клієнти»). Подарунок: +'+P.PRIZE[li]+' монет.';
}
const giftCost=n=>14+6*(S.cli[n]||0);
function serve(oi){
  const vip=oi==='vip',o=vip?vipOrder():S.orders[oi];if(!o||!canServe(o))return;
  o.need.forEach(n=>{const i=S.grid.findIndex(x=>x&&x.c===n.c&&x.l===n.l);S.grid[i]=null});
  const r=vip?vipReward(o):reward(o);S.coins+=r;S.served++;let adEnd=false;if(S.ad){S.ad.n--;if(S.ad.n<=0){S.ad=null;adEnd=true}}if(vip)S.stats.vip++;if(!vip)S.orders[oi]=makeOrder();
  const who=!vip&&P.has(o.name)?o.name:null;let fr='';
  if(who)fr=bumpCli(who);
  if(sel!=null&&!S.grid[sel])sel=null;
  const nc=CHAP.filter(t=>t<=S.served).length,ns=unlockSeries(),newCh=nc>S.chap;
  S.chap=Math.max(S.chap,nc);
  if(ns)say(ns);else if(fr)say(fr);else if(newCh)say('Відкрилась нова глава історії.');
  else say(who?who+': «'+P.get(who).thanks[S.cli[who]%3]+'» +'+r+' монет.':'Замовлення виконано: +'+r+' монет.');
  if(adEnd&&!ns&&!fr&&!newCh)say('Реклама закінчилась. Останнє замовлення: +'+r+' монет.');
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
  const a=loginAmount();S.streak={n:loginNext(),last:today()};S.stats.streak=Math.max(S.stats.streak,S.streak.n);S.daily.bonus=1;S.coins+=a;
  FX.play('coin');fxq.push({id:'coins',cols:GOLD,n:10});say('Бонус за вхід: +'+a+' монет.');save();render();
}
function claimQuest(i){
  ensureDay();const q=S.daily.q[i];if(!q||q.c||q.p<q.n)return;
  q.c=1;S.stats.quest++;S.coins+=q.r;let extra=0;
  if(!S.daily.all&&S.daily.q.every(x=>x.c)){S.daily.all=1;extra=ALL_BONUS;S.coins+=extra}
  FX.play('serve');fxq.push({id:'coins',cols:GOLD,n:12});
  say('Нагорода: +'+(q.r+extra)+' монет'+(extra?' (разом із бонусом за всі три)':'')+'.');save();render();
}

/* ---------- дії на вітрині ---------- */
function spawnFrom(i){
  const g=S.grid[i],s=serOf(g.c),l=g.l,r0=Math.floor(i/N),c0=i%N;
  const empty=[];S.grid.forEach((x,j)=>{if(!x)empty.push({j,d:Math.abs(Math.floor(j/N)-r0)+Math.abs(j%N-c0)+Math.random()*.9})});
  if(!empty.length){say('Вітрина повна. Обʼєднай або продай щось.');FX.play('no');render();return}
  empty.sort((a,b)=>a.d-b.d);
  const n=(empty.length>1&&Math.random()<(l-1)*.12+S.mast.twin*.05)?2:1;
  let fresh2=null;
  for(let k=0;k<n;k++){
    const p=empty[k].j,c=SERC[s][Math.random()<SIDE?1:0],lv=Math.random()<(l-1)*.1+S.mast.lucky*.06?2:1;
    S.grid[p]={c,l:lv};pop.add(p);fxq.push({i:p,cols:[SC[s],'#ffffff'],n:5});if(mark(S.grid[p]))fresh2=S.grid[p];
  }
  S.stats.spawn+=n;progress('spawn',n);FX.play('spawn');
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
    S.stats.merge++;if(top&&!isGen(r))S.stats.crown++;progress('merge',1);if(r.l>=4)progress('big',1);
    if(mark(r))say('Нова знахідка: '+nm(r.c,r.l)+'.');
  }else{S.grid[from]=b;S.grid[to]=a;pop.add(to);pop.add(from);FX.play('drop')}
  save();
}
function sellAt(i){
  const x=S.grid[i];if(!x)return;
  if(isGen(x)){say('Скриню не можна продати: з неї виходять предмети.');FX.play('no');return}
  const v=sellVal(x.l);S.coins+=v;S.stats.sell++;S.grid[i]=null;sel=null;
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
function renderHeader(){$('served').textContent=S.ad?`Обслужено: ${S.served} · реклама ще ${S.ad.n}`:`Обслужено клієнтів: ${S.served}`;$('coins').textContent=S.coins}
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
  $('board').dataset.th=S.cos.th;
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
  $('st').textContent=t;$('free').textContent=`Вільно: ${free}`;$('tn').textContent=S.tools.wand+S.tools.cut||'';$('stash').textContent=S.sn?`Комора ${S.stash.filter(Boolean).length}/${S.sn}`:'Комора';
}
/* ---------- інструменти: чарівна паличка (копія предмета) і ножиці (розрізати на два предмети рівнем нижче) ---------- */
function nearFree(i){const r0=Math.floor(i/N),c0=i%N;let best=-1,bd=1e9;
  S.grid.forEach((x,j)=>{if(!x){const d=Math.abs(Math.floor(j/N)-r0)+Math.abs(j%N-c0)+Math.random()*.9;if(d<bd){bd=d;best=j}}});return best}
function toolWhy(k){
  const a=sel!=null?S.grid[sel]:null;
  if(!a)return 'Спершу обери предмет на полі.';
  if(isGen(a))return 'До скринь інструмент не застосовується.';
  if(k==='cut'&&a.l<2)return 'Предмет першого рівня розрізати не можна.';
  if(!S.grid.includes(null))return 'На полі немає вільного місця.';
  if(!(S.tools[k]>0))return 'У запасі немає: купи.';
  return '';
}
function useTool(k){
  if(!TOOLC[k]||toolWhy(k))return false;
  const a=S.grid[sel],j=nearFree(sel),nmn=nm(a.c,a.l);let msgT2='';
  if(k==='wand'){S.grid[j]={c:a.c,l:a.l};msgT2='Паличка подвоїла: '+nmn+'.'}
  else{S.grid[sel]={c:a.c,l:a.l-1};S.grid[j]={c:a.c,l:a.l-1};pop.add(sel);msgT2='Ножиці розрізали: '+nmn+' → два предмети рівня '+(a.l-1)+'.'}
  const kept=Math.random()<S.mast.sharp*.06;if(!kept)S.tools[k]--;say(msgT2+(kept?' Гострі ножиці: інструмент уцілів.':''));pop.add(j);fxq.push({i:j,cols:[SC[serOf(a.c)],'#ffffff'],n:10});FX.play('spawn');save();return true;
}
/* Сундук-сюрприз: випадковий предмет високого рівня з уже відкритих серій, одразу на вільну клітинку поля. */
function boxWhy(i){
  const b=BOXES[i];if(!b)return 'Невідомий сундук.';
  if(!S.grid.includes(null))return 'На полі немає вільного місця.';
  if(S.coins<b.c)return 'Бракує монет.';
  return '';
}
function rollBox(b){
  const s=rnd(S.ser),side=Math.random()<SIDE?1:0,tot=b.L.reduce((a,x)=>a+x[1],0);
  let r=Math.random()*tot,l=b.L[b.L.length-1][0],c=SERC[s][side];
  for(const x of b.L){if(r<x[1]){l=x[0];break}r-=x[1]}
  if(LEN(c)<l){const o=SERC[s][1-side];if(LEN(o)>LEN(c))c=o} /* беремо ланцюжок серії, де такий рівень існує */
  return {c,l:Math.min(l,LEN(c))};
}
function openBox(i){
  if(boxWhy(i))return false;
  const b=BOXES[i],x=rollBox(b),free=[];S.grid.forEach((y,j)=>{if(!y)free.push(j)});
  const j=free[rnd(free.length)];S.coins-=b.c;S.grid[j]=x;pop.add(j);
  const fresh2=mark(x);S.stats.box=(S.stats.box||0)+1;
  fxq.push({i:j,cols:[SC[serOf(x.c)],'#ffffff'],n:14,big:true});FX.play('coin');
  say('Сюрприз: '+nm(x.c,x.l)+', рівень '+x.l+'!'+(fresh2?' Нова знахідка для колекції.':''));
  save();return true;
}
function exhibit(c){
  const fee=MUF(S.mus.length);
  if(!MUCH.includes(c)||S.mus.includes(c)||serOf(c)>=S.ser||S.coins<fee)return false;
  const L=LEN(c),bi=S.grid.findIndex(x=>x&&x.c===c&&x.l===L),si=S.stash.findIndex(x=>x&&x.c===c&&x.l===L);
  if(bi<0&&si<0)return false;
  if(bi>=0){S.grid[bi]=null;if(sel===bi)sel=null}else S.stash[si]=null;
  S.coins-=fee;S.mus.push(c);FX.play('coin');fxq.push({id:'coins',cols:GOLD,n:12});
  say('Експонат у музеї: '+nm(c,L)+'. Нагороди +'+MUPCT+'%.');save();render();return true;
}
function renderSell(){
  const a=sel!=null?S.grid[sel]:null;
  $('sellTxt').textContent=a&&!isGen(a)?`Продати +${sellVal(a.l)}`:'Продати';
}
function renderBar(){$('dot').hidden=!(S.chap>S.chapSeen||cliUnseen());$('dlyDot').hidden=!dailyReady();$('dotC').hidden=!achUnseen()}
function render(){checkAch();renderHeader();renderOrders();renderBoard();renderStatus();renderSell();renderBar();if(tab)renderSheet();
  while(fxq.length){const f=fxq.shift(),el=f.id?$(f.id):board.children[f.i];if(el)FX.burst(el.getBoundingClientRect(),f.cols,f.n,f.big)}}
function say(t){msg=t;clearTimeout(msgT);msgT=setTimeout(()=>{msg='';renderStatus()},3200);renderStatus()}

/* ---------- панелі ---------- */
function openSheet(t){tab=t;confirmReset=false;stashNote='';if(t==='coll'&&achUnseen())collMode='ach';document.body.classList.add('sheet-open');renderSheet();$('sheet').scrollTop=0;
  if(t==='story'){if(S.chap>S.chapSeen)storyTab='ch';else if(cliUnseen())storyTab='cl';markCli();S.chapSeen=S.chap;save();renderBar();renderSheet()}}
function markCli(){if(storyTab!=='cl')return;P.names.forEach(n=>{const l=lvl(S.cli[n]||0);if(l)S.cliSeen[n]=l})}
function closeSheet(){tab=null;stashNote='';achFresh=new Set();confirmReset=false;pendImp=null;setNote='';document.body.classList.remove('sheet-open')}
function renderSheet(){
  let title,body;
  if(tab==='story'){
    title='Історія';
    const seg=`<div class="seg" role="tablist">${[['ch','Глави'],['cl','Клієнти']].map(([k,t])=>`<button type="button" role="tab" aria-selected="${storyTab===k}" class="${cls(storyTab===k&&'on')}" data-sg="${k}">${t}${k==='cl'&&cliUnseen()?'<i class="dot2"></i>':''}</button>`).join('')}</div>`;
    if(storyTab==='cl'){
      body=seg+P.names.map(n=>{
        const w=P.get(n),c=S.cli[n]||0,L=lvl(c),open=cliOpen===n;
        return `<div class="${cls('cl',open&&'open')}"><button type="button" class="clh" data-cl="${n}" aria-expanded="${open}"><span class="av big">${P.face(n)}</span><span class="clt"><b>${n}</b><small>${w.trait}</small></span><span class="hearts" aria-label="Дружба: ${L} з 3">${[0,1,2].map(i=>`<i class="${i<L?'on':''}"></i>`).join('')}</span></button>`
          +(open?`<div class="clb"><p class="clc">Балів дружби: ${c} (їх дають замовлення й подарунки). ${L<3?`Наступна історія на ${P.THR[L]} балах (ще ${P.THR[L]-c}).`:'Усі історії відкрито.'}</p>${L<3?`<button type="button" class="buy gift" data-gf="${n}"${S.coins<giftCost(n)?' disabled':''}>Подарувати: ${P.gift(n)} · ${giftCost(n)} <i class="coin"></i></button>`:''}${w.story.slice(0,L).map((t,i)=>`<article class="ch"><h3>Історія ${i+1}</h3><p>${t}</p></article>`).join('')}</div>`:'')+`</div>`;
      }).join('');
    }else body=seg+STORY.map(([t,d],i)=>i<S.chap?`<article class="ch"><h3>Глава ${i+1}. ${t}</h3><p>${d}</p></article>`
      :i===S.chap?`<p class="lock">Глава ${i+1} відкриється після ${CHAP[i]} клієнтів. Ще ${CHAP[i]-S.served}.</p>`:'').join('');
  }else if(tab==='coll'){
    const total=CH.reduce((a,c)=>a+c.items.length,0),found=(c,l)=>S.seen[key({c,l})];
    const cseg=`<div class="seg s3" role="tablist">${[['it','Предмети'],['ach','Досягнення'],['mu','Музей']].map(([k,t])=>`<button type="button" role="tab" aria-selected="${collMode===k}" class="${cls(collMode===k&&'on')}" data-cm="${k}">${t}${k==='ach'&&collMode!=='ach'&&achUnseen()?'<i class="dot2"></i>':''}</button>`).join('')}</div>`;
    if(collMode==='ach'){
      markAch();
      const earned=ACH.reduce((a,x)=>a+achTier(x),0),all=ACH.reduce((a,x)=>a+x.T.length,0);
      title=`Досягнення · ${earned} з ${all}`;
      body=cseg+ACH.map(a=>{
        const t=achTier(a),v=a.v(),max=t>=a.T.length,nx=a.T[t],pr=max?100:Math.min(100,Math.floor(100*v/nx));
        return `<div class="${cls('ac',achFresh.has(a.k)&&'fresh',max&&'max')}"><div class="ag">${glyph(a,t)}</div><div class="act"><b>${a.n}</b><small>${a.d}</small>`
          +`<div class="apr" role="progressbar" aria-valuemin="0" aria-valuemax="${max?v:nx}" aria-valuenow="${max?v:Math.min(v,nx)}"><i style="width:${pr}%"></i></div>`
          +`<div class="aft"><span>${max?'Усе зібрано':Math.min(v,nx)+' з '+nx}</span><span class="stars" aria-label="Ступінь ${t} з ${a.T.length}">${a.T.map((_,i)=>`<i class="${i<t?'on':''}"></i>`).join('')}</span><span>${max?'':'+'+a.R[t]}</span></div></div></div>`;
      }).join('');
    }else if(collMode==='mu'){
      const fee=MUF(S.mus.length),full=S.mus.length>=MUCH.length;
      title=`Музей · ${S.mus.length} з ${MUCH.length}`;
      const tiles=MUCH.map(c=>{const on=S.mus.includes(c),lk=serOf(c)>=S.ser;
        return `<button type="button" class="${cls('mt',on&&'on',lk&&'lk',c===muSel&&'sel')}" data-mu="${c}" aria-label="${lk?'Серія ще закрита':CH[c].name+(on?', виставлено':'')}" aria-pressed="${c===muSel}"><div class="ico">${lk?'?':itemHTML(c,LEN(c))}</div><span>${lk?'Закрито':CH[c].name}</span></button>`}).join('');
      let info;
      if(muSel==null)info=`<p class="note">Виставляй у музей предмети найвищого рівня: кожен експонат дає +${MUPCT}% до нагород назавжди. ${full?'Усі експонати зібрано.':`Наступний експонат коштує ${fee} монет, а сам предмет забирається з поля чи комори.`}</p>`;
      else if(S.mus.includes(muSel))info=`<p class="note"><b>${CH[muSel].name}</b>: експонат уже у вітрині, +${MUPCT}% до нагород.</p>`;
      else if(serOf(muSel)>=S.ser)info=`<p class="note">Ця серія ще закрита.</p>`;
      else{const c=muSel,hasB=S.grid.some(x=>x&&x.c===c&&x.l===LEN(c)),hasS=S.stash.some(x=>x&&x.c===c&&x.l===LEN(c)),has=hasB||hasS;
        info=`<div class="mui"><b>${CH[c].name}</b><p class="note">Потрібен предмет: ${nm(c,LEN(c))} (рівень ${LEN(c)}). ${has?'Він у тебе є'+(hasB?' на полі':' в коморі')+'.':'Зараз такого немає на полі чи в коморі.'}</p><button type="button" class="buy" data-mx="${c}"${!has||S.coins<fee?' disabled':''}>Виставити · ${fee} <i class="coin"></i></button></div>`}
      body=cseg+`<div class="mgrid">${tiles}</div>`+info;
    }else{
    title=`Колекція · ${Object.keys(S.seen).length} з ${total}`;
    const tabs=SER.map((n,i)=>`<button type="button" class="${cls('stab',i===collS&&'on',i>=S.ser&&'lk')}" data-ser="${i}"><div class="ico">${itemHTML(SERC[i][0],4)}</div><span>${n}</span></button>`).join('');
    const chain=c=>{
      const it=CH[c].items,got=it.filter((_,li)=>found(c,li+1)).length;
      const cells=it.map((name,li)=>found(c,li+1)?`<button type="button" class="ct" data-n="${c}-${li+1}" aria-label="${name}"><div>${itemHTML(c,li+1)}</div></button>`:'<div class="ct unseen" aria-label="Ще не знайдено">?</div>').join('');
      return `<div class="chbar"><span>${CH[c].name}</span><b>${got}/${it.length}</b></div><div class="col">${cells}</div>`;
    };
    body=cseg+`<div class="stabs">${tabs}</div><p id="colInfo">Торкнись предмета, щоб побачити назву.</p>${[...SERC[collS],GEN[collS]].map(chain).join('')}`;
    }
  }else if(tab==='stash'){
    title='Комора';
    const used=S.stash.filter(Boolean).length,a=sel!=null?S.grid[sel]:null;
    const info=a?`Вибрано: ${nm(a.c,a.l)}. Торкнись порожньої клітинки, щоб сховати його.`:'Обери предмет на полі, потім торкнись порожньої клітинки тут. Торкнись предмета в коморі, щоб повернути його на поле.';
    const cells=Array.from({length:SMAX},(_,i)=>{
      if(i<S.sn){const x=S.stash[i];
        return x?`<button type="button" class="sc has" data-sc="${i}" aria-label="${nm(x.c,x.l)}, рівень ${x.l}. Повернути на поле">${itemHTML(x.c,x.l,'')}</button>`
          :`<button type="button" class="${cls('sc',a&&'ready')}" data-sc="${i}" aria-label="Порожня клітинка комори"></button>`}
      if(i===S.sn)return `<button type="button" class="sc lock next" data-sb="1"${S.coins>=STASHC[i]?'':' disabled'} aria-label="Купити клітинку за ${STASHC[i]} монет"><span>${STASHC[i]}</span><i class="coin"></i></button>`;
      return `<div class="sc lock far" aria-hidden="true"></div>`;
    }).join('');
    body=`<p class="note">${S.sn?`Зайнято ${used} з ${S.sn}. Клітинок можна купити до ${SMAX}.`:'Клітинок поки немає: купи першу.'} Предмети в коморі не беруть участі в замовленнях.</p>`
      +`<div class="sgrid">${cells}</div><p class="sinfo" role="status">${stashNote||info}</p>`;
  }else if(tab==='tools'){
    title='Інструменти';
    const a=sel!=null?S.grid[sel]:null;
    const TL=[['wand','Чарівна паличка','Подвоює вибраний предмет: поруч зʼявляється така сама копія.',TOOLSVG.wand],['cut','Ножиці','Розрізають вибраний предмет на два предмети рівнем нижче.',TOOLSVG.cut]];
    body=`<p class="note">${a?`Вибрано: ${nm(a.c,a.l)}, рівень ${a.l}.`:'Обери предмет на полі, потім відкрий інструменти.'} Інструменти дорогі, а перетворений предмет лишається на полі.</p>`
      +TL.map(([k,n,d,ic])=>{const why=toolWhy(k);
        return `<div class="hrow trow"><span class="tic">${ic}</span><div class="hi"><b>${n}</b><small>В запасі: ${S.tools[k]}</small></div><p class="twhy">${d}${why?' '+why:''}</p>`
          +`<button type="button" class="buy" data-tu="${k}"${why?' disabled':''}>Використати</button>`
          +`<button type="button" class="buy" data-tb="${k}"${S.coins<TOOLC[k]?' disabled':''}>Купити · ${TOOLC[k]} <i class="coin"></i></button></div>`}).join('')
      +`<h3 class="bxh">Сундуки-сюрпризи</h3><p class="note">Випадковий предмет високого рівня з відкритих серій. Складніший сундук дає вищі рівні, але ціна завжди більша за вартість предмета.</p>`
      +BOXES.map((b,i)=>{const why=boxWhy(i),lv=b.L.map(x=>x[0]);return `<div class="hrow trow"><span class="tic">${BOXSVG}</span><div class="hi"><b>${b.n}</b><small>Рівні ${lv[0]}–${lv[lv.length-1]}</small></div><p class="twhy">${b.L.map(x=>'рівень '+x[0]+': '+x[1]+'%').join(', ')}.${why&&why!=='Бракує монет.'?' '+why:''}</p><button type="button" class="buy" data-bx="${i}"${why?' disabled':''}>Відкрити · ${b.c} <i class="coin"></i></button></div>`}).join('');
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
      +`</div><div class="ms"><h3>Нова гра</h3><p>Почати все спочатку: монети, предмети, досягнення й відкриті серії зникнуть. Спершу збережи копію, якщо хочеш мати можливість повернутись.</p>`
      +`<button type="button" class="${cls('rst',confirmReset&&'sure')}" id="rst">${confirmReset?'Точно? Увесь прогрес зникне':'Почати гру заново'}</button></div><p class="ver">Версія гри: ${window.BUILD||'локальна'}</p>`;
  }else{
    title='Майстерність';
    const mseg=`<div class="seg s4" role="tablist">${[['sk','Навички'],['home','Ательє'],['ad','Реклама'],['look','Вигляд']].map(([k,t])=>`<button type="button" role="tab" aria-selected="${mastMode===k}" class="${cls(mastMode===k&&'on')}" data-mm="${k}">${t}</button>`).join('')}</div>`;
    if(mastMode==='look'){
      const sw=i=>`<span class="sw" data-th="${i}" aria-hidden="true">${'<i></i>'.repeat(6)}</span>`;
      const card=(attr,i,name,cost,own,on,pv)=>`<div class="${cls('lk',on&&'on')}">${pv}<b>${name}</b><button type="button" class="buy" ${attr}="${i}"${on||(!own&&S.coins<cost)?' disabled':''}>${on?'Обрано':own?'Обрати':`Купити · ${cost} <i class="coin"></i>`}</button></div>`;
      body=mseg+H.room(S.home,S.rank,S.cos.pet)
        +`<h3 class="bxh">Тема поля</h3><div class="lkg">${THEMES.map((t,i)=>card('data-tk',i,t.n,t.c,S.cos.own.includes(i),S.cos.th===i,sw(i))).join('')}</div>`
        +`<h3 class="bxh">Улюбленець у ательє</h3><div class="lkg">${card('data-pk',-1,'Без улюбленця',0,true,S.cos.pet<0,'<span class="sw nopet" aria-hidden="true">—</span>')}${PETS.map((t,i)=>card('data-pk',i,t.n,t.c,S.cos.pown.includes(i),S.cos.pet===i,`<span class="sw pv" aria-hidden="true">${H.room({},0,i).replace('id="room"','').replace('class="room"','class="pvs"').replace('viewBox="0 0 320 200"',['viewBox="224 52 90 60"','viewBox="20 70 70 128"','viewBox="22 140 70 60"'][i])}</span>`)).join('')}</div>`
        +`<p class="note">Лише краса: бонусів до нагород це не дає.</p>`;
    }else if(mastMode==='ad'){
      const act=S.ad&&ADS[S.ad.t];
      body=mseg+`<p class="note">Реклама приводить щедрих клієнтів: наступні замовлення оплачуються більше, а ціни на картках одразу зростають. Одночасно діє одна кампанія.</p>`
        +(act?`<div class="hrow rankc adnow"><div class="hi"><b>Діє: ${act.name}</b><small>+${act.pct}% до нагород</small></div><p class="rkneed">Ще клієнтів: ${S.ad.n} з ${act.cl}.</p></div>`:'')
        +ADS.map((a,i)=>`<div class="hrow"><div class="hi"><b>${a.name}</b><small>${a.cl} клієнтів · +${a.pct}%</small></div><button type="button" class="buy" data-ad="${i}"${S.ad||S.coins<a.cost?' disabled':''}>Запустити · ${a.cost} <i class="coin"></i></button></div>`).join('');
    }else if(mastMode==='home'){
      const rk=Math.min(3,S.rank|0),nr=H.RANK[rk+1];
      const rkCard=nr?`<div class="hrow rankc"><div class="hi"><b>${H.RANK[rk].n}</b><small>ступінь · далі «${nr.n}»: +${nr.bonus}%</small></div><p class="rkneed">${S.served>=nr.served?'Клієнтів достатньо.':`Потрібно ${nr.served} клієнтів (ще ${nr.served-S.served}).`}</p><button type="button" class="buy" data-rk="1"${S.served<nr.served||S.coins<nr.cost?' disabled':''}>Підвищити до «${nr.n}» · ${nr.cost} <i class="coin"></i></button></div>`
        :`<div class="hrow rankc"><div class="hi"><b>${H.RANK[rk].n}</b><small>найвищий ступінь</small></div></div>`;
      body=mseg+H.room(S.home,S.rank,S.cos.pet)+rkCard+`<p class="hbonus">Бонус до нагороди за клієнтів: <b>+${homeBonus()+rankBonus()+payBonus()+museumBonus()}%</b><br><span>Декор: +${homeBonus()}% із ${H.HOME.length*3*H.BONUS_STEP}%. Ступінь: +${rankBonus()}%.${payBonus()?` Навичка: +${payBonus()}%.`:''}${museumBonus()?` Музей: +${museumBonus()}%.`:''}</span></p>`
        +H.HOME.map(x=>{
          const t=S.home[x.k]||0,max=t>=3,cost=x.cost[t];
          return `<div class="hrow"><div class="hi"><b>${x.n}</b><small>${x.names[t]}</small></div><div class="rank">${[0,1,2].map(i=>`<b class="${i<t?'on':''}"></b>`).join('')}</div><button type="button" class="buy" data-h="${x.k}"${max||S.coins<cost?' disabled':''}>${max?'Готово':`${x.names[t+1]} · ${cost} <i class="coin"></i>`}</button></div>`;
        }).join('');
    }else body=mseg+MAST.map(m=>{
      const r=S.mast[m.k],cost=m.base*2**r,max=r>=MAXR;
      return `<div class="ms"><h3>${m.n}</h3><p>${m.d}</p><div class="rank">${Array.from({length:MAXR},(_,i)=>`<b class="${i<r?'on':''}"></b>`).join('')}<span>&nbsp;Бонус: ${r*m.step}%</span></div><button type="button" class="buy" data-m="${m.k}"${max||S.coins<cost?' disabled':''}>${max?'Максимум':`Покращити · ${cost} <i class="coin"></i>`}</button></div>`;
    }).join('')+`<div class="ms"><h3>Четвертий слот замовлень</h3><p>Ще одна клієнтка чекає одночасно: більше замовлень під рукою.</p><button type="button" class="buy" data-sl="1"${S.slot||S.coins<SLOTC?' disabled':''}>${S.slot?'Куплено':`Відкрити · ${SLOTC} <i class="coin"></i>`}</button></div>`;
  }
  $('sheet').innerHTML=`<div class="sh"><h2>${title}</h2><button type="button" class="x" id="closeX">Закрити</button></div>${body}`;
}

/* Лагодить збереження, яке пройшло перевірку форми, але має дивні значення (інакше гра могла б назавжди зависнути на ньому). */
function repair(s){
  const it=x=>x&&Number.isInteger(x.c)&&x.c>=0&&x.c<CH.length&&Number.isInteger(x.l)&&x.l>=1&&x.l<=LEN(x.c);
  const num=(v,d)=>Number.isFinite(v)&&v>=0?Math.floor(v):d;
  s.grid=s.grid.map(x=>it(x)?{c:x.c,l:x.l}:null);
  s.coins=num(s.coins,0);s.served=num(s.served,0);s.chapSeen=num(s.chapSeen,0);
  s.sn=Math.min(SMAX,num(s.sn,0));
  const sa=Array.isArray(s.stash)?s.stash:[];
  s.stash=Array.from({length:SMAX},(_,i)=>i<s.sn&&it(sa[i])?{c:sa[i].c,l:sa[i].l}:null);
  if(s.grid.length>SIZE){ /* міграція v24–v25: додаткові ряди скасовано, предмети переїжджають, монети повертаються */
    const extra=s.grid.slice(SIZE).filter(Boolean);s.coins+=ROWREF[(s.grid.length-SIZE)/N];s.grid=s.grid.slice(0,SIZE);
    extra.forEach(x=>{
      let f=s.grid.indexOf(null);if(f>=0){s.grid[f]=x;return}
      f=s.stash.findIndex((y,i)=>i<s.sn&&!y);
      if(f<0&&s.sn<SMAX){s.sn++;f=s.sn-1}
      if(f>=0)s.stash[f]=x;else s.coins+=sellVal(x.l);
    });
  }
  s.ser=Math.min(SER.length,Math.max(3,Number.isInteger(s.ser)?s.ser:3));
  const om=s.mast&&typeof s.mast==='object'?s.mast:{};s.mast={};MAST.forEach(m=>{s.mast[m.k]=Math.min(MAXR,num(om[m.k],0))});s.slot=num(s.slot,0)>0?1:0;
  s.orders=s.orders.filter(o=>o&&typeof o.name==='string'&&o.name.length>0&&Array.isArray(o.need)&&o.need.length>0&&o.need.every(n=>it(n)&&!CH[n.c].gen&&serOf(n.c)<s.ser))
    .slice(0,3+s.slot).map(o=>({name:o.name.slice(0,24),need:o.need.map(n=>({c:n.c,l:n.l}))}));
  const co=s.cos&&typeof s.cos==='object'?s.cos:{},ou=a=>[...new Set(Array.isArray(a)?a:[])];
  const own=ou(co.own).filter(i=>Number.isInteger(i)&&i>0&&i<THEMES.length),pown=ou(co.pown).filter(i=>Number.isInteger(i)&&i>=0&&i<PETS.length);
  own.unshift(0);s.cos={own,th:own.includes(co.th)?co.th:0,pown,pet:pown.includes(co.pet)?co.pet:-1};
  const ad=s.ad;s.ad=ad&&typeof ad==='object'&&Number.isInteger(ad.t)&&ADS[ad.t]&&Number.isInteger(ad.n)&&ad.n>0&&ad.n<=ADS[ad.t].cl?{t:ad.t,n:ad.n}:null;
  s.mus=[...new Set(Array.isArray(s.mus)?s.mus.filter(c=>MUCH.includes(c)):[])];
  const sn={};if(s.seen&&typeof s.seen==='object')Object.keys(s.seen).forEach(k=>{const m=/^(\d+)-(\d+)$/.exec(k);if(m&&it({c:+m[1],l:+m[2]}))sn[k]=1});
  s.seen=sn;
  const cl={},cs={};P.names.forEach(n=>{const a=s.cli&&s.cli[n],b=s.cliSeen&&s.cliSeen[n];if(Number.isInteger(a)&&a>0)cl[n]=Math.min(a,99999);if(Number.isInteger(b)&&b>0)cs[n]=Math.min(b,3)});
  s.cli=cl;s.cliSeen=cs;
  const dd=s.daily,okq=q=>q&&QT[q.t]&&Number.isInteger(q.n)&&q.n>0&&q.n<=999&&Number.isInteger(q.p)&&q.p>=0&&Number.isInteger(q.r)&&q.r>=0&&q.r<=9999;
  s.daily=dd&&typeof dd.d==='string'&&/^\d{4}-\d\d-\d\d$/.test(dd.d)&&Array.isArray(dd.q)&&dd.q.length===3&&dd.q.every(okq)&&new Set(dd.q.map(q=>q.t)).size===3
    ?{d:dd.d,bonus:dd.bonus?1:0,all:dd.all?1:0,q:dd.q.map(q=>({t:q.t,n:q.n,p:Math.min(q.p,q.n),r:q.r,c:q.c?1:0}))}:null;
  const stt=s.stats&&typeof s.stats==='object'?s.stats:{};
  s.stats={};['merge','spawn','sell','crown','vip','quest','streak','gift','box'].forEach(k=>{s.stats[k]=Math.min(num(stt[k],0),999999999)});
  const oa=s.ach&&typeof s.ach==='object'?s.ach:{},os=s.achSeen&&typeof s.achSeen==='object'?s.achSeen:{};
  s.ach={};s.achSeen={};
  ACH.forEach(a=>{const t=Number.isInteger(oa[a.k])?Math.min(a.T.length,Math.max(0,oa[a.k])):0,w=Number.isInteger(os[a.k])?Math.min(t,Math.max(0,os[a.k])):0;s.ach[a.k]=t;s.achSeen[a.k]=w});
  const hm=s.home&&typeof s.home==='object'?s.home:{};
  s.home={};H.HOME.forEach(x=>{s.home[x.k]=Math.min(3,num(hm[x.k],0))});
  s.rank=Math.min(3,num(s.rank,0));
  const tl=s.tools&&typeof s.tools==='object'?s.tools:{};s.tools={wand:Math.min(99,num(tl.wand,0)),cut:Math.min(99,num(tl.cut,0))};
  const sk=s.streak;s.streak=sk&&Number.isInteger(sk.n)&&sk.n>=0&&sk.n<=9999&&typeof sk.last==='string'&&/^(\d{4}-\d\d-\d\d)?$/.test(sk.last)?{n:sk.n,last:sk.last}:{n:0,last:''};
}

/* ---------- резервна копія ---------- */
function sane(s){
  if(!valid(s))return false;
  const it=x=>x&&Number.isInteger(x.c)&&x.c>=0&&x.c<CH.length&&Number.isInteger(x.l)&&x.l>=1&&x.l<=LEN(x.c);
  return s.grid.every(x=>x===null||it(x))&&s.orders.every(o=>o&&Array.isArray(o.need)&&o.need.length>0&&o.need.every(it))
    &&s.orders.length<=3+(s.slot===1?1:0)&&s.orders.every(o=>typeof o.name==='string'&&o.name.length>0&&o.name.length<=24)
    &&Number.isInteger(s.ser)&&s.ser>=3&&s.ser<=SER.length
    &&Number.isFinite(s.coins)&&s.coins>=0&&Number.isFinite(s.served)&&s.served>=0
    &&['lucky','twin'].every(k=>Number.isInteger(s.mast[k])&&s.mast[k]>=0&&s.mast[k]<=MAXR)
    &&['pay','sharp'].every(k=>s.mast[k]===undefined||(Number.isInteger(s.mast[k])&&s.mast[k]>=0&&s.mast[k]<=MAXR))&&(s.slot===undefined||s.slot===0||s.slot===1);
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
$('stash').addEventListener('click',()=>openSheet('stash'));
$('tools').addEventListener('click',()=>openSheet('tools'));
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
  const cm=e.target.closest('[data-cm]');
  if(cm){collMode=cm.dataset.cm==='ach'?'ach':cm.dataset.cm==='mu'?'mu':'it';if(collMode!=='ach')achFresh=new Set();renderSheet();return}
  const mu=e.target.closest('[data-mu]');
  if(mu){const c=+mu.dataset.mu;muSel=muSel===c?null:c;renderSheet();return}
  const mx=e.target.closest('[data-mx]');
  if(mx){exhibit(+mx.dataset.mx);return}
  const sr=e.target.closest('[data-ser]');
  if(sr){collS=+sr.dataset.ser;renderSheet();return}
  const gf=e.target.closest('[data-gf]');
  if(gf){const n=gf.dataset.gf;
    if(P.has(n)&&lvl(S.cli[n]||0)<3){const cost=giftCost(n);
      if(S.coins>=cost){S.coins-=cost;S.stats.gift++;const fr=bumpCli(n);markCli();say(fr||n+': «'+P.gift(n)+'! Дякую, мені дуже приємно.»');FX.play('coin');fxq.push({id:'coins',cols:GOLD,n:8});save();render()}}
    return}
  const bx=e.target.closest('[data-bx]');
  if(bx){if(openBox(+bx.dataset.bx)){closeSheet();render()}else{FX.play('no');renderSheet()}return}
  const tb=e.target.closest('[data-tb]');
  if(tb){const k=tb.dataset.tb;if(TOOLC[k]&&S.coins>=TOOLC[k]){S.coins-=TOOLC[k];S.tools[k]++;FX.play('coin');save();render()}return}
  const tu=e.target.closest('[data-tu]');
  if(tu){if(useTool(tu.dataset.tu)){closeSheet();render()}else{FX.play('no');renderSheet()}return}
  const sl=e.target.closest('[data-sl]');
  if(sl){if(!S.slot&&S.coins>=SLOTC){S.coins-=SLOTC;S.slot=1;S.orders.push(makeOrder());FX.play('coin');say('Відкрито четвертий слот замовлень.');save();render()}return}
  const sb=e.target.closest('[data-sb]');
  if(sb){const c=STASHC[S.sn];
    if(S.sn<SMAX&&S.coins>=c){S.coins-=c;S.sn++;stashNote='';FX.play('coin');fxq.push({id:'stash',cols:GOLD,n:10});say('Нова клітинка в коморі: '+S.sn+' з '+SMAX+'.');save();render()}
    return}
  const sc=e.target.closest('[data-sc]');
  if(sc){const i=+sc.dataset.sc;if(!(i>=0&&i<S.sn))return;const x=S.stash[i],a=sel!=null?S.grid[sel]:null;
    if(x){const f=S.grid.indexOf(null);
      if(f<0){stashNote='На полі немає вільного місця. Звільни клітинку, щоб повернути предмет.';renderSheet();return}
      S.grid[f]=x;S.stash[i]=null;pop.add(f);stashNote='';FX.play('tick');save();render()}
    else if(a){S.stash[i]=a;S.grid[sel]=null;sel=null;stashNote='';FX.play('tick');save();render()}
    else{stashNote='Спершу обери предмет на полі, потім торкнись порожньої клітинки.';renderSheet()}
    return}
  const rkb=e.target.closest('[data-rk]');
  if(rkb){const r0=Math.min(3,S.rank|0),nr=H.RANK[r0+1];
    if(nr&&S.served>=nr.served&&S.coins>=nr.cost){S.coins-=nr.cost;S.rank=r0+1;FX.play('coin');fxq.push({id:'room',cols:GOLD,n:18});say('Ательє піднялось: «'+nr.n+'». Нагороди +'+nr.bonus+'%.');save();render()}
    return}
  const mm=e.target.closest('[data-mm]');
  if(mm){mastMode={home:'home',ad:'ad',look:'look'}[mm.dataset.mm]||'sk';renderSheet();return}
  const tk=e.target.closest('[data-tk]');
  if(tk){const i=+tk.dataset.tk,t=THEMES[i];if(t){if(!S.cos.own.includes(i)){if(S.coins<t.c)return;S.coins-=t.c;S.cos.own.push(i);FX.play('coin')}else FX.play('tick');S.cos.th=i;save();render()}return}
  const pk=e.target.closest('[data-pk]');
  if(pk){const i=+pk.dataset.pk;if(i===-1){S.cos.pet=-1;FX.play('tick');save();render();return}const t=PETS[i];if(t){if(!S.cos.pown.includes(i)){if(S.coins<t.c)return;S.coins-=t.c;S.cos.pown.push(i);FX.play('coin');say('У ательє зʼявився улюбленець: '+t.n+'.')}else FX.play('tick');S.cos.pet=i;save();render()}return}
  const adb=e.target.closest('[data-ad]');
  if(adb){const a=ADS[+adb.dataset.ad];if(a&&!S.ad&&S.coins>=a.cost){S.coins-=a.cost;S.ad={t:+adb.dataset.ad,n:a.cl};FX.play('coin');fxq.push({id:'coins',cols:GOLD,n:10});say('Реклама запущена: «'+a.name+'», +'+a.pct+'% на '+a.cl+' клієнтів.');save();render()}return}
  const hb=e.target.closest('[data-h]');
  if(hb){const d=H.HOME.find(x=>x.k===hb.dataset.h);
    if(d){const t=S.home[d.k]||0,cost=d.cost[t];
      if(t<3&&S.coins>=cost){S.coins-=cost;S.home[d.k]=t+1;FX.play('coin');fxq.push({id:'room',cols:GOLD,n:14});say('Ательє: '+d.names[t+1]+'.');save();render()}}
    return}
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
  while(S.orders.length<ordN())S.orders.push(makeOrder());
  render();
}
const hot=window.claude&&window.claude.hot;
if(hot&&hot.snapshot)hot.snapshot(()=>S);
if(hot&&hot.ready)hot.ready(start);else start(hot&&hot.data);
})();
