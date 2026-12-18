import subprocess,time,json,io,sys,re,os
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
SITE,PORT,OUT=sys.argv[1],sys.argv[2],sys.argv[3]
srv=subprocess.Popen(['python3','-m','http.server',PORT,'--bind','127.0.0.1','-d',SITE],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
def lin(c): c=c/255.0; return np.where(c<=0.03928,c/12.92,((c+0.055)/1.055)**2.4)
def lum(a): return 0.2126*lin(a[...,0])+0.7152*lin(a[...,1])+0.0722*lin(a[...,2])
res={}
try:
  with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',headless=True,args=['--autoplay-policy=no-user-gesture-required'])
    for W in (1440,1024,768,390,320):
        H=900 if W>=1024 else 844
        p=b.new_context(viewport={'width':W,'height':H}).new_page(); p.goto('http://127.0.0.1:%s/index.html'%PORT); p.wait_for_timeout(700)
        p.evaluate("document.querySelector('#rail').scrollIntoView({block:'center'})"); p.wait_for_timeout(300)
        p.add_style_tag(content=".mcard:hover .mcard-art{transform:none !important}.mcard .vid{transition:none !important}")
        for n in [int(x) for x in os.environ.get("CARDS","").split(",") if x] or range(1,18):
            cid='cs-%d'%n
            p.evaluate(f"document.getElementById('{cid}').scrollIntoView({{inline:'start',block:'center',behavior:'instant'}})"); p.wait_for_timeout(300)
            info=p.evaluate(f"""(()=>{{var c=document.getElementById('{cid}');var cr=c.getBoundingClientRect();var o={{els:{{}}}};
              var els={{cat:c.querySelector('.mcard-cat'),h3:c.querySelector('h3'),desc:c.querySelector('.mcard-top p:not(.mcard-cat)')}};c.querySelectorAll('.tags li').forEach((e,i)=>els['tag'+i]=e);
              for(var k in els){{var e=els[k];var r=e.getBoundingClientRect(),s=getComputedStyle(e);var op=1,x=e;while(x&&x!==c.parentNode){{op*=parseFloat(getComputedStyle(x).opacity);x=x.parentElement}}
                o.els[k]={{r:[r.x-cr.x,r.y-cr.y,r.width,r.height],fs:parseFloat(s.fontSize),op:op,color:s.color}}}}return o}})()""")
            p.evaluate(f"""(async()=>{{var v=document.querySelector('#{cid} video');if(!v.getAttribute('src'))v.src=v.dataset.src;await new Promise(r=>{{if(v.readyState>=1)r();else v.addEventListener('loadedmetadata',r,{{once:true}})}});v.pause();window.__d=v.duration}})()""")
            p.evaluate(f"document.querySelectorAll('#{cid} .mcard-top > *, #{cid} .tags li').forEach(e=>e.style.setProperty('color','transparent','important'))")
            worst=None
            for label,t in (('poster',None),('t25',.25),('t50',.5),('t75',.75),('t97',.97)):
                if t is None: p.evaluate(f"document.querySelector('#{cid} video').classList.remove('is-live')")
                else: p.evaluate(f"""(async()=>{{var v=document.querySelector('#{cid} video');v.classList.add('is-live');v.currentTime={t}*v.duration;await new Promise(r=>v.addEventListener('seeked',r,{{once:true}}))}})()""")
                p.wait_for_timeout(200)
                a=np.asarray(Image.open(io.BytesIO(p.locator('#'+cid).screenshot())).convert('RGB')).astype(float)
                for k,e in info['els'].items():
                    x,y,w,h=[int(round(v)) for v in e['r']]; reg=a[max(0,y):y+h,max(0,x):x+w].reshape(-1,3)
                    if reg.size==0: continue
                    m=[float(v) for v in re.findall(r'[\d.]+',e['color'])]; tc=np.array(m[:3]); al=(m[3] if len(m)>3 else 1)*e['op']
                    eff=tc*al+reg*(1-al); Lt=lum(eff); Lb=lum(reg); hi=np.maximum(Lt,Lb); lo=np.minimum(Lt,Lb); r=(hi+.05)/(lo+.05)
                    val=float(np.percentile(r,5)); need=3.0 if e['fs']>=24 else 4.5; sc=val/need
                    if worst is None or sc<worst[0]: worst=(sc,val,need,k,label)
            res.setdefault(str(W),{})[str(n)]=worst
            p.evaluate(f"document.querySelectorAll('#{cid} .mcard-top > *, #{cid} .tags li').forEach(e=>e.style.removeProperty('color'))")
        p.context.close(); print('done',W,flush=True)
    b.close()
finally: srv.terminate()
json.dump(res,open(OUT,'w'))
