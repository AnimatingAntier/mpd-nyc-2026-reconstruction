"""Shutter-sampled optical line pass. Rebuilt from the animated Blender splines.
All light is made from geometry or kernels. No plates or feedback buffers.
"""
from math import exp
import numpy as np
import cv2

def raster(dst,paths,offset,width,amount,style,filled,falloff):
    if not paths or amount<=1.e-5:return
    h,w=dst.shape;k=w/1920.
    paths=[np.asarray(p,np.float32)*np.float32(k)+offset for p in paths]
    allpts=np.concatenate(paths)
    # Isolated oversampled tiles keep a one-pixel glint smooth on diagonal travel.
    pad=4.+width*k
    x0,y0=np.maximum(0,np.floor(allpts.min(0)-pad)).astype(int)
    x1,y1=np.minimum([w,h],np.ceil(allpts.max(0)+pad)).astype(int)
    if x1<=x0 or y1<=y0:return
    ss=3 if (x1-x0)*(y1-y0)<1_200_000 else 2
    ww=(x1-x0)*ss;hh=(y1-y0)*ss
    m=np.zeros((hh,ww),np.uint8)
    width=max(.01,width*k*ss)
    thick=max(1,round(width-.64))
    if thick==1 and width>=2.4:thick=2
    def burn(p,t):
        cv2.polylines(m,[p],False,255,t,cv2.LINE_AA,shift=5)
    for path in paths:
        pts=np.rint(32.*((path-[x0,y0])*ss-.5)).astype(np.int32)
        if filled:cv2.fillPoly(m,[pts],255,cv2.LINE_AA,shift=5)
        else:burn(pts,thick)
    if not filled:amount*=min(1.,width/(1.24 if thick==1 else thick+.43))
    m=cv2.resize(m,(x1-x0,y1-y0),interpolation=cv2.INTER_AREA).astype(np.float32)
    m*=float(amount/255.)
    if falloff:
        y=np.linspace(0.,1.,m.shape[0],dtype=np.float32)[:,None]
        m*=np.maximum(0.,1.-abs(falloff)*(y if falloff>0 else 1.-y)**1.21)
    if style=='glint' and width>2.:
        m*=.995+.042*np.sin(np.arange(y0,y1,dtype=np.float32)[:,None]*4.33/max(.1,k)+x0)
    if style=='foil':
        i=np.arange(x1-x0,dtype='f')[None,:]/max(.1,k)
        j=np.arange(y1-y0,dtype='f')[:,None]/max(.1,k)
        m*=.987+.035*np.sin(.976*i-.618*j)+.033*np.cos(.26*i+.413*j)
    if style=='lathe':
        # Fine longitudinal milling breaks at a few grooves on each arc.
        # Use output-independent design pitch, fixed to the glint.
        u=np.arange(x1-x0,dtype='f')[None,:]/max(.1,k)
        v=np.arange(y1-y0,dtype='f')[:,None]/max(.1,k)
        roll=.94+.105*np.sin(.304*u+.61*v)+.093*np.sin(.715*u-.22*v)+.073*np.cos(3.41*v+.273*u)
        m*=roll
    out=dst[y0:y1,x0:x1]
    np.maximum(out,m,out=out)

def bake(shape,info,channel='silver',strength=1.,delay=1.):
    dst=np.zeros(shape,np.float32);seen=False
    bank=next((d for d in info['fx'] if d['fx_type']=='time_gate'),{})
    span=int(round(bank.get('echo_span',8.)))
    speed=max(.03,float(bank.get('echo_decay',1.)))
    delay*=float(bank.get('echo_gain',1.))
    for d in info['fx']:
        if d['fx_type']!='pen_trace' or d.get('channel','silver')!=channel:continue
        for lag,energy,size,paths in d.get('exposures',()):
            if lag>min(span,int(d['memory'])):continue
            if lag:
                energy*=d['fade']*d['loss']**((lag-1)*speed)*delay
                size*=d.get('ghost_width',.953)
            else:
                energy=d['amount'];size=d['line_weight']
            a=energy*strength*d.get('gain',1.)
            if a<.0005:continue
            du=(d['u']-d['gate_u']+d.get('dx',0.)/1920.)*shape[1]
            dv=(d['v']-d['gate_v']+d.get('dy',0.)/867.)*shape[0]
            raster(dst,paths,np.array([du,dv],np.float32),size*d.get('weight',1.),a,
                   d.get('style','line'),d.get('filled',False),d.get('falloff',0.))
            seen=True
    return dst if seen else None

def expose(y,info,channel='silver',strength=1.,delay=1.,halo=1.,focus=.53,peak=.949):
    a=bake(y.shape,info,channel,strength,delay)
    if a is None:return y
    k=y.shape[1]/1920.
    if focus*k>.17:a=cv2.GaussianBlur(a,(0,0),max(.19,focus*k))
    b=cv2.resize(a,(800,361),interpolation=cv2.INTER_AREA)
    def g(sig):return cv2.GaussianBlur(b,(0,0),sig)
    mist=.125*g(1.21)+.172*g(4.53)+.16*g(10.7)
    y+=np.maximum(0.,peak-y)*np.minimum(a,1.)
    y+=(1.-y)*cv2.resize(mist,(y.shape[1],y.shape[0]))*halo
    return np.clip(y,0.,1.,out=y)
