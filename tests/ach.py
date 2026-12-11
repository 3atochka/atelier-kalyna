import sys,json
from playwright.sync_api import sync_playwright
f=sys.argv[1];res=[]
def ok(n,c):res.append(bool(c));print(('PASS ' if c else 'FAIL ')+n)
K=['merge','spawn','serve','crown','collect','friends','vip','daily','streak','sell','mastery','story','design','rank','gift','stash']
R={'merge':[10,30,100],'spawn':[10,30,100],'serve':[15,40,120],'crown':[15,50,150],'collect':[15,40,100],'friends':[15,40,120],'vip':[20,50,120],'daily':[10,30,100],'streak':[15,40,100],'sell':[5,20,60],'mastery':[10,30,100],'story':[15,40,100],'design':[10,30,100],'rank':[25,60,150],'gift':[10,30,100],'stash':[20,60,150]}
MAXED={k:3 for k in K}
def base(**kw):
    s={'v':3,'grid':[None]*42,'ser':5,'coins':0,'served':0,'orders':[{'name':'Дарина','need':[{'c':0,'l':2}]},{'name':'Оксана','need':[{'c':2,'l':2}]},{'name':'Єва','need':[{'c':4,'l':2}]}],'mast':{'lucky':0,'twin':0},'seen':{},'chap':1,'chapSeen':1,'ach':dict(MAXED),'achSeen':dict(MAXED)}
    s.update(kw);return s
def mk(b,state,w=393,h=727):
    ctx=b.new_context(viewport={'width':w,'height':h},timezone_id='Europe/Kyiv',device_scale_factor=2)
    ctx.add_init_script("if(!localStorage.getItem('s')){localStorage.setItem('s','1');localStorage.setItem('atelier-kalyna-v3',%s)}"%json.dumps(json.dumps(state)))
    pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.route('**/fonts.g*/**',lambda r:r.abort());pg.goto('file://'+f);pg.wait_for_timeout(350);return pg,errs
def st(pg):return json.loads(pg.evaluate("(()=>{window.dispatchEvent(new Event('pagehide'));return localStorage.getItem('atelier-kalyna-v3')})()"))
def stats(**kw):
    d={'merge':0,'spawn':0,'sell':0,'crown':0,'vip':0,'quest':0,'streak':0,'gift':0};d.update(kw);return d
