import subprocess,time
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8792','--bind','127.0.0.1','-d','/home/claude/fc/v2'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
try:
  with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',headless=True,args=['--autoplay-policy=no-user-gesture-required'])
    p=b.new_context(viewport={'width':1440,'height':900}).new_page(); p.goto('http://127.0.0.1:8792/index.html'); p.wait_for_timeout(600)
    p.evaluate("document.querySelector('#rail').scrollIntoView({block:'center'})"); p.wait_for_timeout(500)
    p.click('.rf-chip[data-cat="space"]'); p.wait_for_timeout(3500)
    p.click('.rf-chip[data-cat="robotics"]'); p.wait_for_timeout(6500)
    print('_t stored:',p.evaluate("document.querySelector('#cs-14 video')._t"),'dur',p.evaluate("document.querySelector('#cs-14 video').duration"))
    p.evaluate("(()=>{var v=document.querySelector('#cs-14 video');window.__log=[];['loadedmetadata','seeked','playing','loadeddata','emptied'].forEach(e=>v.addEventListener(e,()=>window.__log.push([e,+v.currentTime.toFixed(2)])))})()")
    p.click('.rf-chip[data-cat="space"]')
    for i in range(6): p.wait_for_timeout(400); print(i,p.evaluate("[+document.querySelector('#cs-14 video').currentTime.toFixed(2),document.querySelector('#cs-14 video').paused]"))
    print(p.evaluate("window.__log"))
    b.close()
finally: srv.terminate()
