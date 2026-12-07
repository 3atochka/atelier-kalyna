import sys,json
from playwright.sync_api import sync_playwright
f=sys.argv[1];res=[]
def ok(n,c):res.append(bool(c));print(('PASS ' if c else 'FAIL ')+n)
def base(grid,**kw):
    s={'v':3,'grid':grid,'ser':5,'coins':0,'served':3,'orders':[{'name':'Ева','need':[{'c':0,'l':2}]},{'name':'Оксана','need':[{'c':2,'l':2}]},{'name':'Злата','need':[{'c':4,'l':2}]}],'mast':{'lucky':0,'twin':0},'seen':{},'chap':1,'chapSeen':1}
    s.update(kw);return s
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=__import__('os').environ.get('CHROME','/usr/bin/google-chrome'),args=['--no-sandbox'])
    def mk(grid,vp=(393,727)):
        ctx=b.new_context(viewport={'width':vp[0],'height':vp[1]},has_touch=True,is_mobile=True,device_scale_factor=3,timezone_id='Europe/Kyiv')
        ctx.add_init_script("if(!localStorage.getItem('s')){localStorage.setItem('s','1');localStorage.setItem('atelier-kalyna-v3',%s)}"%json.dumps(json.dumps(base(grid))))
        pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.route('**/fonts.g*/**',lambda r:r.abort())
        pg.goto('file://'+f);pg.wait_for_timeout(350);return pg,errs,ctx.new_cdp_session(pg)
    def c(pg,i):
        return pg.evaluate("i=>{const r=document.querySelectorAll('#board .cell')[i].getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]}",i)
    def T(cdp,kind,pts):cdp.send('Input.dispatchTouchEvent',{'type':kind,'touchPoints':[{'x':x,'y':y,'id':i} for i,(x,y) in pts]})
    def tap(cdp,x,y):T(cdp,'touchStart',[(0,(x,y))]);T(cdp,'touchEnd',[])
    def drag(cdp,a,b_,dy=18,steps=8,hold=0,pg=None):
        T(cdp,'touchStart',[(0,a)])
        if hold:pg.wait_for_timeout(hold)
        for k in range(1,steps+1):
            T(cdp,'touchMove',[(0,(a[0]+(b_[0]-a[0])*k/steps,a[1]+(b_[1]+dy-a[1])*k/steps))])
        T(cdp,'touchEnd',[])
    def state(pg):
        pg.evaluate("window.dispatchEvent(new Event('pagehide'))");return json.loads(pg.evaluate("localStorage.getItem('atelier-kalyna-v3')"))
    g=[None]*42;g[7]={'c':0,'l':1};g[8]={'c':0,'l':1};g[20]={'c':10,'l':1};g[30]={'c':2,'l':1};g[31]={'c':2,'l':1}
    # 1. тап по скрині
    pg,errs,cdp=mk(g);n0=pg.locator('#board .item').count();x,y=c(pg,20);tap(cdp,x,y);pg.wait_for_timeout(200)
    ok('touch: tap on chest spawns item',pg.locator('#board .item').count()>n0);pg.context.close()
    # 2. перетягування і злиття пальцем (привид вище пальця)
    pg,errs,cdp=mk(g);drag(cdp,c(pg,7),c(pg,8));pg.wait_for_timeout(200);s=state(pg)
    ok('touch: drag merges',s['grid'][8] and s['grid'][8]['l']==2 and s['grid'][7] is None);ok('touch: no ghost left',pg.locator('.ghost').count()==0);pg.context.close()
    # 3. два тапи
    pg,errs,cdp=mk(g);tap(cdp,*c(pg,30));tap(cdp,*c(pg,31));pg.wait_for_timeout(200);s=state(pg)
    ok('touch: tap-tap merges',s['grid'][31] and s['grid'][31]['l']==2);pg.context.close()
    # 4. другий палець посеред перетягування
    pg,errs,cdp=mk(g);a=c(pg,7);t=c(pg,8);o=c(pg,30)
    T(cdp,'touchStart',[(0,a)])
    for k in range(1,5):T(cdp,'touchMove',[(0,(a[0]+(t[0]-a[0])*k/8,a[1]+(t[1]+18-a[1])*k/8))])
    T(cdp,'touchStart',[(0,(a[0]+(t[0]-a[0])*4/8,a[1]+(t[1]+18-a[1])*4/8)),(1,o)])
    T(cdp,'touchMove',[(0,(a[0]+(t[0]-a[0])*6/8,a[1]+(t[1]+18-a[1])*6/8)),(1,(o[0]+10,o[1]+10))])
    T(cdp,'touchEnd',[(0,(0,0))] if False else [(1,o)]) if False else None
    T(cdp,'touchMove',[(0,(t[0],t[1]+18)),(1,(o[0]+10,o[1]+10))])
    T(cdp,'touchEnd',[(1,(o[0]+10,o[1]+10))])   # другий палець піднятий; перший ще тримає
    T(cdp,'touchEnd',[]);pg.wait_for_timeout(250);s=state(pg)
    ok('touch: multitouch does not hang the game',errs==[] and pg.locator('.ghost').count()==0)
    ok('touch: first finger still completes merge',s['grid'][8] and s['grid'][8]['l']==2)
    # після цього гра відгукується
    n0=pg.locator('#board .item').count();tap(cdp,*c(pg,20));pg.wait_for_timeout(200)
    ok('touch: game responsive after multitouch',pg.locator('#board .item').count()>n0);pg.context.close()
    # 5. скасування жесту (pointercancel) не лишає привида
    pg,errs,cdp=mk(g);a=c(pg,7);T(cdp,'touchStart',[(0,a)])
    for k in range(1,5):T(cdp,'touchMove',[(0,(a[0]+k*6,a[1]+k*6))])
    cdp.send('Input.dispatchTouchEvent',{'type':'touchCancel','touchPoints':[]});pg.wait_for_timeout(200)
    ok('touch: cancel clears ghost and highlights',pg.locator('.ghost').count()==0 and pg.locator('.over').count()==0 and pg.locator('.lift').count()==0)
    ok('touch: item stays where it was after cancel',state(pg)['grid'][7]);pg.context.close()
    # 6. тап по кнопках шапки і меню
    pg,errs,cdp=mk(g)
    for sel,title in [('#gear','Налаштування'),('#dly','Завдання дня')]:
        x,y=pg.evaluate("s=>{const r=document.querySelector(s).getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]}",sel);tap(cdp,x,y);pg.wait_for_timeout(250)
        ok(f'touch: {sel} opens sheet',pg.locator('#sheet h2').inner_text()==title)
        x,y=pg.evaluate("()=>{const r=document.getElementById('closeX').getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]}");tap(cdp,x,y);pg.wait_for_timeout(250)
        ok('touch: close button works',not pg.evaluate("document.body.classList.contains('sheet-open')"))
    pg.context.close()
    # 7. сторінка не гортається, коли палець тягне по дошці
    pg,errs,cdp=mk(g,vp=(360,640));a=c(pg,7);y0=pg.evaluate("scrollY")
    T(cdp,'touchStart',[(0,a)]);[T(cdp,'touchMove',[(0,(a[0],a[1]+k*25))]) for k in range(1,9)];T(cdp,'touchEnd',[]);pg.wait_for_timeout(200)
    ok('touch: dragging on board does not scroll page',pg.evaluate("scrollY")==y0);pg.context.close()
    # 8. довге утримання перед перетягуванням
    pg,errs,cdp=mk(g);drag(cdp,c(pg,7),c(pg,8),hold=900,pg=pg);pg.wait_for_timeout(200);s=state(pg)
    ok('touch: long press then drag still merges',s['grid'][8] and s['grid'][8]['l']==2);pg.context.close()
    # 9. швидкий «флік» з кроком у 2 події
    pg,errs,cdp=mk(g);drag(cdp,c(pg,7),c(pg,8),steps=2);pg.wait_for_timeout(200);s=state(pg)
    ok('touch: very fast flick merges',s['grid'][8] and s['grid'][8]['l']==2);pg.context.close()
    # 10. жест, що починається на порожній клітинці, нічого не ламає
    pg,errs,cdp=mk(g);drag(cdp,c(pg,0),c(pg,8));pg.wait_for_timeout(200)
    ok('touch: drag from empty cell is harmless',errs==[] and pg.locator('.ghost').count()==0 and state(pg)['grid'][8]['l']==1);pg.context.close()
    b.close()
print('RESULT:','ALL OK' if all(res) else f'{res.count(False)} FAILURES');sys.exit(0 if all(res) else 1)
