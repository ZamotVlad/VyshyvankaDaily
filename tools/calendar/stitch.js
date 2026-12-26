const GW=320,GH=200,BH=27;let G,seed=1,T={x:0,y:0,k:1};
const R=()=>{seed=(seed+0x6D2B79F5)|0;let t=Math.imul(seed^(seed>>>15),1|seed);t=(t+Math.imul(t^(t>>>7),61|t))^t;return((t^(t>>>14))>>>0)/4294967296},rr=(a,b)=>a+(b-a)*R(),pick=a=>a[R()*a.length|0],PI=Math.PI;
const hex=c=>{if(c.length<7)c='#'+[...c.slice(1)].map(q=>q+q).join('');return[1,3,5].map(i=>parseInt(c.slice(i,i+2),16))},mix=(a,b,t)=>{a=Array.isArray(a)?a:hex(a);b=Array.isArray(b)?b:hex(b);return a.map((v,i)=>v+(b[i]-v)*t)};
const raw=(x,y,c)=>{if(typeof c=='function')c=c(x,y);if(!c||x<0||y<0||x>=GW||y>=GH)return;if(Array.isArray(c)&&typeof c[0]=='string')c=pick(c);G[y][x]=Array.isArray(c)?c:hex(c)};
const at=(x,y,k,f)=>{const o=T;T={x:T.x+x*T.k,y:T.y+y*T.k,k:T.k*k};f();T=o};
const put=(x,y,c)=>raw(Math.round(T.x+x*T.k),Math.round(T.y+y*T.k),c);
const rect=(x0,y0,x1,y1,c)=>{const a=Math.round(T.x+x0*T.k),b=Math.round(T.x+(x1+1)*T.k)-1,p=Math.round(T.y+y0*T.k),q=Math.round(T.y+(y1+1)*T.k)-1;for(let y=p;y<=Math.max(p,q);y++)for(let x=a;x<=Math.max(a,b);x++)raw(x,y,c)};
const ell=(cx,cy,a,b,c)=>{cx=T.x+cx*T.k;cy=T.y+cy*T.k;a*=T.k;b*=T.k;for(let y=Math.floor(cy-b);y<=cy+b;y++)for(let x=Math.floor(cx-a);x<=cx+a;x++)if(((x-cx)/a)**2+((y-cy)/b)**2<=1)raw(x,y,c)};
const poly=(P,c)=>{P=P.map(([x,y])=>[T.x+x*T.k,T.y+y*T.k]);const y0=Math.floor(Math.min(...P.map(p=>p[1]))),y1=Math.ceil(Math.max(...P.map(p=>p[1])));for(let y=y0;y<=y1;y++){const X=[];P.forEach((a,i)=>{const b=P[(i+1)%P.length];if((a[1]<=y)!=(b[1]<=y))X.push(a[0]+(y-a[1])/(b[1]-a[1])*(b[0]-a[0]))});X.sort((a,b)=>a-b);for(let i=0;i<X.length;i+=2)for(let x=Math.round(X[i]);x<=Math.round(X[i+1]);x++)raw(x,y,c)}};
const line=(x0,y0,x1,y1,c,w=1)=>{x0=T.x+x0*T.k;x1=T.x+x1*T.k;y0=T.y+y0*T.k;y1=T.y+y1*T.k;w=Math.max(1,Math.round(w*T.k));const n=Math.max(Math.abs(x1-x0),Math.abs(y1-y0),1)*1.5,h=Math.abs(x1-x0)>Math.abs(y1-y0);for(let i=0;i<=n;i++){const x=Math.round(x0+(x1-x0)*i/n),y=Math.round(y0+(y1-y0)*i/n);for(let k=0;k<w;k++)raw(x+(h?0:k-(w>>1)),y+(h?k-(w>>1):0),c)}};
const curve=(P,c,w)=>{let p=P[0];for(let i=1;i<=30;i++){const t=i/30,m=1-t,q=[0,1].map(k=>P.length==3?m*m*P[0][k]+2*m*t*P[1][k]+t*t*P[2][k]:m**3*P[0][k]+3*m*m*t*P[1][k]+3*m*t*t*P[2][k]+t**3*P[3][k]);line(...p,...q,c,w);p=q}};
const spr=(s,x,y,p,f=0,ol=0)=>{x=Math.round(T.x+x*T.k);y=Math.round(T.y+y*T.k);const Q=[];s.trim().split(/\s+/).forEach((r,j)=>[...r].forEach((ch,i)=>ch!='.'&&p[ch]&&Q.push([x+(f?r.length-1-i:i),y+j,p[ch]])));if(ol)for(const[a,b]of Q)for(const[u,v]of[[1,0],[-1,0],[0,-1],[0,1]])raw(a+u,b+v,ol);for(const q of Q)raw(...q)};
const sky=(st,y1=140)=>{for(let y=0;y<Math.min(GH,y1);y++)for(let x=0;x<GW;x++){const t=y/y1*(st.length-1),i=Math.min(st.length-2,t|0),q=t-i;G[y][x]=mix(mix(st[i+(R()<q?1:0)],mix(st[i],st[i+1],q),.55),R()<.5?'#000':'#fff',rr(0,.03))}};
const hill=(f,c,edge)=>{for(let x=0;x<GW;x++){const a=Math.round(f(x));for(let y=a;y<GH;y++)raw(x,y,c);if(edge)raw(x,a,edge)}};
const stars=(n,y1,c=['#FFF','#FFF1C2','#C9D8F5'])=>{for(let i=0;i<n;i++)raw(rr(0,GW)|0,rr(0,y1)|0,c)};
const star4=(x,y,r,c)=>{for(let i=-r;i<=r;i++){put(x+i,y,c);put(x,y+i,c)}put(x,y,'#FFF')};
const star8=(x,y,r,c1='#FFE79A',c2='#E9A928')=>{for(let i=0;i<8;i++){const a=i*PI/4,l=i%2?r*.55:r,u=[Math.cos(a),Math.sin(a)],w=r*.17,n=[-u[1]*w,u[0]*w];poly([[x,y],[x+u[0]*l*.3+n[0],y+u[1]*l*.3+n[1]],[x+u[0]*l,y+u[1]*l]],c1);poly([[x,y],[x+u[0]*l*.3-n[0],y+u[1]*l*.3-n[1]],[x+u[0]*l,y+u[1]*l]],c2)}};
const cloud=(x,y,k,c=['#FFF','#F6F9FB'],s='#DDE8F0')=>at(x,y,k,()=>{for(const q of[[2,s],[0,c]])for(const[a,b,r]of[[0,0,8],[11,-5,10],[24,0,9],[-9,3,5],[34,3,5]])ell(a,b+q[0],r*1.15,r*.7,q[1])});
const SN=['#FFF','#F6FAFE','#EAF2FA','#DFEAF6'];
const flower=(x,y,c,m='#FFD54A')=>{for(const[a,b]of[[-1,0],[1,0],[0,-1],[0,1]])raw(Math.round(T.x+x*T.k)+a,Math.round(T.y+y*T.k)+b,c);put(x,y,m)};
const mallow=(x,y,h,cs,k=1)=>{line(x,y,x,y-h,'#4E8A3A',1.4*k);for(let i=0;i<4;i++)ell(x+(i&1?4:-4)*k,y-h*.12*i-3,3.4*k,2.4*k,['#5FA04A','#4E8A3A','#6FB455']);for(let i=0;i<5;i++){const r=(4.2-i*.62)*k,X=x+(i%2?1.5:-1.5)*k,Y=y-h*.38-i*h*.15;ell(X,Y,r,r,cs);ell(X,Y,r*.42,r*.42,'#8E1540');put(X,Y,'#FFE79A')}};
const sunfl=(x,y,r)=>{for(let k=0;k<2;k++)for(let i=0;i<16;i++){const a=i/16*2*PI+k*.2,l=r*(k?.82:1);poly([[x+Math.cos(a-.2)*r*.45,y+Math.sin(a-.2)*r*.45],[x+Math.cos(a)*l,y+Math.sin(a)*l],[x+Math.cos(a+.2)*r*.45,y+Math.sin(a+.2)*r*.45]],k?['#FFCB2E','#FFD84A']:['#F0980F','#E88A0C'])}ell(x,y,r*.5,r*.5,(a,b)=>(a+b)%2?'#6E3A1A':'#3E1D0E');ell(x,y,r*.24,r*.24,['#8A9A2C','#6E7E22'])};
const poppy=(x,y,r)=>{ell(x,y,r*1.15,r,['#DD2A1C','#CF2218','#E8402C']);ell(x,y+r*.15,r*.45,r*.36,'#2A1018');put(x,y,'#8FA04A')};
const wheat=(x,b,h,c=['#FFDD7A','#F2B93E','#DDA02C'])=>{line(x,b,x,b-h,'#CF9A34');for(let k=0;k<7;k++){put(x+(k&1?1:-1),b-h+k,c);put(x,b-h+k,'#E8AE3A')}put(x,b-h-1,c);put(x,b-h-2,'#FFE79A')};
// рослинний розпис
const petr=(x,y,c='#C2281E',f=1)=>{ell(x,y,3,3,c);put(x,y,'#F2C14E');for(const s of[-1,1]){ell(x+s*6,y+2,2.6,1.3,'#3E7A3A');ell(x+s*10,y,1.7,1.7,f?'#2F62B0':c);put(x+s*13,y+1,'#3E7A3A')}};
/* рудий кіт */
const O=['#EE8A2E','#E37E24','#F2943A'],CP={o:O,d:'#B9561A',w:'#FFF6E8',k:'#1E1B20',n:'#E8707A',g:'#3E8A4A'};
const CAT={sit:`...o......o.... ...oo....oo.... ...oooooooo.... ..oooddddooo... ..ookoooooko... ..ookooowoko... ..owwwnnwwwo... ...owwwwwwo.... ....oooooo...oo ...oooooooo...o ..oodoooodoo..o ..oowwwwoooo..o ..ddwwwwoodd.oo ..oowwwwooooooo ..oowwwwooooo.. ..ooowwooooo... ..owwoowwooo...`,
 back:`...o.....o.... ...oo...oo.... ...ooooooo.... ...oodddoo.... ...ooooooo.... ....ooooo..... ...oodddoo.... ..ooooooooo... ..oodddddoo..o ..ooooooooo..o .oooddddoooo.o .ooooooooooo.d .ooodddddooooo .oooooooooooo. ..ooooooooo...`,
 nap:`...............o...o ....oooooooo...oo.oo ..ooodoodoodoo.ooooo .ooodoodoodoookkokkoo .oodoodoodoodoooonooo ooooooooooooooowwwwo. ooowwwwwwwooooowwoo.. dddooooooooooooooo...`,
 up:`...o......o.. ...oo....oo.. ...oooooooo.. ..oookooookoo ..oookooookoo ..owwwnnwwwo. ...owwwwwwo.. .oo.ooooooo.. .oo.oddddoo.. .ooooooooooo. ..oooddddooo. ....oooooooo. ....oddddooo. ...ooooooooo. ...oooooooooo ...oowwoooooo ..owwoowwoooo`};
