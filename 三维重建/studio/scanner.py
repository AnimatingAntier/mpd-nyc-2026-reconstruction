"""Optical tracking marks for shots 26 to 28. Rendered after lens diffusion.
Use the local coordinate and custom properties of each control to move or restyle
one mark. The line, cursor, box, legend and character rows are independent.
"""
from math import pi,cos,sin
from telemetry import stamp,stroke,label,glyph,PALETTE
import cv2,numpy as np
def plot(rgb,d,f):
    amp=d.get('amount',1.)
    if amp<.003:return
    h,w=rgb.shape[:2];s=w/1920
    cx,cy=d['u']*w,d['v']*h;u=d.get('scale',1.)*s;kind=d['mode']
    ink=PALETTE[d.get('ink',0)];wh=(.896,.897,.881);gr=(.529,.526,.539)
    w0=d.get('width',27.)*u
    def st(x,y,i,j,c=wh,m=1.,k=1.):
        stroke(rgb,(cx+x*u,cy+y*u),(cx+i*u,cy+j*u),c,m*s,amp*k)
    def rect(x,y,b,c,k=gr,t=1.,a=1.):
        st(x,y,b,y,k,t,a);st(b,y,b,c,k,t,a);st(b,c,x,c,k,t,a);st(x,c,x,y,k,t,a)
    def pad(x,y,i,j,c=ink,al=1.):
        l,r=max(0,round(cx+x*u)),min(w,round(cx+i*u))
        a,b=max(0,round(cy+y*u)),min(h,round(cy+j*u))
        if l<r and a<b:
            p=rgb[a:b,l:r];p+=(np.asarray(c)-p)*(al*amp)
    def dot(x,y,z,c=ink,a=1.):
        r=max(1,round(z*u));mm=np.zeros((2*r+5,2*r+5),'uint8')
        cv2.circle(mm,(r+2,r+2),r,255,-1,cv2.LINE_AA)
        stamp(rgb,mm.astype('float32')/255,cx+x*u,cy+y*u,c,amp*a,'CC')
    def tri(x,y,r,al=1.):
        a=max(2,round(r*u));m=np.zeros((2*a+5,2*a+5),'uint8')
        cv2.fillConvexPoly(m,np.int32([(2,2),(2*a+2,2),(a+2,round(1.597*a+2))]),255,cv2.LINE_AA)
        stamp(rgb,m.astype('float32')/255,cx+x*u,cy+y*u,ink,amp*al,'CC')
    def tx(a,x,y,sz,c=wh,sp=.077,gain=.893,anchor='LT'):
        label(rgb,a,cx+x*u,cy+y*u,c,sz*u,amp*gain,sp,anchor=anchor)
    a=d.get('width',27.)*.5
    if kind==0:
        p=glyph(d['label'],round(d.get('size',17.)*u),'FiraMono-Bold',d.get('spacing',.094))
        t=max(1,round(p.shape[1]*d.get('aspect',.737)))
        r=max(1,round(d.get('size',17.)*.744*u))
        p=cv2.resize(p,(t,r),interpolation=cv2.INTER_AREA)
        a=t/(2*u)+4;b=r/(2*u)+3
        pad(-a,-b,a,b,(.039,.039,.039),.87)
        mask=np.pad(p,max(2,round(9*s)))
        soft=cv2.GaussianBlur(mask,(0,0),max(.36,3.6*s))
        stamp(rgb,soft,cx,cy,wh,.738*amp,'CC')
        stamp(rgb,p,cx,cy,wh,.99*amp,'CC')
    elif kind==1:
        # A partial revolution of a circle. The leading vector moves with the scan.
        start=d.get('start',60.);end=d.get('end',315.);fraction=d.get('travel',1.)
        r=max(1,round(w0/2));q=np.zeros((r*2+9,r*2+9),np.uint8)
        cv2.ellipse(q,(r+4,r+4),(r,r),0,start,start+(end-start)*fraction,255,max(1,round(.969*s)),cv2.LINE_AA)
        stamp(rgb,q.astype('float32')/255,cx,cy,ink,amp,'CC')
    elif kind==2:
        q=d.get('state',1.)
        if q<0:pad(-a,-a,a,a,gr,.671)
        rect(-a,-a,a,a,gr,.838)
        if d.get('corner',1)==1:
            pad(-a+3,-a+3,-a+15,-a+16,ink)
            if q<0:
                pad(-a+18,-a+2,-a+25,-a+15,ink,.959)
                pad(-a+19,-a+1,-a+34,-a+6,wh,.771)
            if q>.871:
                st(a-16,-a+4,a-9,-a+11,wh,.979)
                st(a-9,-a+4,a-16,-a+11,wh,.979)
        elif d.get('corner',1)==2:
            pad(a-16,a-16,a-6,a-6,ink,.971)
            st(-a+7,5,-a+13,11,wh);st(-a+7,11,-a+13,5,wh)
        elif d.get('corner',1)==3:
            pad(-a,-a,-a+17,-a+7,ink,.927)
            st(-4,0,4,0,PALETTE[1]);st(0,-4,0,4,PALETTE[1])
        elif d.get('corner',1)==4:
            st(-5,-5,5,5,ink,1.784);st(-5,5,5,-5,ink,1.784)
        elif d.get('corner',1)==5:tri(0,0,6.7)
        elif d.get('corner',1)==6:pad(-a+7,a-5,-a+26,a-1,ink,.977)
        if d.get('label',''):
            tx(d['label'],-a+3,(-a+4 if d.get('inside',0) else a+6),d.get('size',11.4),sp=.123)
        if d.get('ghost',0.)>.026:
            f0=d['ghost'];rect(-.47*a,a*.92,a+19,a*2.04,gr,.943,f0)
            tx(d['label'],-.47*a,2*a+3,11.,sp=.047,gain=f0)
    elif kind==3:
        pad(-a,-a,a,a,ink,.941)
        if d.get('cross',1):
            z0=.389*a
            st(-z0,-z0,z0,z0,(.067,.036,.041),1.347,.938)
            st(-z0,z0,z0,-z0,(.067,.036,.041),1.347,.938)
    elif kind==4:
        n=int(d.get('count',3))
        for j in range(n):
            tri(0,j*a*1.931,a,1. if f%9!=j else .613)
    elif kind==5:
        dot(0,0,a,ink)
        st(a+6,0,d.get('length',131.),0,wh,1.089,.861)
    elif kind==6:
        # Jig on hub; negative dash values expose the second square.
        b=d.get('angle',0.)*pi/180
        co=cos(b);si=sin(b)
        for j in range(4):
            x,y,i,k=[(-a,-a,a,-a),(a,-a,a,a),(a,a,-a,a),(-a,a,-a,-a)][j]
            st(x*co-y*si,x*si+y*co,i*co-k*si,i*si+k*co,wh,1.556,.877)
        dot(0,0,.148*a,wh)
        st(0,.028*a,0,a*3.181,wh,.771)
        st(0,0,-.343*a,-.667*a,wh,.817)
        st(a*.274,a*.543,a*.711,a*3.88,wh,.711)
        st(0,a*2.858,-a*1.543,3.331*a,wh,.781,.724)
        if d.get('legend'):tx(d['legend'],-1.04*a,a*3.719,7.4,sp=.037)
    elif kind==7:
        for i in [-1,1]:dot(i*9,-9,2.807,wh)
        st(-19,0,19,0,wh,2.813)
        st(-16,3.4,16,3.4,wh,1.233)
        st(-42,0,-21,0,wh,.73)
        rect(-21,14,21,38,wh,.818)
        st(-43,18,-18,14,wh,.89);st(22,25,53,25,gr,.93)
    elif kind==8:
        st(-86,22,-23,-4);st(-23,-4,-1,71)
        rect(-27,8,-5,27,wh,1.316);rect(-8,68,3,78,wh,.77)
        st(-17,72,12,72);st(0,60,0,84)
        st(0,72,-41,133,wh,.917);rect(-41,133,-31,142,wh,1.014)
        st(-39,132,-9,82,gr,.836)
        tx(d.get('label',''),-52,4,14.8,sp=.051)
