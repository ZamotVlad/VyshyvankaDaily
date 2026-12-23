from eng import *
def C0(w,h): return np.zeros((h,w,4))
def full(w,h): a=C0(w,h);a[...,3]=1;return a
def mix(a,b,t): t=np.clip(t,0,1)[...,None];return a*(1-t)+b*t
def noise1(n,seed,oct=((.5,40),(.3,17),(.2,7))):
    r=np.random.default_rng(seed);o=np.zeros(n)
    for a,p in oct:
        k=r.uniform(-1,1,n//p+4);x=np.arange(n)/p;i=x.astype(int);f=x-i;f=f*f*(3-2*f);o+=a*(k[i]*(1-f)+k[i+1]*f)
    return o
def grad(w,h,stops,seed=0,j=.035):
    """Небо смугами ниток: кольори палітрою, межі розсипані."""
    r=np.random.default_rng(seed);y=np.linspace(0,1,h)[:,None]+r.normal(0,j,(h,w));y=np.clip(y,0,.9999)
    a=full(w,h);n=len(stops);i=(y*n).astype(int);P=np.array([rgb(c) for c in stops]);a[...,:3]=P[i];return a
def ramp(c1,c2,n): return ['#%02x%02x%02x'%tuple(int(v) for v in rgb(c1)*(1-i/(n-1))+rgb(c2)*i/(n-1)) for i in range(n)]
def ridge(a,base,amp,color,seed,ex=None):
    h,w=a.shape[:2];t=base+amp*noise1(w,seed)
    yy=np.arange(h)[:,None];m=yy>=t[None];a[m]=np.r_[rgb(color),1]
    if ex:e=(yy>=t[None])&(yy<t[None]+1);a[e]=np.r_[rgb(ex),1]
    return t
def disc(a,cx,cy,r,color):
    yy,xx=np.mgrid[0:a.shape[0],0:a.shape[1]];a[np.hypot(xx-cx,yy-cy)<=r]=np.r_[rgb(color),1]
def dots(a,m,color,p,seed):
    r=np.random.default_rng(seed);q=m&(r.random(m.shape)<p);a[q]=np.r_[rgb(color),1]
def spruce(a,x,y,n,c1,c2):
    for i in range(n):
        w=int((i%4+i*.42)*.62)+ (0 if i<2 else 0)
        for dx in range(-w,w+1):
            X,Y=x+dx,y-n+i
            if 0<=X<a.shape[1] and 0<=Y<a.shape[0]:a[Y,X]=np.r_[rgb(c2 if dx>0 else c1),1]
    if 0<=x<a.shape[1]:a[y:y+2,x]=np.r_[rgb('#3a2a20'),1]
def karpaty(w,h):
    a=grad(w,h,ramp('#27406E','#7C6C9B',4)+ramp('#C97F8E','#F4B57C',4)+['#F9D08F']*2+['#F9D08F']*3,1)
    cy=h*.47;disc(a,w*.62,cy,h*.075 if w>h else w*.13,'#FFE9B5')
    for i,(b,am,c,e) in enumerate(((.50,.11,'#A98BA6','#D6A9A8'),(.58,.10,'#7C7199','#A58DAA'),(.67,.09,'#4F5883','#7470A0'),(.77,.08,'#2F4465','#4C628A'),(.88,.05,'#1D2F3F','#35536A'))):
        t=ridge(a,h*b,h*am if w>h else w*am*1.4,c,20+i,e)
    r=random.Random(5)
    for x in sorted((r.randrange(0,w) for _ in range(w//5)),key=lambda _:r.random()):
        n=r.randint(9,20) if w>h else r.randint(12,26);spruce(a,x,min(h-1,int(t[x])+r.randint(4,int(h*.10))),n,'#14242F','#0E1A23')
    return a
def nich(w,h):
    a=grad(w,h,ramp('#0B1533','#1E3767',6)+ramp('#2A4A7F','#3E6596',3),2)
    m=np.zeros((h,w),bool);m[:int(h*.6)]=1;dots(a,m,'#C9D8F0',.012,3);dots(a,m,'#6F8FC2',.02,4)
    R=h*.085 if w>h else w*.13;disc(a,w*.78,h*.2,R,'#F7EBC0');disc(a,w*.78+R*.45,h*.2-R*.25,R*.86,'#152549')
    st=patterns()['vosmykutna-zirka']['grid']
    for X,Y in((.18,.16),(.42,.10)) if w>h else((.22,.13),(.45,.33)):
        for (dy,dx) in [(0,0),(1,0),(-1,0),(0,1),(0,-1),(2,0),(-2,0),(0,2),(0,-2),(3,0),(-3,0),(0,3),(0,-3)]:a[int(h*Y)+dy,int(w*X)+dx]=np.r_[rgb('#FFF6D8' if abs(dx)+abs(dy)<2 else '#A9BFE0'),1]
    ridge(a,h*.62,h*.05,'#24446F',31,'#3B6192');t=ridge(a,h*.74,h*.035,'#DCE7F3',33,'#FFFFFF');
    r=random.Random(8)
    # хатка
    bw=int(min(w*.16,34) if w>h else w*.3);x0=int(w*.30);y1=int(t[x0+bw//2])+5;bh=int(bw*.42)
    a[y1-bh:y1,x0:x0+bw]=np.r_[rgb('#F3EFE4'),1];a[y1-2:y1,x0:x0+bw]=np.r_[rgb('#4E7FB5'),1]
    for i in range(int(bw*.42)):
        l=x0-3+int(i*.75);q=x0+bw+3-int(i*.75)
        if q>l:a[y1-bh-1-i,l:q]=np.r_[rgb('#EEF4FB' if i%5 else '#C9D8E8'),1]
    for k in(.2,.62):
        X=x0+int(bw*k);a[y1-bh+4:y1-4,X:X+int(bw*.17)]=np.r_[rgb('#FFC65A'),1];a[y1-bh+4:y1-4,X+int(bw*.08)]=np.r_[rgb('#B5752A'),1]
    cx=x0+int(bw*.72);a[y1-bh-int(bw*.36):y1-bh-int(bw*.2),cx:cx+3]=np.r_[rgb('#B9654A'),1]
    for i in range(16):a[max(0,y1-bh-int(bw*.36)-2-i),min(w-1,cx+1+int(2.5*math.sin(i/2.4)+i*.35))]=np.r_[rgb('#8FA9CC'),1]
    m=np.arange(h)[:,None]>(t[None]+2);snow=np.all(a[...,:3]==rgb('#DCE7F3'),-1);dots(a,m&snow,'#C2D4E8',.22,6);dots(a,m&snow,'#FFFFFF',.2,7)
    for x in ([.05,.12,.58,.66,.88,.95] if w>h else [.08,.78,.93]):
        X=int(w*x);spruce(a,X,int(t[X])+r.randint(2,8),r.randint(16,24),'#173A45','#0F2A35')
    return a
def maky(w,h):
    a=grad(w,h,ramp('#8FC4DE','#D9ECEB',5)+['#F3E9CC']*5,3);H=int(h*.42)
    ridge(a,h*.36,h*.04,'#9DB98C',41,'#B8CDA0');ridge(a,h*.42,h*.02,'#7FA566',42,'#97B878')
    m=np.zeros((h,w),bool);m[H+3:]=1;dots(a,m,'#5E8A4A',.4,5);dots(a,m,'#A9C070',.14,6);dots(a,m,'#3F6E3C',.18,7)
    r=random.Random(3);fl=[]
    for _ in range(int(w*h/34)):
        y=r.random()**1.15;fl.append((H+4+int(y*(h-H)),r.randrange(-3,w+3),y))
    for y,x,z in sorted(fl):
        R=.6+z*z*(5.4 if w>h else 6.5);
        yy,xx=np.mgrid[0:h,0:w] if R>1.2 else (None,None)
        if R<=1.2:
            if 0<=x<w and y<h:a[y,x]=np.r_[rgb(r.choice(('#D8392B','#C22B22','#E5533D'))),1]
            continue
        if z>.35:
            for k in range(int(R*2.6)):
                Y=y+k;X=x+int(math.sin(k/6)*1.4)
                if 0<=X<w and 0<=Y<h:a[Y,X]=np.r_[rgb('#2F5B31'),1]
        d=np.hypot((xx-x)/1.18,(yy-y)*1.12);an=np.arctan2(yy-y,xx-x);e=R*(1+.10*np.cos(4*an))
        c=r.choice((('#D8392B','#B3261E'),('#E5533D','#C22B22'),('#C22B22','#8E1A17')))
        a[d<=e]=np.r_[rgb(c[0]),1];a[(d<=e)&(yy>y+R*.25)]=np.r_[rgb(c[1]),1];a[(d<=e)&(d>e-1)&(yy<y)]=np.r_[rgb('#F07A5C'),1]
        if R>2.2:a[d<=R*.34]=np.r_[rgb('#2B1A1A'),1]
    return a
def soniakhy(w,h):
    a=grad(w,h,ramp('#3C79B8','#A9D2EA',6)+['#F5E3A8']*3,4);H=int(h*.45)
    r=random.Random(4)
    for X,Y,n in((.2,.13,17),(.68,.2,22),(.45,.07,11)):
        for i in range(n):disc(a,w*X+r.uniform(-n,n)*.8,h*Y+r.uniform(-2.2,1.2),r.uniform(1.4,3.6),r.choice(('#FFFFFF','#EDF4FA')))
    m=np.zeros((h,w),bool);m[H:]=1;a[m]=np.r_[rgb('#3E7A3C'),1];dots(a,m,'#2C5E31',.4,5);dots(a,m,'#6B9C48',.15,8)
    y=H+1;row=0
    while y<h+12:
        z=(y-H)/(h-H);R=1+z*(9 if w>h else 9.5);x=-R+(row%2)*R*1.25
        while x<w+R:
            cx=x+r.uniform(-.2,.2)*R;cy=y+r.uniform(-.15,.15)*R
            if R<2:
                if 0<=int(cx)<w and int(cy)<h:a[int(cy),int(cx)]=np.r_[rgb('#F4BC2B'),1]
            else:
                yy,xx=np.mgrid[max(0,int(cy-R-2)):min(h,int(cy+R+3)),max(0,int(cx-R-2)):min(w,int(cx+R+3))]
                if yy.size:
                    d=np.hypot(xx-cx,yy-cy);an=np.arctan2(yy-cy,xx-cx);e=R*(.86+.16*np.cos(an*(8 if R<5 else 12)));s=a[yy,xx]
                    s[d<=e]=np.r_[rgb('#F4BC2B'),1];s[(d<=e)&(yy>cy+R*.35)]=np.r_[rgb('#DB9420'),1];s[d<=R*.5]=np.r_[rgb('#5B3419'),1];s[d<=R*.28]=np.r_[rgb('#2F1B10'),1];a[yy,xx]=s
            x+=R*2.45
        y+=max(2,R*1.55);row+=1
    return a
def repeat(g,w,h,gx=0,gy=0,shift=False):
    a=C0(w,h);gh,gw=g.shape[:2];ox=((w-gw)//2)%(gw+gx)-(gw+gx);oy=((h-gh)//2)%(gh+gy)-(gh+gy);r=0
    for y in range(oy,h,gh+gy):
        for x in range(ox-(gw+gx),w,gw+gx):put(a,g,x+((gw+gx)//2 if shift and r%2 else 0),y)
        r+=1
    return a
def render(a,s,bg='#EFE8DA',lit=.16,W=None,H=None,sh=.33,x0=None,y0=None,depth=1.,gain=1.):
    a=a.copy();a[...,:3]*=np.minimum(gain,255/np.maximum(a[...,:3].max(-1),1))[...,None]*1.03
    h,w=a.shape[:2];W=W or w*s;H=H or h*s
    b=cloth(W,H,bg,max(s,9),depth=depth)*light(W,H,lit)
    return stitch(b,a,s,(W-w*s)//2 if x0 is None else x0,(H-h*s)//2 if y0 is None else y0,shadow=sh)
def vign(b,k=.35):
    H,W=b.shape[:2];yy,xx=np.mgrid[0:H,0:W];d=np.hypot((xx/W-.5)*1.25,(yy/H-.5)*1.25);return b*(1-k*np.clip(d-.28,0,1)**1.2)[...,None]
D=(192,108);P=(108,234)
