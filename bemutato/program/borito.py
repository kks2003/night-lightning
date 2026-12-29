"""A borítókép -> build/thumbnail.png"""
from film import *
from scipy.ndimage import binary_dilation
w,h=320,180
d=K('c'); n=K('a')
a=np.zeros((h,w),np.uint8); nap=d[40][8:8+h,4:196]; ej=n[70][8:8+h,4:196]
a[:,:192]=nap; b_=np.zeros_like(a); b_[:,128:]=ej
ut=villamut(np.random.default_rng(12),196,-4,134,184,16); yy=np.arange(h); xs=np.interp(yy,np.maximum.accumulate([q[1] for q in ut]),[q[0] for q in ut])
v=np.where(np.arange(w)[None]<xs[:,None],a,b_).astype(np.uint8)
villamraj(v,ut,((11,1),(8,13),(4,15)))
t=TITLE; m=t!=8; ys,xx=np.where(m); y0,y1,x0,x1=ys.min(),ys.max()+1,xx.min(),xx.max()+1; print(y1-y0,x1-x0)
k=np.where(m,t,255)[y0:y1,x0:x1].astype(np.uint8)
from scipy.ndimage import binary_fill_holes
o=binary_fill_holes(np.pad(k,8,constant_values=255)!=255); kp=np.pad(k,8,constant_values=255); z=binary_dilation(o,iterations=5); 
q=np.where(kp!=255,kp,np.where(z,0,255)).astype(np.uint8); q[binary_dilation(z,iterations=2)&~z]=9
v[158:]=0; v[157]=11
rak(v,q,(w-q.shape[1])//2,78-q.shape[0]//2,0)
s=szo('NEW GAME FOR VIDEOTON TVC','arany',1); s=np.kron(s,np.ones((1,1),np.uint8)); rak(v,s,(w-s.shape[1])//2,163)
Image.fromarray(PAL[v]).resize((1920,1080),0).save(KI+'thumbnail.png',optimize=True)
