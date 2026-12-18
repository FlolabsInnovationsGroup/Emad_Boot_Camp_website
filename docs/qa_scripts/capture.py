import subprocess,time,json,io,sys,os
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
SITE,PORT,WIDTHS=sys.argv[1],sys.argv[2],[int(x) for x in sys.argv[3].split(',')]
OUT=sys.argv[4]; os.makedirs(OUT,exist_ok=True)
srv=subprocess.Popen(['python3','-m','http.server',PORT,'--bind','127.0.0.1','-d',SITE],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
URL='http://127.0.0.1:%s/index.html'%PORT
INJECT="""
.mcard::after{display:none !important}
.mcard-top>*{color:transparent !important}
.tags li{background:transparent !important;color:transparent !important;backdrop-filter:none !important}
.mcard .pill{visibility:hidden !important}
.mcard:hover .mcard-art{transform:none !important}
"""
geo={}
try:
  with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',headless=True,args=['--autoplay-policy=no-user-gesture-required'])
    for W in WIDTHS:
        H=900 if W>=1024 else 844
        p=b.new_context(viewport={'width':W,'height':H}).new_page(); p.goto(URL); p.wait_for_timeout(700)
        # geometry first, with real styles
        p.evaluate("document.querySelector('#rail').scrollIntoView({block:'center'})"); p.wait_for_timeout(300)
        g=p.evaluate("""(()=>{return [...document.querySelectorAll('#rail .mcard')].map(c=>{var r=c.getBoundingClientRect(),s=getComputedStyle(c),q=(sel)=>{var e=c.querySelector(sel);if(!e)return null;var x=e.getBoundingClientRect();return [Math.round(x.x-r.x),Math.round(x.y-r.y),Math.round(x.width),Math.round(x.height)]};
          return {id:c.id,name:c.querySelector('h3').textContent,w:Math.round(r.width),h:Math.round(r.height),pad:s.padding,radius:s.borderRadius,cat:q('.mcard-cat'),h3:q('h3'),desc:q('.mcard-top p:not(.mcard-cat)'),tags:q('.tags'),pill:q('.pill'),tagN:c.querySelectorAll('.tags li').length}})})()""")
        geo[W]=g
        p.add_style_tag(content=INJECT)
        for n in range(1,18):
            cid='cs-%d'%n
            p.evaluate(f"document.getElementById('{cid}').scrollIntoView({{inline:'start',block:'center',behavior:'instant'}})"); p.wait_for_timeout(350)
            info=p.evaluate(f"""(()=>{{var c=document.getElementById('{cid}');var cr=c.getBoundingClientRect();var o={{name:c.querySelector('h3').textContent,w:cr.width,h:cr.height,product:c.classList.contains('mcard--product'),els:{{}}}};
              var els={{cat:c.querySelector('.mcard-cat'),h3:c.querySelector('h3'),desc:c.querySelector('.mcard-top p:not(.mcard-cat)')}};c.querySelectorAll('.tags li').forEach((e,i)=>els['tag'+i]=e);
              for(var k in els){{var e=els[k];var r=e.getBoundingClientRect(),s=getComputedStyle(e);var op=1,x=e;while(x&&x!==c.parentNode){{op*=parseFloat(getComputedStyle(x).opacity);x=x.parentElement}}
                o.els[k]={{r:[r.x-cr.x,r.y-cr.y,r.width,r.height],fs:parseFloat(s.fontSize),fw:parseInt(s.fontWeight),op:op,chip:k.startsWith('tag')}}}}
              var cs=getComputedStyle(c);o.color=cs.color;o.chipbg=getComputedStyle(c.querySelector('.tags li')||c).backgroundColor;return o}})()""")
            # note: chip bg was forced transparent by INJECT, record intended chip colour by theme class
            v_ok=p.evaluate(f"""(async()=>{{var v=document.querySelector('#{cid} video');if(!v.getAttribute('src'))v.src=v.dataset.src;await new Promise(r=>{{if(v.readyState>=1)r();else v.addEventListener('loadedmetadata',r,{{once:true}})}});v.pause();return v.duration}})()""")
            states={}
            for label,t in (('poster',None),('t25',.25),('t50',.5),('t75',.75),('t97',.97)):
                if t is None: p.evaluate(f"document.querySelector('#{cid} video').classList.remove('is-live')")
                else: p.evaluate(f"""(async()=>{{var v=document.querySelector('#{cid} video');v.classList.add('is-live');v.currentTime={t}*v.duration;await new Promise(r=>v.addEventListener('seeked',r,{{once:true}}))}})()""")
                p.wait_for_timeout(220)
                png=p.locator('#'+cid).screenshot()
                states[label]=np.asarray(Image.open(io.BytesIO(png)).convert('RGB'))
            np.savez_compressed(f'{OUT}/w{W}_c{n}.npz',**states); json.dump(info,open(f'{OUT}/w{W}_c{n}.json','w'))
            print(W,n,info['name'],states['poster'].shape,flush=True)
        p.context.close()
    b.close()
finally:
    srv.terminate()
json.dump(geo,open(OUT+'/geometry.json','w'))
