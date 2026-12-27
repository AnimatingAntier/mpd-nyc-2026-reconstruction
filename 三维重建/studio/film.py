"""Photochemical finishing from the CG beauty, coverage, Z and keyframed anchors.
Inputs are rendered scene passes and their camera controls. No reference movie is read.
All pixel work uses floating-point values until final encoding.
"""
from pathlib import Path
import telemetry,atmosphere,desk
import math,os,json,sys,time,functools
from math import pi,sin,cos,sqrt,exp
from functools import lru_cache
import cv2,numpy as np,OpenEXR as exr
cv2.setNumThreads(4)
P=Path(__file__).resolve().parent;ROOT=P.parent
def readraw(path,aux=False):
    e=exr.File(str(path),separate_channels=True)
    planes={n:x.pixels for part in e.parts for n,x in part.channels.items()}
    def arr(n):return planes[n].astype('float32')
    def pack(y,a,z):
        if not aux:return y,a,z
        extra={}
        for channel in ('Air','Cast','Ray','Grid','Press','Fleck'):
            for name in (channel,'Film.'+channel+'.X','Film.'+channel+'.V','Film.'+channel+'.R','Film.'+channel):
                if name in planes:extra[channel]=arr(name);break
        return y,a,z,extra
    if 'Y' in planes:return pack(arr('Y'),arr('A'),arr('Z'))
    k='Film.Combined.'
    v=arr(k+'G')*.7152+arr(k+'B')*.0722+arr(k+'R')*.2126
    return pack(v,arr(k+'A'),arr('Film.Depth.Z'))
def condense(path,dst):
    # The scene is monochrome. Preserve depth for occluding effects and coverage for skies.
    l,a,z,extra=readraw(path,aux=True)
    attr={'compression':exr.ZIP_COMPRESSION,'type':exr.scanlineimage}
    channels={'Y':l.astype('float16'),'A':a.astype('float16'),'Z':np.minimum(z,60000.).astype('float16')}
    for name,values in extra.items():channels[name]=values.astype('float16')
    dst=Path(dst);dst.parent.mkdir(exist_ok=True,parents=True)
    exr.File(attr,channels).write(str(dst))
def clip(t):return np.clip(t,0.,1.)
def smooth(a,b,t):
    q=clip((t-a)/(b-a));return q*q*(3.-2.*q)
def resize(a,w,h=None,method=cv2.INTER_LINEAR):
    return cv2.resize(a,(max(1,round(w)),max(1,round(h or w*a.shape[0]/a.shape[1]))),interpolation=method)
def blur(y,sigma):
    if sigma<.23:return y
    n=max(1,round(sigma*.39))
    u=resize(y,y.shape[1]/n,method=cv2.INTER_AREA) if n>1 else y
    v=cv2.GaussianBlur(u,(0,0),sigma/n)
    return resize(v,y.shape[1],y.shape[0]) if n>1 else v
@lru_cache(10)
def mist(seed):
    rng=np.random.default_rng(seed)
    tex=np.zeros((1024,1024),np.float32)
    for j in range(8):
        n=6*2**j
        field=rng.standard_normal((n,n),dtype='float32')
        tex+=resize(field,1024,1024,cv2.INTER_CUBIC)*(2**(-.59*j))
    return ((tex-tex.mean())/tex.std()).astype('float32')
