"""Camera-space typography and telemetry. Each symbol has its own Empty in Blender."""
from pathlib import Path
from functools import lru_cache
import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
from math import sin,cos,pi
ROOT=Path(__file__).resolve().parents[1]
PALETTE=[(.864,.865,.884),(.931,.269,.398),(.329,.894,.549),(.18,.718,.729),(.57,.558,.539)]
@lru_cache(64)
def face(font,px):
    return ImageFont.truetype(str(ROOT/'assets'/'fonts'/(font+'.otf')),px)
@lru_cache(1536)
def glyph(t,px,name='FiraMono-Bold',tracking=.0,stroke=0):
    siz=max(5,round(px*3))
    font=face(name,siz);sp=tracking*siz
    if not t:return np.zeros((1,1),np.float32)
    wh=font.getbbox(t)
    w,h=round(wh[2]-wh[0]+(len(t)-1)*sp+4+stroke*2),round(wh[3]-wh[1]+4+stroke*2)
    mask=Image.new('L',(max(w,1),max(h,1)));d=ImageDraw.Draw(mask);x=2+stroke-wh[0]
    if not tracking:d.text((x,2+stroke-wh[1]),t,font=font,fill=255,stroke_width=stroke)
    else:
        for ch in t:
            d.text((x,2+stroke-wh[1]),ch,font=font,fill=255,stroke_width=stroke)
            x+=font.getlength(ch)+sp
    return cv2.resize(np.asarray(mask),(max(1,round(w/3)),max(1,round(h/3))),interpolation=cv2.INTER_AREA).astype(np.float32)/255
def stamp(rgb,mask,x,y,color,alpha=1.,anchor='LT'):
    h,w=rgb.shape[:2];mh,mw=mask.shape
    i=round(x-mw*[0,.5,1.]['LCR'.index(anchor[0])]); j=round(y-mh*[0,.5,1.]['TCB'.index(anchor[1])])
    l,r=max(0,i),min(w,i+mw);a,b=max(j,0),min(h,j+mh)
    if r<=l or b<=a or alpha<=0:return
    U=rgb[a:b,l:r];att=mask[a-j:b-j,l-i:r-i,None]*alpha
    U+=(np.float32(color)-U)*att
def label(rgb,t,x,y,c,px=12,amp=1.,tracking=.03,font='FiraMono-Bold',anchor='LT',stroke=0):
    stamp(rgb,glyph(t,round(px,2),font,tracking,stroke),x,y,c,amp,anchor)
def stroke(img,a,b,col,thickness=1.,opacity=1.):
    # Thin antialiased line, in film pixels.
    h,w=img.shape[:2]
    if opacity<=0:return
    t=max(1,round(thickness));dx=t+2;ax,ay=a;bx,by=b
    l=max(0,int(min(ax,bx))-dx);r=min(w,int(max(ax,bx))+dx+1)
    u=max(0,int(min(ay,by))-dx);v=min(h,int(max(ay,by))+dx+1)
    if l>=r or u>=v:return
    mask=np.zeros((v-u,r-l),np.uint8)
    cv2.line(mask,(round((ax-l)*16),round((ay-u)*16)),(round((bx-l)*16),round((by-u)*16)),255,t,cv2.LINE_AA,4)
    stamp(img,mask.astype(np.float32)/255,l,u,col,opacity*min(1.,thickness))
def route(img,d,f):
    h,w=img.shape[:2];s=w/1920.;amp=d['amount']
    a,b=d['u']*w,d['v']*h
    x,y=(d.get('bu',.5)*w,d.get('bv',.5)*h)
    t=d.get('travel',1.)
    u,v=a+t*(x-a),b+t*(y-b)
    stroke(img,(a,b),(u,v),(.521,.519,.516),.783*s*d.get('gain',1.),amp*.91)
    length=max(.001,((x-a)**2+(y-b)**2)**.5)
    if length<98*s or t<.7:return
    dist=(f*.036+abs(a/w)*.6296)%1.
    i=a+(x-a)*dist*t;j=b+(y-b)*dist*t
    ex=10*s*(x-a)/length;ey=10*s*(y-b)/length
    ink=PALETTE[d.get('ink',2)]
    if d.get('pip',0):
        r=max(1.,s*3.41)
        if d['pip']==1:
            stamp(img,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(round(2*r),round(2*r))).astype('float32'),i,j,ink,amp,'CC')
        else:
            for c0 in (-.57,-.29,0.,.29,.57):
                stroke(img,(i-ex*.41-ey*c0,j-ey*.41+ex*c0),(i+ex*.657,j+ey*.657),ink,1.36*s,amp)
    if d.get('arrow',1):
        for k in [-.65,.65]:
            stroke(img,(i-ex-ey*k,j-ey+ex*k),(i+ex*.38,j+ey*.38),ink,1.41*s,amp*.96)
