"""Parametric landing credits, instrument markings, lock boxes and cursors.
All marks use curves, typography or geometric primitives on transparent
surfaces. The film underneath is the newly rendered Cycles scene.
"""
from functools import lru_cache
from math import atan2,ceil,cos,hypot,pi,sin
import cv2,numpy as np
from telemetry import glyph,stroke,stamp

PAPER=(.941,.939,.926)
WHITE=(.979,.968,.951)
GRAY=(.67,.666,.654)
SILVER=(.873,.867,.854)
DARK=(.019,.018,.022)
GREEN=(.491,.91,.674)
RED=(.835,.33,.356)
INK=(PAPER,RED,GREEN,SILVER,DARK)
def clamp(x):return max(.0,min(1.,x))
def size(q):return max(1,int(round(q)))
def unit(d):return max(.001,float(d.get('scale',1.)))
def pos(d):return 1920.*d['u'],867.*d['v']
def rot(x,y,a):
    a*=pi/180.
    return x*cos(a)-y*sin(a),x*sin(a)+y*cos(a)
def blur(a,r):
    if r<.11:return a
    if r>4.51 and min(a.shape[:2])>16:
        rec=cv2.resize(a,(size(a.shape[1]/3),size(a.shape[0]/3)),interpolation=cv2.INTER_AREA)
        return cv2.resize(cv2.GaussianBlur(rec,(0,0),r/3.),(a.shape[1],a.shape[0]))
    return cv2.GaussianBlur(a,(0,0),r)
def mask_resize(raw,w,h):
    method=cv2.INTER_AREA if raw.shape[1]>w and raw.shape[0]>h else cv2.INTER_LINEAR
    return cv2.resize(raw,(size(w),size(h)),interpolation=method)
@lru_cache(300)
def condensed(txt,font,spacing):
    q=glyph(txt,64,font,spacing)
    x,y,w,h=cv2.boundingRect(np.uint8(q>.001))
    return q[y:y+h,x:x+w] if w and h else np.zeros((1,1),np.float32)
def labelmask(t,w,h,font='FiraSans-Bold',spacing=.03):
    return mask_resize(condensed(t,font,round(spacing,4)),w,h)
def composite(img,a,x,y,rgb,amp=1.,soft=.4,glow=.0,wide=.0,spread=3.,center=False,turn=.0):
    if amp<=.0001 or a.size==0:return
    h,w=img.shape[:2];s=w/1920.;H,W=a.shape
    ix=x*s-(W*.5 if center else 0)
    iy=y*s-(H*.5 if center else 0)
    l=int(np.floor(ix));t=int(np.floor(iy));border=ceil((max(1.,spread*2.76) if glow or wide else 3.2)*s+3+abs(turn)*.012*max(W,H))
    if ix+W+border<0 or iy+H+border<0 or ix-border>=w or iy-border>=h:return
    mat=cv2.getRotationMatrix2D((W*.5,H*.5),-turn,1.)
    mat[0,2]+=border+ix-l;mat[1,2]+=border+iy-t
    a=cv2.warpAffine(a,mat,(W+2*border,H+2*border),flags=cv2.INTER_LINEAR)
    a=blur(a,soft*s)
    l-=border;t-=border
    if wide:stamp(img,blur(a,spread*s*1.54),l,t,rgb,amp*wide)
    if glow:stamp(img,blur(a,spread*s*.52),l,t,rgb,amp*glow)
    stamp(img,a,l,t,rgb,min(amp,1.))
def inkline(img,a,b,c=PAPER,pen=.87,amp=.76):
    s=img.shape[1]/1920.
    # An even subpixel width is preserved when the display scale is changed.
    weight=pen*s
    pix=1 if weight<=1.98 else 2 if weight<3.12 else max(2,round(weight))
    if pix==1:
        stroke(img,(a[0]*s,a[1]*s),(b[0]*s,b[1]*s),c,1.,clamp(amp*weight/1.213))
    else:
        stroke(img,(a[0]*s,a[1]*s),(b[0]*s,b[1]*s),c,pix,clamp(amp*weight/(pix+1.)))
