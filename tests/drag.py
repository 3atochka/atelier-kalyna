import sys,json
from playwright.sync_api import sync_playwright
f=sys.argv[1];res=[]
def ok(n,c):res.append(bool(c));print(('PASS ' if c else 'FAIL ')+n)
def seed(grid):return {'v':3,'grid':grid,'ser':5,'coins':0,'served':7,'orders':[{'name':'A','need':[{'c':9,'l':5}]},{'name':'B','need':[{'c':9,'l':5}]},{'name':'C','need':[{'c':9,'l':5}]}],'mast':{'lucky':0,'twin':0},'seen':{},'chap':1,'chapSeen':1}
def run(vp,tag):
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path=__import__('os').environ.get('CHROME','/usr/bin/google-chrome'),args=['--no-sandbox'])
        def fresh(grid):
            ctx=b.new_context(viewport=vp);ctx.add_init_script("if(!localStorage.getItem('s')){localStorage.setItem('s','1');localStorage.setItem('atelier-kalyna-v3',%s)}"%json.dumps(json.dumps(seed(grid))))
            pg=ctx.new_page();pg.route('**/fonts.g*/**',lambda r:r.abort());pg.goto('file://'+f);pg.wait_for_timeout(300);return pg
        def box(pg,i):
            r=pg.evaluate("i=>{const r=document.querySelectorAll('#board .cell')[i].getBoundingClientRect();return [r.left,r.top,r.width,r.height]}",i);return r
        def ctr(pg,i):
            l,t,w,h=box(pg,i);return l+w/2,t+h/2,w
        def drag(pg,i,dx,dy,j,steps=8):
            sx,sy,w=ctr(pg,i);tx,ty,_=ctr(pg,j)
            pg.mouse.move(sx,sy);pg.mouse.down();pg.mouse.move(sx+20,sy+5,steps=3)
            pg.mouse.move(tx+dx,ty+dy,steps=steps);return pg
        def state(pg):
            pg.evaluate("window.dispatchEvent(new Event('pagehide'))");return json.loads(pg.evaluate("localStorage.getItem('atelier-kalyna-v3')"))['grid']
        def lv(pg,i):
            g=state(pg);return g[i]
        # 1: призвідник точно над ціллю (привид на 18px вище пальця => палець нижче центру)
        g=[None]*42;g[7]={'c':0,'l':1};g[8]={'c':0,'l':1}
        pg=fresh(g);_,_,w=ctr(pg,8)
        drag(pg,7,0,GH:=18,8);pg.mouse.up();pg.wait_for_timeout(150)
        ok(tag+' merge when ghost is centred on target',(lv(pg,8) or {}).get('l')==2 and lv(pg,7) is None)
        # 2: палець ЦЕНТРОМ на цілі (привид вище на 18px) все ще зливає
        pg=fresh(g);drag(pg,7,0,0,8);pg.mouse.up();pg.wait_for_timeout(150)
        ok(tag+' merge when finger is centred on target',(lv(pg,8) or {}).get('l')==2)
        # 3: промах у проміжок між клітинками (праворуч від цілі) зливає, бо сусід порожній
        pg=fresh(g);drag(pg,7,w*.5+3,GH,8);pg.mouse.up();pg.wait_for_timeout(150)
        ok(tag+' merge when dropped in the gap beside target',(lv(pg,8) or {}).get('l')==2)
        # 4: рівновіддалено між ціллю і порожньою клітинкою -> перевага у тієї, з якою зливається
        g2=[None]*42;g2[7]={'c':0,'l':1};g2[8]={'c':0,'l':1}
        pg=fresh(g2);drag(pg,7,-(w+6)/2,GH,8);pg.mouse.up();pg.wait_for_timeout(150)
        ok(tag+' tie between empty cell and merge target -> merge',(lv(pg,8) or {}).get('l')==2)
        # 5: підсвітка зелена, коли зіллється
        pg=fresh(g);drag(pg,7,0,GH,8);pg.wait_for_timeout(50)
        ok(tag+' merge target highlighted (.over.mg)',pg.locator('#board .cell.over.mg').count()==1)
        pg.mouse.up()
        # 6: різні предмети: нічого не зливається, але міняються місцями
        g3=[None]*42;g3[7]={'c':0,'l':1};g3[8]={'c':2,'l':1}
        pg=fresh(g3);drag(pg,7,0,GH,8);pg.mouse.up();pg.wait_for_timeout(150)
        gg=state(pg);ok(tag+' non-matching items swap',gg[7]['c']==2 and gg[8]['c']==0)
        # 7: відпускання далеко за межами поля (над шапкою) нічого не змінює
        pg=fresh(g);sx,sy,_=ctr(pg,7);pg.mouse.move(sx,sy);pg.mouse.down();pg.mouse.move(sx+10,sy,steps=2);pg.mouse.move(200,30,steps=6);pg.mouse.up();pg.wait_for_timeout(150)
        gg=state(pg);ok(tag+' drop outside board does nothing',gg[7] and gg[7]['l']==1 and gg[8]['l']==1)
        # 8: продаж: відпускання біля кнопки «Продати» (привид трохи вище)
        pg=fresh(g);sr=pg.evaluate("(()=>{const r=document.getElementById('sell').getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]})()")
        sx,sy,_=ctr(pg,7);pg.mouse.move(sx,sy);pg.mouse.down();pg.mouse.move(sx+10,sy,steps=2);pg.mouse.move(sr[0],sr[1]-6,steps=8);pg.wait_for_timeout(50)
        ok(tag+' sell highlight',pg.evaluate("document.getElementById('sell').classList.contains('over')"))
        pg.mouse.up();pg.wait_for_timeout(150);gg=state(pg);ok(tag+' item sold',gg[7] is None)
        # 9: нижній ряд не плутається з «Продати»
        g4=[None]*42;g4[35]={'c':0,'l':1};g4[34]={'c':0,'l':1}
        pg=fresh(g4);drag(pg,35,0,GH,34);pg.mouse.up();pg.wait_for_timeout(150)
        gg=state(pg);ok(tag+' bottom-row merge not stolen by sell',gg[34] and gg[34]['l']==2 and gg[35] is None)
        b.close()
run({'width':400,'height':860},'400x860')
run({'width':360,'height':640},'360x640')
print('RESULT:','ALL OK' if all(res) else 'FAILURES');sys.exit(0 if all(res) else 1)
