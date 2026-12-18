import subprocess,time,sys
from playwright.sync_api import sync_playwright
SITE,PORT=sys.argv[1],sys.argv[2]
srv=subprocess.Popen(['python3','-m','http.server',PORT,'--bind','127.0.0.1','-d',SITE],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
URL='http://127.0.0.1:%s/index.html'%PORT
try:
  with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',headless=True,args=['--autoplay-policy=no-user-gesture-required'])
    m=b.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True).new_page(); m.goto(URL); m.wait_for_timeout(800)
    print('footer link vertical pitch (px between consecutive link tops):',m.evaluate("""(()=>{var a=[...document.querySelectorAll('footer li a')].map(e=>e.getBoundingClientRect());var p=[];for(var i=1;i<a.length;i++){var d=Math.round(a[i].top-a[i-1].top);if(d>0&&d<60)p.push(d)}return [...new Set(p)]})()"""))
    m.evaluate("document.querySelector('#rail').scrollIntoView({block:'center'})"); m.wait_for_timeout(500)
    cdp=m.context.new_cdp_session(m); r=m.evaluate("(()=>{var r=document.getElementById('rail').getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]})()")
    x,y=r
    cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x+100,'y':y}]})
    for i in range(1,13):
        cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':x+100-i*18,'y':y}]}); time.sleep(0.016)
    cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]}); m.wait_for_timeout(1500)
    print('touch swipe -> scrollLeft',m.evaluate("document.getElementById('rail').scrollLeft|0"),'counter',m.inner_text('#rail-count'),'| page scrollX',m.evaluate('scrollX'))
    b.close()
finally: srv.terminate()