def disc(img,x,y,r,c,amp=.971):
    if r<.1:return
    s=img.shape[1]/1920.
    wh=2*max(4,ceil(r*s)+3)
    m=np.zeros((wh*3,wh*3),np.float32)
    cv2.circle(m,(wh*3//2,wh*3//2),size(r*s*3),1.,-1)
    m=mask_resize(m,wh,wh)
    composite(img,m,x,y,c,amp,.55,.32,.124,3.1,True)
def flat(img,x,y,points,c,amp,turn=.0,soft=.496,gleam=.08):
    s=img.shape[1]/1920.
    r=max(3,ceil((max(hypot(u,v)for u,v in points)+1)*s))
    a=np.zeros((6*r,6*r),np.float32)
    cv2.fillPoly(a,[np.int32(np.round(3*r+np.array(points)*3*s))],1.)
    composite(img,mask_resize(a,2*r,2*r),x,y,c,amp,soft,gleam,.0,2.9,True,turn)

# The narrow capital outlines are independent of the installed system fonts.
# Positions and bar thicknesses below are in local cap-height coordinates.
@lru_cache(192)
def cap(ch,bold,weight=0.):
    if ch not in ('DUHAMEL' if bold else 'VALEÉ'):return None
    u=12;h=32
    w=({'D':16,'U':15.7,'H':16,'A':17.6,'M':22,'E':14,'L':14} if bold else
       {'V':14,'A':14.1,'L':10.9,'E':11.,'É':11.})[ch]
    q=np.zeros((u*h,round(u*w)),np.float32)
    def polygon(data,v=1.):cv2.fillPoly(q,[np.int32(np.rint(np.array(data)*u))],v)
    def box(x0,y0,x1,y1,v=1.):cv2.rectangle(q,(round(u*x0),round(u*y0)),(round(u*x1),round(u*y1)),v,-1)
    def arch(cx,cy,rx,ry,lo,hi):
        return [(cx+rx*cos(a*pi/180.),cy+ry*sin(a*pi/180.)) for a in np.linspace(lo,hi,19)]
    stem=5.12 if bold else 2.64
    bar=4.52 if bold else 2.19
    if ch=='V':
        polygon([(0,0),(2.977,0),(7.04,27.6),(11.24,0),(14,0),(8.65,32),(5.28,32)])
    elif ch=='A':
        if bold:
            polygon([(0,32),(5.46,0),(12.36,0),(17.6,32),(12.34,32),(11.35,25.04),(6.04,25.04),(4.97,32)])
            polygon([(6.46,20.76),(8.69,5.89),(10.86,20.76)],0.)
        else:
            polygon([(0,32),(5.57,0),(8.74,0),(14.1,32),(11.26,32),(9.84,22.31),(4.15,22.31),(2.59,32)])
            polygon([(4.51,20.13),(7.,4.51),(9.51,20.13)],0.)
    elif ch in 'LÉE':
        box(0,0,stem,32);box(0,32-bar,w,32)
        if ch!='L':
            box(0,0,w,bar);box(0,15.7-bar*.53,w*.905,15.7+bar*.47)
    elif ch=='M':
        polygon([(0,32),(0,0),(7.12,0),(11.1,22.7),(15.02,0),(w,0),(w,32),
            (17.24,32),(17.24,9.0),(13.21,32),(8.55,32),(4.51,9.72),(4.51,32)])
    elif ch=='H':
        box(0,0,stem,32);box(w-stem,0,w,32);box(0,13.29,w,17.65)
    elif ch=='D':
        polygon([(0,0)]+arch(8.19,8.16,7.81,8.16,-90,0)+arch(8.19,23.93,7.81,8.07,0,90)+[(0,32)])
        polygon([(5.11,4.32)]+arch(7.46,8.34,3.41,4.02,-90,0)+arch(7.46,23.67,3.41,3.98,0,90)+[(5.11,27.65)],0.)
    elif ch=='U':
        polygon([(0,0),(w,0)]+arch(w/2,24.28,w/2,7.72,0,180))
        polygon([(5.1,-.2),(10.66,-.2)]+arch(7.88,24.11,2.78,3.61,0,180),.0)
    if abs(weight)>.014:
        delta=min(31,size(abs(weight)*u)*2+1)
        q=(cv2.dilate if weight>0 else cv2.erode)(q,np.ones((delta,delta),np.uint8))
    return q

def title(img,d,k):
    a=d['amount'];s=img.shape[1]/1920.;x,y=pos(d)
    text=d.get('text','')
    if not text.strip():return
    bold=d.get('side',0)!=0
    z=unit(d)
    width=max(1.,d['width']*z);height=max(1.,d['height']*z)
    glitch=clamp(d.get('glitch',0.))
    # A supersampled strip leaves space at both ends for the memory fragments.
    dpm=max(s,3.)
    pad=141.*z;above=12.*z
    row=np.zeros((size((height+above+5*z)*dpm),size((width+2*pad)*dpm)),np.float32)
    kern=d.get('spacing',1.);weight=d.get('weight',.0)
    font=d.get('font','FiraSans-Regular')
    if bold:
        start=[0,27.68,55.65,82.93,111.2,145.3,169.4];widths=[16,15.68,16,17.38,21.9,14,13.93];base=183.33
    else:
        start=[0.,19.53,42.11,60.18,78.59,97.76];widths=[14.2,14.2,10.87,10.78,11.34,11.23];base=109.
    if len(text)!=len(start):
        mean=base/(len(text)-.35);start=[mean*i for i in range(len(text))];widths=[mean*.661]*len(text)
    offsets=np.array(start)*width/base*kern
    widths=np.float32(widths)*width/base
    r=np.random.default_rng(int(d.get('seed',191))+31*int(k))
    if not bold and len(text)==6 and glitch>0.:
        # A second, collapsing set of positions drives the long horizontal
        # slices. Its leading V and A register before the three back stems.
        guide={
          898:[.0,24,66,211,381,452],899:[.0,26,59,192,362,458],
          900:[.0,22,49,159,390,464],901:[.0,24,52,194,383,463],
          902:[.0,24,52,183,361,453],903:[.0,27,56,174,341,436],
          904:[.0,27,59,160,306,418],905:[.0,34,103,197,284,378],
          906:[.0,42,105,173,244,306],907:[.0,43,93,134,177,218]}
        fixed={898:[17,17,18,96,88,15],899:[17,17,18,96,88,15],
          900:[18,18,18,131,77,13],901:[18,18,53,126,82,14],
          902:[18,18,84,129,91,14],903:[18,18,91,116,99,14],
          904:[19,19,91,108,106,15],905:[23,34,76,67,89,42],
          906:[22,51,56,52,70,57],907:[41,40,32,34,32,31]}
        if k in guide:
            p=guide[k];b=fixed[k]
            m=width/(p[-1]+b[-1])
            offsets=np.float32(p)*m*kern;widths=np.float32(b)*m
    if bold and len(text)==7 and k<929 and glitch>0.:
        offsets=np.float32([0.,38.1,76.4,111.9,146.7,193.7,230.7])*(width/253.)*kern
        widths=np.float32([23.,22.1,23.,24.,34.,21.,22.3])*(width/253.)
    def place(canvas,q,left,top,factor=1.):
        H,W=canvas.shape
        l=round((left+pad)*dpm);t=round((top+above)*dpm)
        h,w=q.shape
        A,B=max(0,l),min(W,l+w);C,D=max(0,t),min(H,t+h)
        if A<B and C<D:
            win=canvas[C:D,A:B]
            np.maximum(win,q[C-t:D-t,A-l:B-l]*factor,out=win)
    for i,ch in enumerate(text):
        if ch.isspace():continue
        if k==898 and i!=2:continue
        if k==899 and i not in [0,2]:continue
        if bold and k==919 and i not in (0,2,3,4):continue
        left=float(offsets[i]);wide=float(widths[i])
        custom=cap(ch,bold,round(weight,2)) if d.get('draw_caps',1) else None
        q=custom if custom is not None else condensed(ch,font,.0)
        q=mask_resize(q,wide*dpm,height*dpm)
        if ch=='É' and (k>=905 or glitch==0):
            accent=np.zeros((size(height*.206*dpm),size(wide*dpm)),np.float32)
            ah,aw=accent.shape
            cv2.fillPoly(accent,[np.int32([(aw*.177,ah),(aw*.608,0),(aw*.977,0),(aw*.407,ah)])],1.)
            place(row,accent,left,-height*.243)
        if not bold and 898<=k<=906 and glitch>.001:
            # Shear only the top of V/A/L. A luminance packet stretches from
            # each vertical stroke. The baseline and crossbar keep their line.
            if wide<26*z:
                h,w=q.shape
                if i<3:
                    q[:int(h*.464)]=cv2.erode(q[:int(h*.464)],np.ones((1,3),'uint8'))
                    place(row,q[:int(h*.427)],left-4.1*z,0,.74)
                    place(row,q[:int(h*.407)],left+2.7*z,0,.54)
                if i==5:place(row,q[:int(h*.277)],left+4.36*z,0,.7)
            else:
                h,w=q.shape
                v,u=np.mgrid[:h,:w].astype('float32')
                u/=w;v/=h
                noisy=mask_resize(r.random((size(h/3),size(w/3)),dtype='float32'),w,h)
                hop=r.uniform(-.07,.07,(h,1)).astype('float32')
                spot=np.exp(-((u-.313-.046*v-hop)/(.14+.082*glitch))**2)
                if i==2 and 902<=k<=904:
                    spot=np.exp(-((u-.095-.031*v-hop*.77)/.156)**2)
                if i==4 and 902<=k<=904:spot=np.exp(-((u-.376-hop*.74)/.216)**2)
                full=(noisy>.46).astype('float32')*.686+noisy*.584
                echo=spot*full
                if ch=='A':echo=cv2.GaussianBlur(q,(0,0),w*.097,sigmaY=.327)*full*1.27
                arms=q*(.48+.458*v)*(1.-np.exp(-u*4.9))*(.869+.374*noisy)
                if ch in 'LEÉ':arms*=np.clip((u-.11)*4,.0,1.)
                fine=np.maximum(echo,arms)
                if i==5 and k==905:fine=np.maximum(fine,.9*spot)
                if i==3 and k==900:fine*=.629
                q=q*(1.-glitch)+fine*glitch
                if ch=='L' and i==3 and k in (901,902,903):
                    place(row,q,left+38.*z,0.)
                    continue
        place(row,q,left,.0)
    if not bold and glitch>0.:
        # Sub-scanline breakup and horizontal scintillation at moving type edges.
        h,w=row.shape
        yy,xx=np.mgrid[:h,:w].astype('float32')
        bands=mask_resize(r.uniform(-1.,1.,(size(h*.49),6)).astype('float32'),w,h)
        fleck=mask_resize(r.random((size(h*.478),size(w*.57)),dtype='float32'),w,h)
        grain=glitch*(1.29*bands+(fleck-.5)*2.14)
        row=cv2.remap(row,xx+dpm*z*grain,yy+grain*.32,cv2.INTER_LINEAR)
        row*=1.+.713*glitch*(fleck-.526)
        if k>=905 and k<911:
            rr=cv2.GaussianBlur(row,(0,0),dpm*glitch*8.,sigmaY=.17*dpm)
            row=np.maximum(row*.969,rr*glitch*.617)
    if not bold and 901<=k<=903 and glitch>.0:
        # Internal outlined registration glyph between two memory packets.
        symbol=np.pad(labelmask('#',33*dpm*z,34*dpm*z,'FiraMono-Bold',.0),3)
        symbol=cv2.morphologyEx(symbol,cv2.MORPH_GRADIENT,np.ones((4,4),np.uint8))
        place(row,symbol,(154-(k-901)*9)*z,1.4*z,.897*glitch)
    if not bold and 907<=k<=911 and glitch>.001:
        l=size(pad*dpm);w=row.shape[1]
        for i in range(1,6):
            shift=size(glitch*(4+i*8.1)*dpm*z)
            rr=np.roll(row,shift,1)
            trail=np.linspace(.0,.54,w,dtype='float32')[None,:]
            row=np.maximum(row,rr*glitch*trail*(1.59-i*.112))
            row[:,max(0,l-shift):l+size(28*z*dpm)]=np.maximum(row[:,max(0,l-shift):l+size(28*z*dpm)],
                np.roll(row,-shift,1)[:,max(0,l-shift):l+size(28*z*dpm)]*glitch*(.224-.029*i))
    if bold and glitch>.001:
        src=row.copy();h,w=row.shape
        yy,xx=np.mgrid[:h,:w].astype('float32')
        noise=mask_resize(r.random((size(h*.4),size(w*.4)),dtype='float32'),w,h)
        slip=(1.-np.clip((yy/dpm-above)/height,.0,1.))**6
        bands=mask_resize(r.uniform(-1,1,(size(h*.38),6)).astype('float32'),w,h)
        dx=(dpm*z*glitch*((slip*.693+.253)*10.4*bands+slip*9.7+1.436*(noise-.5)))
        row=cv2.remap(src,xx+dx,yy,cv2.INTER_LINEAR)
        # Read heads misregister, then meet at the clean bold lockup.
        if k<929:
            echo=(.517*bands+.72)*(.263+.918*noise)
            drift=max(1.,(930.-k)/8.)
            for oid,shift in enumerate((-51.*drift,16.*drift,126.*drift,-135.*drift)):
                gain=(.856,.689,.923,.35)[oid]
                if k>=926 and oid>=2:continue
                if k==919 and oid>=1:continue
                if k==919:shift=-8
                if oid<2:
                    shift*=.246 if k>=925 else .393
                if k==919:gain=.42
                if oid==2:shift=113.*drift
                frag=cv2.remap(src,xx-shift*dpm*z-dx*.903,yy+bands*2.46,cv2.INTER_LINEAR)
                field=(.18+.821*np.sin((xx/dpm)*.183+oid*1.132)+.235*bands) if oid>1 else (.734-.173*bands+.44*np.sin((xx/dpm)*.037+oid))
                row=np.maximum(row,frag*glitch*gain*echo*np.maximum(.0,field))
            if k in (920,921,922,923,924,925):
                tail=labelmask('L',39*z*dpm,33*z*dpm,'FiraSans-Heavy',.0)
                tail*=mask_resize(r.random((29,28),dtype='float32'),tail.shape[1],tail.shape[0])
                place(row,tail,(-86.+(k-920.)*12.)*z,0.,.94*glitch)
        row*=1.-glitch*.232*noise
        if k==919:row*=.881
        # Fine blanks cut the lower part of the delayed address, leaving
        # only short dashes in the margins.
        edge_mask=(xx<pad*dpm-6*z*dpm)|(xx>(pad+width+3*z)*dpm)
        row[edge_mask]*=(np.clip(.469+.54*np.sin(.117*xx/dpm)+slip,.0,1.))[edge_mask]
    # Bring all characters through the same optical aperture.
    row=np.clip(mask_resize(row,(width+2*pad)*s,(height+above+5*z)*s),0.,1.)
    composite(img,row,x-pad,y-above,PAPER,a,d.get('falloff',.5)+.093,.126,.051,3.47)

def path(img,d,k):
    x,y=pos(d);a=d['amount'];s=unit(d)
    X=x+(d['end_x']-x)*s;Y=y+(d['end_y']-y)*s
    side=d['side'];ink=SILVER
    dx=X-x;dy=Y-y;length=max(1.,hypot(dx,dy));ratio=(d['diameter']*.5+1.38)*s/length
    ax=x+dx*ratio;ay=y+dy*ratio
    if k==905 and not side:ax+=dx*.067;ay+=dy*.067
    inkline(img,(ax,ay),(X,Y),ink,.887,.797*a)
    if d.get('echo',0)>.001:
        for i in range(2):
            t=.291+i*.187
            inkline(img,(x-5.+dx*t,y+dy*t),(X-7.,Y+1.),ink,.77,.689*a*d['echo'])
    if d['arrow']>.01:
        t=.465+.045*sin((k-912)*.144)
        px=x+t*dx;py=y+t*dy
        for z in [-1.,1.]:
            angle=atan2(dy,dx)+z*.583
            inkline(img,(px,py),(px+14.1*s*cos(angle),py+14.1*s*sin(angle)),GREEN,1.38,a*d['arrow'])
    if d['rule']>0:
        gap=(12.+(6. if side else 1.))*s
        inkline(img,(x+gap,y+.17),(x+gap+d['rule']*s,y+.29),WHITE,1.38 if not side else 1.211,.831*a)
    if d['diameter']>.05:disc(img,x,y,.504*d['diameter']*s,GREEN,a)

def mark(img,d,k):
    x,y=pos(d);a=d['amount'];s=unit(d)
    w=d.get('width',12.)*s;r=w*.5
    mode=d['mode'];color=INK[int(d.get('tone',2))]
    turn=d.get('angle',.0)
    if mode=='arrow':
        for j in range(max(0,min(12,round(d.get('count',1))))):
            flat(img,x,y+d.get('pitch',.0)*s*j,[(-r,-r*.79),(r,-r*.791),(0,r*.991)],
                 color,a*(1.-.073*j),turn,.678,.142)
    elif mode=='plus':
        inkline(img,(x-r,y),(x+r,y),color,1.68,a)
        inkline(img,(x,y-r),(x,y+r),color,1.68,a)
        disc(img,x,y,.934*s,color,.457*a)
    else:
        err=mode=='error'
        flash=clamp(d.get('flash',.0))
        shade=tuple((1.-flash)*p+flash*.87 for p in color)
        flat(img,x,y,[(-r,-r),(r,-r),(r,r),(-r,r)],shade,a*(.937 if err else .924),turn,.758,.134)
        if err and d.get('cross',0)>.001:
            col=PAPER if d.get('accent',0.)>.37 else (.079,.019,.04)
            cross=clamp(d['cross'])
            radial=r*(.143+.432*cross)
            for i in [-1.,1.]:
                dx,dy=rot(radial,0.,i*45.+turn+d.get('spin',0.))
                inkline(img,(x-dx,y-dy),(x+dx,y+dy),col,2.23*s,a*cross)
def box(img,d,k):
    x,y=pos(d);s=unit(d);view=img.shape[1]/1920.
    a=d['amount'];mode=d['mode'];ang=d.get('angle',.0)
    sx=d['width']*s;sy=d['height']*s
    sig=mode in ('west','east')
    def panel(cx,cy,W,H,A,echo=False):
        if A<.002 or min(W,H)<1.:return
        def pt(l,t):
            p,q=rot((l-.5)*W,(t-.5)*H,ang)
            return cx+p,cy+q
        def line(p,q,c=GRAY,pen=.77,amt=.861):
            inkline(img,pt(*p),pt(*q),c,pen*s,A*amt)
        def patch(u,v,w,h,c,opacity=1.):
            if opacity<.01:return
            l,r=-w*W*.5,w*W*.5;t,b=-h*H*.5,h*H*.5
            px,py=pt(u,v)
            flat(img,px,py,[(l,t),(r,t),(r,b),(l,b)],c,A*opacity,ang,.518,.04)
        def cross(u,v,rad=.058,c=WHITE,opacity=.96,tilt=.0):
            if opacity<=.0:return
            for j in (-1,1):
                dx,dy=rot(rad,rad*j,tilt)
                line((u-dx,v-dy),(u+dx,v+dy),c,1.456,opacity)
        flash=d.get('flash',0.)
        if flash>.001:
            if mode=='east':
                f=(.391,.561,.219,.471) if k<914 else (.021,.529,.462,.468)
            elif mode=='eaststep':f=(.644,.0,.542,.476) if k<=960 else (.358,.382,.347,.472)
            elif k<908:f=(.248,.557,.188,.387)
            elif k<911:f=(.241,.492,.416,.473)
            elif k<916:f=(.035,.48,.379,.431)
            else:f=(.124,.472,.426,.239)
            for j in range(4):patch(.25+.5*(j%2),.25+.5*(j//2),.501,.501,SILVER,flash*f[j])
        for p,q in [((0,0),(1,0)),((1,0),(1,1)),((1,1),(0,1)),((0,1),(0,0))]:
            line(p,q,SILVER,.87 if sig else .816,.735)
        pin=d.get('pin',1.);tip=d.get('cross',.0)
        if mode=='west':
            cross(.156,.818,.037,PAPER,.827 if k>=905 else .116)
            patch(.163,.914,.209,.056,GREEN,.9*pin)
        elif mode=='east':
            if k>=911:patch(.055,.047,.115,.111,GREEN,.964*pin)
        elif mode=='weststep':
            patch(.835,.85,.147,.142,GREEN,pin)
            cross(.181,.157,.051,PAPER,tip)
        elif mode=='westloop':
            cross(.5,.5,.069,RED,pin,13.*sin(.351*k) if k in [926,936,951,955,958] else .0)
        elif mode=='eastloop':
            z=.181 if not echo else .135
            patch(.14,.131,z,z,GREEN,pin)
            cross(.874,.111,.064,PAPER,tip,31.*sin(.374*k) if k in (921,923,924,931) else .0)
        elif mode=='eaststep' and pin>.01:
            line((1.-pin*.41,1.079),(1.01,1.079),GREEN,1.34,.921)
        text=d.get('text','')
        progress=clamp(d.get('reveal',1.))
        if not text or progress<.001:return
        if sig:
            tw=W*1.298;th=.115*H;tu=.637;tv=1.136
        elif mode=='landing':
            tw=.78*W;th=.086*H;tu=.419;tv=.084
        elif mode=='westloop':
            tw=.902*W;th=.117*H;tu=.639;tv=1.096
        else:
            tw=.871*W;th=.114*H;tu=.621;tv=1.109
        # Width is fixed before revealing the mask so labels do not reflow.
        m=labelmask(text,tw*view,th*view,'FiraMono-Bold',.081)
        if progress<.999:
            cut=int(m.shape[1]*progress)
            m[:,cut:]=.0
        px,py=pt(tu,tv)
        composite(img,m,px,py,SILVER,A*.949,.437,.23,.101,2.1,True,ang)
        if progress<.96 and mode!='landing' and k<=919 and progress>.12:
            for j in range(2):
                tx,ty=pt(.9+(j*.513+.464)*(1.-.43*progress),1.16)
                m=labelmask(text[-1-j],W*.052*view,H*.109*view,'FiraMono-Bold',.02)
                composite(img,m,tx,ty,SILVER,A*.82,.48,.15,.021,2.,True,ang)
    if d.get('echo',.0)>.002:
        px=x+d.get('offset',.0)*s;py=y+d.get('shift',-4.81 if k>905 else -27.)*s
        panel(px,py,sx*1.007,sy*.982,a*d['echo'],True)
        if mode=='west' and 917<=k<=919:panel(x-6.,y+1.,sx,sy,a*.416,True)
    panel(x,y,sx,sy,a)

def scan(img,d,k):
    mode=d['mode'];alpha=d['amount'];x,y=pos(d)
    z=unit(d)*d.get('size',1.);s=img.shape[1]/1920.
    lumin=d.get('halo',.0);tr=d.get('trace',1.)
    if mode in ('code','pass'):
        t=d.get('text','');font='FiraSans-Heavy' if mode=='pass' else 'FiraSans-Bold'
        H=d['height']*s*z;W=d['width']*s*z
        if not t:return
        # The straight and italic readouts use a tight counter and stay
        # the same cap height while the letter spacing changes.
        text_mask=condensed(t,font,d.get('spacing',.016))
        if '_' in t:
            # Do not let the underscore increase the nominal cap height.
            capmask=condensed(t.replace('_',''),font,d.get('spacing',.016))
            H*=text_mask.shape[0]/max(1.,capmask.shape[0])
        a=mask_resize(text_mask,3*W,3*H)
        if d.get('dropout',0.)>.05:
            r=np.random.default_rng(k*41)
            gate=mask_resize(r.uniform(.0,1.0,(7,14)).astype('float32'),a.shape[1],a.shape[0])
            a*=1.-d['dropout']*(gate>.81)
        a=mask_resize(a,W,H)
        if mode=='code' and H>7*s:
            m=size(19*s*z)
            bg=np.zeros((size(H+2*m),size(W+2*m)),np.float32);bg[m:-m,m:-m]=1.
            composite(img,bg,x,y,DARK,alpha*.747,5.21,.0,.0,4.,True,d.get('angle',.0))
        composite(img,a,x,y,WHITE,alpha,.472,.614*lumin,.712*lumin,3.683,True,d.get('angle',.0))
        return
    if mode=='arc':
        radius=d['radius']*unit(d);arc=d.get('sweep',142.);start=d.get('angle',.0)
        if radius<=0:return
        # A physical tracker plate has interruptions in its graduated sweep.
        gap=d.get('gap',.0)
        samples=max(12,min(160,round(abs(arc)*.64)))
        verts=[]
        for u in np.linspace(.0,arc,samples):
            dx,dy=rot(radius,.0,start+u);verts.append((x+dx,y+dy))
        for i in range(1,samples):
            if gap>.01 and abs(i/(samples-1)-.151)<gap/max(abs(arc),1)*.5:continue
            a,b=verts[i-1],verts[i]
            inkline(img,a,b,SILVER,d['pen']*1.32,alpha*.378)
            inkline(img,a,b,WHITE,d['pen']*.872,alpha*.657)
        if d.get('double',0) and k>=903:
            for i in range(1,samples):
                if i/(samples-1)<.655:continue
                p,q=verts[i-1],verts[i]
                inkline(img,(p[0]-7.,p[1]-4.),(q[0]-7.,q[1]-4.),PAPER,.712,.679*alpha)
        return
    turn=d.get('turn',.0)
    def Q(p):
        dx,dy=rot(p[0]*z,p[1]*z,turn)
        return (x+dx,y+dy)
    def line(p,q,pen=.831,opacity=.822,c=PAPER):
        if opacity>.0:
            if pen>1.37 and lumin>.01:inkline(img,Q(p),Q(q),c,pen*z*2.,opacity*.173*lumin*alpha)
            inkline(img,Q(p),Q(q),c,pen*z,opacity*alpha)
    def lines(pts,pen=.8,opacity=.84):
        for p,q in zip(pts,pts[1:]):line(p,q,pen,opacity)
    def dot(p,r,amp=.94):disc(img,*Q(p),r*z,WHITE,alpha*amp)
    def tick(p,l,pen=1.,amp=.91):
        u,v=p
        line((u-l,v),(u+l,v),pen,amp);line((u,v-l),(u,v+l),pen,amp)
    if mode=='pin':
        lines([(-4,-4),(4,-4),(4,4),(-4,4),(-4,-4)],1.21,.938)
    if mode=='caret':
        lines([(-10,-2),(-.5,6),(5,1)],1.87)
        line((11,-4),(17,-9),1.71,.89)
    if mode=='compass':
        dot((.0,.0),4.64)
        line((.0,-28*tr),(.0,92*tr),.78,.876)
        line((4,13),(11,97*tr),.89,.721)
        line((-43,-9),(-2,2),1.11,.903)
        lines([(-29,-1),(-1,26),(27,0),(0,-27*tr)],1.994,.988)
        line((-34,28),(-8,28),1.05,.93*tr)
        line((-12,55-9*tr),(-12,33),.831,.971*tr)
        line((-67,56),(57,24),.781,.854*tr)
        line((26,42),(76,21),.812,.69*tr)
        lines([(-43,-20),(-9,-48),(11,-27)],.713,.571*(1.-tr))
        tick((-.14,-1.),6.5,1.14)
        for i in range(6):dot((-12.-i*5,21.+sin(i*3)*4.71),.837,.864*tr)
    if mode=='bearing':
        dot((0,0),4.114,.84-.49*tr)
        tick((0,0),5.3,1.)
        line((-62,0),(42,0),.86,.748)
        line((-22,1),(-22,-51),.917,.843)
        line((-3,5),(-72,83),.77,.876*(1.-tr))
        line((-42,95),(86,18),.853,.953)
        line((10,8),(84,98),.81,.77*tr)
        lines([(-26,-45),(2,-17),(0,4),(-32,81)],.81,.783)
        offset=d.get('offset',.0)
        for dx in [-36,-22]:dot((dx,offset-31.),2.71,tr)
        line((-41,offset-21),(-9,offset-21),3.6,.998)
        line((-41,offset-13),(-8,offset-13),1.43,.968)
        lines([(-38,offset-11),(3,offset-11),(3,offset+32),(-42,offset+32)],1.377,.931)
        line((-43,offset+35),(5,offset+35),1.883,.949)
        line((-13,offset-24),(-1,offset+11),.712,.916)
        line((-34,offset-54),(-54,offset+42),.78,.771)
        for u in (86,91):line((u,-78*tr),(u,14),.731,.873)
        lines([(108,-11),(116,-20),(124,-13)],1.49,.95*tr)
        lines([(129,-10),(137,-1),(119,18),(115,15)],1.538,.979*tr)
        line((99,3),(139,-1),.813,.777*tr)
        if k>=902:lines([(117,54),(174,-4),(186,14)],.858,.884*tr)
    if mode=='bracket':
        dot((-32,-11),2.39,tr);dot((-16,-11),2.18,tr)
        line((-49,0),(-12,0),2.83 if tr>.4 else 2.,.977)
        line((-10,0),(.0,.0),2.98,.933)
        line((-28,5),(0,5),1.611,.78*tr)
        line((0,12),(0,44*tr+1.),1.891,.978)
        line((-42,51),(-12,51),1.291,1.)
        lines([(-63,31),(-34,26),(-68,52)],.87,.92*tr)
        lines([(-39,-1),(-28,17),(-9,30)],.77,.897*tr)
        line((-4,-2),(8,38),.607,tr)
        lines([(-41,-17),(-28,-21),(-18,-18),(-7,-10),(-3,-1)],.78,tr)
    if mode=='axle':
        e=d.get('stem',1.);w=12.
        line((-51,-19),(-1,-32),.893,.946)
        line((-88,-9),(-116,-1),.877,.763)
        line((-3,-28),(38,124*e),1.127,.982)
        line((-1,-32),(-1,-5),1.071)
        line((-1,-5),(-43,-7),.913)
        line((-14,-24),(-3,-24),1.052)
        lines([(-12,-12),(12,-12),(12,16),(-15,16)],1.32,.949)
        line((-18,17),(15,17),.776,.816)
        line((-2,-15),(2,61*e),.856,.816)
        lines([(-21,-9),(-14,-7),(-3,2),(-12,9),(-19,9)],.941,.942)
        for i in range(6):
            u=18.+4.74*i
            line((u,8),(u,8-max(1.,15.-i*2.7)*tr),1.754,.941)
        lines([(23,99*e),(23,89*e),(38,89*e)],1.33,.97)
        lines([(42,105*e),(23,105*e),(23,101*e)],1.22,.91)
        line((41,68*e),(22,104*e),.817,.95)
        line((36,91*e),(36,116*e),1.09,.91)
        line((7,142*e),(36,72*e),.88,.92*e)
        line((4,142*e),(39,103*e),.881,.851*e)
        if k>=900:
            m=labelmask(d.get('text',''),31*z*s,13*z*s,'FiraSans-Medium',.0)
            composite(img,m,x-8*z,y+3*z,PAPER,.962*alpha,.47,.56,.31,2.3,True,1.74)
        else:
            m=labelmask('UNL',24*z*s,13*z*s,'FiraSans-Medium',.0)
            composite(img,m,x-(107-8.28*(k-891))*z,y-36*z,PAPER,.962*alpha,.47,.56,.31,2.3,True,181.)
            lines([(-9,-10),(10,-10),(10,10),(-9,10),(-9,-10)],1.471,.93)
            lines([(-19,-26),(5,-28),(-27,-39)],.84,.968)
            line((-165,-21),(-25,-54),.911,.83)

def draw(img,info):
    functions={'cycle_title':title,'cycle_mark':mark,'cycle_box':box,'cycle_path':path,'cycle_scan':scan}
    # Explicit paint order. The masks are independent of Blender traversal.
    queue=sorted((p for p in info['fx']if p['fx_type'] in functions and p['amount']>.0001),
                 key=lambda p:(p['fx_type']!='cycle_scan',p.get('name','')))
    for d in queue:functions[d['fx_type']](img,d,info['frame'])
    return img
