"""Depth-resolved scattering and line-shutter shear for the bridge.
Source data is the new Cycles luminance, Z, alpha and animated 3D FX markers.
"""
import math
import numpy as np
import cv2
from scipy.special import ndtr

def unit(x):return np.minimum(1.,np.maximum(0.,x))
def smooth(a,b,x):
    u=unit((x-a)/(b-a))
    return u*u*(3.-2.*u)

def haze(y,z,alpha,d):
    """Integrate a 3D Gaussian light volume up to the first surface.
    'depth' and 'unit' come from the animated Blender projector. Its transverse
    spread and longitudinal falloff are distances in model units, not pixels.
    The sky coverage of a fine strand remains subpixel after integration.
    """
    strength=d.get('amount',0.)
    if strength<.0001 or d['depth']<=0:return
    h,w=y.shape
    size=d.get('scale',1.)
    px=max(.1,d['unit']*size*w)
    u=d['u']*w;v=d['v']*h
    sx,sy=d['w']*px,d['h']*px
    a,b=max(0,round(u-sx*3.8)),min(w,round(u+sx*3.8))
    c,e=max(0,round(v-sy*3.8)),min(h,round(v+sy*3.8))
    if b<=a or e<=c:return
    pxs=((np.arange(a,b,dtype='f')+.5-u)/sx)[None,:]
    pys=((np.arange(c,e,dtype='f')+.5-v)/sy)[:,None]
    depth=z[c:e,a:b];al=alpha[c:e,a:b]
    # Z is a single pinhole sample in the Cycles multilayer image. For subpixel
    # coverage infer the nearby surface from the local depth minimum.
    width=2*max(1,round(w/1260.))+1
    near=cv2.erode(depth,np.ones((width,width),np.uint8))
    vis=np.where((al>.012)&(al<.988),np.minimum(depth,near+.076),depth)
    cut=ndtr((vis-d['depth'])/max(.011,size*d['reach']))
    integrated=1.-unit(al)*(1.-cut)
    if w>800:integrated=cv2.GaussianBlur(integrated,(0,0),w*.000192)
    bent=pxs+d.get('shear',0.)*pys
    # Along the river, light attenuates from a long strip at one side.
    # The smaller pool lights retain a circular cross section.
    trans=np.sqrt(.00091+bent*bent) if d.get('linear_source',0.) else .5*bent*bent
    f=np.exp(-trans-.5*pys*pys)*strength
    fog=1.-np.exp(-integrated*f)
    local=y[c:e,a:b]
    local+=(d.get('light',1.)-local)*fog
def slits(y,z,d,frame):
    """Line-delayed exposure tied to a moving 3D edge. The plate is entirely CG."""
    amt=d.get('amount',0.)
    if amt<=.0001:return
    h,w=y.shape;unit_px=d['unit']*w*d['scale']
    cx=d['u']*w;cy=d['v']*h;sw=d['w']*unit_px;sh=d['h']*unit_px
    a=max(0,round(cx-sw*1.77));b=min(w,round(cx+sw*1.77))
    c=max(0,round(cy-sh*1.13));e=min(h,round(cy+sh*1.13))
    if b<=a or e<=c:return
    py,px=np.mgrid[c:e,a:b].astype('f')
    x=(px-cx)/sw;v=(py-cy)/sh
    gate=smooth(1.52,.336,np.abs(x))*smooth(1.07,.78,np.abs(v))
    rng=np.random.default_rng(int(d.get('seed',408))+frame*319)
    if d.get('comb',0.):
        # Scan lines drift in short runs, with a different slit length per run.
        # They sample only the current rendered shot. Horizontal sampling is
        # independent of the render size so that UHD keeps three-pixel details.
        s=w/1920.
        rows=np.arange(c,e,dtype='f')/s
        pitch=d.get('pitch',2.83)
        rates=(rows/pitch+1.233*np.sin(rows*.032)+.496*np.sin(rows*.073+.129*frame))
        k=np.floor(rates).astype(int)
        noise=rng.random((max(12,k.max()+4),6),dtype='f')[k]
        js=2.*noise[:,0:1]-1.
        slip=np.sign(js)*np.abs(js)**1.21
        shift=sw*d.get('shift',.3)
        tmp=(py[:,0:1]/s)
        lag=(noise[:,1:2]-.5)*1.26*s
        ph=py+lag
        speed=slip+d.get('bias',.0)
        pull=cv2.remap(y,px+shift*speed,ph,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)
        spread=max(2,round(sw*d.get('drag',.229)))
        narrow=cv2.blur(pull,(spread,1))
        wide=cv2.blur(pull,(max(3,spread*3),1))
        line=noise[:,2:3]**2
        blur=narrow+(wide-narrow)*line
        intensity=.52+.36*np.abs(slip)
        shaped=pull+(blur-pull)*intensity
        # A dark comb at the grazing edge of a changing exposure.
        teeth=np.cos(tmp*math.pi/pitch+.63*np.sin(tmp*.158))
        level=(.128*teeth+.67*(noise[:,3:4]-.5))
        shade=d.get('comb',.5)*level
        shaped+=(np.minimum(shaped,.38)*shade)
        swing=.674+.274*noise[:,4:5]
        mask=smooth(1.304,.554,np.abs(x+(.18*js)))*smooth(1.063,.796,np.abs(v))
        near=1.
        if d.get('protect',0.)>0.:
            # Keep stays that run in front of the shutter, even across the mist.
            near=smooth(d['depth']-d['protect']-.85,d['depth']-d['protect'],z[c:e,a:b])
            mask*=cv2.GaussianBlur(near,(0,0),max(.31,.385*s))
        base=y[c:e,a:b]
        if d.get('edge_mix',0.)>0.:
            # Intermittent horizontal hold at either lip. The two banks
            # of clips sample independent shutters across the same glass.
            j0=noise[:,5:6]
            inward=.344+.518*j0
            out=1.319+.213*js
            step=np.abs(x-.119*speed)
            slit=smooth(inward,inward+.032,step)*smooth(out,out-.049,step)
            strip=base*(.246+.93*noise[:,1:2])+.142*pull+.094*wide
            shaped+=(strip-shaped)*(.53+.42*slit)*d['edge_mix']
            mask=(.239+.759*slit)*smooth(1.02,.78,np.abs(v))*smooth(1.61,1.426,np.abs(x))*near
            swing=1.
        base+=(shaped-base)*(mask*swing*amt)
        return
    rays=rng.standard_normal((e-c,1),dtype='f')
    row=np.arange(e-c,dtype='f')
    rays=cv2.GaussianBlur(rays,(1,7),max(.6,w/2741.))
    pitch=1.+.34*np.sin(.047*row+.18*frame)
    slip=rays*.759+cv2.GaussianBlur(rays,(1,21),3.7)*.721
    offset=(slip+d.get('bias',.071))*pitch[:,None]
    p=cv2.remap(y,px+offset*sw*d.get('shift',.344),py,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)
    shutter=cv2.blur(p,(max(2,round(sw*d.get('drag',.417))),1))
    base=y[c:e,a:b]
    comb=.58*shutter+.42*p
    base+=(comb-base)*(gate*amt)

