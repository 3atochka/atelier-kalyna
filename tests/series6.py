import sys,json
from playwright.sync_api import sync_playwright
f=sys.argv[1];res=[]
def ok(n,c):res.append(bool(c));print(('PASS ' if c else 'FAIL ')+n)
K=['merge','spawn','serve','crown','collect','friends','vip','daily','streak','sell','mastery','story','design','rank','gift','stash']
MAXED={k:3 for k in K}
def base(**kw):
    s={'v':3,'grid':[None]*42,'ser':6,'coins':0,'served':30,'orders':[{'name':'Дарина','need':[{'c':0,'l':2}]},{'name':'Оксана','need':[{'c':2,'l':2}]},{'name':'Єва','need':[{'c':4,'l':2}]}],'mast':{'lucky':0,'twin':0},'seen':{},'chap':4,'chapSeen':4,'ach':dict(MAXED),'achSeen':dict(MAXED)}
    s.update(kw);return s
def mk(b,state,w=393,h=727):
    ctx=b.new_context(viewport={'width':w,'height':h},timezone_id='Europe/Kyiv',device_scale_factor=2)
    ctx.add_init_script("if(!localStorage.getItem('s')){localStorage.setItem('s','1');localStorage.setItem('atelier-kalyna-v3',%s)}"%json.dumps(json.dumps(state)))
    pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.route('**/fonts.g*/**',lambda r:r.abort());pg.goto('file://'+f);pg.wait_for_timeout(350);return pg,errs
