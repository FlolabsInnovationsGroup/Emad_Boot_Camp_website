import subprocess,time,sys
from playwright.sync_api import sync_playwright
SITE,PORT=sys.argv[1],sys.argv[2]
srv=subprocess.Popen(['python3','-m','http.server',PORT,'--bind','127.0.0.1','-d',SITE],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
URL='http://127.0.0.1:%s/index.html'%PORT
try:
  with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',headless=True,args=['--autoplay-policy=no-user-gesture-required'])
    m=b.new_context(viewport={'width':320,'height':640},has_touch=True,is_mobile=True,device_scale_factor=2).new_page(); m.goto(URL); m.wait_for_timeout(800)
    print(m.evaluate("""(()=>{var o=[];document.querySelectorAll('a[href]').forEach(e=>{var r=e.getBoundingClientRect(),cs=getComputedStyle(e);if(r.width&&r.height&&r.height<30&&!e.classList.contains('pill')&&!e.closest('[hidden]'))o.push([(e.textContent||'').trim().slice(0,40),Math.round(r.width),Math.round(r.height),cs.display,e.parentElement.tagName+'.'+e.parentElement.className.toString().slice(0,20),e.closest('footer')?'footer':(e.closest('section')||{}).id])});return o})()"""))
    print('header icon-btns:',m.evaluate("[...document.querySelectorAll('.site-head button,.site-head .icon-btn')].map(e=>[e.className,Math.round(e.getBoundingClientRect().width),Math.round(e.getBoundingClientRect().height),getComputedStyle(e).flexShrink])"))
    m.screenshot(path='/home/claude/fc/qa16/v15_320_header.png',clip={'x':0,'y':0,'width':320,'height':140})
    # swipe retest
    m.evaluate("document.querySelector('#rail').scrollIntoView({block:'center'})"); m.wait_for_timeout(500)
    cdp=m.context.new_cdp_session(m); r=m.evaluate("(()=>{var r=document.getElementById('rail').getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2,r.width,innerHeight]})()"); print('rail centre',r)
    for dx in (-150,-400):
        cdp.send('Input.synthesizeScrollGesture',{'x':r[0],'y':r[1],'xDistance':dx,'yDistance':0,'gestureSourceType':'touch','speed':1200,'preventFling':True}); m.wait_for_timeout(1500)
        print('swipe',dx,'-> scrollLeft',m.evaluate("document.getElementById('rail').scrollLeft|0"),'counter',m.inner_text('#rail-count'))
    # wheel fallback to prove the rail itself scrolls
    m.mouse.move(r[0],r[1]); m.mouse.wheel(300,0); m.wait_for_timeout(1000); print('wheel -> scrollLeft',m.evaluate("document.getElementById('rail').scrollLeft|0"))
    b.close()
finally: srv.terminate()
