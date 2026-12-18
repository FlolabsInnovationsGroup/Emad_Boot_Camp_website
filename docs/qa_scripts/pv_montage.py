import subprocess,time,io,sys
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8806','--bind','127.0.0.1','-d','/home/claude/fc/v15_src'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
ims=[]
try:
  with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',headless=True,args=['--autoplay-policy=no-user-gesture-required'])
    p=b.new_context(viewport={'width':1440,'height':900}).new_page(); p.goto('http://127.0.0.1:8806/index.html'); p.wait_for_timeout(700)
    p.add_style_tag(content=".mcard-top,.mcard-foot{visibility:hidden !important}.mcard::after{display:none !important}.mcard .vid{transition:none !important}")
    for n in (7,8,12,17,1):
        cid='cs-%d'%n
        p.evaluate(f"document.getElementById('{cid}').scrollIntoView({{inline:'start',block:'center',behavior:'instant'}})"); p.wait_for_timeout(300)
        p.evaluate(f"""(async()=>{{var v=document.querySelector('#{cid} video');if(!v.getAttribute('src'))v.src=v.dataset.src;await new Promise(r=>{{if(v.readyState>=1)r();else v.addEventListener('loadedmetadata',r,{{once:true}})}});v.pause()}})()""")
        p.evaluate(f"document.querySelector('#{cid} video').classList.remove('is-live')"); p.wait_for_timeout(150)
        a=Image.open(io.BytesIO(p.locator('#'+cid).screenshot())).convert('RGB')
        p.evaluate(f"""(async()=>{{var v=document.querySelector('#{cid} video');v.classList.add('is-live');v.currentTime=0;await new Promise(r=>v.addEventListener('seeked',r,{{once:true}}))}})()"""); p.wait_for_timeout(200)
        c=Image.open(io.BytesIO(p.locator('#'+cid).screenshot())).convert('RGB')
        ims.append((a,c))
    b.close()
finally: srv.terminate()
w,h=ims[0][0].size; s=.42; tw,th=int(w*s),int(h*s)
sheet=Image.new('RGB',(tw*2+10,(th+8)*len(ims)),'white')
for i,(a,c) in enumerate(ims):
    sheet.paste(a.resize((tw,th)),(0,i*(th+8))); sheet.paste(c.resize((tw,th)),(tw+10,i*(th+8)))
# split into two sheets to keep it viewable
half=3
sheet.crop((0,0,sheet.width,half*(th+8))).save('/home/claude/fc/qa16/pv_a.png'); sheet.crop((0,half*(th+8),sheet.width,sheet.height)).save('/home/claude/fc/qa16/pv_b.png')
print(sheet.size)
