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
    def mast(pg):pg.click('[data-t=mast]');pg.wait_for_timeout(150)
    ORD3=[{'name':'Дарина','need':[{'c':0,'l':3}]},{'name':'Оксана','need':[{'c':2,'l':2}]},{'name':'Єва','need':[{'c':4,'l':2}]}]
    # ---------- картки навичок ----------
    pg,errs=mk(b,base(coins=1000));mast(pg)
    names=pg.locator('.ms h3').all_inner_texts()
    ok('skills tab: 4 skills + order slot card',names==['Щасливий крій','Подвійна нитка','Щедрі клієнти','Гострі ножиці','Четвертий слот замовлень'])
    ok('first prices 80, 120, 100, 150',[int(''.join(c for c in pg.locator('[data-m="%s"]'%k).inner_text() if c.isdigit())) for k in ['lucky','twin','pay','sharp']]==[80,120,100,150])
    pg.click('[data-m=pay]');pg.wait_for_timeout(150);a=st(pg)
    ok('buy Щедрі клієнти: coins 900, pay 1',a['coins']==900 and a['mast']['pay']==1 and a['mast']['sharp']==0)
    ok('card shows bonus 3%','Бонус: 3%' in pg.locator('.ms',has_text='Щедрі клієнти').inner_text())
    pg.click('[data-m=pay]');pg.wait_for_timeout(150);a=st(pg)
    ok('second rank costs 200 (900-200)',a['mast']['pay']==2 and a['coins']==700)
    pg.click('[data-m=sharp]');pg.wait_for_timeout(150);a=st(pg)
    ok('buy Гострі ножиці: coins 550, bonus 6%',a['mast']['sharp']==1 and a['coins']==550 and 'Бонус: 6%' in pg.locator('.ms',has_text='Гострі ножиці').inner_text())
    ok('no page errors (skills)',errs==[]);pg.context.close()
    # ---------- нагорода ----------
    def serve(state):
        pg,errs=mk(b,state);pg.locator('.ord').first.locator('.serve').click();pg.wait_for_timeout(250);a=st(pg);pg.context.close();return a['coins']
    g=[item(0,3)]+[None]*41
    ok('pay 0: reward 12',serve(base(grid=g,orders=ORD3))==12)
    ok('pay 5 (+15%): round(12*1.15)=14',serve(base(grid=g,orders=ORD3,mast={'lucky':0,'twin':0,'pay':5,'sharp':0}))==rnd(12*1.15))
    ok('pay 5 + rank 1 (+6%): round(12*1.21)=15',serve(base(grid=g,orders=ORD3,rank=1,mast={'lucky':0,'twin':0,'pay':5,'sharp':0}))==rnd(12*1.21))
    pg,errs=mk(b,base(mast={'lucky':0,'twin':0,'pay':4,'sharp':0}));mast(pg);pg.click('[data-mm=home]');pg.wait_for_timeout(150)
    t=pg.locator('.hbonus').inner_text()
    ok('home tab shows total +12% and the skill part',"+12%" in t and 'Навичка: +12%' in t);pg.context.close()
    pg,errs=mk(b,base());mast(pg);pg.click('[data-mm=home]');pg.wait_for_timeout(150)
    ok('no skill part when pay is 0','Навичка' not in pg.locator('.hbonus').inner_text());pg.context.close()
    # ---------- гострі ножиці ----------
    def tool_run(sharp,rv):
        g=[None]*42;g[5]=item(1,3)
        pg,errs=mk(b,base(grid=g,tools={'wand':1,'cut':1},mast={'lucky':0,'twin':0,'pay':0,'sharp':sharp}))
        pg.locator('#board .cell').nth(5).click();pg.wait_for_timeout(100)
        pg.evaluate("v=>{Math.random=()=>v}",rv)
        pg.click('#tools');pg.wait_for_timeout(150);pg.click('[data-tu=wand]');pg.wait_for_timeout(250)
        a=st(pg);msg=pg.inner_text('#st');pg.context.close();return a,msg
    a,msg=tool_run(5,0)
    ok('sharp 5 and lucky roll: wand not spent + message',a['tools']['wand']==1 and 'уцілів' in msg and sum(1 for x in a['grid'] if x==item(1,3))==2)
    a,msg=tool_run(5,0.99)
    ok('sharp 5 and bad roll: wand spent',a['tools']['wand']==0 and 'уцілів' not in msg)
    a,msg=tool_run(0,0)
    ok('sharp 0: always spent even on roll 0',a['tools']['wand']==0 and 'уцілів' not in msg)
    a,msg=tool_run(1,0.05)
    ok('sharp 1 (6%): roll 0.05 saves the tool',a['tools']['wand']==1)
    a,msg=tool_run(1,0.07)
    ok('sharp 1 (6%): roll 0.07 does not',a['tools']['wand']==0)
    # ---------- четвертий слот ----------
    pg,errs=mk(b,base(coins=1499));mast(pg)
    ok('slot disabled with 1499 coins',pg.locator('[data-sl]').is_disabled())
    pg.locator('[data-sl]').click(force=True);pg.wait_for_timeout(100);a=st(pg)
    ok('forced slot buy does nothing',a['slot']==0 and len(a['orders'])==3 and a['coins']==1499);pg.context.close()
    pg,errs=mk(b,base(coins=2000));mast(pg)
    ok('slot price 1500 shown','1500' in pg.locator('[data-sl]').inner_text())
    pg.click('[data-sl]');pg.wait_for_timeout(200);a=st(pg)
    ok('slot bought: slot 1, 4 orders, coins 500',a['slot']==1 and len(a['orders'])==4 and a['coins']==500)
    ok('button says Куплено and is disabled','Куплено' in pg.locator('[data-sl]').inner_text() and pg.locator('[data-sl]').is_disabled())
    names={o['name'] for o in a['orders']}
    ok('4 distinct clients',len(names)==4)
    pg.click('#closeX');pg.wait_for_timeout(150)
    ok('4 order cards drawn',pg.locator('.ord:not(.vip)').count()==4 and errs==[])
    pg.reload();pg.wait_for_timeout(350);a=st(pg)
    ok('slot survives reload with 4 orders',a['slot']==1 and len(a['orders'])==4 and pg.locator('.ord:not(.vip)').count()==4)
    pg.click('#gear');pg.wait_for_timeout(150);pg.click('#rst');pg.click('#rst');pg.wait_for_timeout(250);a=st(pg)
    ok('new game: slot 0 and 3 orders',a['slot']==0 and len(a['orders'])==3 and pg.locator('.ord:not(.vip)').count()==3);pg.context.close()
    # обслуговування зберігає 4 замовлення
    g=[item(0,3)]+[None]*41
    pg,errs=mk(b,base(grid=g,slot=1,orders=ORD3+[{'name':'Марина','need':[{'c':1,'l':2}]}]))
    pg.locator('.ord').first.locator('.serve').click();pg.wait_for_timeout(250);a=st(pg)
    ok('serving refills to 4 orders',len(a['orders'])==4 and a['served']==31 and errs==[]);pg.context.close()
    # ремонт слота і замовлень
    for name,mut,exp in [('slot text',dict(slot='x'),3),('slot 5',dict(slot=5),4),('slot -1',dict(slot=-1),3),('slot null',dict(slot=None),3),('slot true',dict(slot=True),3)]:
        pg,errs=mk(b,base(**mut));a=st(pg)
        ok('repair: '+name+' -> %d orders'%exp,a['slot'] in (0,1) and len(a['orders'])==(3+a['slot']) and errs==[]);pg.context.close()
    pg,errs=mk(b,base(slot=0,orders=ORD3+[{'name':'Марина','need':[{'c':1,'l':2}]}]));a=st(pg)
    ok('4 orders without the slot are trimmed to 3',len(a['orders'])==3 and a['slot']==0 and errs==[]);pg.context.close()
    pg,errs=mk(b,base(slot=1));a=st(pg)
    ok('slot with only 3 saved orders gets a 4th one',len(a['orders'])==4 and errs==[]);pg.context.close()
    for name,v in [('text','x'),('big',{'lucky':99,'twin':99,'pay':99,'sharp':99}),('negative',{'lucky':-1,'twin':-1,'pay':-1,'sharp':-1}),('old format',{'lucky':2,'twin':1}),('floats',{'lucky':1.5,'twin':0,'pay':2.9,'sharp':'4'}),('null',None)]:
        pg,errs=mk(b,base(mast=v));a=st(pg);m=a['mast']
        ok('repair: mast '+name,set(m)=={'lucky','twin','pay','sharp'} and all(isinstance(m[k],int) and 0<=m[k]<=5 for k in m) and errs==[]);pg.context.close()
    # старий формат копії відновлюється
    # розкладка з 4 замовленнями
    for (w,h) in [(320,568),(360,640),(393,727),(412,915)]:
        pg,errs=mk(b,base(slot=1,orders=ORD3+[{'name':'Марина','need':[{'c':1,'l':2}]}]),w,h)
        ok('%dx%d: 4 orders do not widen the page'%(w,h),pg.evaluate("document.documentElement.scrollWidth")<=w and errs==[])
        mast(pg)
        r=pg.evaluate("(()=>{const s=document.querySelector('.sheet').getBoundingClientRect(),c=[...document.querySelectorAll('.ms')].map(e=>e.getBoundingClientRect());return [s.left,s.right,Math.min(...c.map(x=>x.left)),Math.max(...c.map(x=>x.right)),document.documentElement.scrollWidth]})()")
        ok('%dx%d: skills sheet cards fit'%(w,h),r[2]>=r[0] and r[3]<=r[1]+0.5 and r[4]<=w);pg.context.close()
    # експорт / імпорт
    pg,errs=mk(b,base(slot=1,coins=9,mast={'lucky':1,'twin':2,'pay':3,'sharp':4},orders=ORD3+[{'name':'Марина','need':[{'c':1,'l':2}]}]))
    pg.click('#gear');pg.wait_for_timeout(150)
    with pg.expect_download() as dl:pg.click('#exp')
    raw=open(dl.value.path(),encoding='utf-8').read();data=json.loads(raw);stt=data.get('state',data)
    ok('export has slot and four skills',stt['slot']==1 and stt['mast']=={'lucky':1,'twin':2,'pay':3,'sharp':4});pg.context.close()
    pg,errs=mk(b,base(coins=1))
    open('/tmp/imp_ok.json','w',encoding='utf-8').write(raw)
    pg.click('#gear');pg.wait_for_timeout(150);pg.set_input_files('#impf','/tmp/imp_ok.json');pg.wait_for_timeout(250)
    ok('import offered',pg.locator('#impok').count()==1)
    pg.click('#impok');pg.wait_for_timeout(300);a=st(pg)
    ok('import restores slot, 4 orders and skills',a['slot']==1 and len(a['orders'])==4 and a['mast']['sharp']==4 and a['coins']==9 and errs==[]);pg.context.close()
    old=json.loads(raw);old=old.get('state',old);old['mast']={'lucky':2,'twin':1};old.pop('slot',None);old['orders']=old['orders'][:3]
    open('/tmp/imp_old.json','w',encoding='utf-8').write(json.dumps({'state':old}))
    pg,errs=mk(b,base(coins=1))
    pg.click('#gear');pg.wait_for_timeout(150);pg.set_input_files('#impf','/tmp/imp_old.json');pg.wait_for_timeout(250)
    ok('old backup (only 2 skills, no slot) is accepted',pg.locator('#impok').count()==1)
    pg.click('#impok');pg.wait_for_timeout(300);a=st(pg)
    ok('old backup: pay/sharp 0, slot 0, 3 orders',a['mast']=={'lucky':2,'twin':1,'pay':0,'sharp':0} and a['slot']==0 and len(a['orders'])==3 and errs==[]);pg.context.close()
    b.close()
print('RESULT:','ALL OK' if all(res) else 'FAILURES');sys.exit(0 if all(res) else 1)
