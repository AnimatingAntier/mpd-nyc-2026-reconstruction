"""Depth dependent shutter and wide-open lens on the road camera."""
import numpy as np
import cv2
from liberty_foil import airbrush,gate,sat

def focus(y,z,d,info):
    h,w=z.shape;s=w/1920.;a=d.get('amount',1.)
    if a<=.001:return
    focus=info['optics']['focus']
    # Defocus the two faces of the intersection by their separate
    # distances. Edge weights are feathered with the aperture circle.
    r=np.linspace(-1.,1.,w,dtype=np.float32)[None,:]
    u=np.abs(r)
    field=gate(u,.56,.976)
    front=sat(airbrush(gate(z/focus,.88,.533),s*1.813))
    back=sat(airbrush(gate(z/focus,1.067,1.144)*gate(z,89.,77.),s*1.136))
    pan=round(max(1,d['sweep']*s))
    far=airbrush(y,d['window_blur']*s)
    if pan>1:far=cv2.blur(far,(pan,1))
    bright=np.maximum(0.,y-.237)
    fringe=airbrush(bright,s*3.091)
    y+=a*field*back*((far-y)*.911+d['lamp_return']*(.753*fringe+.126*bright)*(1.-y))
    y+=a*front*.913*(airbrush(y,s*d['front_blur'])-y)
    if pan>1:y+=a*front*.688*(cv2.blur(y,(pan,1))-y)
    # The defocus distance changes continually along the wet road. Sample
    # its thin-film reflections through an elliptical aperture.
    k=int(h*.863);q=y[k:];dist=z[k:]/max(.1,focus)
    advance=gate(dist,.921,.571)*gate(dist,.294,.467)
    advance*=np.linspace(0.,1.,len(q),dtype='f')[:,None]**.57
    radius=s*d['road_blur'];blur=airbrush(q,radius)
    foot=cv2.GaussianBlur(q,(0,0),sigmaX=2.911*radius,sigmaY=.556*radius)
    q+=a*advance*((blur-q)*.561+(foot-q)*.476)
    y*=1.-a*field*d['falloff']*gate(y,.841,.397)

    for c in info['fx']:
        if c['fx_type']=='glass_wake' and c.get('west') and c.get('amount',0.)>0.:
            cut(y,c,info['frame'])

def cut(y,d,f):
    """Etch the inverted, multi-coated front glass after the focus pull.
    Each contour follows the already projected and shaded scene. Build it
    only in a shallow prism over the crossing, preserving the drawn leads."""
    from liberty_glass import noise
    h,w=y.shape;power=d.get('prism',1.);s=w/1920.
    x0=w*d['u'];y0=h*d['v'];L=d['unit']*w*d['scale']
    if L<1. or power<.001:return
    lo=max(0,int(x0-2.63*L));up=max(0,int(y0-2.51*L))
    hi=min(w,int(x0+1.224*L));bot=min(h,int(y0+2.17*L))
    if hi<=lo or bot<=up:return
    img=y[up:bot,lo:hi]
    Y,X=np.indices(img.shape,np.float32)
    u=(X+lo-x0)/L;v=(Y+up-y0)/L
    t=(f-1511)*.074;sd=int(d['seed'])
    grain=noise(sd+91,u*77.32,v*63.19-t*3.211)
    n=noise(sd+31,u*16.8-t*.47,v*11.3-t)
    m=noise(sd+93,u*7.543+t*.717,v*9.113-t*.834)
    q=n*.41+m*.39+grain*.17
    track=d['front']
    c=u+.686+.0115*q
    near=abs(c)
    pole=gate(near,.123,.071)*gate(v,-1.86,-.737)*gate(v,1.556,1.161)
    bloom=gate(abs(u+.123*v),.681,.424)*gate(v,-.574,-.249)*gate(v,1.246,.717)
    shade=gate(track,-.197,.177)*(1.-gate(track,.77,1.117))
    spill=gate(v,.146,.573)*gate(v,1.361,.981)*gate(abs(u+.236),.479,.21)
    back=gate(u,-.483,-1.197)*gate(v,-2.391,-1.879)*gate(v,-.053,-.749)
    stage=(1.-gate(track,.919,1.181))
    gate0=float(gate(f,1513.,1517.)*gate(f,1563.,1557.))
    pen=sat(np.maximum.reduce((bloom*stage,pole,spill*gate(v,track-1.17,track-.634),back*gate(track,.71,1.146))))
    zone=sat(pen*power*gate0)*gate(u,-2.637,-2.184)
    deviance=.0063+.0067*shade+.0021*back
    tx=X+L*zone*(deviance*q+.0061*shade*m)
    ty=Y+L*zone*(deviance*.71*n+.0034*grain)
    M=cv2.remap(img,np.float32(tx),np.float32(ty),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    soft=airbrush(M,s*1.51)
    edge=np.abs(M-airbrush(M,s*4.77))
    k=soft+.031*q
    core=gate(abs(k-.693),.114,.054)
    line=gate(abs(k-.373),.096,.024)
    sliver=gate(abs(k-.251),.091,.032)
    tip=gate(abs(k-.172),.043,.014)
    effect=sat(.011+M*1.316+sliver*.171+.056*tip-.377*line-.821*core)
    effect*=1.-.57*gate(abs(k-.619),.039,.016)
    effect+=.271*gate(k,.736,.897)
    # A wide prismatic band follows the crest onto the bundle. Only the
    # high-frequency portion of the reflection is inverted there.
    river=gate(v,.001,.28)*gate(v,1.54,.978)*gate(abs(u+.077+.25*v),.658,.173)
    trail=river*gate(abs(v-track+.017*q),.743,.257)
    old=np.maximum(0.,soft-.039)
    cutout=gate(abs(k-.286),.076,.022)
    pre=effect+.336*old+.338*trail*sat(.696-.114*n-1.216*edge)
    pre=pre*(1.-trail*cutout)+.14*trail*cutout
    att=sat(.127+.593*gate(edge,.017,.104)+.867*gate(soft,.501,.813)+.576*trail)
    pre=M+att*(sat(pre)-M)
    # The edge of the long polished collar flashes in the wake, then the
    # entry image gives way to the normal lamp housing.
    selvage=.062-.027*gate(v,.07,.441)
    shell=gate(near,.104,.077)*gate(v,-.493,-.263)*gate(v,1.111,.994)
    inside=gate(near,selvage+.009,selvage-.011)
    line=gate(abs(near-selvage),.013,.0021)
    side=gate(v,.063,.287)*gate(v,1.071,.941)
    lit=.028+.766*line+inside*(.11+.361*side+.081*q)
    halo=airbrush(sat(lit-.366),s*2.117)
    fac=gate(track,.489,1.087)*shell
    pre+=fac*(sat(lit+.28*halo)-pre)
    # Low-level white rings on the distant windows do not change their
    # silhouettes or their positions.
    ap=gate(M,.087,.261)*back
    border=gate(abs(k-.352),.101,.031)
    pre+=ap*(sat(.198+.821*border+.911*gate(k,.531,.741))-pre)
    pin=gate(abs(u+1.051),.267,.114)*gate(abs(v+.527),.21,.033)*gate(track,.791,1.223)
    pin*=gate(abs(m)*.136+abs(u+1.074),.313,.144)
    glint=sat(1.341*M+.147*q-1.33*gate(abs(k-.61),.14,.073)-1.06*gate(abs(k-.411),.088,.011))
    pre+=pin*(glint-pre)
    zone=np.maximum(zone,pin*power)
    img+=zone*(sat(pre)-img)
