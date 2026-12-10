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
    def opn(pg):pg.click('#tools');pg.wait_for_timeout(150)
    def item(c=1,l=1):return {'c':c,'l':l}
    def pick(pg,i):pg.locator('#board .cell').nth(i).click();pg.wait_for_timeout(100)
    def wsum(a):return sum(2**(x['l']-1) for x in a['grid'] if x and x['c']!=17)
    def cnt(a):return sum(1 for x in a['grid'] if x and x['c']!=17)
    # ---------- кнопка, пустий стан ----------
    pg,errs=mk(b,base(coins=100))
    ok('legacy save: tools 0/0',st(pg)['tools']=={'wand':0,'cut':0})
    ok('tools button visible, 28px, badge empty',pg.locator('#tools').is_visible() and pg.evaluate("document.getElementById('tools').getBoundingClientRect().width")>=28 and pg.inner_text('#tn')=='')
    opn(pg)
    ok('sheet title and two cards',pg.locator('.sh h2').inner_text()=='Інструменти' and pg.locator('.trow:has([data-tu])').count()==2 and pg.locator('.trow').count()==5)
    ok('prices 1200 and 700 shown','1200' in pg.locator('[data-tb=wand]').inner_text() and '700' in pg.locator('[data-tb=cut]').inner_text())
    ok('use disabled with no selection + hint',pg.locator('[data-tu=wand]').is_disabled() and pg.locator('[data-tu=cut]').is_disabled() and 'Спершу обери' in pg.locator('.trow').first.inner_text())
    ok('buy disabled with 100 coins',pg.locator('[data-tb=wand]').is_disabled() and pg.locator('[data-tb=cut]').is_disabled())
    pg.locator('[data-tb=wand]').click(force=True);pg.wait_for_timeout(100);a=st(pg)
    ok('forced buy without coins does nothing',a['tools']['wand']==0 and a['coins']==100)
    ok('no page errors (tools 1)',errs==[]);pg.context.close()
    # ---------- купівля ----------
    pg,errs=mk(b,base(coins=2000));opn(pg)
    pg.click('[data-tb=wand]');pg.wait_for_timeout(150);a=st(pg)
    ok('buy wand: coins 800, wand 1',a['coins']==800 and a['tools']['wand']==1)
    pg.click('[data-tb=cut]');pg.wait_for_timeout(150);a=st(pg)
    ok('buy scissors: coins 100, cut 1',a['coins']==100 and a['tools']['cut']==1)
    ok('badge shows 2 and header coins 100',pg.inner_text('#tn')=='2' and pg.inner_text('#coins')=='100')
    ok('stock text updated',"В запасі: 1" in pg.locator('.trow').first.inner_text() and pg.locator('.sh h2').inner_text()=='Інструменти');pg.context.close()
    # ---------- паличка ----------
    g=[None]*42;g[5]=item(1,3)
    pg,errs=mk(b,base(grid=g,tools={'wand':1,'cut':0}));pick(pg,5);opn(pg)
    ok('wand usable on a selected item',not pg.locator('[data-tu=wand]').is_disabled() and pg.locator('[data-tu=cut]').is_disabled())
    pg.click('[data-tu=wand]');pg.wait_for_timeout(250);a=st(pg)
    ok('wand: sheet closed after use',pg.locator('body.sheet-open').count()==0)
    ok('wand: two identical items, original untouched',a['grid'][5]=={'c':1,'l':3} and sum(1 for x in a['grid'] if x==item(1,3))==2 and a['tools']['wand']==0)
    ok('wand: value doubled',wsum(a)==8)
    ok('status line mentions the wand','Паличка' in pg.inner_text('#st'))
    j=[i for i,x in enumerate(a['grid']) if x==item(1,3) and i!=5][0]
    ok('copy is near the original (within 2 cells)',abs(j//6-5//6)+abs(j%6-5%6)<=2)
    pick(pg,j);a=st(pg)
    ok('copy merges with the original into level 4',sum(1 for x in a['grid'] if x==item(1,4))==1 and sum(1 for x in a['grid'] if x==item(1,3))==0)
    ok('no page errors (wand)',errs==[]);pg.context.close()
    # паличка на 1 рівні та на максимумі
    for l in (1,5):
        g=[None]*42;g[10]=item(0,l)
        pg,errs=mk(b,base(grid=g,tools={'wand':1,'cut':1}));pick(pg,10);opn(pg)
        pg.click('[data-tu=wand]');pg.wait_for_timeout(200);a=st(pg)
        ok('wand works on level %d'%l,sum(1 for x in a['grid'] if x==item(0,l))==2 and errs==[]);pg.context.close()
    # ---------- ножиці ----------
    g=[None]*42;g[20]=item(3,4)
    pg,errs=mk(b,base(grid=g,tools={'wand':0,'cut':2}));pick(pg,20);opn(pg)
    ok('scissors usable, wand disabled (none in stock)',not pg.locator('[data-tu=cut]').is_disabled() and pg.locator('[data-tu=wand]').is_disabled() and 'У запасі немає' in pg.locator('.trow').first.inner_text())
    pg.click('[data-tu=cut]');pg.wait_for_timeout(250);a=st(pg)
    ok('scissors: level 4 became two level 3 items of the same chain',sum(1 for x in a['grid'] if x==item(3,3))==2 and sum(1 for x in a['grid'] if x==item(3,4))==0 and a['tools']['cut']==1)
    ok('scissors keep the total value (8 -> 8)',wsum(a)==8 and cnt(a)==2)
    ok('one half stays in the original cell',a['grid'][20]==item(3,3))
    ok('status mentions scissors','Ножиці' in pg.inner_text('#st'))
    ok('selection stays on the cell and the sheet closed',pg.locator('#board .cell.sel').count()==1 and pg.locator('body.sheet-open').count()==0)
    ok('no page errors (scissors)',errs==[]);pg.context.close()
    # рівень 1 не розрізається
    g=[None]*42;g[2]=item(1,1)
    pg,errs=mk(b,base(grid=g,tools={'wand':1,'cut':1}));pick(pg,2);opn(pg)
    ok('level 1 cannot be cut (disabled + reason)',pg.locator('[data-tu=cut]').is_disabled() and 'першого рівня' in pg.locator('.trow').nth(1).inner_text())
    pg.locator('[data-tu=cut]').click(force=True);pg.wait_for_timeout(100);a=st(pg)
    ok('forced scissors on level 1 does nothing',a['tools']['cut']==1 and cnt(a)==1);pg.context.close()
    # скриня
    g=[None]*42;g[2]=item(10,1)
    pg,errs=mk(b,base(grid=g,tools={'wand':1,'cut':1}));pick(pg,2)
    sel=pg.locator('#board .cell.sel').count()
    opn(pg)
    ok('chests are refused by both tools',pg.locator('[data-tu=wand]').is_disabled() and pg.locator('[data-tu=cut]').is_disabled() or sel==0)
    pg.locator('[data-tu=wand]').click(force=True);pg.locator('[data-tu=cut]').click(force=True);pg.wait_for_timeout(100);a=st(pg)
    ok('forced tools on a chest change nothing',a['tools']=={'wand':1,'cut':1} and sum(1 for x in a['grid'] if x and x['c']==10)==1);pg.context.close()
    # поле повне
    g=[item(i%4,2) for i in range(42)]
    pg,errs=mk(b,base(grid=g,tools={'wand':1,'cut':1}));pick(pg,3);opn(pg)
    ok('full board: tools disabled with a reason',pg.locator('[data-tu=wand]').is_disabled() and 'немає вільного місця' in pg.locator('.trow').first.inner_text())
    pg.locator('[data-tu=wand]').click(force=True);pg.wait_for_timeout(100);a=st(pg)
    ok('forced wand on a full board changes nothing',a['tools']['wand']==1);pg.context.close()
    # перезавантаження і скидання
    g=[None]*42;g[3]=item(1,2)
    pg,errs=mk(b,base(grid=g,tools={'wand':3,'cut':4}))
    pg.reload();pg.wait_for_timeout(350);a=st(pg)
    ok('tools survive reload',a['tools']=={'wand':3,'cut':4} and pg.inner_text('#tn')=='7')
    pg.click('#gear');pg.wait_for_timeout(150);pg.click('#rst');pg.click('#rst');pg.wait_for_timeout(250);a=st(pg)
    ok('new game resets tools',a['tools']=={'wand':0,'cut':0} and pg.inner_text('#tn')=='');pg.context.close()
    # ремонт
    for name,v in [('text','x'),('null',None),('array',[1,2]),('negatives',{'wand':-5,'cut':-1}),('huge',{'wand':10**9,'cut':1e300}),('floats',{'wand':1.7,'cut':'3'}),('nan-ish',{'wand':None,'cut':[]})]:
        pg,errs=mk(b,base(tools=v));a=st(pg)
        t=a['tools']
        ok('repair: tools '+name,set(t)=={'wand','cut'} and all(isinstance(t[k],int) and 0<=t[k]<=99 for k in t) and errs==[]);pg.context.close()
    # розкладка
    for (w,h) in [(320,568),(360,640),(393,727),(412,915)]:
        pg,errs=mk(b,base(tools={'wand':9,'cut':12},sn=12,stash=[None]*12,coins=3000),w,h)
        r=pg.evaluate("(()=>{const t=document.getElementById('tools').getBoundingClientRect(),s=document.getElementById('stash').getBoundingClientRect(),f=document.getElementById('free').getBoundingClientRect(),st=document.querySelector('.stat').getBoundingClientRect();return [t.left,t.right,s.left,s.right,f.left,f.right,st.right,document.documentElement.scrollWidth,document.querySelector('.bar').getBoundingClientRect().top-st.bottom]})()")
        ok('%dx%d: tools/free/stash inside the row, no overlap, no horizontal scroll'%(w,h),r[0]>=0 and r[3]<=w and r[1]<=r[2]+0.5 and r[5]<=r[6]+0.5 and r[7]<=w and r[8]>=0)
        opn(pg)
        r=pg.evaluate("(()=>{const s=document.querySelector('.sheet').getBoundingClientRect(),c=[...document.querySelectorAll('.trow')].map(e=>e.getBoundingClientRect());return [s.left,s.right,Math.min(...c.map(x=>x.left)),Math.max(...c.map(x=>x.right)),document.documentElement.scrollWidth]})()")
        ok('%dx%d: tools sheet cards fit'%(w,h),r[2]>=r[0] and r[3]<=r[1]+0.5 and r[4]<=w and errs==[]);pg.context.close()
    # експорт
    pg,errs=mk(b,base(tools={'wand':2,'cut':5}))
    pg.click('#gear');pg.wait_for_timeout(150)
    with pg.expect_download() as dl:pg.click('#exp')
    data=json.loads(open(dl.value.path(),encoding='utf-8').read());stt=data.get('state',data)
    ok('export contains tools',stt['tools']=={'wand':2,'cut':5});pg.context.close()
    b.close()
print('RESULT:','ALL OK' if all(res) else 'FAILURES');sys.exit(0 if all(res) else 1)
