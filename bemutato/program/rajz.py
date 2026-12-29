"""Rajzolás: feliratok a játék betűivel, csillagok, villám, COMING SOON logó."""
import sys
from kozos import *
sys.path[:0]=[R+'proba',R+'lib',R+'zene']
from PIL import Image, ImageDraw
from scipy.ndimage import binary_dilation
import betu
W,H=480,270
BAYER=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16
B=np.tile(BAYER,(H//4+1,W//4+1))[:H,:W]
SZIN={'arany':betu.SZIN['arany'],'feher':betu.SZIN['feher'],'zold':betu.SZIN['zold'],'kek':(15,11,11,3),'lila':(15,13,13,5),'tuz':(15,14,14,12),'piros':(15,12,12,4),'szurke':(7,7,3,3)}
def szo(s,szin='feher',n=1):
    ki=[]
    for c in s.upper():
        m=betu.BETU.get(c,betu.BETU[' ']); be=np.where(m.any(0))[0]
        q=np.zeros((16,4),bool)
        if len(be): w=m[:,be[0]:be[-1]+1]; q=np.zeros((16,w.shape[1]+1),bool); q[4:4+m.shape[0],:w.shape[1]]=w
        ki.append(q)
    q=np.hstack(ki)[3:]; f,a,b,s_=SZIN[szin]; sav=np.array([f]*4+[a]*4+[b]*2+[s_]*3)
    k=np.where(q,sav[:len(q),None],255).astype(np.uint8)
    return np.kron(k,np.ones((n,n),np.uint8))
def rak(v,k,x,y,ny=1):
    """ráteszi, fekete körvonallal; 255 = átlátszó"""
    h,w=k.shape; p=ny+1; m=np.pad(k,p,constant_values=255); o=m!=255
    if ny: m=np.where(binary_dilation(o,np.ones((2*ny+1,)*2))&~o,0,m)
    y-=p;x-=p; y0,x0=max(0,-y),max(0,-x); y1,x1=min(m.shape[0],v.shape[0]-y),min(m.shape[1],v.shape[1]-x)
    if y1<=y0 or x1<=x0: return
    c=m[y0:y1,x0:x1]; d=v[y+y0:y+y1,x+x0:x+x1]; d[c!=255]=c[c!=255]
def kozep(v,k,y,cx=W//2,ny=1): rak(v,k,cx-k.shape[1]//2,y,ny)
_r=np.random.default_rng(5); CS=[(int(_r.integers(H)),int(_r.integers(W)),int(_r.integers(200)),int(_r.choice([1,1,3,7]))) for _ in range(150)]
def csillag(i,v=None):
    v=np.zeros((H,W),np.uint8) if v is None else v
    for y,x,t,c in CS:
        p=(i+t)%200; v[y,x]=c if p>12 else (15 if p>6 else 1)
    return v
def villamut(r,x0,y0,x1,y1,szor=16,n=5):
    p=[(x0,y0),(x1,y1)]
    for _ in range(n):
        q=[p[0]]
        for a,b in zip(p,p[1:]): q+=[((a[0]+b[0])/2+r.normal(0,szor),(a[1]+b[1])/2+r.normal(0,szor*.35)),b]
        p=q; szor*=.55
    return p
def villamraj(v,p,szel=((7,5),(5,13),(2,15))):
    im=Image.fromarray(v); d=ImageDraw.Draw(im)
    for w,c in szel: d.line(p,fill=c,width=w)
    v[:]=np.array(im)
BETUK=np.load(ITT+'logo.npz')   # a két szó alakja: Inter Black (SIL Open Font License), megdöntve
def krom(m,sav):
    """vésett betű: világos felső-bal él, sötét alsó-jobb él, soronkénti színátmenet rácsozva, kontúrok"""
    p=9; m=np.pad(m,p); h,w=m.shape; y=np.linspace(0,len(sav)-1.001,h-2*p); y=np.pad(y,p,mode='edge')[:,None]+(np.tile(BAYER,(h//4+1,w//4+1))[:h,:w]-.5)*.9
    k=np.array(sav)[np.clip(y,0,len(sav)-1).astype(int)].astype(np.uint8)
    be=lambda dy,dx: np.roll(np.roll(m,dy,0),dx,1)
    k=np.where(~be(1,1),15,k); k=np.where(~be(-1,-1)|~be(-2,-1),sav[-1],k)
    o1=binary_dilation(m,np.ones((3,3)));o2=binary_dilation(m,np.ones((7,7))); o3=binary_dilation(m,np.ones((9,9)))
    ar=np.zeros_like(m)
    for s in range(1,6): ar|=np.roll(np.roll(o2,s,0),s,1)
    v=np.full((h,w),255,np.uint8); v[ar]=1; v[o3]=0; v[o2]=9; v[binary_dilation(m,np.ones((5,5)))]=1; v[o1]=0; v[m]=k[m]
    return v
LOGO=None
def logo(i,vil=True):
    """COMING SOON; i: képkocka (csillanás, villámok)"""
    global LOGO
    if LOGO is None:
        a=krom(BETUK['COMING'],[15,14,14,14,6,6]); b=krom(BETUK['SOON'],[15,15,11,11,3,1,9,11,15,11,3])
        v=np.full((H,W),255,np.uint8)
        # sebességcsíkok, mint a címképen
        for j,(y,c) in enumerate(((118,9),(121,11),(124,3),(128,1),(150,1),(153,3),(156,11),(159,9))):
            l=30+abs(j-3.5)*9; v[y:y+(2 if c in(9,11) else 1),int(l):int(W-l)]=c
        ca=(W-a.shape[1])//2-34; cb=(W-b.shape[1])//2+26
        LOGO=(v,(a,ca,30),(b,cb,112))
    h0,A,Bb=LOGO; v=csillag(i); m=h0!=255; v[m]=h0[m]
    r=np.random.default_rng(3); 
    for t,(x0,y0,x1,y1) in enumerate(((18,30,120,232),(462,24,352,226))):
        if vil and ((i+t*37)%90<78 or i%4<2): villamraj(v,villamut(np.random.default_rng(40+t+(i//45)),x0,y0,x1,y1,20),((9,1),(6,14),(3,15)))
    for k,x,y in (A,Bb):
        h,w=k.shape; q=k.copy(); s=(i*7)%900-120
        xx=np.arange(w)[None]+np.arange(h)[:,None]*.5; cs=(xx>s)&(xx<s+16)&(~np.isin(k,(255,0,1,9)) ); q[cs]=15
        e=v[y:y+h,x:x+w]; e[q!=255]=q[q!=255]
    return v
