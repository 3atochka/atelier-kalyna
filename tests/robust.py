import sys,json
from playwright.sync_api import sync_playwright
f=sys.argv[1];res=[]
def ok(n,c):res.append(bool(c));print(('PASS ' if c else 'FAIL ')+n)
GOOD={'v':3,'grid':[None]*42,'ser':5,'coins':10,'served':9,'orders':[{'name':'Ева','need':[{'c':0,'l':2}]},{'name':'Єва','need':[{'c':2,'l':2}]},{'name':'Оксана','need':[{'c':4,'l':2}]}],'mast':{'lucky':0,'twin':0},'seen':{},'chap':1,'chapSeen':1,'ach':{k:3 for k in ['merge','spawn','serve','crown','collect','friends','vip','daily','streak','sell','mastery','story','design','rank','gift','stash']},'achSeen':{k:3 for k in ['merge','spawn','serve','crown','collect','friends','vip','daily','streak','sell','mastery','story','design','rank','gift','stash']}}
GOOD['grid'][0]={'c':10,'l':1};GOOD['grid'][1]={'c':0,'l':1}
def mk(b,state=None,raw=None,init=''):
    ctx=b.new_context(viewport={'width':400,'height':860},has_touch=True)
    pre="if(!localStorage.getItem('s')){localStorage.setItem('s','1');"
    if state is not None:pre+="localStorage.setItem('atelier-kalyna-v3',%s);"%json.dumps(json.dumps(state))
    if raw is not None:pre+="localStorage.setItem('atelier-kalyna-v3',%s);"%json.dumps(raw)
    ctx.add_init_script(pre+"}"+init)
    pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.route('**/fonts.g*/**',lambda r:r.abort())
    pg.goto('file://'+f);pg.wait_for_timeout(350);return pg,errs
