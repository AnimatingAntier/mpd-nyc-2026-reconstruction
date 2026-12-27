"""Optical passes for the bicycle units. All mattes are computed from the
current floating-point render, its depth/coverage and the scene controls.
Lengths are fractions of the picture width, depths are in metres.
"""
import math
import cv2
import numpy as np
from film import clip, smooth, blur, resize, mist, texture

def port(y,z,d,info):
    """Small diffusion of chrome returns and an optical minimum focus distance."""
    w=y.shape[1]
    a=d.get('amount',1.)
    if a<.0001:return
    k=int(info['frame'])
    u=((np.arange(w,dtype=np.float32)+.5)/w)[None,:]
    v=((np.arange(y.shape[0],dtype=np.float32)+.5)/y.shape[0])[:,None]
    # A flag covers the left half of the carrier during the short flash.
    # In the following take it lifts off the axle and the bottom stays in shade.
    if k<=817:
        y*=1.-a*.556*np.exp(-((u-.392)/.143)**2-((v-.527)/.253)**2)
        # A short negative sits on the toe of the print curve.
        y+=a*(.754*clip(y/.754)**.893-y)*.858*smooth(.282,.693,u)
    else:
        lower=smooth(.461,.758,v)*smooth(.589,.882,v)*smooth(.965,.769,v)
        y*=1.-a*.281*smooth(838,829,k)*lower*np.exp(-((u-.473)/.161)**2)
        y*=1.-a*(.159+.162*smooth(832,824,k))*smooth(.531,.129,v)*np.exp(-((u-.471)/.099)**2)
        # Interrupted beams grazing the steel. The response uses floating
        # point luminance at the current depth, so edited spokes and mounts
        # receive the same light shaping regardless of their screen position.
        mid=smooth(.217,.361,u)*smooth(.751,.638,u)*smooth(.906,.714,v)
        shade=d.get('low_light',.283)
        ratio=1.-smooth(.171,.584,y)
        y*=1.-a*shade*ratio*(.164+.986*mid+.214*smooth(824,818,k))
        gleam=smooth(.318,.697,y)*np.maximum(.0,1.-y)
        y+=a*d.get('blade',.593)*gleam*(.491+.817*mid)
        edge=smooth(.342,.184,u)*smooth(.492,.729,v)
        y+=a*edge*y*clip(1.-y)*(.192+.312*smooth(837,845,k)-.389*smooth(823,818,k))
        # At the cut to the long lens the backlight rises behind the final tyre.
        y+=a*.246*smooth(843,845,k)*y*clip(1.-y)
    close=1.-smooth(.062,max(.063,d['near']),z)
    if close.max()>.001:
        close=blur(close,.00062*w)
        y+=(blur(y,d['radius']*w)-y)*close*d.get('defocus',.57)*a
    if k>817:
        # As the wheel fills the negative the reflected strip blooms slightly
        # on the near metal. The far side of the shaft is still behind a flag.
        f=smooth(821,837,k)
        rear=smooth(.87,1.49,z)*smooth(.829,.572,v)
        center=smooth(.323,.462,u)*smooth(.721,.59,u)
        rear*=center*(1.-smooth(843,845,k))
        y*=1.-a*rear*(.088+.113*f)*smooth(.99,.361,y)
        y*=1.-a*.082*(1.-f)*smooth(.832,.566,v)
        near_face=1.-smooth(.566,1.057,z)
        scatter_radius=w*.000476
        thin=blur(y,scatter_radius)
        y+=(thin-y)*d.get('defocus',.541)*a*(.367+.271*near_face)
        y+=a*(1.-y)*blur(clip((thin-.43)*1.98),w*.00156)*d.get('halo',.104)*(.536+.796*near_face)
    highs=clip((y-d.get('threshold',.43))*1.779)
    scatter=blur(highs,.0033*w)*.79+blur(highs,.0116*w)*.21
    y+=(1.-y)*scatter*a*d.get('halo',.121)
    # Fine-pitch rolling stock, irregular in two bands. No image remapping.
    n=np.random.default_rng(269215+int(info['frame']))
    grain=n.standard_normal((round(w*.107),round(w*.237)),dtype='float32')
    grain=resize(grain,w,y.shape[0],cv2.INTER_CUBIC)
    y+=a*d.get('texture',.017)*grain*np.sqrt(clip(y)*clip(1.-y))