def cells(pg):return pg.locator('#board .cell')
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=__import__('os').environ.get('CHROME','/usr/bin/google-chrome'),args=['--no-sandbox'])
    # 1. вкладка: 12 карток, перемикач, без крапок у спокійному стані
    pg,errs=mk(b,base(stats=stats()))
    ok('no dot when nothing new',pg.locator('#dotC').is_hidden())
    pg.click('[data-t=coll]');pg.wait_for_timeout(200)
    ok('collection has Items/Achievements switch',pg.locator('[data-cm]').count()==3 and pg.locator('[data-cm=it].on').count()==1)
    pg.click('[data-cm=ach]');pg.wait_for_timeout(150)
    ok('16 achievement cards',pg.locator('.ac').count()==16)
    ok('title shows tiers earned',pg.locator('.sh h2').inner_text().startswith('Досягнення · 48 з 48'))
    ok('maxed cards say all collected',pg.locator('.ac.max').count()==16 and 'Усе зібрано' in pg.locator('.ac').first.inner_text())
    pg.click('[data-cm=it]');pg.wait_for_timeout(100)
    ok('back to items shows series tabs',pg.locator('.stab').count()==7)
    ok('no page errors (1)',errs==[]);pg.context.close()
    # 2. заднім числом: виплата один раз
    s=base(served=30,chap=4,chapSeen=4,stats=stats(),ach={},achSeen={},seen={'0-1':1,'0-2':1,'0-3':1},mast={'lucky':1,'twin':0})
    pg,errs=mk(b,s)
    a=st(pg);exp=0
    for k,t in a['ach'].items():exp+=sum(R[k][:t])
    ok('retroactive: serve tier 2 reached',a['ach']['serve']==2)
    ok('retroactive: mastery tier 1 reached',a['ach']['mastery']==1)
    ok('retroactive: coins equal sum of rewards',a['coins']==exp and exp>0)
    c1=a['coins'];ach1=json.dumps(a['ach'],sort_keys=True)
    pg.reload();pg.wait_for_timeout(300);pg.reload();pg.wait_for_timeout(300)
    a=st(pg);ok('no double payment after reloads',a['coins']==c1 and json.dumps(a['ach'],sort_keys=True)==ach1)
    ok('dot on collection button for unseen',pg.locator('#dotC').is_visible())
    pg.click('[data-t=coll]');pg.wait_for_timeout(200)
    ok('opens straight on achievements when unseen',pg.locator('.ac').count()==16 and pg.locator('.ac.fresh').count()>=2)
    ok('dot cleared after opening',pg.locator('#dotC').is_hidden())
    ok('seen saved',st(pg)['achSeen']==st(pg)['ach'])
    pg.click('#closeX');pg.wait_for_timeout(100)
    pg.click('[data-t=coll]');pg.wait_for_timeout(150)
    ok('reopening: no fresh highlight',pg.locator('.ac.fresh').count()==0)
    ok('no page errors (2)',errs==[]);pg.context.close()
    # 3. лічильник злиття: 24 -> 25 = +10 монет, видно повідомлення
    s=base(grid=[{'c':0,'l':1},{'c':0,'l':1}]+[None]*40,stats=stats(merge=24),ach={**MAXED,'merge':0},achSeen={**MAXED,'merge':0})
    pg,errs=mk(b,s)
    ok('no award at 24',st(pg)['coins']==0)
    cells(pg).nth(0).click();cells(pg).nth(1).click();pg.wait_for_timeout(200)
    a=st(pg)
    ok('merge 25 pays +10 and sets tier 1',a['coins']==10 and a['ach']['merge']==1 and a['stats']['merge']==25)
    ok('message mentions the achievement',pg.locator('#st').inner_text().find('Майстер обʼєднань')>=0 or 'Досягнення' in pg.locator('#st').inner_text())
    ok('dot appears',pg.locator('#dotC').is_visible());pg.context.close()
    # 4. корона: лише кінцевий рівень ланцюжка, не скрині
    s=base(grid=[{'c':1,'l':4},{'c':1,'l':4},{'c':10,'l':1},{'c':10,'l':1}]+[None]*38,stats=stats(),ach={**MAXED,'crown':0},achSeen={**MAXED,'crown':0})
    pg,errs=mk(b,s)
    cells(pg).nth(2).click();cells(pg).nth(3).click();pg.wait_for_timeout(150)
    ok('chests do not merge or crown (taps spawn)',st(pg)['stats']['crown']==0 and st(pg)['stats']['merge']==0 and st(pg)['stats']['spawn']==2)
    cells(pg).nth(0).click();cells(pg).nth(1).click();pg.wait_for_timeout(200)
    a=st(pg);ok('top of a chain counts as a crown (+15)',a['stats']['crown']==1 and a['ach']['crown']==1 and a['coins']==15)
    pg.context.close()
    # 5. продаж і розкриття скрині
    s=base(grid=[{'c':0,'l':2},{'c':10,'l':1}]+[None]*40,stats=stats(sell=9),ach={**MAXED,'sell':0,'spawn':0},achSeen={**MAXED,'sell':0,'spawn':0})
    pg,errs=mk(b,s)
    cells(pg).nth(0).click();pg.click('#sell');pg.wait_for_timeout(200)
    a=st(pg);ok('sell counted; 10th sale pays tier 1 (+5 and item price)',a['stats']['sell']==10 and a['ach']['sell']==1 and a['coins']>=5)
    cells(pg).nth(1).click();cells(pg).nth(1).click();pg.wait_for_timeout(200)
    ok('spawn counted',st(pg)['stats']['spawn']>=1);pg.context.close()
    # 6. купець
    s=base(grid=[{'c':4,'l':7}]*3+[None]*39,stats=stats(),ach={**MAXED,'vip':0},achSeen={**MAXED,'vip':0})
    pg,errs=mk(b,s)
    ok('vip card present',pg.locator('.ord.vip').count()==1)
    pg.click('.ord.vip .serve');pg.wait_for_timeout(200)
    a=st(pg);ok('vip served: stat 1, tier 1, +20 on top of the reward',a['stats']['vip']==1 and a['ach']['vip']==1 and a['coins']>=20 and a['served']==1)
    pg.context.close()
    # 6b. завдання дня та вхід
    pg0,_=mk(b,base());tt=pg0.evaluate("(()=>{const d=new Date();const z=n=>String(n).padStart(2,'0');return d.getFullYear()+'-'+z(d.getMonth()+1)+'-'+z(d.getDate())})()");pg0.context.close()
    q=[{'t':'merge','n':2,'p':2,'r':20,'c':0},{'t':'serve','n':1,'p':0,'r':25,'c':0},{'t':'spawn','n':2,'p':0,'r':15,'c':0}]
    s=base(daily={'d':tt,'bonus':0,'all':0,'q':q},streak={'n':2,'last':'2000-01-01'},stats=stats(),ach={**MAXED,'daily':0},achSeen={**MAXED,'daily':0})
    pg,errs=mk(b,s);pg.click('#dly');pg.wait_for_timeout(200)
    pg.locator('[data-d=login]').click();pg.wait_for_timeout(200)
    a=st(pg);ok('login claim records streak stat',a['stats']['streak']==a['streak']['n']>=1)
    pg.locator('[data-d="0"]').click();pg.wait_for_timeout(200)
    a=st(pg);ok('quest claim counted',a['stats']['quest']==1)
    pg.context.close()
    # 7. пошкоджені дані: ремонт
    for name,mut in [('stats null',lambda s:s.__setitem__('stats',None)),('stats garbage',lambda s:s.__setitem__('stats',{'merge':-5,'spawn':'x','sell':1e99,'crown':None,'vip':2.5,'quest':[],'streak':{}})),
                     ('ach garbage',lambda s:s.__setitem__('ach',{'merge':99,'spawn':-1,'zzz':3,'serve':'2'})),('achSeen > ach',lambda s:(s.__setitem__('ach',{'merge':1}),s.__setitem__('achSeen',{'merge':3}))),
                     ('ach array',lambda s:s.__setitem__('ach',[1,2,3]))]:
        s=base();s['stats']=stats();mut(s)
        pg,errs=mk(b,s);a=st(pg)
        good=all(isinstance(v,int) and 0<=v<=999999999 for v in a['stats'].values()) and set(a['ach'])==set(K) and all(0<=v<=3 for v in a['ach'].values()) and all(a['achSeen'][k]<=a['ach'][k] for k in K)
        ok('repair: '+name+' (no crash, sane)',good and errs==[]);pg.context.close()
    # 8. старе збереження без stats/ach
    s=base(served=6,chap=2,chapSeen=2);del s['ach'];del s['achSeen']
    pg,errs=mk(b,s);a=st(pg)
    ok('legacy save gets stats/ach and retro reward','stats' in a and a['ach']['serve']==1 and a['coins']>=15 and errs==[]);pg.context.close()
    # 9. кілька нагород разом -> одне повідомлення
    s=base(served=30,chap=4,chapSeen=4,ach={},achSeen={},stats=stats(),mast={'lucky':1,'twin':1})
    pg,errs=mk(b,s)
    ok('combined message for several unlocks',pg.locator('#st').inner_text().startswith('Нові досягнення')) ;pg.context.close()
    # 10. ширини без переповнення
    s=base(served=20,chap=4,chapSeen=4,ach={},achSeen={},stats=stats(merge=100,spawn=10,sell=3),seen={'0-1':1})
    for w,h in [(320,568),(360,640),(393,727)]:
        pg,errs=mk(b,s,w,h);pg.click('[data-t=coll]');pg.wait_for_timeout(200)
        bad=pg.evaluate("(()=>{const sh=document.getElementById('sheet');return [sh.scrollWidth>sh.clientWidth+1,[...sh.querySelectorAll('.ac')].some(a=>a.scrollWidth>a.clientWidth+1)]})()")
        ok('no horizontal overflow at %d'%w,bad==[False,False] and errs==[]);pg.context.close()
    # 11. хід бару: прогрес
    s=base(served=0,ach={**MAXED,'merge':0},achSeen={**MAXED,'merge':0},stats=stats(merge=10))
    pg,errs=mk(b,s);pg.click('[data-t=coll]');pg.click('[data-cm=ach]');pg.wait_for_timeout(150)
    card=pg.locator('.ac').first
    ok('progress text 10 з 25 and reward +10',('10 з 25' in card.inner_text()) and '+10' in card.inner_text())
    w=pg.evaluate("document.querySelector('.ac .apr i').style.width");ok('progress bar 40%',w=='40%');pg.context.close()
    # 12. нові досягнення: декор, ступінь, подарунки, ряди
    ks=['design','rank','gift','stash']
    s=base(home={'wall':3,'floor':3,'light':0,'plant':0,'art':0,'dummy':0},rank=1,sn=2,stash=[None]*12,stats=stats(gift=5),coins=0,ach={k:v for k,v in MAXED.items() if k not in ks},achSeen={k:v for k,v in MAXED.items() if k not in ks})
    pg,errs=mk(b,s);a=st(pg)
    ok('retro: design 6 -> tier 2, rank 1 -> tier 1, gift 5 -> tier 1, stash 2 cells -> tier 1',a['ach'].get('design')==2 and a['ach'].get('rank')==1 and a['ach'].get('gift')==1 and a['ach'].get('stash')==1)
    ok('retro coins = 10+30 + 25 + 10 + 20 = 95',a['coins']==95)
    pg.click('[data-t=coll]');pg.wait_for_timeout(200)
    names=pg.locator('.ac b').all_inner_texts()
    ok('cards for the four new achievements exist',all(n in names for n in ['Дизайнерка','Власниця','Щедра подруга','Комора']) and errs==[])
    rows=pg.locator('.ac',has_text='Комора').first
    ok('Комора shows 3 stars',rows.locator('.stars i').count()==3 and pg.locator('.ac',has_text='Дизайнерка').first.locator('.stars i').count()==3)
    pg.context.close()
    s=base(sn=12,stash=[None]*12,ach={**MAXED,'stash':0},achSeen={**MAXED,'stash':0},stats=stats())
    pg,errs=mk(b,s);a=st(pg)
    ok('12 stash cells -> Комора maxed at tier 3 (+20+60+150)',a['ach']['stash']==3 and a['coins']==230);pg.context.close()
    s=base(coins=100,cli={'Дарина':0},stats=stats(gift=4),ach={**MAXED,'gift':0},achSeen={**MAXED,'gift':0})
    pg,errs=mk(b,s);pg.click('[data-t=story]');pg.click('[data-sg=cl]');pg.click('[data-cl="Дарина"]');pg.wait_for_timeout(150)
    pg.locator('[data-gf="Дарина"]').click();pg.wait_for_timeout(200);a=st(pg)
    ok('5th gift counts in stats and unlocks Щедра подруга (+10)',a['stats']['gift']==5 and a['ach']['gift']==1 and a['coins']==100-14+10);pg.context.close()
    # ремонт нових полів
    s=base(stats={'merge':1,'gift':'x'},ach={'stash':9,'design':-1,'rows':2})
    pg,errs=mk(b,s);a=st(pg)
    ok('repair: new achievement keys are clamped (stash<=3, design>=0, gift int, old rows key dropped)',a['ach']['stash']<=3 and 'rows' not in a['ach'] and a['ach']['design']>=0 and isinstance(a['stats']['gift'],int) and errs==[]);pg.context.close()
    b.close()
print('RESULT:','ALL OK' if all(res) else 'FAILURES');sys.exit(0 if all(res) else 1)
