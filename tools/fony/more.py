from scenes import *
import subprocess,os
PAL={'gold':['#D9A92F','#8E1B1B','#F2D27A','#3F7D46','#235C30','#B3261E','#E9C35B'],'red':['#C42A20','#EFE6D6','#E0B23A','#3F8E4C','#2C6B38','#8E1B1B','#E5574F'],'mono':['#EFE6D6','#BFB4A0','#FFFFFF','#CFC4B0','#A99D88','#D8CDB9','#FFFFFF'],
'onred':['#F6EDDD','#5E0E12','#F0C24A','#F6EDDD','#E7D9C0','#F6EDDD','#FFFFFF'],'blue':['#E9EEF4','#8FB4DB','#F0C75A','#A9C7E6','#6E9ACB','#C9DBEE','#FFFFFF'],'bw':['#1E1A18','#1E1A18','#C42A20','#1E1A18','#1E1A18','#C42A20','#1E1A18'],'tone':['#F7F2E8','#EDE5D6','#FFFFFF','#F3ECDE','#EFE7D8','#F3ECDE','#FFFFFF']}
def pal_(p): return PAL.get(p) or PALETTES.get(p) if isinstance(p,str) else p
def center(name,pal,bg,d,s,lit=.5,dy=0):
    g=grid(name,pal_(pal));W,H=d;h,w=g.shape[:2]
    return vign(render(g,s,bg,lit,W,H,.5,(W-w*s)//2,(H-h*s)//2+dy,depth=1.6),.45)
def odyn(bg,c,d):
    W,H=d;s=int(min(W,H)*.52);g=np.zeros((1,1,4));g[0,0]=np.r_[rgb(c),1]
    b=cloth(W,H,bg,20,depth=1.8)*light(W,H,.5)
    return vign(stitch(b,g,s,(W-s)//2,(H-s)//2,shadow=.55,T=tile(s,.105,.545,2)),.45)
def wall(name,pal,bg,d,s,gx,gy,shift,sh=.33,lit=.22,gain=1.):
    W,H=d;return vign(render(repeat(grid(name,pal_(pal)),W//s+2,H//s+2,gx,gy,shift),s,bg,lit,W,H,sh,gain=gain),.25)
def band(name,pal,bg,d,s,side,gap=0,line=True,off=0,lit=.18):
    """Смуга по краю: решта полотна вільна для тексту."""
    W,H=d;g=grid(name,pal_(pal));b=cloth(W,H,bg,14,depth=1.4)*light(W,H,lit)
    n=(W if side in'bt' else H)//s+4
    if side in 'lr':g=np.rot90(g).copy()
    u=g if side in 'bt' else np.rot90(g,-1).copy()
    st=[]
    row=np.zeros((u.shape[0]+(8 if line else 0),n,4))
    ox=((n-u.shape[1])//2)%(u.shape[1]+gap)-(u.shape[1]+gap)
    for x in range(ox,n,u.shape[1]+gap):put(row,u,x,4 if line else 0)
    if line:
        c=np.r_[rgb(pal_(pal)[0]),1];k=np.r_[rgb(pal_(pal)[1]),1];row[0]=c;row[-1]=c;row[2,::2]=k;row[-3,1::2]=k
    a=row if side in 'bt' else np.rot90(row)
    ah,aw=a.shape[:2];x=(W-aw*s)//2;y=(H-ah*s)//2
    if side=='b':y=H-ah*s-off
    if side=='t':y=off
    if side=='l':x=off
    if side=='r':x=W-aw*s-off
    return vign(stitch(b,a,s,x,y),.18)
def ramka(name,pal,bg,d,s,m,gap=1,corner=None):
    """Рамка: смуги з чотирьох боків і мотив у кутах."""
    W,H=d;g=grid(name,pal_(pal));t=g.shape[0];b=cloth(W,H,bg,14,depth=1.2)*light(W,H,.12) if bg else None
    cw,ch=(W-2*m)//s,(H-2*m)//s;a=C0(cw,ch);cg=grid(corner or name,pal_(pal));cs=max(cg.shape[0],cg.shape[1],t)
    def line(n):
        L=np.zeros((t,n,4));st=g.shape[1]+gap;o=((n-g.shape[1])//2)%st-st
        for x in range(o,n,st):put(L,g,x,0)
        return L
    X=line(cw-2*cs-2);Y=line(ch-2*cs-2);q=(cs-t)//2
    put(a,X,cs+1,q);put(a,X[::-1],cs+1,ch-q-t);put(a,np.rot90(Y),q,cs+1);put(a,np.rot90(Y,-1),cw-q-t,cs+1)
    for x in(0,cw-cs):
        for y in(0,ch-cs):put(a,cg,x+(cs-cg.shape[1])//2,y+(cs-cg.shape[0])//2)
    c1=np.r_[rgb(pal_(pal)[0]),1];z=q-3 if q>2 else 0
    for y in (z,ch-1-z):a[y,cs+2:cw-cs-2]=c1
    for x in (z,cw-1-z):a[cs+2:ch-cs-2,x]=c1
    return stitch(b,a,s,(W-cw*s)//2,(H-ch*s)//2)
def leleka(w,h):
    a=grad(w,h,ramp('#2F3E78','#B2567F',4)+ramp('#E77E5B','#F9C66B',4)+['#FBDD93']*3,7);cy=h*(.52 if w>h else .56);R=h*.15 if w>h else w*.24;X=int(w*(.68 if w>h else .5));disc(a,X,cy,R,'#FFF0BE')
    ridge(a,h*.80,h*.03,'#6B4367',51,'#A45E77');ridge(a,h*.88,h*.02,'#33284A',52,'#6B4367')
    K='#1C1526';T=int(cy+R*.55);a[T:,X-1:X+1]=np.r_[rgb(K),1]
    nw=int(R*.62)
    r=random.Random(2)
    for i in range(int(nw*.42)):
        q=nw-int(i*i*.10)-r.randint(0,1);a[T-1+i-int(nw*.2),X-q:X+q]=np.r_[rgb(K),1]
    S=1 if w>h else 1
    L=['..................KKKK..........','.................KKWWKK.........','.................KWWkWKrrrrrrr..','.................KWWWWKKrrr.....','.................KKWWK..........','..................KWWK..........','..................KWWK..........','.................KKWWK..........','................KKWWK...........','.........KKKKKKKKWWWK...........','......KKKWWWWWWWWWWWK...........','....KKWWWWWWWWWWWWWWK...........','..KKKKKWWWWWWWWWWWWKK...........','KKKKKKKKKWWWWWWWWWKK............','.KKKKKKKKKKKWWWWKKK.............','...KKKKKKKKKKKKKK...............','.....KKKK...KrK.................','............rr..................','............rr..................','............rr..................','............rr..................','............rr..................','............rr..................','...........rrr..................']
    for y,l in enumerate(L):
        for x,c in enumerate(l):
            if c!='.':a[T-int(nw*.2)-len(L)+1+y,X-13+x]=np.r_[rgb({'K':K,'k':K,'W':'#FFFFFF','r':'#C9301F'}[c]),1]
    for bx,by,z in ((.2,.2,3),(.27,.26,2),(.14,.29,2)) if w>h else((.2,.2,3),(.34,.25,2),(.16,.29,2)):
        x,y=int(w*bx),int(h*by)
        for i in range(-z*2,z*2+1):a[y+int(abs(i)*.0-min(abs(i),z)*.7+ (abs(i)-z)*.6*(abs(i)>z)),x+i]=np.r_[rgb('#2A2145'),1]
    return a
def pshenytsia(w,h):
    a=grad(w,h,ramp('#1F5FA8','#5D9BD3',7)+['#86B8E2']*3,8,.03);H=int(h*.56);yy=np.arange(h)[:,None]
    m=np.zeros((h,w),bool);m[H:]=1;a[m]=np.r_[rgb('#E9B43A'),1];dots(a,m,'#D2962A',.35,3);dots(a,m,'#F6D06A',.3,4);r=random.Random(6)
    for x in range(w):
        if r.random()<.5:
            y=H+r.randint(0,6)
            for k in range(r.randint(5,14)):
                if y-k>=0:a[y-k,x]=np.r_[rgb('#D9A233' if k<3 else '#EFC350'),1]
    n0=int(w/(8.5 if w>h else 7.5))
    for q in range(n0*2):
        front=q>=n0;x=int((q%n0+.5+r.uniform(-.35,.35))*w/n0);y=int(H-(h*.02 if front else h*.10)+r.uniform(0,h*(.17 if front else .07)));n=r.randint(17,22) if front else r.randint(11,14);sw=r.choice((-1,1))
        hi,md,lo=('#FFE79A','#F2BE45','#B9791A') if front else ('#F6D377','#DDA638','#A86C17')
        def pt(X,Y,c):
            if 0<=X<w and 0<=Y<h:a[Y,X]=np.r_[rgb(c),1]
        for i in range(n,h):pt(x+int(sw*2*math.sin(i/26)),y+i,lo if i%7 else md)
        for i in range(n):
            k=i%4;wd=3 if 3<i<n-3 else 2
            pt(x,y+i,md)
            for u in range(1,wd+1):
                if (i+u)%4!=3:pt(x-u,y+i-u+1,hi if u<wd else md);pt(x+u,y+i-u+1,md if u<wd else lo)
        for u in range(-2,3):
            for i in range(8 if front else 5):pt(x+u+int(u*i*.28),y-2-i+abs(u),hi if u<1 else md)
    return a
def nytka(bg,c,d):
    W,H=d;b=vign(cloth(W,H,bg,16,depth=1.8)*light(W,H,.5),.45);S=3;k=min(W,H)/1080
    lay=Image.new('L',(W*S,H*S),0);dr=ImageDraw.Draw(lay);p=[];cx,cy=W/2,H/2
    # серце однією ниткою
    pts=[]
    for i in range(400):
        t=-math.pi+2*math.pi*i/399+.0;x=16*math.sin(t)**3;y=-(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t));pts.append((cx+x*17*k,cy+y*17*k))
    lo=pts[0];tail=[(lo[0]-(1-i/80)**1.4*(W*.62),lo[1]+math.sin(i/80*math.pi*1.5)*60*k*(1-i/80)+(1-i/80)*H*.10) for i in range(80)]
    end=[(lo[0]+i/60*W*.20,lo[1]+math.sin(i/60*math.pi)*50*k) for i in range(61)]
    P_=tail+pts+end;w_=11*k;H_=np.zeros((H,W));col=rgb(c)
    dr.line([(x*S,y*S) for x,y in P_],fill=255,width=int(w_*S),joint='curve')
    m=np.asarray(lay.resize((W,H),Image.LANCZOS),float)/255
    bl=np.asarray(lay.resize((W,H),Image.LANCZOS).filter(ImageFilter.GaussianBlur(w_*.28)),float)/255
    sh=np.asarray(lay.resize((W,H),Image.LANCZOS).filter(ImageFilter.GaussianBlur(w_*.6)),float)/255;sh=np.roll(np.roll(sh,int(w_*.6),0),int(w_*.35),1)
    b*=(1-.55*sh)[...,None];yy,xx=np.mgrid[0:H,0:W];tw=1+.13*np.sin((xx+yy*.6)/(w_*.42));L=(.35+.85*bl**1.6)*tw
    b=b*(1-m[...,None])+np.clip(col[None,None]*L[...,None],0,255)*m[...,None]
    im=img(b).convert('RGBA');nd=Image.new('RGBA',(W*2,H*2),(0,0,0,0));q=ImageDraw.Draw(nd);x,y=[v*2 for v in end[-1]];l=250*k*2;ang=-.22
    def R(u,v):return (x+u*math.cos(ang)-v*math.sin(ang),y+u*math.sin(ang)+v*math.cos(ang))
    q.polygon([R(-24*k,0),R(-10*k,-11*k),R(40*k,-11*k),R(l,0),R(40*k,11*k),R(-10*k,11*k)],fill=(196,202,208,255));q.polygon([R(-10*k,-11*k),R(40*k,-11*k),R(l,0),R(40*k,-3*k),R(-14*k,-3*k)],fill=(245,247,250,255));q.ellipse([*[v-6*k for v in R(8*k,0)],*[v+6*k for v in R(8*k,0)]],fill=(60,20,20,255))
    nd=nd.resize((W,H),Image.LANCZOS);s_=Image.new('RGBA',(W,H),(0,0,0,0));s_.putalpha(nd.split()[3].point(lambda v:int(v*.5)).filter(ImageFilter.GaussianBlur(6*k)));im.alpha_composite(s_,(int(4*k),int(9*k)));im.alpha_composite(nd);return np.asarray(im.convert('RGB'),float)
FD,FP=(1920,1080),(1080,2340)
FS=lambda fn,d:vign(render(fn(*d),10,'#CFC6B4',.10,gain=1.28),.2)
J={}
for n,fn in(('karpaty',karpaty),('nich',nich),('maky',maky),('soniakhy',soniakhy),('leleka',leleka),('pshenytsia',pshenytsia)):
    J[n+'-d']=lambda fn=fn:FS(fn,D);J[n+'-p']=lambda fn=fn:FS(fn,P)
J.update({
'odyn-d':lambda:odyn('#171412','#C42A20',FD),'odyn-p':lambda:odyn('#171412','#C42A20',FP),
'nytka-d':lambda:nytka('#171412','#D2322A',FD),'nytka-p':lambda:nytka('#EDE5D6','#C42A20',FP),
'zirka-d':lambda:center('vosmykutna-zirka','gold','#171412',FD,20),'zirka-p':lambda:center('vosmykutna-zirka','gold','#171412',FP,22),
'ptashka-d':lambda:center('ptashka','red','#1C2A44',FD,22),'ptashka-p':lambda:center('ptashka','red','#F0E9DB',FP,30,.16),
'ruzha-p':lambda:center('ruzha',['#C42A20','#EFE6D6','#E0B23A','#3F8E4C','#2C6B38','#8E1B1B','#E5574F'],'#14110F',FP,24),
'derevo-p':lambda:center('derevo-zhyttia',['#F0C24A','#F6EDDD','#F2D27A','#F6EDDD','#E7D9C0','#F6EDDD','#FFFFFF'],'#5E1216',FP,20),
'bile-d':lambda:wall('romb-iz-rizhkamy',['#FFFDF8']*7,'#DDD3C1',FD,14,3,3,True,.6,.3,1.25),
'chervone-d':lambda:wall('romb-iz-khrestykom','onred','#8F1A18',FD,13,2,2,True,.4),
'syne-p':lambda:wall('vosmykutna-zirka','blue','#1D3C6E',FP,14,4,4,True,.4),
'lystia-p':lambda:wall('khvylia-z-lystiam','red','#171412',FP,14,0,9,True,.45),
'prez-1':lambda:band('romb-i-kvitka','red','#F3EDE1',FD,11,'l',0,True,40) ,
'prez-2':lambda:band('kalyna-z-ptashkamy',PALETTES['red'],'#F3EDE1',FD,10,'b',6,True,36),
'prez-3':lambda:band('lantsiuzhok-z-rombiv','gold','#1C1815',FD,13,'b',0,True,50,.4),
'prez-4':lambda:band('khvylia-z-lystiam',PALETTES['blue'],'#F6F3EC',FD,12,'t',0,True,40),
'ramka-1':lambda:ramka('romb-i-kvitka',PALETTES['red'],'#FBF8F1',(1240,1754),10,40,0,'ruzha'),
'ramka-2':lambda:ramka('khvylia-z-lystiam',PALETTES['blue'],'#FBFAF6',(1754,1240),10,44,0,'vosmykutna-zirka'),
'ramka-3':lambda:ramka('kryvulka','gold','#1C1815',(1240,1754),12,48,0,'romb-iz-khrestykom'),
})
def one(k): img(J[k]()).save(f'out/{k}.png');return k
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    K=sys.argv[1:] or list(J)
    with ProcessPoolExecutor(4) as p:print(len(list(p.map(one,K))))
