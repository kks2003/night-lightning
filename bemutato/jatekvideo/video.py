"""A NIGHT LIGHTNING játékbemutató videója: jelenetek, feliratok, átmenetek egy idővonalon (JEL).
video.py lap 100,700 ki.png 4 | video.py mp4 első utolsó ki.mp4 | video.py hossz | video.py srt ki.srt
A játék ablaka végig ugyanott van, a szöveg mellette. A betűk, a villámok és az átmenetek a beharangozó programjából jönnek (../program)."""
import sys, os
ITT2=os.path.dirname(os.path.abspath(__file__))+'/'; sys.path.insert(0,ITT2+'../program')
import film as F
from rajz import *
from functools import lru_cache
from multiprocessing import Pool
GX,GY,PX,PW=14,15,284,188
@lru_cache(None)
def K(n):
    if not os.path.exists(ITT2+"klip/%s.xz"%n): print("HIÁNYZIK",n); return np.zeros((1,240,256),np.uint8)
    return np.frombuffer(lzma.decompress(open(ITT2+'klip/%s.xz'%n,'rb').read()),np.uint8).reshape(-1,240,256)
def tord(s,sz=PW-6,n=1):
    """szöveg -> sorok, amelyek beleférnek; a | kézi sortörés"""
    ki=[]
    for r in s.split('|'):
        a=''
        for w in r.split():
            b=(a+' '+w).strip()
            if a and szo(b,n=n).shape[1]>sz: ki.append(a); a=w
            else: a=b
        ki.append(a)
    return ki
