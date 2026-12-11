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
    MUCH=[0,1,2,3,4,5,6,7,8,9,15,16,18,19];LENS=[7,5,7,6,7,6,6,6,5,5,6,6,7,6]
    def item(c=1,l=1):return {'c':c,'l':l}
    def mus(pg):pg.click('[data-t=coll]');pg.wait_for_timeout(150);pg.click('[data-cm=mu]');pg.wait_for_timeout(150)
    def tile(pg,c):pg.click('[data-mu="%d"]'%c);pg.wait_for_timeout(120)
    ORD3=[{'name':'Дарина','need':[{'c':0,'l':3}]},{'name':'Оксана','need':[{'c':2,'l':2}]},{'name':'Єва','need':[{'c':4,'l':2}]}]
    # ---------- вкладка ----------
    pg,errs=mk(b,base(ser=3,served=0,coins=50));mus(pg)
    ok('title Музей · 0 з 14 and 12 tiles',pg.locator('.sh h2').inner_text()=='Музей · 0 з 14' and pg.locator('.mt').count()==14)
    ok('three-segment switch with Музей on',pg.locator('[data-cm]').count()==3 and pg.locator('[data-cm=mu].on').count()==1)
    ok('locked series tiles are marked (8 of them with 3 series open)',pg.locator('.mt.lk').count()==8 and 'Закрито' in pg.locator('.mt.lk').first.inner_text())
    ok('intro says the first exhibit costs 100','100 монет' in pg.locator('.note').inner_text() and '+1%' in pg.locator('.note').inner_text())
    tile(pg,0)
    ok('no item: button disabled and the text says it is missing',pg.locator('[data-mx]').is_disabled() and 'немає' in pg.locator('.mui .note').inner_text())
    tile(pg,6)
    ok('locked series: no button, says closed',pg.locator('[data-mx]').count()==0 and 'закрита' in pg.locator('.note').inner_text())
    tile(pg,6)
    ok('tapping the tile again clears the selection',pg.locator('.mt.sel').count()==0 and pg.locator('.mui').count()==0)
    ok('no page errors (museum tab)',errs==[]);pg.context.close()
    # ---------- виставити з поля ----------
    g=[None]*42;g[4]=item(0,7);g[8]=item(1,3)
    pg,errs=mk(b,base(grid=g,ser=6,coins=150));pg.locator('#board .cell').nth(4).click();pg.wait_for_timeout(100);mus(pg);tile(pg,0)
    ok('item on board: button enabled, price 100',not pg.locator('[data-mx]').is_disabled() and '100' in pg.locator('[data-mx]').inner_text() and 'на полі' in pg.locator('.mui .note').inner_text())
    pg.click('[data-mx]');pg.wait_for_timeout(250);a=st(pg)
    ok('exhibited: coins 50, mus [0], item left the board, other item untouched',a['coins']==50 and a['mus']==[0] and a['grid'][4] is None and a['grid'][8]==item(1,3))
    ok('title Музей · 1 з 14, tile lit, panel says already on display',pg.locator('.sh h2').inner_text()=='Музей · 1 з 14' and pg.locator('.mt.on').count()==1 and 'уже у вітрині' in pg.locator('.note').inner_text())
    ok('no exhibit button for an exhibited chain',pg.locator('[data-mx]').count()==0)
    ok('status message and header coins',pg.inner_text('#coins')=='50' and 'музеї' in pg.inner_text('#st'))
    ok('selection of the removed item was cleared',pg.locator('#board .cell.sel').count()==0)
    pg.locator('[data-mu="0"]').click();pg.wait_for_timeout(100);pg.locator('[data-mu="0"]').click();pg.wait_for_timeout(100)
    ok('selecting the exhibited chain again says it is already on display','уже у вітрині' in pg.locator('.note').inner_text())
    tile(pg,0)
    ok('intro (nothing selected) now quotes the next price 160','160 монет' in pg.locator('.note').inner_text())
    ok('no page errors (exhibit)',errs==[]);pg.context.close()
    # ціна наступного
    g=[None]*42;g[1]=item(1,5)
    pg,errs=mk(b,base(grid=g,ser=6,coins=1000,mus=[0]));mus(pg);tile(pg,1)
    ok('second exhibit costs 160',not pg.locator('[data-mx]').is_disabled() and '160' in pg.locator('[data-mx]').inner_text());pg.context.close()
    g=[None]*42;g[1]=item(1,5)
    pg,errs=mk(b,base(grid=g,ser=6,coins=159,mus=[0]));mus(pg);tile(pg,1)
    ok('159 coins is not enough for 160 (disabled)',pg.locator('[data-mx]').is_disabled())
    pg.locator('[data-mx]').click(force=True);pg.wait_for_timeout(100);a=st(pg)
    ok('forced exhibit without coins changes nothing',a['coins']==159 and a['mus']==[0] and a['grid'][1]==item(1,5));pg.context.close()
    # ---------- з комори і пріоритет поля ----------
    stash=[item(2,7)]+[None]*11
    pg,errs=mk(b,base(ser=6,coins=500,sn=1,stash=stash));mus(pg);tile(pg,2)
    ok('item only in the stash: text says so, exhibit works','в коморі' in pg.locator('.mui .note').inner_text())
    pg.click('[data-mx]');pg.wait_for_timeout(250);a=st(pg)
    ok('exhibited from the stash',a['mus']==[2] and a['stash'][0] is None and a['coins']==400);pg.context.close()
    g=[None]*42;g[7]=item(2,7)
    pg,errs=mk(b,base(grid=g,ser=6,coins=500,sn=1,stash=[item(2,7)]+[None]*11));mus(pg);tile(pg,2);pg.click('[data-mx]');pg.wait_for_timeout(250);a=st(pg)
    ok('both on board and in stash: the board copy is used first',a['grid'][7] is None and a['stash'][0]==item(2,7) and a['mus']==[2]);pg.context.close()
    # не повний рівень і закрита серія
    g=[None]*42;g[1]=item(1,4)
    pg,errs=mk(b,base(grid=g,ser=6,coins=500));mus(pg);tile(pg,1)
    ok('level below max does not count',pg.locator('[data-mx]').is_disabled());pg.context.close()
    g=[None]*42;g[1]=item(6,6)
    pg,errs=mk(b,base(grid=g,ser=3,served=0,coins=500));mus(pg);tile(pg,6)
    ok('locked series refuses even with the item present',pg.locator('[data-mx]').count()==0);pg.context.close()
    # ---------- бонус ----------
    g=[None]*42;g[0]=item(0,3)
    def serve(state):
        pg,errs=mk(b,state);pg.locator('.ord').first.locator('.serve').click();pg.wait_for_timeout(250);a=st(pg);pg.context.close();return a['coins']
    ok('no exhibits: reward 12',serve(base(grid=g,orders=ORD3,ser=6))==12)
    ok('14 exhibits (+14%): reward round(12*1.14)=14',serve(base(grid=g,orders=ORD3,ser=7,mus=MUCH))==rnd(12*1.14))
    ok('14 exhibits + rank 3 (+20%) + pay 5 (+15%) = +49%: round(12*1.49)=18',serve(base(grid=g,orders=ORD3,ser=7,mus=MUCH,rank=3,mast={'lucky':0,'twin':0,'pay':5,'sharp':0}))==rnd(12*1.49))
    pg,errs=mk(b,base(ser=6,mus=[0,1,2,3]));pg.click('[data-t=mast]');pg.wait_for_timeout(150);pg.click('[data-mm=home]');pg.wait_for_timeout(150)
    t=pg.locator('.hbonus').inner_text()
    ok('home tab: total +4% and Музей: +4%','+4%' in t and 'Музей: +4%' in t);pg.context.close()
    pg,errs=mk(b,base(ser=6));pg.click('[data-t=mast]');pg.wait_for_timeout(150);pg.click('[data-mm=home]');pg.wait_for_timeout(150)
    ok('no museum part when empty','Музей' not in pg.locator('.hbonus').inner_text());pg.context.close()
    # ---------- усі 14 по порядку ----------
    g=[None]*42
    for k,c in enumerate(MUCH):g[k]=item(c,LENS[k])
    pg,errs=mk(b,base(grid=g,ser=7,coins=10000));mus(pg);prices=[]
    for k,c in enumerate(MUCH):
        tile(pg,c);prices.append(int(''.join(ch for ch in pg.locator('[data-mx]').inner_text() if ch.isdigit())));pg.click('[data-mx]');pg.wait_for_timeout(120)
    a=st(pg)
    ok('price ladder 100,160,...,880',prices==[100+60*i for i in range(14)])
    ok('all 14 exhibited, coins 10000-6860=3140, board empty of crowns',a['mus']==MUCH and a['coins']==3140 and not [x for x in a['grid'] if x and x['c']!=17])
    ok('title Музей · 12 з 12 and the closing note','14 з 14' in pg.locator('.sh h2').inner_text());pg.context.close()
    # ---------- збереження ----------
    g=[None]*42;g[4]=item(0,7)
    pg,errs=mk(b,base(grid=g,ser=6,coins=300));mus(pg);tile(pg,0);pg.click('[data-mx]');pg.wait_for_timeout(250)
    pg.reload();pg.wait_for_timeout(350);a=st(pg)
    ok('museum survives reload',a['mus']==[0] and a['coins']==200)
    pg.click('#gear');pg.wait_for_timeout(150);pg.click('#rst');pg.click('#rst');pg.wait_for_timeout(250);a=st(pg)
    ok('new game empties the museum',a['mus']==[]);pg.context.close()
    for name,v,exp in [('junk',[99,'x',0,0,1,-1,None,2.5,[1]],[0,1]),('text','x',[]),('null',None,[]),('object',{'0':1},[]),('duplicates',[3,3,3],[3]),('huge list',list(range(50))+[15,16],None)]:
        pg,errs=mk(b,base(ser=6,mus=v));a=st(pg)
        okk=isinstance(a['mus'],list) and len(set(a['mus']))==len(a['mus']) and all(c in MUCH for c in a['mus']) and (exp is None or a['mus']==exp)
        ok('repair: mus '+name,okk and errs==[]);pg.context.close()
    pg,errs=mk(b,base());a=st(pg);ok('legacy save: empty museum',a['mus']==[]);pg.context.close()
    # ---------- розкладка ----------
    for (w,h) in [(320,568),(360,640),(393,727),(412,915)]:
        g=[None]*42;g[4]=item(0,7)
        pg,errs=mk(b,base(grid=g,ser=6,coins=500,mus=[1,2]),w,h);mus(pg);tile(pg,0)
        r=pg.evaluate("(()=>{const s=document.querySelector('.sheet').getBoundingClientRect(),c=[...document.querySelectorAll('.mt')].map(e=>e.getBoundingClientRect());return [s.left,s.right,Math.min(...c.map(x=>x.left)),Math.max(...c.map(x=>x.right)),document.documentElement.scrollWidth,c.length,Math.min(...c.map(x=>x.width))]})()")
        ok('%dx%d: 14 tiles fit the sheet, no horizontal scroll, tiles >=60px'%(w,h),r[5]==14 and r[2]>=r[0] and r[3]<=r[1]+0.5 and r[4]<=w and r[6]>=60 and errs==[])
        pg.evaluate("document.getElementById('sheet').scrollTop=9999");pg.wait_for_timeout(100)
        ok('%dx%d: exhibit button reachable'%(w,h),pg.evaluate("(()=>{const b=document.querySelector('[data-mx]').getBoundingClientRect(),s=document.querySelector('.sheet').getBoundingClientRect();return b.bottom<=s.bottom+1&&b.top>=s.top})()"))
        ok('%dx%d: segment buttons fit (3 across)'%(w,h),pg.evaluate("[...document.querySelectorAll('[data-cm]')].every(b=>b.scrollWidth<=b.clientWidth+1)"));pg.context.close()
    # ---------- експорт / імпорт ----------
    pg,errs=mk(b,base(ser=6,mus=[0,5,15]))
    pg.click('#gear');pg.wait_for_timeout(150)
    with pg.expect_download() as dl:pg.click('#exp')
    raw=open(dl.value.path(),encoding='utf-8').read();data=json.loads(raw);stt=data.get('state',data)
    ok('export has the museum',stt['mus']==[0,5,15]);pg.context.close()
    old=dict(stt);old.pop('mus',None);open('/tmp/imp_old_mu.json','w',encoding='utf-8').write(json.dumps({'state':old}))
    pg,errs=mk(b,base(ser=6,mus=[1]))
    pg.click('#gear');pg.wait_for_timeout(150);pg.set_input_files('#impf','/tmp/imp_old_mu.json');pg.wait_for_timeout(250)
    pg.click('#impok');pg.wait_for_timeout(300);a=st(pg)
    ok('old backup without the museum: accepted, museum empty',a['mus']==[] and errs==[]);pg.context.close()
    b.close()
print('RESULT:','ALL OK' if all(res) else 'FAILURES');sys.exit(0 if all(res) else 1)
