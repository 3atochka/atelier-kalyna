import sys,json,http.server,threading,os,functools
from playwright.sync_api import sync_playwright
f=sys.argv[1];res=[]
def ok(n,c):res.append(bool(c));print(('PASS ' if c else 'FAIL ')+n)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=os.path.dirname(os.path.abspath(f))))
threading.Thread(target=srv.serve_forever,daemon=True).start()
URL='http://127.0.0.1:%d/%s'%(srv.server_address[1],os.path.basename(f))
K=['merge','spawn','serve','crown','collect','friends','vip','daily','streak','sell','mastery','story','design','rank','gift','stash']
MAXED={k:3 for k in K}
HK=['wall','floor','light','plant','art','dummy']
def base(**kw):
    s={'v':3,'grid':[None]*42,'ser':5,'coins':0,'served':30,'orders':[{'name':'Дарина','need':[{'c':0,'l':2}]},{'name':'Оксана','need':[{'c':2,'l':2}]},{'name':'Єва','need':[{'c':4,'l':2}]}],'mast':{'lucky':0,'twin':0},'seen':{},'chap':4,'chapSeen':4,'ach':dict(MAXED),'achSeen':dict(MAXED)}
    s.update(kw);return s
def mk(b,state,w=393,h=727):
    ctx=b.new_context(viewport={'width':w,'height':h},timezone_id='Europe/Kyiv',device_scale_factor=2)
    ctx.add_init_script("if(!localStorage.getItem('s')){localStorage.setItem('s','1');localStorage.setItem('atelier-kalyna-v3',%s)}"%json.dumps(json.dumps(state)))
    pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.route('**/fonts.g*/**',lambda r:r.abort());pg.goto(URL);pg.wait_for_timeout(350);return pg,errs
def st(pg):return json.loads(pg.evaluate("(()=>{window.dispatchEvent(new Event('pagehide'));return localStorage.getItem('atelier-kalyna-v3')})()"))
def clients(pg,name):
    pg.click('[data-t=story]');pg.wait_for_timeout(120)
    pg.click('[data-sg=cl]');pg.wait_for_timeout(120)
    pg.click('[data-cl="%s"]'%name);pg.wait_for_timeout(120)
def home(pg):
    pg.click('[data-t=mast]');pg.wait_for_timeout(120);pg.click('[data-mm=home]');pg.wait_for_timeout(150)