const CO='#7A3610';const cat=(k,x,y,f)=>spr(CAT[k],x,y,CP,f,CO);
const SP={w:['#FFF','#F3EFE6'],k:'#1E1B20',r:'#E0452C',g:'#CFCAC0'};
const bird=(x,y,f)=>spr('...kkk.. ..kkkkk. .ggrrrkk ggrrrrr. ggrrrrr. kgwrrr.. kk.ww... k..k.k..',x-1,y-2,{k:'#17141A',g:'#8C9AAE',r:'#EE4A2E',w:'#FFF'},f,'#9DB4D8');
const tit=(x,y,f)=>spr('..kkk. .kwwkk .gkkk. ggyyy. ggyyy. g.k...',x,y,{k:'#1E1B20',g:'#3F6296',y:'#FFD23A',w:'#FFF'},f,'#F4F8FC');
const sparrow=(x,y,f)=>spr('...bbb. ..bbkbk bbbwww. .bdwww. ..www.. ..k.k..',x,y,{b:'#8A4F28',d:'#5E3418',k:'#1E1B20',w:'#E8CFA6'},f,'#4A2A14');
const swal=(x,y,f)=>spr('k.......k .kk...kk. ..kkwkk.. ...kkkr.. ...k.k...',x,y,{k:'#22305A',w:'#22305A',r:'#C2432C'},f);
const hedge=(x,y,f)=>{spr('....s.s.s... ..sssssssss. .sssssssssss ssssssssssbb sssssssssbkb sssssssssbbk .ss.bbbbbb.. ..b..b..b...',x,y,{s:['#5B4028','#7A5A38','#4A3320'],b:'#D9B48A',k:'#1E1B20'},f,'#2E1E12')};
const hen=(x,y,f)=>spr('..........r. .........ww. k........wky kk.....www.. kwwwwwwwww.. .wwwwwwwww.. ..wwwwwww... ...wwwww.... ....y.y..... ...yy.yy....',x,y,{w:['#FFF','#F0E6D6'],k:'#3A3038',r:'#E0301E',y:'#F2A81E'},f);
const chick=(x,y,f)=>spr('..yy. .yyko yyyy. .yyy. .o.o.',x,y,{y:['#FFD84A','#FFE36A'],k:'#1E1B20',o:'#E8801E'},f);
// хата: локальні координати 0..150 x 0..104
function hut(o={}){const W=o.wall||['#FBF6EA','#F4EDDD','#FFFBF2'],Rf=o.roof||['#DDAE50','#CF9E40','#E8BD66','#C08C34'],ln=o.ln||'#9A6C28',big=T.k>.6;
  rect(92,-2,102,24,W);rect(94,-2,95,24,'#DDD0B8');rect(90,-4,104,-2,'#B5452C');
  rect(18,56,132,96,W);rect(14,96,136,103,['#2F62A8','#28569A']);rect(14,95,136,95,'#4A7FC4');
  poly([[34,12],[116,12],[146,60],[4,60]],Rf);
  if(big)for(let r=0;r<4;r++){const t=(r+1)/5,y=12+48*t,a=34-30*t,b=116+30*t;for(let x=a;x<b;x+=.7)put(x,y+Math.abs(((x+r*3)%6)-3)*.7,ln)}
  rect(33,10,117,12,ln);for(let x=4;x<=146;x+=.6)put(x,60.6,'#7A5220');
  if(o.snow){poly([[33,9],[117,9],[134,38],[124,43],[112,37],[98,45],[84,38],[70,44],[56,36],[40,45],[28,38],[16,41]],SN);rect(89,-7,105,-5,SN);if(big)for(let x=6;x<146;x+=5)line(x,61,x,61+rr(1,6),'#D7E8F7')}
  // двері
  rect(66,64,86,96,'#5E3A1E');rect(68,66,84,96,['#96602E','#8A5528']);if(big){for(const y of[69,83]){rect(70,y,82,y+10,'#6B3F1C');rect(71,y+1,81,y+9,['#A56C38','#96602E']);}star4(76,74,2,'#F2C14E');star4(76,88,2,'#F2C14E')}else rect(72,70,80,90,'#6B3F1C');put(82,81,'#F2C14E');
  for(const x of[27,99]){rect(x-1,65,x+23,86,'#2F62A8');rect(x+1,67,x+21,84,o.win||['#5C86A8','#6A94B4']);if(o.glow&&big)ell(x+11,76,6,5,'#FFF0B0');rect(x+11,67,x+11,84,'#FFF');rect(x+1,73,x+21,73,'#FFF');rect(x-2,87,x+24,88,'#FFF');
    if(big){for(const s of[-7,24]){rect(x+s,65,x+s+5,86,'#3F7CC4');put(x+s+2,70,'#F2C14E');put(x+s+3,70,'#E8503A');ell(x+s+2.5,76,1.4,1.4,'#E8503A');put(x+s+2,81,'#F2C14E');put(x+s+3,81,'#E8503A')}}}
  if(big){for(let x=20;x<131;x+=6){put(x,63,'#C2342A');put(x+3,63,'#2F62A8');put(x+1.5,64,'#3E7A3A');}petr(76,57+4.5-1,'#C2281E')}}
