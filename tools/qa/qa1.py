import subprocess,time,json,re,os,sys
from playwright.sync_api import sync_playwright
ROOT=sys.argv[1]; PORT=sys.argv[2]
srv=subprocess.Popen(['python3','-m','http.server',PORT,'--bind','127.0.0.1','-d',ROOT],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
URL='http://127.0.0.1:%s/index.html'%PORT
P=json.load(open('/home/claude/fc/site_build/projects.json')); CATS=P['categories']; PR=P['projects']
res={}
def ok(name,cond,info=''):
    res[name]=bool(cond); print(('PASS' if cond else 'FAIL'),name,info)
try:
  with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',headless=True,args=['--autoplay-policy=no-user-gesture-required'])
    # ---- A. widths: overflow, errors, filter bar
    for w,h in ((1440,900),(1024,768),(768,1024),(390,844),(320,640)):
        ctx=b.new_context(viewport={'width':w,'height':h},has_touch=(w<800),is_mobile=(w<800)); p=ctx.new_page(); errs=[]; bad=[]
        p.on('pageerror',lambda e:errs.append(str(e))); p.on('response',lambda r: r.status>=400 and 'google' not in r.url and bad.append(r.url))
        p.goto(URL); p.wait_for_timeout(600)
        p.evaluate("document.querySelector('#rail-filter').scrollIntoView({block:'center'})"); p.wait_for_timeout(300)
        ov=p.evaluate("document.documentElement.scrollWidth-window.innerWidth")
        vis=p.evaluate("(()=>{var f=document.getElementById('rail-filter');var r=f.getBoundingClientRect();return [!f.hidden,Math.round(r.height),document.querySelectorAll('.rf-chip').length]})()")
        p.screenshot(path=f'/home/claude/fc/qa/shot_{w}_filter.png')
        ok(f'{w}px overflow=0',ov<=0,f'overflow {ov}'); ok(f'{w}px filter bar visible, 7 chips',vis[0] and vis[2]==7,str(vis)); ok(f'{w}px no js errors/http errors',not errs and not bad,str(errs+bad))
        ctx.close()
    # ---- B. functional at desktop
    ctx=b.new_context(viewport={'width':1440,'height':900}); p=ctx.new_page(); errs=[]
    p.on('pageerror',lambda e:errs.append(str(e)))
    nav=[]; p.on('framenavigated',lambda f: f==p.main_frame and nav.append(f.url))
    p.goto(URL); p.wait_for_timeout(600); p.evaluate("window.__marker=123")
    p.evaluate("document.querySelector('#rail-filter').scrollIntoView({block:'center'})"); p.wait_for_timeout(300)
    st=lambda: p.evaluate("(()=>{var c=[...document.querySelectorAll('#rail .mcard')];return {vis:c.filter(x=>!x.hidden).map(x=>x.querySelector('h3').textContent),count:document.getElementById('rail-count').textContent,aria:document.getElementById('rail').getAttribute('aria-label'),pressed:[...document.querySelectorAll('.rf-chip')].filter(x=>x.getAttribute('aria-pressed')=='true').map(x=>x.dataset.cat),ticks:[...document.querySelectorAll('#rail-ticks .tick')].filter(x=>!x.hidden).length,status:document.getElementById('rf-status').textContent}})()")
    s0=st(); ok('default: All Projects selected, 17 cards, counter "1 of 17"',s0['pressed']==['all'] and len(s0['vis'])==17 and s0['count']=='1 of 17' and s0['ticks']==17,str(s0['count']))
    for c in CATS:
        exp=[x['name'] for x in PR if x['category']==c['key']]
        p.click(f'.rf-chip[data-cat="{c["key"]}"]'); p.wait_for_timeout(450)
        s=st()
        ok(f'filter {c["label"]}: cards = {len(exp)} in original order',s['vis']==exp and s['pressed']==[c['key']] and s['ticks']==len(exp) and f'{len(exp)} project' in s['aria'],f"{s['vis']} | {s['count']} | {s['status']}")
        # videos: after settling, hidden cards must have no src and at most 3 playing
        p.wait_for_timeout(5600)
        v=p.evaluate("(()=>{var c=[...document.querySelectorAll('#rail .mcard')];return {hiddenWithSrc:c.filter(x=>x.hidden&&x.querySelector('video').getAttribute('src')).length,playing:c.filter(x=>{var v=x.querySelector('video');return v.getAttribute('src')&&!v.paused}).length,playingHidden:c.filter(x=>x.hidden&&!x.querySelector('video').paused).length}})()")
        ok(f'filter {c["label"]}: hidden cards hold no video, <=3 playing',v['hiddenWithSrc']==0 and v['playing']<=3 and v['playingHidden']==0,str(v))
    p.click('.rf-chip[data-cat="all"]'); p.wait_for_timeout(450); s=st(); ok('back to All: 17 cards',len(s['vis'])==17 and s['vis']==[x['name'] for x in PR])
    ok('no page reload while filtering',p.evaluate("window.__marker")==123 and len(nav)==1,str(nav))
    # ---- C. keyboard
    p.focus('.rf-chip[data-cat="all"]'); p.keyboard.press('Tab'); p.keyboard.press('Tab'); 
    foc=p.evaluate("document.activeElement.dataset.cat"); p.keyboard.press('Enter'); p.wait_for_timeout(450); s=st()
    ok('keyboard: Tab to 2nd chip then Enter filters',foc=='robotics' and s['pressed']==['robotics'],f'{foc} {s["pressed"]}')
    p.keyboard.press('Tab'); p.keyboard.press('Space'); p.wait_for_timeout(450); s=st(); ok('keyboard: Space activates next chip',s['pressed']==['space'],str(s['pressed']))
    p.click('.rf-chip[data-cat="all"]'); p.wait_for_timeout(400)
    p.focus('#rail'); p.keyboard.press('End'); p.wait_for_timeout(2500); sc=p.evaluate("[document.getElementById('rail-count').textContent,document.getElementById('rail-next').disabled]")
    p.keyboard.press('Home'); p.wait_for_timeout(2500); sc2=p.evaluate("[document.getElementById('rail-count').textContent,document.getElementById('rail-prev').disabled]")
    ok('keyboard: End/Home on rail',sc[0]=='17 of 17' and sc[1] and sc2[0]=='1 of 17' and sc2[1],f'{sc} {sc2}')
    p.keyboard.press('ArrowRight'); p.wait_for_timeout(1500); ok('keyboard: ArrowRight advances',p.inner_text('#rail-count')=='2 of 17',p.inner_text('#rail-count'))
    # focus ring visible on card link
    p.focus('#cs-2 a.pill'); ring=p.evaluate("(()=>{var s=getComputedStyle(document.querySelector('#cs-2 a.pill'));return [s.outlineStyle,s.outlineColor,s.boxShadow.slice(0,40)]})()"); ok('focus ring on card links (white outline + dark halo)',ring[0]=='solid' and 'rgb(255, 255, 255)' in ring[1],str(ring))
    # ---- D. pause / resume
    p.evaluate("document.querySelector('#rail-pause').scrollIntoView({block:'center'})"); p.click('#rail-prev') if False else None
    p.evaluate("document.getElementById('cs-1').scrollIntoView({inline:'start',block:'nearest'})"); p.wait_for_timeout(1500)
    play0=p.evaluate("[...document.querySelectorAll('#rail video')].filter(v=>v.getAttribute('src')&&!v.paused).length")
    p.click('#rail-pause'); p.wait_for_timeout(1500)
    pz=p.evaluate("({n:[...document.querySelectorAll('#rail video')].filter(v=>!v.paused).length,label:document.getElementById('rail-pause').getAttribute('aria-label'),cls:document.getElementById('rail').classList.contains('is-paused'),vidOpacity:getComputedStyle(document.querySelector('#cs-1 video')).opacity})")
    ok('pause: playing before >0, none after, label flips, still shown',play0>0 and pz['n']==0 and pz['label']=='Play card animations' and pz['cls'] and pz['vidOpacity']=='0',f'{play0} {pz}')
    p.click('#rail-pause'); p.wait_for_timeout(1500)
    rs=p.evaluate("({n:[...document.querySelectorAll('#rail video')].filter(v=>!v.paused).length,label:document.getElementById('rail-pause').getAttribute('aria-label'),op:getComputedStyle(document.querySelector('#cs-1 video')).opacity})")
    ok('resume: videos play again',rs['n']>0 and rs['label']=='Pause card animations',str(rs))
    ok('no js errors in functional run',not errs,str(errs))
    ctx.close()
    # ---- E. reduced motion
    ctx=b.new_context(viewport={'width':1440,'height':900},reduced_motion='reduce'); p=ctx.new_page(); p.goto(URL); p.wait_for_timeout(800)
    p.evaluate("document.querySelector('#rail').scrollIntoView({block:'center'})"); p.wait_for_timeout(1500)
    rm=p.evaluate("({withSrc:[...document.querySelectorAll('#rail video')].filter(v=>v.getAttribute('src')).length,pause:document.getElementById('rail-pause').hidden,vidDisplay:getComputedStyle(document.querySelector('#cs-1 video')).display,bg:getComputedStyle(document.querySelector('#cs-3 .mcard-art')).backgroundImage.slice(0,60)})")
    ok('reduced motion: no video loaded/played, pause control hidden, stills shown',rm['withSrc']==0 and rm['pause'] and rm['vidDisplay']=='none' and 'fs_card' in rm['bg'],str(rm))
    p.click('.rf-chip[data-cat="space"]'); p.wait_for_timeout(300); ok('reduced motion: filter still works (instant)',p.evaluate("[...document.querySelectorAll('#rail .mcard')].filter(x=>!x.hidden).length")==3)
    ctx.close()
    # ---- F. poster fallback: block every mp4
    ctx=b.new_context(viewport={'width':1440,'height':900}); p=ctx.new_page(); errs=[]; p.on('pageerror',lambda e:errs.append(str(e)))
    p.route('**/*.mp4',lambda r:r.abort()); p.goto(URL); p.wait_for_timeout(600); p.evaluate("document.querySelector('#rail').scrollIntoView({block:'center'})"); p.wait_for_timeout(2500)
    fb=[]
    for n in (3,15,16,17):
        p.evaluate(f"document.getElementById('cs-{n}').scrollIntoView({{inline:'start',block:'nearest',behavior:'instant'}})"); p.wait_for_timeout(700)
        fb.append(p.evaluate(f"(()=>{{var a=getComputedStyle(document.querySelector('#cs-{n} .mcard-art'));var v=document.querySelector('#cs-{n} video');return [a.backgroundImage.includes('url'),getComputedStyle(v).opacity]}})()"))
    ok('mp4 blocked: card stills remain, video stays transparent, no JS errors',all(x[0] and x[1]=='0' for x in fb) and not errs,str(fb)+str(errs))
    ctx.close(); b.close()
finally: srv.terminate()
print(json.dumps(dict(passed=sum(res.values()),total=len(res))))
