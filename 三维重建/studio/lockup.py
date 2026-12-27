"""Optical printer for 46–48. Everything is built from curves, a lit object, alpha,
its camera controls and an independently seeded sheet of dust. Coordinates in 3840 x 1734.
The shapes of the 23 letters are drawn in ../opening/wordmark.py.
"""
from pathlib import Path
from functools import lru_cache
from math import pi,sin,cos,radians,exp,atan2
import sys,math
import numpy as np,cv2
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'opening'))
import wordmark
from outlines import Curves
from fontTools.svgLib.path import parse_path
def sm(a,b,x):
    y=max(0.,min(1.,(x-a)/(b-a)))
    return y*y*(3-2*y)
def pulse(f,x,w):
    return exp(-.5*((f-x)/w)**2)
def res(x,sh,it=cv2.INTER_LINEAR):
    return cv2.resize(x,(sh[1],sh[0]),interpolation=it)
def blur(y,sigma):
    if sigma<.23:return y
    k=max(1,round(sigma*.415));u=cv2.resize(y,None,fx=1/k,fy=1/k,interpolation=cv2.INTER_AREA) if k>1 else y
    a=cv2.GaussianBlur(u,(0,0),sigma/k)
    return res(a,y.shape) if k>1 else a
@lru_cache(1)
def mottling():
    rng=np.random.default_rng(6325)
    s=np.zeros((236,616),np.float32)
    for n in [2,4,8,16,32,64,128]:
        a=rng.standard_normal((n,round(2.22*n)),dtype=np.float32)
        s+=res(a,s.shape,cv2.INTER_CUBIC)/(n**.48)
    return s
def ambience(l,a,info):
    f=info['frame']
    knobs=next(i for i in info['fx'] if i['fx_type']=='aperture')
    Y,X=np.mgrid[0:236,0:524].astype(np.float32)
    X=X/523-(knobs['u']-.5);Y=Y/235-(knobs['v']-.5)
    def g(x,y,rx,ry,r=0):
        dx=X-float(x);dy=(Y-float(y))*.45156
        rx=float(rx);ry=float(ry)*.45156
        return np.exp(-(((dx+r*dy)/rx)**2+((dy-r*dx)/ry)**2))
    drift=(f-1576)*.642
    t=int(drift);q=drift-t
    fog=(1-q)*mottling()[:,t:t+524]+q*mottling()[:,t+1:t+525]
    fog=1.+.053*fog*knobs.get('mist',1.)
    # Return light moves from the central vanishing point towards the top of the lower left bell.
    swing=sm(1597,1610,f)
    peak=sm(1580,1590,f)
    hold=sm(1609,1618,f)
    bulb=g(  .483-.267*swing,.94-.363*pulse(f,1608,3.3),.054+.033*swing,.303,.145)
    wash=.000628+.0062*g(.49,.52,.275,.118)*hold
    wash+=g(.4,.147,.086,.169,-.38)*(.061*pulse(f,1604,5.1)+.0027)
    wash+=bulb*(.079*peak*(1.-swing)+.785*swing+.554*pulse(f,1609,2.87))*knobs.get('edge',1.)
    wash+=g(.192,.535,.096,.121,-.123)*.896*pulse(f,1608.6,3.52)
    wash+=g(.10,.363,.193,.198)*.29*pulse(f,1607.72,2.89)
    wash+=g(.719,.046,.075,.262,-.58)*.015*hold
    wash+=g(.274,.118,.057,.293,-.051)*.044*pulse(f,1591,4.3)
    wash+=g(.542,.433,.239,.153)*.0061*pulse(f,1582,4.7)
    wash+=g(.977,.926,.08,.147)*.018*pulse(f,1605,3.5)
    wash*=1.-.948*g(.433,.617,.179,.317)*pulse(f,1607,5.65)
    wash*=fog*knobs['amount']
    # A moving scrim masks part of the return light. Model energy and clear film
    # coverage are mixed first, then pushed through the same silver shoulder.
    center=g(.49,.45,.194,.358)
    left=g(.159,.502,.167,.815,.155)
    right=g(.754,.652,.206,.748,-.21)
    spoty=-.038+1.041*sm(1594,1617,f)
    spot=g(-.003,spoty,.177,.337,.195)
    beam=.12+.17*sm(1580,1587,f)-.131*sm(1588,1599,f)
    beam+=.034*pulse(f,1591,1.7)
    energy=beam*(1.05-.43*center)
    energy*=1.-np.clip((.924*left+.887*right)*knobs['mask'],0,.982)
    energy+=spot*knobs['rim']*(.235+.764*sm(1592,1598,f))
    energy+=g(.439,.255,.138,.073)*.12*hold
    energy+=g(.659,.046,.099,.222,-.42)*.23*hold
    energy+=g(.556,.818,.324,.492)*.054*pulse(f,1594,5.3)
    energy*=knobs.get('shaft',1.)*2.**info.get('exposure',0.)
    shield=g(.173,.405,.175,.459,.024)*pulse(f,1597,6.53)
    energy*=np.maximum(.015,1.-1.89*shield-.61*g(.067,.458,.168,.229,.2))
    stray=g(-.008,spoty+.025,.072,.283,.302)*pulse(f,1600,4.22)*1.34
    stray+=g(.051,.072,.119,.306,.49)*1.4*pulse(f,1598,2.196)
    stray+=g(.002,.526,.191,.063,.11)*pulse(f,1608,1.53)*2.844
    # Soft gate on the right edge of the travelling reflection.
    xflag=.132+.198*(Y-.766)-.024*np.exp(-((Y-.86-.12*(X-.158))/.015)**2)
    baffle=np.clip(.5+(xflag-X)*40,0.,1.)
    baffle=baffle*baffle*(3.-2.*baffle)
    stray+=g(.038,.959,.159,.281,.077)*hold*1.84*baffle*sm(1609,1615,f)*np.clip((Y-.416-.23*X)*4.17,0.,1.)**2
    # The edge of the flag slides across the front of the west reflector.
    scrim=1.-.87*g(.083,.548,.163,.248,.148)*hold
    energy*=scrim*(1.-.978*g(.041,.914,.175,.432)*pulse(f,1607.3,3.81))
    energy*=1.-.61*g(.359,.896,.12,.243,-.18)*hold
    energy*=1.-.59*g(.252,.62,.057,.314)*hold
    wash*=1.-.718*g(.151,.515,.188,.149)*hold
    shade=.91*g(.273,.286,.089,.4,.053)*pulse(f,1598,5.7)
    energy*=1.-shade
    stray*=np.maximum(.08,1.-.63*shade)
    y=np.maximum(0.,l*res(energy,l.shape)+res(wash,l.shape)*(1.-np.clip(a,0.,1.))+res(stray*fog,l.shape)*knobs['rim'])
    y=np.power(y/(y+.426),.693*info.get('contrast',1.))
    base=.021+.018*sm(1577,1586,f)
    y=y*.934+base+info.get('lift',.0)
    y*=res(1.- .25*right-.171*left-.234*center+.212*spot+.11*g(.231,.932,.109,.338)-.19*g(.29,.62,.075,.441),l.shape)
    w=l.shape[1]
    s=w/3840
    highlight=np.maximum(y-.48,0.)
    glow=(blur(highlight,9.3*s)*.13+blur(highlight,51*s)*.185+blur(highlight,115*s)*.205)*2.*info.get('glare',.5)
    y+=(1.-y)*glow
    return np.clip(y,0,.975)
