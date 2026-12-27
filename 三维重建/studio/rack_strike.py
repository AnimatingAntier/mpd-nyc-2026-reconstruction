"""Press bed for the last title, dimensions in half-resolution optical units.

The little reciprocating die has a left and a right half, actuated independently.
Each impression carries a screened double strike. Later, the two halves return to
the real S outline and leave a short comb-patterned mark under the T.
The sweep uses two distinct pivoting slit shutters and a toothed metering roller.
"""
import cv2
import numpy as np

def clamp(x):return np.minimum(1.,np.maximum(0.,x))
def smooth(a,b,x):
    x=clamp((x-a)/(b-a))
    return x*x*(3.-2.*x)
def cubics(points,n=25):
    t=np.linspace(0.,1.,n,endpoint=False).reshape(-1,1)
    v=np.column_stack(((1.-t)**3,3*t*(1.-t)**2,3*t*t*(1-t),t**3))
    p=np.asarray(points)
    return np.vstack([v@p[i:i+4] for i in range(0,len(p)-1,3)])

def die(tile,x,y,g,c,jitter,smear,final):
    """Split the die, then re-mesh its lips on a diagonal dot screen."""
    from rack_ink import rect,shape
    split=g<1600
    # Coords in a local bed. First corner is the original S registration.
    # Both slopes can be edited without changing the position of the register.
    gap=c.get('die_open',1.)-1.
    if split:
        north=[(9,53),(-4,42),(-3,31),(7,17),(23,-7),(48,5),(60,28),
               (54,34),(48,38),(44,41),(37,24),(27,20),(22,26),
               (16,30),(21,36),(25,42),(18,46),(13,51),(9,53)]
        south=[(37,65),(53,73),(61,81),(59,95),(58,124),(19,130),(-3,107),
               (1,103),(5,97),(9,93),(17,101),(33,105),(38,97),
               (43,90),(34,86),(27,82),(30,76),(33,70),(37,65)]
        shape(tile,cubics(north)+[x,y-9.4*gap-2.])
        shape(tile,cubics(south)+[x,y+9.4*gap-1.])
    else:
        if g<1604:
            final(61.,95.)
        else:
            final(58.,76.)
    # Linear coverage for the two exposures.
    ox=round((x-21.)*2);oy=round((y-25.)*2)
    plate=tile[oy:oy+355,ox:ox+224]
    a=cv2.dilate(plate,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(8,8)if split else (7,7)))
    h,w=plate.shape
    rng=np.random.default_rng(8819+(1596 if split else 1600))
    y0,x0=np.ogrid[:h,:w]
    Y=y0.astype('f')*.5-25.
    X=x0.astype('f')*.5-21.
    j=(.53 if split else .42)
    theta=(X*.158+Y*.083) if not split else (X*.182-Y*.081)
    b=(np.mod(theta,1.)-.5)*2.
    r=np.mod((X*.154-Y*.177),1.)*2.-1.
    # Fewer teeth are in contact near the base. The tiny negative spaces are
    # gaps in coverage, not black paint. The bright side of every tooth holds.
    root=smooth(64.,106.,Y)
    wobble=jitter*c.get('die_teeth',1.)
    n=rng.normal(0,.53,(h,1)).astype('f')
    if split:
        dx=(b*3.68+3.96*r+n*.994)*wobble
        dy=(b*(3.14+root*.83)-3.45*r+n)*wobble
    else:
        dx=(b*4.97+4.25*r+n*.981)*wobble
        dy=(-b*(4.35+root*3.526)+r*(3.99-2.23*root)+n-root*4.3)*wobble
    def hit(dx,dy):
        return cv2.remap(a,(x0+dx*2.).astype('f'),(y0+dy*2.).astype('f'),cv2.INTER_LINEAR)
    crisp=hit(dx,dy)
    last=hit(dx*.911-4.17*b,dy+2.06*r)
    tiny=smooth(1.08,1.96,b-r)*.427 if not split else .146*smooth(.88,1.96,b+r)
    noise=rng.normal(0,.047,(h,w)).astype('f')
    roll=(1.02+ .112*r-.113*(1.-root)-tiny+noise*1.57)
    ink=np.maximum(roll*crisp,np.maximum(last*.512,np.roll(crisp,(-2,8),axis=(0,1))*.365)*smear)
    if not split:
        ink=np.maximum(ink,smear*.892*hit(dx-2.21,dy-4.6*root-.7))
        if g<1604:
            ink=np.maximum(ink,.391*smear*hit(dx+4.9,dy-4.1*root-1.04))
    if g>=1604:
        ink=np.maximum(ink*(1.-smooth(10.,33.,Y))*1.115,plate*smooth(-4.,18.,Y))
    plate[:]=np.uint8(np.clip(ink,0,255))

