import sys,json
from playwright.sync_api import sync_playwright
f=sys.argv[1];res=[]
# localStorage під file:// іноді губиться при перезавантаженні сторінки, тому цей тест ганяємо через локальний http-сервер
if not f.startswith('http'):
    import http.server,threading,os,functools
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self,*a):pass
    srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=os.path.dirname(os.path.abspath(f))))
    threading.Thread(target=srv.serve_forever,daemon=True).start()
    f='http://127.0.0.1:%d/%s'%(srv.server_address[1],os.path.basename(f))
def ok(n,c):res.append(bool(c));print(('PASS ' if c else 'FAIL ')+n)
INIT="""window.__osc=0;const P=(window.AudioContext||window.webkitAudioContext).prototype,o=P.createOscillator;
P.createOscillator=function(){window.__osc++;return o.apply(this,arguments)};
window.__vib=0;navigator.vibrate=function(){window.__vib++;return true};
try{Object.defineProperty(navigator,'canShare',{value:undefined})}catch(e){}"""
def state(grid,**kw):
    s={'v':3,'grid':grid,'ser':5,'coins':50,'served':7,'orders':[{'name':'A','need':[{'c':0,'l':2}]},{'name':'B','need':[{'c':2,'l':2}]},{'name':'C','need':[{'c':4,'l':2}]}],'mast':{'lucky':1,'twin':0},'seen':{},'chap':1,'chapSeen':1}
    s['ach']={k:3 for k in ['merge','spawn','serve','crown','collect','friends','vip','daily','streak','sell','mastery','story','design','rank','gift','stash']};s['achSeen']=dict(s['ach']);s.update(kw);return s
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=__import__('os').environ.get('CHROME','/usr/bin/google-chrome'),args=['--no-sandbox'])
    ctx=b.new_context(viewport={'width':400,'height':860},accept_downloads=True)
    ctx.add_init_script(INIT)
    g=[None]*42;g[0]={'c':0,'l':1};g[1]={'c':0,'l':1};g[2]={'c':0,'l':6};g[3]={'c':0,'l':6};g[10]={'c':10,'l':1}
    ctx.add_init_script("if(!localStorage.getItem('seeded')){localStorage.setItem('seeded','1');localStorage.setItem('atelier-kalyna-v3',%s)}"%json.dumps(json.dumps(state(g))))
    pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/fonts.g*/**',lambda r:r.abort())
    pg.goto(f if f.startswith('http') else 'file://'+f);pg.wait_for_timeout(400)
    cells=pg.locator('#board .cell')
    # --- звук/частинки при зливанні
    pg.evaluate("window.__osc=0")
    cells.nth(0).click();cells.nth(1).click();pg.wait_for_timeout(60)
    ok('merge plays sound',pg.evaluate("window.__osc")>=2)
    ok('merge vibrates',pg.evaluate("window.__vib")>=1)
    ok('merge particles appear',pg.evaluate("document.querySelectorAll('#fx > *').length")>=6)
    pg.wait_for_timeout(1300)
    ok('particles cleaned up',pg.evaluate("document.querySelectorAll('#fx > *').length")==0)
    # корона: два предмети рівня 6 -> 7 (максимум)
    pg.evaluate("window.__osc=0")
    cells.nth(2).click();cells.nth(3).click();pg.wait_for_timeout(60)
    n=pg.evaluate("document.querySelectorAll('#fx > *').length")
    ok('crown burst is bigger',n>=18)
    ok('crown plays arpeggio (>=5 notes x2 osc)',pg.evaluate("window.__osc")>=5)
    pg.screenshot(path='/tmp/burst.png')
    pg.wait_for_timeout(1300)
    # скриня: спавн
    pg.evaluate("window.__osc=0");cells.nth(10).click();pg.wait_for_timeout(60)
    ok('chest spawn sound',pg.evaluate("window.__osc")>=1)
    # --- налаштування
    pg.wait_for_timeout(1200)
    pg.click('#gear');pg.wait_for_timeout(250)
    ok('settings sheet opens',pg.locator('#sheet h2').inner_text()=='Налаштування')
    ok('toggles present (sound+vibration)',pg.locator('.tg').count()==2)
    pg.locator('[data-o=snd]').click();pg.wait_for_timeout(100)
    ok('sound toggled off',pg.locator('[data-o=snd]').get_attribute('aria-pressed')=='false')
    ok('option persisted',json.loads(pg.evaluate("localStorage.getItem('atelier-kalyna-opt')"))['snd']==0)
    pg.click('#closeX');pg.wait_for_timeout(200)
    pg.evaluate("window.__osc=0;window.__vib=0");cells.nth(10).click();pg.wait_for_timeout(60)
    ok('muted: no oscillators',pg.evaluate("window.__osc")==0)
    ok('muted: vibration still on',pg.evaluate("window.__vib")>=1)
    pg.click('#gear');pg.locator('[data-o=vib]').click();pg.click('#closeX');pg.wait_for_timeout(200)
    pg.evaluate("window.__vib=0");cells.nth(10).click();pg.wait_for_timeout(60)
    ok('vibration off respected',pg.evaluate("window.__vib")==0)
    pg.reload();pg.wait_for_timeout(400)
    pg.click('#gear');pg.wait_for_timeout(200)
    _v=pg.locator('[data-o=snd]').get_attribute('aria-pressed');ok('options survive reload',_v=='false');print('  dbg',_v,pg.evaluate("localStorage.getItem('atelier-kalyna-opt')"),pg.locator('#sheet h2').inner_text())
    # --- експорт
    pg.evaluate("flush=null") if False else None
    with pg.expect_download() as dl:pg.click('#exp')
    d=dl.value;path=d.path();raw=json.load(open(path))
    ok('export file name',d.suggested_filename.startswith('kalyna-') and d.suggested_filename.endswith('.json'))
    cur=json.loads(pg.evaluate("localStorage.getItem('atelier-kalyna-v3')"))
    ok('export contains current state',raw.get('app')=='atelier-kalyna' and raw['state']['coins']==cur['coins'] and raw['state']['served']==cur['served'])
    open('/tmp/backup_ok.json','w').write(json.dumps(raw))
    bad=dict(raw['state']);bad['grid']=[{'c':99,'l':1}]*42
    open('/tmp/backup_bad.json','w').write(json.dumps({'state':bad}))
    open('/tmp/backup_junk.json','w').write('hello')
    # --- імпорт: сміття
    pg.set_input_files('#impf','/tmp/backup_junk.json');pg.wait_for_timeout(300)
    ok('junk file rejected',pg.locator('.note').count()==1 and pg.locator('#impok').count()==0)
    pg.set_input_files('#impf','/tmp/backup_bad.json');pg.wait_for_timeout(300)
    ok('invalid items rejected',pg.locator('#impok').count()==0)
    # --- імпорт: нормальна копія з іншими монетами
    good=json.loads(open('/tmp/backup_ok.json').read());good['state']['coins']=777;good['state']['served']=33;good['state']['ach']={k:3 for k in ['merge','spawn','serve','crown','collect','friends','vip','daily','streak','sell','mastery','story','design','rank','gift','stash']};good['state']['achSeen']=dict(good['state']['ach'])
    open('/tmp/backup_new.json','w').write(json.dumps(good))
    pg.set_input_files('#impf','/tmp/backup_new.json');pg.wait_for_timeout(300)
    ok('valid file asks to confirm',pg.locator('#impok').count()==1 and '777' in pg.locator('#sheet').inner_text())
    ok('state untouched before confirm',json.loads(pg.evaluate("localStorage.getItem('atelier-kalyna-v3')"))['coins']==cur['coins'])
    pg.click('#impno');pg.wait_for_timeout(150)
    ok('cancel keeps progress',pg.locator('#impok').count()==0 and pg.locator('#coins').inner_text()==str(cur['coins']))
    pg.set_input_files('#impf','/tmp/backup_new.json');pg.wait_for_timeout(300);pg.click('#impok');pg.wait_for_timeout(300)
    ok('import applies',pg.locator('#coins').inner_text()=='777' and 'клієнтів: 33' in pg.locator('#served').inner_text())
    ok('import persisted',json.loads(pg.evaluate("(()=>{window.dispatchEvent(new Event('pagehide'));return localStorage.getItem('atelier-kalyna-v3')})()"))['coins']==777)
    ok('sheet closed after import',pg.evaluate("document.body.classList.contains('sheet-open')")==False)
    # скріншот налаштувань
    pg.click('#gear');pg.wait_for_timeout(300);pg.screenshot(path='/tmp/settings.png')
    ok('no page errors',errs==[])
    print('page errors:',errs)
    b.close()
print('RESULT:','ALL OK' if all(res) else 'FAILURES');sys.exit(0 if all(res) else 1)