def st(pg):return json.loads(pg.evaluate("(()=>{window.dispatchEvent(new Event('pagehide'));return localStorage.getItem('atelier-kalyna-v3')})()"))
def cells(pg):return pg.locator('#board .cell')
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=__import__('os').environ.get('CHROME','/usr/bin/google-chrome'),args=['--no-sandbox'])
    # 1. відкриття на 22-му клієнті
    s=base(ser=5,served=21,grid=[{'c':0,'l':2}]+[None]*41)
    pg,errs=mk(b,s);pg.locator('.ord').first.locator('.serve').click();pg.wait_for_timeout(250)
    a=st(pg)
    ok('22nd client unlocks the 6th series',a['ser']==6 and a['served']==22)
    ok('new chest appears on the board',any(x and x['c']==17 and x['l']==1 for x in a['grid']))
    ok('message announces Книги','Книги' in pg.locator('#st').inner_text())
    ok('chest icon is drawn',pg.locator('#board .item.chest svg.ic').count()>=1 and errs==[]);pg.context.close()
    # 2. не раніше
    s=base(ser=5,served=20,grid=[{'c':0,'l':2}]+[None]*41)
    pg,errs=mk(b,s);pg.locator('.ord').first.locator('.serve').click();pg.wait_for_timeout(250)
    a=st(pg);ok('21 clients: still 5 series, no chest 17',a['ser']==5 and a['served']==21 and not any(x and x['c']==17 for x in a['grid']));pg.context.close()
    # 3. старе збереження з 22+ клієнтами отримує серію при вході
    s=base(ser=5,served=30,grid=[None]*42)
    pg,errs=mk(b,s);a=st(pg)
    ok('old save with served>=22 unlocks on load',a['ser']==6 and any(x and x['c']==17 for x in a['grid']) and errs==[]);pg.context.close()
    # 4. скриня видає лише книги й канцелярію
    s=base(grid=[{'c':17,'l':3}]+[None]*41,mast={'lucky':0,'twin':0})
    pg,errs=mk(b,s)
    for i in range(14):
        cells(pg).nth(0).click();pg.wait_for_timeout(30)
    a=st(pg);got=[x for x in a['grid'] if x and x['c']!=17]
    ok('chest produced items (%d)'%len(got),len(got)>=10)
    ok('only chains 15/16 are produced',all(x['c'] in (15,16) for x in got))
    ok('both chains show up over many taps',len({x['c'] for x in got})==2);pg.context.close()
    # 5. злиття, корона, чужі ланцюжки не зливаються
    s=base(grid=[{'c':15,'l':5},{'c':15,'l':5},{'c':16,'l':5},{'c':16,'l':5},{'c':15,'l':1},{'c':16,'l':1}]+[None]*36,stats={'merge':0,'spawn':0,'sell':0,'crown':0,'vip':0,'quest':0,'streak':0})
    pg,errs=mk(b,s)
    cells(pg).nth(0).click();cells(pg).nth(1).click();pg.wait_for_timeout(150)
    cells(pg).nth(2).click();cells(pg).nth(3).click();pg.wait_for_timeout(150)
    a=st(pg);ok('books and stationery top out at level 6 (2 crowns)',a['grid'][1]=={'c':15,'l':6} and a['grid'][3]=={'c':16,'l':6} and a['stats']['crown']==2)
    a_=cells(pg).nth(4).bounding_box();c_=cells(pg).nth(5).bounding_box()
    pg.mouse.move(a_['x']+20,a_['y']+20);pg.mouse.down();pg.mouse.move(c_['x']+20,c_['y']+20,steps=6);pg.mouse.up();pg.wait_for_timeout(150)
    a=st(pg);ok('book and pen of the same level do not merge (they swap)',a['grid'][4]=={'c':16,'l':1} and a['grid'][5]=={'c':15,'l':1});pg.context.close()
    # 6. підсвітка скрині серії при виборі предмета
    s=base(grid=[{'c':16,'l':2},{'c':17,'l':1},{'c':12,'l':1}]+[None]*39)
    pg,errs=mk(b,s);cells(pg).nth(0).click();pg.wait_for_timeout(100)
    ok('selecting stationery hints only the book chest',pg.locator('#board .item.chest.hint').count()==1 and cells(pg).nth(1).locator('.item.hint').count()==1);pg.context.close()
    # 7. замовлення: серія 6 приймається лише коли відкрита
    s=base(ser=6,grid=[{'c':15,'l':2},{'c':16,'l':3}]+[None]*40,orders=[{'name':'Дарина','need':[{'c':15,'l':2},{'c':16,'l':3}]},{'name':'Оксана','need':[{'c':2,'l':2}]},{'name':'Єва','need':[{'c':4,'l':2}]}])
    pg,errs=mk(b,s);a=st(pg)
    ok('order with new-series items survives when series is open',a['orders'][0]['need']==[{'c':15,'l':2},{'c':16,'l':3}])
    pg.locator('.ord').first.locator('.serve').click();pg.wait_for_timeout(200)
    a=st(pg);ok('and can be served',a['served']==31 and a['grid'][0] is None and a['grid'][1] is None);pg.context.close()
    s=base(ser=5,served=10,orders=[{'name':'Дарина','need':[{'c':15,'l':2}]},{'name':'Оксана','need':[{'c':2,'l':2}]},{'name':'Єва','need':[{'c':4,'l':2}]}])
    pg,errs=mk(b,s);a=st(pg)
    ok('order from a locked series is replaced',all(n['c']<10 for o in a['orders'] for n in o['need']) and errs==[]);pg.context.close()
    # 8. нові замовлення з усіх шести серій
    s=base(coins=100000,ser=6)
    pg,errs=mk(b,s);seen=set()
    for i in range(120):
        pg.locator('.swap:not([disabled])').nth(i%3).click();pg.wait_for_timeout(10)
        for o in st(pg)['orders']:
            for n in o['need']:seen.add(n['c'])
    ok('generated orders use chains 15 and 16',{15,16}<=seen and seen<=set(range(10))|{15,16});pg.context.close()
    # 9. колекція
    s=base(seen={**{f'15-{l}':1 for l in range(1,7)},**{f'16-{l}':1 for l in range(1,3)},'17-1':1})
    pg,errs=mk(b,s);pg.click('[data-t=coll]');pg.wait_for_timeout(150)
    if pg.locator('[data-cm=it].on').count()==0:pg.click('[data-cm=it]')
    ok('7 series tabs',pg.locator('.stab').count()==7)
    pg.click('[data-ser="5"]');pg.wait_for_timeout(150)
    ok('series 6 shows 3 rows: Книги/Канцелярія/Скриня',pg.locator('.chbar').count()==3 and 'Книги' in pg.locator('.chbar').nth(0).inner_text() and 'Канцелярія' in pg.locator('.chbar').nth(1).inner_text() and 'Скриня' in pg.locator('.chbar').nth(2).inner_text())
    ok('progress counts: 6/6, 2/6, 1/3',[pg.locator('.chbar b').nth(i).inner_text() for i in range(3)]==['6/6','2/6','1/3'])
    pg.locator('.ct[data-n="15-4"]').click();ok('tap shows name Роман',pg.locator('#colInfo').inner_text().startswith('Роман'))
    ok('no page errors (collection)',errs==[]);pg.context.close()
    s=base(ser=5,served=10)
    pg,errs=mk(b,s);pg.click('[data-t=coll]');pg.wait_for_timeout(150)
    if pg.locator('[data-cm=it].on').count()==0:pg.click('[data-cm=it]')
    ok('locked series tab is dimmed',pg.locator('.stab.lk').count()==2 and pg.locator('.stab').nth(5).get_attribute('class').find('lk')>=0);pg.context.close()
    # 10. купець з трьох книжкових шаф
    s=base(grid=[{'c':15,'l':6}]*3+[None]*39)
    pg,errs=mk(b,s);ok('vip appears for 3 libraries',pg.locator('.ord.vip').count()==1)
    pg.locator('.ord.vip .serve').click();pg.wait_for_timeout(200)
    a=st(pg);ok('vip takes the 3 libraries',not any(x and x['c']==15 for x in a['grid']) and errs==[]);pg.context.close()
    # 11. вузькі екрани, сітка вкладок без переповнення
    for w,h in [(320,568),(360,640)]:
        pg,errs=mk(b,base(seen={'15-1':1}),w,h);pg.click('[data-t=coll]');pg.wait_for_timeout(150)
        if pg.locator('[data-cm=it].on').count()==0:pg.click('[data-cm=it]')
        pg.click('[data-ser="5"]');pg.wait_for_timeout(100)
        bad=pg.evaluate("(()=>{const sh=document.getElementById('sheet');return sh.scrollWidth>sh.clientWidth+1||[...sh.querySelectorAll('.stab')].some(t=>t.scrollWidth>t.clientWidth+1)})()")
        ok('no overflow in collection at %d'%w,not bad and errs==[]);pg.context.close()
    b.close()
print('RESULT:','ALL OK' if all(res) else 'FAILURES');sys.exit(0 if all(res) else 1)
