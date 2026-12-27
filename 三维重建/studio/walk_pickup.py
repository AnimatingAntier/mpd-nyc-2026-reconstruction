"""02 • Three afterimages from the signal drums, in coordinates of their glass.
A tapped delay line reads hand-drawn strokes again at a different line rate.
All exposure times, opening widths and echo positions are editable; no source
frame is loaded by the effect.
"""
import numpy as np
import cv2
from walk_signal import gait, caution
# frame : left / right sample centres, vertical offset, height, slope, taps, flux
# Coordinates are in aperture widths, not output or sensor pixels.
SWEEP={
 0:{
  97:(.19,.34,.213,.699,-.13,3,.491),
  98:(.114,.369,.197,.707,-.164,4,.895),
  99:(-.299,.113,.202,.743,-.14,5,1.476),
 100:(-.324,.089,.199,.828,-.093,5,1.239),
 101:(-.433,-.023,.159,.856,-.094,5,1.232),
 102:(-.553,.003,.134,.899,-.032,6,1.084),
 103:(-.65,.061,.112,.94,-.041,6,.927),
 104:(-.781,.023,.112,.938,-.018,7,.796),
 105:(-.901,.022,.121,.933,-.014,8,.792),
 106:(-1.028,-.047,.142,.92,-.012,8,.751),
 107:(-.971,.016,.117,.922,-.029,8,.718),
 108:(-.773,.161,.103,.836,-.052,7,.849),
 109:(-.749,.096,.168,.708,-.069,7,.923),
 110:(-.538,.106,.216,.549,-.117,6,.753)},
 2:{
 104:(-.489,-.161,.017,.683,.131,4,.891),
 105:(-.469,-.061,-.024,.83,.111,5,1.679),
 106:(-.613,-.057,.012,.814,.149,6,1.141),
 107:(-.799,-.068,.046,.757,.193,6,1.318),
 108:(-.866,-.09,.124,.603,.163,6,1.284),
 109:(-.965,-.058,.201,.427,.097,6,1.291),
 110:(-1.01,-.086,.322,.326,.038,7,1.717)},
 -3:{
 105:(-.239,-.051,.024,.939,-.106,4,1.141),
 106:(-.394,-.099,.026,1.041,-.088,7,1.14),
 107:(-.547,-.076,.042,1.033,.016,8,1.238),
 108:(-.657,-.072,.033,1.017,-.12,9,1.457),
 109:(-.782,-.056,.037,1.056,-.129,6,1.439),
 110:(-.812,-.066,.044,1.04,-.096,6,1.339)}}
def plate(kind,t):
    q=np.zeros((256,256),np.uint8)
    def xy(p):return (round(256*(.5+p[0])),round(256*(.5-p[1])))
    for a,b,r in (gait(t) if kind=='stride' else caution()):
        cv2.line(q,xy(a),xy(b),255,max(1,round(484*r)),cv2.LINE_AA)
    return q.astype('f')/255.
def lines(rng,n,h,nearest=False):
    return cv2.resize(rng.standard_normal((n,1),dtype='f'),(1,h),interpolation=cv2.INTER_NEAREST if nearest else cv2.INTER_LINEAR)
