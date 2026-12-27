"""Optical print of the individual Cycles dies.
Coordinates in the sidecar are projections from 02_Letterpress. A hold uses
a single exposure. When the wheels turn, the slit also sees earlier states
of the same 3D die, including the reverse, rolled edges and nickel ribs.
"""
from pathlib import Path
from functools import lru_cache
from math import cos,sin,pi,ceil,floor
import json
import cv2,numpy as np
from die_timing import ease

PATH=Path(__file__).resolve().parent/'renders'/'relief'

@lru_cache(20)
def info(base,f):
    path=Path(base)/f'Die_{f:04d}.json'
    d=json.loads(path.read_text('utf8'))
    assert d['frame']==f and d['tiles']**2==len(d['items'])
    return d
@lru_cache(6)
def expose(base,f):
    p=Path(base)/f'Die_{f:04d}.exr'
    data=cv2.imdecode(np.frombuffer(p.read_bytes(),np.uint8),cv2.IMREAD_UNCHANGED)
    if data is None or data.shape[2]!=4 or data.shape[0]!=data.shape[1]:raise ValueError(p)
    # Premultiplied values. Retain the separation between dark sidewall,
    # porcelain and specular nickel, including glints above the white level.
    out=np.maximum(.0,cv2.addWeighted(data[:,:,0],.989,data[:,:,3],.179,0.))
    return np.minimum(out,1.141)

def section(span,scale,j,i,cells,f):
    tile=expose(PATH,f)
    w=tile.shape[1]//cells
    patch=tile[j*w:j*w+w,i*w:i*w+w]
    # Resolve along the flat before subpixel registration. At 4K a die is
    # sampled at 2 x 2 per output pixel before the reconstruction filter.
    use=span*scale
    k=min(w,max(5,round(use)))
    if w!=k:patch=cv2.resize(patch,(k,k),interpolation=cv2.INTER_AREA)
    return patch

def project(n,S,aspect,s,c,box,spin):
    x,y=s['origin']
    x=(x+c.get('shift_x',.0))*S
    y=(y+c.get('shift_y',.0))*S
    L,T,R,B=box
    k=aspect*(S*c.get('size',1.))
    a=k*cos(spin);b=k*sin(spin)
    return a,b,x-.5-L,y-.5-T
def stamp(plate,n,z,f,S,c,span,cells,spin,box):
    j,i=divmod(n,cells)
    patch=section(span,S*c.get('size',1.),j,i,cells,f)
    w=patch.shape[0]
    a,b,x,y=project(n,S,span/w,z,c,box,spin)
    r=.5*(w-1)
    m=np.float32([[a,-b,x-r*(a-b)],[b,a,y-r*(a+b)]])
    a=cv2.warpAffine(patch,m,plate.shape[::-1],flags=cv2.INTER_CUBIC)
    np.clip(a,0.,1.17,out=a)
    # Peak density of a strip follows the lamp, not the time of the shot.
    return a*z['lamp']