const smoke=(x,y,c,n=30)=>{for(let i=0;i<n;i++){x+=Math.sin(i/3.4)*1.1+.3;y-=1.25;ell(x,y,1.3+i*.13,1+i*.08,()=>R()<.8?c:null)}};
// тин
function tyn(x0,x1,f,o={}){for(let x=x0;x<=x1;x++){for(let y=0;y<13;y++)raw(x,Math.round(f(x))+y,((y+(Math.floor(x/5)%2)*2)%4)==3?'#6B4722':['#B07C40','#97652F','#C28E4E']);if(o.snow){raw(x,Math.round(f(x))-1,SN);raw(x,Math.round(f(x))-2,SN)}}for(let x=x0+2;x<=x1;x+=13){for(let y=-6;y<16;y++)for(let k=0;k<2;k++)raw(x+k,Math.round(f(x))+y,k?'#5E3C1C':'#7A5028')}}
function bare(x,y,k,bark='#5B3A22',o={}){const S=seed;seed=o.s||77;at(x,y,k,()=>{poly([[-5,2],[-3,-30],[3,-30],[6,2]],bark);const br=(x,y,a,l,w)=>{if(l<4){o.tips&&o.tips.push([T.x+x*T.k,T.y+y*T.k]);return}const X=x+Math.cos(a)*l,Y=y+Math.sin(a)*l;line(x,y,X,Y,bark,w);if(o.snow)line(x,y-1.2,X,Y-1.2,o.snow,1);br(X,Y,a-rr(.28,.55),l*.74,w*.7);br(X,Y,a+rr(.28,.55),l*.74,w*.7)};const l=o.c?11:17;br(0,-28,-2.0,l,4);br(1,-28,-1.15,l,4);br(0,-29,-1.57,l,3.4)});seed=S}
const crown=(x,y,k,cs)=>at(x,y,k,()=>{for(const[a,b,r]of[[0,-54,20],[-21,-46,15],[21,-46,15],[-13,-66,15],[13,-66,15],[0,-76,14],[-28,-38,9],[28,-38,9],[0,-40,13]])ell(a,b,r,r*.88,(X,Y)=>{const l=((X-T.x)/T.k-a)/r+((Y-T.y)/T.k-b)/r;return pick(l<-.55?cs.slice(0,2):l>.55?cs.slice(-2):cs.slice(1,-1))})});
const pot=(x,y,c,c2='#FFF1D2')=>{rect(x-3,y,x+3,y+1,c);rect(x-2,y+2,x+2,y+3,c);ell(x,y+8,5.5,5,c);rect(x-3,y+12,x+3,y+13,c);for(let i=-5;i<=5;i++)put(x+i,y+7+(i&1),c2);put(x-3,y+6,'#FFF')};
const pyst=(x,y,a,b,c,d,e,t)=>{ell(x,y,a,b,c);for(let i=-a;i<=a;i++){const w=v=>(i/a)**2+(v/b)**2<.93;const P=(v,q)=>w(v)&&put(x+i,y+v,q);if(t==0){P(-b*.3+Math.abs((i+20)%4-2),d);P(b*.35-Math.abs((i+20)%4-2),d);P(-b*.55,e);P(b*.6,e)}if(t==1){P(-b*.35,d);P(b*.35,d);if((i+20)%4<2)P(0,e);P(1,(i+20)%4<2?d:e);P(-b*.6,e);P(b*.6,e)}if(t==2){P(i*.8,d);P(-i*.8,d);if(!i){P(-b*.6,e);P(b*.6,e)}}if(t==3){P(Math.round(2*Math.sin(i*1.05)),d);P(-b*.5,e);P(b*.5,e)}}};
/* рушник: біле полотно з червоним узором на кінцях */
function rush(x,y,w,h,v=0){rect(x,y,x+w,y+h,['#FFF','#FBF7EE']);const X=q=>x+q;for(const s of[h-3,h-17])rect(x,y+s,x+w,y+s,'#C2211E');for(let i=0;i<=w;i++){const t=i%8;put(X(i),y+h-1+(i&1),'#C2211E');if(v)continue;const d=Math.abs(t-4);for(let r=0;r<9;r++){const q=Math.abs(r-4);if(q+d==4||q+d<=1)put(X(i),y+h-14+r,q+d<=1?'#231A1A':'#C2211E')}}}
/* ---- смуга ---- */
const r='#B3201E',k='#231A1A';
const B={1:['......r......','..r...r...r..','...r..r..r...','.r..r.r.r..r.','..r..rrr..r..','...r.rkr.r...','rrrrrkkkrrrrr','...r.rkr.r...','..r..rrr..r..','.r..r.r.r..r.','...r..r..r...','..r...r...r..','......r......'],
2:['......y......','.....yoy.....','.....yoy.....','......k......','....rrrrr....','....rwwwr....','..k.rwkwr.k..','.kkkrwwwrkkk.','..k.rwkwr.k..','....rwwwr....','....rrrrr....','..rrrrrrrrr..','.............'],
3:['.........kk..','........krrk.','.k......krrkk','.kk....krrk..','.krkkkkrrrk..','..krrrrrrrk..','..krrkkrrk...','...krrrrk....','....kkkk.....','.....k.k.....','....kk.kk....','.............','.............'],
4:['.....rrr.....','...rrrrrrr...','..rryryryrr..','..rrrrrrrrr..','.rkkkkkkkkkr.','.rwkwkwkwkwr.','.rkkkkkkkkkr.','.rrrrrrrrrrr.','.rryryryryrr.','..rrrrrrrrr..','..kkkkkkkkk..','...rrrrrrr...','.....rrr.....'],
5:['....kkkkk....','..rr..k..rr..','.r.kr.k.rk.r.','r.krk.k.krk.r','r..kr.k.rk..r','rr.kr.k.rk.rr','kk.r.rkr.r.kk','...r.rkr.r...','...r.....r...','...r.....r...','...r.....r...','...kkkkkkk...','.............'],
6:['..rr.....rr..','.rrrr...rrrr.','.rryrr.rryrr.','..rrrrkrrrr..','....rkkkr....','..g..kyk..g..','.gg.rkkkr.gg.','..rrrrkrrrr..','.rryrr.rryrr.','.rrrr...rrrr.','..rr.....rr..','.............','.............'],
7:['......y......','.....yyy.....','...y.yyy.y...','..yy..y..yy..','..yyy.y.yyy..','...yy.y.yy...','.y...yyy...y.','.yy...y...yy.','.yyy..y..yyy.','..yy..y..yy..','....y.y.y....','.....rrr.....','......y......'],
8:['....y.y.y....','..y.yyyyy.y..','...yyyyyyy...','.yyyykkkyyyy.','..yykrrrkyy..','yyykrrkrrkyyy','.yykrkkkrkyy.','yyykrrkrrkyyy','..yykrrrkyy..','.yyyykkkyyyy.','...yyyyyyy...','..y.yyyyy.y..','....y.y.y....'],
9:['.......kk....','......k.ggg..','......kgggg..','..rrr.k.gg...','.rrrrrkrrrr..','rrwrrrrrrrrr.','rwrrrrrrrrrr.','rrrrrrrrrrrr.','rrrrrrrrrrrr.','.rrrrrrrrrr..','.rrrrrrrrrr..','..rrr..rrr...','.............'],
10:['......o......','.....ooo.....','.oo..ooo..oo.','.ooo.oro.ooo.','..oooorooooo.','...oororoo...','ooooorrrooooo','.ooorrrrrooo.','..ooooroooo..','...oo.r.oo...','......r......','......r......','.............'],
11:['......k......','.....krk.....','....krrrk....','...krrrrrk...','..krrkkkrrk..','.krrk.r.krrk.','krrrk.r.krrrk','.krrk.r.krrk.','..krrkkkrrk..','...krrrrrk...','....krrrk....','.....krk.....','......k......'],
12:['......y......','.....yyy.....','...y..y..y...','..yy.yyy.yy..','.yyyyyyyyyyy.','...yyyyyyy...','....yyyyy....','.....rrr.....','....yyyyy....','...yyyyyyy...','..yy.yyy.yy..','.yy..yyy..yy.','.............']};
const BC={r,k,w:'#FFFFFF',y:'#D99A1C',o:'#D9661A',g:'#3E7A3A'};
function bandRows(m){const s=B[m],g=Array.from({length:BH},()=>Array(GW).fill(null));for(let x=0;x<GW;x++){for(const y of[1,25])g[y][x]=r;for(const y of[3,23])if(x%4<2)g[y][x]=k;for(const y of[4,22])if(x%4==0||x%4==1)g[y][x]=null}
  for(let n=0;n<16;n++){const fl=(m==3||m==9)&&n%2;for(let j=0;j<13;j++)for(let i=0;i<13;i++){const c=s[j][fl?12-i:i];if(BC[c])g[7+j][n*20+4+i]=BC[c]}for(const[a,b]of[[0,-2],[-1,-1],[1,-1],[-2,0],[2,0],[-1,1],[1,1],[0,2],[0,0]])g[13+b][(n*20+a+GW)%GW]=a||b?k:r}return g}
