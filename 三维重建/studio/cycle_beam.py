"""Directional backscatter for the overhead traffic signal set.
A depth-aware screen-space beam is shadowed by the actual geometry of the
bicycle assembly. Front posts and lamps occlude the shaft. Distances are
normalized to the full camera gate except for focus distances (metres).
"""
import cv2
import numpy as np
from film import blur,resize,clip,smooth
from cycle_optics import depth_resolve,shadow_path,cloud_layers

def crossing(y,z,alpha,d,info,aux):
    f=info['frame'];h,w=y.shape
    a=clip(alpha)
    fx={o['fx_type']:o for o in info['fx']}
    second=fx.get('cross_fill',{})
    shadow=fx.get('cross_shadow',{})
    # The cone moves behind the street as the camera arcs. Fast in, hold,
    # slow drift, acceleration to the last three exposures.
    t=(f-864.)/26.
    phase=float(np.interp(f,[864,865,866,867,868,869,870,878,887,890],
                             [-1.,-.819,-.602,-.437,-.214,.0,.0,.297,.754,1.032]))
    sx=min(1280,w);sy=round(sx*h/w)
    V,U=np.mgrid[:sy,:sx].astype('float32')
    u=(U+.5)/sx;v=(V+.5)/sy
    coords=(u-d.get('u',.526)+.526)
    vz=v-d.get('v',.031)+.031
    mist=cloud_layers(u,v*.53,393,t*.19)
    fibres=cloud_layers(u+.127*v,.103*v,466,.294*t)
    left=d.get('head',.476)-.061+.0619*phase
    tangent=d.get('slope',-.456)*h/w
    spread=d.get('spread',.142)
    height=vz-.014
    dx=coords-left-height*tangent
    soft=d.get('soft',.029)*(1.+height*1.392)
    door=smooth(-soft,soft,dx+.0033*mist+.0009*fibres)
    side=.619+.014*phase+.0032*height+spread*.061
    penumbra=1.-smooth(side-.093,side+.073,coords+.0038*mist)
    centre=np.exp(-((dx-.122-height*.018)/(.182+height*spread))**2)
    strength=.961-.718*height-.152*height*height
    ambient=door*penumbra*(.711+.289*centre)*np.maximum(.0,strength)
    ambient*=(1.+(.014*mist+.013*fibres)*d.get('smoke',.832))
    rim=(u-second.get('u',.679)+.679)-(.572+phase*.025)
    rv=v-second.get('v',.333)+.333
    sidewall=np.exp(-(rim/(.113+.013*rv))**2-((rv-.401)/.362)**2)
    tail=np.exp(-((rim-.112)/second.get('edge',.17))**2-((rv-.521)/.573)**2)
    tail*=1.-smooth(.69+phase*.027+.042*rv,.782+phase*.033+.081*rv,u)
    # Removed or muted child controls have no independent fill or shadow.
    fill_control=second.get('amount',.0)
    sidefill=(.161*sidewall+.12*tail)*fill_control*second.get('dim',.981)
    if fill_control!=1.:
        sidewall*=fill_control
        tail*=fill_control
    # Ray masks are carried by surfaces throughout the orbit. Integrate in the
    # projected direction of light travel. Do not blur across the mast.
    obj=resize(aux.get('Cast',a),sx,sy,cv2.INTER_AREA)
    silhouette=resize(aux.get('Ray',a),sx,sy,cv2.INTER_AREA)
    raw=(.768*obj+.677*silhouette)
    shadowmat=shadow_path(raw.T,-23.1,shadow.get('length',.27),.0036,-.095).T
    veil=1.-clip(shadowmat*(1.19+shadow.get('cusp',.529)))*shadow.get('amount',.0)
    ambient*=veil
    # The rim light of the central delivery basket cuts a second,
    # narrower path. A faint column of smoke catches the light to its right.
    line=(coords-.583-.034*phase)+.231*height
    break_light=.234*np.exp(-((line-.024)/.026)**2)*smooth(-.14,.31,v)*(1.-smooth(.407,.647,v))
    thin=.244*np.exp(-((line+.009)/.027)**2)*(1.-.809*smooth(.474,.716,v))
    ambient*=1.-break_light
    ambient*=1.-.421*np.exp(-((u-.405-.048*phase)/.109)**2-((v-.491)/.159)**2)
    background=1.-(1.-ambient)*(1.-sidefill)*(1.-thin)
    background*=1.-.166*smooth(.612,.91,v)
    background+=.099*np.exp(-((u-.324-.031*phase)/.079)**2-((v-.504)/.265)**2)
    air=ambient
    # Fine and broad returned light from depth discontinuities.
    dep=depth_resolve(z,alpha,w)
    back=smooth(8.761,11.92,dep)
    fg=1.-smooth(7.0,8.63,dep)
    role=clip(aux.get('Air',a*back)/np.maximum(a,.012))
    softbeam=air
    hot=resize(sidewall,sx,sy)
    raking=.197*hot+.131*tail
    extra=np.exp(-((u-.538-.019*phase)/.119)**2-((v-.345)/.186)**2)
    raking+=.139*extra*fill_control
    fog=.634*role*resize(softbeam,w,h)+(.37+.461*back+.32*role)*resize(raking,w,h)
    fog*=second.get('scatter',.85) if fill_control else .831
    fog+=.04*back*resize(tail,w,h)
    nebula=a*fog*(1.-fg)+(1.-a)*resize(background,w,h)
    # Gently sink the midtones of the bottom group. Fine specular edges and
    # hub lights survive the exposure change.
    attenuation=resize(.966-.566*smooth(.613,.911,v)+.083*sidewall,w,h)
    y*=1.-a*(1.-fg)*(.857-.654*smooth(.189,.454,y))*(1.-attenuation)
    # High contrast photochemical response of the polished surfaces only.
    # Use anti-aliased object coverage, so wire highlights stay subpixel.
    dark=smooth(.0,.207,y)
    retained=.426+.604*dark
    gain=second.get('spark',1.81)
    sel=smooth(.207,.522,y)
    lobe=y*retained+(1.-y*retained)*(1.-np.exp(-gain*sel))
    mask=(1.-fg)*clip(1.833*a)*min(1.,fill_control)
    y+=(lobe-y)*mask
    y+=(1.-y)*clip(nebula*d.get('amount',1.))
    edge=blur(clip((y-.74)*4.6),w*.0037)*.216+blur(clip((y-.848)*7.1),w*.0113)*.233
    y+=(1.-y)*edge


