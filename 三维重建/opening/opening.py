"""Astra / NYC · Title and optical composite. Frame numbers are 1..96, 24 fps.
The background is an independent, scene-linear Cycles render, supplied as unassociated
light over black with its coverage. Graphic offsets use 1920 x 1080 design units.
"""
from mediaio import save_png
import type_gate
from pathlib import Path
from functools import lru_cache
import math,json,sys,os
os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
import numpy as np,cv2
from math import sin,cos,pi,exp,sqrt
ROOT=Path(__file__).resolve().parent
cv2.setNumThreads(6)
def sat(x):return min(1,max(0,x))
def smooth(a,b,x):
    q=sat((x-a)/(b-a));return q*q*(3.-2.*q)
def fade(lo,a,b,hi,x):return smooth(lo,a,x)*smooth(hi,b,x)
def pulse(f,t,w):return math.exp(-.5*((f-t)/w)**2)
def smol(x,k):
    return cv2.resize(x,(max(1,round(x.shape[1]/k)),max(1,round(x.shape[0]/k))),interpolation=cv2.INTER_AREA)
def normal(x,shape,inter=cv2.INTER_CUBIC):return cv2.resize(x,(shape[1],shape[0]),interpolation=inter)
def bloom(x,r):
    k=max(1,int(r*.42));u=smol(x,k) if k>1 else x
    z=cv2.GaussianBlur(u,(0,0),r/k)
    return normal(z,x.shape,cv2.INTER_LINEAR) if k>1 else z
def readplate(path,frame,scale):
    h,w=round(867*scale),round(1920*scale)
    exr=path/('Bell_%04d.exr'%frame)
    a=cv2.imdecode(np.frombuffer(exr.read_bytes(),np.uint8),-1)
    if a is None:raise FileNotFoundError(exr)
    if a.shape[:2]!=(h,w):a=cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA if w<a.shape[1] else cv2.INTER_CUBIC)
    return cv2.cvtColor(a[:,:,:3],cv2.COLOR_BGR2GRAY),np.ascontiguousarray(a[:,:,3])
@lru_cache(2)
def mist(seed=63):
    rng=np.random.default_rng(seed)
    n=np.zeros((288,640),np.float32)
    for k in [2,4,8,16,32,64,128]:
        q=rng.standard_normal((k,round(k*2.22)),dtype=np.float32)
        n+=normal(q,n.shape)/(k**.52)
    return n