/* ---- вишивання ---- */
const C=2480/GW;let g;const rgb=a=>`rgb(${a.map(v=>Math.max(0,Math.min(255,v|0)))})`,lit=(c,t)=>t>0?mix(c,[255,250,238],t):mix(c,[16,10,20],-t);
function X(x,y,c,full){const a=C*.12,z=C-a;c=lit(c,rr(-.03,.03));if(full){g.fillStyle=rgb(lit(c,-.17));g.fillRect(x,y,C+.6,C+.6)}
  for(const[q,s]of[[[a,z,z,a],-.06],[[a,a,z,z],.05]]){g.lineCap='round';g.beginPath();g.moveTo(x+q[0],y+q[1]);g.lineTo(x+q[2],y+q[3]);g.strokeStyle=rgb(lit(c,s-.17));g.lineWidth=C*.5;g.stroke();g.strokeStyle=rgb(lit(c,s));g.lineWidth=C*.38;g.stroke();g.strokeStyle=rgb(lit(c,s+.25));g.globalAlpha=.4;g.lineWidth=C*.1;g.stroke();g.globalAlpha=1}}
function draw(m,s){seed=m*101+3;G=Array.from({length:GH},()=>Array(GW).fill([200,200,200]));T={x:0,y:0,k:1};SC[m]();const bh=m?BH:0,cv=document.createElement('canvas');cv.width=2480;cv.height=Math.ceil((GH+bh)*C);g=cv.getContext('2d');g.fillStyle='#FBF8F1';g.fillRect(0,0,2480,cv.height);
  G.forEach((row,y)=>row.forEach((c,x)=>X(x*C,y*C,c,1)));
  if(m){for(let y=GH;y<GH+BH;y++)for(let x=0;x<GW;x++){g.fillStyle='rgba(150,130,100,.16)';g.fillRect(x*C-.7,y*C-.7,1.8,1.8)}bandRows(m).forEach((row,y)=>row.forEach((c,x)=>c&&X(x*C,(GH+y)*C,hex(c),0)))}
  const o=document.createElement('canvas');o.width=2480*s;o.height=cv.height*s;const q=o.getContext('2d');q.imageSmoothingQuality='high';q.drawImage(cv,0,0,o.width,o.height);return o.toDataURL('image/jpeg',.88)}

