"""A borítókép -> ../bemutato_thumbnail.png: két jelenet villámmal elválasztva, elöl a címkép logója"""
from video import *
from scipy.ndimage import binary_dilation, binary_fill_holes
w,h=320,180
a=np.zeros((h,w),np.uint8); b_=a.copy(); a[:,:192]=K('w2')[int(sys.argv[1]) if len(sys.argv)>1 else 250][10:10+h,:192]; b_[:,128:]=K('f3')[int(sys.argv[2]) if len(sys.argv)>2 else 560][10:10+h,:192]
ut=villamut(np.random.default_rng(12),196,-4,134,184,16); yy=np.arange(h); xs=np.interp(yy,np.maximum.accumulate([q[1] for q in ut]),[q[0] for q in ut])
v=np.where(np.arange(w)[None]<xs[:,None],a,b_).astype(np.uint8); villamraj(v,ut,((11,1),(8,13),(4,15)))
t=F.TITLE[:172]; k=np.where(np.isin(t,(8,1,5)),255,t).astype(np.uint8); k[t==0]=255
from scipy.ndimage import label
l,n=label(binary_dilation(k!=255,iterations=1),np.ones((3,3))); g=np.bincount(l[l>0]).argmax(); m=binary_fill_holes(l==g); k=np.where(m,np.where(t==8,0,t),255).astype(np.uint8)
ys,xx=np.where(m); k=np.pad(k[ys.min():ys.max()+1,xx.min():xx.max()+1],8,constant_values=255); o=k!=255; z=binary_dilation(o,iterations=3); q=np.where(o,k,np.where(z,0,255)).astype(np.uint8); q[binary_dilation(z,iterations=1)&~z]=9
rak(v,q,(w-q.shape[1])//2,80-q.shape[0]//2,0)
v[156:]=0; v[155]=11; s=szo('OUT NOW. FREE DOWNLOAD.','arany'); rak(v,s,(w-s.shape[1])//2,161)
Image.fromarray(PAL[v]).resize((1920,1080),0).save(ITT2+'../bemutato_thumbnail.png',optimize=True)