def plate(path,f,S):
    h,w=round(1080*S),round(1920*S)
    top=round(107*S)
    d,a=readplate(path,f,S)
    all=np.zeros((h,w),np.float32)
    # Filmic response, an asymmetric backlight and the shadow of a moving scrim.
    Y,X=np.mgrid[0:246,0:544].astype(np.float32)
    X=(X/543-.5)*1.92;Y=(Y/245-.5)*.867
    def gauss(x,y,w,h,t=0):
        dx,dy=X-x,Y-y
        return np.exp(-((dx+t*dy)**2/w**2+(dy-t*dx)**2/h**2))
    t=(f-25)/54
    density=mist()[17:263,24+int(.36*f):568+int(.36*f)]
    # Feather sub-frame drift to avoid any steps in the low mist.
    drift=.36*f%1.
    density=(1-drift)*density+drift*mist()[17:263,25+int(.36*f):569+int(.36*f)]
    density=(1.02+.052*density).clip(.71,1.26)
    sx=-.06-.46*smooth(3,23,f)+t*.027
    sy=.44-.695*pulse(f,11,4.3)
    held=fade(13.,26.,72.,84.,f)
    glow=gauss(sx,sy-.037*held,.19+.025*cos(f*.08)+.012*held,.24+.039*held,.18)
    sky=.001+.0038*gauss(-.06,-.03,.68,.245)
    sky+=glow*(.63+.45*pulse(f,16,3.3))
    sky+=gauss(-.445-.027*t,-.375,.17,.28,-.45)*(.030+.09*pulse(f,14,4))
    sky+=gauss(.39,.19,.29,.31,.22)*.009+gauss(.445,-.32,.12,.31,-.5)*.015
    sky+=gauss(.47-smooth(2,16,f)*1.2,.085,.061,.69,.64)*(.48*pulse(f,10.3,2.9))
    # A narrow travelling source crosses only the negative space at contact.
    opening=smooth(4.,16.,f);travel=smooth(10.,26.,f)
    sky+=gauss(-.78+.461*opening-.167*travel,-.14+.116*travel,.29,.164,.34)*pulse(f,16.,4.1)*.437
    sky+=gauss(.183,-.143,.341,.243,.24)*(.019+.061*pulse(f,19.,3.6))
    sky+=gauss(.217,.176,.248,.129,-.61)*.037*pulse(f,78.,2.7)
    # The lighting flag passes the white ink before the contact bar stops.
    sky*=1.-gauss(-.059,-.102,.34,.161)*.81*fade(7.,11.,15.,22.,f)
    sky*=1.-.52*held*gauss(.114,-.132,.573,.517)
    sky+=.016*held*gauss(-.466,-.281,.138,.229,.33)
    sky+=.016*held*gauss(-.49,-.029,.171,.113,.04)
    sky*=density
    peak=gauss(-.80,.42,.395,.34,.21)
    off=gauss(.02,.0,.41,.31)
    expo=(.151+(.48+.109*held)*peak+.072*gauss(.28,-.32,.32,.45))*(1-.60*off)
    expo*=1-.65*gauss(-.55,.0,.21,.34)-.52*gauss(.55,0,.16,.41)
    expo*=1+held*.82*gauss(-.449,-.032,.11,.078,.33)+.51*pulse(f,16,1.01)+.21*pulse(f,11,.43)
    # Linear coverage and energy are combined before the shoulder, preserving fine wires.
    k=d*normal(expo,d.shape)+normal(sky,d.shape)*(1.-a)
    k=np.maximum(k,0)
    mapped=np.power(k/(.39+k),.695)
    ff=fade(.23,5.7,79,89,f)
    # Turn the light around the rim before the pin assembly is registered.
    mapped=(.0229+mapped*.941)*ff
    mapped+=normal(gauss(.476,-.362,.128,.149,-.33),mapped.shape)*(.046*ff)*np.sqrt(np.clip(d,0.,1.))
    mapped*=normal(1.-.293*gauss(-.111,-.04,.511,.341)*fade(12.,21.,73.,83.,f),mapped.shape)
    mapped+=.093*normal(gauss(-.654,.377,.256,.181,-.063),mapped.shape)*ff*np.sqrt(np.clip(d,0.,1.))
    mapped+=.139*normal(gauss(.414,-.386,.032,.114,-.34),mapped.shape)*ff*np.sqrt(np.clip(d*3.,0.,1.))
    mapped*=normal(1.-.4*off-.649*gauss(-.763,-.235,.25,.26)-.38*gauss(.77,.218,.25,.23),mapped.shape)
    # A pair of long flags gives the moving gate a soft shoulder. Keep the
    # writing aperture dark enough for the thin counters to stay separate.
    if held>.0001:
        shade=1.-held*(.34*gauss(-.065,-.037,.345,.17)+.377*gauss(.566,-.26,.39,.169,.71)
            +.606*gauss(.68,.12,.367,.231,-.249)+.291*gauss(.029,.369,.349,.16,.031)
            +.403*gauss(-.846,-.093,.31,.11))
        mapped*=normal(shade,d.shape)
        glow=gauss(-.921,.328,.269,.262,-.071)
        flash=gauss(-.622,-.131,.187,.019,-.594)
        panel=gauss(-.089,-.035,.293,.167)
        mapped+=normal(held*(.008+.039*glow+.077*flash-.011*panel),d.shape)
    if held>.0001:
        # The west flag lives in front of the focal plane. Soften the
        # convex sound mirror independently of the typeset impression.
        m=normal(held*np.minimum(.994,1.883*gauss(-.783,.288,.249,.289,.166)),d.shape)
        mapped+=m*(bloom(mapped,5.69*S)-mapped)
        mapped*=normal(1.-.43*held*gauss(-.461,.091,.151,.123,-.614),d.shape)
    all[top:top+len(d)]=mapped
    return all
def cutx(d,x,y,r,t,S,c):
    for a in (-1,1):
        cv2.line(d,(round((x-r)*S),round((y-a*r)*S)),(round((x+r)*S),round((y+a*r)*S)),c,max(1,round(t*S)),cv2.LINE_AA)
def optical(y,k,S):
    b=np.maximum(k-.32,0.)
    y=y+.015*bloom(k,4.7*S)+.058*bloom(b,10*S)+.1*bloom(b,31*S)
    return np.minimum(1.,y)

def types(f,S,control=None):
    return type_gate.typeplate((round(1080*S),round(1920*S)),S,f,control or {})
