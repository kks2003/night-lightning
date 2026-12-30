"""kivag.py felvétel-könyvtár klip kezdet(mp) képkockák: a v.mp4-ből 256 x 240-es klip (színkódok, xz) és a hozzá tartozó hang (flac)"""
import sys,os,re,lzma,subprocess
I=os.path.dirname(os.path.abspath(__file__))+'/'; sys.path.insert(0,I+'../program')
from kozos import *
d,n,a,k=sys.argv[1],sys.argv[2],float(sys.argv[3]),int(sys.argv[4])
r=subprocess.run(['ffmpeg','-v','error','-ss',str(a),'-i',d+'/v.mp4','-frames:v',str(k),'-vf','crop=512:480:128:48,scale=256:240:flags=neighbor','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE,check=True).stdout
x=ind(np.frombuffer(r,np.uint8).reshape(-1,240,256,3))
open(I+'klip/%s.xz'%n,'wb').write(lzma.compress(x.tobytes(),preset=6))
s=int(re.search(r'video_start_sample=(\d+)',open(d+'/log').read()).group(1))/48000
subprocess.run(['ffmpeg','-v','error','-y','-ss',str(a+s),'-t',str(len(x)/50),'-i',d+'/h.wav','-ac','1',I+'hang/%s.flac'%n],check=True); print(n,x.shape,os.path.getsize(I+'klip/%s.xz'%n))
