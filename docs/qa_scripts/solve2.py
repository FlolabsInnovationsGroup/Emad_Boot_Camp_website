import sys,json; sys.path.insert(0,'/home/claude/fc/qa16')
from scrim_model import *
import numpy as np
D=json.load(open('/home/claude/fc/site_build/projects.json'))['projects']
MARGIN=1.02
out={}
for i,p in enumerate(D,1):
    if i==9: continue
    base=dict(DEF)
    t0=card_status(i,base,'top'); c0=card_status(i,base,'chip')
    need_top=t0 and t0[0][0]<MARGIN; need_chip=c0 and c0[0][0]<MARGIN
    best=dict(DEF)
    if need_top:
        cands=[]
        for t1 in np.arange(.52,.96,.02):
            for tm in np.arange(.294,t1+1e-9,.02):
                P=dict(DEF,t1=round(float(t1),2),tm=round(float(tm),3))
                if card_status(i,P,'top')[0][0]>=MARGIN: cands.append((darkening_cost(P),P))
        c,P=min(cands,key=lambda x:x[0]); best.update(t1=P['t1'],tm=P['tm'])
    if need_chip:
        for b in np.arange(.80,1.001,.02):
            P=dict(best,b=round(float(b),2))
            if card_status(i,P,'chip')[0][0]>=MARGIN: best['b']=P['b']; break
        else: best['b']=1.0
    t=card_status(i,best,'top'); c=card_status(i,best,'chip')
    out[i]=dict(name=p['name'],params=best,top=round(t[0][1],2) if t else None,chip=round(c[0][1],2) if c else None,changed=best!=dict(DEF),cost=darkening_cost(best))
    print('%2d %-34s %s top %.2f chips %.2f %s'%(i,p['name'][:34],'ADJ ' if out[i]['changed'] else 'keep',out[i]['top'] or 0,out[i]['chip'] or 0,{k:v for k,v in best.items() if best[k]!=DEF[k]}),flush=True)
json.dump(out,open('/home/claude/fc/qa16/solved.json','w'),indent=1)
