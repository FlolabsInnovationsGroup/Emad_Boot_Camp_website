import sys,json; sys.path.insert(0,'/home/claude/fc/qa16')
from scrim_model import *
import numpy as np
D=json.load(open('/home/claude/fc/site_build/projects.json'))['projects']
def v15(i):
    P=dict(DEF)
    for kv in (D[i-1].get('scrim') or '').split(';'):
        if ':' in kv: k,v=kv.split(':'); P[k.strip().replace('--scrim-','')]=float(v)
    P['tm']=P['t1']+(P['t2']-P['t1'])*(.38-.24)/(.50-.24); return P
TARGET=1.04   # require >= 4.68:1 for body text (3.12 for large) at the 95th-percentile pixel
def status(i,P):
    t=card_status(i,P,which='top'); c=card_status(i,P,which='chip')
    return t,c
def fmt(s): 
    if not s: return '-'
    (sc,val,need,st),W,k=s; return '%.2f (%s %s@%dpx %s)'%(val,k,st,W,'ok' if sc>=1 else 'LOW')
mode=sys.argv[1] if len(sys.argv)>1 else 'report'
if mode=='report':
    print('%-3s %-34s | %-34s | %-34s | %-34s'%('#','card','v14 top / chips (no override)','v15 top / chips',''))
    for i,p in enumerate(D,1):
        if i==9: continue
        a=status(i,dict(DEF)); b=status(i,v15(i))
        print('%2d %-34s | top %-30s chips %-30s'%(i,p['name'][:34],fmt(a[0]),fmt(a[1])))
        print('   %-34s | v15 top %-26s chips %-30s'%('',fmt(b[0]),fmt(b[1])))
