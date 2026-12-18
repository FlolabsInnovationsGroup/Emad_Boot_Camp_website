import subprocess,time,io,sys,json
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
SITE,PORT=sys.argv[1],sys.argv[2]
srv=subprocess.Popen(['python3','-m','http.server',PORT,'--bind','127.0.0.1','-d',SITE],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
res=[]
try:
  with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',headless=True,args=['--autoplay-policy=no-user-gesture-required'])
    for W,H in ((1440,900),(390,844)):
        p=b.new_context(viewport={'width':W,'height':H}).new_page(); p.goto('http://127.0.0.1:%s/index.html'%PORT); p.wait_for_timeout(700)
        p.add_style_tag(content=".mcard-top,.mcard-foot{visibility:hidden !important}.mcard::after{display:none !important}.mcard .vid{transition:none !important}")
        for n in range(1,18):
            cid='cs-%d'%n
            p.evaluate(f"document.getElementById('{cid}').scrollIntoView({{inline:'start',block:'center',behavior:'instant'}})"); p.wait_for_timeout(300)
            p.evaluate(f"""(async()=>{{var v=document.querySelector('#{cid} video');if(!v.getAttribute('src'))v.src=v.dataset.src;await new Promise(r=>{{if(v.readyState>=1)r();else v.addEventListener('loadedmetadata',r,{{once:true}})}});v.pause()}})()""")
            p.evaluate(f"document.querySelector('#{cid} video').classList.remove('is-live')"); p.wait_for_timeout(150)
            a=np.asarray(Image.open(io.BytesIO(p.locator('#'+cid).screenshot())).convert('RGB')).astype(float)
            p.evaluate(f"""(async()=>{{var v=document.querySelector('#{cid} video');v.classList.add('is-live');v.currentTime=0;await new Promise(r=>v.addEventListener('seeked',r,{{once:true}}))}})()"""); p.wait_for_timeout(200)
            c=np.asarray(Image.open(io.BytesIO(p.locator('#'+cid).screenshot())).convert('RGB')).astype(float)
            d=np.abs(a-c).mean(); res.append((W,n,p.evaluate(f"document.querySelector('#{cid} h3').textContent"),round(float(d),2)))
        p.context.close()
    b.close()
finally: srv.terminate()
for W in (1440,390):
    print(W,'px  mean abs pixel diff, still vs first video frame (0 = identical, 255 = max):')
    for r in res:
        if r[0]==W: print('   %2d %-36s %5.2f %s'%(r[1],r[2],r[3],'  <-- visible jump' if r[3]>12 else ''))
