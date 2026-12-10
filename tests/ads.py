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
    def adtab(pg):pg.click('[data-t=mast]');pg.wait_for_timeout(150);pg.click('[data-mm=ad]');pg.wait_for_timeout(150)
    ORD3=[{'name':'Дарина','need':[{'c':0,'l':3}]},{'name':'Оксана','need':[{'c':2,'l':2}]},{'name':'Єва','need':[{'c':4,'l':2}]}]
    G=[item(0,3)]+[None]*41
    # ---------- вкладка і покупка ----------
    pg,errs=mk(b,base(coins=399,ser=6));adtab(pg)
    ok('switch has 3 buttons and Реклама is on',pg.locator('[data-mm]').count()==3 and pg.locator('[data-mm=ad].on').count()==1)
    ok('three campaigns with prices 400/900/1500',[int(''.join(c for c in pg.locator('[data-ad="%d"]'%i).inner_text() if c.isdigit())) for i in range(3)]==[400,900,1500])
    ok('all disabled with 399 coins',all(pg.locator('[data-ad="%d"]'%i).is_disabled() for i in range(3)))
    pg.locator('[data-ad="0"]').click(force=True);pg.wait_for_timeout(100);a=st(pg)
    ok('forced launch without coins: nothing',a['ad'] is None and a['coins']==399);pg.context.close()
    pg,errs=mk(b,base(coins=1000,ser=6,orders=ORD3));
    ok('order cards before: +12 for the first one','+12' in pg.locator('.ord').first.inner_text())
    adtab(pg)
    pg.click('[data-ad="0"]');pg.wait_for_timeout(200);a=st(pg)
    ok('Афіша launched: coins 600, ad {t:0,n:10}',a['coins']==600 and a['ad']=={'t':0,'n':10})
    ok('active card shows the campaign and 10 of 10','Діє: Афіша' in pg.locator('.adnow').inner_text() and '10 з 10' in pg.locator('.adnow').inner_text())
    ok('all launch buttons disabled while active',all(pg.locator('[data-ad="%d"]'%i).is_disabled() for i in range(3)))
    pg.locator('[data-ad="1"]').click(force=True);pg.wait_for_timeout(100);a=st(pg)
    ok('forced second campaign does nothing',a['ad']=={'t':0,'n':10} and a['coins']==600)
    ok('header shows the remaining clients','реклама ще 10' in pg.inner_text('#served'))
    pg.click('#closeX');pg.wait_for_timeout(150)
    ok('order cards now show the boosted reward round(12*1.3)=16','+16' in pg.locator('.ord').first.inner_text())
    ok('no page errors (ad buy)',errs==[]);pg.context.close()
    # ---------- нагорода та лічильник ----------
    def serve(state):
        pg,errs=mk(b,state);pg.locator('.ord').first.locator('.serve').click();pg.wait_for_timeout(250);a=st(pg);msg=pg.inner_text('#st');hd=pg.inner_text('#served');pg.context.close();return a,msg,hd
    a,msg,hd=serve(base(grid=G,orders=ORD3,ser=6,ad={'t':0,'n':10}))
    ok('serve with Афіша pays round(12*1.3)=16 and counter 10 -> 9',a['coins']==rnd(12*1.3) and a['ad']=={'t':0,'n':9} and 'реклама ще 9' in hd)
    a,msg,hd=serve(base(grid=G,orders=ORD3,ser=6,rank=1,ad={'t':0,'n':10}))
    ok('stacks with rank 1 (+6%): round(12*1.36)=16',a['coins']==rnd(12*1.36))
    a,msg,hd=serve(base(grid=G,orders=ORD3,ser=6,rank=3,mus=[0,1,2],mast={'lucky':0,'twin':0,'pay':5,'sharp':0},ad={'t':2,'n':20}))
    ok('everything stacks: rank 20 + pay 15 + museum 3 + ad 50 = +88%: round(12*1.88)=23',a['coins']==rnd(12*1.88))
    a,msg,hd=serve(base(grid=G,orders=ORD3,ser=6,ad={'t':1,'n':1}))
    ok('last client ends the campaign: ad null, message, header back to normal',a['ad'] is None and a['coins']==rnd(12*1.4) and 'Реклама закінчилась' in msg and 'Обслужено клієнтів' in hd)
    a,msg,hd=serve(base(grid=G,orders=ORD3,ser=6))
    ok('no campaign: reward 12 and ad stays null',a['coins']==12 and a['ad'] is None)
    # VIP теж рахується
    g=[item(4,7)]*3+[None]*39
    pg,errs=mk(b,base(grid=g,ser=6,ad={'t':0,'n':2}))
    pg.locator('.ord.vip .serve').click();pg.wait_for_timeout(250);a=st(pg)
    ok('VIP order pays round(round(576*1.3)*1.5) and uses one campaign slot',a['coins']==rnd(rnd(576*1.3)*1.5) and a['ad']=={'t':0,'n':1} and errs==[]);pg.context.close()
    # заміна замовлення не витрачає рекламу
    pg,errs=mk(b,base(coins=50,ser=6,ad={'t':0,'n':5}))
    pg.locator('.swap').first.click();pg.wait_for_timeout(200);a=st(pg)
    ok('swapping an order does not use up the campaign',a['ad']=={'t':0,'n':5} and a['coins']==45);pg.context.close()
    # ---------- збереження ----------
    pg,errs=mk(b,base(coins=2000,ser=6));adtab(pg);pg.click('[data-ad="2"]');pg.wait_for_timeout(200)
    pg.reload();pg.wait_for_timeout(350);a=st(pg)
    ok('campaign survives reload',a['ad']=={'t':2,'n':20} and a['coins']==500 and 'реклама ще 20' in pg.inner_text('#served'))
    pg.click('#gear');pg.wait_for_timeout(150);pg.click('#rst');pg.click('#rst');pg.wait_for_timeout(250);a=st(pg)
    ok('new game cancels the campaign',a['ad'] is None and 'Обслужено клієнтів' in pg.inner_text('#served'));pg.context.close()
    for name,v,exp in [('bad type',{'t':9,'n':3},None),('too many clients',{'t':0,'n':99},None),('zero left',{'t':0,'n':0},None),('negative',{'t':1,'n':-3},None),('float type',{'t':1.5,'n':2},None),('text','x',None),('array',[1,2],None),('empty object',{},None),('valid',{'t':2,'n':20},{'t':2,'n':20}),('valid extra keys',{'t':1,'n':3,'z':1},{'t':1,'n':3})]:
        pg,errs=mk(b,base(ad=v,ser=6));a=st(pg)
        ok('repair: ad '+name,a['ad']==exp and errs==[]);pg.context.close()
    pg,errs=mk(b,base());a=st(pg);ok('legacy save: ad null',a['ad'] is None);pg.context.close()
    # ---------- розкладка ----------
    for (w,h) in [(320,568),(360,640),(393,727),(412,915)]:
        pg,errs=mk(b,base(coins=3000,ser=6,ad={'t':1,'n':7}),w,h);adtab(pg)
        r=pg.evaluate("(()=>{const s=document.querySelector('.sheet').getBoundingClientRect(),c=[...document.querySelectorAll('.sheet .hrow')].map(e=>e.getBoundingClientRect());return [s.left,s.right,Math.min(...c.map(x=>x.left)),Math.max(...c.map(x=>x.right)),document.documentElement.scrollWidth,c.length]})()")
        ok('%dx%d: ad cards fit (4 cards), no horizontal scroll'%(w,h),r[5]==4 and r[2]>=r[0] and r[3]<=r[1]+0.5 and r[4]<=w and errs==[])
        ok('%dx%d: segment buttons fit'%(w,h),pg.evaluate("[...document.querySelectorAll('[data-mm]')].every(b=>b.scrollWidth<=b.clientWidth+1)"))
        pg.click('#closeX');pg.wait_for_timeout(120)
        ok('%dx%d: header with the ad note does not widen the page'%(w,h),pg.evaluate("document.documentElement.scrollWidth")<=w);pg.context.close()
    # ---------- експорт / імпорт ----------
    pg,errs=mk(b,base(ser=6,ad={'t':1,'n':4}))
    pg.click('#gear');pg.wait_for_timeout(150)
    with pg.expect_download() as dl:pg.click('#exp')
    raw=open(dl.value.path(),encoding='utf-8').read();data=json.loads(raw);stt=data.get('state',data)
    ok('export has the campaign',stt['ad']=={'t':1,'n':4});pg.context.close()
    old=dict(stt);old.pop('ad',None);open('/tmp/imp_old_ad.json','w',encoding='utf-8').write(json.dumps({'state':old}))
    pg,errs=mk(b,base(ser=6,ad={'t':0,'n':3}))
    pg.click('#gear');pg.wait_for_timeout(150);pg.set_input_files('#impf','/tmp/imp_old_ad.json');pg.wait_for_timeout(250)
    pg.click('#impok');pg.wait_for_timeout(300);a=st(pg)
    ok('old backup without ad: accepted, no campaign',a['ad'] is None and errs==[]);pg.context.close()
    b.close()
print('RESULT:','ALL OK' if all(res) else 'FAILURES');sys.exit(0 if all(res) else 1)
