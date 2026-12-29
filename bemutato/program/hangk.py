"""A bemutató hangja -> build/hang.wav"""
from film import *
import wave
FS=48000; N=VEG*FS//50; ki=np.zeros(N+FS*5,np.float32)
def be(a,kep,g=1.,le=0,fel=0):
    a=a.copy()*g; 
    if fel: n=int(fel*FS); a[:n]*=np.linspace(0,1,n)
    if le: n=int(le*FS); a[-n:]*=np.linspace(1,0,n)
    s=int(kep*FS/50); a=a[:len(ki)-s]; ki[s:s+len(a)]+=a
m=lambda a:a-a.mean()
dorg=m(hang(ITT+'hang/dorges.flac'))
zene=m(hang(ITT+'hang/zene.flac'))
be(zene[:int((WR-T0)*FS/50)],T0,1.,.01)
sz=m(hang(ITT+'hang/riado_fonok.flac')); be(sz,WR,1.,.05)
be(m(hang(ITT+'hang/robbanas.flac')),SP-40,.9,.6,.05)
for k,g in((0,.5),(250,.35),(310,.95),(T0-26,1.),(b(4)-13,.55),(b(8)+0,.7),(b(15),.8),(b(16)-13,.55),(b(20)+40,.0),(SP+14,.8),(FK,.45),(LG,1.)): 
    if g: be(dorg,k,g,.3)
# távoli mennydörgés a holdhoz: mélyebbre lassítva
l=np.interp(np.arange(0,len(dorg),.45),np.arange(len(dorg)),dorg).astype(np.float32); be(l,60,.35,1.5,.3); be(l,470,.5,1.5,.1); be(l,FK+60,.3,1.5,.5)
# a végére a címzene
c=hang(R+'zene/intro.mp3')
z0=np.where(abs(c)>.02)[0][0]; be(m(c[z0:z0+int((PO+60-18)*FS/50)]),LG+18,.9,2.2); be(dorg,LG+PO,1.,.4); be(l,LG+PO+10,.45,1.8,.1)
from scipy.signal import butter,lfilter
n=int(4.2*FS); z=np.random.default_rng(1).normal(0,1,n); bb,aa=butter(2,[500/24000,2600/24000],'band'); z=lfilter(bb,aa,z); x=np.linspace(0,1,n); z*=np.minimum(1,x*6)*(1-x)**1.6*(.8+.2*np.sin(x*31)); be((z/abs(z).max()*.16).astype(np.float32),LG+PO+4)
ki=ki[:N]; cs=abs(ki).max(); print('csúcs',cs); ki=np.tanh(ki/cs*1.5)/np.tanh(1.5)*.8
w=wave.open(KI+'hang.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(FS); w.writeframes(np.repeat((ki*32767).astype(np.int16),2).tobytes()); w.close()
e=[np.sqrt((ki[i:i+FS]**2).mean()) for i in range(0,N,FS)]; print(' '.join('%d'%(100*x) for x in e)); print('hossz',VEG/50)
