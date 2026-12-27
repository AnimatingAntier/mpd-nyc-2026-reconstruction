"""35 & 36. Shaft scatter from the 3D support, occlusion and CG radiance.
The negative and the rough print are separate, keyable exposure operations.
The two intermediate images used here are reduced light fields of this frame.
"""
import cv2
import numpy as np
from film import resize,blur,clip,smooth,mist,texture
from desk import lut

def metal_return(y,z,alpha,d,info):
    """Shutter-synchronous print gain, computed from actual silver surfaces.
    A local high pass on the moving fittings and falloff across the gate keep
    the air behind the vanes black. Lengths are expressed in rig units.
    """
    gain=d.get('return_gain',1.)*d.get('amount',1.)
    if gain<.0001:return
    h,w=y.shape;s=w/1920.
    u=d['u']*w;v=d['v']*h;k=d['unit']*w
    # Compensate the move into the centre of the drum. Occlusion is measured
    # before the narrow return is added to the aerial scattering below.
    phase=smooth(1144.,1159.,info['frame'])
    if k<=.01:return
    x=((np.arange(w,dtype='f')+.5-u)/k)[None,:]
    t=((np.arange(h,dtype='f')+.5-v)/k)[:,None]
    radius=np.sqrt(t*t+x*x)
    west=smooth(.091,-.361,x)
    face=clip(alpha)
    shell=smooth(.377,.815,radius)*(1.-smooth(1.261,3.36,radius))
    edge=blur(y,.81*s)
    spread=blur(y,3.47*s)
    foil=face*(.631+.369*smooth(.1,.71,y))
    # Shoulder of the brushed metal catches a travelling narrow light.
    ridge=(edge-spread)*(.867+.574*west)
    only=smooth(.19,.524,edge)*(1.-smooth(.65,1.,edge))
    add=(.203+.098*phase)*shell*west*only
    add+=np.maximum(.0,ridge)*(.191+.141*phase)
    add+=.329*np.maximum(0.,y-edge)
    # Small fittings seen in grazing light glint on the eastern side.
    spec=clip((edge-.049)*4.37)*smooth(.014,.131,edge-spread)
    fac=(1.-west)*smooth(.19,.782,radius)*(1.-smooth(2.77,4.21,radius))
    add+=fac*spec*(.319+.073*phase)
    add+=.137*(1.-west)*smooth(.034,.376,edge)*(1.-smooth(.141,.477,radius))
    iris=1.-smooth(.218,.457,radius)
    mid=smooth(.006,.137,edge)*(1.-smooth(.12,.376,edge))
    shade=(.096+.493*(1.-phase))*iris
    shade+=mid*(.147+.099*(1.-phase)+.177*(1.-west)*(1.-smooth(.427,1.279,radius)))
    shade+=west*smooth(1.979,3.169,radius)*(.096+.156*(1.-phase))*(1.-smooth(.598,.987,y))
    shade+=(1.-west)*.177*smooth(.089,.419,edge)*(1.-smooth(.381,.72,edge))*(1.-spec)
    haze=((1.-face)*smooth(.006,.057,y)*(1.-smooth(.076,.224,y)))
    spill=(.008*west-.011*(1.-west))*haze
    y+=gain*((1.-y)*foil*add-face*shade*y+spill)
    np.clip(y,0.,1.,out=y)