def apply(y,z,alpha,info):
    for effect in info['fx']:
        kind=effect['fx_type']
        if kind=='river_air':haze(y,z,alpha,effect)
        elif kind=='line_delay':slits(y,z,effect,info['frame'])
        elif kind=='silver_spread':silver_spread(y,z,effect)
        elif kind=='near_focus':near_focus(y,z,effect)

def silver_spread(y,z,d):
    """Short-range optical glow from the shoulder of bright highlights.
    The metallic highlights remain part of the scene and track their fixtures.
    """
    h,w=y.shape
    s=w/1920.
    k=d.get('amount',0.)
    if k<=.0:return
    trigger=d.get('level',.428)
    src=np.maximum(0.,y-trigger)/(1.-trigger)
    psf=cv2.GaussianBlur(src,(0,0),s*d.get('radius',2.11))
    halo=cv2.GaussianBlur(src,(0,0),s*d.get('far',5.987))
    y+=np.maximum(0,1.-y*.864)*(psf+.39*halo)*k

def near_focus(y,z,d):
    """Additional shutter spread in the foreground focal plane.
    Resolve by depth. Avoid pulling the surrounding steel glints onto the pier.
    """
    amt=d.get('amount',0.)
    if amt<=.001:return
    h,w=y.shape
    pitch=w/1920.
    cx=d['u']*w;cy=d['v']*h
    r=d['unit']*w*d['scale']
    sx=d['w']*r;sy=d['h']*r
    a=max(0,round(cx-sx*1.516));b=min(w,round(cx+sx*1.516))
    c=max(0,round(cy-sy*1.537));e=min(h,round(cy+sy*1.537))
    if b<=a or e<=c:return
    ys=((np.arange(c,e,dtype='f')+.5-cy)/sy)[:,None]
    xs=((np.arange(a,b,dtype='f')+.5-cx)/sx)[None,:]
    depth=z[c:e,a:b]
    shape=smooth(d['reach']+.414,d['reach']-.111,np.abs(depth-d['depth']))
    target=y[c:e,a:b]
    xx=max(.048,d['radius']*pitch)
    yy=max(.047,d['stretch']*xx)
    weight=cv2.GaussianBlur(shape,(0,0),sigmaX=xx,sigmaY=yy)
    soft=cv2.GaussianBlur(shape*target,(0,0),sigmaX=xx,sigmaY=yy)/np.maximum(weight,.048)
    gate=smooth(1.367,.834,np.abs(xs))*smooth(1.226,.761,np.abs(ys))
    leak=d.get('bleed',0.)
    inner=weight*shape
    if leak>.001:
        # Defocus very fine wires by splitting the circle of confusion across
        # foreground and background contributions near silhouette edges.
        combined=cv2.GaussianBlur(target,(0,0),sigmaX=xx,sigmaY=yy)
        soft+=(combined-soft)*leak
        inner+=(np.maximum(weight,shape)-inner)*leak
    target+=(soft-target)*(inner*amt*gate)
