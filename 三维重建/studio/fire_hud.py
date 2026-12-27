"""05 • Split-focus reticle printer. Layout in lens units; all origins in 3D.
The relay colours, wording, terminal strokes and circuit lengths are independent.
"""
from math import cos,sin,pi,hypot
import numpy as np
import cv2
from telemetry import glyph,stamp,stroke

PAPER=(.899,.898,.898)
GLASS=(.753,.764,.772)
CARBON=(.039,.034,.041)
POS=(.712,.361,.407)
MINT=(.458,.874,.629)
AQUA=(.161,.558,.593)
HOLD=(.851,.817,.842)

def origin(d):return d['u']*1920+d.get('dx',0.),d['v']*867+d.get('dy',0.)

def link(rgb,d,nodes,master):
    h,w=rgb.shape[:2];s=w/1920.
    a=nodes.get(d['src']);b=nodes.get(d['dest'])
    # Selector links may be repointed in a .blend or via the FX overrides.
    x,y=origin(a) if a is not None else origin(d)
    u,v=origin(b) if b is not None else (d['bu']*1920,d['bv']*867)
    dx,dy=u-x,v-y;t=d['travel']
    if d['src']=='mezz':x,y,u,v=u,v,x,y;dx=-dx;dy=-dy
    amp=d['amount']*master
    stroke(rgb,(x*s,y*s),((x+t*dx)*s,(y+t*dy)*s),GLASS,d['width']*s*.989,.823*amp)
    if not d.get('arrow') or not d.get('flash'):return
    z=d.get('dial',.5)
    cx,cy=x+dx*z,y+dy*z
    l=hypot(dx,dy)
    unit=(12.9 if d['dest']=='cam44' else 16.5)/max(1.,l)
    mx,my=dx*unit,dy*unit
    for j in (-1.,1.):
        p=((cx+.134*mx)*s,(cy+.134*my)*s)
        q=((cx-.77*mx+.568*j*my)*s,(cy-.77*my-.568*j*mx)*s)
        stroke(rgb,p,q,MINT,s*1.227,.871*amp)
    stroke(rgb,((cx-.393*mx)*s,(cy-.393*my)*s),((cx+.234*mx)*s,(cy+.234*my)*s),MINT,s*1.191,amp*.91)

