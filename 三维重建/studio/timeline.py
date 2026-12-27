"""The locked 24 fps cut and the 10-bit display transform.
All time indices passed here are zero-based, including the 96-frame prologue.
No movie input, media player, microphone or audio output is used.
"""
import os
os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
os.environ.setdefault('NYC_VFX_REQUIRED','1')
import math,csv,sys,hashlib,functools,wave
from pathlib import Path
P=Path(__file__).resolve().parent
ART=P.parent
sys.path.insert(0,str(ART/'opening'))
import cv2,numpy as np
import opening,film,cards,cue
FPS=24
WIDTH,HEIGHT=3840,2160
ACTIVE,TOP=1734,214
FRAMES,LEAD=2031,96
MIX=ART/'audio'/'02_Mix.wav'
RF=48000
DELIVER=ART.parent/'MPD_NYC_2026_Astra6.3_4K.mp4'
FFMPEG=os.environ.get('NYC_FFMPEG','ffmpeg')
CUT={'00':(0,95,'本视频由Astra6.3临摹生成')}
with (P/'shots.csv').open(encoding='utf-8-sig') as table:
    for row in csv.DictReader(table):
        lo,hi=[int(row['edit_'+a]) for a in ['in','out']]
        if (lo-LEAD,hi-LEAD)!=(int(row['source_in']),int(row['source_out'])):raise ValueError(row)
        CUT[row['number']]=lo,hi,row['scene']
ORDER={}
for shot,(lo,hi,label) in CUT.items():
    if lo!=len(ORDER):raise ValueError('Gap or overlap near '+shot)
    ORDER.update({k:shot for k in range(lo,hi+1)})
if len(ORDER)!=FRAMES:raise ValueError('Unexpected timeline duration')
def test_audio():
    with wave.open(str(MIX),'rb') as w:
        if (w.getnframes(),w.getframerate(),w.getnchannels(),w.getsampwidth())!=(FRAMES*RF//FPS,RF,2,3):
            raise ValueError('Check audio dimensions in '+str(MIX))
def active(k,settings=None):
    """Return full-resolution, display-referred RGB floats in the clean aperture."""
    n=ORDER[k];f=k-LEAD
    if n=='00':
        rgb=opening.render(ART/'opening'/'renders',k+1,2,control=cue.title_control(k,settings))
        if rgb.shape!=(HEIGHT,WIDTH,3):raise ValueError(('opening',k,rgb.shape))
        rgb=rgb[TOP:TOP+ACTIVE]
    elif f<1677:
        path=ART/'renders'/n/f'F{f:04d}.exr'
        rgb=film.frame(path,settings=settings)
    else:rgb=cards.frame(f,sheet=cue.title_sheet(f,settings))
    if rgb.shape!=(ACTIVE,WIDTH,3) or not np.isfinite(rgb).all():
        raise ValueError(('Invalid image',k,n,rgb.shape))
    return np.ascontiguousarray(np.clip(rgb,0.,1.,out=rgb),dtype=np.float32)
def picture(k,settings=None):
    dst=np.zeros((HEIGHT,WIDTH,3),dtype=np.float32)
    dst[TOP:TOP+ACTIVE]=active(k,settings)
    return dst
def still(k,path,settings=None):
    """16-bit RGB proof by default, also accepts .jpg for reference sheets."""
    a=picture(k,settings)
    path=Path(path);ext=path.suffix.lower()
    if ext=='.png':o=np.uint16(a[:,:,::-1]*65535.+.5);opt=[cv2.IMWRITE_PNG_COMPRESSION,3]
    elif ext in ['.jpg','.jpeg']:o=np.uint8(a[:,:,::-1]*255.+.5);opt=[cv2.IMWRITE_JPEG_QUALITY,97]
    else:raise ValueError('Use PNG or JPEG for a single frame')
    ok,data=cv2.imencode(ext,o,opt)
    if not ok:raise IOError(path)
    path.parent.mkdir(exist_ok=True,parents=True)
    path.write_bytes(data.tobytes())
def kernel(offset):
    # Half-band Lanczos-3 sampling at MPEG-2 location 0 (left, centred vertically).
    p=(np.arange(-6,7,dtype=np.float64)-offset)*.5
    h=np.sinc(p)*np.sinc(p/3.)*(np.abs(p)<3.)
    return np.float32(h/h.sum())
HX=kernel(0.)
HY=kernel(.5)
COEFFICIENTS=np.float32([[.2126*876,.7152*876,.0722*876,64.],
    [-448*.2126/.9278,-448*.7152/.9278,448.,0.],
    [448.,-448*.7152/.7874,-448*.0722/.7874,0.]])
def pack(rgb):
    """Rec.709 studio range, single quantisation. Linear CG is already developed.
    Y at full resolution. Chroma low-pass filtered before decimating, nominal
    10-bit ranges 64..940 and 64..960. Black bars are exact code 64.
    """
    if rgb.shape!=(ACTIVE,WIDTH,3):raise ValueError(rgb.shape)
    y,cb,cr=cv2.split(cv2.transform(rgb,COEFFICIENTS))
    size=WIDTH*HEIGHT
    out=np.empty(size*3//2,dtype='<u2')
    yout=out[:size].reshape(HEIGHT,WIDTH);yout.fill(64)
    yout[TOP:TOP+ACTIVE]=np.clip(np.rint(y,out=y),64.,940.,out=y)
    for j,plane in enumerate((cb,cr)):
        start=size+j*size//4
        dst=out[start:start+size//4].reshape(HEIGHT//2,WIDTH//2);dst.fill(512)
        # The pad contributes zero chroma. Keep the matte itself neutral.
        if np.max(np.abs(plane))<.04:continue
        a=cv2.copyMakeBorder(plane,6,6,0,0,cv2.BORDER_CONSTANT,value=0)
        f=cv2.sepFilter2D(a,-1,HX,HY,borderType=cv2.BORDER_REPLICATE)
        v=f[6:6+ACTIVE:2,::2]+512.
        dst[TOP//2:(TOP+ACTIVE)//2]=np.clip(np.rint(v,out=v),64.,960.,out=v)
    return out
def planes(buffer):
    p=np.frombuffer(buffer,dtype='<u2');size=HEIGHT*WIDTH
    if p.size!=size*3//2:raise ValueError('Invalid UHD frame size')
    return p[:size].reshape(HEIGHT,WIDTH),p[size:size+size//4].reshape(HEIGHT//2,WIDTH//2),p[size+size//4:].reshape(HEIGHT//2,WIDTH//2)
def digest(buffer):
    return hashlib.blake2b(buffer,digest_size=16).hexdigest()
def verify_buffer(buffer):
    y,u,v=planes(buffer)
    if y.min()<64 or y.max()>940 or u.min()<64 or u.max()>960 or v.min()<64 or v.max()>960:
        raise ValueError('Invalid Rec.709 legal range')
    if np.any(y[:TOP]!=64) or np.any(y[TOP+ACTIVE:]!=64):raise ValueError('Letterbox boundary')
    y0=y[TOP:TOP+ACTIVE]
    return dict(mean=round(float(y0.mean()-64.)/876.,6),max=int(y0.max()),min=int(y0.min()),
        chroma=max(int(u.max())-512,512-int(u.min()),int(v.max())-512,512-int(v.min())))
