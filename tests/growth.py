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
    # ---------- подарунки ----------
    pg,errs=mk(b,base(coins=100,cli={'Дарина':2},cliSeen={}))
    clients(pg,'Дарина')
    btn=pg.locator('[data-gf="Дарина"]')
    ok('gift button shows gift name and price 14+6*2=26','Закладка з вишивкою' in btn.inner_text() and '26' in btn.inner_text())
    btn.click();pg.wait_for_timeout(200)
    a=st(pg)
    ok('gift at 2 points -> 3 points, story prize +20 (100-26+20)',a['cli']['Дарина']==3 and a['coins']==94)
    ok('gift does not count as a served client',a['served']==30)
    ok('hearts: 1 of 3 and story 1 visible',pg.locator('.cl.open .hearts i.on').count()==1 and pg.locator('.cl.open .clb article.ch').count()==1)
    ok('price rose to 32 (14+6*3)','32' in pg.locator('[data-gf="Дарина"]').inner_text())
    ok('opened sheet marks story seen (no dot)',st(pg)['cliSeen'].get('Дарина')==1 and pg.locator('#dot').is_hidden())
    ok('message mentions new story','історія' in pg.locator('#st').inner_text())
    ok('no page errors (gift)',errs==[]);pg.context.close()
    pg,errs=mk(b,base(coins=25,cli={'Дарина':2}));clients(pg,'Дарина')
    ok('gift disabled when coins < price (25<26)',pg.locator('[data-gf="Дарина"]').is_disabled())
    pg.locator('[data-gf="Дарина"]').click(force=True);pg.wait_for_timeout(100)
    a=st(pg);ok('forced tap does nothing',a['coins']==25 and a['cli']['Дарина']==2);pg.context.close()
    pg,errs=mk(b,base(coins=1000,cli={'Єва':15},cliSeen={'Єва':3}));clients(pg,'Єва')
    ok('no gift button at max friendship',pg.locator('[data-gf]').count()==0 and 'Усі історії відкрито' in pg.locator('.clc').inner_text())
    pg.context.close()
    pg,errs=mk(b,base(coins=1000,cli={}));clients(pg,'Оксана')
    tot=0
    for i in range(15):
        pg.locator('[data-gf="Оксана"]').click();pg.wait_for_timeout(40)
    a=st(pg);spent=1000-a['coins']+20+30+50
    ok('15 gifts reach max (15 points) and the total cost is 14*15+6*105 = 840',a['cli']['Оксана']==15 and spent==840 and pg.locator('[data-gf]').count()==0)
    pg.context.close()
    # ---------- ступені ательє ----------
    pg,errs=mk(b,base(coins=5000,served=10));home(pg)
    ok('starts as Лавка with sign',pg.locator('.rankc b').inner_text()=='Лавка' and 'Лавка' in pg.inner_html('#room'))
    ok('rank button disabled: not enough clients','Потрібно 20 клієнтів (ще 10)' in pg.locator('.rankc').inner_text() and pg.locator('[data-rk]').is_disabled())
    pg.locator('[data-rk]').click(force=True);ok('forced tap does nothing',st(pg)['rank']==0 and st(pg)['coins']==5000);pg.context.close()
    pg,errs=mk(b,base(coins=599,served=25));home(pg)
    ok('rank button disabled: not enough coins (599<600)',pg.locator('[data-rk]').is_disabled());pg.context.close()
    pg,errs=mk(b,base(coins=600,served=25));home(pg)
    pg.click('[data-rk]');pg.wait_for_timeout(200);a=st(pg)
    ok('Салон bought: rank 1, coins 0',a['rank']==1 and a['coins']==0)
    ok('card now offers Бутик (2200, 60 clients)','Бутик' in pg.locator('.rankc').inner_text() and '2200' in pg.locator('[data-rk]').inner_text())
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
    # ---------- комора ----------
    PR=[80,110,150,200,260,330,420,520,640,780,940,1100]
    def opn(pg):pg.click('#stash');pg.wait_for_timeout(150)
    def item(c=1,l=1):return {'c':c,'l':l}
    pg,errs=mk(b,base(coins=100))
    ok('board has 42 cells and cells are big (>=48px)',pg.locator('#board .cell').count()==42 and pg.evaluate("document.querySelector('#board .cell').getBoundingClientRect().width")>=48)
    ok('stash button says Комора with no cells',pg.locator('#stash').inner_text().strip()=='Комора')
    opn(pg)
    ok('sheet title Комора, 12 slots, one buy slot at 80',pg.locator('.sh h2').inner_text()=='Комора' and pg.locator('.sgrid .sc').count()==12 and pg.locator('[data-sb]').count()==1 and '80' in pg.locator('[data-sb]').inner_text())
    pg.click('[data-sb]');pg.wait_for_timeout(200);a=st(pg)
    ok('buy cell 1: sn 1, coins 20',a['sn']==1 and a['coins']==20 and len(a['stash'])==12)
    ok('next cell costs 110 and is disabled with 20 coins','110' in pg.locator('[data-sb]').inner_text() and pg.locator('[data-sb]').is_disabled())
    pg.locator('[data-sb]').click(force=True);pg.wait_for_timeout(100);a=st(pg)
    ok('forced tap on disabled buy does nothing',a['sn']==1 and a['coins']==20)
    ok('button label updates to Комора 0/1',pg.locator('#stash').inner_text().strip()=='Комора 0/1')
    ok('no page errors (stash buy)',errs==[]);pg.context.close()
    # усі ціни по черзі
    pg,errs=mk(b,base(coins=10000));opn(pg);prices=[]
    for k in range(12):
        prices.append(int(''.join(ch for ch in pg.locator('[data-sb]').inner_text() if ch.isdigit())));pg.click('[data-sb]');pg.wait_for_timeout(120)
    a=st(pg)
    ok('price ladder is %s'%PR,prices==PR)
    ok('all 12 bought, coins 10000-5530=4470',a['sn']==12 and a['coins']==4470 and pg.locator('[data-sb]').count()==0)
    ok('label Комора 0/12',pg.locator('#stash').inner_text().strip()=='Комора 0/12');pg.context.close()
    # сховати / повернути
    g=[None]*42;g[5]=item(1,2);g[9]=item(10,1)
    pg,errs=mk(b,base(grid=g,sn=2,stash=[None]*12))
    free0=pg.inner_text('#free')
    pg.locator('#board .cell').nth(5).click();pg.wait_for_timeout(100)
    opn(pg)
    ok('selected item named in the hint, empty cells glow',pg.locator('.sinfo').inner_text().startswith('Вибрано') and pg.locator('.sc.ready').count()==2)
    pg.locator('[data-sc="1"]').click();pg.wait_for_timeout(200);a=st(pg)
    ok('item moved from board 5 into stash cell 1',a['grid'][5] is None and a['stash'][1]=={'c':1,'l':2} and a['stash'][0] is None)
    ok('label Комора 1/2 and free +1',pg.locator('#stash').inner_text().strip()=='Комора 1/2' and pg.inner_text('#free')!=free0)
    ok('stash cell shows the item',pg.locator('.sc.has .item').count()==1)
    pg.locator('[data-sc="1"]').click();pg.wait_for_timeout(200);a=st(pg)
    ok('tap on stored item returns it to the first free board cell',a['stash'][1] is None and a['grid'][0]=={'c':1,'l':2} and sum(1 for x in a['grid'] if x and x['c']!=17)==2)
    # скриня теж ховається
    pg.click('#closeX');pg.locator('#board .cell').nth(9).click();pg.wait_for_timeout(100)
    sel=pg.evaluate("document.querySelector('#board .cell.sel')!==null")
    opn(pg);pg.locator('[data-sc="0"]').click();pg.wait_for_timeout(200);a=st(pg)
    ok('a chest can be stored too (if it stayed selected) or nothing is lost',(a['stash'][0]=={'c':10,'l':1} and a['grid'][9] is None) or (a['stash'][0] is None and a['grid'][9]=={'c':10,'l':1}))
    ok('no page errors (store/return)',errs==[]);pg.context.close()
    # без вибору
    g=[None]*42;g[5]=item(1,2)
    pg,errs=mk(b,base(grid=g,sn=1,stash=[None]*12));opn(pg)
    pg.locator('[data-sc="0"]').click();pg.wait_for_timeout(150);a=st(pg)
    ok('empty cell with nothing selected: no change + hint',a['stash'][0] is None and a['grid'][5]=={'c':1,'l':2} and 'Спершу обери' in pg.locator('.sinfo').inner_text());pg.context.close()
    # поле повне
    g=[item(i%4,1) for i in range(42)]
    st0=[item(1,3)]+[None]*11
    pg,errs=mk(b,base(grid=g,sn=1,stash=st0));opn(pg)
    pg.locator('[data-sc="0"]').click();pg.wait_for_timeout(150);a=st(pg)
    ok('board full: item stays in stash and a note explains',a['stash'][0]=={'c':1,'l':3} and 'немає вільного місця' in pg.locator('.sinfo').inner_text());pg.context.close()
    # предмети в коморі не рахуються для замовлень
    g=[None]*42
    pg,errs=mk(b,base(grid=g,sn=1,stash=[item(0,2)]+[None]*11,orders=[{'name':'Дарина','need':[{'c':0,'l':2}]},{'name':'Оксана','need':[{'c':2,'l':2}]},{'name':'Єва','need':[{'c':4,'l':2}]}]))
    ok('stash item does not enable serving',pg.locator('.serve:not([disabled])').count()==0);pg.context.close()
    # перезавантаження і скидання
    g=[None]*42;g[3]=item(1,2)
    pg,errs=mk(b,base(grid=g,sn=3,stash=[None]*12,coins=0))
    pg.locator('#board .cell').nth(3).click();pg.wait_for_timeout(100);opn(pg);pg.locator('[data-sc="2"]').click();pg.wait_for_timeout(200)
    pg.reload();pg.wait_for_timeout(350);a=st(pg)
    ok('stash survives reload',a['sn']==3 and a['stash'][2]=={'c':1,'l':2} and pg.locator('#stash').inner_text().strip()=='Комора 1/3')
    pg.click('#gear');pg.wait_for_timeout(150);pg.click('#rst');pg.click('#rst');pg.wait_for_timeout(250);a=st(pg)
    ok('new game resets stash',a['sn']==0 and a['stash']==[None]*12 and len(a['grid'])==42 and pg.locator('#stash').inner_text().strip()=='Комора');pg.context.close()
    # досягнення «Комора»
    pg,errs=mk(b,base(coins=1000,ach={**MAXED,'stash':0},achSeen={**MAXED,'stash':0}));opn(pg)
    pg.click('[data-sb]');pg.wait_for_timeout(150);pg.click('[data-sb]');pg.wait_for_timeout(250);a=st(pg)
    ok('2 cells -> achievement tier 1 (+20): 1000-80-110+20',a['ach']['stash']==1 and a['coins']==830);pg.context.close()
    # ремонт
    for name,sn,sg in [('sn text','x',[item()]*12),('sn -5',-5,[item()]*12),('sn 99',99,[item()]*12),('sn 2.5',2.5,[item()]*12),('stash not array',3,'zzz'),('stash null',3,None),('stash junk',3,[7,'a',{'c':999,'l':1},{'c':1,'l':99},{'c':1},None,[],item(),item(),item(),item(),item(),item(),item(),item()]),('stash short',4,[item()])]:
        pg,errs=mk(b,base(sn=sn,stash=sg));a=st(pg)
        okk=isinstance(a['sn'],int) and 0<=a['sn']<=12 and isinstance(a['stash'],list) and len(a['stash'])==12 and all(x is None or (isinstance(x,dict) and set(x)=={'c','l'}) for x in a['stash']) and all(x is None for x in a['stash'][a['sn']:])
        ok('repair: '+name,okk and errs==[]);pg.context.close()
    pg,errs=mk(b,base());a=st(pg);ok('legacy save without stash gets sn 0 and 12 empty slots',a['sn']==0 and a['stash']==[None]*12);pg.context.close()
    # міграція з v24/v25 (48/54 клітинок)
    g=[item(1,1)]*40+[None,None]+[item(2,2),item(3,1),None,None,None,None]
    pg,errs=mk(b,base(grid=g,coins=10));a=st(pg)
    ok('migration 48: board trimmed to 42 and refund 400',len(a['grid'])==42 and a['coins']==410)
    ok('migration 48: both extra items found a free board cell, none lost',sum(1 for x in a['grid'] if x)==42 and a['sn']==0 and not any(a['stash']))
    ok('migration: no errors and 42 cells drawn',errs==[] and pg.locator('#board .cell').count()==42);pg.context.close()
    g=[item(1,1)]*42+[item(2,2),item(3,1),item(4,3),None,None,None,None,None,None,None,None,None]
    pg,errs=mk(b,base(grid=g,coins=0));a=st(pg)
    ok('migration 54 with full board: refund 1600, 3 items moved to stash with 3 new cells',len(a['grid'])==42 and a['coins']==1600+0 and a['sn']==3 and sum(1 for x in a['stash'] if x)==3)
    ok('migration keeps every item (board 42 + stash 3)',sum(1 for x in a['grid'] if x)==42 and {(x['c'],x['l']) for x in a['stash'] if x}=={(2,2),(3,1),(4,3)});pg.context.close()
    g=[None]*42+[None]*6
    pg,errs=mk(b,base(grid=g,coins=5));a=st(pg)
    ok('migration 48 with empty extra row: just refund',len(a['grid'])==42 and a['coins']==405 and a['sn']==0);pg.context.close()
    # некоректна довжина поля -> нова гра, без падіння
    for L in [43,41,60,0]:
        pg,errs=mk(b,base(grid=[None]*L));a=st(pg)
        ok('grid length %d is rejected safely (fresh 42-cell game)'%L,len(a['grid'])==42 and errs==[]);pg.context.close()
    # розкладка
    for (w,h) in [(320,568),(360,640),(393,727),(412,915)]:
        pg,errs=mk(b,base(sn=5,stash=[item(1,2),None,item(10,1),None,None]+[None]*7,coins=500),w,h)
        sw=pg.evaluate("document.documentElement.scrollWidth")
        r=pg.evaluate("(()=>{const b=document.getElementById('stash').getBoundingClientRect();return [b.left,b.right,b.height]})()")
        ok('%dx%d: stash button inside the screen and tappable (h>=28), no horizontal scroll'%(w,h),r[0]>=0 and r[1]<=w and r[2]>=28 and sw<=w)
        opn(pg)
        r=pg.evaluate("(()=>{const s=document.querySelector('.sheet').getBoundingClientRect(),g=document.querySelector('.sgrid').getBoundingClientRect();return [s.left,s.right,g.left,g.right,document.documentElement.scrollWidth]})()")
        ok('%dx%d: stash sheet fits and grid inside sheet'%(w,h),r[2]>=r[0]-0.5 and r[3]<=r[1]+0.5 and r[4]<=w and errs==[]);pg.context.close()
    # експорт
    pg,errs=mk(b,base(sn=2,stash=[item(0,1),None]+[None]*10,coins=77))
    pg.click('#gear');pg.wait_for_timeout(150)
    with pg.expect_download() as dl:pg.click('#exp')
    path=dl.value.path();data=json.loads(open(path,encoding='utf-8').read());stt=data.get('state',data)
    ok('export contains stash',stt['sn']==2 and stt['stash'][0]=={'c':0,'l':1} and len(stt['grid'])==42)
    pg.context.close()
    b.close()
print('RESULT:','ALL OK' if all(res) else 'FAILURES');sys.exit(0 if all(res) else 1)