def readout(y,d,f):
    j=d.get('lane',0)
    if j not in SWEEP or f not in SWEEP[j]:return
    gain=float(d['amount'])
    if gain<=.001:return
    a,b,level,h0,slope,n,flux=SWEEP[j][f]
    w=y.shape[1];h=y.shape[0]
    size=w*d['unit']*d['w']
    if size<5.:return
    u=d['u']*w;v=d['v']*h+size*level
    scale=float(d.get('sweep',1.));b=a+(b-a)*scale
    n=int(np.clip(round(n*.043/max(.012,d.get('pitch',.043))),2,22))
    left=u+size*a;right=u+size*b
    x0=max(0,int(min(left,right)-size*.632));x1=min(w,int(max(left,right)+size*.389))
    y0=max(0,int(v-.63*size));y1=min(h,int(v+.63*size))
    if x0>=x1 or y0>=y1:return
    region=y[y0:y1,x0:x1]
    H,W=region.shape
    rng=np.random.default_rng(int(d['seed'])*53+int(f))
    R=lines(rng,171,H,True);bent=lines(rng,23,H)
    yy,xx=np.float32(np.arange(H))[:,None]+y0,np.float32(np.arange(W))[None,:]+x0
    mid=.5*(left+right)
    row=(yy-v-slope*(xx-mid))/size
    offset=.0056*bent+.0019*R+.003*np.sin(yy*133./size+.62*f)
    hit=np.zeros_like(region);tail=hit.copy()
    for k,r in enumerate(np.linspace(0.,1.,n)):
        # Opening exposure is held slightly longer than the last tap.
        loc=r if d.get('direction',1.)>0 else 1.-r
        knot=left+loc*(right-left)
        dx=lines(rng,79,H)*.00341+lines(rng,12,H)*.0054
        wobble=(.0011+.007*(1.-loc)**2)*np.sin(yy*.41+f)*bent
        sx=(xx-knot)/size+dx+offset+wobble+.0036*bent*(j!=0)
        sy=row+h0*(.022*np.cos(loc*5.4+f)+.0046*lines(rng,31,H))
        if j==0:
            aspect=.758+.129*np.cos(loc*3.234+f*1.01)
            stretch=h0*(1.+.049*np.sin(k*3.13+f))
            t=93.14+2.71*np.cos(1.24*k+.34*f)
            value=.851*(1.019+.189*np.cos(k*4.71+f*.34))
        else:
            aspect=(.717 if j==2 else .881)*(1.+.143*np.cos(k*.87-f))
            stretch=h0*((1.161-.597*loc) if j==2 else (.973+.149*np.cos(k+f)))
            t=f
            value=((.792-.241*loc) if j==2 else .396)*(1.+.102*np.cos(k*2.83-f))
        shape=plate('stride' if j==0 or (j==-3 and k%3==1) else 'hold',t)
        g=cv2.remap(shape,np.float32((sx/aspect+.5)*255.),np.float32((sy/stretch+.5)*255.),
                    cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
        h1=value*g*(1.+.161*lines(rng,186,H,True))
        tail=np.maximum(tail,h1);hit+=h1
    # Saturation of a phosphor tap. Local low-frequency spill remains on the
    # glass while much finer white retraces break away to the left.
    streak=cv2.blur(tail,(max(1,round(size*.273)),1),borderType=cv2.BORDER_CONSTANT)
    screen=1.-np.exp(-hit*1.113)
    radial=np.clip((mid-xx)/size*2.+.596,.0,1.)
    length=size*(.124+.112*np.sin(f*1.433)**2)*radial
    trace=np.zeros_like(hit)
    for d0 in [.061,.211,.37,.634,.817,.97]:
        qx=xx-x0+length*d0*(1.+.371*R)+bent*(.009*size)
        qy=yy-y0+xx*0.
        trace=np.maximum(trace,cv2.remap(tail,np.float32(qx),np.float32(qy),cv2.INTER_LINEAR,
            borderMode=cv2.BORDER_CONSTANT)*(1.-.703*d0))
    linegate=np.clip(.077+.239*R,.0,1.01)*radial
    ghost=.898*screen+.271*streak+trace*linegate
    if j==-3:ghost=.868*ghost+.327*streak
    if j==0:
        ghost*=.887+.057*np.sin(2.43*xx/size+1.346*f)
        if f>106:ghost+=.278*np.clip(.261+R*.19,0.,1.)*streak
    if j==2:
        ghost+=.484*cv2.GaussianBlur(tail,(0,0),size*.033)
    idle=np.maximum(region,.0)
    region[:]=idle+(1.-np.minimum(idle,1.))*np.clip(ghost*(gain*flux),0.,.891)