def shaft(y,z,alpha,d,info):
    if info['scene'].startswith('35'):metal_return(y,z,alpha,d,info)
    a=d.get('amount',1.)*d.get('spill',.11)
    if a<=.0001:return
    h,w=y.shape
    W=min(1366,w)
    H=round(W*h/w)
    u=d['u']*W;v=d['v']*H
    fg=resize(alpha,W,H,cv2.INTER_AREA)
    on=clip((resize(y,W,H,cv2.INTER_AREA)-d.get('threshold',.53))*2.71)
    # A very small catch can light a shaft but clear sky cannot.
    light=blur(on*fg,.68)
    yy,xx=np.mgrid[0:H,0:W].astype('f')
    rr=np.hypot(xx-u,yy-v)/W
    side=(1.-smooth(-.072,.021,(xx-u)/W))*(1.-smooth(.054,.245,np.abs((yy-v)/W)))
    field=light*.094
    scale=d.get('length',.571)
    for j in range(26):
        r=(j+1)/26.
        m=1./(1.+r*scale)
        mtx=np.float32([[m,0.,u*(1.-m)],[0.,m,v*(1.-m)]])
        field+=cv2.warpAffine(light,mtx,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP)*(1.-r*.653)*.097
    field=(field*1.051+blur(field,W*.00431)*.79)*side*smooth(.031,.104,rr)*(1.-smooth(.193,.314,rr))
    k=int(d.get('seed',56))
    noise=np.random.default_rng(644+k+info['frame']).standard_normal((H,W),dtype='f')
    shift=d.get('drift',.351)*info['frame']
    curl=texture(mist(k),xx*.451+1.731*shift,yy*.713+5.1*shift)
    field*=np.maximum(0.,1.+noise*d.get('grain',.311)+.841*curl)
    near=(d['depth']+.731)-z
    cover=1.-blur(alpha*smooth(-1.439,.37,near),w*.00057)*d.get('occlusion',.817)
    residue=resize(field,w,h)
    pool=blur(light,.051*W)*smooth(.0,.833,side)
    spread=1.19*blur(light,.00591*W)+.93*blur(light,.0121*W)
    y+=a*(1.-y)*(cover*(residue+resize(pool,w,h))+.86*resize(spread,w,h))

def curve(y,x,values):
    table=lut(tuple(x),tuple(values))
    return table[np.uint16(clip(y)*65535.+.5)]

def grain_plate(y,d,f):
    """A diffuse flash, a granular intermediate and an optically softened
    reversal. Weights are the three animated controls in the Blender scene.
    """
    amp=d.get('amount',1.)
    if amp<=.0001:return y
    h,w=y.shape
    g=np.random.default_rng(int(d.get('seed',1111))+f*43)
    a=d.get('veil',0.);b=d.get('fog',0.);c=d.get('crush',0.)
    out=y.copy()
    if a>.0001:
        roll=curve(y,(0,18,25,40,56,78,109,154,190,215,255),
                      (32,36,39,46,57,73,109,156,194,211,233))
        roll=roll*.414+blur(roll,w*d.get('radius',.00051))*.586
        out+=a*(roll-y)
    if b>.0001:
        v=curve(y,(0,106,120,130,140,154,178,200,255),
                  (34,98,123,135,144,156,177,195,209))
        v=.644*v+.356*blur(v,w*d.get('radius',.00083))
        small=resize(g.standard_normal((969,2087),dtype='f'),w,h,cv2.INTER_CUBIC)
        fleck=resize(g.standard_normal((311,693),dtype='f'),w,h)
        veil=resize(g.standard_normal((69,169),dtype='f'),w,h)
        tint=smooth(.277,.799,v)
        v+=(.0297*small+.0169*fleck+.0091*veil)*(1.-.613*tint)
        out+=b*(v-y)
    if c>.0001:
        # Halation in the positive precedes the clipping shoulder on the reversal.
        r=w*d.get('radius',.00163)
        neg=blur(y,.62*r)*.623+blur(y,2.91*r)*.377
        v=curve(neg,(0,88,126,148,165,183,196,207,218,255),
                    (153,158,165,175,183,191,198,202,206,211))
        dust=resize(g.standard_normal((193,433),dtype='f'),w,h,cv2.INTER_CUBIC)
        ripple=resize(g.standard_normal((681,1541),dtype='f'),w,h,cv2.INTER_CUBIC)
        v+=dust*.00562+ripple*.00191
        out+=c*(v-y)
    return y+np.float32(amp)*(out-y)