def print_one(dst,n,f,S,c,mem,slit):
    size=c.get('size',1.);gain=c.get('amount',1.)
    if size<=.0001 or gain<=.0001:return
    f-=c.get('time_offset',0.)
    if f<1. or f>96.:return
    now,part=floor(f),f%1.
    note=info(PATH,now);q=note['items'][n]
    p=q['pressure']
    older=info(PATH,max(1,now-1))['items'][n]
    change=abs(p-older['pressure'])
    leave=p<older['pressure'] or f>60
    if part>.0001:change=max(change,abs(info(PATH,now+1)['items'][n]['pressure']-p))
    trail=mem.get('amount',1.)
    scan=slit.get('amount',1.)
    dt=mem.get('time_offset',.0)
    poses=[(now,q,1.-part,0)]
    if part>.0001:poses.append((now+1,info(PATH,now+1)['items'][n],part,0))
    if trail>.0001 and (change>.0001 or .0001<p<.9999 or (p<.001 and leave and f<90.)):
        for i,ev in enumerate([.462,.244,.112,.057] if leave else [.369,.191,.093],1):
            before=round(f-dt-i)
            if not 1<=before<=96:continue
            h=info(PATH,before)['items'][n]
            active=ease(.018,.462,abs(p-h['pressure']))
            if active>.001 and h['lamp']>.0001:
                poses.append((before,h,ev*active*trail,i))
    poses=[r for r in poses if r[1]['lamp']>.00001 and r[2]>.0001]
    if not poses:return
    spin=c.get('spin',0.)*pi/180
    span=note['span']
    xs=[v[1]['origin'][0]+c.get('shift_x',0.) for v in poses]
    ys=[v[1]['origin'][1]+c.get('shift_y',0.) for v in poses]
    r=span*size*.5*(abs(sin(spin))+abs(cos(spin)))+7.
    L=max(0,floor(S*(min(xs)-r)));R=min(dst.shape[1],ceil(S*(max(xs)+r)))
    T=max(0,floor(S*(min(ys)-r)));B=min(dst.shape[0],ceil(S*(max(ys)+r)))
    if L>=R or T>=B:return
    box=(L,T,R,B)
    plate=np.zeros((B-T,R-L),dtype='f')
    veil=np.zeros_like(plate)
    slow=ease(.0041,.263,change)
    rng=np.random.default_rng(611+n*157+now*631)
    for t,z,ev,i in poses:
        a=stamp(plate,n,z,t,S,c,span,note['tiles'],spin,box)
        if not i:plate+=a*ev;continue
        # Cross-grained silver on the older exposures. Timing and width
        # are independent of the gesture of the main lettering.
        strip=noise(rng,plate.shape,(1.13*S,21.6*S))
        shutter=.707+.271*np.sin((np.arange(T,B,dtype='f')[:,None]/S+.31*n)*(.669+.31*i))
        shutter=np.clip(shutter+strip*.22,.0,1.)
        veil+=ev*a*shutter
    if scan>.001 and slow>.001:
        # The slits cut at a grazing angle when the bed moves fastest.
        # They occupy only a fraction of the face and never the hold.
        cx,cy=q['origin'];cx+=c.get('shift_x',.0);cy+=c.get('shift_y',.0)
        v=(np.arange(T,B,dtype='f')[:,None]+.5)/S-cy
        u=(np.arange(L,R,dtype='f')[None,:]+.5)/S-cx
        d=-1 if leave else 1
        side=(-1 if 4<=n<=11 else 1)*d
        edge=side*u-.217*v+(p-.42)*102.
        scissor=np.exp(-((edge+8.)/26.)**2)
        teeth=np.exp(-((v+side*(29.-63.*p)-.097*u)/3.93)**2)
        # Sub-frame address chatter is restricted to the metal in motion.
        grain=noise(rng,plate.shape,(1.1*S,1.09*S))
        lines=noise(rng,plate.shape,(1.51*S,63.*S))
        shake=slow*scan*scissor*np.minimum(.997,.43+.67*teeth)
        jitter=np.float32((lines*2.6+.91*grain)*shake*S)
        y,x=np.ogrid[:B-T,:R-L]
        plate=cv2.remap(plate,x.astype('f')+jitter,y.astype('f')+jitter*.317,cv2.INTER_LINEAR)
        smear=teeth*plate
        smear=cv2.blur(smear,(max(1,round(S*23.*size)),1))
        plate+=slow*scan*(.562*smear+.151*teeth*plate)
        plate*=1.-.37*shake
    plate+=veil*np.maximum(.0,1.-plate)
    roi=dst[T:B,L:R]
    np.maximum(roi,plate*gain,out=roi)

def noise(rng,shape,sizes):
    a,b=shape
    n=rng.standard_normal((max(1,round(a/sizes[0])),max(1,round(b/sizes[1]))),dtype='f')
    return cv2.resize(n,(b,a),interpolation=cv2.INTER_LINEAR)
def print_letters(dst,S,f,c):
    for n in range(len(info(PATH,int(f))['items'])):
        print_one(dst,n,f,S,c.get(n,{}),c.get('memory',{}),c.get('scan',{}))