def composite(l,a,info):
    gate=next((d for d in info['fx'] if d['fx_type']=='press_gate'),None)
    sensor=next((e for e in info['fx'] if e['fx_type']=='time_gate'),None)
    if gate is not None and sensor is not None:
        from rack_after import negative
        back=negative(l,a,info,gate,sensor)
    elif gate is not None:
        from rack_print import illumination
        back=illumination(l,a,info,gate)
    else:back=ambience(l,a,info)
    board=next(d for d in info['fx'] if d['fx_type']=='lockup')
    light=back
    back=print_frame(back,info,board)
    if sensor is not None and info['frame']>1655:
        dead=float(board.get('blackout',1.))
        # Two independent print exposures. The lettering develops coarse
        # grain at low intensity. The registration marks hold slightly longer.
        if 0.<dead<1.:
            f=info['frame'];s=back.shape[1]/1920.
            ink=float(np.interp(f,[1655,1666,1669,1671,1672,1673,1674,1675,1676],[1.,1.,.857,.736,.649,.53,.398,.239,.0]))
            cross=float(np.interp(f,[1655,1666,1669,1671,1672,1673,1674,1675,1676],[1.,1.,.971,.904,.848,.771,.61,.398,.0]))
            base=float(np.interp(f,[1655,1666,1669,1670,1671,1672,1673,1674,1675,1676],[1.,.91958,.77039,.698,.61815,.526,.41909,.311,.176,.0]))
            mult=dead/max(.01,base)
            x=np.arange(back.shape[1],dtype='f')/s
            edge=np.clip((abs(x-960.)-423.)/73.,0.,1.)
            amount=np.minimum(1.,mult*(ink+(cross-ink)*edge))
            y=light+(back-light)*amount[None,:]
            if f>=1666:
                amount=float(np.interp(f,[1666,1669,1672,1673,1674,1675,1676],[0.,.028,.052,.088,.051,.021,0.]))
                left,right=round(659*s),round(1250*s)
                mid=np.s_[round(144*s):round(768*s),left:right]
                noise=np.random.default_rng(f+91).standard_normal((384,384),dtype=np.float32)
                y[mid]+=amount*mult*res(noise,y[mid].shape)*np.minimum(1.,1.9*(back[mid]-light[mid]))
        else:y=light+(back-light)*dead
        if dead<=.00001:y*=0.
    else:y=back*board.get('blackout',1.)
    return np.clip(y,0.,.985)

