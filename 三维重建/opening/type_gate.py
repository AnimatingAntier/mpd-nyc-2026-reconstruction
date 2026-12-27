"""Declaration / moving type and optical writing.
Each glyph has an independent mechanical stop. During printing only, the
travelling slot samples earlier projections of the same solid die.
No motion vector or video inputs. All units are in the 1920 design aperture.
"""
from math import cos,sin,pi,exp
from pathlib import Path
import json
import numpy as np,cv2

def smooth(a,b,f):
    s=min(1.,max(.0,(f-a)/(b-a)))
    return s*s*(3.-2.*s)
def window(a,b,c,d,f):return smooth(a,b,f)*smooth(d,c,f)
def pulse(f,t,s):return exp(-.5*((f-t)/s)**2)
def slot(c,n,f):
    q=c.get(n,{})
    return f-q.get('time_offset',0.),max(0.,q.get('amount',1.))
def _stroke(blank,pts,col,t,S,loop=False):
    if col<.0001 or not len(pts):return
    boxes=np.rint(np.array(pts,dtype=np.float32)[:,:2]*S*16.).astype('i')
    cv2.polylines(blank,[boxes],loop,col,max(1,round(t*S)),cv2.LINE_AA,4)
def _bar(blank,x1,y1,x2,y2,amp,t,S):
    _stroke(blank,[(x1,y1),(x2,y2)],amp,t,S)
def _rect(blank,x,y,w,h,amp,S):
    if amp<=0. or h<=0 or w<=0:return
    x0,x1=round((x-w/2.)*S),round((x+w/2.)*S);y0,y1=round((y-h/2.)*S),round((y+h/2.)*S)
    cv2.rectangle(blank,(x0,y0),(x1,y1),amp,-1)
def marks(blank,c,f,S):
    t,a=slot(c,'crossbars',f)
    if a<.001:return
    for v in (1.,-1.):
        k=t if v>0 else t-1.73
        u=window(16.63,24.,73.,82.,k)
        if not u:continue
        x=960.-v*672.;y=540.-v*331.
        # Two rails come separately to rest on their locating cross.
        dx=131.*(1.-u)**2
        dy=73.*(1.-u)**2
        q=smooth(.16,.93,u)
        _rect(blank,x+v*dx,y,73.*(.61+.39*q),15.,a*u*.993,S)
        _rect(blank,x,y+v*dy,15.,71.*(.61+.39*q),a*u*.993,S)
        if 0.<u<1.:
            _rect(blank,x+v*2.1*dx,y,38.,1.62,a*u*(1.-q),S)
            _rect(blank,x,y+v*2.3*dy,2.01,31.,a*u*(1.-q),S)
    k=window(19.5,28.,71.7,79.,t)
    # A fine engraved datum underneath the line. The three square stops
    # repeat the full stop in the hand-lettered version number.
    if k>.001:
        for v in (-1.,1.):
            x=960.+v*(41.+52.*k)
            y=710.
            for s in (-1.,1.):
                _bar(blank,x-5.2,y-s*5.2,x+5.2,y+s*5.2,a*k*.874,1.59,S)
            _bar(blank,960.,y,x-v*10.,y,a*k*.898,1.46,S)
            for j in range(3):
                m=x+v*(25.+j*7.)
                _bar(blank,m,y-2.,m,y+(2. if j==2 else 1.),a*k*(.629-.121*j),.8,S)
        for i in [-1,0,1]:
            u=window(21.+1.71*i,27.+1.91*i,71.-i*.871,78.-i*.61,t)
            _rect(blank,960.+40.*i,760.-(1.-u)*(23.+5.3*i),9.7,9.7,a*u,S)
def flash(blank,c,f,S):
    # Two type contacts and the opposite-moving release. The bright slit
    # expands along a baseline, then retreats one frame before final contact.
    t,a=slot(c,'scan',f)
    if a<.001:return
    for j in range(5):
        s=t-j*.89
        g=window(4.,7.9,10.,13.66,s)+window(73.,77.,78.7,82.,s)
        if g<.0001:continue
        alpha=a*g
        side=1. if j&1 else -1.
        x=960.+side*(274.+107.*sin(s*.32+2*j))
        y=440.+51.*j+62.*cos(1.+s*.134)
        _rect(blank,x,y,4.+10.*g,6.+13.*g,.63*alpha,S)
        _rect(blank,x-side*(11.+3.*j),y+21.,1.6,5.3,.41*alpha,S)
