"""Refraction and solarized edge carried across the glass and its leads.
Only the active CG beauty is sampled. Traffic marks are drawn after this pass.
The leading and trailing edges have independent scene controls.
"""
import cv2,numpy as np
from functools import lru_cache
def sat(x):return np.clip(x,0.,1.)
def s(a,b,x):
    m=sat((x-a)/(b-a))
    return m*m*(3.-2.*m)
def soft(x,r):
    return cv2.GaussianBlur(x,(0,0),max(.15,r),borderType=cv2.BORDER_REFLECT_101)
@lru_cache(maxsize=24)
def random_field(key):return np.random.default_rng(key).standard_normal((371,421),dtype='float32')
def noise(key,u,v):
    return cv2.remap(random_field(key),u.astype('float32'),v.astype('float32'),cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)
def wave(y,z,d,f):
    a=d.get('amount',1.)
    if a<.0001:return
    west=bool(d.get('west',0))
    h,w=y.shape
    cx=d['u']*w;cy=d['v']*h
    step=d.get('unit',1.)*w*d.get('scale',1.)
    if step<1:return
    wx=step*d.get('width',1.);hy=step*d.get('height',1.)
    if west:x1,x2,y1,y2=-1.716,1.492,-.954,2.537
    else:x1,x2,y1,y2=-1.783,3.861,-2.167,4.671
    xlo=max(0,int(cx+x1*wx));xhi=min(w,int(cx+x2*wx+1))
    ylo=max(0,int(cy+y1*hy));yhi=min(h,int(cy+y2*hy+1))
    if xlo>=xhi or ylo>=yhi:return
    sub=y[ylo:yhi,xlo:xhi]
    yy,xx=np.mgrid[ylo:yhi,xlo:xhi].astype('float32')
    u=(xx-cx)/wx;v=(yy-cy)/hy
    key=int(d['seed'])
    crest=d['front'];back=d['wake'];time=(f-1514)*d['travel']
    ratio=.431 if west else 1.
    m=d['scale_noise']/ratio
    h1=noise(key,6.647*u*m+.211*time,4.651*(v-.51*time)*m)
    h2=noise(key+1,u*12.331*m-.713*time,13.484*v*m-.263*time+h1*.377)
    n=noise(key+2,34.261*u*m+.5*h2,43.13*(v-.309*time)*m+1.031*h1)
    dust=noise(key+3,69.696*u*m+time,93.87*v*m-.917*time)
    curl=noise(key+4,3.14*u*m+time*.29,2.133*(v-.24*time)*m)
    ripples=.337*h1+.161*h2+.076*n+.087*dust+.537*curl
    # Rolling front slides down and drifts towards the distribution wires.
    if west:
        center=.097-.403*np.maximum(v,0.)
        width=.531+.146*s(0.,.69,v)
        shape=s(width,.173,np.abs(u-center+.047*ripples))
        cable=s(.981,.429,np.abs(u+.547))*s(1.56,.731,v)
        inside=np.maximum(cable,shape)
        delay=.041*h1+.191*u-.173*u*u
        lead=v+.037*ripples-.283-delay*.19
        band=s(crest+.28,crest-.091,lead)*s(back-.24,back+.051,lead)
        touched=s(-.213,.139,v)*s(.89,.217,np.abs(u-.251))
        post=s(.073,.0,np.maximum(np.abs(u+.693)-.106,0.))*s(1.132,.88,v)
        rim=s(.579,.219,np.abs(u+1.033))*s(1.031,.741,v)
        casing=np.maximum(post*(.41+.59*s(.16,.519,v)),rim*.776)*s(-.06,.628,crest)*s(1.97,1.263,back)
        blend=np.maximum(band*inside,.519*casing)*s(-.897,-.251,v+.287*s(-.598,-.929,u))
        flash=s(.886,.0,np.abs(lead-crest+.284))*shape*sat(touched+shape*.391)
        flash*=.337+.981*s(1.207,.511,crest)
    else:
        # The elbow and the catenary share a wave, while the steel casing
        # holds a shorter, nearly motionless reflection.
        delay=.293*(u-.194)+.074*h1
        lead=v+delay+.069*ripples
        band=s(crest+.55,crest+.11,lead)*s(back-.341,back+.157,lead)
        panel=s(.913,.611,abs(u+.061))*s(2.393,1.78,v)
        pole=s(1.319,.619,np.abs(u-.129))*s(1.31,2.02,v)
        cables=s(1.396,.277,np.abs(u-.716-.339*v+.11*h1))*s(-.616,1.063,v)*s(4.01,3.227,v)
        inside=np.maximum(np.maximum(panel,pole),cables)
        blend=band*inside*(.476+.483*s(-.891,-.137,u)+.333*s(1.341,2.631,v))*s(2.774,1.99,u-.171*h2)
        # Reflected crest near the right edge of the LED panel.
        flash=s(1.571,.096,abs(lead-crest-.017))*s(1.443,.091,abs(u-.487-.327*v+.096*ripples))
        flash*=s(-.941,.146,v)*s(4.46,2.634,crest)
        # Preserve the stand and wheels once the ripple reaches the cable
        # loops. The left edge of the ripple crawls out onto the counterweight.
        leg=s(1.527,2.633,v)*s(1.597,.84,u)
        blend*=1.-d.get('stand_hold',.819)*leg
        blend*=s(.0,.247,np.abs(u-.254)+.217)*s(4.136,3.41,v)
        flash*=1.-.567*leg
    window=s(x1,x1+.167,u)*s(x2,x2-.197,u)*s(y1,y1+.293,v)*s(y2,y2-.336,v)
    blend*=window*a
    if west:blend*=.794+.179*s(.523,1.342,crest)
    rnd=np.random.default_rng(381+f*23+key)
    line=rnd.standard_normal((max(3,round(sub.shape[0]*115./step*ratio)),1),dtype='float32')
    line=cv2.resize(line,(1,len(sub)),interpolation=cv2.INTER_LINEAR)
    # A sharp highlight is dragged through a local curl of the image.
    local=soft(sub,.032*ratio*step)
    dx=cv2.Sobel(local,-1,1,0,ksize=3)*step*.043*ratio
    dy=cv2.Sobel(local,-1,0,1,ksize=3)*step*.043*ratio
    shift=d['refraction']*ratio*step*blend*(.481 if west else .696)
    sx=shift*(.091*ripples+.011*n+.013*line+.037*dx+.096*flash)
    sy=shift*(.016*h1+.014*h2+.006*dust+.044*dy-.083*flash)
    def pull(X,Y,im=y):
        return cv2.remap(im,X.astype('float32'),Y.astype('float32'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)
    impression=pull(xx+sx,yy+sy)
    # Solarisation, etched dark contour and twin highlights all read the
    # displaced signal. Radius is optical and follows the physical housing.
    edge=impression-soft(impression,.0193*step*ratio)
    bandpass=soft(impression,.014*step*ratio)-soft(impression,.064*step*ratio)
    q=soft(impression,(.021 if west else .0107)*ratio*step)
    # Opposing ramps across the same boundary give a thin black line inside
    # a white crest. Its width varies with the amount of light.
    level=sat(q+.018*ripples+.026*h2)
    high=s(.156,.514,level);small=s(.061,.191,level)
    edge1=s(.077,.01,abs(level-.319-.043*ripples))
    edge2=s(.062,.017,abs(level-.226+.027*ripples))
    edge3=s(.072,.011,abs(level-.126-.013*ripples))
    polar=1.-s(.006,.079,abs(level-.691))
    mirror=sat(.013+level*.78+.687*edge2-.841*edge1+.236*edge3-.79*polar)
    polish=s(.016,.187,abs(edge)+abs(bandpass))*s(.019,.081,q)
    if west:
        mirror=sat(mirror+.147*small+.13*high)
        response=s(.012,.074,abs(bandpass)+abs(edge))
    else:
        response=polish
        mirror=sat(mirror+edge*.67+.173*high)
    etched=impression*(1.-response)+response*mirror
    mix=sat(d['chrome']*blend*(.641+.561*polish+.084*h2))
    ref=impression+(etched-impression)*mix
    # The illuminated front travels through the cable field. In its wake
    # the contrast flips back and the old edge vanishes.
    if west:
        U=.497*u-.13+.107*v+.016*h2
        V=.286*v-.171*crest+.046*ripples
        base=sat(.606+.136*curl+.071*h1+.036*ripples+.2*small)
    else:
        U=.493*u-.17-.131*v+.036*h2
        V=.46*v-.291*crest+.151*ripples
        base=sat(.634+.141*curl+.073*h1+.046*ripples)
    original=pull(cx+step*U+sx,cy+step*V+sy)
    halo=soft(original,step*ratio*.071)
    pool=sat((flash*.91+flash*halo*.71+.143*original)*d['splash']*blend*1.79)
    field=sat(base+.226*halo-.93*polish*edge1-.483*response+.063*dust)
    if west:field=sat(field+.166*original-.204*response)
    ref+=pool*(field-ref)
    # Catch the narrow band of the casement and the contour near the pole.
    if west:
        incoming=sat(casing*.86)*s(.041,.249,small)*s(.011,.064,abs(bandpass)+abs(edge))
        core=sat(level*1.581+edge2*.437-.814*edge3-.696*edge1)
        ref+=incoming*(core-ref)
        # The post is seen edge-on through the lower prismatic strip. Read
        # a narrow, inverted reflection from the luminaire and drag it down
        # the metal. Its seam moves with the rolling edge of the glass.
        prism=d.get('prism',1.)
        offset=u+.669+.016*ripples+.013*h2
        seed0=s(-.141,.29,crest)*s(1.317,.704,back)
        slab=s(-.517,-.057,v)*s(1.228,.907,v)*seed0
        edge0=s(.034,.003,abs(abs(offset)-(.056-.019*s(.4,.786,v))))
        spill=s(.076,.011,abs(offset))*slab
        wafer=pull(cx+step*(.101+offset+.033*h2),cy+step*(.123*v-.061+.036*curl))
        lit=sat(.217+wafer*.596-.311*edge0+.679*edge0*edge0)
        ref=ref+prism*spill*(lit-ref)
        line=s(.017,.0,abs(abs(offset)-(.057-.019*s(.4,.786,v))))
        ref+=prism*.731*slab*line*(1.-ref)
        pin=s(.171,.06,np.abs(u+1.06))*s(.196,.084,np.abs(v+.741))*s(.36,.846,crest)
        ref+=pin*prism*(sat(.973*core+.561*high)-ref)
        tail=s(.592,.096,abs(u+.171+.067*ripples))*s(.46,.873,v)*s(1.646,.916,v)
        spark=pull(cx+step*(.177-u*.31+.067*ripples),cy+step*(.397*v-.413+.121*curl))
        ref+=prism*tail*.767*(spark-ref)
        facing=s(.047,.193,abs(edge)+abs(bandpass))
        ref+=.824*s(.234,.0,np.abs(q-.73))*facing*blend*(.047-ref)
    else:
        # The leading edge of the flying bird reflects off the right glass.
        ghost=s(-.251,.28,u)*s(.821,.441,u)*s(.541,-.094,abs(v+.073))
        ref+=(ghost*.763+.033)*sat(original*.57+halo*.29)*(1.-ref)
        ref+=.167*mix*sat(1.93*(impression-.126))*(impression-ref)
        ref+=.48*mix*s(.63,.914,impression)*(impression-ref)
        ref+=.192*mix*polish*sat(.137+.281*n+.293*dust)
        arc=s(.451,.949,u)*s(1.79,2.241,v)*s(4.33,3.517,v)
        ref+=.531*arc*mix*polish*sat(.777+.776*n+.591*dust)*(1.-ref)
        ref+=.441*mix*sat(edge*3.341)*s(.747,.031,abs(v))*s(-.367,.041,u)*(1.-ref)
    ref+=.339*d['streak']*blend*(np.maximum(0.,pull(xx-.043*step*ratio+sx,yy-.126*step*ratio+sy)-.651))*(.371+.153*ripples)
    sub+=sat(blend*1.183)*(np.clip(ref,.0,1.13)-sub)
