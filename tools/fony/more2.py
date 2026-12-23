"""Друга партія: культурні сцени, мінімалізм, візерунки, рамки."""
from more import *
def D_(a):
    """Малювання по клітинках через PIL, без згладжування."""
    h,w=a.shape[:2];im=Image.new('RGBA',(w,h),(0,0,0,0));return im,ImageDraw.Draw(im)
def on(a,im):
    m=np.asarray(im,float);k=m[...,3]>0;a[k,:3]=m[k,:3];a[k,3]=1
def px(a,rows,x,y,pal):
    for j,l in enumerate(rows):
        for i,c in enumerate(l):
            if c in pal and 0<=y+j<a.shape[0] and 0<=x+i<a.shape[1]:a[y+j,x+i]=np.r_[rgb(pal[c]),1]
SUN=lambda w,h,c1='#3B2C6B',c2='#C2556F',c3='#EC7F52',c4='#FBD079',e='#FCE1A0':grad(w,h,ramp(c1,c2,4)+ramp(c3,c4,4)+[e]*3,7)
def geo(w,h): L=w>h;return L,(h if L else w)
def grass(a,y0,c,seed,mx=6,p=.6):
    r=random.Random(seed);h,w=a.shape[:2]
    for x in range(w):
        if r.random()<p:
            Y=int(y0[x])
            for k in range(r.randint(1,mx)):
                if 0<=Y-k<h:a[Y-k,x]=np.r_[rgb(c),1]
def birds(a,L,c='#2A2145'):
    for x,y,z in L:
        for i in range(-z*2,z*2+1):
            Y=y+int(-min(abs(i),z)*.7+(abs(i)-z)*.6*(abs(i)>z));X=x+i
            if 0<=Y<a.shape[0] and 0<=X<a.shape[1]:a[Y,X]=np.r_[rgb(c),1]
def mlyn(w,h):
    L,u=geo(w,h);a=SUN(w,h);K='#1E1730';cx=int(w*(.66 if L else .5));cy=int(h*(.50 if L else .54));R=u*(.27 if L else .33)
    disc(a,cx-(R*.55 if L else 0),cy+R*.15,R,'#FFEFB8')
    ridge(a,h*.76,h*.03,'#7A4767',61,'#B0607A');ty=ridge(a,h*.86,h*.02,'#33264A',62,'#6E4468')
    gy=int(ty[cx])+3;H=int(u*.46);top=gy-H;b=int(u*.15);t=int(u*.085)
    im,d=D_(a);d.polygon([(cx-b,gy),(cx+b,gy),(cx+t,top),(cx-t,top)],fill=K);d.polygon([(cx-t-3,top),(cx+t+3,top),(cx,top-int(u*.10))],fill=K)
    d.rectangle([cx-3,gy-11,cx+3,gy],fill='#F3B24E');d.rectangle([cx-2,top+int(H*.38),cx+2,top+int(H*.38)+5],fill='#F3B24E')
    hx,hy=cx,top+3;l=int(u*.34);A=.42
    for k in range(4):
        q=A+k*math.pi/2;ux,uy=math.cos(q),math.sin(q);nx,ny=-uy,ux
        d.line([(hx,hy),(hx+ux*l,hy+uy*l)],fill=K,width=2)
        e=l*.18;W=u*.075
        d.line([(hx+ux*e+nx*W,hy+uy*e+ny*W),(hx+ux*l+nx*W,hy+uy*l+ny*W)],fill=K,width=1)
        for i in range(8):
            z=e+(l-e)*i/7;d.line([(hx+ux*z,hy+uy*z),(hx+ux*z+nx*W,hy+uy*z+ny*W)],fill=K,width=1)
    d.rectangle([hx-1,hy-1,hx+1,hy+1],fill='#C9301F');on(a,im)
    grass(a,ty+2,'#33264A',4,7,.5)
    for x in range(int(w*.02),w,3):
        if abs(x-cx)>b+4:
            Y=int(ty[x])-2;r=random.Random(x)
            if r.random()<.35:a[Y-6:Y+3,x]=np.r_[rgb('#33264A'),1]
    birds(a,[(int(w*.18),int(h*.22),3),(int(w*.26),int(h*.28),2),(int(w*.13),int(h*.31),2)] if L else [(int(w*.2),int(h*.17),3),(int(w*.33),int(h*.22),2)])
    return a
