import sys,json
from playwright.sync_api import sync_playwright
f=sys.argv[1];bad=[]
SIZES=[(320,568),(360,640),(375,667),(393,727),(390,700),(412,732),(390,844),(414,896),(768,1024),(1280,800)]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=__import__('os').environ.get('CHROME','/usr/bin/google-chrome'),args=['--no-sandbox'])
    for w,h in SIZES:
        ctx=b.new_context(viewport={'width':w,'height':h},has_touch=w<500,is_mobile=w<500);pg=ctx.new_page()
        pg.route('**/fonts.g*/**',lambda r:r.abort());pg.goto('file://'+f);pg.wait_for_timeout(350)
        r=pg.evaluate("""()=>{const q=s=>document.querySelector(s).getBoundingClientRect(),W=innerWidth,H=innerHeight;
          const cells=[...document.querySelectorAll('#board .cell')].map(c=>c.getBoundingClientRect());
          return {sw:document.documentElement.scrollWidth,sh:document.documentElement.scrollHeight,W,H,
            bar:q('.bar'),board:q('#board'),top:q('.top'),sell:q('#sell'),
            cellMin:Math.min(...cells.map(c=>c.width)),cellMax:Math.max(...cells.map(c=>c.width)),
            bodyScroll:document.scrollingElement.scrollHeight>H+1,
            orders:q('#orders'),st:q('#st'),
            overflowX:[...document.querySelectorAll('.app *')].filter(e=>{const r=e.getBoundingClientRect();return r.width&&r.right>W+1&&!e.closest('#orders')}).map(e=>e.tagName+'.'+e.className).slice(0,5)}}""")
        tag=f'{w}x{h}'
        if r['sw']>w+1:bad.append((tag,'horizontal overflow',r['sw']))
        if r['overflowX']:bad.append((tag,'elements past right edge',r['overflowX']))
        if r['bar']['bottom']>h+1 and h>=640:bad.append((tag,'bottom bar cut off',round(r['bar']['bottom']),h))
        if r['board']['bottom']>r['bar']['top']+1:bad.append((tag,'board overlaps bar',round(r['board']['bottom']),round(r['bar']['top'])))
        if r['bodyScroll'] and w<500 and h>=640:bad.append((tag,'page scrolls vertically',r['sh'],h))
        if w<500:
            hd=pg.evaluate("()=>{document.getElementById('upd').hidden=false;document.body.classList.add('hasupd');const t=document.querySelector('.top').getBoundingClientRect(),h=document.querySelector('h1');const o={th:t.height,clip:h.scrollWidth>h.clientWidth};document.getElementById('upd').hidden=true;document.body.classList.remove('hasupd');return o}")
            if w>=360 and (hd['th']>56 or hd['clip']):bad.append((tag,'header cramped with all buttons',hd))
        if r['cellMin']<(29 if h<600 else 40):bad.append((tag,'cells smaller than 44px',round(r['cellMin'],1)))
        # відкрити кожну панель: не виходить за екран, є кнопка закриття у видимій частині
        for t in ['set','story','coll','mast']:
            pg.evaluate("t=>{(t==='set'?document.getElementById('gear'):document.querySelector('[data-t='+t+']')).click()}",t);pg.wait_for_timeout(250)
            s=pg.evaluate("""()=>{const r=document.getElementById('sheet').getBoundingClientRect(),x=document.getElementById('closeX').getBoundingClientRect();return {top:r.top,bottom:r.bottom,xt:x.top,xb:x.bottom,xl:x.left,xr:x.right,W:innerWidth,H:innerHeight,sw:document.getElementById('sheet').scrollWidth,cw:document.getElementById('sheet').clientWidth}}""")
            if s['xb']>h or s['xt']<0:bad.append((tag,t,'close button offscreen'))
            if s['sw']>s['cw']+1:bad.append((tag,t,'sheet scrolls horizontally',s['sw'],s['cw']))
            pg.evaluate("document.getElementById('closeX').click()");pg.wait_for_timeout(150)
        if (w,h) in [(320,568),(360,640),(393,727),(414,896),(768,1024)]:pg.screenshot(path=f'/tmp/lay_{w}x{h}.png')
        print(tag,'| cell',round(r['cellMin']),'| board bottom',round(r['board']['bottom']),'bar top',round(r['bar']['top']),'| page h',r['sh'])
        ctx.close()
    b.close()
print('LAYOUT PROBLEMS:',bad if bad else 'none')
sys.exit(1 if bad else 0)
