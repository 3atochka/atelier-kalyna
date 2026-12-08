import sys,json,collections
from playwright.sync_api import sync_playwright
f=sys.argv[1];res=[]
def ok(n,c):res.append(bool(c));print(('PASS ' if c else 'FAIL ')+n)
NAMES=['Дарина','Оксана','Єва','Мар’яна','Наталка','Злата','Олеся','Уляна']
AFF={'Дарина':5,'Оксана':1,'Єва':0,'Мар’яна':2,'Наталка':4,'Злата':0,'Олеся':2,'Уляна':1}
def tt():
    import datetime;return datetime.date.today().isoformat()
def base(**kw):
    g=[None]*42
    s={'v':3,'grid':g,'ser':5,'coins':0,'served':20,'orders':[{'name':'Дарина','need':[{'c':0,'l':2}]},{'name':'Оксана','need':[{'c':2,'l':2}]},{'name':'Єва','need':[{'c':4,'l':2}]}],'mast':{'lucky':0,'twin':0},'seen':{},'chap':4,'chapSeen':4}
    s['ach']={k:3 for k in ['merge','spawn','serve','crown','collect','friends','vip','daily','streak','sell','mastery','story','design','rank','gift','stash']};s['achSeen']=dict(s['ach']);s.update(kw);return s
def mk(b,state,w=393,h=727):
    ctx=b.new_context(viewport={'width':w,'height':h},timezone_id='Europe/Kyiv',device_scale_factor=2)
    ctx.add_init_script("if(!localStorage.getItem('s')){localStorage.setItem('s','1');localStorage.setItem('atelier-kalyna-v3',%s)}"%json.dumps(json.dumps(state)))
    pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.route('**/fonts.g*/**',lambda r:r.abort());pg.goto('file://'+f);pg.wait_for_timeout(350);return pg,errs