def trembita(w,h):
    L,u=geo(w,h);a=grad(w,h,ramp('#22305F','#8A5C93',4)+ramp('#D97E7E','#F7C27C',4)+['#FCE0A2']*3,9)
    X=int(w*(.42 if L else .34));cy=h*(.42 if L else .43);disc(a,w*(.70 if L else .62),cy,u*(.14 if L else .2),'#FFF0BE')
    for i,(b,am,c,e) in enumerate(((.52,.11,'#B4839F','#DDA6A8'),(.62,.10,'#7F6793','#A985A6'),(.72,.08,'#4F4C7B','#7B6E9B'))):ridge(a,h*b,h*am if L else w*am*1.5,c,70+i,e)
    K='#1A1730';ty=ridge(a,h*(.86 if L else .80),h*.03,K,75,'#4A4370');im,d=D_(a);g=int(ty[X])+2;s=u/108*(1 if L else 1.25);S_=lambda v:int(round(v*s))
    # гуцул: капелюх, кептар, череси
    def P(L_,c):d.polygon([(X+S_(x),g-S_(y)) for x,y in L_],fill=c)
    P([(-5,0),(-1,0),(0,16),(-6,16)],K);P([(2,0),(6,0),(6,16),(0,16)],K)
    P([(-8,14),(8,14),(6,36),(-5,36)],'#F4EEE0');P([(-8,14),(-3,14),(-2,36),(-6,36)],'#8E1B1B');P([(4,14),(8,14),(7,36),(3,36)],'#8E1B1B');P([(-8,15),(8,15),(8,18),(-8,18)],'#E0A63A')
    P([(-3,36),(4,36),(5,44),(-3,44)],'#E5B08C');P([(-9,43),(10,43),(10,45),(-9,45)],K);P([(-5,45),(6,45),(4,51),(-3,51)],K);P([(5,45),(8,50),(7,54),(4,46)],'#C9301F')
    a_=(X+S_(5),g-S_(39));l=S_(72 if L else 62);q=-.36 if L else -.62;e=(a_[0]+l*math.cos(q),a_[1]+l*math.sin(q));n=(-math.sin(q),math.cos(q))
    d.polygon([(a_[0]-n[0]*.6,a_[1]-n[1]*.6),(e[0]-n[0]*2.6*s,e[1]-n[1]*2.6*s),(e[0]+n[0]*2.6*s,e[1]+n[1]*2.6*s),(a_[0]+n[0]*.6,a_[1]+n[1]*.6)],fill='#3A2418')
    for i in range(1,9):
        z=i/9;x,y=a_[0]+(e[0]-a_[0])*z,a_[1]+(e[1]-a_[1])*z;v=2.6*s*z+.8;d.line([(x-n[0]*v,y-n[1]*v),(x+n[0]*v,y+n[1]*v)],fill='#D9A24A')
    P([(3,33),(6,35),(20,43),(19,46),(4,38)],'#F4EEE0')
    d.line([(X+S_(14),g-S_(41)),(X+S_(19),g-S_(45))],fill='#E5B08C',width=2);on(a,im)
    r=random.Random(5)
    for x in ([.05,.1,.16,.82,.9,.96] if L else [.06,.8,.93]):
        x=int(w*x);spruce(a,x,int(ty[x])+4,r.randint(16,26),'#15172E','#10122A')
    birds(a,[(int(w*.2),int(h*.18),3),(int(w*.27),int(h*.24),2)] if L else [(int(w*.75),int(h*.2),3),(int(w*.6),int(h*.25),2)])
    return a
def tserkva(w,h):
    L,u=geo(w,h);a=grad(w,h,ramp('#101B3F','#2D4A86',6)+ramp('#4A6BA5','#A9B9DC',4),11)
    m=np.zeros((h,w),bool);m[:int(h*.55)]=1;dots(a,m,'#E9F0FB',.010,3);dots(a,m,'#8FA9D4',.02,4)
    disc(a,w*(.2 if L else .24),h*(.22 if L else .16),u*.085,'#FFF1C4')
    ridge(a,h*.60,h*.12 if L else w*.2,'#6F86B8',81,'#DCE7F6');ridge(a,h*.70,h*.07 if L else w*.12,'#3E5B8E',82,'#8FA9D2')
    ty=ridge(a,h*.80,h*.025,'#E3ECF7',83,'#FFFFFF');cx=int(w*(.62 if L else .5));g=int(ty[cx])+4;s=u/108*(1.05 if L else 1.25);S_=lambda v:int(round(v*s));im,d=D_(a)
    W1,W2,SN='#5A3622','#7A4B2D','#F2F6FC'
    def tri(x,y,bw,tw,H,c):d.polygon([(cx+S_(x-bw),g-S_(y)),(cx+S_(x+bw),g-S_(y)),(cx+S_(x+tw),g-S_(y+H)),(cx+S_(x-tw),g-S_(y+H))],fill=c)
    def cross(x,y,z=1):
        X,Y=cx+S_(x),g-S_(y);d.line([(X,Y),(X,Y-S_(7*z))],fill='#F0C24A');d.line([(X-2,Y-S_(5*z)),(X+2,Y-S_(5*z))],fill='#F0C24A')
    for x,sc in((-20,.78),(20,.78),(0,1)):
        tri(x,0,9*sc+1,9*sc,15*sc,W2);tri(x,15*sc-1,13*sc,8*sc,6*sc,SN);tri(x,21*sc-1,7*sc,7*sc,9*sc,W1);tri(x,30*sc-1,10*sc,6*sc,5*sc,SN);tri(x,35*sc-1,5*sc,5*sc,6*sc,W2);tri(x,41*sc-1,8*sc,1.2,12*sc,SN);cross(x,52*sc,sc)
        for k in range(0,int(14*sc),3):d.line([(cx+S_(x-9*sc),g-S_(k)),(cx+S_(x+9*sc),g-S_(k))],fill=W1)
        X=cx+S_(x);d.rectangle([X-1,g-S_(26*sc),X+1,g-S_(23*sc)],fill='#FFCB61')
    d.rectangle([cx-S_(3),g-S_(10),cx+S_(3),g],fill='#FFCB61');d.line([(cx,g-S_(10)),(cx,g)],fill='#B5752A');on(a,im)
    r=random.Random(4)
    for x in ([.04,.1,.17,.27,.36,.87,.94] if L else [.05,.13,.86,.95]):
        x=int(w*x);n=r.randint(18,32);Y=int(ty[x])+r.randint(3,9);spruce(a,x,Y,n,'#1D4450','#13323E')
        for i in range(2,n,4):
            q=int(((i%4)+i*.42)*.62);y=Y-n+i
            for k in(-q,-q-1,0):
                if 0<=x+k<w:a[y,x+k]=np.r_[rgb('#F2F6FC'),1]
    yy=np.arange(h)[:,None];sn=np.all(a[...,:3]==rgb('#E3ECF7'),-1)&(yy>ty[None]+2);dots(a,sn,'#C5D5EB',.2,6);dots(a,sn,'#FFFFFF',.25,7)
    for i,y in enumerate(range(g+1,h)):
        q=int(3+i*.7);o=int(6*math.sin(i/7));a[y,max(0,cx+o-q):cx+o+q]=np.r_[rgb('#F7D898' if (i<5) else '#D3DFF0'),1]
    return a