def cloud_layers(u,v,seed,t,stretch=0.):
    """Transport three turbulent strata separately, with a small displacement field."""
    n=mist(int(seed))
    x=723*u-163*v+t*88.;y=671*v-272*u+t*35.
    coarse=texture(n,x*.74+68.,y*.683+371.)
    shear=texture(n,y*.713-117.,x*.491+191.)
    bodies=texture(n,1.15*x+38.*coarse-123.-t*132.,1.367*y+18.*shear+201.+t*29.)
    edge=texture(n,2.356*x+32.*shear-t*47.,2.613*y+24.*bodies+62.+t*79.)
    small=texture(n,4.92*x-t*114.+12.*edge,5.71*y+17.*bodies+t*67.)
    return .726*coarse+.327*bodies+.165*edge+.081*small

def shadow_path(alpha,angle,distance,radius,divergence):
    """One-sided line integrals along a slanting family of rays, sampled by the
    camera. A shear and trapezoidal transform align each ray with a scanline.
    All the cast shapes, including the spokes, come from Cycles coverage.
    """
    h,w=alpha.shape
    pad=round(w*.257)
    y,x=np.mgrid[-pad:h+pad,0:w].astype('float32')
    amount=math.tan(math.radians(angle));scale=1.-divergence*.48*(x/w-.4)
    height=(y-.471*h)*scale+.471*h+amount*(x-w*.4)
    source=cv2.remap(alpha,x,height,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
    length=w*distance
    def mean(line,ln):
        return cv2.blur(line,(ln,1),anchor=(ln-1,0),borderType=cv2.BORDER_CONSTANT)
    path=np.zeros_like(source)
    for v,focus,gain in [(.231,.663,.134),(.687,1.,.266),(1.,1.881,.337),(1.41,3.29,.185),(2.16,6.26,.248)]:
        r=blur(source,w*radius*focus)
        path+=gain*mean(r,max(2,round(length*v)))
    v,u=np.mgrid[:h,:w].astype('float32')
    src=(v-.471*h-amount*(u-.4*w))/(1.-divergence*.48*(u/w-.4))+.471*h+pad
    return cv2.remap(path,u,src,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)

def depth_resolve(z,alpha,w):
    # The stochastic Z sample at a fine spoke can hit the transparent world.
    # Resolve finite surface depth by normalized convolution inside the coverage.
    hit=(z<350.).astype('float32')
    cover=hit*alpha
    den=blur(cover,w*.0014)
    h=blur(np.minimum(z,300.)*cover,w*.0014)
    small=blur(cover,w*.0052)
    broad=blur(np.minimum(z,300.)*cover,w*.0052)
    return np.where(den>.014,h/np.maximum(den,.014),broad/np.maximum(small,.005))

def veil(d,u,v,t):
    sx=(u-d['u'])/d['w'];sy=(v-d['v'])/d['h']
    angle=math.radians(d.get('angle',.0));co=math.cos(angle);si=math.sin(angle)
    a=sx*co+sy*si;b=sy*co-sx*si
    s=d['spread']
    tex=cloud_layers(u,v,int(d['seed']),t*d['speed'])
    return d['amount']*np.exp(-1.48*(np.square(a+tex*.073*s)+np.square(b-.063*s*tex)))*np.maximum(.0,1.+s*tex*.46)

def crown(y,z,alpha,d,info,aux):
    """Layer front illumination, anisotropic clouds and the visibility of bicycle
    parts in the oblique light. Air and Cast are premultiplied sample integrals.
    """
    h,w=y.shape
    if d.get('amount',1.)<=.0001:return
    f=info['frame'];t=(f-846.)/24.
    sx=min(w,1376);sy=round(h*sx/w)
    v,u=np.mgrid[:sy,:sx].astype('float32');u/=sx;v/=sy
    dep=depth_resolve(z,alpha,w)
    near=info['optics']['focus']+.18
    dz=dep-near
    shift=near-18.21
    # Large air cells cross the diffusion cone, then break up into smaller eddies.
    flow=cloud_layers(u*.784,v*.567,d['seed'],t*d['drift'])
    wind=cloud_layers(v*.672,u*.741,31,t*.947)
    left=d.get('core',.31)*t*.839-.02
    ramp=smooth(-.104,.113,u-left+.036-.014*v+wind*.017)
    shaft=np.exp(-.397*(((u-d['u'])/d['w'])**2+((v-d['v'])/d['h'])**2))
    base=d['cold']+(d['hot']+.097-d['cold'])*shaft
    base*=.421+.579*ramp
    base*=1.-d['fall']*smooth(.483,1.082,v-.074*wind-.411*u+.079)
    base+=d['texture']*(.941*flow+.817*wind)
    a=resize(alpha,sx,sy,cv2.INTER_AREA)
    cast=resize(aux.get('Cast',alpha),sx,sy,cv2.INTER_AREA)
    path=shadow_path(cast,d['angle'],d['distance']*.454,d['radius'],d['oblique'])
    mass=blur(path,d['feather']*1.72*sx)
    base*=1.-(.814-.402*t)*smooth(.744,1.026,u+.076*wind)*(1.-smooth(.046,.421,v+.048*flow))
    base+=.148*np.exp(-((u-.29)**2/.046+v*v/.139))
    streak=np.zeros_like(path)
    if 'Ray' in aux:
        pin=resize(aux['Ray'],sx,sy,cv2.INTER_AREA)
        dense=blur(pin,.0097*sx)
        thin=pin*(1.-.956*smooth(.251,.806,dense))
        for e in info['fx']:
            if e['fx_type']=='crown_rays' and e['amount']>.001:
                streak+=shadow_path(thin,e['angle'],e['distance']*.85,e['radius']*.81,e['oblique'])*e['amount']
                streak+=shadow_path(pin,e['angle'],e['distance']*.277,e['radius']*1.573,e['oblique'])*e['amount']*.266
    # Sky-side fill separates the shadow of every spoke from the haze.
    shade=np.exp(-d['shadow']*(path*.739+mass*.713))
    # The outer plume receives fill light beyond the body of the sculpture.
    low=smooth(.424,.826,v+.038*wind+(.36-u)*.11)
    edge=smooth(.679,.939,u-.067*wind-.064*flow)
    shade=1.-(1.-shade)*(1.-edge*.951)*(.268+.732*low)
    back=smooth(d['near']-18.21,d['near']-18.21+d['range_m'],dz)
    air=aux.get('Air',alpha*back)
    role=clip(air/np.maximum(alpha,.015))
    veil_air=clip(role*.952+.11*back)
    plume=np.zeros((sy,sx),np.float32)
    extra=np.zeros_like(y)
    for e in info['fx']:
        if e['fx_type']!='crown_mist' or e.get('amount',1.)<=.0:continue
        wake=veil(e,u,v,t)
        plume+=wake
        vdepth=smooth(e['near']-e['fall']*.5+shift,e['near']+e['fall']*.5+shift,dep)
        extra+=resize(wake,w,h)*vdepth
    sky=base*shade
    sky+=np.maximum(.0,base-sky)*clip(plume*.731)*.806
    # A centre dark core follows the projected depth of the full mass of frames.
    block=blur(a,.026*sx)*.447+blur(a,.071*sx)*.553
    shadow=clip(block*1.78)*low
    sky*=1.-shadow*.776
    for e in info['fx']:
        if e['fx_type']=='crown_shadow':
            # A raking beam is cut by the lower part of the assembly. The cone
            # opens into the moving cloud and breaks into glints at its boundary.
            v0=v-e['v']+.041*wind+.029*flow
            u0=u-e['u']-e['drift']-.241*v0+.053*flow+.011*wind
            r2=(u0/e['w'])**2+(v0/e['h'])**2
            umbra=1.-smooth(1.-e['fall']*2.836,1.+e['fall']*2.83,r2)
            sky*=1.-e['amount']*umbra*smooth(.481,.884,v-.029*wind)
        if e['fx_type']=='crown_fill':
            k=clip(veil(e,u,v,t))*(.686+.294*smooth(.059,.201,u))
            sky+=np.maximum(.0,e['white']-sky)*k*.899
            extra+=resize(k,w,h)*role*.373
    sky+=np.maximum(.0,.851-sky)*edge*.426
    # Divergent rays graze the rim of the far-most group, where the
    # scattered light is strong enough to hide the dark rubber.
    slope=(.819-.216*t)
    band=v-.477-slope*(u-.551)+.023*wind+.029*flow
    lobe=np.exp(-np.square(band/.206)-np.square((u-.54)/.112))
    sky+=(base-sky)*lobe*.793
    sky+=np.maximum(.0,.72-sky)*smooth(.445,.691,u)*smooth(.561,.821,v)*.151
    sky+=(base-sky)*np.exp(-np.square((v-.737)/.353)-np.square((u-.128)/.092))*.292
    # A second light enters underneath the strip from the skylight and
    # terminates in the denser lower pocket.
    glint=v-.421-(u-.499)*slope-.031*wind-.019*flow
    outer=np.exp(-np.square((u-.647+.068*t)/.105)-np.square(glint/.082))
    sky+=np.maximum(.0,base-sky)*outer*.799
    sky+=(base-sky)*np.exp(-np.square((u-.17)/.146)-np.square((v-.589)/.206))*.531
    crossbeam=glint-.052
    sky+=np.maximum(0.,base-sky)*np.exp(-(crossbeam/.154)**2-((u-.602)/.163)**2)*.917
    rolling=np.exp(-((u-.168)/.152)**2-((v-.342)/.379)**2)
    sky+=np.maximum(.0,base-sky)*rolling*.542
    # The farther bank curls upward beside the luggage box. Thin out its
    # toe towards the curb, where the right-hand bars are silhouetted.
    under=glint-.171
    delta=blur(wind,.024*sx)*.066+.038*flow
    limb=smooth(.674,.843,u+.013*wind)
    skirt=smooth(.532,.772,v-delta)
    sky+=limb*skirt*(base-sky)*clip(.37+delta*3.39)+.042*limb
    sky+=.045*shaft*smooth(.127,.21,u)*(1.-smooth(.143,.56,v-delta))
    sky+=np.maximum(.0,base-sky)*np.exp(-((u-.516)/.133)**2-((v-.457)/.167)**2)*.612
    sky*=1.-.284*np.exp(-np.square((u-.665)/.105)-np.square((under-.016)/.204))
    sky*=np.exp(-streak*d.get('scale_rays',1.)*1.373)
    # Oblique separation of the lamp streak from the cluster's main shadow.
    open_edge=np.exp(-np.square((crossbeam-.025*flow-.024)/.046)-np.square((u-.566)/.11))
    sky+=(.83-sky)*open_edge*.463
    sky+=.075*np.exp(-((u-.071)/.149)**2-((v-.97)/.138)**2)
    sky+=np.maximum(.0,.76-sky)*smooth(.363,.748,u)*(1.-smooth(.278,.567,v))*.413
    scatter=resize(np.maximum(.0,sky),w,h)
    # Each surface has its own weight relative to the near and far banks.
    front=clip(veil_air*d['cover']*1.388+extra*(.063+.866*role))
    a=clip(alpha)
    mix=clip((1.-a)+a*front)
    # Exposure is accumulated around the existing sharp reflected highlights.
    lit=y*(1.-.324*role*clip(scatter*.973))
    lit+=clip(lit*(1.-lit))*smooth(.091,.457,lit)*.568
    # Integrate light around subpixel returns with coverage-weighted depth.
    # Diffraction disperses a small share of the specular return in distant haze.
    lit*=1.-.523*role*clip(scatter*1.319)
    lit+=np.maximum(0.,.927-lit)*smooth(.609,.939,lit)*.23
    lit*=1.-.214*(1.-smooth(.32,.84,lit))
    core_density=resize(smooth(.411,.971,v)*block,w,h)
    lit*=1.-.431*(1.-smooth(.615,.926,lit))*clip(core_density*1.61)
    lit*=1.+.177*clip(1.-lit)*smooth(.011,.241,lit)
    target=clip(lit+scatter*mix*(1.-lit*.791))
    soft=blur(target,w*.00194)
    strength=blur(role*a,.00153*w)*.674+.289*blur(back*a,.0029*w)
    target+=clip(strength)*.786*(soft-target)*(1.-smooth(.571,.899,lit))
    # Emulsion bloom softens the silhouette of the rear plate and the frame edges.
    target+=.185*(blur(target,.00096*w)-target)
    y+=(target-y)*d['amount']
    glare=blur(np.maximum(y-.451,0.),w*.0027)
    y+=glare*(1.-y)*.044