// кленовий листок і грона калини
const LF=['....a.... .a..a..a. .aa.a.aa. aaaaaaaaa .aaaaaaa. ..aaaaa.. .aa.s.aa. ....s.... ....s....','...a... .a.a.a. aaaaaaa .aaaaa. .a.s.a. ...s... ...s...','..a.. a.a.a aaaaa .aaa. ..s.. ..s..'];
const leafS=(x,y,k,c)=>spr(LF[k],x-4+k,y-4+k,{a:c,s:'#6B2E14'});
const grono=(x,y,n,w=4)=>{const P=[];for(let j=0,i=0;i<n;j++)for(let q=0;q<w-(j&1)&&i<n;q++,i++)P.push([x+(q-(w-(j&1)-1)/2)*4,y+j*3.4]);for(const[a,b]of P)ell(a,b,2.2,2.2,'#7E0E12');for(const[a,b]of P){ell(a,b,1.5,1.5,['#E0301E','#D2241A']);put(a-.6,b-.6,'#FF9A86')}};
const lilac=(x,y,cs)=>{const W=[3.4,4.8,4.9,4.1,2.9,1.5],t=rr(-.9,.9),d=mix(cs[1],'#3A1E5A',.32);W.forEach((w,j)=>ell(x+t*j+.8,y-j*2.1+1,w+.5,2.2,d));W.forEach((w,j)=>{for(const s of[-1,1])ell(x+t*j+s*w*.5,y-j*2.1+rr(-.6,.6),w*.62,1.9,cs)});for(let i=0;i<9;i++){const j=i%5;put(x+t*j+rr(-.7,.7)*W[j],y-j*2.1,'#F8EEFC')}};
const bush=(x,y,k,cs)=>at(x,y,k,()=>{for(const a of[-9,-3,4,10])line(a*.4,0,a*1.6,-34,'#6B4A2E',1.6);for(const[a,b,q]of[[-17,-26,12],[16,-28,12],[0,-34,15],[-11,-46,11],[11,-48,11],[0,-14,13]])ell(a,b,q,q*.9,['#5FA04A','#4E8E3E','#6FB455','#3F7D35']);for(const[a,b]of[[-20,-28],[-8,-20],[7,-22],[21,-30],[-14,-44],[0,-38],[14,-46],[-3,-54],[9,-58]])lilac(a,b,cs)});

const bee=(x,y)=>spr('..ww.ww.. .wwwwwww. ..wwwww.. .yykkyyk. yyykkyykk yyykkyykk .yykkyyk.',x-4,y-4,{w:['#FFF','#E4EEFB'],y:'#FFCB2E',k:'#1E120A'},0,'#FFF3C4');
