import subprocess,time,json
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8840','--bind','127.0.0.1','-d','/home/claude/fc/v16'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
U='http://127.0.0.1:8840/index.html'
try:
  with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',headless=True,args=['--autoplay-policy=no-user-gesture-required'])
    # filter does not restart a video that stays visible (FloStudios 14 s clip, kept by the Design filter)
    p=b.new_context(viewport={'width':1440,'height':900}).new_page(); errs=[]
    p.on('pageerror',lambda e:errs.append(str(e))); p.on('console',lambda m:m.type=='error' and 'google' not in m.text and 'ERR_' not in m.text and errs.append(m.text))
    p.goto(U); p.wait_for_timeout(600); p.evaluate("document.getElementById('cs-3').scrollIntoView({inline:'start',block:'center',behavior:'instant'})"); p.wait_for_timeout(4500)
    t0=p.evaluate("document.querySelector('#cs-3 video').currentTime")
    p.click('.rf-chip[data-cat="design"]'); p.wait_for_timeout(300)
    t1=p.evaluate("document.querySelector('#cs-3 video').currentTime"); paused=p.evaluate("document.querySelector('#cs-3 video').paused")
    print('FILTER-NO-RESTART', 'PASS' if t0>3 and t1>=t0 and not paused else 'FAIL', f't_before={t0:.2f} t_after={t1:.2f} paused={paused}')
    # loop and no black frames: sample a canvas from a playing looped clip over 10 s
    p.click('.rf-chip[data-cat="all"]'); p.wait_for_timeout(500)
    p.evaluate("document.getElementById('cs-2').scrollIntoView({inline:'start',block:'center',behavior:'instant'})"); p.wait_for_timeout(1000)
    r=p.evaluate("""(async()=>{var v=document.querySelector('#cs-2 video');var c=document.createElement('canvas');c.width=72;c.height=128;var x=c.getContext('2d');var mins=[],wraps=0,last=v.currentTime;
      for(var i=0;i<130;i++){await new Promise(r=>setTimeout(r,80));x.drawImage(v,0,0,72,128);var d=x.getImageData(0,0,72,128).data,s=0;for(var k=0;k<d.length;k+=4)s+=d[k]+d[k+1]+d[k+2];mins.push(s/(d.length/4)/3);if(v.currentTime<last-1)wraps++;last=v.currentTime}
      return {minMean:Math.min.apply(null,mins).toFixed(1),maxMean:Math.max.apply(null,mins).toFixed(1),wraps:wraps,paused:v.paused}})()""")
    print('LOOP/BLACK-FRAME (CAIPO, 10.4 s sampled @80 ms):',r)
    # CLS
    p2=b.new_context(viewport={'width':390,'height':844}).new_page()
    p2.add_init_script("window.__cls=0;new PerformanceObserver(l=>{for(const e of l.getEntries())if(!e.hadRecentInput)window.__cls+=e.value}).observe({type:'layout-shift',buffered:true})")
    p2.goto(U); p2.wait_for_timeout(1500); p2.evaluate("document.querySelector('#rail').scrollIntoView({block:'center'})"); p2.wait_for_timeout(2500)
    p2.click('.rf-chip[data-cat="space"]'); p2.wait_for_timeout(1200)
    print('CLS 390px incl. filter (fallback font):',round(p2.evaluate('window.__cls'),4))
    print('JS/console errors (1440):',errs)
    # filter timeouts leave no stray state
    b.close()
finally: srv.terminate()
