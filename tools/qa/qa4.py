import subprocess,time,json
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8783','--bind','127.0.0.1','-d','/home/claude/fc/v2'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
URL='http://127.0.0.1:8783/index.html'
CLS="""new Promise(r=>{let v=0;new PerformanceObserver(l=>{for(const e of l.getEntries())if(!e.hadRecentInput)v+=e.value}).observe({type:'layout-shift',buffered:true});window.__cls=()=>v;r(1)})"""
try:
  with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',headless=True,args=['--autoplay-policy=no-user-gesture-required'])
    for w,h in((1440,900),(390,844)):
        p=b.new_context(viewport={'width':w,'height':h}).new_page(); p.add_init_script("""(()=>{let v=0;window.__cls=()=>v;try{new PerformanceObserver(l=>{for(const e of l.getEntries())if(!e.hadRecentInput)v+=e.value}).observe({type:'layout-shift',buffered:true})}catch(e){}})()""")
        p.goto(URL); p.wait_for_timeout(1500)
        p.evaluate("document.querySelector('#rail').scrollIntoView({block:'center'})"); p.wait_for_timeout(2000)
        before=p.evaluate("window.__cls()")
        for k in ('space','ai','all','design','all'):
            p.click(f'.rf-chip[data-cat="{k}"]'); p.wait_for_timeout(700)
        p.wait_for_timeout(1500)
        # rail height stable?
        hs=p.evaluate("(()=>{var r=document.getElementById('rail');return Math.round(r.getBoundingClientRect().height)})()")
        print(w,'CLS on load+scroll to rail',round(before,4),'| after 5 filter switches',round(p.evaluate("window.__cls()"),4),'| rail height',hs)
    b.close()
finally: srv.terminate()