# Film lettering. Local (0,0) is the top left of the 850 x 970 engraving.
from fontTools.ttLib import TTFont
def fit_file(body,w,h,face='FiraSans-Regular',tracking=12):
    t=neutral_font(face)
    gs=t.getGlyphSet(); cm=t.getBestCmap(); loops=[];x=0.
    for ch in body:
        gly=gs[cm.get(ord(ch),'space')]
        pen=Curves(gs);gly.draw(pen)
        for p in pen.paths:
            loops.append(np.asarray(p,np.float32)*[1,-1]+[x,0])
        x+=gly.width+tracking
    if not loops:return [np.zeros((3,2),np.float32)]
    coords=np.concatenate(loops)
    origin=coords.min(0);scale=np.array((w,h))/np.maximum(1.,np.ptp(coords,axis=0))
    return [np.asarray((u-origin)*scale,'float32') for u in loops]
@lru_cache(6)
def neutral_font(face):
    return TTFont(ROOT/'assets'/'fonts'/(face+'.otf'))
@lru_cache(None)
def master(i,ch):
    nominal,dx,dy,d=wordmark.parts[i]
    pen=Curves(None);parse_path(d,pen)
    loops=[np.array(r,np.float32)+np.array([dx,dy],np.float32) for r in pen.paths]
    c=np.concatenate(loops);ox,oy=c.min(0);w,h=np.ptp(c,axis=0)
    if ch!=nominal:loops=[x+[ox,oy] for x in fit_file(ch,w,h,'Montserrat-Bold' if i<16 else 'Montserrat-Regular')]
    return ink_paths(loops,(ox,oy,w,h))
def ink_paths(loops,bounds=None):
    if bounds is None:
        c=np.concatenate(loops);x0,y0=c.min(0);w,h=np.ptp(c,axis=0)
    else:x0,y0,w,h=bounds
    x0,y0,w,h=map(float,(x0,y0,w,h))
    # Subpixel rasterisation confined to the letter bounds.
    N=6
    ww=math.ceil(w+4);hh=math.ceil(h+4);ox=x0-2;oy=y0-2
    buf=np.zeros((hh*N,ww*N),np.uint8)
    cc=[np.rint((l-[ox,oy])*N-.5).astype(np.int32) for l in loops]
    cv2.fillPoly(buf,cc,255)
    return cv2.resize(buf,(ww,hh),interpolation=cv2.INTER_AREA),ox,oy,w,h
@lru_cache(None)
def date_ink(body,w=166,h=40):
    return ink_paths(fit_file(body,w,h,'FiraSans-Regular',21))
def apply(dst,layer,x,y,c=1.,scale=(1,1),angle=0):
    sx,sy=scale
    if sx*sy==0 or c<=0:return
    h,w=layer.shape
    if abs(angle)>.0001 or abs(sx-1)>.0001 or abs(sy-1)>.0001 or abs(x-round(x))>.09 or abs(y-round(y))>.09:
        r=radians(angle);m=np.array([[cos(r)*sx,-sin(r)*sy],[sin(r)*sx,cos(r)*sy]],float)
        wh=np.ceil(abs(m)@[w,h]).astype(int)+4
        start=np.array([x+.5*w*sx,y+.5*h*sy])-.5*wh
        sub=start-np.floor(start)
        mt=np.column_stack((m,.5*wh+sub-m@[.5*w,.5*h]))
        layer=cv2.warpAffine(layer,mt,tuple(wh),flags=cv2.INTER_CUBIC)
        x=math.floor(start[0]);y=math.floor(start[1]);w,h=wh
    x=int(round(x));y=int(round(y));h0,w0=dst.shape
    a=max(0,-x);b=max(0,-y);u=min(w,w0-x);v=min(h,h0-y)
    if u<=a or v<=b:return
    crop=layer[b:v,a:u]
    if c<.999:crop=cv2.convertScaleAbs(crop,alpha=c)
    tmp=dst[y+b:y+v,x+a:x+u]
    cv2.max(tmp,crop,dst=tmp)
def line(a,x0,y0,x1,y1,t=3,c=255):
    cv2.line(a,(round(x0*8),round(y0*8)),(round(x1*8),round(y1*8)),int(c),max(1,round(t)),cv2.LINE_AA,3)
