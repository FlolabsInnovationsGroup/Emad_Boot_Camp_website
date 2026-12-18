#!/usr/bin/env python3
"""v16 patch: applies the CSS/JS refinements on top of the v15 page. Usage: v16_patch.py in.html out.html
Every replacement asserts that its target exists exactly once, so a partial or repeated run fails loudly."""
import sys
s=open(sys.argv[1],encoding='utf-8').read()
def rep(old,new,count=1):
    global s
    assert s.count(old)==count,('expected %d occurrence(s), found %d: %s'%(count,s.count(old),old[:70])); s=s.replace(old,new)
# 1. top scrim gains a 38% stop (default value keeps every unchanged card pixel-identical to v14/v15)
rep("rgba(0,0,0,var(--scrim-t1,.52)) 24%,rgba(0,0,0,var(--scrim-t2,.1)) 50%",
    "rgba(0,0,0,var(--scrim-t1,.52)) 24%,rgba(0,0,0,var(--scrim-tm,.294)) 38%,rgba(0,0,0,var(--scrim-t2,.1)) 50%")
# 2. header buttons keep their 44px circle on very narrow screens (the menu button was squeezed to 35px at 320px)
rep(".icon-btn,.round-btn{display:inline-grid;",".icon-btn,.round-btn{flex:none;display:inline-grid;")
# 3. card links reach the 44px touch-target size on touch devices
rep("@media (prefers-reduced-motion:reduce){.rail{transition:none}}",
    "@media (pointer:coarse){.mcard .pill{min-height:44px}}\n@media (prefers-reduced-motion:reduce){.rail{transition:none}}")
# 4. filter race: a quick click back to the previously selected chip was ignored while a switch was pending
rep("""  var fbar=$('#rail-filter'),chips=$$('.rf-chip',fbar||d),fstat=$('#rf-status'),ftimer=0;""",
    """  var fbar=$('#rail-filter'),chips=$$('.rf-chip',fbar||d),fstat=$('#rf-status'),ftimer=0,fkey='all';""")
rep("""      if(b.getAttribute('aria-pressed')==='true')return;
      clearTimeout(ftimer);
      if(reduce){applyFilter(b.dataset.cat,true);return}
      rail.classList.add('is-switching');
      ftimer=setTimeout(function(){applyFilter(b.dataset.cat,true);rail.classList.remove('is-switching')},140);""",
    """      var key=b.dataset.cat;
      if(key===fkey)return;                       /* compare with the chosen filter, not the one currently drawn */
      fkey=key;clearTimeout(ftimer);
      chips.forEach(function(x){x.setAttribute('aria-pressed',String(x===b))});
      if(reduce){applyFilter(key,true);return}
      rail.classList.add('is-switching');
      ftimer=setTimeout(function(){applyFilter(key,true);rail.classList.remove('is-switching')},140);""")
# 5. product card (no scrim, dark text): tag chips get a light backing so dark text stays >=4.5:1 over the photo
rep(".mcard--product .tags li{background:rgba(16,18,20,.1)}",".mcard--product .tags li{background:rgba(255,255,255,.62);-webkit-backdrop-filter:blur(6px);backdrop-filter:blur(6px)}")
open(sys.argv[2],'w',encoding='utf-8').write(s); print('patched',len(s))
