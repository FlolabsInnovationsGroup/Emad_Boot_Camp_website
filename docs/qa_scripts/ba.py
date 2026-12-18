import subprocess,time,io,json
import numpy as np
from PIL import Image,ImageDraw
from playwright.sync_api import sync_playwright
S=[subprocess.Popen(['python3','-m','http.server',str(pt),'--bind','127.0.0.1','-d',d],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL) for pt,d in ((8851,'/home/claude/fc/v15_src'),(8852,'/home/claude/fc/v16'))]; time.sleep(1)
def grab(pt,off=False):
    out={}
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',headless=True,args=['--autoplay-policy=no-user-gesture-required'])
        p=b.new_context(viewport={'width':1440,'height':900}).new_page(); p.goto(f'http://127.0.0.1:{pt}/index.html'); p.wait_for_timeout(700)
        p.add_style_tag(content=".mcard .vid{transition:none!important}.mcard:hover .mcard-art{transform:none!important}"+(".mcard--photo::after{display:none!important}" if off else ""))
        for n in range(1,18):
            cid=f'cs-{n}'
            p.evaluate(f"document.getElementById('{cid}').scrollIntoView({{inline:'start',block:'center',behavior:'instant'}})"); p.wait_for_timeout(250)
            p.evaluate(f"""(async()=>{{var v=document.querySelector('#{cid} video');if(!v.getAttribute('src'))v.src=v.dataset.src;await new Promise(r=>{{if(v.readyState>=1)r();else v.addEventListener('loadedmetadata',r,{{once:true}})}});v.pause();v.classList.add('is-live');v.currentTime=.5*v.duration;await new Promise(r=>v.addEventListener('seeked',r,{{once:true}}))}})()""")
            p.wait_for_timeout(200); out[n]=Image.open(io.BytesIO(p.locator('#'+cid).screenshot())).convert('RGB')
        b.close()
    return out
a=grab(8851); b=grab(8852); raw=grab(8852,True)
rows=[]
def mid(im): 
    h=im.height; return np.asarray(im.crop((0,int(h*.36),im.width,int(h*.58)))).astype(float).mean()
for n in range(1,18):
    if n==9: continue
    rows.append((n,mid(a[n])/mid(raw[n]),mid(b[n])/mid(raw[n])))
json.dump(rows,open('/home/claude/fc/qa16/retention.json','w'))
print('mid-band brightness kept vs unscrimmed media (v15 -> v16):'); [print(f'  cs-{n:<2} {x*100:5.1f}% -> {y*100:5.1f}%') for n,x,y in rows]
for grp,name in (([1,5,7,8],'A'),([14,16,17,3],'B')):
    W=0; tiles=[]
    for n in grp:
        t=Image.new('RGB',(a[n].width*2+12,a[n].height+28),(20,20,20)); t.paste(a[n],(0,28)); t.paste(b[n],(a[n].width+12,28))
        d=ImageDraw.Draw(t); d.text((8,8),f'cs-{n}  v15 (left)  vs  v16 (right)',fill=(255,255,255)); tiles.append(t)
    M=Image.new('RGB',(sum(t.width for t in tiles)+12*(len(tiles)-1),tiles[0].height),(20,20,20)); x=0
    for t in tiles: M.paste(t,(x,0)); x+=t.width+12
    M.thumbnail((2600,1400)); M.save(f'/home/claude/fc/v16/docs/screenshots/before_after_overlays_{name}.png')
for n in (5,9,17): b[n].save(f'/home/claude/fc/v16/docs/screenshots/v16_card_{n}.png')
for s in S: s.terminate()
