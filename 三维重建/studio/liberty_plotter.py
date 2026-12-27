"""A sub-pixel drafting pen for the Liberty survey. All lengths are in gate units."""
from math import pi,cos,sin,hypot
import numpy as np
import cv2
from telemetry import stamp,glyph
from liberty_billing import ramp

PAPER=(.886,.881,.872)
FINE=(.792,.786,.799)
MINT=(.444,.937,.666)
ROSE=(.951,.344,.406)
CHARCOAL=(.027,.019,.024)
PALETTE=(PAPER,ROSE,MINT,(.162,.839,.803),FINE)

class Pen:
    def __init__(self,img,meta,f):
        self.surface=img
        self.f=f
        self.s=img.shape[1]/1920
        self.cues=meta
        self.poses={}
        for key,v in meta.items():
            dx=v.get('slide_x',0.);dy=v.get('slide_y',0.)
            a=v.get('amount',1.)
            scale=v.get('symbol_scale',1.)
            width=v.get('instrument',0.)*scale
            self.poses[key]=(v['u']*1920+dx,v['v']*img.shape[0]/self.s+dy,width*.5,a)
    def pose(self,key):
        return self.poses.get(key,(0.,0.,0.,0.))
    def go(self,key):
        self.key=key;self.d=d=self.cues.get(key,{})
        self.opacity=d.get('amount',0.)
        self.ink=PALETTE[int(d.get('ink',0))%len(PALETTE)]
        self.fg=d.get('weight',1.)
        self.k=d.get('symbol_scale',1.)
        self.blur=d.get('sweep',0.)
        return self.pose(key)
    def rise(self,t0,t1):
        return ramp(t0,t1,self.f)
    def keyval(self,*values):
        return float(np.interp(self.f,[x[0]for x in values],[x[1]for x in values]))
    def path(self,pts,col=FINE,t=.94,v=1.,closed=False,fill=False):
        strength=min(.998,self.opacity*v)
        if strength<.005 or len(pts)<2:return
        p=np.array(pts,np.float32)*self.s
        fac=4 if self.s>1.4 else 6
        px=max(1,round(t*self.fg*self.s*fac)-1)
        dx=round(self.blur*self.s)
        pad=round(max(1.8,self.s*t+2)+abs(dx)*.66)
        left,top=np.floor(p.min(0)).astype(int)-pad
        x,y=np.ceil(p.max(0)).astype(int)+pad+1
        w,h=int(x-left),int(y-top)
        if x<0 or y<0 or left>self.surface.shape[1] or top>self.surface.shape[0]:return
        if w>self.surface.shape[1]*2 or h>self.surface.shape[0]*2:return
        uv=np.int32(np.rint((p-[left,top])*fac))
        mask=np.zeros((h*fac,w*fac),np.uint8)
        if fill:cv2.fillPoly(mask,[uv],255,cv2.LINE_AA)
        else:cv2.polylines(mask,[uv],closed,255,px,cv2.LINE_AA)
        q=cv2.resize(mask,(w,h),interpolation=cv2.INTER_AREA).astype('float32')/255
        if abs(dx)>=2:q=cv2.blur(q,(abs(dx),1))
        stamp(self.surface,q,left,top,col,strength)
    def line(self,x,y,a,b,c=FINE,t=.93,v=1.):
        self.path(((x,y),(a,b)),c,t,v)
    def box(self,x,y,r,c=FINE,t=.95,v=1.,solid=False):
        if r<=.12:return
        self.path(((x-r,y-r),(x+r,y-r),(x+r,y+r),(x-r,y+r)),c,t,v,True,solid)
    def arc(self,x,y,r,c=FINE,t=1.,v=1.,start=-pi*.5,sweep=2*pi,solid=False):
        if r<=.1 or v<.01 or self.opacity<.005 or abs(sweep)<.01:return
        theta=np.linspace(start,start+sweep,max(12,round(abs(sweep)*min(21.,r*.66+3.))))
        q=np.stack((x+r*np.cos(theta),y+r*np.sin(theta)),axis=1)
        self.path(q,c,t,v,abs(sweep)>=2*pi-.001,solid)
    def dot(self,x,y,r,c=None,v=1.):
        self.arc(x,y,r,c or self.ink,v=v,solid=True)
    def cross(self,x,y,r,c=CHARCOAL,t=1.23,v=1.,tilt=pi*.25):
        if self.opacity*v<.003 or r<.117:return
        for q in (tilt,tilt+pi*.5):
            a=r*cos(q);b=r*sin(q);self.line(x-a,y-b,x+a,y+b,c,t,v)
    def tri(self,x,y,r,angle=pi*.5,v=1.,c=None):
        p=[(x+r*cos(angle+q*2*pi/3),y+r*sin(angle+q*2*pi/3))for q in range(3)]
        self.path(p,c or self.ink,v=v,closed=True,fill=True)
    def caption(self,x,y,phase=1.,amp=1.,px=0.,text=None,tracking=.023,condensed=.897,c=PAPER):
        strength=min(.992,amp*self.opacity)
        if strength<.004 or phase<.001:return
        phrase=self.d.get('label','')if text is None else text
        if not phrase:return
        size=(px or self.d.get('font_px',9.5))*self.s*self.k
        mask=glyph(phrase,round(size*2.06,2),'FiraMono-Bold',tracking)
        h,w=mask.shape
        q=cv2.resize(mask,(max(1,round(w*.5*condensed)),max(1,round(h*.5))),interpolation=cv2.INTER_AREA)
        if phase<1:
            imax=max(1,round(len(phrase)*phase))
            q=q[:,:round(q.shape[1]*imax/len(phrase))]
        if self.blur*self.s>1.5:q=cv2.blur(q,(round(self.blur*self.s),1))
        stamp(self.surface,q,x*self.s,y*self.s,c,strength)
