import sys,json,http.server,threading,os,functools
from playwright.sync_api import sync_playwright
f=sys.argv[1];res=[]
# перезавантаження перевіряємо по http: на file:// сховище браузера іноді губиться між завантаженнями
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=os.path.dirname(os.path.abspath(f))))
threading.Thread(target=srv.serve_forever,daemon=True).start()
URL='http://127.0.0.1:%d/%s'%(srv.server_address[1],os.path.basename(f))
def ok(n,c):res.append(bool(c));print(('PASS ' if c else 'FAIL ')+n)
K=['merge','spawn','serve','crown','collect','friends','vip','daily','streak','sell','mastery','story','design','rank','gift','stash']
MAXED={k:3 for k in K}
HK=['wall','floor','light','plant','art','dummy']
COST={'wall':[150,450,1200],'floor':[150,450,1200],'light':[100,300,800],'plant':[80,220,600],'art':[100,300,800],'dummy':[200,600,1500]}
def base(**kw):
    s={'v':3,'grid':[None]*42,'ser':5,'coins':0,'served':30,'orders':[{'name':'Дарина','need':[{'c':0,'l':2}]},{'name':'Оксана','need':[{'c':2,'l':2}]},{'name':'Єва','need':[{'c':4,'l':2}]}],'mast':{'lucky':0,'twin':0},'seen':{},'chap':4,'chapSeen':4,'ach':dict(MAXED),'achSeen':dict(MAXED)}
    s.update(kw);return s
def mk(b,state,w=393,h=727):
    ctx=b.new_context(viewport={'width':w,'height':h},timezone_id='Europe/Kyiv',device_scale_factor=2)
    ctx.add_init_script("if(!localStorage.getItem('s')){localStorage.setItem('s','1');localStorage.setItem('atelier-kalyna-v3',%s)}"%json.dumps(json.dumps(state)))
    pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.route('**/fonts.g*/**',lambda r:r.abort());pg.goto(URL);pg.wait_for_timeout(350);return pg,errs
def st(pg):return json.loads(pg.evaluate("(()=>{window.dispatchEvent(new Event('pagehide'));return localStorage.getItem('atelier-kalyna-v3')})()"))
def home(pg):
    pg.click('[data-t=mast]');pg.wait_for_timeout(120)
    pg.click('[data-mm=home]');pg.wait_for_timeout(150)
