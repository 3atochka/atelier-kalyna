import sys,json,http.server,threading,os,functools
from playwright.sync_api import sync_playwright
f=sys.argv[1];res=[]
def ok(n,c):res.append(bool(c));print(('PASS ' if c else 'FAIL ')+n)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=os.path.dirname(os.path.abspath(f))))
threading.Thread(target=srv.serve_forever,daemon=True).start()
URL='http://127.0.0.1:%d/%s'%(srv.server_address[1],os.path.basename(f))
K=['merge','spawn','serve','crown','collect','friends','vip','daily','streak','sell','mastery','story','design','rank','gift','rows']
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
    # ---------- подарунки ----------
    pg,errs=mk(b,base(coins=100,cli={'Дарина':2},cliSeen={}))
    clients(pg,'Дарина')
    btn=pg.locator('[data-gf="Дарина"]')
    ok('gift button shows gift name and price 10+4*2=18','Закладка з вишивкою' in btn.inner_text() and '18' in btn.inner_text())
    btn.click();pg.wait_for_timeout(200)
    a=st(pg)
    ok('gift at 2 points -> 3 points, story prize +20 (100-18+20)',a['cli']['Дарина']==3 and a['coins']==102)
    ok('gift does not count as a served client',a['served']==30)
    ok('hearts: 1 of 3 and story 1 visible',pg.locator('.cl.open .hearts i.on').count()==1 and pg.locator('.cl.open .clb article.ch').count()==1)
    ok('price rose to 22 (10+4*3)','22' in pg.locator('[data-gf="Дарина"]').inner_text())
    ok('opened sheet marks story seen (no dot)',st(pg)['cliSeen'].get('Дарина')==1 and pg.locator('#dot').is_hidden())
    ok('message mentions new story','історія' in pg.locator('#st').inner_text())
    ok('no page errors (gift)',errs==[]);pg.context.close()
    pg,errs=mk(b,base(coins=17,cli={'Дарина':2}));clients(pg,'Дарина')
    ok('gift disabled when coins < price (17<18)',pg.locator('[data-gf="Дарина"]').is_disabled())
    pg.locator('[data-gf="Дарина"]').click(force=True);pg.wait_for_timeout(100)
    a=st(pg);ok('forced tap does nothing',a['coins']==17 and a['cli']['Дарина']==2);pg.context.close()
    pg,errs=mk(b,base(coins=1000,cli={'Єва':15},cliSeen={'Єва':3}));clients(pg,'Єва')
    ok('no gift button at max friendship',pg.locator('[data-gf]').count()==0 and 'Усі історії відкрито' in pg.locator('.clc').inner_text())
    pg.context.close()
    pg,errs=mk(b,base(coins=1000,cli={}));clients(pg,'Оксана')
    tot=0
    for i in range(15):
        pg.locator('[data-gf="Оксана"]').click();pg.wait_for_timeout(40)
    a=st(pg);spent=1000-a['coins']+20+30+50
    ok('15 gifts reach max (15 points) and the total cost is 10*15+4*105 = 570',a['cli']['Оксана']==15 and spent==570 and pg.locator('[data-gf]').count()==0)
    pg.context.close()
    # ---------- ступені ательє ----------
    pg,errs=mk(b,base(coins=5000,served=10));home(pg)
    ok('starts as Лавка with sign',pg.locator('.rankc b').inner_text()=='Лавка' and 'Лавка' in pg.inner_html('#room'))
    ok('rank button disabled: not enough clients','Потрібно 20 клієнтів (ще 10)' in pg.locator('.rankc').inner_text() and pg.locator('[data-rk]').is_disabled())
    pg.locator('[data-rk]').click(force=True);ok('forced tap does nothing',st(pg)['rank']==0 and st(pg)['coins']==5000);pg.context.close()
    pg,errs=mk(b,base(coins=299,served=25));home(pg)
    ok('rank button disabled: not enough coins (299<300)',pg.locator('[data-rk]').is_disabled());pg.context.close()
    pg,errs=mk(b,base(coins=300,served=25));home(pg)
    pg.click('[data-rk]');pg.wait_for_timeout(200);a=st(pg)
    ok('Салон bought: rank 1, coins 0',a['rank']==1 and a['coins']==0)
    ok('card now offers Бутик (900, 60 clients)','Бутик' in pg.locator('.rankc').inner_text() and '900' in pg.locator('[data-rk]').inner_text())
    ok('sign in the room says Салон','Салон' in pg.inner_html('#room'))
    ok('bonus +6% shown','+6%' in pg.locator('.hbonus').inner_text())
    ok('no page errors (rank)',errs==[]);pg.context.close()
    pg,errs=mk(b,base(coins=100000,served=200,rank=2));home(pg)
    pg.click('[data-rk]');pg.wait_for_timeout(200)
    ok('rank 3 reached; no further button, says top rank',st(pg)['rank']==3 and pg.locator('[data-rk]').count()==0 and 'найвищий' in pg.locator('.rankc').inner_text());pg.context.close()
    s=base(grid=[{'c':0,'l':3}]+[None]*41,rank=1,orders=[{'name':'Дарина','need':[{'c':0,'l':3}]},{'name':'Оксана','need':[{'c':2,'l':2}]},{'name':'Єва','need':[{'c':4,'l':2}]}])
    pg,errs=mk(b,s);pg.locator('.ord').first.locator('.serve').click();pg.wait_for_timeout(200)
    ok('rank 1 pays round(12*1.06)=%d'%rnd(12*1.06),st(pg)['coins']==rnd(12*1.06));pg.context.close()
    s=base(grid=[{'c':0,'l':3}]+[None]*41,rank=3,home={k:3 for k in HK},orders=[{'name':'Дарина','need':[{'c':0,'l':3}]},{'name':'Оксана','need':[{'c':2,'l':2}]},{'name':'Єва','need':[{'c':4,'l':2}]}])
    pg,errs=mk(b,s);pg.locator('.ord').first.locator('.serve').click();pg.wait_for_timeout(200)
    ok('rank 3 + full decor pays round(12*1.56)=%d'%rnd(12*1.56),st(pg)['coins']==rnd(12*1.56));pg.context.close()
    for name,val in [('rank null',None),('rank -3',-3),('rank 99',99),('rank text','x'),('rank 2.7',2.7),('rank array',[1])]:
        s=base(rank=val)
        pg,errs=mk(b,s);a=st(pg)
        ok('repair: '+name,isinstance(a['rank'],int) and 0<=a['rank']<=3 and errs==[]);pg.context.close()
    s=base();pg,errs=mk(b,s);ok('legacy save has rank 0',st(pg)['rank']==0);pg.context.close()
    # ---------- нові ряди ----------
    pg,errs=mk(b,base(coins=1700));home(pg)
    ok('field card: 7 rows / 42 cells, add-row 400','7 рядів' in pg.locator('[data-rw]').locator('xpath=..').inner_text() and '400' in pg.locator('[data-rw]').inner_text())
    w7=pg.evaluate("document.getElementById('board').getBoundingClientRect().width")
    pg.click('[data-rw]');pg.wait_for_timeout(200)
    a=st(pg);ok('row 8 bought: 48 cells, coins 1300',len(a['grid'])==48 and a['coins']==1300)
    ok('next row costs 1200','1200' in pg.locator('[data-rw]').inner_text())
    pg.click('[data-rw]');pg.wait_for_timeout(200);a=st(pg)
    ok('row 9 bought: 54 cells, coins 100',len(a['grid'])==54 and a['coins']==100)
    ok('card now says 9 rows and has no button','9 рядів' in pg.locator('.hrow').nth(0).inner_text() or pg.locator('[data-rw]').count()==0)
    ok('no more row buttons at max',pg.locator('[data-rw]').count()==0)
    pg.click('#closeX');pg.wait_for_timeout(150)
    cw=pg.evaluate("(()=>{const r=document.getElementById('board').getBoundingClientRect(),c=document.querySelector('#board .cell').getBoundingClientRect();return [r.width,c.width,r.bottom,document.querySelector('.bar,nav,#bar')?document.querySelector('.bar,nav,#bar').getBoundingClientRect().top:9999]})()")
    ok('board has 54 cells and the cell is still >= 32px',pg.locator('#board .cell').count()==54 and cw[1]>=32)
    ok('board shrinks to fit (width 9 rows <= width 7 rows)',cw[0]<=w7+0.5)
    ok('board does not overlap the bottom bar',cw[2]<=cw[3]+0.5)
    ok('no page errors (rows)',errs==[]);pg.context.close()
    pg,errs=mk(b,base(coins=399));home(pg)
    ok('add row disabled with 399 coins',pg.locator('[data-rw]').is_disabled());pg.context.close()
    pg,errs=mk(b,base(coins=5000),320,568);home(pg)
    ok('small screen: row button disabled with explanation',pg.locator('[data-rw]').is_disabled() and 'замалими' in pg.locator('[data-rw]').locator('xpath=..').inner_text())
    pg.locator('[data-rw]').click(force=True);pg.wait_for_timeout(100)
    a=st(pg);ok('forced tap on small screen does nothing',len(a['grid'])==42 and a['coins']==5000);pg.context.close()
    # спавн потрапляє в нові ряди
    g=[{'c':10,'l':1}]+[{'c':1,'l':1}]*41+[None]*6
    pg,errs=mk(b,base(grid=g,coins=0))
    ok('48-cell save loads',pg.locator('#board .cell').count()==48 and errs==[])
    pg.locator('#board .cell').nth(0).click();pg.wait_for_timeout(200)
    a=st(pg);ok('chest spawns into the new row (index >= 42)',any(x for x in a['grid'][42:]) and sum(1 for x in a['grid'] if x)==43+ (1 if sum(1 for x in a['grid'][42:] if x)>1 else 0));pg.context.close()
    # перезавантаження та скидання
    pg,errs=mk(b,base(coins=400));home(pg);pg.click('[data-rw]');pg.wait_for_timeout(200)
    pg.reload();pg.wait_for_timeout(350);a=st(pg)
    ok('rows survive reload',len(a['grid'])==48 and pg.locator('#board .cell').count()==48)
    pg.click('#gear');pg.wait_for_timeout(150);pg.click('#rst');pg.click('#rst');pg.wait_for_timeout(250)
    a=st(pg);ok('new game resets rows and rank',len(a['grid'])==42 and a['rank']==0 and pg.locator('#board .cell').count()==42);pg.context.close()
    # некоректна довжина поля -> нова гра, без падіння
    for L in [43,41,60,0]:
        pg,errs=mk(b,base(grid=[None]*L));a=st(pg)
        ok('grid length %d is rejected safely (fresh 42-cell game)'%L,len(a['grid'])==42 and errs==[]);pg.context.close()
    # експорт/імпорт з 48 клітинками
    pg,errs=mk(b,base(grid=[{'c':0,'l':1}]+[None]*47,coins=77))
    pg.click('#gear');pg.wait_for_timeout(150)
    with pg.expect_download() as dl:pg.click('#exp')
    path=dl.value.path();data=open(path,encoding='utf-8').read()
    ok('export contains 48 cells',len(json.loads(data).get('state',json.loads(data))['grid'])==48)
    pg.context.close()
    b.close()
print('RESULT:','ALL OK' if all(res) else 'FAILURES');sys.exit(0 if all(res) else 1)