def monitor(rgb,d,f):
    h,w=rgb.shape[:2];s=w/1920.;u=d['u']*w;v=d['v']*h
    k=d.get('ink',2);amp=d['amount'];typ=d['fx_type']
    flashing='blink_ink' in d and d['blink_start']<=f<=d['blink_end']
    if flashing:k=d['blink_ink']
    c=PALETTE[k];r=max(2.,w*d.get('width',.026)*d.get('scale',1.)*.5)
    if amp<=.002 or u<-231*s or u>w+143*s or v<-170*s or v>h+93*s:return
    t=max(1,round(s*.79))
    l=max(0,round(u-r-120*s));a=max(0,round(v-r-121*s));right=min(w,round(u+r+181*s));end=min(h,round(v+r+114*s))
    if right<=l or end<=a:return
    dst=rgb[a:end,l:right];p=dst.copy()
    x,y=round(u-l),round(v-a);rr=max(1,round(r));x1=x-rr;y1=y-rr
    rng=np.random.default_rng(256+d.get('seed',73)*328+f//2)
    z=round(3.25*s);toggle=d.get('fill_state',rng.random())
    if typ=='micro':
        cv2.circle(p,(x,y),max(1,z//2),c,-1)
        if int(d.get('label','+1.5')[-1])%3==0:
            label(p,d.get('label',''),x+4*s,y-11*s,PALETTE[0],9*s,.85,.098)
    elif typ=='readout':
        label(p,d.get('label',''),x,y,c,d.get('size',11)*s,.91,.05,anchor=d.get('anchor','CC'))
    else:
        rr=max(1,round(r));alert=d.get('alert',int(k==1))
        if toggle>.756:
            lay=p.copy();cv2.rectangle(lay,(x1,y1),(x+rr,y+rr),(.457,.459,.491),-1)
            p=cv2.addWeighted(lay,.384,p,.616,0)
        cv2.rectangle(p,(x1,y1),(x+rr,y+rr),(.449,.448,.452),t)
        if alert:
            rx=x1+round(9*s);ry=y+rr-round(7*s)
            cv2.rectangle(p,(x1,y+rr-round(13*s)),(x1+round(16*s),y+rr),c,-1)
            cv2.rectangle(p,(x1+round(16*s),y+rr-round(13*s)),(x+rr,y+rr),c,t)
            label(p,'120_'+str(f%40),x1+20*s,y+rr-11*s,c,8.1*s,.91,.019)
        else:
            rx=x;ry=y
            if toggle>.36:
                q=max(z,round(rr*.416))
                cv2.rectangle(p,(x-q,y-q),(x+q,y+q),c,-1)
            if toggle<.18:cv2.circle(p,(x1,y1),z,c,-1)
        if toggle<.86 or alert:
            col=(.071,.061,.075) if toggle>.36 or alert else (.812,.794,.825)
            for j in [-1,1]:cv2.line(p,(rx-z,ry+z*j),(rx+z,ry-z*j),col,max(1,round(s*1.25)))
        text=d.get('label','') if not flashing or d.get('blink_label',1) else ''
        if text and toggle<(1. if alert else .862):
            rows=text.split('\n')
            if d.get('above',0):yy=y1-(len(rows)*17+4)*s
            else:yy=y+rr+5*s
            for j,row in enumerate(rows):
                label(p,row,x1+2*s,yy+17*j*s,(.804,.807,.83),14*s,.964,.056,stroke=max(0,round(.31*s)))
        if d.get('bar',0):
            dy=round(s*d.get('bar',0))
            cv2.rectangle(p,(x1-11*t,y+rr+3*t),(x1-6*t,y+rr+dy),c,-1)
    cv2.addWeighted(dst,1.-amp,p,amp,0,dst=dst)
def draw(rgb,info):
    f=info['frame']
    if any('timing' in d and 'role' in d for d in info['fx']):
        import liberty_register
        liberty_register.draw(rgb,info)
        info=dict(info,fx=[d for d in info['fx'] if 'role' not in d or 'timing' not in d])
    for d in info['fx']:
        if d['fx_type']=='route' and d['amount']>.001:route(rgb,d,f)
    for d in info['fx']:
        if d['fx_type'] in ('monitor','readout','micro'):monitor(rgb,d,f)
        if d['fx_type']=='hoop' and d['amount']>.003:reticle(rgb,d,f)
        if d['fx_type']=='credit' and d['amount']>.001:credit(rgb,d,f)
        if d['fx_type']=='register' and d['amount']>.001:register(rgb,d,f)
        if d['fx_type']=='ticks' and d['amount']>.001:ticks(rgb,d,f)
        if d['fx_type']=='leg_label' and d['amount']>.001:part(rgb,d,f)
        if d['fx_type']=='meter' and d['amount']>.001:meter(rgb,d,f)
        if d['fx_type']=='beacon':beacon(rgb,d,f)
        if d['fx_type']=='survey':
            if d.get('mode',0) in (14,15,16,17) and 'cue' in d:
                import liberty_scope
                liberty_scope.trace(rgb,d,info)
            else:survey(rgb,d,f)
        if d['fx_type']=='plot':
            from scanner import plot
            plot(rgb,d,f)
        if d['fx_type']=='caliper' and d['amount']>.001:caliper(rgb,d,info)
    for d in info['fx']:
        if d['fx_type']=='escape_gate':
            import fire_hud
            fire_hud.draw(rgb,info,d)
    if any(d['fx_type'].startswith('cycle_') for d in info['fx']):
        import cycle_hud
        cycle_hud.draw(rgb,info)
    if 1186<=f<=1253 and any(d['fx_type'].startswith('tower_')for d in info['fx']):
        import tower_type
        tower_type.draw(rgb,info)
    return rgb

def reticle(rgb,d,f):
    h,w=rgb.shape[:2];s=w/1920.
    q=(d['u']*w,d['v']*h)
    u,v=q;alpha=d.get('amount',1.)
    r=w*d.get('width',.085)*.5
    r*=1.-.35*min(1.,max(0.,(f-479)/14))
    casing=[(u-r,v-r),(u+r,v-r),(u+r,v+r),(u-r,v+r)]
    if 479<=f<489:
        for j in range(4):stroke(rgb,casing[j],casing[(j+1)%4],(.687,.689,.703),1.*s,alpha)
        if 481<=f<=485:
            x0,x1=round(u-r),round(u+r)
            y0,y1=round(v-r),round(v+r)
            if 0<x0<x1<w and 0<y0<y1<h:
                att=.736-.177*(f-481)
                q0=rgb[y0:y1,x0:x1]
                q0+=(.756-q0)*att
    if f<491:
        t=d.get('label','BBALL_NYC')
        glitch={480:'BB/   _ET_',481:'BBAL./_CX',482:'BBAH/bQv^+',483:'BBHLL_et_',484:'BBALL_ R4',485:'BBA-L_vVD'}
        t=glitch.get(f,t)
        label(rgb,t,u,v+r+s*6.,(.88,.87,.859),19.7*s,alpha,.044,anchor='CT')
    if f not in (484,485,489,490):
        c=PALETTE[1 if f<=483 else 0]
        t=(11.84 if f<483 else 9.)*s
        stroke(rgb,(u-t,v),(u+t,v),c,4.6*s,alpha)
        stroke(rgb,(u,v-t),(u,v+t),c,4.6*s,alpha)
    return rgb

def credit(rgb,d,f):
    """Two editable weights of one title with independent shutter and baseline registration."""
    h,w=rgb.shape[:2];s=w/1920.;u,v=d['u']*w,d['v']*h
    amp=d.get('amount',1.);t=d.get('glitch',0.)
    c=PALETTE[d.get('ink',0)]
    ink=(.936,.92,.896) if not d.get('ink',0) else c
    px=max(1.,w*d.get('font_h',.0174));sp=d.get('tracking',.18)
    a=d.get('name_a','');b=d.get('name_b','')
    def cap(text,strong=0):
        if not text:return np.zeros((round(px),1),'float32')
        font='FiraSans-Bold' if strong else 'FiraSans-Regular'
        p=glyph(text,round(px*1.421),font,sp*(.758 if strong else 1.),0)
        q=round(p.shape[1]/p.shape[0]*px*d.get('aspect',.587))
        return cv2.resize(p,(max(q,1),round(px)),interpolation=cv2.INTER_AREA)
    first=cap(a);second=cap(b,1);gap=round(px*.41)
    mask=np.hstack([first,np.zeros((round(px),gap),'float32'),second])
    hw=mask.shape[1]*.5
    if t>.002 and mask.shape[1]>=3:
        rng=np.random.default_rng(f*913+576)
        # Leave the outside letters sharp. A narrow, travelling strip of ink is
        # stretched between them, with grain in the exposure and slight line jitter.
        t=min(t,1.14);stride=max(1,round(s*.75))
        width=mask.shape[1];h0=mask.shape[0]
        margin=round(hw*t*(1.04+.133*sin(2*f))*d.get('reach',1.));panel=np.zeros((h0,width+2*margin),'float32')
        junction=first.shape[1]+.5*gap if a and b else hw
        loc=min(width-2,max(1,round(junction+hw*.277*sin(.334*f))))
        lo=max(1,loc-round(.187*t*hw));hi=min(width-1,loc+round(.228*t*hw)+1)
        center=mask[:,lo:hi];srcw=hi-lo
        for j in range(0,h0,stride):
            yj=slice(j,min(h0,j+stride));dx=round(abs(rng.normal())*.019*t*t*hw*d.get('jitter',1.))
            dx=min(dx,margin)
            panel[yj,dx:lo+dx]=mask[yj,:lo]
            panel[yj,hi+2*margin-dx:width+2*margin-dx]=mask[yj,hi:]
            if srcw<1:continue
            coords=np.linspace(0,1,srcw+2*(margin-dx),dtype='float32')
            q=np.clip((coords-.5)*(.271+.44*(1.-t))+.5+rng.uniform(-.031,.031)*t,0.,.9999)
            ix=np.int32(q*srcw)
            sm=center[yj,ix]
            sm=sm*(1.-.736*t)*rng.uniform(.47,1.)*d.get('gap_gain',1.)
            panel[yj,lo+dx:hi+2*margin-dx]=sm
        if margin>1 and hi+2*margin-2>lo+2:
            panel[:,lo+2:hi+2*margin-2]=cv2.blur(panel[:,lo+2:hi+2*margin-2],(max(1,round(hw*t*.044)),1))
            panel*=np.float32(1.+t*rng.standard_normal(panel.shape)*.221)
            panel=np.clip(panel,0.,1.)
        mask=panel
    stamp(rgb,mask,u,v,ink,amp,'CC')
    a=amp*d.get('register',0.)
    if a>.01:
        Y=v+px*.954
        for sign in [-1,1]:
            X=u+sign*(hw+px*1.872)
            stroke(rgb,(X-px*.138,Y),(X+px*.138,Y),c,1.49*s,a)
            stroke(rgb,(X,Y-px*.138),(X,Y+px*.138),c,1.49*s,a)
            stroke(rgb,(u+hw*sign,Y),(u+(hw-px*1.731)*sign,Y),c,1.37*s,a)
def register(rgb,d,f):
    h,w=rgb.shape[:2];s=w/1920.;u,v=round(d['u']*w),round(d['v']*h)
    amp=d['amount'];t=d.get('close',0.)
    r=round(w*d.get('width',.094)*(.5-.316*t)*d.get('scale',1.))
    if r<1:return
    col=PALETTE[d.get('ink',1)];c=tuple(np.array(col)*t+(1-t)*.859)
    thick=max(1,round(1.385*s))
    m=np.zeros((2*r+6*thick+1,2*r+6*thick+1),np.uint8)
    a=r+3*thick;cv2.circle(m,(a,a),r,255,thick,cv2.LINE_AA)
    stamp(rgb,m.astype('float32')/255,u,v,c,amp,'CC')
    if .28<t<.87:
        z=round((1-abs(t-.574))*r*.812)
        m[:]=0;cv2.circle(m,(a,a),z,255,-1,cv2.LINE_AA);stamp(rgb,m.astype('float32')/255,u,v,c,amp*.62,'CC')
    if t>.22:
        for j in (0,1):
            stroke(rgb,(u-6*s*j,v-6*s*(1-j)),(u+6*s*j,v+6*s*(1-j)),col,2.09*s,amp)
        z=round(s*5.2)
        if f%6!=1:cv2.rectangle(rgb,(u-z,v+z*5),(u+z,v+z*7),col,-1)
def ticks(rgb,d,f):
    h,w=rgb.shape[:2];s=w/1920.;u=d['u']*w;v=d['v']*h;c=PALETTE[d.get('ink',2)]
    amp=d['amount'];n=d.get('count',10)
    for j in range(n):
        x=u; y=v+d.get('length',.78)*h*j/n
        if j%2:stroke(rgb,(x-6*s,y),(x+9*s,y),PALETTE[0],1.06*s,amp*.63)
        else:
            k=round(s*5);a=np.zeros((k*3,k*3),np.uint8)
            cv2.fillConvexPoly(a,np.int32([(k//2,k),(k*5//2,k),(k*3//2,k*5//2)]),255,cv2.LINE_AA)
            stamp(rgb,a.astype('float32')/255,u,y,c,amp,'CC')

def part(img,d,f):
    h,w=img.shape[:2];s=w/1920.
    x,y=d['u']*w,d['v']*h
    if not (-50*s<=x<=w+50*s and -50*s<=y<=h+50*s):return
    a=d['amount'];c=PALETTE[d.get('ink',2)];w0=w*d.get('width',.023)*.5
    k=round(s*4.9)
    p=np.zeros((k*3,k*3),np.uint8)
    cv2.fillConvexPoly(p,np.int32([(k//2,k),(5*k//2,k),(3*k//2,k*5//2)]),255,cv2.LINE_AA)
    stamp(img,p.astype('float32')/255,x,y-8*s,c,a,'CC')
    box=[(x-w0,y-s*1.5),(x+w0,y-s*1.5),(x+w0,y+s*9.5),(x-w0,y+s*9.5)]
    for i in range(4):stroke(img,box[i],box[(i+1)%4],c,s*.803,a*.86)
    label(img,d.get('label','S.T.'),x,y+4.6*s,PALETTE[0],8.74*s,a,.133,anchor='CC')
    label(img,d.get('subtitle','FRONT'),x,y+18*s,PALETTE[0],9.5*s,a,.183,anchor='CC')
    if (f+d.get('seed',0))%17<11:
        label(img,'%02d'%((f+d.get('seed',0))%19),x,y+29*s,PALETTE[0],8*s,a*.82,.075,anchor='CC')
def meter(img,d,f):
    h,w=img.shape[:2];s=w/1920.;x=d['u']*w;y=d['v']*h;col=PALETTE[d.get('ink',2)];amp=d['amount']
    v=sin(d.get('speed',.134)*f+x/w)
    width=round(10.616*s);fill=round(s*(14+15*(1.+v)))
    stamp(img,np.ones((fill,width),np.float32),x,y,col,amp,'CB')
    for j in range(3):
        Y=y-fill-(j*7.2+7)*s
        stroke(img,(x-width*.6,Y),(x+width*.6,Y),PALETTE[0],s*1.63,amp*(1.-j*.319))

def caliper(rgb,d,info):
    # Inclinometer. The anchors sit on the sleeves in Blender; no screen coordinates stored.
    m=next((r for r in info['fx'] if r['fx_type']=='caliper_end'),None)
    if not m:return
    def direction(row):
        v=np.array(row['end'])-np.array(row['origin'])
        return v/max(1e-5,np.linalg.norm(v))
    angle=180.-np.degrees(np.arccos(np.clip(direction(d)@direction(m),-1.,1.)))
    h,w=rgb.shape[:2];s=w/1920
    p=np.array([d['u']*w,d['v']*h]);q=np.array([m['u']*w,m['v']*h]);mid=(p+q)*.5
    distance=np.linalg.norm(q-p)
    if distance<.01:return
    wt=(q-p)/distance;up=np.array([wt[1],-wt[0]])
    lift=d.get('lift_arc',.236)*distance
    def pos(t):return p+(q-p)*t+up*4*t*(1.-t)*lift
    alpha=d['amount'];path=rgb.copy()
    for j0 in range(38):
        stroke(path,pos(j0/38.),pos((j0+1)/38.),(.72,.723,.731),.961*s,.884)
    if d.get('rise',1.)<.997:
        cv2.addWeighted(path,alpha,rgb,1.-alpha,0,rgb)
        path=rgb.copy();alpha*=d.get('rise',1.)
    u=d.get('progress',.23);n=4
    for i in range(n):
        t=max(.01,min(.99,u-i*.071))
        direction=pos(t+.01)-pos(t-.01)
        direction/=np.linalg.norm(direction)
        point=pos(t)
        arrow=np.array([direction[1],-direction[0]])
        v=9.*s
        cv2.fillConvexPoly(path,np.int32([point+direction*v,point-direction*v*.756+arrow*v*.781,point-direction*v*.756-arrow*v*.781]),PALETTE[2])
    x,y=pos(u)+up*49*s
    label(path,'%02d°'%round(angle),x,y,PALETTE[0],17.*s,1.,.113,'FiraMono-Medium',anchor='CC')
    cv2.addWeighted(path,alpha,rgb,1.-alpha,0,rgb)

def beacon(frame,d,f):
    """Four variants of the roof overlay. Every block has its own target and timing."""
    h,w=frame.shape[:2];u=d['u']*w;v=d['v']*h
    s=w/1920.;width=d.get('width',.031)*w*d.get('scale',1.)
    r=width*.5;stroke_width=.93*s
    k=d.get('ink',2);ink=PALETTE[k];a=d['amount'];mode=d.get('mode',0)
    if a<.002 or u < -r-100*s or u>w+r+90*s or v<-r-120*s or v>h+r+60*s:return
    left=max(0,int(u-r-96*s));top=max(0,int(v-r-113*s));right=min(w,int(u+r+121*s));end=min(h,int(v+r+134*s))
    if left>=right or top>=end:return
    dst=frame[top:end,left:right];b=dst.copy()
    x=u-left;y=v-top;L=x-r;R=x+r;T=y-r;B=y+r
    z=round(s*3.7);t=max(1,round(s*.911))
    noise=np.random.default_rng(f//3*127+d.get('seed',0)*786)
    def line(a,c,colour=(.6,.6,.6),thickness=1.,alpha=1.):
        stroke(b,a,c,colour,stroke_width*thickness,alpha)
    def rect(x,y,u,v,col,fill=False,amp=1.):
        if fill:
            b0=b.copy() if amp!=1 else b
            cv2.rectangle(b0,(round(x),round(y)),(round(u),round(v)),col,-1)
            if amp!=1:cv2.addWeighted(b0,amp,b,1.-amp,0,dst=b)
        else:
            for p,q in [((x,y),(u,y)),((u,y),(u,v)),((u,v),(x,v)),((x,v),(x,y))]:line(p,q,col,.853,amp)
    def cross(x,y,col=ink):
        for j in [-1,1]:line((x-z,y+j*z),(x+z,y-j*z),col,1.43)
    if mode==5:
        rect(x-5*s,y-r*1.114,x+5*s,y+r*1.11,ink,True,.743)
        return cv2.addWeighted(b,a,dst,1.-a,0,dst=dst)
    if mode==6:
        rect(x-8*s,T,x+8*s,B,ink,True,.84)
        for i in range(round(width/s/4)):
            line((x-7*s,T+s*4*i),(x+8*s,T+s*4*i),ink,.63,.751)
        return cv2.addWeighted(b,a,dst,1.-a,0,dst=dst)
    if mode==7:
        cross(x,y)
        return cv2.addWeighted(b,a,dst,1.-a,0,dst=dst)
    white=(.83,.822,.817);grey=(.493,.484,.483)
    if d.get('flash',0.)>.002:rect(L,T,R,B,white,True,d['flash'])
    if d.get('hollow',0)==0:rect(L,T,R,B,grey)
    if mode==0:
        rect(L,T,R,B,grey,True,.183)
        rect(L,B-11*s,L+11*s,B,ink,True,.72)
        if noise.random()>.391:cross(L+6*s,B-6*s,(.13,.13,.14))
        if noise.random()>.39:label(b,'///',x,y-8*s,white,9*s,tracking=.061,anchor='CC')
        cv2.circle(b,(round(R),round(T)),max(1,z//2),ink,-1)
    if mode==1:
        cross(R-10*s,T+13*s,(.842,.86,.83))
        rect(L+5*s,B-16*s,L+width*.661,B-13*s,ink,True,.63)
        rect(L+5*s,B-9*s,L+width*.561,B-6*s,ink,True,.6)
        rect(L,B+4*s,R,B+19*s,ink,False,.73)
        label(b,'PV/F/S',x,B+11*s,white,s*10.7,1.,.06,anchor='CC')
        label(b,'PIPE_',R+51*s,B-7*s,white,11.73*s,.921,.046)
        cv2.fillConvexPoly(b,np.int32([(x-5*s,T-11*s),(x+6*s,T-11*s),(x,T-4*s)]),white)
    if mode==2:
        line((x-z,y),(x+z,y),white)
        line((x,y-z),(x,y+z),white)
        rect(R-15*s,B-15*s,R-5*s,B-5*s,ink,True,.719)
        if noise.random()>.46:cross(R-10*s,B-10*s,(.141,.13,.14))
    if mode==3:
        rect(L,B+3*s,L+width*.576,B+6*s,ink,True)
        rect(L,B-11*s,L+16*s,B,ink,True,.373)
    if mode==4:
        rect(x-7*s,y-7*s,x+7*s,y+7*s,ink,True,.639)
        cross(x,y,(.057,.047,.046))
    lab=d.get('label','')
    if lab:
        c=lab.split('\n')
        y0=T-len(c)*14*s-4*s if d.get('above',0) else B+7*s
        for i,row in enumerate(c):label(b,row,L+1.47*s,y0+14.*i*s,white,11.71*s,.934,.056)
    cv2.addWeighted(b,a,dst,1.-a,0,dst=dst)

def survey(frame,d,f):
    """Anchor coordinates are projected from Blender. Width, ink, text and fade live on the Empty."""
    h,w=frame.shape[:2];s=w/1920.
    alpha=d.get('amount',1.)
    if alpha<.003:return
    a=d['u']*w;b=d['v']*h
    r=d.get('width',.027)*w*.5*d.get('scale',1.)
    pad=r+166*s
    l=max(0,int(a-pad));t=max(0,int(b-pad))
    im=frame[t:min(h,int(b+pad)),l:min(w,int(a+pad))]
    if l>=w or t>=h or a+pad<0 or b+pad<0 or im.size==0:return
    q=im.copy();x=a-l;y=b-t;mode=int(d.get('mode',0));k=d.get('ink',1);ink=PALETTE[k]
    gray=(.471,.467,.473);white=(.878,.876,.865);dark=(.083,.073,.077)
    X=x-r;Y=y-r;R=x+r;B=y+r
    def line(u,v,z,o,col=gray,m=.923,amt=1.):stroke(q,(u,v),(z,o),col,m*s,amt)
    def rect(a,b,u,v,col=gray):
        line(a,b,u,b,col);line(a,v,u,v,col);line(a,b,a,v,col);line(u,b,u,v,col)
    def box(a,b,u,v,col=ink,amt=1.):
        aa=max(0,round(a));bb=max(0,round(b));uu=min(q.shape[1],round(u));vv=min(q.shape[0],round(v))
        if vv<=bb or uu<=aa:return
        p=q[bb:vv,aa:uu];p+=(np.asarray(col,'float32')-p)*amt
    def cross(x,y,z,c=ink,diag=False):
        if diag:
            for i in [-1,1]:line(x-z,y-i*z,x+z,y+i*z,c,1.47)
        else:
            line(x-z,y,x+z,y,c,1.51);line(x,y-z,x,y+z,c,1.51)
    def tri(x,y,c):
        cv2.fillConvexPoly(q,np.int32([(x-6*s,y-4*s),(x+6*s,y-4*s),(x,y+6*s)]),c,cv2.LINE_AA)
    def ring(x,y,r,c):
        if r<s:return
        u=round(2*r+8*s);m=np.zeros((u,u),np.uint8)
        cv2.circle(m,(u//2,u//2),round(r),255,max(1,round(1.23*s)),cv2.LINE_AA)
        stamp(q,m.astype('float32')/255.,x,y,c,.927,'CC')
    if d.get('flash',0.)>.001:box(X,Y,R,B,white,d['flash'])
    if mode in [0,1,3,4,9,10]:
        rect(X,Y,R,B)
        if mode==0:
            cross(x,y,4*s,ink)
            if d.get('track',0):rect(X+r*.77,Y+r*.77,R-r*.77,B-r*.77,ink)
        if mode==1:
            size=r*.39
            box(x-size,y-size,x+size,y+size,ink,.86)
            cross(x,y,size*.61,dark,k==1)
            if d.get('track',0):rect(x-size*1.31,y-size*1.31,x+size*1.31,y+size*1.31,gray)
        if mode==3:
            cross(X,Y,4*s,ink,k==1)
            if k==1:
                box(X+4*s,B+6*s,X+r*1.14,B+10*s,PALETTE[2])
                box(X+4*s,B+13*s,X+r*.947,B+15*s,PALETTE[2])
        if mode==4:
            box(x-4*s,y-4*s,x+4*s,y+4*s)
            cross(x,y,3*s,dark,k==1)
            box(X+1*s,B-2*s,X+r*.631,B+1.5*s)
        if mode==9:rect(X-.57*r,Y-.54*r,x+.09*r,y+.09*r,gray)
        if mode==10:box(x-.116*r,y-.117*r,x+.113*r,y+.117*r)
    if mode in [2,5]:
        ring(x,y,r,ink)
        if mode==2:ring(x,y,r*.57,ink);cross(x,y,5*s,PALETTE[2])
        else:
            box(x-.316*r,y-.316*r,x+.316*r,y+.316*r,ink,.894)
            cross(x,y,4*s,dark,True)
    if mode==6 and d.get('cue'):
        import liberty_scope
        liberty_scope.index(d,f,x,y,s,ink,gray,white,dark,line,rect,box,cross,tri,q)
    elif mode==6:
        tri(x,y-r-9*s,ink)
        box(x-4*s,y-4*s,x+4*s,y+4*s,ink);cross(x,y,2.75*s,dark,True)
        rect(x-7*s,y-7*s,x+7*s,y+7*s,gray)
        box(x-5*s,y+22*s,x+5*s,y+64*s,ink,.838)
        rect(x-7*s,y+21*s,x+7*s,y+66*s,(.411,.197,.274))
        rect(x+21*s,y-r-9*s,x+66*s,y-r+16*s,(.232,.506,.317))
        for j,tx in enumerate(d.get('label','').split('\n')):
            label(q,tx,x+27*s,y-r-7*s+j*s*11,white,9.1*s,.939,.024)
        for j,tx in enumerate(d.get('aux','').split('\n')):
            label(q,tx,x+12*s,y+23*s+13*s*j,white,9.8*s,.96,.07)
    if mode==7 and d.get('cue'):
        import liberty_scope
        liberty_scope.staff(d,f,x,y,s,gray,white,line,q)
    elif mode==7:
        for i in range(7):
            yy=y-r+i*r*.3333
            line(x,yy,x+(16 if not i%2 else 7)*s,yy,white if i%2==0 else gray,1.07)
        for i,tx in enumerate(d.get('label','').split('\n')):label(q,tx,x,y-r+11*s+i*12*s,white,9.6*s,.931,.049)
        for i,tx in enumerate(d.get('aux','').split('\n')):label(q,tx,x,y+.344*r+11*s+i*12*s,white,9.6*s,.93,.049)
    if mode==8:cross(x,y,4*s,ink)
    if mode==11:
        line(X,y,R,y,white,1.17)
        cross(X-7*s,y,4*s,ink)
        box(R+6*s,y-2*s,R+11*s,y+3*s)
    if mode==12:tri(x,y,ink)
    if mode not in (6,7):
        if d.get('triangle'):tri(x,y-r-11*s,ink)
        tx=d.get('label','')
        if tx:
            z=d.get('font_px',11.8)*s
            for i,row in enumerate(tx.split('\n')):
                label(q,row,X,B+s*d.get('gap',6)+i*z*1.24,white,z,.958,d.get('space',.091))
    cv2.addWeighted(q,alpha,im,1.-alpha,0.,dst=im)