def lep(i,a,z,be=22,ki=18): return min(1,max(0,(i-a)/be)),min(1,max(0,(z-i)/ki))
def felirat(v,s,i,a,z,cx,y,szin='feher',n=1,koz=None,sz=PW-6):
    """raszteresen beúszó és eltűnő felirat"""
    p=min(lep(i,a,z))
    if p<=0: return
    for r in tord(s,sz,n):
        k=szo(r,szin,n)
        if p<1:
            g=np.tile(BAYER,(k.shape[0]//4+1,k.shape[1]//4+1))[:k.shape[0],:k.shape[1]]; k=np.where(g<p,k,255)
            kk=np.where(k==255,255,k); rak(v,kk.astype(np.uint8),cx-k.shape[1]//2,y,0)
        else: rak(v,k,cx-k.shape[1]//2,y,n)
        y+=koz or 18*n
@lru_cache(None)
def oldal(n):
    """a szöveg háttere: a pálya képe sötétkéken, középen eltűnik"""
    k=np.vstack([F.sav(n)]*3); return k[:,:PW] if k.shape[1]>=PW else np.hstack([k,k])[:,:PW]
SZEL=np.abs(np.linspace(-1,1,PW))[None]
def ablak(i,g,hatter=1,cim=None,szin='feher',cimy=52,cimt=(18,99999)):
    """g: a játék képe (240 x 256)"""
    v=np.zeros((H,W),np.uint8); o=oldal(hatter); y=(-(i//5))%(o.shape[0]//3); s=o[y:y+H]
    b=B[:,PX:PX+PW]; v[:,PX:PX+PW]=np.where(b<(SZEL-.35)*1.2,s,0)
    F.keret(v,GX,GY,256,240); v[GY:GY+240,GX:GX+256]=g
    if cim: felirat(v,cim,i,cimt[0],cimt[1],PX+PW//2,cimy,szin,2,32)
    return v
def puha(a,c,p): return np.where(B[:240,:256]<p,c,a)
# ---- jelenetek: f(i), i = a jelenet kezdete óta eltelt képkocka (lehet kissé negatív vagy a hosszon túli is, az átmenet alatt)
def kl(n,i,e=0): a=K(n); return a[min(len(a)-1,max(0,i+e))]
def hold(i):
    v=csillag(i); t=i%131; m=8+(i//3%2) if (190<=i<200 or 206<=i<211 or 455<=i<463 or 468<=i<472) else 6+(i//24%2); k=F.kepek()[m]
    if m>7: v[:]=1
    kk=np.where(k==8,0,k); o=(W-256)//2; sz=np.minimum(np.arange(256),255-np.arange(256))/28.; mk=(k!=8)&(np.broadcast_to(sz,(240,256))>np.tile(BAYER,(60,64)))
    e=v[0:240,o:o+256]; e[mk]=kk[mk]
    if i<30: v=np.where(B<i/30,v,0).astype(np.uint8)
    return v
@lru_cache(None)
def cimlap():
    v=np.full((H,W),255,np.uint8); T=F.TITLE; x=(W-256)//2; h=min(T.shape[0],196); e=v[4:4+h,x:x+256]; e[:]=np.where(T[:h]==8,255,T[:h]); return v
def adat(i): return csillag(i)
UTOLSO='OUT NOW. FREE DOWNLOAD.'; WEB='WWW.TVC.HU'
def web(v,p=1):
    q=szo(WEB,'arany',2)
    if p<1: q=np.where(np.tile(BAYER,(q.shape[0]//4+1,q.shape[1]//4+1))[:q.shape[0],:q.shape[1]]<p,q,255).astype(np.uint8)
    rak(v,q,W//2-q.shape[1]//2,231,1 if p>=1 else 0)
def allo(i,ir=True):
    v=csillag(i); c=cimlap(); v[c!=255]=c[c!=255]
    if ir: felirat(v,UTOLSO,i,60,99999,W//2,206,'feher',sz=400)
    return v
@lru_cache(None)
def por():
    k=allo(PO-1); g=csillag(PO-1); m=(k!=g)&(k!=0); y,x=np.where(m); r=np.random.default_rng(9); n=len(x)
    cs=np.random.default_rng(2).random((H//6+2,W//6+2))[y//6,x//6]
    return k,m,y,x,k[y,x],(x-100)*.42+cs*34+r.random(n)*12,r.normal(1.1,.55,n),r.normal(-.35,.4,n),r.uniform(35,85,n)
PO=520; POH=400
def vege(i):
    if i<PO: v=allo(max(0,i)); p=(i-110)/22
    else:
        j=i-PO; k,m,y,x,c,t0,vx,vy,el=por(); v=csillag(i); t=j-t0; al=t<=0; v[m&(k==0)]=0; v[y[al],x[al]]=c[al]
        f=(t>0)&(t<el); u=t[f]; q=np.sin(y[f]*.11+u*.09)*u*.12
        X=(x[f]+vx[f]*u+.012*u*u).astype(int); Y=(y[f]+vy[f]*u+.004*u*u+q).astype(int); cc=c[f].copy(); a=u/el[f]
        for h in(.25,.5,.72): z=a>h; cc[z]=F.SOT[cc[z]]
        ok=(X>=0)&(X<W)&(Y>=0)&(Y<H)&(cc>0); v[Y[ok],X[ok]]=cc[ok]
        if j<7: villamraj(v,villamut(np.random.default_rng(77),150,-5,118,110,22),((9,1),(6,14),(3,15)))
        if j in(0,1,4): v[:]=15 if j<2 else np.where(v==0,1,v)
        if j>POH-50: v=np.where(B<max(0,(POH-6-j)/44),v,0).astype(np.uint8)
        p=1 if j<POH-50 else (POH-6-j)/44
    if p>0: web(v,min(1,p))
    return v
def J(n,h=1,cim=None,szin='feher',e=35,**k): return lambda i: ablak(i,kl(n,i,e),h,cim,szin,**k)
from tartalom import JEL,FEL,CIMT
def fv(nev,m):
    if isinstance(m,str): return {'hold':hold,'adat':adat,'vege':vege}[m]
    k,h,c,sz=m; return J(k,h,c.replace(' ','|') if c else None,sz,cimt=CIMT.get(nev,(18,99999)))
JEL=[(n,o,fv(n,m),a,b) for n,o,m,a,b in JEL]
T=[]; _t=0
for x in JEL: T.append(_t); _t+=x[1]
VEG=_t
def jelenet(j,i):
    """a j. jelenet i. képkockája, felirattal"""
    nev,hossz,f,_,_=JEL[j]; v=f(i)
    for a,z,s,_,o in FEL.get(nev,[]):
        if not s: continue
        if nev in('hold',): felirat(v,s,i,a,z,W//2,o.get('y',242),o.get('szin','feher'),sz=440)
        elif nev=='adat': felirat(v,s,i,a,z,W//2,o['y'],o.get('szin','feher'),2,sz=478)
        elif nev!='vege': felirat(v,s,i,a,z,PX+PW//2,o.get('y',150),o.get('szin','kek'),o.get('n',1))
    return v
def kocka(i):
    j=[n for n,t in enumerate(T) if t<=i][-1]
    for q in (j,j+1):
        if 0<q<len(JEL):
            nev,h=JEL[q][3:5]; d=i-T[q]
            if h and -(h//2)<=d<h-h//2 and i>=T[q-1]:
                p=(d+h/2)/h; a=jelenet(q-1,i-T[q-1]); c=jelenet(q,d)
                if nev=='puha':
                    v=c.copy() if p>=.5 else a.copy(); v[GY:GY+240,GX:GX+256]=puha(a[GY:GY+240,GX:GX+256],c[GY:GY+240,GX:GX+256],p); return v
                if nev=='raszter': return np.where(B<p,c,a).astype(np.uint8)
                return F.valt(nev,a,c,p,i,T[q])
    return jelenet(j,i-T[j]).astype(np.uint8)
def ido(f): ms=f*20; return '%02d:%02d:%02d,%03d'%(ms//3600000,ms//60000%60,ms//1000%60,ms%1000)
def srt():
    ki=[]
    for t,(nev,hossz,*_) in zip(T,JEL):
        for a,z,_,hu,_o in FEL.get(nev,[]):
            if hu: ki.append((t+a,t+min(z,hossz)-6,hu))
    ki.sort(); return ''.join('%d\n%s --> %s\n%s\n\n'%(n+1,ido(a),ido(min(z,ki[n+1][0]-4) if n+1<len(ki) else z),s) for n,(a,z,s) in enumerate(ki))
if __name__=='__main__':
    if sys.argv[1]=='lap':
        l=[int(x) for x in sys.argv[2].split(',')]
        with Pool(4) as p: a=p.map(kocka,l)
        n=int(sys.argv[4]); k=np.zeros((-(-len(a)//n)*(H+4),n*(W+4)),np.uint8)
        for j,x in enumerate(a): k[j//n*(H+4):j//n*(H+4)+H,j%n*(W+4):j%n*(W+4)+W]=x
        Image.fromarray(PAL[k]).save(sys.argv[3])
    elif sys.argv[1]=='hossz': print(VEG)
    elif sys.argv[1]=='srt': open(sys.argv[2],'w',encoding='utf-8').write(srt())
    elif sys.argv[1]=='idok':
        for t,x in zip(T,JEL): print('%d:%02d'%(t//3000,t//50%60),x[0])
    else:
        a,z=int(sys.argv[2]),min(VEG,int(sys.argv[3]))
        # két fájl egyszerre: a nagyobb a YouTube-ra (y...), a kisebb a repóba; a képpontos rajzhoz élsimító szűrő nélkül
        k=lambda crf,f:['-map',x[crf],'-c:v','libx264','-threads','2','-preset','medium','-crf',crf,'-x264-params','no-deblock=1','-pix_fmt','yuv420p',f]; x={'12':'[p]','20':'[q]'}; d,f=os.path.split(sys.argv[4])
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','480x270','-r','50','-i','-','-filter_complex','scale=1920:1080:flags=neighbor,format=yuv420p,split[p][q]']+k('12',os.path.join(d,'y'+f))+k('20',sys.argv[4]),stdin=subprocess.PIPE)
        for i in range(a,z): p.stdin.write(PAL[kocka(i)].tobytes())
        p.stdin.close(); p.wait()