def typeplate(shape,S,f,c):
    import impression
    blank=np.zeros(shape,dtype=np.float32)
    impression.print_letters(blank,S,f,c)
    import shutter
    shutter.cut(blank,c,f,S)
    blank=drift(blank,f,S)
    marks(blank,c,f,S)
    flash(blank,c,f,S)
    return blank


def register(path,t):
    filename=Path(path)/('Bell_%04d.json'%int(t))
    if not filename.is_file():return {}
    q=json.loads(filename.read_text(encoding='utf8'))
    return q['paths']

def pickup(dst,path,f,S,c):
    # The proof follows the evaluated Blender pin matrices, including any
    # camera or keyframe adjustments made in the source scene. Only this
    # exposure uses a history. The clean 3D beauty render is always current.
    t,amount=slot(c,'guides',f)
    if amount<.001:return
    t=int(round(t))
    on=window(1.,6.,15.,24.,t)
    off=window(70.,76.,80.,86.,t)
    amp=(on+off)*amount
    if amp<.001:return
    q=register(path,t)
    if not q:return
    _,mem=slot(c,'memory',f)
    blank=np.zeros_like(dst)
    # West and east have independent persistence. Only a few of the lines
    # should still be lit as the first line of text becomes readable.
    for dt in range(5,-1,-1):
        table=register(path,t-dt) if dt else q
        if not table:continue
        for key,pts in table.items():
            quadrant,role=key.split(' ')
            east=quadrant[-1]=='E'
            north=quadrant[0]=='N'
            if not pts or min(p[2] for p in pts)<.05:continue
            phase=t-.64*(1-east)-1.16*(1-north)
            lead=window(2.,5.7,8.6,14.1,phase)+window(12.7,15.8,16.3,19.1,phase)
            tail=window(72.,77.7,80.,84.3,phase)
            signal=(lead+tail)*amp*1.41
            if dt:signal*=mem*(.607**dt)
            if signal<.001:continue
            if role in ('arm','wire','rake','blade'):
                if role=='blade' and dt>1 and not north:continue
                if role=='wire' and dt>1:continue
                level={'arm':.539,'wire':.4,'rake':.769,'blade':.401}[role]
                _stroke(blank,pts,signal*level,1.011 if role=='rake' else .671,S)
            if dt==0 and role in ('pin2','pivot','pin0'):
                x,y,z=pts[0]
                r=(11. if role=='pivot' else 6.)*21./max(13.,z)
                if not (0<x<1920 and 107<y<974):continue
                if role=='pivot':
                    _stroke(blank,[(x-r,y-r),(x+r,y-r),(x+r,y+r),(x-r,y+r)],.593*signal,.749,S,True)
                for v in (-1.,1.):_bar(blank,x-v*r*.47,y-r*.47,x+v*r*.47,y+r*.47,.957*signal,1.09,S)
                if role!='pin0':
                    _bar(blank,x+r+4.,y,x+31.+r,y,.391*signal,.67,S)
    np.maximum(dst,blank,out=dst)

def emulsion(y,mask,f,S,settings):
    # A restrained contact print. The heavy black parts of the letter,
    # the keyed highlights and the half-tone needles respond differently.
    mag=float(settings.get('wear',1.))
    if mag<.001 or f<6 or f>87:return
    l,r=round(476*S),round(1452*S)
    a,b=round(239*S),round(797*S)
    roi=y[a:b,l:r];m=mask[a:b,l:r];h,w=roi.shape
    rng=np.random.default_rng(6031)
    def noise(s):
        return cv2.resize(rng.standard_normal((round(558./s),round(976./s)),dtype='f'),(w,h),interpolation=cv2.INTER_CUBIC)
    rough=.0019*noise(13.1)+.0051*noise(1.027)+.0023*noise(4.7)
    grain=np.maximum(.0,noise(1.714)-1.876)
    yy,xx=np.ogrid[a:b,l:r]
    xx=xx.astype('f')/S;yy=yy.astype('f')/S
    # The press glints once upon locking and once upon release.
    sweep=np.exp(-((xx-960.-(f-24.)*49.+(yy-501.)*.33)/62.)**2)*window(17.,19.,28.,34.,f)
    sweep+=np.exp(-((xx-953.+(f-72.)*72.+(yy-501.)*.37)/81.)**2)*window(65.,68.,75.,79.,f)
    gate=.48+.52*np.sin(yy*pi*1.13+.651*f)
    roi+=mag*m*(rough-.057*grain+.043*sweep-.0071*gate)

