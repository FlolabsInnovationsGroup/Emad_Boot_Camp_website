import subprocess,time
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8793','--bind','127.0.0.1','-d','/home/claude/fc/v2'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
try:
  with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',headless=True,args=['--autoplay-policy=no-user-gesture-required'])
    p=b.new_context(viewport={'width':1440,'height':900}).new_page(); p.goto('http://127.0.0.1:8793/index.html'); p.wait_for_timeout(600)
    p.evaluate("document.querySelector('#rail').scrollIntoView({block:'center'})"); p.click('.rf-chip[data-cat="research"]'); p.wait_for_timeout(500)
    print(p.evaluate("[...document.querySelectorAll('#rail .mcard')].filter(c=>!c.hidden).map(c=>c.getAttribute('aria-label'))"))
    print(p.evaluate("[...document.querySelectorAll('#rail-ticks .tick')].filter(t=>!t.hidden).map(t=>t.getAttribute('aria-label'))"))
    p.click('.rf-chip[data-cat="all"]'); p.wait_for_timeout(500)
    print(p.evaluate("[document.querySelectorAll('#rail .mcard[hidden]').length, document.getElementById('cs-17').getAttribute('aria-label')]"))
    p.evaluate("document.documentElement.setAttribute('data-theme','dark')"); p.evaluate("document.querySelector('#projects').scrollIntoView()"); p.wait_for_timeout(1500)
    p.click('.rf-chip[data-cat="ai"]'); p.wait_for_timeout(1200); p.screenshot(path='qa/s_dark.png')
    b.close()
finally: srv.terminate()
