"""A bemutató videó: jelenetek, átmenetek, idővonal (Q). Használat: film.py lap 100,700 ki.png 4 | film.py mp4 első utolsó ki.mp4 | film.py hossz"""
from rajz import *
from functools import lru_cache
import vegso, sys
from multiprocessing import Pool
UT=64; T0=680; WR=T0+32*UT; BM=WR+272; SP=BM+11*UT; FK=SP+72; LG=FK+350; PO=640; VEG=LG+PO+270
def b(n): return T0+n*UT
@lru_cache(None)
def kepek(): return vegso.kepek()
TITLE=np.array(Image.open(R+'proba/title.png'))
@lru_cache(None)
def sav(n):
    k=ind(np.array(Image.open(R+'konyv/kepek/sav%d.png'%n).convert('RGB'))[:,:,:3]); f=(PAL[k].astype(int).sum(-1))/765.
    h,w=k.shape; g=np.tile(BAYER,(h//4+1,w//4+1))[:h,:w]; return np.where(f*.42>g*.9+.06,1,0).astype(np.uint8)
def keret(v,x,y,w,h,c=(3,11,3)):
    for j,s in enumerate(c): v[y-3+j,x-3+j:x+w+3-j]=s; v[y+h+2-j,x-3+j:x+w+3-j]=s; v[y-3+j:y+h+3-j,x-3+j]=s; v[y-3+j:y+h+3-j,x+w+2-j]=s
def gepel(s,i,seb=1.2): return s[:max(0,int(i*seb))]
def sorok(v,l,cx,y,i,szin='feher',koz=17,kesl=0):
    for s in l:
        t=gepel(s,i-kesl); full=szo(s,szin).shape[1]
        if t.strip(): rak(v,szo(t,szin),cx-full//2,y)
        y+=koz; kesl+=len(s)/1.2
def jatek(n,bal,i,klipek,fej,nev,alj,szin='feher',figy=False):
    """klipek: [(kezdő i, tömb)]"""
    v=np.zeros((H,W),np.uint8); gx=12 if bal else W-12-264; px=284 if bal else 4
    k=sav(n); y=(-i*1)%k.shape[0]; s=np.vstack([k,k])[y:y+H]
    if s.shape[0]<H: s=np.vstack([k,k,k])[y:y+H]
    v[:,px:px+192]=s
    if figy:
        for q in (0,H-20):
            xx=(np.arange(192)[None]+np.arange(20)[:,None]+(i//2 if q else -i//2))//10%2; v[q:q+20,px:px+192]=np.where(xx,14,0)
    a=[c for t,c in klipek if t<=i][-1]; t=[t for t,c in klipek if t<=i][-1]
    f=a[min(i-t,len(a)-1)]; keret(v,gx,15,264,240,(4,12,4) if figy else (3,11,3)); v[15:255,gx:gx+264]=f
    cx=px+96; y=66 if len(nev)<3 else 48
    if fej: rak(v,szo(fej,'lila'),cx-szo(fej).shape[1]//2,y)
    y+=22
    for j,s in enumerate(nev):
        q=szo(s,szin,2); d=i-6-j*5
        if figy and i%24>=16: continue
        if d>0: rak(v,q,int(cx-q.shape[1]//2+(1 if bal else -1)*max(0,(8-d))**2*3),y,2)
        y+=34
    sorok(v,alj,cx,y+12,i-22,'kek'); return v
def hold(i,m,szov,kesl):
    v=csillag(i); k=kepek()[m]; kk=np.where(k==8,0,k); 
    if m in(8,9): v[:]=1
    o=(W-256)//2; sz=np.minimum(np.arange(256),255-np.arange(256))/28.; mk=(k!=8)&(np.broadcast_to(sz,(240,256))>np.tile(BAYER,(60,64)))
    if m in(8,9): mk|=False
    e=v[0:240,o:o+256]; e[mk]=kk[mk]
    sorok(v,szov,W//2,242,i-kesl,'feher'); return v
def cimkep(i):
    v=csillag(i); y=15; x=(W-256)//2; m=TITLE!=8; h=min(120,int((i-0)**1.5*.9)+2); q=np.zeros_like(m); q[120-h:120+h]=True; z=m&q
    if h<120 or i<34:
        r=np.random.default_rng(i); a=max(0,34-i)*.9; t=np.zeros_like(TITLE); zz=np.zeros_like(m)
        for s in range(240):
            d=int(np.sin(s*.35+i*1.3)*a*r.random()); t[s]=np.roll(TITLE[s],d); zz[s]=np.roll(z[s],d)
        T_,z=t,zz
    else: T_=TITLE
    e=v[y:y+240,x:x+256]; e[z]=T_[z]
    if h<120: v[[y+120-h,y+119+h]]=15
    return v
def adat(i):
    v=csillag(i); l=[('VIDEOTON TV-COMPUTER, 1986','arany'),('Z80 CPU AT 3.125 MHZ','feher'),('TVC256K++ CARD','kek'),('16 COLOURS. 50 FRAMES PER SECOND.','kek')]
    for j,(s,c) in enumerate(l):
        t=gepel(s,i-24-j*52); q=szo(s,c)
        if t.strip(): rak(v,szo(t,c),W//2-q.shape[1]//2,78+j*30)
    return v
SOT=np.array([0,0,4,1,1,1,4,3,8,1,2,3,4,5,6,11],np.uint8); SOT[8]=0
@lru_cache(None)
def por():
    """a megállt kép minden képpontja egy porszem: mikor indul, merre száll, meddig él"""
    k=alap(PO-1,False); g=csillag(PO-1); m=(k!=g)&(k!=0); y,x=np.where(m); r=np.random.default_rng(9); n=len(x)
    cs=np.random.default_rng(2).random((H//6+2,W//6+2))[y//6,x//6]
    return k,m,y,x,k[y,x],(x-60)*.34+cs*34+r.random(n)*12,r.normal(1.1,.55,n),r.normal(-.35,.4,n),r.uniform(35,85,n)
def alap(i,vil=True):
    v=logo(i,vil); sorok(v,['A NEW GAME FOR THE VIDEOTON TVC'],W//2,234,i-50,'feher'); return v
def porlad(j):
    k,m,y,x,c,t0,vx,vy,el=por(); v=csillag(PO+j)
    if j>150: v=np.where(B<max(0,1-(j-150)/60),v,0).astype(np.uint8)
    t=j-t0; al=t<=0; v[m&(k==0)]=0
    v[y[al],x[al]]=c[al]
    f=(t>0)&(t<el); u=t[f]; q=np.sin(y[f]*.11+u*.09)*u*.12
    X=(x[f]+vx[f]*u+.012*u*u).astype(int); Y=(y[f]+vy[f]*u+.004*u*u+q).astype(int); cc=c[f].copy(); a=u/el[f]
    cc=np.where(cc==1,1,cc)
    for h in(.25,.5,.72): z=a>h; cc[z]=SOT[cc[z]]
    ok=(X>=0)&(X<W)&(Y>=0)&(Y<H)&(cc>0); v[Y[ok],X[ok]]=cc[ok]
    if j<7: villamraj(v,villamut(np.random.default_rng(77),150,-5,118,150,22),((9,1),(6,14),(3,15)))
    if j in(0,1,4): v[:]=15 if j<2 else np.where(v==0,1,v)
    return v
def vege(i):
    if i>=PO: return porlad(i-PO)
    v=logo(i); h=int(i**1.6*.6)+1
    if h<150:
        a=max(0,30-i); r=np.random.default_rng(i); u=np.zeros_like(v)
        for y in range(max(0,135-h),min(H,135+h)): u[y]=np.roll(v[y],int(np.sin(y*.3+i)*a*r.random()))
        for y in(135-h,135+h-1):
            if 0<=y<H: u[y]=15
        v=u
    if i>50: sorok(v,['A NEW GAME FOR THE VIDEOTON TVC'],W//2,234,i-50,'feher')
    return v
def fekete(i): 
    v=np.zeros((H,W),np.uint8); sorok(v,['THE LAST TRANSMISSION','WAS ELEVEN SECONDS LONG.'],W//2,112,i-30,'feher',22); return v
@lru_cache(None)
def K(n): return klip(n)
def szok(i):
    f=K('e')[min(i,len(K('e'))-1)]; v=np.zeros((H,W),np.uint8); g=np.full((H,W),0,np.uint8); x=(W-264)//2
    v[15:255,x:x+264]=f; return v
J=lambda *a,**k:(lambda i:jatek(a[0],a[1],i,*a[2:],**k))
# (kezdet, jelenet, átmenet, átmenet hossza)
Q=[(0,fekete,None,0),
 (250,lambda i:hold(i,6+(i//20%2) if not(60<i%118<72) else 8+(i//3%2),['IT WAS THUNDER.'] if i<215 else ['THAT MOON HAS NO AIR.'],10 if i<215 else 220),'felho',40),
 (T0-26,cimkep,'fekete',0),
 (b(4),J(1,1,[(-99,'a')],'LEVEL 1',['DEAD','COLONY'],['NIGHT.','NOBODY ANSWERS.']),'villam',26),
 (b(6),J(1,1,[(-99,'b')],'LEVEL 1',['DEAD','COLONY'],['UNTIL THE LIGHTNING.']),'sor',20),
 (b(10),J(1,1,[(-99,'c')],'LEVEL 1',['DEAD','COLONY'],['THE MACHINES','STILL WORK.']),'felho',24),
 (b(12),J(1,0,[(-99,'p')],'WEAPON',['PULSE'],['STRAIGHT AND FAST.'],szin='kek'),'csempe',28),
 (b(13),J(4,0,[(-99,'s')],'WEAPON',['SCATTER'],['FIVE WAYS AT ONCE.'],szin='arany'),'tol',10),
 (b(14),J(4,0,[(-99,'k')],'WEAPON',['SEEKER'],['IT FINDS THEM.'],szin='zold'),'tol',10),
 (b(15),J(1,0,[(-99,'r')],'CHARGED',['ARC'],['CHAIN LIGHTNING.'],szin='lila'),'tol',10),
 (b(16),J(2,1,[(-99,'l2a')],'LEVEL 2',['CRYSTAL','SHAFTS'],['BREAK THE BLUE.','MIND THE GOLD.']),'villam',26),
 (b(18),J(2,1,[(-99,'l2b')],'LEVEL 2',['CRYSTAL','SHAFTS'],['BREAK THE BLUE.','MIND THE GOLD.']),'sor',20),
 (b(20),J(3,0,[(-99,'l3a')],'LEVEL 3',['METHANE','SEA'],['WATCH WHAT','SWIMS BELOW.']),'felho',30),
 (b(22),J(3,0,[(-99,'l3b')],'LEVEL 3',['METHANE','SEA'],['WATCH WHAT','SWIMS BELOW.']),'sor',20),
 (b(24),J(4,1,[(-99,'l4a')],'LEVEL 4',['THE','FOUNDRY'],['KEEP THE BEAT','OR GET CRUSHED.']),'csempe',28),
 (b(26),J(4,1,[(-99,'l4b')],'LEVEL 4',['THE','FOUNDRY'],['KEEP THE BEAT','OR GET CRUSHED.']),'sor',20),
 (b(28),J(5,0,[(-99,'l5a')],'LEVEL 5',['THE CORE'],['NOT BUILT','BY HUMANS.']),'kapu',30),
 (b(30),J(5,0,[(-99,'l5b')],'LEVEL 5',['THE CORE'],['NOT BUILT','BY HUMANS.']),'sor',20),
 (WR,J(1,1,[(-99,'w')],None,['WARNING'],['YOU MUST ALL','CLEAR THIS AREA!'],szin='piros',figy=True),'fekete',0),
 (BM,J(1,1,[(-99,'b1')],'BOSS 1 OF 5',['THE','WARDEN'],[],szin='tuz'),'villam',16),
 (BM+2*UT,J(2,0,[(-99,'b2')],'BOSS 2 OF 5',['THE ORE-','BREAKER'],[],szin='tuz'),'villam',20),
 (BM+4*UT,J(3,1,[(-99,'b3')],'BOSS 3 OF 5',['THE','LEVIATHAN'],[],szin='tuz'),'villam',20),
 (BM+6*UT,J(4,0,[(-99,'b4')],'BOSS 4 OF 5',['THE HAMMER-','WORKS'],[],szin='tuz'),'villam',20),
 (BM+8*UT,J(5,1,[(-99,'b5'),(96,'b5v')],'BOSS 5 OF 5',['HEART OF','THE STORM'],[],szin='tuz'),'villam',20),
 (SP,szok,'kapu',16),(FK,adat,'fekete',0),(LG,vege,'fekete',0)]
_j=jatek
def jatek(n,bal,i,klipek,*a,**k): return _j(n,bal,i,[(t if t>=0 else -20,K(c)) for t,c in klipek],*a,**k)
def valt(nev,a,c,p,s,mag):
    """a -> c, p: 0..1"""
    v=a.copy(); r=np.random.default_rng(mag)
    if nev=='villam':
        ut=villamut(np.random.default_rng(mag+int(p*2.99)*0),W*.35+r.random()*W*.3,-5,W*.35+r.random()*W*.3,H+5,46)
        yy=np.arange(H); xs=np.interp(yy,np.maximum.accumulate([q[1] for q in ut]),[q[0] for q in ut])
        if p<.3:
            n=int(len(ut)*min(1,p/.2)); 
            if n>1: villamraj(v,ut[:n+1],((9,5),(6,13),(3,15)))
            if .2<=p<.26: v[:]=15; villamraj(v,ut,((9,13),(4,11)))
            return v
        d=int(((p-.3)/.7)**1.8*(W*.75)); v=c.copy(); xx=np.arange(W)[None]; X=xs[:,None]
        for irany,mk in ((-1,xx<X),(1,xx>=X)):
            m2=np.roll(mk,irany*d,1); q=np.roll(a,irany*d,1)
            if irany<0: m2[:,W-d if d else W:]=False
            else: m2[:,:d]=False
            v[m2]=q[m2]
            szel=np.abs(xx-(X+irany*d))<=(3-2*p); v[szel]=13 if p<.6 else 5; v[np.abs(xx-(X+irany*d))<.8]=15
        return v
    if nev=='csempe':
        for y in range(0,H,16):
            for x in range(0,W,16):
                t=(x+y)/(W+H)*.6+r.random()*.15; q=(p-t)/.22
                if q>=1: v[y:y+16,x:x+16]=c[y:y+16,x:x+16]
                elif q>0:
                    n=int(8*q); z=v[y:y+16,x:x+16]; hh,ww=z.shape; z[:]=0; z[8-n:8+n,8-n:8+n]=c[y:y+16,x:x+16][8-n:8+n,8-n:8+n]; z[[0,-1]]=11 if q<.5 else 3; z[:,[0,-1]]=11 if q<.5 else 3
        return v
    if nev=='felho':
        from scipy.ndimage import gaussian_filter
        z=sum(gaussian_filter(np.random.default_rng(mag+j).random((H,W)),s_)*s_ for j,s_ in enumerate((26,12,5))); z=(z-z.min())/(z.max()-z.min()); z=.9*z+.1*B
        e=p*1.35-.17; v[z<e]=c[z<e]
        for d,cc in((.12,5),(.08,13),(.03,15)):
            m=(z<e+d*.8)&(z>e-d*.5); v[m]=cc
        return v
    if nev=='sor':
        for y in range(H):
            j=(y//4*7)%23/23*.4; q=min(1,max(0,(p-j)/.6)); q=q*q*(3-2*q); d=int(q*W); s_=1 if (y//4)%2 else -1
            z=np.concatenate([a[y],c[y]]) if s_>0 else np.concatenate([c[y],a[y]]); v[y]=z[d:d+W] if s_>0 else z[W-d:2*W-d]
        return v
    if nev=='tol':
        q=1-(1-p)**2; d=int(q*H); return np.vstack([c[H-d:],a[:H-d]]) if d else a
    if nev=='kapu':
        yy,xx=np.mgrid[:H,:W]; ro=np.hypot(yy-135,xx-240); sz=np.arctan2(yy-135,xx-240); e=p*300+8*np.sign(np.sin(sz*12+p*6)); m=ro<e; v[m]=c[m]; g=np.abs(ro-e)<7; v[g]=14; v[np.abs(ro-e)<4]=6; v[(ro<e+2)&(ro>e-1)]=15; return v
def kocka(i):
    j=[n for n,q in enumerate(Q) if q[0]<=i][-1]; s,f,_,_=Q[j]
    if j+1<len(Q):      # az átmenet a vágáson át tart: fele előtte, fele utána
        s2,f2,n2,h2=Q[j+1]
        if h2 and i>=s2-h2//2: return valt(n2,f(i-s),f2(i-s2),(i-s2+h2/2)/h2,i,s2)
    s,f,n,h=Q[j]
    if h and i<s+h-h//2: s0,f0,_,_=Q[j-1]; return valt(n,f0(i-s0),f(i-s),(i-s+h/2)/h,i,s)
    v=f(i-s)
    if n=='fekete' and i-s<4 and s in(T0-26,WR,LG): v=np.full_like(v,15 if (i-s)<3 else 11)
    return v.astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='lap':
        l=[int(x) for x in sys.argv[2].split(',')]
        with Pool(4) as p: a=p.map(kocka,l)
        n=int(sys.argv[4]); w=480; k=np.zeros((-(-len(a)//n)*(H+4),n*(w+4)),np.uint8)
        for j,x in enumerate(a): k[j//n*(H+4):j//n*(H+4)+H,j%n*(w+4):j%n*(w+4)+W]=x
        Image.fromarray(PAL[k]).save(sys.argv[3])
    elif sys.argv[1]=='hossz': print(VEG)
    else:
        a,z=int(sys.argv[2]),min(VEG,int(sys.argv[3])); p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','480x270','-r','50','-i','-','-vf','scale=1920:1080:flags=neighbor','-c:v','libx264','-threads','2','-preset','veryfast','-tune','animation','-crf','18','-pix_fmt','yuv420p',sys.argv[4]],stdin=subprocess.PIPE)
        for i in range(a,z): p.stdin.write(PAL[kocka(i)].tobytes())
        p.stdin.close(); p.wait()