def drift(blank,f,S):
    # The plate eases back with the dolly and releases with the west drive.
    entry=1.-smooth(5.,26.,f)
    leave=smooth(73.,85.,f)
    if entry+leave<.00001:return blank
    scale=1.+.168*entry-.052*leave
    u=952.*S;v=482.*S
    a=(1.-scale)*u+(-48.*entry+32.*leave)*S
    b=(1.-scale)*v+(13.*entry-12.*leave)*S
    mat=np.float32([[scale,0.,a],[0.,scale,b]])
    return cv2.warpAffine(blank,mat,blank.shape[::-1],flags=cv2.INTER_CUBIC).clip(.0,1.127)

def _street_layer(S):
    # The transfer uses our own next 3D scene and its light / depth outputs.
    # Read the native passes, never a frame of the encoded movie.
    import sys
    base=Path(__file__).resolve().parents[1]
    if str(base/'studio') not in sys.path:sys.path.insert(0,str(base/'studio'))
    import film
    exr=base/'renders'/'01'/'F0000.exr'
    data=film.desk.prepare(json.loads(exr.with_suffix('.json').read_text(encoding='utf8')))
    markers=[p for p in data['fx'] if p['fx_type']=='target' and p['name'].startswith('Marker')]
    anchors=[(d['u']*1920.,d['v']*867.) for d in markers]
    light,alpha,depth,aux=film.readraw(exr,aux=True)
    w=round(S*1920.)
    if w!=light.shape[1]:
        light=film.resize(light,w,method=cv2.INTER_AREA)
        alpha=film.resize(alpha,w,method=cv2.INTER_AREA)
        depth=film.resize(depth,w,method=cv2.INTER_NEAREST)
        aux={k:film.resize(a,w,method=cv2.INTER_AREA)for k,a in aux.items()}
    image=film.desk.trim(film.develop(light,alpha,depth,data,aux),data)
    # Show the portion growing out of the posts first, with the far ground
    # and steam following. Depth discontinuities expose the fine cable runs.
    z=np.float32(np.where(depth>100.,70.,depth))
    r=max(1,int(1.31*S))
    edge=cv2.morphologyEx(z,cv2.MORPH_GRADIENT,cv2.getStructuringElement(cv2.MORPH_CROSS,(r*2+1,r*2+1)))
    edge=np.clip(edge*.19,.0,1.)*np.maximum(.0,alpha-.03)
    return anchors,image,z,edge

def street(dst,f,S,c):
    # Unfold the two crosshairs into the lamps of the independent entrance set.
    t,gain=slot(c,'street',f)
    if gain<.001 or t<83 or f<78:return
    anchors,image,z,edge=_street_layer(S)
    if len(anchors)!=4:anchors=[(275,133),(593,203),(1045,296),(1363,382)]
    a=round(S*107);h,w=z.shape
    out=dst[a:a+h]
    yy,xx=np.ogrid[:h,:w];yy=yy.astype('f')/S;xx=xx.astype('f')/S
    def ease(m):
        u=np.clip(m,.0,1.)
        return u*u*(3.-2.*u)
    trail=t-(89.17+.21*(z-55.)+.0023*(xx-594.)+.0013*(yy-303.))
    gate=ease(trail/6.04)
    q=smooth(87.,96.86,t)
    strength=np.maximum(gate*.873,q)
    under=image*strength
    shafts=np.zeros_like(z)
    for j,(u,v) in enumerate(anchors):
        a0=83.+j*2.89
        gate=smooth(a0,a0+4.31,t)
        if gate<=0:continue
        d2=(xx-u)**2+(yy-v)**2
        if j<2:
            hot=np.exp(-d2/55.**2)
            shafts+=pulse(t,a0+4.07,1.19)*(.191*np.exp(-d2/16.**2)+.069*hot)
        else:hot=np.exp(-d2/91.**2)
        under+=image*gate*hot*(1.-strength)
    rim=np.exp(-((trail-1.35)/1.59)**2)*edge*.061
    output=np.minimum(.957,under+shafts+rim)
    np.maximum(out,output*gain,out=out)