def shape(a,points,c=255):
    cv2.fillPoly(a,[np.rint(np.asarray(points)*4).astype(np.int32)],int(c),cv2.LINE_AA,2)
def rect(a,x,y,w,h,c=255):
    cv2.rectangle(a,(round(x),round(y)),(round(x+w-1),round(y+h-1)),int(c),-1,cv2.LINE_AA)
def shade(a,amt,f,coarse=False):
    rng=np.random.default_rng(f+319)
    h,w=a.shape;out=a.copy()
    if coarse:
        sw,sh=rng.integers(7,16,size=2)
        block=cv2.resize(a,(sw,sh),interpolation=cv2.INTER_AREA)
        block=(block*rng.uniform(.54,1.,block.shape)).astype(np.uint8)
        out=cv2.resize(block,(w,h),interpolation=cv2.INTER_NEAREST)
        n=0
        while n<h:
            v=int(rng.integers(3,13));p=out[n:n+v]
            if rng.random()>.55:p[:]=np.roll(p,int(rng.uniform(-16,16)*amt),axis=1)
            if rng.random()>.6:p[:]=p*rng.uniform(.54,.91)
            n+=v
    else:
        offsets=rng.uniform(-3.8,3.8,size=h)*amt
        for i,r in enumerate(out):
            out[i]=np.roll(r,round(offsets[i]+sin(i*1.8)*amt*2.3))
        out[::2]=out[::2]*.91
    return out
def state(i,f):
    # The delayed I, the half mirrored O and the two-frame relapse of YORK
    # are individual animation cues, independent from the camera.
    if f<1590:return None
    mode='full';sx=sy=1.;dx=dy=angle=0.;opacity=1.
    if i<6:
        if i==0:
            if f<1593:mode='foot'
            elif f<1602:mode='half'
            dx=float(np.interp(f,[1590,1594,1597,1598,1599,1600,1602,1608,1611,1615],[-253,-253,-118,-731,-731,-34,-34,-45,0,0]))
        if i==1:
            if f<1599:return None
            if f<1608:
                mode='crook';dy= -59 if f<1602 else 0
                dx=472 if f==1599 else -32
        if i==2:
            if f<1600:return None
            if f<1604:mode='short'
            elif f<1608:mode='arm'
            elif f<1611:mode='split'
        if i==3:
            if f<1603:return None
            if f<1608:
                mode='noise';sy=.59;dy=-18
        if i==4:
            if f<1603:return None
            if f<1611:mode='noise'
            if f<1609:sy=.644;dy=-10
        if i==5:
            if f<1601:return None
            if f<1608:mode='end'
            elif f<1611:mode='steps'
        if f<1611 and i>=2:dx=(-107 if f<1609 and i==5 else -22)
        if f>=1608 and f<1611 and i==1:dx=-29.
    elif i<10:
        dx=-172 if f<1600 else (-78 if f<1609 else (-36 if f<1611 else 0))
        if i==6:
            if f<1596:return None
            if f<1600:mode='hook'
            elif f<1604:mode='bowl'
        if i==7:
            if f<1594:return None
            if f<1600:mode='dash'
        if i==8:
            if f<1599:return None
            if f<1602:mode='stem'
        if i==9:
            if f<1596:return None
            if f<1604:mode='flare';sy=1.37;dy=7.
            elif f<1608:dy=-12.
    elif i<16:
        if f<1603:return None
        if f<1614:
            if i==10:
                if f<1609:return None
                mode='pillar';dy=-43.
            elif i==11:
                if f<1607:return None
                if f<1613:mode='block'
            elif i==12:
                if f<1608:return None
                sx=.468;sy=.445;dx=-17;dy=-2
            elif i==13:return None
            elif i==14:
                if f<1605:return None
                mode='pixel'
            elif i==15:
                if f<1609:mode='end'
                elif f<1611:mode='steps'
            dx+=float(np.interp(f,[1603,1605,1608,1609,1611],[393,464,407,-26.,0.]))
        if i==13 and 1614<=f<1618:mode='spark';opacity=[.47,.157,.08,.0][f-1614]
    else:
        if f<1609:return None
        if f==1620 and i>18:return None
        if f==1621 and i>20:return None
        first=[1609,1609,1610,1613,1615,1617,1623][i-16]
        if f<first:return None
        if i>18:
            if f==1621:f=1615
            elif f==1622:f=1618
        if i<19:
            if f==1609 or f==1610 and i==18:mode='matrix'
        elif f<first+2 or (i==21 and f==1622):
            mode='matrix'
        if i==22 and f==1623:opacity=.55
        if f<1611:dx=-58
    return mode,dx,dy,sx,sy,angle,opacity

