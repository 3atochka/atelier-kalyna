import sys,json,random,time
from playwright.sync_api import sync_playwright
f=sys.argv[1];seed=int(sys.argv[2]);steps=int(sys.argv[3])
random.seed(seed)
LEN=[7,5,7,6,7,6,6,6,5,5]+[3]*5
errs=[];bad=[]
def check(pg,tag):
    raw=pg.evaluate("(()=>{window.dispatchEvent(new Event('pagehide'));return localStorage.getItem('atelier-kalyna-v3')})()")
    try:s=json.loads(raw)
    except Exception as e:bad.append((tag,'unparseable state',str(raw)[:40]));return None
    g=s['grid']
    if len(g)!=42:bad.append((tag,'grid len',len(g)))
    for x in g:
        if x is not None and not(0<=x['c']<15 and 1<=x['l']<=LEN[x['c']]):bad.append((tag,'bad item',x))
    if not(isinstance(s['coins'],int) and s['coins']>=0):bad.append((tag,'coins',s['coins']))
    if len(s['orders'])!=3+(1 if s.get('slot') else 0):bad.append((tag,'orders',len(s['orders'])))
    for o in s['orders']:
        if not o['need'] or any(not(0<=n['c']<2*s['ser'] and 1<=n['l']<=LEN[n['c']]) for n in o['need']):bad.append((tag,'order need',o))
    if not(3<=s['ser']<=5):bad.append((tag,'ser',s['ser']))
    for x in g:
        if x and f"{x['c']}-{x['l']}" not in s['seen']:bad.append((tag,'unseen item on board',x))
    # DOM == state
    d=pg.evaluate("""()=>({cells:document.querySelectorAll('#board .cell').length,items:document.querySelectorAll('#board .cell .item').length,
      coins:document.getElementById('coins').textContent,served:document.getElementById('served').textContent,
      ghosts:document.querySelectorAll('.ghost').length,over:document.querySelectorAll('.over').length,fx:document.querySelectorAll('#fx > *').length,
      free:document.getElementById('free').textContent})""")
    if d['cells']!=42:bad.append((tag,'dom cells',d['cells']))
    if d['items']!=sum(1 for x in g if x):bad.append((tag,'dom items',d['items'],'state',sum(1 for x in g if x)))
    if d['coins']!=str(s['coins']):bad.append((tag,'dom coins',d['coins'],s['coins']))
    if str(s['served']) not in d['served']:bad.append((tag,'dom served',d['served'],s['served']))
    if d['ghosts']:bad.append((tag,'orphan ghost',d['ghosts']))
    if d['free']!='Вільно: '+str(sum(1 for x in g if not x)):bad.append((tag,'free label',d['free']))
    return s
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=__import__('os').environ.get('CHROME','/usr/bin/google-chrome'),args=['--no-sandbox'])
    ctx=b.new_context(viewport={'width':400,'height':860});pg=ctx.new_page()
    pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('console',lambda m:errs.append('console:'+m.text) if m.type=='error' and 'ERR_FAILED' not in m.text else None)
    pg.route('**/fonts.g*/**',lambda r:r.abort());pg.goto(f if f.startswith('http') else 'file://'+f);pg.wait_for_timeout(300)
    ctr=lambda i:pg.evaluate("i=>{const r=document.querySelectorAll('#board .cell')[i].getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]}",i)
    def tap(i):
        x,y=ctr(i);pg.mouse.move(x,y);pg.mouse.down();pg.mouse.up()
    def drag(i,j,dy=18):
        x,y=ctr(i);tx,ty=ctr(j);pg.mouse.move(x,y);pg.mouse.down();pg.mouse.move(x+12,y+4,steps=2);pg.mouse.move(tx,ty+dy,steps=4);pg.mouse.up()
    stats={'serve':0,'merge':0,'spawn':0,'sell':0,'rand':0,'sheet':0};last_prog=0;best=0;t0=time.time()
    pg.locator('#board .cell').nth(37).click();pg.wait_for_timeout(100)
    s=check(pg,'init')
    for n in range(steps):
        s=check(pg,f'step{n-1}')
        if s is None:break
        g=s['grid'];free=[i for i,x in enumerate(g) if not x]
        r=random.random()
        ready=pg.locator('.serve:not([disabled])')
        try:
            if r<.12 and ready.count():
                ready.first.click();stats['serve']+=1
            elif r<.55:
                pairs=[(i,j) for i in range(42) for j in range(i+1,42) if g[i] and g[j] and g[i]==g[j] and g[i]['l']<LEN[g[i]['c']]]
                if pairs:i,j=random.choice(pairs);drag(i,j);stats['merge']+=1
                elif free:
                    ch=[i for i,x in enumerate(g) if x and x['c']>=10]
                    if ch:tap(random.choice(ch));stats['spawn']+=1
                else:
                    cand=[i for i,x in enumerate(g) if x and x['c']<10]
                    if cand:
                        i=min(cand,key=lambda k:g[k]['l']);tap(i);pg.click('#sell');stats['sell']+=1
            elif r<.7:
                ch=[i for i,x in enumerate(g) if x and x['c']>=10]
                if ch and free:tap(random.choice(ch));stats['spawn']+=1
            elif r<.9:
                i,j=random.randrange(42),random.randrange(42);stats['rand']+=1
                (tap(i) if random.random()<.4 else drag(i,j,random.choice([0,18,-10,30])))
            elif r<.93:
                if free==[] or random.random()<.5:
                    cand=[i for i,x in enumerate(g) if x and x['c']<10]
                    if cand:tap(random.choice(cand));pg.click('#sell');stats['sell']+=1
            elif r<.96:
                pg.locator('.swap:not([disabled])').first.click(timeout=300) if pg.locator('.swap:not([disabled])').count() else None
            else:
                t=random.choice(['story','coll','mast']);pg.click(f'[data-t={t}]');stats['sheet']+=1
                if t=='mast' and pg.locator('.buy:not([disabled])').count():pg.locator('.buy:not([disabled])').first.click()
                pg.click('#closeX')
        except Exception as e:
            errs.append(f'step {n} action error: {str(e)[:120]}')
        if s['served']>best:best=s['served'];last_prog=n
        if n-last_prog>400 and not any('stuck' in str(x) for x in bad):bad.append((n,'no progress for 400 steps; served',s['served'],'free',len(free)))
        if len(bad)>12:break
    s=check(pg,'final')
    print(f'seed {seed}: {n+1} steps in {time.time()-t0:.0f}s | served {s["served"]} coins {s["coins"]} ser {s["ser"]} mast {s["mast"]} | actions {stats}')
    print('INVARIANT VIOLATIONS:',bad[:12] if bad else 'none')
    print('PAGE ERRORS:',errs[:10] if errs else 'none')
    b.close()
sys.exit(1 if bad or errs else 0)
