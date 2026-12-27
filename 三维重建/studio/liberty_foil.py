"""Optical print for the two cast-copper cameras. The gate reads only the
linear Cycles artwork, antialiased coverage, camera depth and stage controls.
Pan/zoom streaks are applied before screen typography. No capture plates.
"""
import cv2,numpy as np
def sat(x):
    return np.clip(x,0.,1.)
def gate(x,a,b):
    r=sat((x-a)/(b-a));return r*r*(3.-2.*r)
def airbrush(a,s):
    if s<=.25:return a
    if s<=4.:return cv2.GaussianBlur(a,(0,0),s)
    h,w=a.shape
    size=(int(w/3.),int(h/3.))
    return cv2.resize(cv2.GaussianBlur(cv2.resize(a,size,interpolation=cv2.INTER_AREA),(0,0),s/3.),(w,h),interpolation=cv2.INTER_CUBIC)
def polish(y,z,alpha,d,info):
    a=d.get('amount',1.)
    if a<.0001:return
    f=info['frame'];h,w=y.shape;r=w/1920.
    dist=info['optics']['focus']
    close=dist<23.
    fg=airbrush(sat(alpha)*gate(z-dist,5.7,1.3)*gate(z-dist,-8.61,-6.46),.96*r)
    fg=sat(fg)
    # Small-scale relief and the broad local contrast of the wet cast.
    low=airbrush(y,1.14*r);broad=airbrush(y,7.83*r)
    band=y-low
    fine=low-broad
    strength=a*fg*gate(y,.002,.176)*(1.-gate(y,.71,.937))
    y+=strength*(np.clip(band,-.104,.115)*d['grind']+np.clip(fine,-.083,.093)*d['tonal']*.514)
    y+=a*np.clip(band,-.076,.086)*.113*(1.-fg)
    # Smooth toe under the far-facing side, and a narrow return from
    # the spectrally neutral white reflector.
    y+=a*fg*(.023 if close else .029)*gate(y,.093,.467)*gate(y,1.,.537)
    rng=np.random.default_rng(37563+f)
    grit=cv2.resize(rng.standard_normal((round(h*.624),round(w*.624)),dtype='float32'),(w,h),interpolation=cv2.INTER_CUBIC)
    grit+=rng.standard_normal((h,w),dtype='float32')*.513
    mag=(.0211 if close else .0233)*d['grain_metal']*fg+.0197*d['grain_air']*(1.-fg)
    y+=grit*mag*a*gate(y,.017,.31)*gate(y,.984,.661)
    width=d.get('radial',0.)
    if width>.0001:
        # Zoom shutter built from sub-exposures of this camera, before
        # moving to the first mechanical dial in the following shot.
        mid=(w*.481,h*.559);samples=13
        stack=np.zeros_like(y)
        for t in np.linspace(-.65,.42,samples):
            M=cv2.getRotationMatrix2D(mid,t*width*1.36,1.+width*t)
            stack+=cv2.warpAffine(y,M,(w,h),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)
        y+=a*.894*(stack/samples-y)