def texture(a,box,f,strength=.9,tilt=.0,smear=1.):
    """Roughen along the travel direction, preserving the hard shoulders."""
    x,y,w,h=[round(k*2)for k in box]
    p=a[y:y+h,x:x+w]
    h,w=p.shape
    rng=np.random.default_rng(38+f)
    xx=np.arange(w,dtype='f')[None,:]
    yy=np.arange(h,dtype='f')[:,None]
    tx=rng.normal(0,3.77,(h,1)).astype('f')+1.425*np.sin(.884*yy)
    ty=1.266*np.sin(xx*.78+yy*tilt)+rng.normal(0,.9,(1,w)).astype('f')
    ty+=np.mod(.153*xx,1.)*1.77-.831
    u=xx+strength*tx
    v=yy+strength*ty
    out=cv2.remap(p,u,v,cv2.INTER_LINEAR)
    tear=rng.normal(0,.11,(h,w)).astype('f')
    y0=cv2.resize(rng.normal(0,.124,(h,(w+3)//4)).astype('f'),(w,h))
    m=out*((.99+strength*(tear+.51*y0)))
    m=np.maximum(m,smear*.321*cv2.GaussianBlur(p,(9,13),2.41))
    p[:]=np.uint8(np.clip(m,.0,255.))
def slit(a,g,k,smear,drag,c):
    """Narrow travelling iris with a second, independently closing blade."""
    from rack_ink import shape,ln,arc,rect
    top=g<1600
    x0,y0,w,h=(325,221,895,124) if top else (193,403,951,118)
    P=a[y0*2:(y0+h)*2,x0*2:(x0+w)*2]
    Y,X=np.ogrid[:2*h,:2*w]
    Y=Y.astype('f')*.5+y0
    X=X.astype('f')*.5+x0
    s=c.get('iris_hold',1.)
    R=np.random.default_rng(7355+g)
    if top:
        # The recessed side of the slit is bowed. The second pulse is flatter
        # and travels 12 units further. A row of teeth is visible along the lip.
        u=clamp((X-383.)/682.)
        v=Y-252.
        if g==1598:
            bow=58.+4.17*u-22.*u**2+4.5*u**3
        else:
            bow=54.+10.1*u-15.8*u*u
        mouth=smear*.111*np.sin(v*1.825)+.107*np.sin(v*.41)+.061*np.sin(X*.314)
        bow=bow+1.729*np.sin(X*1.736+g*.25)+.623*np.sin(X*.66)
        core=smooth(-.61,14.,v)*(1.-smooth(bow-1.9,bow+1.6,v))*(.97+.044*mouth)
        # Foot of the first stroke catches the travelling beam before it becomes solid.
        base=smooth(350+v*.528,364+v*.56,X)*smooth(1080.-v*.61,1061.-v*.71,X)
        comb=.109+.75*clamp(.62+.44*np.sin(X*1.029-v*.11))
        core*=1.-.197*np.exp(-np.square((v-25.-18.*u)/4.2))*smear
        core*=.701+.328*smooth(386.,451.,X)
        head=smooth(438.,347.,X)*smooth(8.,26.,v)*.397*comb
        core=(core+head*smear*.36)*base
        y2=287.+8.*clamp((X-891.)/275.)
        z2=Y-y2
        tail0=smooth(.0,5.,z2)*smooth(33.,21.,z2)
        tail=.874*smooth(886.,973.,X)*smooth(1003.,937.,X)
        tail=tail+smooth(975.,1086.,X)*smooth(1187.+.61*z2,1156.+.92*z2,X)
        tail*=(.449+.11*np.cos(X*.02+v*.024)+mouth*.515)*smooth(1202.,1156.,X)
        carry=.12*smooth(520.,336.,X)*smooth(281.,294.,Y)*smooth(324.,303.,Y)*smooth(349.,414.,X)
        power=np.maximum(core,np.maximum(tail*tail0,carry)*smear*s)
        P[:]=np.maximum(P,np.uint8(255.*clamp(power)))
        for m in [(836,252,55),(919,250,52),(1058,249,53)]:
            xx,yy,D=m
            shape(a,[(xx,yy),(xx+D,yy),(xx+D+6.,yy+4.),(xx+D-16.,yy+26.),(xx+4.,yy+26.)],233)
        shape(a,[(999,257),(1042,257),(1064,289),(1055,304),(1031,276),(1011,279)],245)
        shape(a,[(1022,254),(1073,255),(1093,265),(1069,279),(1035,276)],242)
        shape(a,[(1059,251),(1111,251),(1128,260),(1102,282),(1081,283)],243)
        shape(a,[(1066,280),(1095,281),(1123,309),(1089,311)],np.clip(157*smear,0,255))
        texture(a,(333,224,863,106),g,.913*k,.072,smear)
    else:
        v=clamp((X-491.)/582.)
        # Temporal striping is a corrugation on a continuous light response,
        # travelling along the axis. Its pitch opens as the shutter decelerates.
        stripe=np.sin(X*1.407-(Y-450.)*.091+X*.000413*(X-637.))
        if g==1606:
            # Exposure climbs along the length of the instrument. The blunt
            # front is cut by the rotating round end of the meter.
            top=453.-28.29*v+8.1*v**2
            bottom=468.+26.33*v-4.9*v**2
            ramp=smooth(507.,675.,X+25.*stripe)
            ramp+=.128*(1.-ramp)*(.69+.62*stripe)
            gain=(.092+.918*ramp)*(.836+.244*ramp+.247*stripe*(1.-ramp))
            tip=np.sqrt(np.square((X-1073.)/14.)+np.square((Y-461.)/27.))
            dent=(1.42+smooth(831.,498.,X)*2.71)*stripe+np.sin(.113*X)*.597
            cut=smooth(top-1.,top+1.27,Y+dent)*smooth(bottom+1.3,bottom-1.2,Y-dent)
            wave=cut*gain*smooth(477.,508.,X)
            wave*=np.where(X<1073.,1.,smooth(1.074,.84,tip))
            scatter=.67*smear*cut*np.exp(-np.square((X-563.)/81.))*(.5+.5*stripe)**2.8
            wave=np.maximum(wave,scatter)
        else:
            last=g==1608
            tip=1075. if last else 1067.
            top=(428. if last else 435.)-4.9*v+(1.39 if last else -2.23)*v*v
            mid=(449.-7.1*v) if last else (453.-8.07*v)
            bottom=(478.+1.25*v) if last else (476.+21.9*v-14.2*v*v)
            corr=1.65*stripe*(1.-v)**1.57
            plate=smooth(top-1.,top+.79,Y+corr*.169)*smooth(.9,-1.,Y-mid)
            # Holding the inner shutter exposes the undercut. In the next
            # exposure the upper edge survives and the lower imprint fades.
            fade=smooth(435.,908.,X)
            q=smooth(mid-2.3,mid+2.,Y)*smooth(bottom+2.,bottom-1.,Y+corr)
            bite=np.sin(Y*.531+X*.003)*.051+stripe*.082*(1.-fade)
            if last:
                cut=.826-.327*smooth(568.,792.,X)+.099*np.sin(.021*X)+bite
                trench=mid+9.+6.*np.sin(X*.019)
                cut*=.667+.32*smooth(trench-4.,trench+4.9,Y)
            else:
                cut=1.024-.302*fade+bite
                cut+=.076*smooth(468.,474.,Y)
            groove=smooth(346.,462.,X)*np.exp(-np.square((Y-472.)/1.72))
            inside=plate+q*cut*smear*s+.167*groove
            inside=np.maximum(inside,smear*s*.639*smooth(462.,474.,Y)*smooth(487.,478.,Y)*smooth(950.,640.,X))
            wave=inside*smooth(tip+5.,tip-2.,X)
            mm=455. if last else 462.
            radius=np.hypot(X-tip,Y-mm)
            bend=smooth(16.,18.,radius)*smooth(35.,33.,radius)
            hit=np.minimum(smooth(tip-3.,tip+1.,X),smooth(mm+15.,mm+10.,Y+.285*(X-tip-22)))
            wave=np.maximum(wave,hit*bend)
            under=smooth(36.,18.,radius)*smooth(mm+29.,mm+13.,Y)
            wave=np.maximum(wave,under*smooth(tip-27.,tip+4.,X)*smear*(.358 if last else .694))
            wave*=1.+.091*(.68+np.sin(X*1.439))*(1.-smooth(811.,962.,X))*smear
            wave+=.12*smooth(436.,624.,X)*smooth(773.,626.,X)*np.sin(X*1.42)*wave
            wave+=.079*smear*smooth(763.,1015.,X)*np.exp(-np.square((Y-467.)/6.7))*smooth(1087.,1054.,X)
            wave*=smooth(187.,293.,X)
        wave*=.985+R.normal(0,.037,P.shape).astype('f')
        P[:]=np.maximum(P,np.uint8(255.*clamp(wave)))
        texture(a,(434,411,700,101),g,k*.497,.054,smear)