def leading(f,S,d):
    if f<79:return
    # Pair the diagonal corner registrations with the actual lamp centres.
    for j,(ux,uy) in enumerate([(275.2,240.4),(592.6,310.2)]):
        t=f-2.26*j
        k=smooth(80.,87.,t)
        x=(288. if j==0 else 1632.)*(1.-k)+ux*k
        y=(209. if j==0 else 871.)*(1.-k)+uy*k
        b=fade(79.,82.,85.,91.,t)
        if b>0:
            r=8.+18.*k
            type_gate._stroke(d,[(x-r,y-r),(x+r,y-r),(x+r,y+r),(x-r,y+r)],.453*b,.73,S,True)
            cutx(d,x,y,4.3,1.21,S,b*.77)
            if j:
                type_gate._bar(d,x,y,1632.,871.,.219*b,1.08,S)
                type_gate._bar(d,x,y,275.2,240.4,.379*b,.939,S)
        u=fade(81.,85.,88.,92.,t)
        if u>0.:
            type_gate._bar(d,ux,uy+21.,ux,uy+21.+smooth(81.,89.,t)*286.,.104*u,1.21,S)
            type_gate._bar(d,ux-79.*(1.-k)-3.,uy,ux+11.,uy,.57*u,.837,S)
def pointers(f,S,shape):
    d=np.zeros(shape,np.float32)
    tags=[]
    def line(x1,y1,x2,y2,l):
        cv2.line(d,(round(x1*S),round(y1*S)),(round(x2*S),round(y2*S)),l,max(1,round(.8*S)))
    def tag(x,y,green,amt,rad=23):
        if amt<=0:return
        ix=round(x*S);iy=round(y*S);r=round(rad*S)
        cv2.rectangle(d,(ix-r,iy-r),(ix+r,iy+r),.38*amt,max(1,round(.72*S)))
        cv2.rectangle(d,(ix-r,iy+r+round(4*S)),(ix+r,iy+r+round(5*S)),.18*amt,-1)
        tags.append((x,y,green,amt))
    if 3<=f<23:
        q=fade(2,6,11,18,f)
        u=smooth(3,17,f)
        # The points follow the flanges towards the centreline.
        x=830+115*u;z=1086-116*u;yt=409+10*u;yb=700-71*u
        if q>0:
            line(x,yt,x+(z-x)*smooth(3,8,f),yt+(yb-yt)*smooth(3,8,f),.4*q)
            line(z,yb,z+(1433-z)*smooth(6,10,f),yb+(353-yb)*smooth(6,10,f),.52*q)
            line(x,yt,x-(x-466)*smooth(4,9,f),yt+(622-yt)*smooth(4,9,f),.31*q)
            tag(x,yt,True,q,16)
            tag(z,yb,False,q,14)
            tag(1433,353,False,fade(5,9,10,16,f),24)
            tag(466,622,True,fade(5,8,12,15,f),30)
        a=fade(11,14,16,22,f)
        if a>0:
            tag(538+18*u,511,True,a,20)
            tag(1364-22*u,510,False,a,22)
            line(539+18*u,511,666,587,.34*a)
            line(1363-22*u,510,1226,419,.38*a)
    if f>=77:
        q=fade(77,81,84,89,f)
        if q>0:
            tag(1318,503,False,q,21)
            tag(547,558,True,q,27)
            line(1318,503,1059,444,.4*q)
            line(547,558,267,257,.34*q)
        tag(275.2,240.4,True,fade(82,85,86,90,f),32)
        tag(592.6,310.2,True,fade(84,87,89,93,f),31)
    return d,tags
def motes(y,f,S):
    rg=np.random.default_rng(73026)
    strength=fade(1,10,74,88,f)
    if not strength:return
    for index in range(95):
        x0=rg.uniform(0,1920);y0=rg.uniform(107,974);drift=rg.uniform(-.41,.52)
        x=x0+drift*f+3.8*sin(.035*f+.11*index)
        yy=y0+f*rg.uniform(-.21,.03)
        ff=rg.uniform(.065,.491)*pulse(f,rg.uniform(9,83),rg.uniform(.48,5.4))*strength
        r=rg.uniform(.32,.91)
        if ff<.009:continue
        if 2<x<1918 and 110<yy<970:
            dx=round(x*S);dy=round(yy*S);sz=4
            y[dy-sz:dy+sz,dx-sz:dx+sz]+=ff*np.exp(-(np.mgrid[-sz:sz,-sz:sz]**2).sum(0)/(1.8*(r*S)**2))
    if f in (7,12,18,42,53,77,81):
        x=int(rg.uniform(74,1800)*S);cy=int(rg.uniform(182,887)*S)
        for n in range(int(rg.uniform(21,50)*S)):
            if cy+n<len(y):y[cy+n,x]+=rg.random()*.141