def rnd(x):return int(x+0.5)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=__import__('os').environ.get('CHROME','/usr/bin/google-chrome'),args=['--no-sandbox'])
    def item(c=1,l=1):return {'c':c,'l':l}
    def opn(pg):pg.click('#tools');pg.wait_for_timeout(150)
    def items(a):return [x for x in a['grid'] if x and x['c']!=17]
    # ---------- картки ----------
    pg,errs=mk(b,base(coins=299,ser=6));opn(pg)
    ok('section heading and three boxes',pg.locator('.bxh').inner_text()=='Сундуки-сюрпризи' and pg.locator('[data-bx]').count()==3)
    ok('prices 300 / 700 / 1500',[int(''.join(c for c in pg.locator('[data-bx="%d"]'%i).inner_text() if c.isdigit())) for i in range(3)]==[300,700,1500])
    ok('all disabled with 299 coins',all(pg.locator('[data-bx="%d"]'%i).is_disabled() for i in range(3)))
    pg.locator('[data-bx="0"]').click(force=True);pg.wait_for_timeout(120);a=st(pg)
    ok('forced tap without coins: nothing happens',a['coins']==299 and items(a)==[])
    ok('card lists chances','рівень 4: 70%' in pg.locator('.trow',has_text='Малий сюрприз').inner_text());pg.context.close()
    pg,errs=mk(b,base(coins=800,ser=6));opn(pg)
    ok('with 800: small and medium enabled, big disabled',not pg.locator('[data-bx="0"]').is_disabled() and not pg.locator('[data-bx="1"]').is_disabled() and pg.locator('[data-bx="2"]').is_disabled());pg.context.close()
    # ---------- детермінований кидок ----------
    def buy(i,rv,coins=2000,**kw):
        pg,errs=mk(b,base(coins=coins,ser=6,**kw));opn(pg)
        pg.evaluate("v=>{Math.random=()=>v}",rv)
        pg.click('[data-bx="%d"]'%i);pg.wait_for_timeout(250)
        a=st(pg);msg=pg.inner_text('#st');closed=pg.locator('body.sheet-open').count()==0;n=pg.locator('#board .item').count();pg.context.close();return a,msg,closed,n,errs
    a,msg,closed,n,errs=buy(0,0)
    ok('small, roll 0: coins 1700, one item of level 4 placed on the board',a['coins']==1700 and len(items(a))==1 and items(a)[0]['l']==4)
    ok('sheet closed, item drawn, message names it, no errors',closed and n==1 and 'Сюрприз' in msg and 'рівень 4' in msg and errs==[])
    ok('first find is announced for the collection','Нова знахідка' in msg)
    ok('stats.box counted',a['stats']['box']==1)
    a,msg,closed,n,errs=buy(0,0,seen={'1-4':1})
    ok('already known item: no collection note','Нова знахідка' not in msg)
    a,msg,closed,n,errs=buy(0,0.999)
    it=items(a)[0]
    ok('small, roll 0.999: level 6 (or chain max) from the last unlocked series',4<=it['l']<=6 and it['c'] in (15,16))
    a,msg,closed,n,errs=buy(2,0.999)
    it=items(a)[0]
    ok('big, roll 0.999: level 7 (or chain max), coins 500',6<=it['l']<=7 and a['coins']==500)
    a,msg,closed,n,errs=buy(2,0)
    ok('big, roll 0: level 6',items(a)[0]['l']==6)
    a,msg,closed,n,errs=buy(1,0.5)
    ok('medium, roll 0.5: level 5 or 6, coins 1300',5<=items(a)[0]['l']<=6 and a['coins']==1300)
    # ---------- статистика (реальна випадковість) ----------
    pg,errs=mk(b,base(coins=300*40,ser=3,served=0));seen=set();bad=[]
    for k in range(40):
        opn(pg);pg.click('[data-bx="0"]');pg.wait_for_timeout(60)
        if k%10==9:pg.wait_for_timeout(80)
    a=st(pg)
    its=items(a)
    ok('40 small boxes: 40 items, coins 0',len(its)==40 and a['coins']==0)
    ok('levels only 4..6 and only chains of the three open series (never chests)',all(4<=x['l']<=6 and x['c']<6 for x in its))
    ok('level 4 is the most common (>=45% of 40)',sum(1 for x in its if x['l']==4)>=18)
    ok('series are mixed (at least 3 different chains)',len({x['c'] for x in its})>=3 and errs==[]);pg.context.close()
    # ---------- повне поле ----------
    g=[item(i%4,2) for i in range(42)]
    pg,errs=mk(b,base(grid=g,coins=5000,ser=6));opn(pg)
    ok('full board: all boxes disabled with a reason',all(pg.locator('[data-bx="%d"]'%i).is_disabled() for i in range(3)) and 'немає вільного місця' in pg.locator('.trow',has_text='Малий сюрприз').inner_text())
    pg.locator('[data-bx="2"]').click(force=True);pg.wait_for_timeout(100);a=st(pg)
    ok('forced tap on full board changes nothing',a['coins']==5000 and len(items(a))==42);pg.context.close()
    g=[item(i%4,2) for i in range(41)]+[None]
    pg,errs=mk(b,base(grid=g,coins=5000,ser=6));opn(pg)
    pg.click('[data-bx="0"]');pg.wait_for_timeout(250);a=st(pg)
    ok('exactly one free cell: it is used',a['grid'][41] is not None and a['coins']==4700);pg.context.close()
    # ---------- збереження, скидання, ремонт ----------
    pg,errs=mk(b,base(coins=400,ser=6));opn(pg);pg.click('[data-bx="0"]');pg.wait_for_timeout(250)
    pg.reload();pg.wait_for_timeout(350);a=st(pg)
    ok('bought item and counter survive reload',len(items(a))==1 and a['stats']['box']==1 and a['coins']==100)
    pg.click('#gear');pg.wait_for_timeout(150);pg.click('#rst');pg.click('#rst');pg.wait_for_timeout(250);a=st(pg)
    ok('new game resets box counter',a['stats']['box']==0);pg.context.close()
    for name,v in [('text','x'),('negative',-4),('float',2.8),('huge',10**15),('null',None)]:
        pg,errs=mk(b,base(stats={'merge':1,'box':v}));a=st(pg)
        ok('repair: stats.box '+name,isinstance(a['stats']['box'],int) and 0<=a['stats']['box']<=999999999 and errs==[]);pg.context.close()
    pg,errs=mk(b,base());a=st(pg);ok('legacy save: stats.box = 0',a['stats']['box']==0);pg.context.close()
    # ---------- розкладка ----------
    for (w,h) in [(320,568),(360,640),(393,727),(412,915)]:
        pg,errs=mk(b,base(coins=3000,ser=6),w,h);opn(pg)
        r=pg.evaluate("(()=>{const s=document.querySelector('.sheet').getBoundingClientRect(),c=[...document.querySelectorAll('.trow')].map(e=>e.getBoundingClientRect());return [s.left,s.right,Math.min(...c.map(x=>x.left)),Math.max(...c.map(x=>x.right)),document.documentElement.scrollWidth,c.length]})()")
        ok('%dx%d: tools + boxes cards fit (5 cards)'%(w,h),r[5]==5 and r[2]>=r[0] and r[3]<=r[1]+0.5 and r[4]<=w and errs==[])
        pg.evaluate("document.getElementById('sheet').scrollTop=9999");pg.wait_for_timeout(100)
        ok('%dx%d: last box button reachable inside the sheet'%(w,h),pg.evaluate("(()=>{const b=document.querySelector('[data-bx=\"2\"]').getBoundingClientRect(),s=document.querySelector('.sheet').getBoundingClientRect();return b.bottom<=s.bottom+1&&b.top>=s.top})()"));pg.context.close()
    b.close()
print('RESULT:','ALL OK' if all(res) else 'FAILURES');sys.exit(0 if all(res) else 1)
