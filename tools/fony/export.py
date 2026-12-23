"""Готові файли для static/schemes/fony/: jpg, прев'ю webp, рамки й мотиви png."""
import inspect,re,os,json,shutil
import more,more2
from more2 import *
R='/home/user/VyshyvankaDaily/static/schemes/fony/';N='fon-z-vyshyvkoiu-'
DP='odyn nytka zirka ptashka pysanka vinok romb pivnyk kavun karpaty nich maky soniakhy leleka pshenytsia mlyn trembita tserkva khata kit lebedi leleky bile chervone syne zelene chornobile maky-uzir rozy'.split()
ONLYP='ruzha derevo hilka lystia sorochka-chernivetska sorochka-ivano sorochka-ternopilska sorochka-volynska sorochka-rivnenska sorochka-zakarpatska sorochka-poltavska'.split()
PZ=[f'prez-{i}' for i in range(1,9)]
def ex():
    e=Image.Exif();e[0x8298]='VyshyvankaDaily, vyshyvankadaily.live';e[0x013B]='VyshyvankaDaily';return e.tobytes()
def fon(a):
    i,o=a;f=f'out/{i}-{o}.png';f=f if os.path.exists(f) else f'out/{i}.png';im=Image.open(f).convert('RGB');W,H=im.size
    im.save(f'{R}{N}{i}-{W}x{H}.jpg',quality=82,optimize=True,progressive=True,exif=ex())
    w=800 if o=='d' else 400
    for q in range(74,30,-4):
        t=im.resize((w,round(H*w/W)),Image.LANCZOS);t.save(f'{R}{N}{i}-{o}-{w}.webp',quality=q,method=6)
        if os.path.getsize(f'{R}{N}{i}-{o}-{w}.webp')<90000:break
def rgba(g,s):
    h,w=g.shape[:2];L,A=tile(s);a=np.tile(A,(h,w))*np.repeat(np.repeat(g[...,3],s,0),s,1);c=np.clip(np.repeat(np.repeat(g[...,:3],s,0),s,1)*np.tile(L,(h,w))[...,None]*1.04,0,255)
    return Image.fromarray(np.dstack([c,a*255]).astype('uint8'),'RGBA')
def savep(im,n,w,q=200):
    im.quantize(q,method=Image.Quantize.FASTOCTREE,dither=Image.Dither.NONE).save(R+n+'.png',optimize=True)
    t=im.copy();t.thumbnail((w,w),Image.LANCZOS);t.save(R+n+f'-{w}.webp',quality=82,method=6);return [n,*im.size]
def pad(g,k=1):
    ys,xs=np.where(g[...,3]>0);g=g[ys.min():ys.max()+1,xs.min():xs.max()+1];h,w=g.shape[:2];o=C0(w+2*k,h+2*k);o[k:k+h,k:k+w]=g;return o
def ram(k):
    keep=more.stitch;more.stitch=lambda b,a,s,x,y,**_:a
    c=more.cloth;more.cloth=lambda w,h,*_,**__:np.zeros((h,w,3));g=(J|J2)[f'ramka-{k}']();more.stitch=keep;more.cloth=c
    p=max(4,round(44/10));h,w=g.shape[:2];land=w>h;s=20 if k not in(3,4) else (24 if k==3 else 22)
    im=rgba(g,s);A4=(3508,2480) if land else (2480,3508);o=Image.new('RGBA',A4,(0,0,0,0));o.paste(im,((A4[0]-im.width)//2,(A4[1]-im.height)//2));return savep(o,f'ramka-z-vyshyvkoiu-{k}-a4',700,120)
def col(fn,box,cols):
    a=fn(192,108);x0,y0,x1,y1=box;a=a[y0:y1,x0:x1].copy();m=np.zeros(a.shape[:2],bool)
    for c in cols:m|=np.all(np.abs(a[...,:3]-rgb(c))<1,-1)
    a[~m]=0;return a
def objs():
    O={}
    L=eval(re.search(r"L=(\['\.\.\..*?\])\n",inspect.getsource(leleka)).group(1));g=C0(len(L[0]),len(L));px(g,L,0,0,{'K':'#1C1526','k':'#1C1526','W':'#FFFFFF','r':'#C9301F'});O['leleka']=(g,34)
    g=C0(140,120);fly(g,60,60,1.6);O['leleka-letyt']=(g,14)
    X=int(192*.3)+int(192*.4)//2-15;O['kit']=(col(kit,(X-18,30,X+32,108),('#D98A3A','#A85F20','#C9301F')),20)
    for n in('vinok','pysanka','kavun'):O[n]=(ozdoba(n,None,None,None),14)
    for n in 'ruzha vosmykutna-zirka ptashka pivnyk soniashnyk mak derevo-zhyttia vazon hilka-ruzhi kolosok kalyna-z-ptashkamy ptashky-bilia-kvitky romb-iz-rizhkamy romb-iz-khrestykom vynohrad kalyna'.split():
        g=grid(n,'red');O[n]=(g,max(16,min(60,1300//max(g.shape[:2]))))
    return O
def ob(a):n,(g,s)=a;return savep(rgba(pad(g),s),f'vyshyvka-{n}',400,128)
def sor(a):
    src,n=a;im=Image.open(f'../dity/art/{src}.png').convert('RGBA');im.thumbnail((1400,1400),Image.LANCZOS);return savep(im,f'vyshyvanka-{n}',400,250)
SH={'chernivetska-oblast-0':'z-troiandamy','ivano-frankivska-oblast-0':'karpatska','ternopilska-oblast-0':'chorna','volynska-oblast-0':'volynska','rivnenska-oblast-0':'chervona','zakarpatska-oblast-0':'zakarpatska','poltavska-oblast-0':'bila'}
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    os.makedirs(R,exist_ok=True)
    with ProcessPoolExecutor(4) as p:
        if '--png' not in sys.argv:list(p.map(fon,[(i,o) for i in DP for o in 'dp']+[(i,'p') for i in ONLYP]+[(i,'d') for i in PZ]))
        r=list(p.map(ram,range(1,7)));b=list(p.map(ob,objs().items()));s=list(p.map(sor,SH.items()))
    json.dump({'ramky':r,'png':b,'sor':s},open('files.json','w'),indent=0);print(r,b,s)
    T=[Image.open(R+x[0]+f'-{w}.webp').convert('RGBA') for L,w in((r,700),(s,400),(b,400)) for x in L];W=Image.new('RGB',(8*206,-(-len(T)//8)*206),'#c9b8a0')
    for i,t in enumerate(T):t.thumbnail((200,200));W.paste(t,(i%8*206,i//8*206),t)
    W.save('z.png')