def render(path,f,S=2,export_masks=False,control=None):
    c=control or {}
    b=c.get('back',{})
    back=plate(path,max(1,min(96,f-round(b.get('time_offset',0.)))),S)
    if b.get('amount',1.)!=1.:back=back*b['amount']
    type_gate.street(back,f,S,c)
    g=types(f,S,control=control)
    type_gate.pickup(g,path,f,S,c)
    bridge=c.get('leading',{})
    if bridge.get('amount',1.)==1.:leading(f-round(bridge.get('time_offset',0.)),S,g)
    elif bridge.get('amount',1.)>0.:
        q=g.copy();leading(f-round(bridge.get('time_offset',0.)),S,q);g+=bridge['amount']*(q-g)
    signal=c.get('pointers',{})
    diag,tags=pointers(f-round(signal.get('time_offset',0.)),S,g.shape)
    if signal.get('amount',1.)!=1.:
        diag*=signal['amount']
        tags=[(x,y,green,signal['amount']*a) for x,y,green,a in tags] if signal['amount']>0 else []
    if export_masks is True:return back,g,diag,tags
    # The design stays anchored during the reading interval. Only the gate, fog and lighting breathe.
    if 10<=f<26 or 73<f<=84:
        H=np.float32([[1.,0.,S*(.11*sin(f*1.33)+.042*sin(f*2.15))],[0.,1.,S*.087*cos(f*.87)]])
        g=cv2.warpAffine(g,H,(g.shape[1],g.shape[0]),flags=cv2.INTER_LINEAR)
    p=cv2.GaussianBlur(g,(0,0),.397*S)
    p=np.maximum(p,diag)
    if export_masks=='components':return back,p,tags
    return develop(back,p,tags,f,S,c.get('master'))

def develop(back,p,tags,f,S,settings=None):
    """Composite a gate, exposure, optics and film grain in the design's display space."""
    settings=settings or {}
    gain=.801+.005*sin(f*.257)+.007*pulse(f,22,2.1)-.008*pulse(f,83,2.9)
    gain*=settings.get('ink',1.)
    # A local flag follows the first metal stroke over the moving softbox.
    # It only acts on the broad illumination, never on the outline itself.
    if 7<=f<=25:
        region=back[round(187*S):round(737*S),round(421*S):round(1499*S)]
        fg=p[round(187*S):round(737*S),round(421*S):round(1499*S)]
        holdout=np.minimum(1.,bloom(fg,22.*S)*2.7)
        region*=1.-.677*fade(7.,11.,16.,25.,f)*holdout
    y=back*(1.-p)+p*gain
    type_gate.emulsion(y,p,f,S,settings)
    if settings.get('motes',True):motes(y,f,S)
    if settings.get('glare',1.)==1.:y=optical(y,p,S)
    else:y+=settings['glare']*(optical(y,p,S)-y)
    # Diffuse practical lights, including the transition to the two street lamps.
    bright=np.maximum(y-.51,0)
    y+=.063*bloom(bright,20*S)+.104*bloom(bright,52*S)
    if f>=84:y+=.17*bloom(bright,9*S)
    y=cv2.GaussianBlur(y,(0,0),.30*S)
    # Compress extreme highlights without clipping the smaller steel glints.
    y=np.minimum(y,.965)
    y-=.21*np.maximum(y-.79,0.)
    rg=np.random.default_rng(12630+f)
    noise=rg.standard_normal(y.shape,dtype=np.float32)
    bnoise=rg.standard_normal((round(1080*S*.61),round(1920*S*.61)),dtype=np.float32)
    noise=.92*noise+.527*normal(bnoise,y.shape)
    amt=np.sqrt(np.clip(y*(1.-y),0,.25))*.034
    y+=noise*(amt+.0011)*np.minimum(y*85.,1.)*settings.get('grain',1.)
    y=y.clip(0.,1.)
    rgb=cv2.cvtColor(y,cv2.COLOR_GRAY2RGB)
    for x,cy,green,a in tags:
        rx,ry=round(x*S),round(cy*S)
        q=round(S*4.75)
        color=np.array([.46,.91,.665] if green else [.95,.345,.406],np.float32)
        rgb[ry-q:ry+q,rx-q:rx+q]=color*a
        cv2.line(rgb,(rx-q+2,ry-q+2),(rx+q-2,ry+q-2),(.033,.039,.044),max(1,round(S*.84)))
        cv2.line(rgb,(rx-q+2,ry+q-2),(rx+q-2,ry-q+2),(.033,.039,.044),max(1,round(S*.84)))
        rgb[ry+q+round(4*S):ry+q+round(6*S),rx-q:rx+q]=color*.53*a
    rgb[:round(107*S)]=0;rgb[round(974*S):]=0
    return rgb
if __name__=='__main__':
    folder=Path(sys.argv[1]);dst=Path(sys.argv[2]);dst.mkdir(exist_ok=True,parents=True)
    S=float(sys.argv[3])
    for fn in sys.argv[4:]:
        rr=render(folder,int(fn),S)
        save_png(str(dst/('intro_%04d.png'%int(fn))),np.clip(rr[:,:,::-1]*255+.5,0,255).astype(np.uint8))
        print('Title frame',fn,flush=True)
