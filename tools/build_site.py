#!/usr/bin/env python3
"""Regenerates every project-dependent part of index.html from projects.json (the single source of truth):
carousel cards, tick buttons, category filter chips, counts, and the ecosystem overview.
Usage: build_site.py <projects.json> <index.html in> <index.html out>"""
import json,re,sys,html
PJ,INP,OUT=sys.argv[1:4]
D=json.load(open(PJ,encoding='utf-8')); CATS=D['categories']; P=D['projects']; N=len(P)
LAB={c['key']:c['label'] for c in CATS}
POSTER_ADDED={'FloStudios','Cosmos Intelligence'}          # posters that did not exist as data-poster in v15 (legacy round-trip test only)
e=lambda s: html.escape(s,quote=True)
ea=lambda s: html.escape(s,quote=True)
CHEV='<svg class="chev" viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M9 6l6 6-6 6" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>'
def card(p,i,legacy=False):
    poster='' if (legacy and p['name'] in POSTER_ADDED) else ' data-poster="%s"'%p['poster']
    # visible tags are a project's skills/disciplines; where none were ever supplied, the primary category label stands in
    tags=[LAB[p['category']]] if p.get('_tags_were_empty') else p['tags']
    tg='<ul class="tags" aria-label="Project tags">'+''.join('<li>%s</li>'%e(t) for t in tags)+'</ul>'
    cat='' if legacy else ' data-cat="%s"'%p['category']
    style=p['style'] if (legacy or not p.get('scrim')) else p['style'].rstrip(';')+';'+p['scrim']
    return ('<article class="%s" style="%s" id="cs-%d"%s aria-roledescription="slide" aria-label="%d of %d: %s">'
     '<div class="mcard-art" role="img" aria-label="%s"><video class="vid" muted loop playsinline preload="none" disablepictureinpicture tabindex="-1" aria-hidden="true" data-src="%s"%s></video></div>'
     '<div class="mcard-top"><p class="mcard-cat">%s</p><h3>%s</h3><p>%s</p></div>'
     '<div class="mcard-foot">%s<a class="pill pill--solid" href="%s" target="_blank" rel="noopener" aria-label="Learn more about %s (opens %s)">Learn more<span class="sr"> about %s</span></a></div></article>'
     )%(p['cls'],style,i,cat,i,N,e(p['name']),ea(p['art_alt']),p['video'],poster,e(p['kicker']),e(p['name']),e(p['desc']),tg,p['href'],e(p['name']),p['host'],e(p['name']))
def tick(p,i): return '<button class="tick" data-i="%d" aria-label="Go to %d of %d: %s"></button>'%(i-1,i,N,e(p['name']))
def chips():
    out=['<button type="button" class="rf-chip" data-cat="all" aria-pressed="true">All Projects <small>%d</small></button>'%N]
    for c in CATS:
        n=sum(1 for p in P if p['category']==c['key'])
        if n: out.append('<button type="button" class="rf-chip" data-cat="%s" aria-pressed="false">%s <small>%d</small></button>'%(c['key'],e(c['label']),n))
    return ''.join(out)
def eco_row(p,no):
    d=p.get('eco_desc',p['desc'])
    return ('<li><a class="eco-r" href="%s" target="_blank" rel="noopener" aria-label="%s (opens %s)"><span class="eco-no" aria-hidden="true">%02d</span><strong class="eco-name">%s</strong>'
            '<span class="eco-d">%s</span><span class="eco-h">%s %s</span></a></li>')%(p['href'],ea(p['name']),p['host'],no,e(p['name']),html.escape(d,quote=True),p['host'],CHEV)
def eco():
    groups=[(g,c,[p for p in P if p['category']==c['key']]) for g,c in enumerate(CATS)]
    groups=[(g,c,ps) for g,c,ps in groups if ps]
    idx='<nav class="eco-idx" aria-label="Jump to a group of initiatives"><ul>'+''.join('<li><a href="#eg-%d"><span>%s</span><small>%d</small></a></li>'%(g,e(c['label']),len(ps)) for g,c,ps in groups)+'</ul></nav>'
    no=0; secs=[]
    for g,c,ps in groups:
        rows=[]
        for p in ps: no+=1; rows.append(eco_row(p,no))
        secs.append('<section class="eco-g rv" aria-labelledby="eg-%d"><h3 id="eg-%d"><span>%s</span><small>%d</small></h3><ul class="eco-l">%s</ul></section>'%(g,g,e(c['label']),len(ps),''.join(rows)))
    return idx+''.join(secs),len(groups)