def flower(a,x,y,R,pet,cen,n=5,k=.22,rim=None):
    h,w=a.shape[:2];yy,xx=np.mgrid[max(0,int(y-R-2)):min(h,int(y+R+3)),max(0,int(x-R-2)):min(w,int(x+R+3))]
    if not yy.size:return
    d_=np.hypot(xx-x,yy-y);an=np.arctan2(yy-y,xx-x);e=R*(1-k+k*np.cos(n*an));s=a[yy,xx];s[d_<=e]=np.r_[rgb(pet),1]
    if rim:s[(d_<=e)&(d_>e-1.1)]=np.r_[rgb(rim),1]
    s[d_<=max(1,R*.34)]=np.r_[rgb(cen),1];a[yy,xx]=s
def khata(w,h):
    L,u=geo(w,h);a=grad(w,h,ramp('#5FA6D6','#CFE8F2',6)+['#FBEBC4']*4,12);r=random.Random(9)
    for X,Y,n in((.22,.12,15),(.8,.17,18)) if L else ((.3,.1,14),(.75,.2,16)):
        for i in range(n):disc(a,w*X+r.uniform(-n,n)*.8,h*Y+r.uniform(-2,1),r.uniform(1.4,3.4),r.choice(('#FFFFFF','#EDF4FA')))
    ridge(a,h*.54,h*.04,'#A9C184',91,'#C3D5A0');G=int(h*(.62 if L else .60));a[G:]=np.r_[rgb('#6FA04E'),1];m=np.zeros((h,w),bool);m[G:]=1;dots(a,m,'#5A8B40',.35,2);dots(a,m,'#93BC63',.18,3)
    s=u/108*(1.15 if L else 1.12);S_=lambda v:int(round(v*s));cx=int(w*(.36 if L else .46));g=G+S_(8);im,d=D_(a)
    B=S_(33);H=S_(25);d.rectangle([cx-B,g-H,cx+B,g],fill='#FBF8F0');d.rectangle([cx-B,g-S_(4),cx+B,g],fill='#3F6FA8')
    # стріха
    T='#C89B4B';d.polygon([(cx-B-S_(7),g-H+S_(3)),(cx+B+S_(7),g-H+S_(3)),(cx+B-S_(9),g-H-S_(24)),(cx-B+S_(9),g-H-S_(24))],fill=T)
    for i in range(26):
        x=cx-B-S_(5)+i*S_(74)//26;d.line([(x,g-H+S_(3)),(cx+(x-cx)*.72,g-H-S_(22))],fill='#A67A32' if i%2 else '#DDB463')
    for x in range(cx-B-S_(7),cx+B+S_(7),2):d.point((x,g-H+S_(3)),fill='#7E5A22')
    d.rectangle([cx+S_(10),g-H-S_(31),cx+S_(16),g-H-S_(20)],fill='#F4EEE0');d.rectangle([cx+S_(9),g-H-S_(32),cx+S_(17),g-H-S_(31)],fill='#B9654A')
    for x in(-24,12):
        X=cx+S_(x);d.rectangle([X-1,g-S_(19),X+S_(12)+1,g-S_(8)],fill='#3F6FA8');d.rectangle([X+1,g-S_(18)+1,X+S_(12)-1,g-S_(9)],fill='#20324A');d.line([(X+S_(6),g-S_(18)),(X+S_(6),g-S_(9))],fill='#FBF8F0');d.line([(X,g-S_(14)),(X+S_(12),g-S_(14))],fill='#FBF8F0')
        for k in range(0,S_(13),3):d.point((X+k,g-S_(21)),fill='#C9301F');d.point((X+k+1,g-S_(22)),fill='#C9301F')
    X=cx-S_(6);d.rectangle([X,g-S_(19),X+S_(11),g],fill='#7A4B2D');d.line([(X+S_(5),g-S_(19)),(X+S_(5),g)],fill='#5A3622');d.point((X+S_(8),g-S_(9)),fill='#F0C24A');on(a,im)
    # дерево
    tx=int(w*(.74 if L else .9));ty=G-S_(20);im,d=D_(a);d.polygon([(tx-2,G+4),(tx+3,G+4),(tx+1,ty),(tx-1,ty)],fill='#6B4A2E');on(a,im)
    for i in range(34):disc(a,tx+r.uniform(-15,15)*s,ty+r.uniform(-15,9)*s,r.uniform(3,6)*s,r.choice(('#4F8A3E','#5F9C49','#3F7634')))
    for i in range(26):a[int(np.clip(ty+r.uniform(-15,9)*s,0,h-1)),int(np.clip(tx+r.uniform(-14,14)*s,0,w-1))]=np.r_[rgb('#C9301F'),1]
    # тин
    f=int(h*(.90 if L else .80));im,d=D_(a)
    for x in range(-2,w+4,3):
        t=f-S_(17)-(x//3)%2;d.line([(x,t),(x,f+3)],fill='#7E5A3A')
    for j in range(5):
        y=f-S_(13)+j*S_(3)
        for x in range(w):d.point((x,y+(1 if (x//3+j)%2 else 0)),fill='#A67C52' if (x//3+j)%2 else '#C39A6B')
    def pot(X,Y,c,b):
        d.polygon([(X-3,Y),(X+3,Y),(X+5,Y-4),(X+4,Y-8),(X+2,Y-10),(X-2,Y-10),(X-4,Y-8),(X-5,Y-4)],fill=c);d.rectangle([X-3,Y-12,X+3,Y-11],fill=c);d.line([(X-4,Y-5),(X+4,Y-5)],fill=b);d.line([(X-4,Y-3),(X+4,Y-3)],fill=b)
    for q,(c,b) in zip((.56,.9) if L else (.2,.62),(('#B9562F','#F2D9A0'),('#2F5F99','#F6EDDD'))):pot(int(w*q),f-S_(16),c,b)
    on(a,im)
    # мальви
    for q in ([.03,.09,.15,.46,.66,.72,.78,.97] if L else [.05,.36,.44,.8,.93]):
        X=int(w*q);n=r.randint(int(26*s),int(38*s));c=r.choice(('#D8392B','#E8748C','#B0246A','#F6E9EC','#E5533D'));Y=f+4
        for k in range(n):a[max(0,Y-k),min(w-1,X+int(1.2*math.sin(k/9)))]=np.r_[rgb('#2F6B33'),1]
        for k in range(3,n,3):
            z=k/n;o=(-1)**k*(3-2*z);R=(3.8-2.7*z)*s
            if z<.3:flower(a,X+o*1.6,Y-k,R,'#3F8440','#2F6B33',3,.2)
            elif R>1.7:flower(a,X+o,Y-k,R,c,'#F3CF5B',5,.14,'#8E1A3A' if c!='#F6E9EC' else '#E8A9BC')
            else:a[max(0,Y-k),min(w-1,int(X+o*.5))]=np.r_[rgb(c),1]
    return a
def kit(w,h):
    """Котик на підвіконні, за вікном зимова ніч, фіранка з вишивкою."""
    L,u=geo(w,h);a=full(w,h);a[...,:3]=rgb('#5B2A24');r=random.Random(2)
    fx=int(w*(.30 if L else .06));fw=int(w*(.40 if L else .88));fy=int(h*(.05 if L else .14));sill=int(h*(.80 if L else .70))
    pt=grid('khrest',['#6B342C']*7)
    for j,y in enumerate(range(-4,h,22)):
        for x in range(-6+(j%2)*11,w,22):put(a,pt,x,y)
    n=nich(192,108)[:, :] if False else grad(fw,sill-fy,ramp('#0B1533','#2A4A7F',8),3)
    H=sill-fy;m=np.ones((H,fw),bool);dots(n,m,'#DCE7F6',.02,3);disc(n,fw*.74,H*.22,u*.075,'#F7EBC0');ridge(n,H*.72,H*.05,'#DCE7F3',8,'#FFFFFF')
    for q in(.1,.24,.9):spruce(n,int(fw*q),int(H*.76),r.randint(16,24),'#1C4450','#12303B')
    a[fy:sill,fx:fx+fw]=n;im,d=D_(a);WD='#E9DDC6';W2='#C9B892'
    d.rectangle([fx-4,fy-4,fx+fw+3,fy-1],fill=WD);d.rectangle([fx-4,fy-4,fx-1,sill],fill=WD);d.rectangle([fx+fw,fy-4,fx+fw+3,sill],fill=WD);d.line([(fx-4,fy-4),(fx+fw+3,fy-4)],fill=W2)
    mx=fx+fw//2;d.rectangle([mx-1,fy,mx+1,sill],fill=WD);my=fy+int(H*.36);d.rectangle([fx,my-1,fx+fw,my+1],fill=WD)
    d.rectangle([0 if not L else fx-14,sill,w if not L else fx+fw+13,sill+5],fill=WD);d.rectangle([0 if not L else fx-14,sill+6,w if not L else fx+fw+13,sill+7],fill=W2);on(a,im)
    # фіранки
    cw=int(fw*(.27 if L else .24));g=grid('romb-i-kvitka','red');g=np.rot90(g)
    for side in(0,1):
        x0=fx-7 if side==0 else fx+fw+7-cw
        for y in range(max(0,fy-7),sill-2):
            t=(y-fy+7)/(sill-fy);k=int(cw*(1-.35*math.sin(min(1,t*1.25)*math.pi/1.0)*(t<.8)))
            xs=range(x0,x0+k) if side==0 else range(x0+cw-k,x0+cw)
            for x in xs:
                if 0<=x<w:a[y,x]=np.r_[rgb('#F7F1E4' if (x//2)%3 else '#E3D8C4'),1]
        # вишита смуга по краю
        for y in range(max(0,fy-7),sill-2):
            t=(y-fy+7)/(sill-fy);k=int(cw*(1-.35*math.sin(min(1,t*1.25)*math.pi)*(t<.8)))
            row=g[(y-fy)%g.shape[0]]
            for i in range(9):
                x=(x0+k-11+i) if side==0 else (x0+cw-k+2+i)
                if row[i,3] and 0<=x<w:a[y,x]=row[i]
    im,d=D_(a);d.rectangle([fx-10,fy-9,fx+fw+9,fy-7],fill='#7A4B2D');on(a,im)
    # кіт спиною
    s=u/108*(1.12 if L else 1.35);S_=lambda v:int(round(v*s));X=mx-S_(14 if L else 12);Y=sill;im,d=D_(a);K='#17131C';O='#D98A3A'
    c=O;dk='#A85F20'
    d.ellipse([X-S_(13),Y-S_(27),X+S_(13),Y+S_(3)],fill=c);d.ellipse([X-S_(9),Y-S_(42),X+S_(9),Y-S_(24)],fill=c)
    d.polygon([(X-S_(9),Y-S_(34)),(X-S_(8),Y-S_(48)),(X-S_(1),Y-S_(40))],fill=c);d.polygon([(X+S_(9),Y-S_(34)),(X+S_(8),Y-S_(48)),(X+S_(1),Y-S_(40))],fill=c)
    for k in(0,5,10):d.line([(X-S_(12)+k//3,Y-S_(19)+S_(k)),(X-S_(6),Y-S_(17)+S_(k))],fill=dk);d.line([(X+S_(12)-k//3,Y-S_(19)+S_(k)),(X+S_(6),Y-S_(17)+S_(k))],fill=dk)
    for k in(-4,0,4):d.line([(X+S_(k),Y-S_(42)),(X+S_(k),Y-S_(37))],fill=dk)
    d.line([(X-S_(8),Y-S_(26)),(X+S_(8),Y-S_(26))],fill='#C9301F',width=2);d.point((X,Y-S_(24)),fill='#F0C24A')
    d.line([(X+S_(10),Y-1),(X+S_(20),Y+S_(3)),(X+S_(24),Y+S_(12)),(X+S_(20),Y+S_(17))],fill=c,width=max(3,S_(3)),joint='curve');d.rectangle([X-S_(12),Y,X+S_(12),Y+S_(1)],fill=c);on(a,im)
    # глечик з калиною
    X=mx+S_(17 if L else 16);im,d=D_(a);d.polygon([(X-S_(5),Y),(X+S_(5),Y),(X+S_(8),Y-S_(8)),(X+S_(6),Y-S_(14)),(X+S_(4),Y-S_(18)),(X-S_(4),Y-S_(18)),(X-S_(6),Y-S_(14)),(X-S_(8),Y-S_(8))],fill='#2F5F99');d.line([(X-S_(7),Y-S_(9)),(X+S_(7),Y-S_(9))],fill='#F6EDDD');d.line([(X-S_(7),Y-S_(6)),(X+S_(7),Y-S_(6))],fill='#F0C24A')
    for q,l in((-.5,17),(-.1,21),(.35,18),(.7,12),(-.9,12)):d.line([(X,Y-S_(18)),(X+S_(l*math.sin(q)),Y-S_(18+l*math.cos(q)))],fill='#5A7A3A')
    on(a,im)
    for q,l in((-.5,17),(-.1,21),(.35,18),(.7,12),(-.9,12)):
        for i in range(9):disc(a,X+S_(l*math.sin(q))+r.uniform(-3,3)*s,Y-S_(18+l*math.cos(q))+r.uniform(-2,4)*s,.9,r.choice(('#D8392B','#B3261E')))
    return a
def lebedi(w,h):
    L,u=geo(w,h);a=grad(w,h,ramp('#4C3F86','#C27A9E',4)+ramp('#F0A08C','#FBD8A6',4)+['#FDE9C6']*2,13);W=int(h*(.56 if L else .55));cx=int(w*.5);R=u*(.17 if L else .22)
    disc(a,cx,W-R*1.25,R,'#FFF3CB');ridge(a,h*.50 if L else h*.51,h*.03,'#6D5A92',101,'#9E7FAE')
    ref=a[:W][::-1][:h-W].copy();a[W:W+ref.shape[0]]=ref;
    if W+ref.shape[0]<h:a[W+ref.shape[0]:]=a[W+ref.shape[0]-1]
    a[W:,:,:3]=a[W:,:,:3]*.80+rgb('#3A4F96')*.20;r=random.Random(3)
    for y in range(W+1,h,2):
        for _ in range(int(w/26)):
            x=r.randrange(w);n=r.randint(3,9);z=abs(x-cx)<R*1.4;a[y,x:x+n]=np.r_[rgb('#FFE6B8' if z else r.choice(('#8D7FBB','#B08FBD','#5C5C9E'))),1]
    s=u/108*(1.05 if L else .86)
    def swan(X,Y,f):
        im,d=D_(a);q=lambda x,y:(X+f*x*s,Y-y*s)
        d.polygon([q(-22,3),q(-26,12),q(-14,9),q(-2,13),q(8,9),q(11,3),q(7,-2),q(-14,-2)],fill='#FFFFFF')
        d.line([q(8,5),q(14,12),q(12,20),q(9,27),q(13,33),q(18,31)],fill='#FFFFFF',width=max(3,int(4*s)),joint='curve');d.ellipse([*sorted([q(12,35),q(20,28)])[0][:1],q(0,35)[1],sorted([q(12,35),q(20,28)])[1][0],q(0,28)[1]],fill='#FFFFFF')
        d.polygon([q(19,33),q(26,29),q(19,29)],fill='#E2661F');d.line([q(18,32),q(20,32)],fill='#1C1526',width=1)
        for k in(0,4,8):d.line([q(-20+k,6-k*.2),q(-6+k,9-k*.6)],fill='#CBD3EA')
        d.line([q(-15,-1),q(7,-1)],fill='#CBD3EA');M=np.asarray(im)[...,3]>0;O=np.zeros_like(M)
        for v in((1,0),(-1,0),(0,1),(0,-1)):O|=np.roll(np.roll(M,v[0],0),v[1],1)
        a[O&~M]=np.r_[rgb('#6A5FA0'),1];on(a,im)
        for i in range(int(16*s)):
            y=int(Y+3*s+i)
            if y<h and i%2==0:
                k=int((18-i*.8)*s)
                if k>2:x=int(X-f*7*s);a[y,max(0,x-k):x+k]=np.r_[rgb('#E9E3F2'),1]
    y=int(h*(.76 if L else .70));swan(int(cx-29*s),y,1);swan(int(cx+29*s),y+2,-1)
    im,d=D_(a)
    for side in(0,1):
        for i in range(16 if L else 12):
            x=int(i*(2.6 if L else 2)+r.uniform(-1,1));x=x if side==0 else w-1-x;H=r.randint(int(30*s),int(56*s))*(1-i/28);d.line([(x,h),(x+r.randint(-3,3),h-H)],fill='#26233F')
            if i%2==0:X=x+r.randint(-1,1);d.rectangle([X-1,h-H-8,X+1,h-H],fill='#4A2D22')
    on(a,im);return a
def fly(a,X,Y,s,f=1,k='#1C1526'):
    im,d=D_(a);q=lambda x,y:(X+f*x*s,Y-y*s);W='#FFFFFF'
    d.polygon([q(-13,0),q(-4,4),q(8,4),q(12,1),q(8,-2),q(-4,-3)],fill=W)
    d.line([q(10,2),q(17,4),q(24,3)],fill=W,width=max(2,int(3*s)));d.polygon([q(24,5),q(37,2),q(24,1)],fill='#C9301F')
    d.polygon([q(-12,1),q(-19,3),q(-20,-1),q(-13,-1)],fill=W);d.line([q(-18,0),q(-33,-2)],fill='#C9301F',width=max(1,int(1.4*s)))
    d.polygon([q(7,3),q(3,17),q(-5,33),q(-9,31),q(-6,18),q(-5,3)],fill=W);d.polygon([q(-9,31),q(-5,34),q(1,20),q(-5,14),q(-9,17),q(-17,27),q(-15,31)],fill=k);d.polygon([q(-5,3),q(-6,16),q(-15,22),q(-14,12)],fill=k)
    d.polygon([q(8,-1),q(14,-10),q(12,-20),q(6,-14),q(-2,-2)],fill='#D9D5E3');d.polygon([q(12,-20),q(15,-11),q(18,-20),q(14,-26)],fill=k);d.point(q(24,3.6),fill='#1C1526');on(a,im)
def leleky(w,h):
    L,u=geo(w,h);a=grad(w,h,ramp('#2B4C8C','#7FA4CF',4)+ramp('#C9C8D6','#F8D49A',4)+['#FCE7BC']*3,17);disc(a,w*(.60 if L else .5),h*(.46 if L else .42),u*(.27 if L else .36),'#FFF2C6')
    ridge(a,h*.74,h*.04,'#7C94AE',111,'#A9BACB');ridge(a,h*.82,h*.03,'#5E8453',112,'#89AB6C');ty=ridge(a,h*.90,h*.015,'#E5B23F',113,'#F6D37A')
    yy=np.arange(h)[:,None];m=yy>ty[None];dots(a,m,'#C98F27',.35,2);dots(a,m,'#F6D06A',.25,3);grass(a,ty,'#D9A233',5,5,.6)
    if L:fly(a,int(w*.57),int(h*.43),.92);fly(a,int(w*.28),int(h*.27),.55);fly(a,int(w*.85),int(h*.24),.42)
    else:fly(a,int(w*.46),int(h*.46),1.02);fly(a,int(w*.74),int(h*.24),.5);fly(a,int(w*.26),int(h*.18),.42)
    return a
def ozdoba(kind,bg,d,s):
    """Предмет на чистому полотні."""
    W,H=d or (0,0);n=101;a=C0(n,n);c=50;r=random.Random(4);im=None
    if kind=='vinok':
        R=33
        for i in range(330):
            q=r.random()*2*math.pi;k=R+r.gauss(0,3);x,y=c+k*math.cos(q),c+k*math.sin(q);l=r.uniform(3,6);p=q+r.choice((-1,1))*r.uniform(.6,1.5)
            for t in range(int(l)):
                X,Y=int(x+t*math.cos(p)),int(y+t*math.sin(p))
                if 0<=X<n and 0<=Y<n:a[Y,X]=np.r_[rgb(r.choice(('#3F8440','#2C6B38','#6B9C48'))),1]
        F=[('#D8392B','#1E1717',5,.09,'#A3211C',7.8),('#F7F3EA','#F0B93A',9,.24,None,5.6),('#3F6FC0','#1D2F66',8,.3,None,4.8),('#F2BE33','#5B3419',11,.2,None,6.4),('#E8748C','#F6E9A0',5,.18,'#B8405F',5.4)]
        for i in range(23):
            q=i/23*2*math.pi;p,z,k,am,rim,R0=F[(i*3+(i//5))%5];o=(1.5 if i%2 else -2.5);flower(a,c+(R+o)*math.cos(q),c+(R+o)*math.sin(q),R0,p,z,k,am,rim)
    if kind=='kavun':
        yy,xx=np.mgrid[0:n,0:n];x,y=xx-c,yy-28;rr=np.hypot(x,y);m=y>=0
        for R,col in((44,'#1F5B33'),(41,'#6FAE52'),(38,'#EAF2D0'),(36,'#E4473B')):a[m&(rr<=R)&(np.abs(x)<=R-.5)]=np.r_[rgb(col),1]
        an=np.arctan2(y,x);a[m&(rr<=44)&(rr>41)&(np.sin(an*26)>.2)]=np.r_[rgb('#123D22'),1];a[m&(rr<=36)&(rr>30)]=np.r_[rgb('#D8392F'),1]
        for R_,k in((28,7),(18,4),(9,2)):
            for i in range(k):
                q=(i+.5)/k*math.pi;X,Y=int(c+R_*math.cos(q)),int(28+R_*math.sin(q)+1);a[Y-1:Y+2,X]=np.r_[rgb('#1E1717'),1];a[Y,X-1 if q>1.57 else X+1]=np.r_[rgb('#1E1717'),1]
    if kind=='pysanka':
        yy,xx=np.mgrid[0:n,0:n];y=(yy-c)/45;x=(xx-c)/(33*(1+.10*y));E_=x**2+y**2<=1;a[E_]=np.r_[rgb('#7D1419'),1]
        def b(y0,y1,col):a[E_&(yy>=y0)&(yy<y1)]=np.r_[rgb(col),1]
        for y0,y1 in((30,32),(68,70)):b(y0,y1,'#F0C24A')
        b(33,67,'#1E1717');st=grid('vosmykutna-zirka',['#F0C24A','#F6EDDD','#D8392B','#F6EDDD','#F6EDDD','#D8392B','#FFFFFF']);t=C0(n,n)
        put(t,st,40,40);put(t,st,14,40);put(t,st,66,40)
        for y0 in(34,65):t[y0,::2]=np.r_[rgb('#F6EDDD'),1]
        kr=grid('kryvulka',['#F6EDDD','#F0C24A']+['#F6EDDD']*5)
        for x0 in(-16,17,50,83):put(t,kr[:9],x0,20);put(t,kr[:9][::-1],x0,72)
        rz=grid('khrestyk-kvitka',['#F0C24A','#F6EDDD','#F6EDDD','#3F8E4C','#3F8E4C','#F0C24A','#F0C24A']);put(t,rz,46,9);put(t,rz,46,84)
        k=(t[...,3]>0)&E_;a[k]=t[k];ed=E_&~((np.roll(E_,1,0))&np.roll(E_,-1,0)&np.roll(E_,1,1)&np.roll(E_,-1,1));a[ed]=np.r_[rgb('#5A0D12'),1]
    if d is None:return a
    return vign(render(a,s,bg,.5 if bg<'#5' else .16,W,H,.5,(W-n*s)//2,(H-n*s)//2,depth=1.6),.45 if bg<'#5' else .2)
SC={'mlyn':mlyn,'trembita':trembita,'tserkva':tserkva,'khata':khata,'kit':kit,'lebedi':lebedi,'leleky':leleky}
J2={}
for n,fn in SC.items():J2[n+'-d']=lambda fn=fn:FS(fn,D);J2[n+'-p']=lambda fn=fn:FS(fn,P)
RB=PALETTES['redblue'];WH=['#F6EDDD']*7
J2.update({
'vinok-d':lambda:ozdoba('vinok','#171412',FD,10),'vinok-p':lambda:ozdoba('vinok','#F0E9DB',FP,10),
'kavun-d':lambda:ozdoba('kavun','#F0E9DB',FD,9),'kavun-p':lambda:ozdoba('kavun','#16302A',FP,10),
'pysanka-d':lambda:ozdoba('pysanka','#171412',FD,10),'pysanka-p':lambda:ozdoba('pysanka','#171412',FP,10),
'pivnyk-d':lambda:center('pivnyk',['#C42A20','#231C18','#E0B23A','#3F8E4C','#2C6B38','#8E1B1B','#E5574F'],'#F0E9DB',FD,36,.16),'pivnyk-p':lambda:center('pivnyk',['#C42A20','#EFE6D6','#E0B23A','#3F8E4C','#2C6B38','#8E1B1B','#E5574F'],'#1C2A44',FP,36),
'romb-p':lambda:center('romb-iz-rizhkamy',['#F6EDDD','#5E0E12','#F0C24A','#F6EDDD','#F6EDDD','#5E0E12','#F6EDDD'],'#7D1419',FP,26),'romb-d':lambda:center('romb-iz-rizhkamy',['#F6EDDD','#5E0E12','#F0C24A','#F6EDDD','#F6EDDD','#5E0E12','#F6EDDD'],'#7D1419',FD,24),
'derevo-p':lambda:center('derevo-zhyttia',['#F0C24A','#F6EDDD','#7D1419','#C98F2E','#C98F2E','#F0C24A','#F6EDDD'],'#5E1216',FP,20),
'bile-d':lambda:wall('vosmykutna-zirka',['#FFFDF8','#DDD3C1']+['#FFFDF8']*5,'#DDD3C1',FD,14,5,5,True,.6,.3,1.25),
'hilka-p':lambda:center('hilka-ruzhi',['#C42A20','#EFE6D6','#E0B23A','#3F8E4C','#2C6B38','#8E1B1B','#E5574F'],'#14110F',FP,30),
'zelene-d':lambda:wall('romb-i-kvitka',['#F6EDDD','#E0B23A','#F0C24A','#F6EDDD','#E7D9C0','#F6EDDD','#FFFFFF'],'#1E4A38',FD,12,0,7,False,.4),'zelene-p':lambda:wall('romb-iz-rizhkamy',['#F6EDDD','#E0B23A','#F0C24A','#F6EDDD','#E7D9C0','#F6EDDD','#FFFFFF'],'#1E4A38',FP,13,3,3,True,.4),
'chornobile-p':lambda:wall('rozeta-z-lystiam',['#F3ECDE','#171412','#F3ECDE','#BDB29E','#F3ECDE','#171412','#CFC4B0'],'#171412',FP,14,4,4,True,.45),'chornobile-d':lambda:wall('rozeta-z-lystiam',['#F3ECDE','#171412','#F3ECDE','#BDB29E','#F3ECDE','#171412','#CFC4B0'],'#171412',FD,12,4,4,True,.45),
'maky-uzir-p':lambda:wall('mak','red','#F0E9DB',FP,16,6,6,True,.33),'maky-uzir-d':lambda:wall('mak','red','#F0E9DB',FD,15,6,6,True,.33),
'rozy-p':lambda:wall('ruzha','red','#171412',FP,13,3,3,True,.45),'rozy-d':lambda:wall('ruzha','red','#171412',FD,12,3,3,True,.45),
'chervone-p':lambda:wall('romb-iz-khrestykom','onred','#8F1A18',FP,14,2,2,True,.4),'syne-d':lambda:wall('vosmykutna-zirka','blue','#1D3C6E',FD,13,4,4,True,.4),'bile-p':lambda:wall('vosmykutna-zirka',['#FFFDF8','#DDD3C1']+['#FFFDF8']*5,'#DDD3C1',FP,15,5,5,True,.6,.3,1.25),
'prez-5':lambda:band('romb-i-kvitka',WH,'#8F1A18',FD,11,'b',0,True,40,.4),
'prez-6':lambda:band('baraniachi-rizhky',['#1E1A18','#C42A20','#C42A20','#1E1A18','#1E1A18','#C42A20','#C42A20'],'#F3EDE1',FD,11,'l',0,True,40),
'prez-7':lambda:band('kryvulka',['#F0C24A','#F6EDDD','#F0C24A','#F6EDDD','#F6EDDD','#F6EDDD','#F6EDDD'],'#1D3C6E',FD,12,'t',0,True,40,.4),
'prez-8':lambda:band('ptashky-bilia-kvitky',PALETTES['red'],'#F6F3EC',FD,9,'b',4,True,30),
'ramka-4':lambda:ramka('zubchyky',['#B3261E','#231C18']+['#C9A227']*5,'#FBF8F1',(1754,1240),11,44,0,'mak'),
'ramka-5':lambda:ramka('romb-i-kvitka',['#1E4A38','#C9A227','#C9A227','#1E4A38','#1E4A38','#8E1B1B','#3F8E4C'],'#FBFAF6',(1240,1754),10,40,0,'romb-iz-khrestykom'),
'ramka-7':lambda:ramka('lantsiuzhok-z-rombiv',PALETTES['blue'],'#FBFAF6',(1240,1754),10,40,0,'rozeta-z-lystiam'),
'ramka-8':lambda:ramka('khvylia-z-lystiam',PALETTES['red'],'#FBF8F1',(1754,1240),10,44,0,'ruzha'),
'ramka-6':lambda:ramka('lantsiuzhok-z-rombiv',RB,'#FBF8F1',(1754,1240),10,44,0,'vosmykutna-zirka'),
})
def one2(k): img(J2[k]()).save(f'out/{k}.png');return k
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    K=[k for k in J2 if not sys.argv[1:] or any(k.startswith(x) for x in sys.argv[1:])]
    with ProcessPoolExecutor(4) as p:print(len(list(p.map(one2,K))))
    T=[Image.open(f'out/{k}.png').convert('RGB') for k in K]
    def sheet(L,sz,c,o):
        if not L:return
        W=Image.new('RGB',(c*(sz[0]+6),-(-len(L)//c)*(sz[1]+6)))
        for i,t in enumerate(L):t=t.copy();t.thumbnail(sz);W.paste(t,(i%c*(sz[0]+6),i//c*(sz[1]+6)))
        W.save(o)
    sheet([t for t in T if t.width>t.height],(620,440),3,'s-d.png');sheet([t for t in T if t.width<t.height],(300,650),6,'s-p.png')
