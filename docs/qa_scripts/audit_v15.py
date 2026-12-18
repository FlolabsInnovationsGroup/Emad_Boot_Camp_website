import subprocess,time,json,sys
from playwright.sync_api import sync_playwright
SITE,PORT=sys.argv[1],sys.argv[2]
srv=subprocess.Popen(['python3','-m','http.server',PORT,'--bind','127.0.0.1','-d',SITE],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
URL='http://127.0.0.1:%s/index.html'%PORT
try:
  with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',headless=True,args=['--autoplay-policy=no-user-gesture-required'])
    # 1. race: click chip A then immediately back to the already-selected chip
    p=b.new_context(viewport={'width':1440,'height':900}).new_page(); p.goto(URL); p.wait_for_timeout(600)
    p.evaluate("document.querySelector('#rail').scrollIntoView({block:'center'})"); p.wait_for_timeout(300)
    p.evaluate("document.querySelector('.rf-chip[data-cat=\"space\"]').click();document.querySelector('.rf-chip[data-cat=\"all\"]').click()")  # immediate back-click on the still-selected 'All'
    p.wait_for_timeout(600)
    st=p.evaluate("({pressed:[...document.querySelectorAll('.rf-chip')].filter(x=>x.getAttribute('aria-pressed')=='true').map(x=>x.dataset.cat),shown:[...document.querySelectorAll('#rail .mcard')].filter(c=>!c.hidden).length})")
    print('RACE (click Space, then All within 140ms; user intent = All):',st,'-> BUG' if st['shown']!=17 else '-> ok')
    # 2. touch targets at 390 coarse
    for W in (390,320):
        m=b.new_context(viewport={'width':W,'height':844},has_touch=True,is_mobile=True,device_scale_factor=2).new_page(); m.goto(URL); m.wait_for_timeout(800)
        small=m.evaluate("""(()=>{var out=[];document.querySelectorAll('a[href],button,input,select,summary,[role=button],[tabindex="0"]').forEach(e=>{var r=e.getBoundingClientRect();var cs=getComputedStyle(e);if(r.width===0||r.height===0||cs.visibility==='hidden'||cs.display==='none')return;if(e.closest('[hidden]'))return;
           var inline=cs.display==='inline'&&e.closest('p,li,dd,dt,span:not(.eco-h)')&&!e.classList.contains('pill');
           if((r.height<44||r.width<44)&&!inline)out.push([e.tagName+'.'+(e.className||'').toString().slice(0,28),(e.getAttribute('aria-label')||e.textContent||'').trim().slice(0,32),Math.round(r.width),Math.round(r.height)])});return out})()""")
        from collections import Counter
        c=Counter((s[0],s[2],s[3]) for s in small); print(f'TOUCH TARGETS <44px @{W}px (distinct class,w,h -> count):'); [print('  ',k,v) for k,v in sorted(c.items(),key=lambda x:-x[1])[:25]]
        m.context.close()
    # 3. mobile menu
    m=b.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True).new_page(); m.goto(URL); m.wait_for_timeout(700)
    m.tap('.menu-btn'); m.wait_for_timeout(500); op=m.evaluate("[!document.querySelector('.menu').hidden,document.querySelector('.menu-btn').getAttribute('aria-expanded')]")
    links=m.evaluate("[...document.querySelectorAll('.menu nav a')].map(a=>a.getAttribute('href'))"); print('MENU open',op,links)
    m.tap('.menu nav a >> nth=0'); m.wait_for_timeout(900); print('MENU after tapping first link: menu hidden =',m.evaluate("document.querySelector('.menu').hidden"),'| url hash',m.evaluate("location.hash"))
    # 4. swipe the rail with a real touch gesture
    m.evaluate("document.querySelector('#rail').scrollIntoView({block:'center'})"); m.wait_for_timeout(400)
    cdp=m.context.new_cdp_session(m); r=m.evaluate("(()=>{var r=document.getElementById('rail').getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]})()")
    cdp.send('Input.synthesizeScrollGesture',{'x':r[0],'y':r[1],'xDistance':-260,'yDistance':0,'gestureSourceType':'touch','speed':800}); m.wait_for_timeout(1200)
    print('SWIPE: counter after one swipe =',m.inner_text('#rail-count'),'| scrollLeft',m.evaluate("document.getElementById('rail').scrollLeft|0"),'| page scrollX',m.evaluate("scrollX"))
    # tap a chip with touch
    m.tap('.rf-chip[data-cat="design"]'); m.wait_for_timeout(500); print('TAP chip Design ->',m.inner_text('#rail-count'),m.evaluate("[...document.querySelectorAll('#rail .mcard')].filter(c=>!c.hidden).length"),'cards')
    b.close()
finally: srv.terminate()
