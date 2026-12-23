"""Реалістичний хрестик: кожна клітинка - два перехрещені стібки з бліком і тінню."""
import sys,math,random
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
sys.path.insert(0,'/home/user/VyshyvankaDaily')
from apps.schemes.uzory import patterns,PALETTES
def rgb(h): return np.array([int(h[i:i+2],16) for i in(1,3,5)],float)
_t={}
def tile(s,w=.20,ln=.66,k=8):
    """(висвітлення, альфа, тінь) однієї клітинки s x s."""
    q=(s,w,ln)
    if q in _t: return _t[q]
    n=s*k;yy,xx=np.mgrid[0:n,0:n]/n
    L=np.zeros((n,n));A=np.zeros((n,n))
    for d,top in((0,0),(1,1)):
        u=(xx+yy-1)/math.sqrt(2) if d==0 else (xx-yy)/math.sqrt(2)   # поперек нитки
        v=(xx-yy)/math.sqrt(2) if d==0 else (xx+yy-1)/math.sqrt(2)   # уздовж
        pass
        r=np.sqrt((u/w)**2+np.clip((np.abs(v)-(ln-w))/w,0,None)**2)
        m=r<1
        body=np.sqrt(np.clip(1-r**2,0,1))
        side=-u/w if d==0 else -u/w
        l=.50+.42*body+.16*side*(1-body*.4)+.055*np.sin((v*2.6+u*3.2)*2*math.pi*2.2)
        if not top:l*=.80
        L[m]=l[m];A[m]=1
    f=lambda a:np.asarray(Image.fromarray((np.clip(a,0,2)*120).astype('uint8')).resize((s,s),Image.LANCZOS),float)/120
    LA=f(L*A);A2=f(A);_t[q]=(np.divide(LA,np.maximum(A2,.02)),np.clip(A2,0,1));return _t[q]
def cloth(w,h,color,s,seed=1,depth=1.):
    """Полотно з видимим переплетенням і легкою нерівністю ниток."""
    r=np.random.default_rng(seed);p=max(3,s//3);yy,xx=np.mgrid[0:h,0:w]
    we=np.cos(xx*2*math.pi/p)*.5+np.cos(yy*2*math.pi/p)*.5
    a=1+depth*(.030*we)
    a+=depth*np.repeat(r.normal(0,.012,(1,w//p+2)),p,1)[:,:w]+depth*np.repeat(r.normal(0,.012,(h//p+2,1)),p,0)[:h]
    a+=r.normal(0,.010*depth,(h,w))
    return np.clip(rgb(color)[None,None]*a[...,None],0,255)
def light(w,h,amt=.16,cx=.3,cy=.15):
    yy,xx=np.mgrid[0:h,0:w];d=np.hypot((xx/w-cx)*1.0,(yy/h-cy)*1.0);return (1+amt*.45-amt*d)[...,None]
def stitch(base,cells,s,x0=0,y0=0,seed=2,shadow=.33,T=None):
    """cells: масив h x w x 4 (rgb, alpha 0/1)."""
    H,W=base.shape[:2];ch,cw=cells.shape[:2];L,A=T or tile(s);r=np.random.default_rng(seed)
    v=1+r.normal(0,.035,(ch,cw))
    big=np.repeat(np.repeat(cells[...,:3]*v[...,None],s,0),s,1);al=np.repeat(np.repeat(cells[...,3],s,0),s,1)
    TL=np.tile(L,(ch,cw));TA=np.tile(A,(ch,cw))*al
    X0,Y0=max(0,x0),max(0,y0);X1,Y1=min(W,x0+cw*s),min(H,y0+ch*s)
    if X1<=X0 or Y1<=Y0:return base
    sl=(slice(Y0-y0,Y1-y0),slice(X0-x0,X1-x0))
    if shadow:
        sh=np.zeros((H,W));sh[Y0:Y1,X0:X1]=TA[sl]
        o=max(1,round(s*.13));sh=np.roll(np.roll(sh,o,0),o,1)
        sh=np.asarray(Image.fromarray((sh*255).astype('uint8')).filter(ImageFilter.GaussianBlur(s*.13)),float)/255
        base*=(1-shadow*sh)[...,None]
    a=TA[sl][...,None];c=np.clip(big[sl]*TL[sl][...,None]+np.clip(TL[sl]-.93,0,1)[...,None]*200,0,255)
    base[Y0:Y1,X0:X1]=base[Y0:Y1,X0:X1]*(1-a)+c*a
    return base
def grid(name,pal='red'):
    g=patterns()[name]['grid'];P=pal if isinstance(pal,(list,tuple)) else PALETTES[pal];o=np.zeros((len(g),len(g[0]),4))
    for y,r in enumerate(g):
        for x,k in enumerate(r):
            if k!='.':o[y,x,:3]=rgb(P[int(k)]);o[y,x,3]=1
    return o
def put(C,g,x,y):
    h,w=g.shape[:2];H,W=C.shape[:2];X0,Y0=max(0,x),max(0,y);X1,Y1=min(W,x+w),min(H,y+h)
    if X1<=X0 or Y1<=Y0:return
    q=g[Y0-y:Y1-y,X0-x:X1-x];m=q[...,3]>0;C[Y0:Y1,X0:X1][m]=q[m]
def img(b): return Image.fromarray(np.clip(b,0,255).astype('uint8'))
