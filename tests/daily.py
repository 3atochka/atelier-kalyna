import sys,json,datetime
from playwright.sync_api import sync_playwright
f=sys.argv[1];res=[]
def ok(n,c):res.append(bool(c));print(('PASS ' if c else 'FAIL ')+n)
TZ='Europe/Kyiv'
def base(**kw):
    g=[None]*42
    s={'v':3,'grid':g,'ser':5,'coins':0,'served':3,'orders':[{'name':'Ева','need':[{'c':0,'l':2}]},{'name':'Оксана','need':[{'c':2,'l':2}]},{'name':'Злата','need':[{'c':4,'l':2}]}],'mast':{'lucky':0,'twin':0},'seen':{},'chap':1,'chapSeen':1}
    s['ach']={k:3 for k in ['merge','spawn','serve','crown','collect','friends','vip','daily','streak','sell','mastery','story','design','rank','gift','stash']};s['achSeen']=dict(s['ach']);s.update(kw);return s
def mk(b,state=None,fixed=None):
    ctx=b.new_context(viewport={'width':400,'height':860},timezone_id=TZ)
    if state is not None:ctx.add_init_script("if(!localStorage.getItem('s')){localStorage.setItem('s','1');localStorage.setItem('atelier-kalyna-v3',%s)}"%json.dumps(json.dumps(state)))
    pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.route('**/fonts.g*/**',lambda r:r.abort())
    if fixed:pg.clock.set_fixed_time(fixed)
    pg.goto('file://'+f);pg.wait_for_timeout(350);return pg,errs
def st(pg):
    return json.loads(pg.evaluate("(()=>{window.dispatchEvent(new Event('pagehide'));return localStorage.getItem('atelier-kalyna-v3')})()"))
