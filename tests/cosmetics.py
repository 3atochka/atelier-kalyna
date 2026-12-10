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
    TP=[0,600,600,900,1500,2500];PP=[1200,1800,2500]
    CAT,PARROT,DOG='#b9b4a8','#3fb27a','#ecd7b8'
    def look(pg):pg.click('[data-t=mast]');pg.wait_for_timeout(150);pg.click('[data-mm=look]');pg.wait_for_timeout(200)
    def th(pg):return pg.evaluate("document.getElementById('board').dataset.th")
    def room(pg):return pg.inner_html('#room')
    ORD3=[{'name':'Дарина','need':[{'c':0,'l':3}]},{'name':'Оксана','need':[{'c':2,'l':2}]},{'name':'Єва','need':[{'c':4,'l':2}]}]
    # ---------- вкладка ----------
    pg,errs=mk(b,base(coins=100,ser=6));look(pg)
    ok('switch has 4 buttons, Вигляд on',pg.locator('[data-mm]').count()==4 and pg.locator('[data-mm=look].on').count()==1)
    ok('room picture present, 6 theme cards, 4 pet cards',pg.locator('svg#room').count()==1 and pg.locator('[data-tk]').count()==6 and pg.locator('[data-pk]').count()==4)
    ok('default theme is on, others cost %s'%TP[1:],pg.locator('[data-tk="0"]').is_disabled() and 'Обрано' in pg.locator('[data-tk="0"]').inner_text() and [int(''.join(c for c in pg.locator('[data-tk="%d"]'%i).inner_text() if c.isdigit())) for i in range(1,6)]==TP[1:])
    ok('pets cost %s, no pet is selected'%PP,[int(''.join(c for c in pg.locator('[data-pk="%d"]'%i).inner_text() if c.isdigit())) for i in range(3)]==PP and 'Обрано' in pg.locator('[data-pk="-1"]').inner_text())
    ok('all paid buttons disabled with 100 coins',all(pg.locator('[data-tk="%d"]'%i).is_disabled() for i in range(1,6)) and all(pg.locator('[data-pk="%d"]'%i).is_disabled() for i in range(3)))
    ok('board theme attribute is 0',th(pg)=='0')
    pg.locator('[data-tk="3"]').click(force=True);pg.locator('[data-pk="1"]').click(force=True);pg.wait_for_timeout(100);a=st(pg)
    ok('forced buys without coins change nothing',a['coins']==100 and a['cos']=={'own':[0],'th':0,'pown':[],'pet':-1});pg.context.close()
    # ---------- теми ----------
    pg,errs=mk(b,base(coins=5000,ser=6));look(pg)
    pg.click('[data-tk="1"]');pg.wait_for_timeout(200);a=st(pg)
    ok('buy Лаванда: coins 4400, owned, selected, board attribute 1',a['coins']==4400 and a['cos']['own']==[0,1] and a['cos']['th']==1 and th(pg)=='1')
    ok('card now says Обрано and Класика offers Обрати','Обрано' in pg.locator('[data-tk="1"]').inner_text() and 'Обрати' in pg.locator('[data-tk="0"]').inner_text())
    pg.click('[data-tk="0"]');pg.wait_for_timeout(150);a=st(pg)
    ok('switching back to Класика is free',a['coins']==4400 and a['cos']['th']==0 and th(pg)=='0')
    pg.click('[data-tk="1"]');pg.wait_for_timeout(150);a=st(pg)
    ok('switching to an owned theme is free',a['coins']==4400 and a['cos']['th']==1 and a['cos']['own']==[0,1])
    for i in (2,3,4):pg.click('[data-tk="%d"]'%i);pg.wait_for_timeout(100)
    a=st(pg)
    ok('buy 2,3,4: coins 4400-600-900-1500=1400',a['cos']['own']==[0,1,2,3,4] and a['cos']['th']==4 and a['coins']==4400-600-900-1500 and th(pg)=='4')
    ok('Золота шахівниця stays unaffordable (2500>1400)',pg.locator('[data-tk="5"]').is_disabled());pg.context.close()
    # ---------- улюбленці ----------
    pg,errs=mk(b,base(coins=6000,ser=6));look(pg)
    ok('no pet drawn initially',CAT not in room(pg) and PARROT not in room(pg) and DOG not in room(pg))
    pg.click('[data-pk="0"]');pg.wait_for_timeout(200);a=st(pg)
    ok('buy Кішка: coins 4800, pet 0, only the cat is drawn',a['coins']==4800 and a['cos']['pown']==[0] and a['cos']['pet']==0 and CAT in room(pg) and PARROT not in room(pg) and DOG not in room(pg))
    ok('status message names the pet','Кішка' in pg.inner_text('#st'))
    pg.click('[data-pk="1"]');pg.wait_for_timeout(200);a=st(pg)
    ok('buy Папуга: coins 3000, parrot replaces the cat',a['coins']==3000 and a['cos']['pet']==1 and PARROT in room(pg) and CAT not in room(pg))
    pg.click('[data-pk="2"]');pg.wait_for_timeout(200);a=st(pg)
    ok('buy Песик: coins 500, dog drawn',a['coins']==500 and a['cos']['pet']==2 and DOG in room(pg))
    pg.click('[data-pk="0"]');pg.wait_for_timeout(150);a=st(pg)
    ok('switching to an owned pet is free',a['coins']==500 and a['cos']['pet']==0 and CAT in room(pg))
    pg.click('[data-pk="-1"]');pg.wait_for_timeout(150);a=st(pg)
    ok('Без улюбленця removes the pet, nothing is lost',a['cos']['pet']==-1 and a['cos']['pown']==[0,1,2] and CAT not in room(pg) and DOG not in room(pg))
    pg.click('#closeX');pg.wait_for_timeout(150);pg.click('[data-t=mast]');pg.wait_for_timeout(150);pg.click('[data-mm=home]');pg.wait_for_timeout(150)
    ok('Ательє tab shows the same room without a pet',pg.locator('svg#room').count()==1 and CAT not in room(pg))
    pg.click('[data-mm=look]');pg.wait_for_timeout(100);pg.click('[data-pk="2"]');pg.wait_for_timeout(100);pg.click('[data-mm=home]');pg.wait_for_timeout(150)
    ok('Ательє tab draws the selected pet',DOG in room(pg) and errs==[]);pg.context.close()
    # ---------- без впливу на гру ----------
    g=[item for item in [{'c':0,'l':3}]]+[None]*41
    pg,errs=mk(b,base(grid=g,orders=ORD3,ser=6,cos={'own':[0,1,2,3,4,5],'th':5,'pown':[0,1,2],'pet':2}))
    pg.locator('.ord').first.locator('.serve').click();pg.wait_for_timeout(250);a=st(pg)
    ok('cosmetics do not change rewards (12) and the game works',a['coins']==12 and a['served']==31 and errs==[]);pg.context.close()
    # ---------- збереження ----------
    pg,errs=mk(b,base(coins=3000,ser=6));look(pg);pg.click('[data-tk="4"]');pg.wait_for_timeout(150);pg.click('[data-pk="0"]');pg.wait_for_timeout(150)
    pg.reload();pg.wait_for_timeout(350);a=st(pg)
    ok('theme and pet survive reload',a['cos']=={'own':[0,4],'th':4,'pown':[0],'pet':0} and th(pg)=='4' and a['coins']==300)
    pg.click('#gear');pg.wait_for_timeout(150);pg.click('#rst');pg.click('#rst');pg.wait_for_timeout(250);a=st(pg)
    ok('new game resets cosmetics and the board theme',a['cos']=={'own':[0],'th':0,'pown':[],'pet':-1} and th(pg)=='0');pg.context.close()
    cases=[('junk own',{'own':[99,'x',0,2,2,-1,1.5,None],'th':2,'pown':[0,0,7,'a'],'pet':0},{'own':[0,2],'th':2,'pown':[0],'pet':0}),
           ('th not owned',{'own':[0],'th':3,'pown':[],'pet':-1},{'own':[0],'th':0,'pown':[],'pet':-1}),
           ('pet not owned',{'own':[0],'th':0,'pown':[1],'pet':2},{'own':[0],'th':0,'pown':[1],'pet':-1}),
           ('pet text',{'own':[0],'th':'x','pown':[],'pet':'cat'},{'own':[0],'th':0,'pown':[],'pet':-1}),
           ('own missing zero',{'own':[2],'th':2,'pown':[],'pet':-1},{'own':[0,2],'th':2,'pown':[],'pet':-1}),
           ('cos text','x',{'own':[0],'th':0,'pown':[],'pet':-1}),
           ('cos null',None,{'own':[0],'th':0,'pown':[],'pet':-1}),
           ('cos array',[1,2],{'own':[0],'th':0,'pown':[],'pet':-1}),
           ('lists are not arrays',{'own':'123','th':1,'pown':{'0':1},'pet':0},{'own':[0],'th':0,'pown':[],'pet':-1})]
    for name,v,exp in cases:
        pg,errs=mk(b,base(cos=v,ser=6));a=st(pg)
        ok('repair: cos '+name,a['cos']==exp and th(pg)==str(exp['th']) and errs==[]);pg.context.close()
    pg,errs=mk(b,base());a=st(pg);ok('legacy save: default cosmetics',a['cos']=={'own':[0],'th':0,'pown':[],'pet':-1});pg.context.close()
    # ---------- розкладка ----------
    for (w,h) in [(320,568),(360,640),(393,727),(412,915)]:
        pg,errs=mk(b,base(coins=9000,ser=6,cos={'own':[0,4],'th':4,'pown':[1],'pet':1}),w,h)
        w4=pg.evaluate("document.querySelector('#board .cell').getBoundingClientRect().width")
        pg.evaluate("document.getElementById('board').dataset.th='0'")
        w0=pg.evaluate("document.querySelector('#board .cell').getBoundingClientRect().width")
        ok('%dx%d: theme does not change the cell size (%.1f vs %.1f)'%(w,h,w4,w0),abs(w4-w0)<0.01)
        look(pg)
        r=pg.evaluate("(()=>{const s=document.querySelector('.sheet').getBoundingClientRect(),c=[...document.querySelectorAll('.lk')].map(e=>e.getBoundingClientRect());return [s.left,s.right,Math.min(...c.map(x=>x.left)),Math.max(...c.map(x=>x.right)),document.documentElement.scrollWidth,c.length,Math.min(...c.map(x=>x.width))]})()")
        ok('%dx%d: 10 cosmetic cards fit, no horizontal scroll, cards >=120px'%(w,h),r[5]==10 and r[2]>=r[0] and r[3]<=r[1]+0.5 and r[4]<=w and r[6]>=120 and errs==[])
        ok('%dx%d: 4 segment buttons fit'%(w,h),pg.evaluate("[...document.querySelectorAll('[data-mm]')].every(b=>b.scrollWidth<=b.clientWidth+1)"))
        ok('%dx%d: card buttons texts fit'%(w,h),pg.evaluate("[...document.querySelectorAll('.lk .buy')].every(b=>b.scrollWidth<=b.clientWidth+1)"));pg.context.close()
    # ---------- експорт / імпорт ----------
    pg,errs=mk(b,base(ser=6,cos={'own':[0,2,5],'th':5,'pown':[1],'pet':1}))
    pg.click('#gear');pg.wait_for_timeout(150)
    with pg.expect_download() as dl:pg.click('#exp')
    raw=open(dl.value.path(),encoding='utf-8').read();data=json.loads(raw);stt=data.get('state',data)
    ok('export has cosmetics',stt['cos']=={'own':[0,2,5],'th':5,'pown':[1],'pet':1});pg.context.close()
    old=dict(stt);old.pop('cos',None);open('/tmp/imp_old_cos.json','w',encoding='utf-8').write(json.dumps({'state':old}))
    pg,errs=mk(b,base(ser=6,cos={'own':[0,3],'th':3,'pown':[],'pet':-1}))
    pg.click('#gear');pg.wait_for_timeout(150);pg.set_input_files('#impf','/tmp/imp_old_cos.json');pg.wait_for_timeout(250)
    pg.click('#impok');pg.wait_for_timeout(300);a=st(pg)
    ok('old backup without cosmetics: defaults and the board theme resets',a['cos']=={'own':[0],'th':0,'pown':[],'pet':-1} and th(pg)=='0' and errs==[]);pg.context.close()
    b.close()
print('RESULT:','ALL OK' if all(res) else 'FAILURES');sys.exit(0 if all(res) else 1)