def rnd(x):return int(x+0.5)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=__import__('os').environ.get('CHROME','/usr/bin/google-chrome'),args=['--no-sandbox'])
    # 1. вкладка
    pg,errs=mk(b,base())
    pg.click('[data-t=mast]');pg.wait_for_timeout(150)
    ok('mastery opens on skills (upgrade cards present)',pg.locator('[data-m]').count()==4 and pg.locator('#room').count()==0)
    ok('switch has Навички/Ательє/Реклама',pg.locator('[data-mm]').count()==4)
    pg.click('[data-mm=home]');pg.wait_for_timeout(150)
    ok('home tab shows the room and 6 slots',pg.locator('svg#room').count()==1 and pg.locator('.hrow:has([data-h])').count()==6)
    ok('bonus starts at +0%','+0%' in pg.locator('.hbonus').inner_text() and '36%' in pg.locator('.hbonus').inner_text())
    ok('all buy buttons disabled with 0 coins',pg.locator('[data-h]:not([disabled])').count()==0)
    pg.click('[data-mm=sk]');pg.wait_for_timeout(100)
    ok('back to skills',pg.locator('[data-m]').count()==4 and pg.locator('#room').count()==0)
    ok('no page errors (1)',errs==[]);pg.context.close()
    # 2. покупка
    pg,errs=mk(b,base(coins=250));home(pg)
    ok('with 250 coins all six first-tier prices (<=200) are affordable',pg.locator('[data-h]:not([disabled])').count()==6)
    pg.click('[data-h=wall]');pg.wait_for_timeout(200)
    a=st(pg);ok('buy wall tier 1: coins 250->100, home.wall=1',a['coins']==100 and a['home']['wall']==1 and sum(a['home'].values())==1)
    ok('bonus is now +2%','+2%' in pg.locator('.hbonus').inner_text())
    ok('header coins updated',pg.inner_text('#coins')=='100')
    ok('still on home tab after buying',pg.locator('svg#room').count()==1)
    pg.click('[data-h=wall]',force=True);pg.wait_for_timeout(120)
    a=st(pg);ok('wall tier 2 costs 450: not bought with 100 coins',a['home']['wall']==1 and a['coins']==100)
    pg.click('[data-h=plant]');pg.click('[data-h=plant]',force=True);pg.wait_for_timeout(150)
    a=st(pg);ok('plant 80: bought once, second tap (220) refused',a['home']['plant']==1 and a['coins']==20)
    pg.reload();pg.wait_for_timeout(300);a=st(pg);ok('home survives reload',a['home']['wall']==1 and a['home']['plant']==1);ok('no page errors (2)',errs==[]);pg.context.close()
    # 3. максимум
    pg,errs=mk(b,base(coins=10**6,home={k:2 for k in HK}));home(pg)
    for k in HK:pg.click('[data-h=%s]'%k);pg.wait_for_timeout(40)
    a=st(pg);ok('all slots reach tier 3 and coins spent per price list',all(a['home'][k]==3 for k in HK) and a['coins']==10**6-sum(COST[k][2] for k in HK))
    ok('maxed buttons say Готово and are disabled',pg.locator('[data-h][disabled]').count()==6 and 'Готово' in pg.locator('[data-h]').first.inner_text())
    ok('bonus +36%','+36%' in pg.locator('.hbonus').inner_text())
    pg.click('[data-h=wall]',force=True);a=st(pg);ok('cannot exceed tier 3',a['home']['wall']==3)
    ok('no page errors (3)',errs==[]);pg.context.close()
    # 4. бонус до нагороди
    s=base(grid=[{'c':0,'l':2}]+[None]*41,home={k:3 for k in HK})
    pg,errs=mk(b,s)
    ok('order card shows boosted reward',pg.locator('.ord').first.inner_text().find('+8')>=0)
    pg.locator('.ord').first.locator('.serve').click();pg.wait_for_timeout(200)
    a=st(pg);ok('serve pays 6*1.36 = 8',a['coins']==8 and a['served']==31);pg.context.close()
    s=base(grid=[{'c':0,'l':2}]+[None]*41,home={'wall':1})
    pg,errs=mk(b,s);pg.locator('.ord').first.locator('.serve').click();pg.wait_for_timeout(200)
    ok('+2% on a 6-coin order still rounds to 6',st(pg)['coins']==6);pg.context.close()
    s=base(grid=[{'c':4,'l':7}]*3+[None]*39,home={k:3 for k in HK})
    pg,errs=mk(b,s);pg.locator('.ord.vip .serve').click();pg.wait_for_timeout(200)
    a=st(pg);ok('vip pays round(round(576*1.36)*1.5) = %d'%rnd(rnd(576*1.36)*1.5),a['coins']==rnd(rnd(576*1.36)*1.5));pg.context.close()
    # 5. без декору нагороди як раніше
    s=base(grid=[{'c':0,'l':2}]+[None]*41)
    pg,errs=mk(b,s);pg.locator('.ord').first.locator('.serve').click();pg.wait_for_timeout(200)
    ok('no decor: reward unchanged (6)',st(pg)['coins']==6 and st(pg)['home']=={k:0 for k in HK});pg.context.close()
    # 6. ремонт пошкоджених даних
    for name,mut in [('home null',None),('home garbage',{'wall':-4,'floor':'x','light':99,'plant':2.7,'art':None,'dummy':[]}),('home array',[1,2,3]),('home string','abc'),('unknown keys',{'wall':2,'bogus':3})]:
        s=base(home=mut)
        if mut is None:s['home']=None
        pg,errs=mk(b,s);a=st(pg)
        good=set(a['home'])==set(HK) and all(isinstance(v,int) and 0<=v<=3 for v in a['home'].values())
        ok('repair: '+name,good and errs==[]);pg.context.close()
    s=base();pg,errs=mk(b,s);a=st(pg);ok('legacy save without home gets zeros',a['home']=={k:0 for k in HK});pg.context.close()
    s=base();del s['ach'];del s['achSeen'];s['home']={'wall':3}
    pg,errs=mk(b,s);ok('wall 3 persists as is',st(pg)['home']['wall']==3 and errs==[]);pg.context.close()
    # 7. усі комбінації рівнів малюються без помилок і відрізняються
    svgs=[];errs=[]
    for t in range(4):
        pg,e2=mk(b,base(home={k:t for k in HK}));home(pg);svgs.append(pg.inner_html('#room'));errs+=e2;pg.context.close()
    ok('4 distinct room pictures',len(set(svgs))==4 and all('<rect' in x for x in svgs) and errs==[])
    # 8. скидання гри чистить декор
    pg,errs=mk(b,base(home={k:3 for k in HK}))
    pg.click('#gear');pg.wait_for_timeout(150);pg.click('#rst');pg.click('#rst');pg.wait_for_timeout(250)
    ok('new game resets home',st(pg)['home']=={k:0 for k in HK});pg.context.close()
    # 9. вузькі екрани
    for w,h in [(320,568),(360,640),(393,727)]:
        pg,errs=mk(b,base(coins=50,home={'wall':1}),w,h);home(pg)
        bad=pg.evaluate("(()=>{const sh=document.getElementById('sheet');return sh.scrollWidth>sh.clientWidth+1||[...sh.querySelectorAll('.hrow,.buy,.room')].some(a=>a.scrollWidth>a.clientWidth+1||a.getBoundingClientRect().right>sh.getBoundingClientRect().right+1)})()")
        ok('no overflow in home tab at %d'%w,not bad and errs==[]);pg.context.close()
    b.close()
print('RESULT:','ALL OK' if all(res) else 'FAILURES');sys.exit(0 if all(res) else 1)
