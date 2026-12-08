import sys,json
from playwright.sync_api import sync_playwright
path=sys.argv[1]
KEY='atelier-kalyna-v3'
res=[];errs=[]
def ok(name,cond):res.append((name,bool(cond)))
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=__import__('os').environ.get('CHROME','/usr/bin/google-chrome'),args=['--no-sandbox'])
    ctx=b.new_context(viewport={'width':400,'height':860},device_scale_factor=1)
    pg=ctx.new_page()
    pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/fonts.g*/**',lambda r:r.abort())
    flush=lambda:pg.evaluate("window.dispatchEvent(new Event('pagehide'))")
    def st():
        flush();return pg.evaluate(f"JSON.parse(localStorage.getItem('{KEY}'))")
    def setst(f):
        flush();return setst_(f)
    ACHK=['merge','spawn','serve','crown','collect','friends','vip','daily','streak','sell','mastery','story','design','rank','gift','stash']
    setst_=lambda f:pg.evaluate("f=>{const o=JSON.parse(localStorage.getItem('%s'));(%s)(o);const A={};%s.forEach(k=>A[k]=3);o.ach=A;o.achSeen=A;localStorage.setItem('%s',JSON.stringify(o))}"%(KEY,f,ACHK,KEY))
    def reload():pg.reload();pg.wait_for_timeout(250)
    cells=pg.locator('#board .cell')
    pg.goto('file://'+path);pg.wait_for_timeout(300)
    ok('start: 3 order cards',pg.locator('.ord').count()==3)
    ok('start: 3 chests',pg.locator('#board .item.chest').count()==3)
    n0=pg.locator('#board .item').count()
    cells.nth(37).click();pg.wait_for_timeout(120)
    ok('chest tap spawns item',pg.locator('#board .item').count()>n0)
    # merge by drag
    setst("o=>{o.grid=o.grid.map((x,i)=>i<36?null:x);o.grid[0]={c:0,l:1};o.grid[1]={c:0,l:1}}");reload()
    a=cells.nth(0).bounding_box();c=cells.nth(1).bounding_box()
    pg.mouse.move(a['x']+20,a['y']+20);pg.mouse.down();pg.mouse.move(c['x']+20,c['y']+20,steps=6);pg.mouse.up();pg.wait_for_timeout(150)
    g=st()['grid'];ok('drag-merge L1+L1 -> L2',g[0] is None and g[1]=={'c':0,'l':2})
    # tap merge
    setst("o=>{o.grid[2]={c:2,l:1};o.grid[3]={c:2,l:1}}");reload()
    cells.nth(2).click();cells.nth(3).click();pg.wait_for_timeout(120)
    g=st()['grid'];ok('tap-merge',g[2] is None and g[3]=={'c':2,'l':2})
    # no merge across chains / swap
    setst("o=>{o.grid[4]={c:0,l:1};o.grid[5]={c:2,l:1}}");reload()
    a=cells.nth(4).bounding_box();c=cells.nth(5).bounding_box()
    pg.mouse.move(a['x']+20,a['y']+20);pg.mouse.down();pg.mouse.move(c['x']+20,c['y']+20,steps=6);pg.mouse.up();pg.wait_for_timeout(120)
    g=st()['grid'];ok('different items swap, not merge',g[4]=={'c':2,'l':1} and g[5]=={'c':0,'l':1})
    # sell
    setst("o=>{o.coins=0;o.grid[6]={c:0,l:3}}");reload()
    cells.nth(6).click();pg.click('#sell');pg.wait_for_timeout(120)
    s=st();ok('sell gives coins',s['coins']==2 and s['grid'][6] is None)
    cells.nth(37).click();pg.click('#sell');pg.wait_for_timeout(100)
    ok('chest not sellable',st()['grid'][37] and st()['grid'][37]['c']>=10)
    # serve order
    setst("o=>{o.coins=0;o.served=0;const od=o.orders[0];od.need=[{c:2,l:2},{c:2,l:2}];o.grid=o.grid.map(()=>null);o.orders[1].need=[{c:5,l:6}];o.orders[2].need=[{c:5,l:6}];o.grid[0]={c:2,l:2};o.grid[1]={c:2,l:2}}");reload()
    ok('order with 2 same items ready',pg.locator('.ord').first.locator('.serve').is_enabled())
    ok('need items highlighted on board',pg.locator('#board .item.need').count()==2)
    ok('order chips ok',pg.locator('.ord').first.locator('.mini.ok').count()==2)
    pg.locator('.ord').first.locator('.serve').click();pg.wait_for_timeout(150)
    s=st();ok('serve: coins 12 (2x3*2)',s['coins']==12 and s['served']==1 and s['grid'][0] is None and s['grid'][1] is None)
    # order not ready with only one of two
    setst("o=>{o.orders[1].need=[{c:4,l:3},{c:4,l:3}];o.grid[0]={c:4,l:3}}");reload()
    ok('2 needed, 1 present -> not ready',pg.locator('.ord').nth(1).locator('.serve').is_disabled())
    # vip
    setst("o=>{o.coins=0;o.grid=o.grid.map((x,i)=>i<36?null:x);o.grid[0]={c:4,l:7};o.grid[1]={c:4,l:7}}");reload()
    ok('2 max items -> no vip',pg.locator('.ord.vip').count()==0)
    setst("o=>{o.grid[2]={c:4,l:7}}");reload()
    ok('3 max items -> vip',pg.locator('.ord.vip').count()==1)
    pg.click('.ord.vip .serve');pg.wait_for_timeout(150)
    s=st();ok('vip pays 864 and takes 3',s['coins']==864 and not any(x and x['c']==4 and x['l']==7 for x in s['grid']))
    # unlock series
    setst("o=>{o.served=5;o.ser=3;o.grid=o.grid.map((x,i)=>i<30?null:x);o.orders[0].need=[{c:0,l:1}];o.grid[0]={c:0,l:1}}");reload()
    pg.locator('.ord').first.locator('.serve').click();pg.wait_for_timeout(150)
    s=st();ok('6th client unlocks series 4 + chest',s['ser']==4 and any(x and x['c']==13 for x in s['grid']))
    ok('order chains limited by series',all(n['c']<2*s['ser'] for o in s['orders'] for n in o['need']))
    # secondary spawn share
    main=side=0
    for _ in range(80):
        setst("o=>{o.grid=o.grid.map((x,i)=>i==36?{c:10,l:1}:null)}");reload()
        cells.nth(36).click();pg.wait_for_timeout(15)
        for x in st()['grid']:
            if x and x['c']==0:main+=1
            if x and x['c']==1:side+=1
    ok('secondary share 8-45%% (got %d/%d)'%(side,main+side),0.08<=side/max(1,main+side)<=0.45)
    # debounced save: many rapid taps -> few writes; data lands within ~0.4s; pagehide flushes immediately
    setst("o=>{o.grid=o.grid.map((x,i)=>i==37?{c:10,l:1}:null)}");reload()
    pg.evaluate("()=>{window.__w=0;const f=Storage.prototype.setItem;Storage.prototype.setItem=function(k,v){if(k==='%s')window.__w++;return f.call(this,k,v)}}"%KEY)
    for _ in range(8):cells.nth(37).click()
    pg.wait_for_timeout(700)
    w=pg.evaluate("window.__w");ok('8 rapid taps -> <=2 writes (got %d)'%w,w<=2)
    ok('debounced data landed',sum(1 for x in pg.evaluate("JSON.parse(localStorage.getItem('%s')).grid"%KEY) if x and x['c']<10)>=8)
    pg.evaluate("window.__w=0");cells.nth(37).click()
    ok('not written instantly',pg.evaluate("window.__w")==0)
    pg.evaluate("window.dispatchEvent(new Event('pagehide'))")
    ok('pagehide flushes immediately',pg.evaluate("window.__w")==1)
    # sheets
    for t in ['story','coll','mast']:
        pg.click(f'[data-t={t}]');pg.wait_for_timeout(250)
        ok('sheet '+t,pg.locator('#sheet h2').count()==1)
        pg.click('#closeX');pg.wait_for_timeout(200)
    setst("o=>{o.coins=1000}");reload()
    pg.click('[data-t=mast]');pg.wait_for_timeout(200);pg.locator('.buy').first.click();pg.wait_for_timeout(100)
    ok('mastery purchase',st()['mast']['lucky']==1 and st()['coins']==960)
    pg.click('#closeX')
    # persistence
    c0=st()['coins'];reload();ok('persistence',st()['coins']==c0 and pg.inner_text('#coins')==str(c0))
    # reset
    pg.click('[data-t=mast]');pg.wait_for_timeout(200);ok('reset button is not in mastery',pg.locator('#rst').count()==0);pg.click('#closeX');pg.wait_for_timeout(100)
    pg.click('#gear');pg.wait_for_timeout(200);ok('reset button lives in settings',pg.locator('#rst').count()==1 and 'заново' in pg.locator('#rst').inner_text())
    pg.click('#rst');ok('first tap asks for confirmation and keeps progress',pg.locator('#rst.sure').count()==1 and st()['served']>0);pg.click('#rst');pg.wait_for_timeout(200)
    s=st();ok('reset',s['coins']==0 and s['served']==0)
    # landscape overlay
    pg.set_viewport_size({'width':860,'height':400});pg.wait_for_timeout(100)
    ok('landscape overlay',pg.evaluate("getComputedStyle(document.getElementById('rot')).display")=='grid')
    b.close()
bad=[n for n,c in res if not c]
for n,c in res:print(('PASS ' if c else 'FAIL ')+n)
print('page errors:',errs)
print('RESULT:', 'ALL OK' if not bad and not errs else 'FAILURES %s'%bad)
