import numpy as np, json, os, cv2
RAW='/tmp/raw'
DEF=dict(t0=.76,t1=.52,tm=.294,t2=.10,b=.80)
def lin(c): c=c/255.0; return np.where(c<=0.03928,c/12.92,((c+0.055)/1.055)**2.4)
def lum(rgb): return 0.2126*lin(rgb[...,0])+0.7152*lin(rgb[...,1])+0.0722*lin(rgb[...,2])
def alpha_profile(H,P):
    ys=np.arange(H)/(H-1); return np.interp(ys,[0,.24,.38,.50,1.0],[P['t0'],P['t1'],P['tm'],P['t2'],P['b']])
STATES=('poster','t25','t50','t75','t97'); WIDTHS=(1440,1024,768,390,320)
_c={}
def load(W,n):
    if (W,n) not in _c:
        z=np.load(f'{RAW}/w{W}_c{n}.npz'); info=json.load(open(f'{RAW}/w{W}_c{n}.json'))
        # pre-extract ROI crops (padded 18px) for every element and state
        rois={}
        for k,e in info['els'].items():
            x,y,w,h=[int(round(v)) for v in e['r']]
            for st in STATES:
                img=z[st]; H,Wd,_=img.shape
                y0,y1,x0,x1=max(0,y-18),min(H,y+h+18),max(0,x-18),min(Wd,x+w+18)
                rois[(k,st)]=(img[y0:y1,x0:x1].astype(np.float32),(y-y0,y-y0+h,x-x0,x-x0+w),y0,H)
        _c[(W,n)]=(rois,info)
    return _c[(W,n)]
def ratio_for(W,n,els,P,mode='p',pct=5):
    rois,info=load(W,n); worst={}
    if info['product']: return worst
    for k in els:
        e=info['els'].get(k)
        if not e: continue
        large=e['fs']>=24; need=3.0 if large else 4.5
        for st in STATES:
            roi,(ry0,ry1,rx0,rx1),y0,H=rois[(k,st)]
            a=alpha_profile(H,P)[y0:y0+roi.shape[0]][:,None,None]
            dark=roi*(1-a)
            if e['chip']: dark=cv2.GaussianBlur(dark,(0,0),6)
            reg=dark[ry0:ry1,rx0:rx1]
            if reg.size==0: continue
            if e['chip']: reg=reg+0.16*(255-reg)
            reg=reg.reshape(-1,3); Lb=lum(reg); op=e['op']; Lt=lum(255*op+reg*(1-op))
            r=(Lt+.05)/(Lb+.05); val=r.min() if mode=='max' else np.percentile(r,pct)
            sc=val/need
            if k not in worst or sc<worst[k][0]: worst[k]=(sc,val,need,st)
    return worst
def chip_els(info): return [k for k in info['els'] if k.startswith('tag')]
def card_status(n,P,which='top',mode='p'):
    wmin=None
    for W in WIDTHS:
        info=load(W,n)[1]; els=['cat','h3','desc'] if which=='top' else chip_els(info)
        for k,v in ratio_for(W,n,els,P,mode=mode).items():
            if wmin is None or v[0]<wmin[0][0]: wmin=(v,W,k)
    return wmin
def darkening_cost(P):
    ys=np.linspace(0,1,201); d=np.interp(ys,[0,.24,.38,.50,1],[P['t0'],P['t1'],P['tm'],P['t2'],P['b']])-np.interp(ys,[0,.24,.38,.50,1],[DEF['t0'],DEF['t1'],DEF['tm'],DEF['t2'],DEF['b']])
    w=np.where(ys<.5,1.0,2.5); return float(np.trapezoid(d*w,ys))