def texture(n,u,v):
    return cv2.remap(n,u.astype('float32'),v.astype('float32'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)

def sky(y,z,d,f,alpha):
    """Depth-dependent night haze and the light scattering between towers."""
    h,w=y.shape
    a=min(w,1472);b=round(h*a/w)
    v,u=np.mgrid[0:b,0:a].astype('float32')
    u=u/a;v=v/b
    t=d.get('speed',.6)*f/24.
    dev=d.get('spread',1.)
    n=mist(int(d.get('seed',83)))
    x=1019*u+t*41.21;y1=v*577.+t*25.+134.765
    n1=texture(n,x*.813+33.,y1*1.11+456.)
    n2=texture(n,x*1.781-2.1+21.*n1,y1*1.912+t*31.+14.*n1)
    n3=texture(n,x*3.174-7.+n2*21.,y1*3.264+t*36.+n1*3.)
    amp=d.get('amount',1.)
    q=((u-d.get('u',.5))/d.get('w',.426))**2+((v-d.get('v',.3))/d.get('h',1.004))**2
    gamma=np.exp(-q)
    hot=d.get('hot',.737);cold=d.get('cold',.33)
    base=(hot-cold)*gamma+cold
    if d.get('cloud2',0.)>0.:
        # A second lamp behind the crossing and a lower bank behind the
        # cornice. They obey the same holdout as the principal night sky.
        base+=d['cloud2']*np.exp(-((u-d['u2'])/d['w2'])**2-((v-d['v2'])/d['h2'])**2)
        base+=d['cloud3']*np.exp(-((u-d['u3'])/d['w3'])**2-((v-d['v3'])/d['h3'])**2)
    fogtex=base+(.041*n1+.035*n2+.014*n3)*dev
    height=d.get('height',0.)
    if height:fogtex*=clip(1.-v*height)
    fg=resize(fogtex,w,h)
    softness=d.get('bokeh',.00123)*w
    att=1.-np.exp(-clip((z-d.get('near',11.9))/d.get('fall',21.)*.235)*4.256)
    if d.get('use_coverage',0):
        # A stochastic Z sample cannot represent an out-of-focus silhouette.
        # Use the antialiased alpha channel for transparent, defocused edges.
        coverage=clip(blur(alpha,w*d.get('edge',.00083)))
        att=(1.-coverage)*.986+coverage*np.where(z>500.,0.,att)
    bgmask=smooth(.006,.151,att)
    if softness>.35:
        # Refocus distant plates without darkening edges of the foreground.
        m=blur(bgmask,softness)
        y+=bgmask*clip(m*5.)*(blur(y*bgmask,softness)/np.maximum(m,.086)-y)*.726
        att=blur(att,min(2.389,softness))
    y+=amp*att*(fg-y)*np.where(fg<y,.346,1.).astype('float32')

def fog(y,z,d,f):
    # A plume is projected from its Blender empty. Each octave has its own transport velocity.
    amp=float(d.get('amount',1.))
    if amp<.0001:return
    h,w=y.shape
    unit=d.get('unit',1.)*d.get('scale',1.)*w
    sx=max(.1,unit*d.get('w',1.4));sy=max(.1,unit*d.get('h',.86))
    u,v=d['u']*w,d['v']*h
    x0,x1=max(0,int(u-1.82*sx)),min(w,int(u+1.82*sx+2))
    y0,y1=max(0,int(v-1.93*sy)),min(h,int(v+1.42*sy+2))
    if x1<=x0 or y1<=y0:return
    div=max(1,w/1230.)
    yy,xx=np.mgrid[0:max(2,round((y1-y0)/div)),0:max(2,round((x1-x0)/div))].astype('float32')
    xx=(xx*div-u+x0)/sx;yy=(yy*div-v+y0)/sy
    spread=d.get('spread',.6);t=d.get('speed',.8)*f/24
    angle=d.get('angle',0)*pi/180.
    if angle:xx,yy=cos(angle)*xx+sin(angle)*yy,cos(angle)*yy-sin(angle)*xx
    seed=int(d.get('seed',37));n=mist(seed)
    X=(xx*300+520+t*41);Y=(yy*240+311+t*97)
    xdev=texture(n,X*.78+126,Y*.86+24)
    ydev=texture(n,811-X*.93,Y*1.11-67)
    x2=xx+spread*.168*xdev+.065*np.sin(t*2.+yy*3.1)
    y2=yy+spread*.132*ydev
    shape=np.exp(-np.maximum(.0,2.34*x2*x2+2.252*y2*y2))
    px=X*1.65+t*57.+xdev*59.*spread;py=Y*1.826+t*96.+ydev*82.*spread
    edge=texture(n,px,py)
    light=texture(n,py*1.631+121.-t*88.,px*1.314-40.+edge*13.)
    c=shape*np.maximum(.05,1.+(.49*edge+.31*light)*spread)**1.94
    c*=1.-smooth(1.05,1.39,yy)
    c*=1.-smooth(1.23,1.79,np.abs(xx))
    c=resize(c,x1-x0,y1-y0)
    z0=d.get('depth',0)
    if z0>0:
        dep=z[y0:y1,x0:x1]
        near=1.-smooth(-d.get('softness',.65),.188,dep-z0)
        a=1.-d.get('occlusion',.94)*near
        c*=blur(a,.00064*w)
    dest=y[y0:y1,x0:x1]
    dest+=(d.get('white',1.)-dest)*(1.-np.exp(-c*amp*1.58))
def optical(y,amount,highlight):
    if amount<1.e-3:return y
    w=y.shape[1];small=resize(y,min(1592,w),method=cv2.INTER_AREA);s=small.shape[1]/1920
    b=np.maximum(small-.384,0.)
    b=b*(1.+1.16*b)
    high=resize(highlight,small.shape[1],small.shape[0],cv2.INTER_AREA)
    mask=b+.119*np.minimum(np.log1p(high*1.33),2.85)
    plate=.095*blur(mask,4.3*s)+.239*blur(mask,17*s)+.34*blur(mask,57*s)+.231*blur(mask,123*s)
    g=resize(plate,w,y.shape[0])
    y+=amount*g*(1.01-y*.814)
    return y
@lru_cache(5)
def falloff(w,h):
    yy,xx=np.ogrid[-1:1:h*1j,-1:1:w*1j]
    return np.minimum(1.,(xx**2+.72*yy**2)**1.37).astype('float32')

def scanline(y,d,f):
    """Vertical rolling readout. Delay bands sample only the current 3D view."""
    h,w=y.shape
    amp=d.get('amount',.5)
    if amp<.005:return
    w0=d.get('w',.21);h0=d.get('h',.56)
    u=d['u'];v=d['v']
    base=y.copy()
    rng=np.random.default_rng(int(d['seed'])*91+f)
    for j in range(4):
        tempo=f-j*.79
        q=np.interp(tempo,[1483,1487,1490,1491,1494,1498,1502],[.466,.606,.674,.71,.753,.636,.612])
        b=np.interp(tempo,[1482,1484,1487,1490,1494,1498,1501],[1.28,1.036,.621,.379,.141,-.036,-.268])
        x=float(q)+u-.618+(.069 if j==2 else -.062 if j==3 else 0.)
        y0=float(b)+v-.531
        ww=w0*[.75,.37,.43,.28][j]*d.get('span',1.);hh=h0*[.866,1.17,.784,.688][j]
        l=max(0,int(w*(x-ww*.719)));r=min(w,int(w*(x+ww*.719)))
        t=max(0,int(h*(y0-hh*.73)));e=min(h,int(h*(y0+hh*.73)))
        if l>=r-2 or t>=e-2:continue
        yy,xx=np.mgrid[t:e,l:r].astype('float32')
        u0=(xx/w-x)/ww;v0=(yy/h-y0)/hh
        def bands(n):return cv2.resize(rng.standard_normal((1,n),dtype=np.float32),(r-l,1),interpolation=cv2.INTER_NEAREST)
        n1=bands(15);n2=bands(91);n3=bands(round(ww*1571));n4=bands(round(ww*549.))
        att=clip(2.165-3.99*np.abs(u0+.062*n1+.017*n3))*clip(2.29-3.97*np.abs(v0+.046*n1+.018*n2+.008*n3))
        roll=.056*np.sin(v0*3.8)+.043*np.sin(v0*9.)+.021*np.cos(v0*19.)
        dx=ww*w*(roll+n1*.099+n2*.023+n3*.004)
        dy=hh*h*(v0*(.866+n2*.048)+.29*n1+.056*n2+.021*n4+.013*n3)
        sample=cv2.remap(base,xx+dx,yy-dy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)
        sample=np.maximum(sample*.844,cv2.blur(sample,(1,max(1,int(.069*h))))*1.08)
        sample=sample*clip(.79+.211*n4)+clip((np.abs(n1)-.8)*.32)*clip(.7+n3*.29)
        # Repeated vertical segments of the exposed LED diffuser kink inside the readout.
        if 'burn' in d:
            peak=cv2.dilate(base,np.ones((max(1,int(h*.157)),1),np.uint8))
            drag=cv2.remap(peak,xx+(w*.071+dx*.54),yy-dy*.49,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)
            beat=np.interp(tempo,[1483,1486,1489,1491,1494,1496,1499],[.14,.78,1.,.52,.46,.226,0.])
            band=clip(.784+.494*n1+.19*n2+.131*n4)*clip(.207+n3*.093+.118*np.abs(n2)+.419*np.abs(n1))
            sample=np.maximum(sample,drag*band*beat*d['burn'])
            tear=clip(.53+.32*n1+.07*n2+.043*n4)
            sample+=np.maximum(.0,tear-sample)*.161*beat*clip(.861-np.abs(v0))
            # Stagger the leading and trailing rows by blocks instead of a uniform vertical stretch.
            block=cv2.resize(rng.standard_normal((17,5),dtype=np.float32),(r-l,e-t),interpolation=cv2.INTER_NEAREST)
            sample=clip(sample*(.927+.16*block))
        target=y[t:e,l:r]
        amt=att*amp*clip(.397+n3*.111+.178*np.abs(n4)+.43*np.abs(n1))
        target+=amt*(np.maximum(target*[.484,.561,.727,.411][j],sample)-target)
def packet_loss(y,d,f):
    """Breaks small groups of scan lines, independently in horizontal cells.
    Coordinates, weight and block size belong to the Empty. The input is the live 3D render.
    """
    h,w=y.shape
    u,v=d['u']*w,d['v']*h
    unit=d.get('unit',1.)*d.get('scale',1.)*w
    a=d.get('w',.68)*unit;b=d.get('h',.4)*unit
    amp=d.get('amount',1.)
    if amp<.001 or a<=.5 or b<=.5:return
    l,r=max(0,int(u-a*1.363)),min(w,int(u+a*1.381))
    t,e=max(0,int(v-b*.712)),min(h,int(v+b*.722))
    if l>=r or t>=e:return
    sub=y[t:e,l:r];yy,xx=np.mgrid[t:e,l:r].astype('float32')
    rng=np.random.default_rng(1296*(int(d.get('seed',41))+783)+f)
    # Nested cells create short islands of interference and longer stretches of intact detail.
    def noise(xw,yw,inter=cv2.INTER_NEAREST):
        nx=max(2,round((r-l)/xw));ny=max(2,round((e-t)/yw))
        return cv2.resize(rng.random((ny,nx),dtype='float32'),(r-l,e-t),interpolation=inter)
    k=w/1920.*d.get('cell',1.)
    gate=noise(26*k,12*k,cv2.INTER_LINEAR)
    halved=noise(7*k,2.3*k)
    micro=noise(3.4*k,1.02*k)
    focus=clip(1.573-(abs((xx-u)/a)**1.82+abs((yy-v)/b*1.955)**1.85)*1.53)
    intensity=focus*clip(.231+.998*gate+.372*micro)*amp
    rift=noise(65*k,3.2*k)-.5
    motion=noise(153*k,6*k)-.5
    shift=rift*a*.157+motion*a*.087+(halved-.5)*k*7.2
    sm=cv2.remap(y,xx+shift*intensity,yy+(micro-.5)*k*2.68*intensity,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    eroded=clip((gate*.53+halved*.34+micro*.36-.527)*4.75)
    nr=clip((noise(7*k,1.1*k)-.783)*6.3)
    spall=clip((sm-.28)*1.74+.27)*(.568+.602*halved)
    paper=clip(sm*(.39+.421*micro)+spall*.426+.42*nr*np.maximum(sm,0.)**.54+.073*nr)
    target=paper*(.42+.58*eroded)+(.139+.86*eroded)*clip(sm*1.3)**3*.36
    sub+=clip(intensity)*(target-sub)
def wet_reflections(y,z,d,f,o):
    """Fine-scale light breakup on the road, limited by source depth and camera tilt."""
    h,w=y.shape
    t=round(h*d.get('top',.831))
    if t>=h:return
    u,v=np.meshgrid(np.arange(w,dtype='float32')/w,np.arange(t,h,dtype='float32')/h)
    dep=z[t:h,:];road=y[t:h,:]
    z0=d.get('distance',30.)
    a=clip((v-d.get('top',.831))/.036)*smooth(-.021,.253,(z0-dep)/z0+.17)
    n=mist(int(d.get('seed',768)))
    # Cast each ray down to the rest surface, so the pattern follows the street.
    def ray(i):return o['forward'][i]+o['width']*((u-.5)*o['right'][i]+(.5-v)*(h/w)*o['up'][i])
    depth=(d.get('level',-.168)-o['eye'][2])/np.minimum(-.018,ray(2))
    px=(o['eye'][0]+ray(0)*depth)*d.get('pitch',448.)+3211.
    py=(o['eye'][1]+ray(1)*depth)*d.get('pitch',448.)*.93+4533.
    a*=1.-smooth(.099,.457,np.abs(dep-depth))

    grit=texture(n,px,py)+.521*texture(n,1.57*px,1.49*py)
    n2=texture(n,px*.394,py*.292)
    gleam=clip((grit*.83+n2*.74-.186)*2.)
    amp=a*d.get('amount',.817)
    road+=amp*(np.maximum(road-.031,0.)*(.235*grit-.509+.144*n2)+gleam**4*.078*clip((road-.128)*4.))
    # Wet-surface polarizer. Use the actual road intersection from the lens, so
    # cones and railings retain their specular highlights during a tracking shot.
    if d.get('polarize',0.)>0.:
        block=a*d['polarize']
        grain=clip(.83+.108*grit+.061*n2)
        floor=d.get('floor',.065)*grain
        gloss=np.maximum(road,0.)*(.129+.156*grain**3)
        toned=floor+gloss/(1.+gloss*6.49)
        road+=block*(toned-road)
        np.maximum(road,0.,out=road)
    if d.get('glint',0.)>0.:
        light=np.exp(-((u-d.get('glint_u',.89))/d.get('glint_w',.17))**2)
        if d.get('polarize',0.)>0:
            light+=.661*np.exp(-((u-.064)/.052)**2)
        road+=a*light*d['glint']*clip(1.-road)*(.037+.821*gleam**5*clip(.271+.571*grit))
def tape_echo(y,d,f):
    h,w=y.shape
    u,v=d['u']*w,d['v']*h
    unit=d.get('unit',1.)*d.get('scale',1.)*w
    a=d.get('w',.68)*unit;b=d.get('h',.4)*unit
    amp=d.get('amount',1.)
    if amp<.0001 or a<=1 or b<=1:return
    l,r=max(0,int(u-a*1.36)),min(w,int(u+a*1.38))
    t,e=max(0,int(v-b*.61)),min(h,int(v+b*.62))
    if l>=r or t>=e:return
    sub=y[t:e,l:r];yy,xx=np.mgrid[t:e,l:r].astype('float32')
    rng=np.random.default_rng((int(d.get('seed',4))+833)*1015+f)
    vh=(yy-v)/b;dist=(xx-u)/a
    att=clip(2.48-4.65*abs(vh))*clip(1.86-1.85*abs(dist))
    disp=rng.standard_normal((e-t,1),dtype='float32')
    disp=.55*disp+.71*cv2.GaussianBlur(disp,(1,7),1.33)+rng.uniform(-.4,.4)
    dev=a*(.215*disp+.048*np.sin(vh*61.))*att*amp
    smear=cv2.remap(y,xx+dev,yy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    smear=np.maximum(smear,cv2.blur(smear,(max(1,int(a*.357)),1))*1.302)
    sub+=(np.maximum(sub*.76,smear)-sub)*amp*att
    sub+=np.abs(disp)*att*amp*.112


def flutter(y,d,f):
    """A band-limited digital ripple. Remaps the current CG exposure only."""
    h,w=y.shape
    amount=d.get('amount',1.)
    if amount<=.0001:return
    u=d['u']*w;v=d['v']*h
    unit=d.get('unit',1.)*d.get('scale',1.)*w
    a=unit*d.get('w',.513);b=unit*d.get('h',.314)
    l=max(0,int(u-1.44*a));r=min(w,int(u+1.44*a));i=max(0,int(v-.74*b));j=min(h,int(v+.74*b))
    if l>=r or i>=j:return
    yy,xx=np.mgrid[i:j,l:r].astype('float32')
    x=(xx-u)/a;t=(yy-v)/b
    base=mist(int(d.get('seed',18)))
    flow=texture(base,311+x*253+f*7.16,117+t*547+f*5.18)
    noise=texture(base,220+x*48+f*10.3+4.*flow,571+t*1448+13.*flow+f*22.1)
    fine=texture(base,771+x*125+flow*55-f*1.264,111+t*5378+23.*noise+f*14.)
    amp=smooth(.7,.165,abs(t+.046*flow))*smooth(1.234,.41,abs(x))*amount
    dx=a*amp*(.197*noise+.063*flow+.081*fine+.27*np.sin(9.1*t+f*.77))
    dy=b*amp*(.033*flow+.016*noise+.0041*fine)
    sample=cv2.remap(y,xx+dx,yy+dy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    rays=cv2.blur(sample,(max(1,round(w*.029)),1))
    glitch=np.maximum(sample,rays*.694)+fine*.025
    hot=np.maximum(0.,glitch-.121)
    sub=y[i:j,l:r]
    sub+=(glitch-sub)*amp+.295*amp*hot

def shadows(y,z,d,f):
    # Project the depth pass into the scattering volume along the backlight.
    # Increasing source size softens the penumbra towards the top of the frame.
    h,w=y.shape;a=min(w,1320);b=round(h*a/w)
    depth=d.get('near',7.9)
    occl=1.-smooth(depth-.541,depth+.834,z)
    aov=resize(occl,a,b,cv2.INTER_AREA)
    dx=d.get('w',.32)*a;dy=math.tan(math.radians(d.get('angle',0.)))*dx
    radius=d.get('radius',.024)*a
    accum=np.zeros_like(aov);energy=0.
    ns=42;u=-1
    for i in range(ns):
        t=((i+.6)/ns)**1.51
        sig=round(t*12)
        if sig!=u:
            m=blur(aov,.76+radius*(sig/12.)**1.33);u=sig
        L=np.float32([[1.,0.,t*dx],[0.,1.,t*dy]])
        wt=(1.-t*t)*(.47+.53*min(1.,t*7.1))
        accum+=cv2.warpAffine(m,L,(a,b),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)*wt
        energy+=wt
    dark=resize(smooth(.008,.539,accum/energy),w,h)
    light=clip(1.-.681*occl)*d.get('amount',.6)
    y*=1.-dark*light
def mosaic(y,d,f):
    """Glitched, perforated error display. A 3D anchor supplies its dimensions."""
    amount=d.get('amount',1.)
    if amount<.001 or d.get('depth',.01)<0:return
    h,w=y.shape;x=d['u']*w;v=d['v']*h
    unit=d.get('unit',1.)*w
    sx=d.get('w',1.)*unit;sy=d.get('h',.4)*unit
    pitch=d.get('step',.126)*unit
    radius=1.+.51*(abs(sx)+abs(sy))+pitch
    l=max(0,int(x-radius));r=min(w,int(x+radius+1));t=max(0,int(v-radius));b=min(h,int(v+radius+1))
    if r<=l or b<=t:return
    j,i=np.mgrid[t:b,l:r].astype('float32')
    p=max(1.,pitch*.25)
    dx=(np.floor((i-x)/p)+.5)*p;dy=(np.floor((j-v)/p)+.5)*p
    a=math.radians(d.get('angle',0.));phase=d.get('scroll',0.)
    u=(dx*cos(a)+dy*sin(a))/max(1.,sx)+.5
    q=(dy*cos(a)-dx*sin(a))/max(1.,sy)*2.
    k=d.get('tip',1.)
    shape=np.float32((u>=0)&(u<=1)&(np.abs(q)<=(u+(1.-u)*k)))
    if d.get('cut_away',0.):
        shape*=np.float32(q>-.981+np.maximum(0.,u-.31)*1.637)
    # Grid distortion is an effect of the signal, independent of object albedo.
    sgn=d.get('seed',0)
    tile=(np.floor(dx/pitch+phase)+np.floor(dy/pitch)+sgn)%2
    row=.5+.5*np.sin(np.floor(dy/p)*1.912+sgn*87.4+f*.619)
    cell=.5+.5*np.sin(np.floor(dx/p)*23.17+sgn*91.2+np.floor(dy/p)*6.136+f*.11)
    pattern=clip(.181+.127*cell+.069*row+tile*.51)
    dist=np.hypot(((i-x)/p)%1.-.5,((j-v)/p)%1.-.5)
    pattern*=.479+.521*smooth(.059,.197,dist)
    mask=blur(shape,.33)*(min(1.,amount))
    area=y[t:b,l:r]
    area+=mask*(clip(pattern*d.get('gain',1.)+area*.16)-area)

def halation(y,d):
    h,w=y.shape;r=d.get('width',.031)*w
    u=int(d.get('u',.5)*w);v=int(d.get('v',.5)*h)
    r1=int(r*5.6)+2
    l=max(0,u-r1);t=max(0,v-r1);x=min(w,u+r1);b=min(h,v+r1)
    if x-l<1 or b-t<1 or d.get('depth',1.)<0:return
    j,i=np.mgrid[t:b,l:x].astype('float32')
    i=(i-u)/max(r,.5713);j=(j-v)/max(r,.5713)
    m=i*i+j*j
    a=.141*np.exp(-m*.172)+.481*np.exp(-m*1.333)+.73*np.exp(-m*9.37)
    a+=.167*np.exp(-i*i*.171-j*j*83.)+.079*np.exp(-i*i*62.-j*j*.314)
    mask=a*d.get('amount',.381)
    y[t:b,l:x]+=mask*(1.-y[t:b,l:x])
def curved_lens(y,d):
    # Radial lens distortion after optics, applied only to the new camera image.
    h,w=y.shape
    v,u=np.mgrid[0:h,0:w].astype('float32')
    x=d.get('u',.5)*w;z=d.get('v',.5)*h
    u-=x;v-=z
    r=(u*u+v*v)*(4./(w*w))
    k=d.get('strength',.491)
    zoom=d.get('zoom',1.)
    m=(1.+r*k+.127*k*r*r)/zoom
    return cv2.remap(y,u*m+x,v*m+z,cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT)

def lens_diffusion(y,d):
    """Diffusion filter and horizontal flare with adjustable glass pitch."""
    amp=d.get('amount',1.)
    if amp<=.001:return
    h,w=y.shape
    k=d.get('radius',.0018)
    focus=blur(y,w*k)
    y+=np.clip(amp*d.get('soft',.49),0.,1.)*(focus-y)
    glow=blur(clip((focus-d.get('threshold',.336))*1.584),w*d.get('radius_glow',.0174))
    streaks=d.get('flare',.41)
    if streaks>0:
        down=resize(np.maximum(focus-.431,.0),min(w,1460),method=cv2.INTER_AREA)
        band=cv2.GaussianBlur(down,(1,9),sigmaX=.1,sigmaY=d.get('height',.00289)*down.shape[1])
        width=d.get('width',.168)
        flame=cv2.blur(band,(max(1,round(down.shape[1]*width)),1))*.522
        flame+=cv2.blur(band,(max(1,round(down.shape[1]*width*2.731)),1))*.747
        y+=(1.-y)*resize(flame,w,h)*streaks*amp
    y+=(1.-y)*glow*d.get('halo',.43)*amp
def develop(lum,alpha,z,info,aux=None):
    f=info['frame'];h,w=lum.shape
    exp2=2.**info.get('exposure',0.)
    x=np.maximum(lum,0)*exp2
    y=(x/(x+.68))**(.592*info.get('contrast',1.))
    haze=info.get('haze',0.)
    if haze>0:y+=(1.-y)*haze*clip((z-6)/86)
    y+=info.get('lift',0.)
    for d in info['fx']:
        if d['fx_type']=='silver':
            # Steepen the mid-tones and bias the specular rolloff, before light scatter.
            t=clip(y)**d.get('contrast',1.41)*d.get('amount',1.)
            y=np.where(t<.69,t,.69+.307*(1.-np.exp(-np.maximum(t-.69,0.)/.307)))
        if d['fx_type']=='sky':sky(y,z,d,f,alpha)
    atmosphere.composite(y,z,info,alpha)
    if any(o['fx_type'] in ('river_air','line_delay','near_focus','silver_spread') for o in info['fx']):
        import span_optics
        span_optics.apply(y,z,alpha,info)
    for d in info['fx']:
        if d['fx_type']=='vapor':fog(y,z,d,f)
    for d in info['fx']:
        if d['fx_type']=='mosaic':mosaic(y,d,f)
        if d['fx_type']=='shadows':shadows(y,z,d,f)
        if d['fx_type']=='scanline':scanline(y,d,f)
        if d['fx_type']=='shred':tape_echo(y,d,f)
        if d['fx_type']=='breakup':packet_loss(y,d,f)
        if d['fx_type']=='street_reflection':wet_reflections(y,z,d,f,info['optics'])
        if d['fx_type']=='ripple':flutter(y,d,f)
        if d['fx_type']=='glass_wake':
            import liberty_glass
            liberty_glass.wave(y,z,d,f)
        if d['fx_type']=='lamp_drags':
            import walk_effect
            walk_effect.drags(y,d,f)
    streaks=info.get('streaks',0.)
    if streaks>.0001:
        band=resize(np.maximum(y-.596,0.),min(w,1176),method=cv2.INTER_AREA)
        t=band.shape[1];q=blur(band,t*.0041)
        streak=cv2.blur(q,(round(t*.133),1))*.66+cv2.blur(q,(round(t*.433),1))*.887
        y+=(1.-y)*resize(streak,w,h)*streaks
    for d in info['fx']:
        if d['fx_type']=='escape_gate':
            import fire_film
            fire_film.stocks(y,z,alpha,info,aux or {},d)
    y=optical(y,info.get('glare',1.),x)
    for d in info['fx']:
        if d['fx_type']=='street_haze':
            import cycle_drift
            cycle_drift.landing(y,z,alpha,d,info,aux or {})
        if d['fx_type']=='crown_beam':
            import cycle_optics
            cycle_optics.crown(y,z,alpha,d,info,aux or {})
        if d['fx_type']=='cross_beam':
            import cycle_beam
            cycle_beam.crossing(y,z,alpha,d,info,aux or {})
    for d in info['fx']:
        if d['fx_type']=='blank' and d.get('amount',0.)>0.:
            a=int((d['v']-.5*d['h'])*h);b=int((d['v']+.5*d['h'])*h)
            l=int((d['u']-.5*d['w'])*w);r=int((d['u']+.5*d['w'])*w)
            p=y[max(0,a):max(0,b),max(0,l):max(0,r)]
            p*=1.-d['amount']*(1.-smooth(.136,.474,p)*d.get('highlights',.91))
        if d['fx_type']=='cross_glare':
            import cycle_beam
            cycle_beam.return_glow(y,alpha,d,info)
        if d['fx_type']=='street_delay':
            import cycle_drift
            cycle_drift.delay(y,d,f)
        if d['fx_type']=='cross_delay':
            import cycle_beam
            cycle_beam.delay(y,d,f)
        if d['fx_type']=='barrel':y=curved_lens(y,d)
        if d['fx_type']=='halation':halation(y,d)
        if d['fx_type']=='diffusion':lens_diffusion(y,d)
        if d['fx_type']=='turn_light':
            import spindle_print
            spindle_print.shaft(y,z,alpha,d,info)
        if d['fx_type']=='walk_lens':
            import walk_effect
            walk_effect.lens(y,z,d,f)
        if d['fx_type']=='crossing_lens':
            import liberty_lens
            liberty_lens.focus(y,z,d,info)
        if d['fx_type']=='chased_alloy':
            import liberty_foil
            liberty_foil.polish(y,z,alpha,d,info)
        if d['fx_type']=='tower_grain':
            import tower_optics
            tower_optics.engrave(y,z,d,info,aux or {})
        if d['fx_type']=='tower_edge':
            import tower_optics
            tower_optics.edge(y,alpha,d,info)
        if d['fx_type']=='lens_return':
            import cycle_optics
            cycle_optics.port(y,z,d,info)
    y*=1.-info.get('vignette',.23)*falloff(w,h)
    y+=info.get('shutter_flash',0.)
    ne=info.get('negative',0.)
    if ne:y=y*(1.-ne)+(1.-y)*ne
    for d in info['fx']:
        if d['fx_type']=='escape_gate':
            import fire_film
            fire_film.optics(y,z,alpha,info,aux or {},d)
        if d['fx_type']=='turn_print':
            import spindle_print
            y=spindle_print.grain_plate(y,d,f)
    return np.clip(y,0.,.975)
def finish(y,info):
    f=info['frame'];h,w=y.shape
    k=info.get('grain',1.)
    if k>0:
        g=np.random.default_rng(64017+f)
        n=g.standard_normal((h,w),dtype='float32')*.78
        n+=resize(g.standard_normal((round(h*.592),round(w*.592)),dtype='float32'),w,h,cv2.INTER_CUBIC)*.66
        n+=resize(g.standard_normal((round(h*.197),round(w*.197)),dtype='float32'),w,h)*.24
        amt=.0023+.041*np.sqrt(np.maximum(0.,y*(1-y)))
        y=clip(y+n*amt*clip(y*61.)*k)
    return cv2.cvtColor(y,cv2.COLOR_GRAY2RGB)

def hud(rgb,info):
    h,w=rgb.shape[:2];s=w/1920.;f=info['frame']
    lines=(.536,.545,.551)
    inks=[(.79,.805,.819),(.935,.296,.397),(.381,.924,.576)]
    def coords(d):return round(d['u']*w),round(d['v']*h)
    for d in info['fx']:
        kind=d['fx_type'];amp=min(1.,d.get('amount',1.))
        if amp<=.001 or kind not in ('target','link','pin','cross'):continue
        a,b=coords(d)
        c=inks[d.get('ink',0)%3]
        r=round(w*d.get('width',.027)*d.get('scale',1.)*.5)
        t=max(1,round(s*.91))
        if kind=='link':
            u=round(d.get('bu',.85)*w);v=round(d.get('bv',.78)*h)
            layer=rgb.copy()
            end=d.get('travel',1.)
            cv2.line(layer,(a,b),(round(a+end*(u-a)),round(b+end*(v-b))),lines,t)
            cv2.circle(layer,(a,b),max(1,round(s*5.)),inks[2],-1)
            cv2.circle(layer,(u,v),max(1,round(s*3.1)),inks[2],-1)
            cv2.addWeighted(rgb,1.-amp,layer,amp,0,dst=rgb)
            continue
        x0,x1=max(0,a-r*2-round(92*s)),min(w,a+r*2+round(120*s))
        y0,y1=max(0,b-r*2-round(43*s)),min(h,b+r*2+round(52*s))
        if x1<=x0 or y1<=y0:continue
        o=rgb[y0:y1,x0:x1];p=o.copy()
        x,y=a-x0,b-y0;r=max(1,r)
        if kind=='pin':
            tri=np.int32([(x-r,y-r),(x+r,y-r),(x,y+r+1)])
            cv2.fillConvexPoly(p,tri,c)
        elif kind=='cross':
            cv2.line(p,(x-r,y),(x+r,y),c,t);cv2.line(p,(x,y-r),(x,y+r),c,t)
        else:
            if d.get('filled',0):
                cv2.rectangle(p,(x-r,y-r),(x+r,y+r),c,-1)
                k=max(1,round(r*.39))
                for j in [-1,1]:cv2.line(p,(x-k,y+j*k),(x+k,y-j*k),(.088,.071,.073),max(1,t*2))
            elif r<round(15*s):
                cv2.rectangle(p,(x-r,y-r),(x+r,y+r),c,-1)
                k=round(r*.47)
                for j in [-1,1]:cv2.line(p,(x-k,y+j*k),(x+k,y-j*k),(.88,.87,.85),t)
                for j in [1.55,2.01]:cv2.line(p,(x-round(r*.5),y+round(j*r)),(x+round(r*.6),y+round(j*r)),(.56,.56,.56),2*t)
            else:
                cv2.rectangle(p,(x-r,y-r),(x+r,y+r),(.473,.473,.473),t)
                cv2.rectangle(p,(x-r,y+r+1),(x-r+round(21*s),y+r+round(17*s)),(.513,.513,.513),t)
                if d.get('ink',0):
                    k=max(1,round(3.1*s))
                    cv2.circle(p,(x,y),k,c,-1)
                if d.get('label'):
                    cv2.putText(p,d['label'],(x-r+round(s*6),y+r+round(13*s)),cv2.FONT_HERSHEY_SIMPLEX,max(.08,s*.327),(.728,.726,.721),max(1,round(s)),cv2.LINE_AA)
                    if d['ink']!=0:cv2.putText(p,'//_ /0',(x-r,y+r+round(24*s)),cv2.FONT_HERSHEY_SIMPLEX,max(.08,s*.268),(.558,.558,.558),t)
        cv2.addWeighted(o,1.-amp,p,amp,0,dst=o)
    return rgb
def frame(path,width=0,over=None,settings=None):
    path=Path(path)
    info=json.loads(path.with_suffix('.json').read_text(encoding='utf-8'))
    info=desk.prepare(info,settings)
    if over:info.update(over)
    l,a,z,aux=readraw(path,aux=True)
    if width and width!=l.shape[1]:
        l,a=[resize(v,width,method=cv2.INTER_AREA) for v in (l,a)]
        z=resize(z,width,method=cv2.INTER_NEAREST)
        aux={n:resize(v,width,method=cv2.INTER_AREA)for n,v in aux.items()}
    if any(d['fx_type']=='lockup' for d in info['fx']):
        import lockup
        y=lockup.composite(l,a,info)
        return finish(desk.trim(y,info),info)
    y=desk.trim(develop(l,a,z,info,aux),info)
    rgb=telemetry.draw(hud(finish(y,info),info),info)
    for d in info['fx']:
        if d['fx_type']=='postneg' and d['amount']>.001:
            rgb=clip(rgb+d['amount']*(1.+d.get('lift_black',0.)-2.*rgb))
    if not np.isfinite(rgb).all():raise FloatingPointError('Optical pass contains a non-finite value: '+str(path))
    return np.clip(rgb,0.,1.,out=rgb)
def save(path,rgb):
    file=Path(path)
    file.parent.mkdir(exist_ok=True,parents=True)
    bgr=np.uint8(clip(rgb[:,:,::-1])*255+.5)
    opt=[cv2.IMWRITE_JPEG_QUALITY,96] if file.suffix.lower() in ('.jpg','.jpeg') else []
    ok,data=cv2.imencode(file.suffix,bgr,opt)
    if not ok:raise ValueError(file)
    file.write_bytes(data.tobytes())
def main():
    src=Path(sys.argv[1]);dst=Path(sys.argv[2]);width=int(sys.argv[3])
    over=json.loads(os.environ.get('NYC_VIEW','{}'))
    for no in sys.argv[4:]:
        i=int(no);st=time.time()
        rgb=frame(src/f'F{i:04d}.exr',width,over)
        save(dst/f'F{i:04d}.jpg',rgb)
        print(i,'mean %.2f'%float(rgb.mean()*255.),'max %.3f'%rgb.max(),'%.2fs'%(time.time()-st))
if __name__=='__main__':main()