def st(pg):return json.loads(pg.evaluate("(()=>{window.dispatchEvent(new Event('pagehide'));return localStorage.getItem('atelier-kalyna-v3')})()"))
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=__import__('os').environ.get('CHROME','/usr/bin/google-chrome'),args=['--no-sandbox'])
    # 1. портрети в замовленнях
    pg,errs=mk(b,base())
    ok('known clients show a portrait',pg.locator('.ord .av.face svg').count()==3)
    ok('portrait has no stray letter',pg.locator('.ord .av.face').first.inner_text().strip()=='')
    pg.context.close()
    # 2. невідоме імʼя: літера, без ін’єкції
    s=base();s['orders'][0]['name']='Ярина';s['orders'][1]['name']='<b onmouseover=1>X</b>'
    pg,errs=mk(b,s)
    ok('legacy/unknown name falls back to letter',pg.locator('.ord .av').first.inner_text().strip()=='Я' and pg.locator('.ord .av.face').count()==1)
    ok('unknown names are escaped',pg.locator('.ord .nm b').count()==0 and '<b onmouseover=1>' in pg.locator('.ord .nm').nth(1).inner_text() and errs==[]);pg.context.close()
    # 3. нові замовлення використовують лише відомі імена і мають уподобання
    s=base(coins=100000,ser=6)
    pg,errs=mk(b,s)
    cnt=collections.Counter();first=collections.defaultdict(collections.Counter)
    for i in range(160):
        pg.locator('.swap:not([disabled])').nth(i%3).click();pg.wait_for_timeout(15)
        for o in st(pg)['orders']:
            cnt[o['name']]+=1;first[o['name']][o['need'][0]['c']//2 if o['need'][0]['c']<10 else 5]+=1
    ok('orders use the roster names only',set(cnt)<=set(NAMES+['Дарина','Оксана','Єва']))
    ok('every client appears',all(cnt[n]>=15 for n in NAMES))
    fav_share={n:sum(1 for k,v in first[n].items() if k==AFF[n] for _ in range(v))/max(1,sum(first[n].values())) for n in NAMES}
    # перша позиція в need відсортована за c, тому дивимось «чи є улюблена серія серед потрібних»
    pg.context.close()
    pg,errs=mk(b,s);has=collections.Counter();tot=collections.Counter()
    for i in range(420):
        pg.locator('.swap:not([disabled])').nth(i%3).click();pg.wait_for_timeout(15)
        for o in st(pg)['orders']:
            tot[o['name']]+=1;has[o['name']]+=any((n['c']//2 if n['c']<10 else 5)==AFF[o['name']] for n in o['need'])
    good=[n for n in NAMES if has[n]/tot[n]>=.5]
    ok('clients favour their own series (>=50%% of orders; got %s)'%{n:round(has[n]/tot[n],2) for n in NAMES},len(good)==8)
    pg.context.close()
    # 4. дружба: лічильник, фрази, нагорода за історію
    g=[None]*42;g[0]={'c':0,'l':2};g[1]={'c':0,'l':2};g[2]={'c':0,'l':2}
    s=base(grid=g,coins=0,cli={'Дарина':2},cliSeen={},orders=[{'name':'Дарина','need':[{'c':0,'l':2}]},{'name':'Оксана','need':[{'c':2,'l':2}]},{'name':'Єва','need':[{'c':4,'l':2}]}])
    pg,errs=mk(b,s);pg.locator('.ord').first.locator('.serve').click();pg.wait_for_timeout(250);r=st(pg)
    ok('friendship counter increments',r['cli']['Дарина']==3)
    ok('story unlock pays prize (+20 on top of order reward 6)',r['coins']==6+20)
    ok('unlock message names the client',pg.locator('#st').inner_text().startswith('Дарина: нова історія'))
    ok('badge shows unseen story',pg.locator('#dot').is_visible())
    # 5. вкладка «Клієнти»
    pg.click('[data-t=story]');pg.wait_for_timeout(250)
    ok('opens on clients tab when only a client story is new',pg.locator('.seg button.on').inner_text().strip().startswith('Клієнти'))
    ok('8 client cards',pg.locator('.cl').count()==8)
    ok('portraits in cards',pg.locator('.cl .av.big svg').count()==8)
    pg.locator('[data-cl="Дарина"]').click();pg.wait_for_timeout(150)
    ok('expanding shows exactly the unlocked story',pg.locator('.cl.open .ch').count()==1 and 'Дарина щоразу' in pg.locator('.cl.open').inner_text())
    ok('locked info shows remaining orders','ще 5' in pg.locator('.clc').inner_text())
    ok('hearts reflect level',pg.locator('[data-cl="Дарина"] .hearts i.on').count()==1)
    ok('opened tab clears badge',pg.locator('#dot').is_hidden())
    pg.locator('[data-cl="Дарина"]').click();pg.wait_for_timeout(100)
    ok('card collapses again',pg.locator('.cl.open').count()==0)
    pg.locator('[data-sg=ch]').click();pg.wait_for_timeout(150)
    ok('chapters tab still works',pg.locator('#sheet .ch').count()>=1 and pg.locator('.cl').count()==0)
    ok('seen state persisted',st(pg)['cliSeen'].get('Дарина')==1)
    ok('no errors',errs==[]);pg.context.close()
    # 6. пороги 3/8/15 та нагороди 20/30/50
    for before,li,prize in [(7,1,30),(14,2,50)]:
        s2=base(grid=g,coins=0,cli={'Дарина':before})
        pg,errs=mk(b,s2);pg.locator('.ord').first.locator('.serve').click();pg.wait_for_timeout(250);r=st(pg)
        ok(f'threshold {before+1} pays +{prize}',r['coins']==6+prize);pg.context.close()
    # 7. «Купець» (VIP) і невідомі імена не дають дружби
    g3=[None]*42
    for i in range(3):g3[i]={'c':0,'l':7}
    s3=base(grid=g3,cli={})
    pg,errs=mk(b,s3);pg.locator('.ord.vip .serve').click();pg.wait_for_timeout(250)
    ok('VIP buyer does not touch friendship',st(pg)['cli']=={});pg.context.close()
    s4=base(grid=g,cli={});s4['orders'][0]['name']='Ярина'
    pg,errs=mk(b,s4);pg.locator('.ord').first.locator('.serve').click();pg.wait_for_timeout(250)
    ok('unknown client serves normally, no friendship',st(pg)['cli']=={} and 'Замовлення виконано' in pg.locator('#st').inner_text());pg.context.close()
    # 8. подяка зі списку фраз
    pg,errs=mk(b,base(grid=g,cli={}));pg.locator('.ord').first.locator('.serve').click();pg.wait_for_timeout(250)
    ok('thanks line shown',pg.locator('#st').inner_text().startswith('Дарина: «'));pg.context.close()
    # 9. биті дані дружби лагодяться
    for j in [None,'abc',{'Дарина':-4,'Хтось':9,'Оксана':'x'},{'Дарина':1e9},[1,2]]:
        pg,errs=mk(b,base(cli=j,cliSeen=j))
        r=st(pg);ok('corrupt friendship data repaired: '+json.dumps(j,ensure_ascii=False)[:30],errs==[] and all(k in NAMES and isinstance(v,int) and v>0 for k,v in r['cli'].items()) and 'Хтось' not in r['cli'])
        pg.context.close()
    # 10. картки на вузькому екрані: нічого не вилазить, текст читається
    s5=base(cli={n:16 for n in NAMES})
    for w,h in [(320,568),(360,640),(393,727)]:
        pg,errs=mk(b,s5,w,h);pg.click('[data-t=story]');pg.click('[data-sg=cl]');pg.locator('[data-cl="Мар’яна"]').click();pg.wait_for_timeout(200)
        ov=pg.evaluate("()=>{const s=document.getElementById('sheet');return s.scrollWidth>s.clientWidth+1}")
        ok(f'clients sheet fits width {w}',not ov and pg.locator('.cl.open .ch').count()==3)
        if w==393:pg.screenshot(path='/tmp/clients.png')
        pg.context.close()
    b.close()
print('RESULT:','ALL OK' if all(res) else f'{res.count(False)} FAILURES');sys.exit(0 if all(res) else 1)
