import sys,json,http.server,threading,os,functools
from playwright.sync_api import sync_playwright
f=sys.argv[1];res=[]
def ok(n,c):res.append(bool(c));print(('PASS ' if c else 'FAIL ')+n)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=os.path.dirname(os.path.abspath(f))))
threading.Thread(target=srv.serve_forever,daemon=True).start()
URL='http://127.0.0.1:%d/%s'%(srv.server_address[1],os.path.basename(f))
g=[None]*42;g[20]={'c':10,'l':1};g[21]={'c':11,'l':1}
S={'v':3,'grid':g,'ser':5,'coins':5,'served':3,'orders':[{'name':'Ева','need':[{'c':0,'l':2}]},{'name':'Оксана','need':[{'c':2,'l':2}]},{'name':'Злата','need':[{'c':4,'l':2}]}],'mast':{'lucky':0,'twin':0},'seen':{},'chap':1,'chapSeen':1}
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=__import__('os').environ.get('CHROME','/usr/bin/google-chrome'),args=['--no-sandbox'])
    ctx=b.new_context(viewport={'width':400,'height':860},timezone_id='Europe/Kyiv')
    ctx.add_init_script("if(!localStorage.getItem('s')){localStorage.setItem('s','1');localStorage.setItem('atelier-kalyna-v3',%s)}"%json.dumps(json.dumps(S)))
    A=ctx.new_page();B=ctx.new_page();errs=[]
    for pg in (A,B):
        pg.on('pageerror',lambda e:errs.append(str(e)));pg.route('**/fonts.g*/**',lambda r:r.abort());pg.goto(URL);pg.wait_for_timeout(500)
    items=lambda pg:pg.locator('#board .item').count()
    n0=items(A)
    # A грає: два предмети зі скринь
    A.locator('#board .cell').nth(20).click();A.wait_for_timeout(150);A.locator('#board .cell').nth(20).click();A.wait_for_timeout(700)
    nA=items(A);ok('tab A got new items',nA>n0)
    # користувач перемикається на вкладку B (вона була у фоні зі старим станом)
    B.bring_to_front();B.evaluate("document.dispatchEvent(new Event('visibilitychange'))");B.wait_for_timeout(300)
    ok('tab B shows what tab A did after switching back',items(B)==nA)
    # B теж грає: прогрес A не має зникнути
    B.locator('#board .cell').nth(21).click();B.wait_for_timeout(700)
    A.bring_to_front();A.evaluate("document.dispatchEvent(new Event('visibilitychange'))");A.wait_for_timeout(300)
    ok('progress from both tabs is kept',items(A)>nA and items(A)==items(B))
    # живе оновлення без перемикання (подія storage)
    A.locator('#board .cell').nth(20).click();A.wait_for_timeout(700);B.wait_for_timeout(300)
    ok('other tab updates live (storage event)',items(B)==items(A))
    # скидання в одній вкладці підхоплює інша
    A.click('[data-t=mast]');A.click('#rst');A.click('#rst');A.wait_for_timeout(700);B.wait_for_timeout(300)
    ok('reset in one tab is picked up by the other',B.locator('#coins').inner_text()=='0' and items(B)==items(A))
    ok('no errors',errs==[])
    b.close()
print('RESULT:','ALL OK' if all(res) else f'{res.count(False)} FAILURES');sys.exit(0 if all(res) else 1)