class Field:
    """Oversampled local window. All dimensions measured before diffusion."""
    def __init__(self,rgb,d,master,focus):
        x,y=origin(d);h,w=rgb.shape[:2]
        self.d=d;self.amp=d.get('amount',1.)*master*d.get('display',1.)
        self.role=r=d['role'];self.s=w/1920.
        self.size=max(.01,d.get('size',1.)*d.get('scale',1.))
        extent=61 if r.startswith(('tick','rear')) else (114 if r in ('stair','danger','cam44') else 81)
        e=extent*self.size+6.
        self.l=l=max(0,int((x-e)*self.s));self.a=a=max(0,int((y-e)*self.s))
        self.r=b=min(w,int((x+e)*self.s+1.));self.b=c=min(h,int((y+e)*self.s+1.))
        if l>=b or a>=c:self.amp=0.;return
        self.f=focus
        self.dest=rgb[a:c,l:b];self.ss=max(2,round(3.3/self.s))
        self.k=self.ss*self.s*self.size
        self.x=(x*self.s-l)*self.ss;self.y=(y*self.s-a)*self.ss
        self.m=np.zeros(((c-a)*self.ss,(b-l)*self.ss,4),np.float32)
        self.pen=d.get('weight',1.)*(1. if r.startswith(('tick','rear')) else .845)
    def pt(self,x,y):
        return (round(8*(self.x+self.k*x)),round(8*(self.y+self.k*y)))
    def ink(self,color,alpha):
        a=float(min(1.,max(0.,alpha)))
        return tuple(float(c*a) for c in color)+(a,)
    def line(self,x,y,u,v,c=GLASS,w=.86,a=1.):
        if a<=0:return
        ww=w*self.pen*self.k;n=max(1,round(ww-.55))
        cv2.line(self.m,self.pt(x,y),self.pt(u,v),self.ink(c,a*min(1.,ww/(n+.41))),n,cv2.LINE_8,3)
    def fill(self,x,y,u,v,c,a=1.):
        if a<=0:return
        cv2.rectangle(self.m,self.pt(x,y),self.pt(u,v),self.ink(c,a),-1,cv2.LINE_8,3)
    def rect(self,x,y,r,c=GLASS,a=1.,w=.929):
        if a<=0:return
        for u,v,p,q in [(-r,-r,r,-r),(r,-r,r,r),(r,r,-r,r),(-r,r,-r,-r)]:
            self.line(x+u,y+v,x+p,y+q,c,w,a)
    def cross(self,x,y,r,c,a=1.,theta=0.,t=1.49):
        if a<=0:return
        for j in (0.,.5):
            phi=(theta/180.+j)*pi
            dx=r*cos(phi);dy=r*sin(phi)
            self.line(x-dx,y-dy,x+dx,y+dy,c,t,a)
    def letters(self,name,u,v,px=12.7,a=1.,sp=.031,slip=0,center=False,weight=.241):
        if not name or a<=0:return
        mask=glyph(name,round(px*self.k,1),'FiraMono-Bold',sp,round(self.k*weight*3))
        if self.role=='stair':mask=cv2.resize(mask,(max(1,round(.861*mask.shape[1])),mask.shape[0]),interpolation=cv2.INTER_AREA)
        if slip:
            # A few short bands are read out on the preceding scan.
            mask=np.pad(mask,((0,0),(round(15*self.k),round(9*self.k))))
            l=np.arange(mask.shape[0])/self.k
            for j,(lo,hi,dx) in enumerate([(1.03,2.47,-3.9),(3.21,4.66,-8.6),(6.01,7.12,3.97),(8.41,8.98,-6.2)]):
                t=(l>lo)&(l<hi)
                mask[t]=np.roll(mask[t],round(dx*self.k*slip),axis=1)
            u-=15.
        stamp(self.m,mask,self.x+u*self.k,self.y+v*self.k,(*PAPER,1.),a,'CT' if center else 'LT')
    def print(self):
        if self.amp<=.001:return
        z=self.dest;h,w=z.shape[:2]
        sig=max(.15,self.k*self.f)
        m=cv2.GaussianBlur(self.m,(0,0),sig)
        m=cv2.resize(m,(w,h),interpolation=cv2.INTER_AREA)
        scatter=cv2.GaussianBlur(m[:,:,:3],(0,0),max(.34,2.39*self.s))
        z+=self.amp*(m[:,:,:3]-m[:,:,3:]*z+.107*scatter*(1.-z))
    def draw(self):
        d=self.d;k=d['role'];n=round(d.get('letters',0));f=d.get('text','')
        p=d.get('dial',0.);r=d.get('width',35.)*.5
        if k.startswith(('rear','tick')):
            side=d['side'];text=f[:n]
            if f=='st.01' and n==4:text='st.0  1'
            self.line(-3,0,3,0,POS,2.38,.881)
            if text:self.letters(text,8 if side>0 else -42,-4.66,10.71,.762,.064,weight=.113)
        elif k=='stair':
            a=AQUA if d.get('tone',1)>2 else POS
            shade=d['shade']
            if shade:self.fill(-r,-r,r,r,(.637,.625,.633),.46*shade)
            if 0.<shade<1.:self.fill(0.,-r,r,0.,(.756,.752,.748),.524)
            self.rect(0.,0.,r,GLASS,.851*d['box'],.965)
            self.cross(0.,0.,5.76,a,d['mark'],p*.54,1.67)
            if d['left']:self.fill(-r-2.35,-r-2.35,-r+2.35,-r+2.35,a)
            if d['right']:self.fill(r-2.35,-r-2.35,r+2.35,-r+2.35,a)
            t=d['chip'];cx=10.-r;cy=r-9.2
            if t:
                b=7.2*t;self.fill(cx-b,cy-b,cx+b,cy+b,a,.939)
                self.cross(cx,cy,5.17*t,CARBON if a==AQUA else PAPER,.92*t,(p if n!=4 or p>12. else 43.),1.43)
            if d['dash']:
                m=-r+23.5;v=r-9.33
                self.line(m,v,m+d['dash']*27.27,v,a,2.76,.873)
                if d['dash']>.6:self.line(m,v+4.38,m+d['dash']*27.47,v+4.38,a,2.23,.953)
            if n:
                bits=f.split('|')
                words=[('ST  A',), (bits[0],'H E'), (*bits[:2],'AP R'),tuple(bits)][min(3,n-1)]
                for i,t in enumerate(words):
                    self.letters(t,3.86-r,r+5.86+15.29*i,13.67+.125*(r-27),.918,.069,weight=.163)
        elif k=='mezz':
            self.rect(0.,0.,r,GLASS,.812*d['box'])
            self.cross(0.,0.,4.66,POS,.937,p*.33,1.61)
            if d['chip']>0.:
                amp=d['chip'];c=r-6.8
                self.fill(c-4.66,c-4.66,c+4.66,c+4.66,POS,amp)
                self.cross(c,c,3.77,PAPER,.55*amp,p,1.08)
                self.line(2.,r+4.7,17.,r+4.7,POS,2.2,.817*amp)
                for x in (-r,r):self.fill(x-1.54,-r-1.54,x+1.54,-r+1.54,POS,.947)
            if n:self.letters(f[:n],-r-1.34,r+2.,11.04,.95,.09,weight=.138)
        elif k=='subway':
            self.rect(0.,0.,r,GLASS,.76*d['box'])
            self.fill(r-1.47,-r-1.47,r+1.47,-r+1.47,POS,.9)
            self.fill(r-6.1,r-5.97,r-.79,r-.65,POS,.84*d['box'])
            if n:
                bits=f.split('|')
                for i,t in enumerate((('S  W',),('SUBWA Y',),(bits[0],'_ST.'),tuple(bits))[n-1]):
                    self.letters(t,2.,-r-20+i*9.1,8.19,.893,.04,center=True,weight=.128)
        elif k=='low':
            self.rect(0.,0.,r,GLASS,.801*d['box'])
            self.cross(1.,0.,3.73,POS,.91*d['mark'],p,1.41)
            self.line(-r,0.36+r+3.,2.,r+3.36,POS,2.11,.869)
            if n>1:
                for j in range(2):self.line(2.-r,r-5.93+3.*j,(-2.1 if not j else 2.78),r-5.93+3.*j,POS,1.25,.92)
            if n:self.letters(f[:n],3.,r+1.06,9.37,.96,.061,weight=.16)
        elif k in ('cam22','cam44','danger','seal'):
            self.camera(k,n,r,p,f)

    def camera(self,k,n,r,p,f):
        d=self.d;front=k=='danger';seal=k=='seal'
        tone=HOLD if d.get('paper') else MINT
        self.rect(0.,0.,r,PAPER if seal else GLASS,.886*d['box'],.977)
        if front and d.get('tag',0.):
            strength=d['tag']
            self.letters('2',-r+4.46,-r+1.,9.64,strength,.04,weight=.169)
            self.line(r+2.51,-r+7.,r+9.3,-r+7.,GLASS,.76,strength*.773)
            self.line(-r-3.,-r+11.,-r+24.,-r+11.,GLASS,.622,strength*.77)
        if d.get('spot'):
            u,v=(-r-1.31,-r-.84) if front else (.746*r,-r-8.)
            a=[self.pt(u-4.61,v-4.32),self.pt(u+4.68,v-1.46),self.pt(u-.34,v+4.02)]
            if front:
                radius=max(.3,d.get('point_size',1.)*4.185)
                ci=(round(self.x+u*self.k),round(self.y+v*self.k))
                cv2.circle(self.m,ci,round(radius*self.k),self.ink(MINT,.85),-1)
                a=[self.pt(u-.5,v-5.),self.pt(u-4.18,v+1.76),self.pt(u+3.77,v+2.73)]
            cv2.fillConvexPoly(self.m,np.int32(a),self.ink((.43,.94,.806),.94),cv2.LINE_8,3)
        gain=d.get('tint',1.)*d.get('mark',1.)
        if gain>0.:
            t=r*(.44 if front else (.447 if seal else .407 if k=='cam22' else .462))
            a=.964 if front or seal else .896
            self.fill(-t,-t,t,t,tone,a*gain)
            cross=d.get('cross',1.)
            if cross>.28:
                self.cross(0.,0.,t*(.591 if front else .687),CARBON,cross*gain,p,2.15 if not front else 2.17)
        if front and d.get('target',0.):
            # Expose this hairline over the luminous square. The corner
            # relay stays on when the square briefly loses its charge.
            base=self.m
            self.m=np.zeros_like(base)
            self.cross(0.,0.,r*.239,PAPER,d['target'],47.,1.761)
            self.m+=base*(1.-self.m[:,:,3:])
        if not n or not f:return
        bits=f.split('|')
        if front:
            words=[('D  R',),('DNGR','H G '),('DNGR','HIG H'),(bits[0],bits[1],'D  T'),tuple(bits)][n-1]
            for i,t in enumerate(words):
                self.letters(t,2.-r,r+5.1+i*18.04,14.19+min(1.2,(r-24.)*.158),.96,.093,
                     (.691 if i==1 else 1.)*d.get('fault',0),weight=.161)
        else:
            words=[('C A',),('CAM_SU R',),(bits[0],bits[1][:4]),tuple(bits)][n-1]
            for i,t in enumerate(words):
                self.letters(t,(-12.38 if k=='cam22' else -26.15),r+5.71+(4.01 if k=='cam22' else 0.)+15.58*i,
                             (12.36 if k=='cam22' else 13.46),.862,.05,weight=.156)

def draw(rgb,info,gate):
    lights=gate.get('readouts',1.)*gate.get('amount',1.)
    nodes={d['role']:d for d in info['fx'] if d['fx_type']=='fire_scope'}
    for d in info['fx']:
        if d['fx_type']=='fire_link' and d['amount']>.001:link(rgb,d,nodes,lights*gate.get('links',1.))
    for name,d in nodes.items():
        if d.get('amount',1.)<=.001:continue
        bit=Field(rgb,d,lights,gate.get('readout_focus',.82) if name!='danger' else .851)
        if bit.amp>.001:
            bit.draw()
            bit.print()
    return rgb