def build(src):
    s=src
    def sub1(pat,rep,flags=re.S):
        nonlocal s
        s,k=re.subn(pat,lambda m:rep,s,count=1,flags=flags); assert k==1,('pattern not found',pat[:60])
    cards=''.join(card(p,i+1) for i,p in enumerate(P))
    # 1 cards (inside #rail)
    sub1(r'(<div class="rail" id="rail"[^>]*>\s*)(?:<!--bcu:cards-->.*?<!--/bcu:cards-->|(?:<article class="mcard.*?</article>\s*)+)(\s*</div>\s*<div class="wrap rail-ctl">)',None) if False else None
    m=re.search(r'(<div class="rail" id="rail"[^>]*>)(.*?)(</div>\s*<div class="wrap rail-ctl">)',s,re.S); assert m
    s=s[:m.start(2)]+'\n    <!--bcu:cards-->'+cards+'<!--/bcu:cards-->\n  '+s[m.end(2):]
    # 2 aria-label, count, ticks, link text
    sub1(r'aria-label="Case studies, \d+ projects" tabindex="0"','aria-label="Case studies, %d projects" tabindex="0"'%N)
    sub1(r'(<span class="rail-count" id="rail-count" aria-live="polite">)[^<]*(</span>)',r'\g<0>') if False else None
    s,k=re.subn(r'(<span class="rail-count" id="rail-count" aria-live="polite">)[^<]*(</span>)',lambda m:m.group(1)+'1 of %d'%N+m.group(2),s,count=1); assert k==1
    s,k=re.subn(r'(<div class="ticks" id="rail-ticks">).*?(</div>)',lambda m:m.group(1)+''.join(tick(p,i+1) for i,p in enumerate(P))+m.group(2),s,count=1,flags=re.S); assert k==1
    s,k=re.subn(r'Read the \d+ case studies','Read the %d case studies'%N,s,count=1); assert k==1
    # 3 filter bar (between the section heading block and the rail)
    bar=('<div class="wrap rail-filter-wrap" id="rail-filter" hidden><div class="rail-filter" role="group" aria-label="Filter projects by category">%s</div>'
         '<p class="sr" id="rf-status" role="status" aria-live="polite"></p></div>')%chips()
    if '<div class="wrap rail-filter-wrap"' in s:
        s,k=re.subn(r'<div class="wrap rail-filter-wrap".*?</p></div>',lambda m:bar,s,count=1,flags=re.S); assert k==1
    else:
        s,k=re.subn(r'(\s*)(<div class="rail" id="rail")',lambda m:m.group(1)+bar+m.group(1)+m.group(2),s,count=1); assert k==1
    # 4 ecosystem
    body,ng=eco()
    s,k=re.subn(r'(<span class="eco-big">)\d+(</span><span class="eco-cap">initiatives<br>across )\w+( groups</span>)',lambda m:m.group(1)+str(N)+m.group(2)+NUMW[ng]+m.group(3),s,count=1); assert k==1
    s,k=re.subn(r'<p class="eco-count">\d+ initiatives in \w+ kinds of work\.','<p class="eco-count">%d initiatives in %s kinds of work.'%(N,NUMW[ng]),s,count=1); assert k==1
    m=re.search(r'(<p class="eco-count">.*?</p>\s*)(.*?)(\s*</div>\s*</div>\s*</div>\s*</section>\s*<!-- =+ 9\. testimonial)',s,re.S); assert m
    s=s[:m.start(2)]+'<!--bcu:eco-->'+body+'<!--/bcu:eco-->'+s[m.end(2):]
    return s
NUMW={1:'one',2:'two',3:'three',4:'four',5:'five',6:'six',7:'seven',8:'eight'}
if __name__=='__main__':
    src=open(INP,encoding='utf-8').read()
    out=build(src); open(OUT,'w',encoding='utf-8').write(out); print('built',len(out),'bytes,',N,'projects')
