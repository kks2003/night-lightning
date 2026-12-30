"""A videó hangja -> build/hang.wav: a jelenetek saját hangja, áttűnésekkel; mennydörgés a villámos átmeneteknél; a végén a címkép zenéje"""
import numpy as np, wave
from video import *
FS=48000; HB=ITT2+'../program/hang/'; KI2=ITT2+'build/'; os.makedirs(KI2,exist_ok=True)
N=VEG*FS//50; ki=np.zeros(N+FS*8,np.float32); tt=dict(zip((x[0] for x in JEL),T)); hh={x[0]:x for x in JEL}
import tartalom
def be(a,kep,g=1.,fel=.02,le=.02):
    a=a.copy()*g; n=int(fel*FS); a[:n]*=np.sin(np.linspace(0,np.pi/2,n)); n=int(le*FS); a[-n:]*=np.cos(np.linspace(0,np.pi/2,n))
    s=int(kep*FS/50)
    if s<0: a=a[-s:]; s=0
    a=a[:len(ki)-s]; ki[s:s+len(a)]+=a
m=lambda a:a-a.mean()
for j,(nev,ho,mit,_,h) in enumerate(tartalom.JEL):
    if not isinstance(mit,tuple): continue
    a=m(hang(ITT2+'hang/%s.flac'%mit[0])); h2=tartalom.JEL[j+1][4]; e=35     # a klip a jelenet előtt 35 képkockával kezdődik
    k0=e-h//2; k1=min(len(a)*50//FS,e+ho+max(2,h2-h2//2)); x=a[k0*FS//50:k1*FS//50]
    be(x,T[j]-h//2,1.,max(.1,h/50),max(.1,h2/50))
dorg=m(hang(HB+'dorges.flac')); l=np.interp(np.arange(0,len(dorg),.45),np.arange(len(dorg)),dorg).astype(np.float32)
be(l,30,.45,1.5,2.); be(dorg,190,.8,.02,.5); be(l,250,.5,.5,1.5); be(dorg,455,.6,.02,.4); be(l,470,.4,.3,1.5)
for n,g in(('cim',1.),('b1',.6),('vege',.9)): be(dorg,tt[n]-10,g,.01,.4)
for n in('l1','felho','pont'): be(l,tt[n]-25,.16,.8,1.8)
c=hang(R+'zene/intro.mp3'); z0=np.where(abs(c)>.02)[0][0]; t=tt['adat']+15; be(m(c[z0:z0+int((tt['vege']+PO+70-t)*FS/50)]),t,.75,.05,2.4)
v=tt['vege']+PO; be(dorg,v,1.,.01,.4); be(l,v+10,.45,.1,1.8)
from scipy.signal import butter,lfilter
n=int(4.4*FS); z=np.random.default_rng(1).normal(0,1,n); bb,aa=butter(2,[500/24000,2600/24000],'band'); z=lfilter(bb,aa,z); x=np.linspace(0,1,n); z*=np.minimum(1,x*6)*(1-x)**1.6*(.8+.2*np.sin(x*31)); be((z/abs(z).max()*.3).astype(np.float32),v+12,1.,.02,.2)
ki=ki[:N]; cs=np.percentile(abs(ki),99.95); print('csúcs',abs(ki).max(),cs); ki=np.tanh(ki/cs*1.1)/np.tanh(1.1)*.8
w=wave.open(KI2+'hang.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(FS); w.writeframes(np.repeat((np.clip(ki,-1,1)*32767).astype(np.int16),2).tobytes()); w.close()
for (n,ho,*_),t in zip(JEL,T): print(n,'%d'%(100*np.sqrt((ki[t*FS//50:(t+ho)*FS//50]**2).mean())),end=' ')
print('| hossz',VEG/50)