def today(pg):return pg.evaluate("(()=>{const d=new Date(),p=n=>String(n).padStart(2,'0');return d.getFullYear()+'-'+p(d.getMonth()+1)+'-'+p(d.getDate())})()")
def ago(t,n):d=datetime.date.fromisoformat(t)-datetime.timedelta(days=n);return d.isoformat()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=__import__('os').environ.get('CHROME','/usr/bin/google-chrome'),args=['--no-sandbox'])
    # 1. нова гра: кнопка, крапка, панель
    pg,errs=mk(b)
    ok('daily button present',pg.locator('#dly').count()==1)
    ok('badge shown (login bonus waiting)',pg.locator('#dlyDot').is_visible())
    pg.click('#dly');pg.wait_for_timeout(250)
    ok('sheet title',pg.locator('#sheet h2').inner_text()=='Завдання дня')
    ok('login card + 3 quests',pg.locator('#sheet .ms').count()==4 and pg.locator('.qbar').count()==3)
    ok('7 streak cells',pg.locator('.wd').count()==7)
    ok('quest types are distinct',len(set(pg.locator('#sheet .ms h3').all_inner_texts()[1:]))==3)
    # 2. бонус за вхід
    pg.locator('[data-d=login]').click();pg.wait_for_timeout(200)
    s=st(pg);t=today(pg)
    ok('login bonus paid (+10)',s['coins']==10 and s['streak']=={'n':1,'last':t})
    ok('login button disabled after claim',pg.locator('[data-d=login]').is_disabled())
    pg.locator('[data-d=login]').click(force=True);pg.wait_for_timeout(100)
    ok('cannot claim twice',st(pg)['coins']==10)
    pg.click('#closeX');pg.wait_for_timeout(150)
    ok('badge hidden when nothing to claim',pg.locator('#dlyDot').is_hidden())
    ok('state has 3 quests for today',len(s['daily']['q'])==3 and s['daily']['d']==t)
    pg.context.close()
    # 3. прогрес завдань і нагороди
    tt=datetime.date.today().isoformat()
    pg0,_=mk(b);tt=today(pg0);pg0.context.close()
    g=[None]*42;g[0]={'c':0,'l':1};g[1]={'c':0,'l':1};g[2]={'c':2,'l':1};g[3]={'c':2,'l':1};g[4]={'c':0,'l':2};g[10]={'c':10,'l':1};g[5]={'c':0,'l':3};g[6]={'c':0,'l':3}
    q=[{'t':'merge','n':2,'p':0,'r':20,'c':0},{'t':'serve','n':1,'p':0,'r':25,'c':0},{'t':'spawn','n':2,'p':0,'r':15,'c':0}]
    seeded=base(grid=g,daily={'d':tt,'bonus':1,'all':0,'q':q},streak={'n':1,'last':tt})
    pg,errs=mk(b,state=seeded);cells=pg.locator('#board .cell')
    cells.nth(0).click();cells.nth(1).click();pg.wait_for_timeout(100)
    ok('merge #1 counted',st(pg)['daily']['q'][0]['p']==1)
    cells.nth(2).click();cells.nth(3).click();pg.wait_for_timeout(100)
    s=st(pg);ok('merge #2 completes quest',s['daily']['q'][0]['p']==2)
    ok('badge on when reward ready',pg.locator('#dlyDot').is_visible())
    pg.click('#dly');pg.wait_for_timeout(200)
    ok('claim enabled for finished quest only',pg.locator('[data-d="0"]').is_enabled() and pg.locator('[data-d="1"]').is_disabled())
    pg.locator('[data-d="0"]').click();pg.wait_for_timeout(150)
    s=st(pg);ok('merge reward +20',s['coins']==20 and s['daily']['q'][0]['c']==1)
    pg.locator('[data-d="0"]').click(force=True);pg.wait_for_timeout(100)
    ok('quest reward only once',st(pg)['coins']==20)
    pg.click('#closeX');pg.wait_for_timeout(150)
    cells.nth(10).click();pg.wait_for_timeout(120);cells.nth(10).click();pg.wait_for_timeout(120)
    s=st(pg);ok('chest taps count items',s['daily']['q'][2]['p']>=2)
    # «big»-прогрес не накопичується без такого завдання; обслужити клієнта (потрібен предмет c0 l2: є на полі)
    pg.locator('.ord').first.locator('.serve').click();pg.wait_for_timeout(200)
    s=st(pg);ok('serving counts',s['daily']['q'][1]['p']==1)
    pg.click('#dly');pg.wait_for_timeout(200)
    for i in (1,2):pg.locator(f'[data-d="{i}"]').click();pg.wait_for_timeout(120)
    s=st(pg);ok('all-three bonus paid once (+30)',s['daily']['all']==1 and s['coins']>=20+25+15+30+6)
    ok('closing note mentions bonus received','бонус отримано' in pg.locator('#sheet .note').inner_text())
    ok('no errors',errs==[]);pg.context.close()
    # 3b. big: об'єднання до 4 рівня
    g=[None]*42;g[0]={'c':0,'l':3};g[1]={'c':0,'l':3};g[2]={'c':0,'l':4};g[3]={'c':0,'l':4}
    q=[{'t':'big','n':2,'p':0,'r':30,'c':0},{'t':'merge','n':5,'p':0,'r':20,'c':0},{'t':'serve','n':3,'p':0,'r':40,'c':0}]
    pg,errs=mk(b,state=base(grid=g,daily={'d':tt,'bonus':1,'all':0,'q':q},streak={'n':1,'last':tt}));cells=pg.locator('#board .cell')
    cells.nth(0).click();cells.nth(1).click();pg.wait_for_timeout(100);s=st(pg)
    ok('level 4 result counts for "big"',s['daily']['q'][0]['p']==1)
    cells.nth(2).click();cells.nth(3).click();pg.wait_for_timeout(100);s=st(pg)
    ok('level 5 result also counts',s['daily']['q'][0]['p']==2 and s['daily']['q'][1]['p']==2);pg.context.close()
    # 4. серія днів
    for nm,last,n,exp_n,exp_amt in [('yesterday continues',ago(tt,1),3,4,25),('gap resets',ago(tt,2),5,1,10),('long streak caps at 60',ago(tt,1),9,10,60)]:
        pg,_=mk(b,state=base(streak={'n':n,'last':last},daily={'d':ago(tt,1),'bonus':1,'all':0,'q':[{'t':'merge','n':9,'p':9,'r':1,'c':1},{'t':'serve','n':3,'p':0,'r':1,'c':0},{'t':'spawn','n':9,'p':0,'r':1,'c':0}]}))
        pg.click('#dly');pg.wait_for_timeout(200)
        btn=pg.locator('[data-d=login]').inner_text()
        pg.locator('[data-d=login]').click();pg.wait_for_timeout(150);s=st(pg)
        ok(f'streak {nm}: n={exp_n}, +{exp_amt}',s['streak']['n']==exp_n and s['coins']==exp_amt and f'+{exp_amt}' in btn)
        pg.context.close()
    # 5. новий день при завантаженні
    pg,_=mk(b,state=base(daily={'d':'2000-01-01','bonus':1,'all':1,'q':[{'t':'merge','n':9,'p':9,'r':1,'c':1},{'t':'serve','n':3,'p':3,'r':1,'c':1},{'t':'spawn','n':9,'p':9,'r':1,'c':1}]}))
    s=st(pg);ok('old quests replaced on a new day',s['daily']['d']==today(pg) and all(x['p']==0 and not x['c'] for x in s['daily']['q']) and s['daily']['bonus']==0);pg.context.close()
    # 6. північ під час відкритої гри
    pg,_=mk(b,state=base(),fixed='2026-12-07T23:58:00');
    d1=st(pg)['daily']['d']
    pg.clock.set_fixed_time('2026-12-08T00:01:00');pg.evaluate("document.dispatchEvent(new Event('visibilitychange'))");pg.wait_for_timeout(200)
    d2=st(pg)['daily']['d']
    ok('midnight rollover while app stays open',d1=='2026-12-07' and d2=='2026-12-08');pg.context.close()
    # 7. пошкоджені дані завдань
    junk=[None,{'d':'abc','q':[]},{'d':tt,'q':[{'t':'merge','n':5,'p':0,'r':1,'c':0}]*3},{'d':tt,'q':[{'t':'merge','n':-3,'p':'x','r':1},{'t':'nope','n':1,'p':0,'r':1},{'t':'big','n':1,'p':0,'r':1}]},'text',5,{'d':tt,'bonus':1,'q':'zzz'}]
    for j in junk:
        pg,errs=mk(b,state=base(daily=j,streak={'n':'x','last':7}))
        s=st(pg);good=len(s['daily']['q'])==3 and len({x['t'] for x in s['daily']['q']})==3 and s['streak']=={'n':0,'last':''}
        ok(f'corrupt daily {json.dumps(j,ensure_ascii=False)[:40]} repaired',good and errs==[]);pg.context.close()
    # 8. експорт/імпорт зберігає завдання, а сміття у файлі не ламає
    pg,_=mk(b,state=base(streak={'n':2,'last':tt},daily={'d':tt,'bonus':1,'all':0,'q':[{'t':'merge','n':9,'p':4,'r':20,'c':0},{'t':'serve','n':3,'p':1,'r':40,'c':0},{'t':'spawn','n':9,'p':0,'r':15,'c':0}]}))
    imp=base(streak={'n':7,'last':tt},daily={'d':'zzz','q':5})
    open('/tmp/imp_daily.json','w').write(json.dumps({'state':imp}))
    pg.click('#gear');pg.set_input_files('#impf','/tmp/imp_daily.json');pg.wait_for_timeout(250);pg.click('#impok');pg.wait_for_timeout(250)
    s=st(pg);ok('import with junk daily -> fresh quests, streak kept',len(s['daily']['q'])==3 and s['streak']['n']==7);pg.context.close()
    b.close()
print('RESULT:','ALL OK' if all(res) else f'{res.count(False)} FAILURES');sys.exit(0 if all(res) else 1)
