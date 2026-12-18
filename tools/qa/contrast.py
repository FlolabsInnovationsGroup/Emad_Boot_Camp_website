import subprocess,time,json,io,re,sys
SITE=sys.argv[1];PORT=sys.argv[2];OUTJ=sys.argv[3]
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server',PORT,'--bind','127.0.0.1','-d',SITE],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
URL='http://127.0.0.1:'+PORT+'/index.html'
def lin(c): c=c/255.0; return np.where(c<=0.03928,c/12.92,((c+0.055)/1.055)**2.4)
def L(rgb): r,g,b=lin(rgb[...,0]),lin(rgb[...,1]),lin(rgb[...,2]); return 0.2126*r+0.7152*g+0.0722*b
def cr(a,b): hi,lo=max(a,b),min(a,b); return (hi+.05)/(lo+.05)
rows=[]
try:
  with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',headless=True,args=['--autoplay-policy=no-user-gesture-required'])
    p=b.new_context(viewport={'width':1440,'height':900}).new_page(); p.goto(URL); p.wait_for_timeout(800)
    for n in range(1,18):
        p.evaluate(f"document.getElementById('cs-{n}').scrollIntoView({{inline:'start',block:'center',behavior:'instant'}})"); p.wait_for_timeout(1200)
        info=p.evaluate(f"""(()=>{{var c=document.getElementById('cs-{n}');var cr=c.getBoundingClientRect();
          var els={{cat:c.querySelector('.mcard-cat'),h3:c.querySelector('h3'),desc:c.querySelector('.mcard-top p:not(.mcard-cat)'),tag:c.querySelector('.tags li')}};
          var o={{name:c.querySelector('h3').textContent,card:[cr.x,cr.y,cr.width,cr.height]}};
          for(var k in els){{var e=els[k];if(!e)continue;var r=e.getBoundingClientRect(),s=getComputedStyle(e);var op=1,x=e;while(x&&x!==c.parentNode){{op*=parseFloat(getComputedStyle(x).opacity);x=x.parentElement}}
            o[k]={{r:[r.x,r.y,r.width,r.height],color:s.color,op:op,bg:s.backgroundColor,fs:parseFloat(s.fontSize),fw:s.fontWeight}}}}
          return o}})()""")
        # video times
        dur=p.evaluate(f"""(async()=>{{var v=document.querySelector('#cs-{n} video');if(!v.getAttribute('src')){{v.src=v.dataset.src}}
           await new Promise(r=>{{if(v.readyState>=1)r();else v.addEventListener('loadedmetadata',r,{{once:true}})}});v.pause();v.classList.add('is-live');return v.duration}})()""")
        worst=None
        # state 0 = poster only (video transparent)
        for label,t in (('poster',None),('t25',.25),('t50',.5),('t75',.75),('t97',.97)):
            if t is None: p.evaluate(f"document.querySelector('#cs-{n} video').classList.remove('is-live')")
            else:
                p.evaluate(f"""(async()=>{{var v=document.querySelector('#cs-{n} video');v.classList.add('is-live');v.currentTime={t}*v.duration;await new Promise(r=>v.addEventListener('seeked',r,{{once:true}}));}})()""")
            p.wait_for_timeout(250)
            p.evaluate(f"document.querySelectorAll('#cs-{n} .mcard-top > *, #cs-{n} .tags li').forEach(e=>e.style.setProperty('color','transparent','important'))")
            im=Image.open(io.BytesIO(p.screenshot())).convert('RGB'); a=np.asarray(im).astype(float)
            p.evaluate(f"document.querySelectorAll('#cs-{n} .mcard-top > *, #cs-{n} .tags li').forEach(e=>e.style.removeProperty('color'))")
            for k in ('cat','h3','desc','tag'):
                if k not in info: continue
                x,y,w,h=[int(round(v)) for v in info[k]['r']]
                reg=a[max(0,y):y+h, max(0,x):x+w]
                if reg.size==0: continue
                lum=L(reg); bgL=float(np.percentile(lum,95))            # brightest 5% behind the text = worst case for light text
                m=re.findall(r'[\d.]+',info[k]['color']); tc=np.array([float(m[0]),float(m[1]),float(m[2])])
                al=float(m[3]) if len(m)>3 else 1.0; al*=info[k]['op']
                # composite text colour over the worst background pixel colour
                idx=np.unravel_index(np.argmax(np.where(lum>=bgL,lum,-1)),lum.shape); bgc=reg[idx]
                eff=tc*al+bgc*(1-al); fl=float(L(eff[None,None,:])[0,0]); bl=float(L(bgc[None,None,:])[0,0])
                ratio=cr(fl,bl); large=(info[k]['fs']>=24) or (info[k]['fs']>=18.66 and int(info[k]['fw'])>=700)
                need=3.0 if large else 4.5
                if worst is None or ratio/need<worst[0]: worst=(ratio/need,k,label,round(ratio,2),need)
        rows.append((n,info['name'],worst)); print(n,info['name'],'| worst: %s @%s ratio %s (needs %s) %s'%(worst[1],worst[2],worst[3],worst[4],'OK' if worst[0]>=1 else 'BELOW'),flush=True)
    b.close()
finally: srv.terminate()
json.dump(rows,open(OUTJ,'w'))
print('below threshold:',[r[1] for r in rows if r[2][0]<1])