def cut_type(layer,mode,i,f,jitter):
    if mode=='full':return layer
    b=layer.copy()
    h,w=b.shape
    if mode=='foot':
        b[:,32:]=0
        for x in range(33):b[:int(.11+x*1.48),x]=0
    elif mode=='half':b[:,round(.58*w):]=0
    elif mode=='crook':
        b[:round(h*.19),:round(w*.21)]=0
        b[round(.375*h):round(.58*h),:w//2]=0
        b[round(.377*h):round(.565*h),w//3:]=np.maximum(b[round(.377*h):round(.565*h),w//3:],139)
        if f<1602:b[:,0:w//2]=0
    elif mode=='short':b[31:]=0;b[:,:57]=0
    elif mode=='arm':b[31:]=0
    elif mode=='split':b[31:41]=0;b[41:]=np.roll(b[41:],-6,axis=1)
    elif mode=='end':
        b[:,:w-33]=0
        if f<1604:b[:43]=0;b[75:90]=0
        if f<1603:b[h-25:]=0
        if i==15 and f<1605:b[46:72]=0
    elif mode=='steps':
        for v in range(7):
            y=round(v*h/7)
            a=b[y:y+h//7+1]
            a[:,33:]=np.roll(a[:,33:],v%3*7,axis=1)
            if i==15:a[:,w-33:]=0
    elif mode=='hook':
        b[:20,:]=0;b[:63,31:]=0;b[76:,31:]=0
    elif mode=='bowl':b[:18,31:]=0
    elif mode=='dash':b[:h-36]=0;b[:,0:25]=0;b[:,w-12:]=0
    elif mode=='stem':b[:,:w//2]=0
    elif mode=='flare':
        b=shade(b,1.28*jitter,1611+i,False)
        b[12:44]=np.roll(b[12:44],11,axis=1)
        b[95:116]=np.roll(b[95:116],-13,axis=1)
    elif mode=='noise':b=shade(b,1.*jitter,1630+f//2+i,True)
    elif mode=='pillar':
        b[64:,31:]=0
        if f<1612:b[::3,:31]//=2
    elif mode=='block':
        b.fill(0);rect(b,4,1,91,130,157);rect(b,4,2,29,126,217);rect(b,6,98,66,32)
        b[:,::3]//=2;b[::4,:]=b[::4,:]*.86
    elif mode=='pixel':
        b.fill(0);rect(b,0,18,56,30,206);rect(b,0,48,56,27,149);rect(b,56,17,59,33);b[:,::5]=b[:,::5]*.77
    elif mode=='spark':
        b=shade(b,1.14*jitter,2640+f,False)
        b=blur(b,3.5)
    elif mode=='matrix':
        b=shade(b,1.28*jitter,2507+f//2+i,True)
        rng=np.random.default_rng(f*9+i)
        for _ in range(4):
            y=rng.integers(1,h-14);k=rng.integers(5,11);b[y:y+k]=b[y:y+k]*rng.uniform(0.,.5)
    return b

def motion(f):
    keys=[1590,1594,1597,1601,1605,1609,1611,1615,1627,1640,1660,1676]
    size=np.interp(f,keys,[1.104,1.119,1.126,1.129,1.121,1.093,1.041,1.008,1.,1.,1.,1.])
    x=np.interp(f,keys,[1379,1370,1371,1419,1430,1437,1435,1438,1440,1440,1440,1440])
    y=np.interp(f,keys,[433,433,433,434,439,449,466,483,484,484,484,484])
    return float(x),float(y),float(size)

def set_letters(dst,f,letters,master_ctrl):
    j=master_ctrl.get('jitter',1.)
    for i,d in sorted(letters.items()):
        if d['amount']<=0:continue
        ff=f-round(d.get('time_offset',0.))
        params=state(i,ff)
        if not params:continue
        mode,dx,dy,sx,sy,r,a=params
        layer,ox,oy,w,h=master(i,d['letter'])
        layer=cut_type(layer,mode,i,ff,j)
        bx,by,size=motion(ff)
        sx*=d['stretch_x'];sy*=d['stretch_y']
        x=bx+size*(ox+dx+(1.-sx)*w*.5)+d['shift_x']+(d['u']-.5)*3840
        y=by+size*(oy+dy+(1.-sy)*h*.5)+d['shift_y']+(d['v']-.5)*1734
        apply(dst,layer,x,y,a*d['amount'],(sx*size,sy*size),r+d['spin'])
        if mode in ('block','flare','spark','matrix','noise'):
            for row in [0,2,3]:
                p=17 if mode=='spark' else (29 if mode=='flare' else 7)
                n=layer[::2].copy()
                n=cv2.resize(n,(layer.shape[1],layer.shape[0]),interpolation=cv2.INTER_LINEAR)
                du=(-1)**row*p*(row+1)*.49*j
                apply(dst,n,x+du,y+4-row*3,.197*a*d['amount'],(sx*size,sy*size),r+d['spin'])

def character_daubs(dst,f,edge):
    # Tiny precursor inserted between the axial drive and the first live letter.
    if not 1586<=f<=1591 or edge['amount']<=0:return
    sub=np.zeros((570,1360),np.uint8)
    local=[0,1,4,6,7,9]
    for i in local:
        mask,x,y,w,h=master(i,wordmark.parts[i][0])
        mode={0:'half',1:'crook',4:'noise',6:'hook',7:'dash',9:'flare'}[i]
        if f==1591 and i in (0,1,6,7):mode=('bowl' if i==6 else 'full')
        mask=cut_type(mask,mode,i,1599,1.)
        if i<6:x+=57
        if i==4 and f<1587:continue
        if i==4 and f>=1590:continue
        scale=.415
        apply(sub,mask,455+x*scale,119+y*scale,1.,(scale,scale))
    rect(sub,582,196,26,22)
    if 1588<=f<=1590:
        line(sub,281,158,796,158,29)
        line(sub,281,174,759,174,6,179)
        rect(sub,275,143,16,63)
        if f==1590:
            cv2.ellipse(sub,(799,135),(24,24),0,-98,90,255,11,cv2.LINE_AA)
            cv2.ellipse(sub,(799,151),(25,26),0,-2,92,255,11,cv2.LINE_AA)
    dx=edge.get('shift_x',0);dy=edge.get('shift_y',0)
    apply(dst,sub,1218+dx,852+dy,edge['amount'])

def electrics(dst,f,ed):
    f=f-round(ed.get('time_offset',.0))
    if f<1592 or f>=1621 or ed['amount']<=0:return
    # White field jump on the negative. Strokes are defined individually in active UHD.
    a=np.zeros((1290,2540),np.uint8)
    if 1592<=f<1596:
        line(a,424,523,464,523,14,182)
        line(a,568,528,713,528,7,120)
        shape(a,[(909,515),(944,517),(954,541),(940,539)],211)
    if 1596<=f<=1601:
        if f<=1599:
            shape(a,[(757,712),(789,669),(849,710),(812,756)])
            shape(a,[(758,702),(789,656),(857,707),(819,751)],197)
        if f<1598:
            shape(a,[(687,488),(933,488),(891,532),(718,534)])
            shape(a,[(960,489),(1199,489),(1153,523),(1001,523)])
            shape(a,[(1094,541),(1265,541),(1234,565),(1131,565)])
            line(a,745,513,963,513,6,176)
        elif f<1600:
            shape(a,[(85,489),(1532,489),(1500,527),(1422,527),(1405,546),(118,546)])
            line(a,94,558,1360,558,19,217)
            line(a,79,545,1423,545,8,255)
        else:
            line(a,1155,503,1334,503,22,170)
            line(a,786,492,933,492,19,138)
            if f==1601:
                shape(a,[(1032,548),(1445,524),(1438,608),(1401,754),(1356,720),(1271,687),(1046,645)])
                line(a,1033,534,1441,534,27)
    if 1602<=f<=1605:
        line(a,978,532,1449,542,12,125)
        line(a,984,523,1406,530,5,116)
        if f==1605:line(a,1364,556,1539,556,19,203)
    if 1604<=f<1614:
        x=int(np.interp(f,[1604,1606,1608,1609,1611],[1711,1724,1724,1230,1249]))
        y=round(np.interp(f,[1604,1606,1608,1612],[1000,1085,1064,1015]))
        cv2.ellipse(a,(x,y-24),(47,49),0,22,97,255,22,cv2.LINE_AA)
        if f in (1607,1608):
            for k in (2,4,6,8):
                cv2.ellipse(a,(x,y+k*6),(47,49),0,22,97,161-k*8,4,cv2.LINE_AA)
    if 1606<=f<=1608:
        if f>=1607:
            line(dst,0,862,756,862,36 if f==1608 else 24,201)
            line(dst,0,895,682,895,21,153)
        left=402 if f==1606 else 0
        shape(a,[(left,860-(7 if f==1606 else 17)),(1481,845),(1508,870),(1502,888),(1057,899),(left,873 if f==1606 else 907)])
        if f>=1607:
            line(a,0,887,1427,887,21,152)
            cv2.ellipse(a,(1487,891),(46,37),0,-90,3,255,32,cv2.LINE_AA)
            line(a,986,1207,1464,1207,19,222)
            for i in range(9):line(a,878+i*9,1151+i*6,1043+i*5,1151+i*6,2,192-14*i)
            rect(a,862,1126,21,21)
    if f==1619:
        line(a,933,1224,1521,1224,18,246)
        line(a,863,1187,1408,1187,6,124)
    # A few variable-width delayed horizontal strips on the travelling exposure.
    if 1596<=f<1609:
        rng=np.random.default_rng(116+f//2)
        out=a.copy()
        for _ in range(89):
            y=int(rng.integers(456,930))
            h=int(rng.integers(1,9))
            seg=a[y:y+h]
            if not seg.any():continue
            dx=int(rng.integers(-58,68))
            out[y:y+h]=np.maximum(seg,np.roll(seg,dx,axis=1)*rng.uniform(.25,.77))
        a=out
    apply(dst,a,644+ed['shift_x'],ed['shift_y'],ed['amount'],(ed['magnify'],ed['magnify']),ed['spin'])

def plus_arms(dst,f,ctrl,north=True):
    f-=round(ctrl.get('time_offset',0))
    if f<1615 or ctrl['amount']<=0:return
    keys=[1615,1617,1620,1623,1625,1626,1640,1660,1676]
    hx=float(np.interp(f,keys,[-15,111,278,392,456,566,586,610,618]))
    vy=float(np.interp(f,keys,[-145,-46,-6,54,113,211,213,219,223]))
    cx=float(np.interp(f,keys,[506,514,528,553,560,566,586,610,618]))
    cy=float(np.interp(f,keys,[113,145,176,202,207,211,213,219,223]))
    if not north:
        cx,hx,vy,cy=3822-cx,3822-hx,1729-vy,1729-cy
    ox=ctrl['shift_x']+(ctrl['u']-.5)*3840;oy=ctrl['shift_y']+(ctrl['v']-.5)*1734
    m=float(ctrl['magnify'])*float(np.interp(f,[1615,1622,1628,1660],[1.04,1.033,1.,.948]))
    for x,y,w,h in [(hx,cy,146,28),(cx,vy,28,146)]:
        bar=np.zeros((h+6,w+6),np.uint8)
        rect(bar,3,3,w,h)
        if f<1623 and w>80:
            bar[:,:30]=bar[:,:30]*(np.arange(30,dtype=np.float32)/30)[None,:]
        apply(dst,bar,x+ox-(w+6)*m*.5,y+oy-(h+6)*m*.5,ctrl['amount'],(m,m),ctrl['spin'])

def schedule(f):
    if f==1620:return 1612
    if f==1621:return 1615
    if f==1622:return 1618
    return f
def subline(dst,f,d,key):
    n=schedule(f-round(d.get('time_offset',.0)))
    if n<1608 or d['amount']<=0:return
    # Reusable bus for the left date, right date, rotating crosshair, and three punch holes.
    a=np.zeros((332,901),np.uint8)
    if key in ('date','year'):
        date=key=='date'
        mask,_,_,w,h=date_ink(d['body'],166 if date else 99,40)
        x=59 if date else 695
        if n<1615 or n==1619:
            if n<=1613:
                mask=mask.copy()
                mask[:6]=0;mask[-7:]=0
                if n<1610:mask[14:18:2]=0
            cut=round(mask.shape[1]*(.703 if date else .49))
            apply(a,mask[:,:cut],x,94-(12 if n<1614 else 5))
            apply(a,mask[:,cut:],x+cut,95+(20 if n<1614 else 5))
        else:apply(a,mask,x,94)
    elif key=='leader':
        if n>=1614:
            x1=341;x2=585 if n>=1623 else (374 if n<1619 else 544)
            line(a,x1,114,x2,114,3)
        for i,x in enumerate([314,605]):
            if i and n<1611:continue
            rot=0
            if not i:
                rot=[15,11,7,4,1,0][min(5,n-1608)] if n<=1613 else (16 if n==1619 else 0)
                border=(n<1613 or n==1619)
            else:
                rot=[-35,-18,12,16,-15,-9,-3,0][min(7,n-1611)]
                border=1615<=n<=1619
            q=np.zeros((84,84),np.uint8)
            if border:cv2.rectangle(q,(22,22),(62,62),255,3,cv2.LINE_AA)
            line(q,31,31,53,53,3);line(q,31,53,53,31,3)
            apply(a,q,x-42,72,1.,(1.3,1.3) if n==1619 and i==0 else (1.,1.),rot)
    elif key=='ellipsis':
        for i,x in enumerate((381,461,541)):
            t=[1613,1617,1623][i]
            if n<t:continue
            if f==1620 and i>0:continue
            y=205+int(np.interp(n,[t,t+1,t+3,t+5],[52,-26,-6,0]))
            rect(a,x-10,y-10,20,20,255)
    x,y,sz=motion(f)
    if f>=1610:x,y,sz=1440.,484.,1.
    elif f>=1608:x,y,sz=1391.,472.,1.02
    apply(dst,a,x+d['shift_x']+(d['u']-.5)*3840,y+sz*727+d['shift_y']+(d['v']-.5)*1734,d['amount'],(sz*d['magnify'],sz*d['magnify']),d['spin'])

def guidelines(dst,f,dots):
    if len(dots)<2 or not 1582<=f<=1589:return
    pp=sorted(dots,key=lambda d:d['ordinal'])
    xy=[(d['u']*3840,d['v']*1734) for d in pp]
    speed=[1582,1583,1585,1586,1586,1587,1588,1589]
    for n,(p,q) in enumerate(zip(xy,xy[1:])):
        if f<speed[n]:continue
        t=.64 if f==speed[n] else 1.
        x=p[0]+t*(q[0]-p[0]);y=p[1]+t*(q[1]-p[1])
        shade0=round((119 if n<2 else 86)*pp[n]['amount']*(.71+.24*cos(n*2.1)))
        line(dst,*p,x,y,1,shade0)
        if f==speed[n]:line(dst,x-12,y-5,x+2,y+1,3,204)
    if len(xy)>4 and 1584<=f<=1587:
        x,y=xy[4]
        for j in range(13):
            line(dst,x+5*j-26,y-114,x+4*j-15,y+101,1,120-6*j)
            line(dst,x,y-106+17*j,x+180,y-32+8*j,1,102-4*j)

def print_frame(back,info,board):
    f=info['frame']-round(board.get('time_offset',0.))
    if f<1582 or f>=1676 or board['amount']<=0:return back
    e=info['fx'];letters={q['index']:q for q in e if q['fx_type']=='letter'}
    edges={q['keycode']:q for q in e if q['fx_type']=='edgepiece'}
    d=np.zeros((1734,3840),np.uint8)
    guidelines(d,f,[q for q in e if q['fx_type']=='fuse'])
    sensor=next((q for q in e if q['fx_type']=='time_gate'),None)
    if sensor is not None and f>=1594:
        from rack_ink import stamp
        stamp(d,info,board,letters,edges['flux'],sensor)
    elif 1582<=f<=1593 and any(q['fx_type']=='press_gate' for q in e):
        from rack_type import engrave
        engrave(d,f,letters,edges['flux'],board)
    else:
        character_daubs(d,f,edges['flux'])
        set_letters(d,f,letters,board)
        electrics(d,f,edges['flux'])
    if f>=1607:
        if sensor is not None:
            from rack_caption import expose
            points={q['ordinal']:q for q in e if q['fx_type']=='punch'}
            for key in ['date','year','leader','ellipsis']:
                expose(d,f,edges[key],key,points)
        else:
            for key in ['date','year','leader','ellipsis']:
                subline(d,f,edges[key],key)
        if sensor is None:
            plus_arms(d,f,edges['north'])
            plus_arms(d,f,edges['south'],False)
        else:
            from rack_ink import corner
            corner(d,f,edges['north'],True,sensor)
            corner(d,f,edges['south'],False,sensor)
    if board.get('size',1.)!=1. or abs(board['u']-.5)+abs(board['v']-.5)>.000025:
        t=board['size']
        mat=np.array([[t,0,3840*(board['u']-.5*t)],[0,t,1734*(board['v']-.5*t)]],np.float32)
        d=cv2.warpAffine(d,mat,(3840,1734),flags=cv2.INTER_CUBIC)
    weight=round((board.get('line_weight',1.)-1.)*12.)
    if weight:
        op=(cv2.dilate if weight>0 else cv2.erode)
        d=op(d,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*abs(weight)+1,2*abs(weight)+1)))
    # Slight diffusion of the finished lettering and a much wider halo on the two crosses.
    d=cv2.GaussianBlur(d,(7,7),.854 if sensor is not None and f>=1594 else 1.131 if sensor is not None else .83).astype(np.float32)*(min(board['amount'],1.)/255.)
    if d.shape!=back.shape:d=res(d,back.shape,cv2.INTER_AREA)
    w=d.shape[1];s=w/3840.
    y=back+(np.maximum((.855 if sensor is not None else .885)-back,0.))*d
    sub=res(d,(363,805),cv2.INTER_AREA)
    halo=res(.063*blur(sub,1.65)+.11*blur(sub,5.3)+.051*blur(sub,13.4),d.shape)
    if f>=1615:
        yy,xx=np.mgrid[:sub.shape[0],:sub.shape[1]]
        edges=(xx<212)|(xx>576)
        halo+=res(.249*blur(sub*edges,9.1),d.shape)
    y+=(1.-y)*board['bloom']*(halo+.062*blur(d,s*2.61))
    return y