def playable(pg):
    try:
        return pg.locator('#board .cell').count()==42 and pg.locator('#board .item').count()>=1
    except Exception:return False
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=__import__('os').environ.get('CHROME','/usr/bin/google-chrome'),args=['--no-sandbox'])
    # 1. пошкоджені збереження не повинні «заклинювати» гру назавжди
    def bad_state(name,mut):
        s=json.loads(json.dumps(GOOD));mut(s);pg,errs=mk(b,state=s)
        ok(f'corrupt save [{name}] still playable',playable(pg) and not errs)
        pg.context.close()
    bad_state('unknown item chain',lambda s:s['grid'].__setitem__(5,{'c':99,'l':1}))
    bad_state('level out of range',lambda s:s['grid'].__setitem__(5,{'c':0,'l':50}))
    bad_state('level zero',lambda s:s['grid'].__setitem__(5,{'c':0,'l':0}))
    bad_state('series count huge',lambda s:s.__setitem__('ser',99))
    bad_state('series count zero',lambda s:s.__setitem__('ser',0))
    bad_state('order with bad item',lambda s:s['orders'].__setitem__(0,{'name':'X','need':[{'c':77,'l':3}]}))
    bad_state('order without need',lambda s:s['orders'].__setitem__(0,{'name':'X'}))
    bad_state('coins is string',lambda s:s.__setitem__('coins','abc'))
    bad_state('served is null',lambda s:s.__setitem__('served',None))
    bad_state('mast missing keys',lambda s:s.__setitem__('mast',{}))
    bad_state('seen is array',lambda s:s.__setitem__('seen',[1,2]))
    for nm,raw in [('garbage text','not json'),('null','null'),('empty array','[]'),('wrong version','{"v":2}')]:
        pg,errs=mk(b,raw=raw);ok(f'save [{nm}] -> new game',playable(pg) and not errs);pg.context.close()
    # 2. XSS через ім'я клієнта (імпорт і збережений стан)
    s=json.loads(json.dumps(GOOD));s['orders'][0]['name']='<img src=x onerror="window.__xss=1">'
    pg,errs=mk(b,state=s);pg.wait_for_timeout(200)
    ok('stored order name cannot inject HTML',pg.evaluate("window.__xss")is None and pg.locator('#orders img').count()==0)
    pg.context.close()
    pg,errs=mk(b,state=GOOD)
    imp=dict(GOOD);imp['orders']=json.loads(json.dumps(GOOD['orders']));imp['orders'][1]['name']='<img src=x onerror="window.__xss=1">'
    open('/tmp/xss.json','w').write(json.dumps({'state':imp}))
    pg.click('#gear');pg.set_input_files('#impf','/tmp/xss.json');pg.wait_for_timeout(300)
    if pg.locator('#impok').count():pg.click('#impok');pg.wait_for_timeout(300)
    ok('imported order name cannot inject HTML',pg.evaluate("window.__xss")is None and pg.locator('#orders img').count()==0)
    pg.context.close()
    # 3. імпорт: дивні, але «схожі» файли
    pg,errs=mk(b,state=GOOD);pg.click('#gear')
    for nm,mut in [('ser=99',lambda s:s.__setitem__('ser',99)),('4 orders',lambda s:s['orders'].append(s['orders'][0])),('grid with string',lambda s:s['grid'].__setitem__(3,'x')),('coins NaN-like',lambda s:s.__setitem__('coins',-5))]:
        t=json.loads(json.dumps(GOOD));mut(t);open('/tmp/imp.json','w').write(json.dumps(t))
        pg.set_input_files('#impf','/tmp/imp.json');pg.wait_for_timeout(250)
        ok(f'import rejects [{nm}]',pg.locator('#impok').count()==0)
    ok('no errors during odd imports',errs==[]);pg.context.close()
    # 4. localStorage недоступний (приватний режим)
    pg,errs=mk(b,init="Storage.prototype.getItem=function(){throw new Error('denied')};Storage.prototype.setItem=function(){throw new Error('denied')};")
    ok('works when storage throws',playable(pg) and not errs)
    cells=pg.locator('#board .cell');n0=pg.locator('#board .item').count()
    # торкнутись скрині, якщо є
    ch=pg.evaluate("[...document.querySelectorAll('#board .cell')].findIndex(c=>c.querySelector('.item.chest'))")
    if ch>=0:cells.nth(ch).click();pg.wait_for_timeout(150)
    pg.click('#gear');pg.locator('[data-o=snd]').click();pg.wait_for_timeout(100)
    ok('actions work when storage throws',pg.locator('#board .item').count()>n0 and errs==[]);pg.context.close()
    # 5. AudioContext недоступний/кидає виняток
    pg,errs=mk(b,state=GOOD,init="window.AudioContext=function(){throw new Error('no audio')};window.webkitAudioContext=undefined;")
    pg.locator('#board .cell').nth(0).click();pg.wait_for_timeout(150)
    ok('works without WebAudio',errs==[] and pg.locator('#board .item').count()>=2);pg.context.close()
    # 6. другий палець під час перетягування не залишає «привидів»
    pg,errs=mk(b,state=GOOD)
    pg.evaluate("""()=>{const c=i=>document.querySelectorAll('#board .cell')[i],r=i=>c(i).getBoundingClientRect(),
      ev=(t,x,y,id,el)=>(el||window).dispatchEvent(new PointerEvent(t,{bubbles:true,clientX:x,clientY:y,pointerId:id,pointerType:'touch',isPrimary:id===1,button:0}));
      const a=r(1),b=r(8);ev('pointerdown',a.left+10,a.top+10,1,c(1));ev('pointermove',a.left+40,a.top+40,1);ev('pointermove',a.left+60,a.top+60,1);
      ev('pointerdown',b.left+10,b.top+10,2,c(8));ev('pointermove',b.left+50,b.top+50,2);ev('pointerup',b.left+50,b.top+50,2);
      ev('pointerup',a.left+60,a.top+60,1)}""")
    pg.wait_for_timeout(200)
    ok('second finger leaves no orphan ghost',pg.locator('.ghost').count()==0);ok('no errors with multitouch',errs==[]);pg.context.close()
    # 7. не-основний/сторонній вказівник не починає перетягування
    pg,errs=mk(b,state=GOOD)
    pg.evaluate("""()=>{const c=document.querySelectorAll('#board .cell')[1],q=c.getBoundingClientRect();
      c.dispatchEvent(new PointerEvent('pointerdown',{bubbles:true,clientX:q.left+9,clientY:q.top+9,pointerId:5,button:2,pointerType:'mouse'}));
      window.dispatchEvent(new PointerEvent('pointermove',{bubbles:true,clientX:q.left+80,clientY:q.top+80,pointerId:5}));
      window.dispatchEvent(new PointerEvent('pointerup',{bubbles:true,clientX:q.left+80,clientY:q.top+80,pointerId:5}))}""")
    ok('right-click does not drag',pg.locator('.ghost').count()==0);pg.context.close()
    # 8. подвійний швидкий тап по «Здати» не видає нагороду двічі
    s=json.loads(json.dumps(GOOD));s['grid'][1]=None;s['grid'][2]={'c':0,'l':2};s['coins']=0  # без запасних предметів: інакше нове випадкове замовлення могло б законно здатися другим тапом
    pg,errs=mk(b,state=s);btn=pg.locator('.ord').first.locator('.serve')
    if btn.is_enabled():
        btn.dblclick();pg.wait_for_timeout(200)
        r=int(pg.locator('#coins').inner_text());ok('double tap on serve pays once (got %d)'%r,r==6)
    else:ok('serve button enabled for test',False)
    pg.context.close()
    # 9. зміна розміру під час перетягування не ламає гру
    pg,errs=mk(b,state=GOOD)
    q=pg.evaluate("(()=>{const r=document.querySelectorAll('#board .cell')[1].getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]})()")
    pg.mouse.move(*q);pg.mouse.down();pg.mouse.move(q[0]+30,q[1]+30,steps=3);pg.set_viewport_size({'width':360,'height':640});pg.mouse.move(q[0]+60,q[1]+40,steps=3);pg.mouse.up();pg.wait_for_timeout(200)
    ok('resize mid-drag: no errors, no ghost',errs==[] and pg.locator('.ghost').count()==0);pg.context.close()
    b.close()
print('RESULT:','ALL OK' if all(res) else f'{res.count(False)} FAILURES');sys.exit(0 if all(res) else 1)
