/* Декор ательє: дані про предмети декору й малюнок кімнати (SVG-рядок з коду). Віддає KalynaHome: HOME, room(h). */
const KalynaHome=(()=>{
/* k — ключ у S.home; names[0] — стан до покупок; cost[i] — ціна переходу на рівень i+1 */
const HOME=[
  {k:'wall',n:'Стіни',names:['Прості стіни','Смужки','Бірюзові шпалери','Смарагд із золотом'],cost:[150,450,1200]},
  {k:'floor',n:'Підлога',names:['Дошки','Тепла підлога','Шахівниця','Шахівниця й килим'],cost:[150,450,1200]},
  {k:'light',n:'Світло',names:['Лампочка','Абажур','Люстра','Кришталева люстра'],cost:[100,300,800]},
  {k:'plant',n:'Рослини',names:['Порожній кут','Сукулент','Папороть','Монстера'],cost:[80,220,600]},
  {k:'art',n:'Картини',names:['Порожня стіна','Одна картина','Дві картини','Галерея'],cost:[100,300,800]},
  {k:'dummy',n:'Манекен',names:['Порожньо','Манекен','Манекен у сукні','Дві сукні на подіумі'],cost:[200,600,1500]}
];
/* Ступені ательє: bonus — % до нагороди, served — скільки клієнтів потрібно, cost — монети за підвищення */
const RANK=[{n:'Лавка',bonus:0},{n:'Салон',bonus:6,served:20,cost:600},{n:'Бутик',bonus:12,served:60,cost:2200},{n:'Дім моди',bonus:20,served:120,cost:6000}];
const BONUS_STEP=2; /* % до нагороди за клієнта за кожен куплений рівень */
const INK='#3b3544';
const r=(x,y,w,h,f,o)=>'<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" fill="'+f+'"'+(o||'')+'/>';
const rr=(x,y,w,h,rx,f,s)=>'<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" rx="'+rx+'" fill="'+f+'"'+(s?' stroke="'+s+'" stroke-width="1.4"':'')+'/>';
const c=(x,y,rad,f,o)=>'<circle cx="'+x+'" cy="'+y+'" r="'+rad+'" fill="'+f+'"'+(o||'')+'/>';
const e=(x,y,a,b,f,o)=>'<ellipse cx="'+x+'" cy="'+y+'" rx="'+a+'" ry="'+b+'" fill="'+f+'"'+(o||'')+'/>';
const p=(d,f,s,w)=>'<path d="'+d+'" fill="'+f+'"'+(s?' stroke="'+s+'" stroke-width="'+(w||1.4)+'" stroke-linejoin="round" stroke-linecap="round"':'')+'/>';
const l=(d,s,w)=>'<path d="'+d+'" fill="none" stroke="'+s+'" stroke-width="'+(w||2)+'" stroke-linecap="round" stroke-linejoin="round"/>';

function wall(t){
  let s='';
  if(t===0)s=r(0,0,320,130,'#efe6d2');
  else if(t===1){s=r(0,0,320,130,'#f8e3ea');for(let x=0;x<320;x+=24)s+=r(x,0,12,130,'#f1c9d7')}
  else if(t===2){s=r(0,0,320,130,'#cfe8e4');for(let y=10,i=0;y<130;y+=26,i++)for(let x=(i%2?12:0)+8;x<330;x+=24)s+=c(x,y,3,'#a5d1ca')}
  else{s=r(0,0,320,130,'#2f5d52')+r(0,86,320,44,'#27504a');
    for(let x=10;x<320;x+=78)s+=r(x,12,62,68,'none',' stroke="#e3c36a" stroke-width="1.6"')+r(x+5,17,52,58,'none',' stroke="#e3c36a" stroke-width="0.8" opacity="0.7"');
    s+=r(0,84,320,3,'#e3c36a')}
  return s;
}
function floor(t){
  let s='';
  if(t===0){s=r(0,130,320,70,'#dcc7a4');for(let y=146;y<200;y+=18)s+=r(0,y,320,1.5,'#c9b088');for(let x=30;x<320;x+=70)s+=r(x,130,1.5,16,'#c9b088')+r(x+35,146,1.5,18,'#c9b088')}
  else if(t===1){s=r(0,130,320,70,'#b9824f');for(let y=146;y<200;y+=18)s+=r(0,y,320,1.5,'#8f6238');for(let x=30;x<320;x+=70)s+=r(x,130,1.5,16,'#8f6238')+r(x+35,146,1.5,18,'#8f6238')}
  else{s=r(0,130,320,70,'#f2efe8');for(let j=0;j<5;j++)for(let i=0;i<16;i++)if((i+j)%2)s+=r(i*20,130+j*14,20,14,'#3b3544');}
  if(t===3)s+=rr(76,158,168,36,6,'#c4485f',INK)+rr(84,163,152,26,4,'none','#f3c13f')+rr(94,168,132,16,3,'#f3c13f')+rr(100,171,120,10,2,'#c4485f');
  return s+r(0,126,320,6,t===3?'#e3c36a':'#cdbd9c')+r(0,131,320,1.5,'#000','opacity="0.15"');
}
function light(t){
  if(t===0)return l('M160 0v26','#6b6475',1.4)+c(160,33,6,'#ffe9a8','')+c(160,33,13,'#ffe9a8',' opacity="0.25"');
  if(t===1)return l('M160 0v22','#6b6475',1.4)+p('M146 24h28l9 24h-46z','#f6c85f',INK)+e(160,52,22,5,'#ffe9a8',' opacity="0.35"');
  if(t===2)return l('M160 0v14','#6b6475',1.4)+l('M130 36c4 10 18 12 30 8 12 4 26 2 30-8','#c9a24a',3)+rr(154,12,12,8,2,'#c9a24a',INK)
    +[134,160,186].map(x=>rr(x-3,24,6,12,1.5,'#fff6dc',INK)+p('M'+x+' 18c-3 3-2 6 0 6s3-3 0-6z','#ffb84d')).join('')+e(160,34,40,16,'#ffe9a8',' opacity="0.2"');
  return l('M160 0v10','#6b6475',1.4)+e(160,40,44,22,'#ffe9a8',' opacity="0.18"')+p('M160 10l10 6-4 8h-12l-4-8z','#c9a24a',INK)
    +l('M126 34c8 12 24 14 34 8 10 6 26 4 34-8','#c9a24a',3)+l('M134 26c6 8 16 10 26 6 10 4 20 2 26-6','#c9a24a',2.4)
    +[132,144,156,164,176,188].map((x,i)=>p('M'+x+' '+(40+(i%2)*4)+'l3 6-3 9-3-9z','#cfeaff',INK,1)).join('')+[138,160,182].map(x=>c(x,26,3.2,'#fff6dc',' stroke="#c9a24a" stroke-width="1"')).join('');
}
function frame(x,y,w,h,k){
  const cols=[['#bfe3ff','#7fb0ff'],['#ffd9a8','#f28f8f'],['#d4f0c2','#6cc46a'],['#f6d1ff','#a898f5']][k%4];
  return rr(x,y,w,h,2,'#8a5430',INK)+r(x+4,y+4,w-8,h-8,cols[0])+p('M'+(x+4)+' '+(y+h-4)+'l'+((w-8)*0.35)+' -'+((h-8)*0.45)+'l'+((w-8)*0.25)+' '+((h-8)*0.2)+'l'+((w-8)*0.2)+' -'+((h-8)*0.3)+'l'+((w-8)*0.2)+' '+((h-8)*0.55)+'z',cols[1])+c(x+w-12,y+11,3,'#fff6dc');
}
function art(t){
  if(t===0)return '';
  if(t===1)return frame(60,34,44,56,0);
  if(t===2)return frame(36,36,44,58,0)+frame(92,50,42,42,1);
  return frame(48,22,72,60,3)+frame(10,40,30,42,1)+frame(128,40,30,42,2)+rr(72,84,24,5,2,'#e3c36a');
}
function plant(t){
  const pot=(x,y,w,h)=>p('M'+(x-w/2)+' '+y+'h'+w+'l-'+(w*0.12)+' '+h+'h-'+(w*0.76)+'z','#c4714a',INK)+r(x-w/2,y,w,4,'#d98a62');
  if(t===0)return '';
  if(t===1)return pot(290,168,22,18)+e(290,160,5,10,'#6cc46a',' stroke="#3d7a3c" stroke-width="1.2"')+e(283,162,4,8,'#7fd37f',' transform="rotate(-30 283 162)" stroke="#3d7a3c" stroke-width="1.2"')+e(297,162,4,8,'#7fd37f',' transform="rotate(30 297 162)" stroke="#3d7a3c" stroke-width="1.2"');
  if(t===2)return pot(290,162,28,26)+[-60,-35,-12,12,35,60].map(a=>e(290,138,5,24,'#6cc46a',' transform="rotate('+a+' 290 162)" stroke="#3d7a3c" stroke-width="1.2"')).join('');
  return pot(280,166,30,24)+l('M280 166V122','#3d7a3c',3)+[[264,132,-40],[298,128,40],[266,112,-30],[296,110,30],[280,98,0]].map(q=>e(q[0],q[1],11,16,'#4fb35a',' transform="rotate('+q[2]+' '+q[0]+' '+q[1]+')" stroke="#2d6a3a" stroke-width="1.3"')).join('')+p('M280 104V92','#4fb35a','#2d6a3a');
}
function dummy1(x,dress){
  const torso=p('M'+(x-13)+' 78c3-6 8-8 13-8s10 2 13 8l-3 36h-20z',dress?'#d9487a':'#e9d9c0',INK);
  const skirt=dress?p('M'+(x-11)+' 112l-8 42h38l-8-42z','#d9487a',INK)+l('M'+(x-6)+' 118l-3 30M'+(x+6)+' 118l3 30','#f19bb9',1.2)+r(x-10,110,20,3,'#f3c13f'):'';
  return e(x,172,17,4.5,'#000',' opacity="0.18"')+rr(x-10,168,20,5,2,'#8a5430')+r(x-1.5,dress?150:112,3,dress?20:57,'#8a5430')+skirt+torso+rr(x-3,62,6,9,2,'#e9d9c0',INK)+(dress?'':'')+c(x,58,0.1,'#000');
}
function dummy(t){
  if(t===0)return '';
  if(t===1)return dummy1(172,false);
  if(t===2)return dummy1(172,true);
  return rr(140,160,100,16,3,'#e3c36a',INK)+r(140,160,100,4,'#f6e2a0')+dummy1(168,true).replace(/#d9487a/g,'#7f6fe0').replace(/#f19bb9/g,'#b6aaf5')+dummy1(212,true);
}
function window_(){
  return rr(228,26,72,78,3,'#f6efe1',INK)+r(233,31,62,68,'#bfe3ff')+r(233,31,62,26,'#d8f0ff')+l('M264 31v68M233 65h62','#f6efe1',3)+c(250,46,6,'#fff6dc')+rr(224,102,80,6,2,'#d9c6a0',INK);
}
function sign(rk){
  const st=[['#8a5430','#f6e2a0'],['#b8923a','#fff6dc'],['#2b2a33','#e3c36a'],['#7f1d4a','#ffe9a8']][rk];
  return rr(226,7,76,16,3,st[0],INK)+'<text x="264" y="19" text-anchor="middle" font-size="10" font-weight="700" font-family="Georgia,serif" font-style="italic" fill="'+st[1]+'">'+RANK[rk].n+'</text>';
}
function pet(t){
  const sh=(x,y,w)=>e(x,y,w,3.4,'#000',' opacity="0.18"');
  if(t===0){ /* кішка на підвіконні: шотландська висловуха */
    return l('M274 99c11-1 15-12 9-21','#a49f94',4.2)+e(258,91,15,12,'#b9b4a8',' stroke="'+INK+'" stroke-width="1.3"')
      +l('M253 82v7M259 81v8M265 83v6','#8c877c',1.8)+c(249,76,10.5,'#b9b4a8',' stroke="'+INK+'" stroke-width="1.3"')
      +p('M241 72q1-7 8-6q-1 4-1 7z','#a49f94',INK,1.1)+p('M257 72q-1-7-8-6q1 4 1 7z','#a49f94',INK,1.1)
      +c(245,77,1.7,INK)+c(253,77,1.7,INK)+p('M247.5 81h3l-1.5 2z','#e48ba0')+l('M240 81h-6M240 83l-6 2M258 81h6M258 83l6 2','#6b6475',0.8)
      +e(247,101,4.4,2.4,'#cfcac0',' stroke="'+INK+'" stroke-width="1"')+e(256,101,4.4,2.4,'#cfcac0',' stroke="'+INK+'" stroke-width="1"');
  }
  if(t===1){ /* папуга на жердині */
    return rr(34,168,28,5,2,'#8a5430')+r(46.5,108,3,62,'#8a5430')+l('M28 108h40','#8a5430',3.2)+sh(48,172,16)
      +p('M44 112l-4 22 8-14z','#e0484f',INK,1)+p('M49 112l1 24 5-16z','#3d7ae0',INK,1)
      +e(48,98,9,15,'#3fb27a',' stroke="'+INK+'" stroke-width="1.3"')+e(48,102,5.5,9,'#f3d45f')
      +p('M41 96q-6 10 2 20q6-8 2-20z','#2e8f5f',INK,1)+c(48,80,8.5,'#3fb27a',' stroke="'+INK+'" stroke-width="1.3"')
      +p('M54 79q8 1 8 5q-3 4-8 2z','#f3c13f',INK,1)+c(51,78,2.2,'#fff')+c(51.4,78,1.1,INK);
  }
  if(t===2){ /* песик */
    return sh(52,189,19)+l('M66 176c7-3 10-10 7-16','#8f5e34',4.5)+e(52,177,15,11,'#b07a4a',' stroke="'+INK+'" stroke-width="1.3"')
      +rr(44,180,6,10,2.5,'#c28a5a',INK)+rr(56,180,6,10,2.5,'#c28a5a',INK)+e(52,172,8,5,'#ecd7b8')
      +c(40,161,10,'#b07a4a',' stroke="'+INK+'" stroke-width="1.3"')+p('M46 154q9 2 6 14q-6-2-6-14z','#8f5e34',INK,1.1)
      +e(34,165,5.5,4,'#ecd7b8',' stroke="'+INK+'" stroke-width="1"')+c(30.5,163.5,1.8,INK)+c(38,158.5,1.6,INK)+p('M36 168q3 5 6 0z','#e48ba0');
  }
  return '';
}
function room(h,rank,pt){
  h=h||{};rank=Math.max(0,Math.min(3,rank|0));
  const g=k=>Math.max(0,Math.min(3,h[k]|0));
  return '<svg class="room" id="room" viewBox="0 0 320 200" role="img" aria-label="Ательє">'
    +wall(g('wall'))+window_()+art(g('art'))+floor(g('floor'))+light(g('light'))+dummy(g('dummy'))+plant(g('plant'))+pet(pt===undefined?-1:pt|0)+sign(rank)
    +'</svg>';
}
return {HOME,RANK,BONUS_STEP,room};
})();