def delay(y,d,f):
    """Thin horizontal shift-register errors. The input is always the live
    light, wheel or steel surface rendered in this exposure. The error follows
    its physical anchor when the shot is recomposed.
    """
    amount=d.get('amount',.8)
    if amount<.011:return
    h,w=y.shape
    u=d['u']*w;v=d['v']*h
    b=int(d['band']);sx=d['w']*w;sy=d['h']*h
    x0=int(max(0,u-1.57*sx));x1=int(min(w,u+1.76*sx))
    y0=int(max(0,v-.84*sy));y1=int(min(h,v+.73*sy))
    if x1<=x0+1 or y1<=y0+1:return
    q=np.random.default_rng(int(d.get('seed',74.))*3947+f//3)
    src=y[y0:y1,x0:x1];origin=src.copy()
    zz,xx=np.mgrid[y0:y1,x0:x1].astype('float32')
    dx=(xx-u)/sx;dz=(zz-v)/sy
    def repeat(x,z):
        return cv2.remap(origin,(x-x0).astype('float32'),(z-y0).astype('float32'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    rng=np.random.default_rng(int(d['seed'])*71791+f)
    def pattern(rows,cols=1):
        return resize(q.random((rows,cols),dtype='float32'),x1-x0,y1-y0,cv2.INTER_NEAREST)
    horizontal=pattern(39)
    flutter=pattern(113)
    blocks=pattern(12)
    strength=clip((.61*blocks+.54*horizontal+.394*flutter-.114)*1.37)
    t=smooth(-.67,-.41,dz)*(1.-smooth(.184,.493,dz))
    delay=.043+.161*horizontal+.021*flutter
    if b<2:
        # Stacked comb of reflections around two brackets.
        smear=repeat(xx-(.426+.021*flutter)*sx,zz+.021*sy*(blocks-.4))
        keep=smooth(-.519,-.061,dx)*(1.-smooth(.709,1.036,dx))
        copies=np.zeros_like(origin)
        for j in range(17):
            shifted=repeat(xx-(j*.044+.076+.041*horizontal)*sx,zz+sy*(.073*blocks+j*.005-.071))
            copies=np.maximum(copies,shifted*(.581+.327*rng.random()))
        splash=(np.maximum(0.,copies-.036)*1.24+smear*.447+.039*strength)
        weight=t*strength*keep*amount
        src+=weight*(np.maximum(splash,src)-src)*1.09
        src+=(1.-src)*weight*smooth(.09,.51,blur(splash,w*.0041))*.48
        if b==0:
            p=repeat(xx-.809*sx,zz+sy*.116)
            a=smooth(.426,.711,dx)*(1.-smooth(.886,.951,dx))*t*amount
            src+=a*(p-src)*.632
    if b==2:
        # Gently erase the left-turn panel behind a staircase of faulty scanlines.
        t=smooth(-.677,-.339,dz)*(1.-smooth(.288,.511,dz))
        m=smooth(-.721,-.337,dx)*(1.-smooth(.312,.732,dx))
        jump=(.323*(horizontal-.35)+.216*(blocks-.31)+.041*flutter)*sx
        corrupt=repeat(xx+jump,zz+sy*((blocks-.5)*.216+.068*flutter))
        plate=cv2.blur(corrupt,(max(2,round(.056*sx)),1))
        hold=1.-smooth(.371,.792,dx+.372*dz)
        shear=repeat(xx+sx*(.23+.171*blocks),zz-sy*(.147+.096*horizontal))
        a=m*t*min(1.,1.57*amount)
        soft=1.-smooth(.172,.281,dz+.084*dx)
        damp=1.-.811*smooth(887.,890.,f)
        src+=a*(np.maximum(.104*strength+.49*corrupt,.889*plate+.016)-src)*(.196+.721*soft+.444*(1.-soft)*damp)
        src+=(1.-src)*.45*hold*a*strength*shear
        streak=cv2.blur(np.maximum(shear,corrupt),(max(2,round(.237*sx)),1))
        src+=(1.-src)*a*streak*.916*strength
    if b==3:
        # Carrier echo at frame right. A dark dropout separates the return
        # from the real chrome.
        d0=smooth(.196,.372,dx)*(1.-smooth(.511,.586,dx))
        block=smooth(.463,.539,dx)*(1.-smooth(1.117,1.568,dx))
        echo=repeat(xx-(.513+delay)*sx,zz+sy*.026*(blocks-.5))
        tail=repeat(xx-(.712+.198*delay)*sx,zz+sy*.069*(horizontal-.5))
        a=smooth(-.721,-.431,dz)*(1.-smooth(.382,.674,dz))*amount
        src*=1.-d0*a*.914
        src+=a*block*strength*np.maximum(0.,(echo+.613*tail)*1.261-src)
    np.clip(src,.0,.989,out=src)

def return_glow(y,alpha,d,info):
    """Two diffusion radii, plus the gain peak where the motion of the
    assembly opens the shaft behind the upper container. Lens flare is cut
    by any foreground lamp geometry.
    """
    h,w=y.shape;f=info['frame']
    strength=d.get('amount',1.)
    u0=d.get('u',.516);v0=d.get('v',.476)
    x=(np.arange(w,dtype='float32')[None,:]+.5)/w
    z=(np.arange(h,dtype='float32')[:,None]+.5)/h
    y0=y.copy()
    g=clip((y-.532)*2.75)
    cloud=blur(g,w*d.get('radius',.00148))
    soft=blur(g,w*.00573)
    y+=strength*(1.-y)*d.get('bloom',.846)*(.271*cloud+.429*soft)
    phase=np.interp(f,[864,870,887,890],[-.84,.0,.337,1.])
    q=x-u0-.043-.061*phase+.187*(z-v0+.074)
    s=z-v0+.201
    blade=np.exp(-(q/.0158)**2-(s/.261)**2)
    ray=np.exp(-((q+.015)/.047)**2-(s/.241)**2)
    volume=np.exp(-((x-u0-.044-.021*phase)/.124)**2-(s/.271)**2)
    # The moving flare reflects from the current image, with no plate attached.
    hot=blur(clip((y0-.261)*1.491),.0171*w)
    glow=(.777*blade+.591*ray+.47*volume)*(.496+hot)
    y+=strength*(1.-y)*glow*d.get('hot',.316)*smooth(.171,.294,z)
    for a in info['fx']:
        if a['fx_type']!='cross_halo':continue
        zone=(1.-smooth(.473,.637,abs(x-a['u'])/a['w']))*(1.-smooth(.476,.664,abs(z-a['v'])/a['h']))
        amount=a.get('amount',.5)*zone
        diodes=blur(clip(y0*1.63-.278),.00146*w)
        y+=amount*(1.-y)*(.169*diodes+.29*blur(diodes,.00712*w))
        y+=amount*(blur(y0,w*.00047)-y0)*.352
    # A thin, bright return along the rising diagonal through the glass.
    y+=(1.-y)*strength*soft*clip(y-.447)*.772
