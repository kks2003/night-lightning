"""Közös részek: paletta, a kivágott játékjelenetek és hangok betöltése."""
import lzma, os, subprocess
import numpy as np
ITT=os.path.dirname(os.path.abspath(__file__))+'/'; R=os.path.dirname(os.path.dirname(os.path.dirname(ITT)))+'/'; KI=ITT+'build/'
os.makedirs(KI,exist_ok=True)
PAL=np.array([[(c>>i&1)*(255 if c&8 else 170) for i in (2,1,0)] for c in range(16)],np.uint8)
_l=None
def ind(rgb):
    """RGB kép -> a TVC 16 színének kódjai"""
    global _l
    if _l is None:
        g=np.stack(np.meshgrid(*[np.arange(32)*8+4]*3,indexing='ij'),-1).reshape(-1,1,3).astype(int)
        _l=((g-PAL[None].astype(int))**2).sum(-1).argmin(1).astype(np.uint8)
    r=rgb>>3; return _l[(r[...,0].astype(int)<<10)|(r[...,1].astype(int)<<5)|r[...,2]]
def klip(n):
    """klip/<n>.xz -> (képkocka,240,264) színkód, 50 kép/mp"""
    return np.frombuffer(lzma.decompress(open(ITT+'klip/%s.xz'%n,'rb').read()),np.uint8).reshape(-1,240,264)
def hang(f):
    """hangfájl -> mono, 48 kHz"""
    return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','48000','-f','f32le','-'],stdout=subprocess.PIPE,check=True).stdout,np.float32)
