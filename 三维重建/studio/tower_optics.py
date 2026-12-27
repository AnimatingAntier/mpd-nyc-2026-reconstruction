"""Optical printing of the press and coverage passes from the sign materials.
The print passes come from the actual Cycles intersections. Neither billboards nor
an independent rectangle generator participate in the plate mask.
"""
import numpy as np,cv2,math
from film import clip,smooth,blur,resize
def engrave(y,z,d,info,extra):
    if not extra or 'Grid' not in extra or 'Press' not in extra:return
    h,w=y.shape;f=info['frame'];s=w/1920.;amt=d['amount']
    u=extra['Grid']
    if amt<.001 or u.max()<.01:return
    x0,y0,r,b=cv2.boundingRect(np.uint8(u>.026))
    step=d.get('subcell',10.5)
    margin=round(step*s*1.8)
    rr=slice(max(0,y0-margin),min(h,y0+b+margin))
    cc=slice(max(0,x0-margin),min(w,x0+r+margin))
    mask=clip(u[rr,cc]);p=extra['Press'][rr,cc].clip(0.,15.)
    a=y[rr,cc];zz=z[rr,cc]
    if a.size==0:return
    t,v=a.shape
    # Quantize only the silhouette of the moving material, with a foreground depth test.
    xs=(np.arange(v,dtype='f')+cc.start+.5)/s/step
    ys=((np.arange(t,dtype='f')+rr.start+.5)/s+107.)/step
    ux=np.floor(xs);vy=np.floor(ys)
    ix=np.int32(np.clip(((ux+.5)*step*s-cc.start),0,v-1))
    iy=np.int32(np.clip((((vy+.5)*step-107.)*s-rr.start),0,t-1))
    def sample(array):return array[np.ix_(iy,ix)]
    def area(arr,q=.81):
        n=max(1,round(q*s*step))
        if n%2==0:n+=1
        return cv2.blur(arr,(n,n))
    cov=sample(area(mask))
    # Fleck marks the blade with an independently moving strip of type.
    fine=clip(sample(area(extra['Fleck'][rr,cc]))/np.maximum(cov,.065)) if 'Fleck' in extra else 0.
    rng=np.random.default_rng(int(d.get('seed',236)))
    seed=rng.random((round(1080/step)+4,round(1920/step)+4),dtype='f')[np.ix_(np.int32(vy),np.int32(ux))]
    # Ragged capillaries stay attached to a real print edge. The small variations
    # in print transfer travel while the plate moves below the fixed register.
    drift=.5+.5*np.sin(.39*ux[None,:]-.51*vy[:,None]-.34*f)
    threshold=.43+.66*(seed-.5)+.15*(drift-.5)
    q=smooth(threshold-.066,threshold+.076,cov)
    chip=d.get('chip',.84)
    skin=(1.-chip)*mask+chip*q
    skin*=1.-(1.-mask)*smooth(.12,.19,sample(zz)-zz)*sample(mask)
    # Pull small emissive halftone features from the non-denoised shader output.
    avg=area(mask*p,.78)/np.maximum(area(mask,.78),.015)
    density=sample(avg)
    outcov=sample(area(mask,2.27))
    tail=sample(area(mask*p,2.27))/np.maximum(outcov,.06)
    bits=(outcov>.041)&(outcov<.45)&(seed+.065*(drift-.5)<.108)
    # Broken dots immediately beyond the edge use only the adjacent press value.
    over=bits*smooth(.009,.094,outcov)*smooth(.04,.008,cov)
    over*=1.-smooth(.17,.51,blur(np.minimum(zz,96.),max(.4,1.7*s))-zz)
    density=np.where(over>.02,tail,density)
    freq=np.sqrt((xs-ux-.5)[None,:]**2+(ys-vy-.5)[:,None]**2)
    f0=.094+d.get('dot_gain',.83)*.154
    micro=smooth(.044,f0+.047,freq)
    # Use the actual press luminance for the complete cells and extend it at the stepped edge.
    keep=.405-.374*fine
    ink=(1.-keep)*density+keep*np.where(mask>.61,p,density)
    ink*=np.maximum(.13,1.+.508*(seed-.5)+.19*(drift-.5))
    # An unexposed screen retains neither clean pinholes nor high contrast.
    # A moving highlight brings otherwise unexposed silver grains above the
    # print threshold. It is modulated by the plate's *own* press and ID.
    luminous=smooth(1230.,1234.,f)
    if np.any(fine) and d.get('silver',1.)>0.:
        front=smooth(1215.,1225.,f)*(1.-smooth(1231.,1236.,f))
        phase=(.62*drift+.38*np.sin(.67*vy[:,None]+.31*ux[None,:]+.27*f))
        grainstep=seed+.401*(phase-.37)
        # Soft bloom inside the physical outline supplies fill to the dim end
        # once the stippled strip changes back to the coarse print.
        lo=sample(area(mask*p,5.41))/np.maximum(sample(area(mask,5.41)),.061)
        rise=smooth(.48,.914,grainstep)
        flake=smooth(.13,.287,grainstep)
        # A trailing skirt survives at the unlit end, without lifting the whole plate.
        wet=smooth(.014,.143,ink)
        salt=(.193+.417*flake+(.413+.971*front)*rise)*ink
        salt+=(.183+.22*front)*wet*rise*rise
        salt+=.147*wet*smooth(.68,.836,grainstep)*front
        lift=(.39+.86*front)*smooth(.36,.755,grainstep)
        level=.15+.85*smooth(.001,.24,ink)
        salt+=.08*lift*level
        salt+=luminous*( .113*lo+.218*smooth(.06,.542,lo)+.042)*(.551+.933*seed)
        tint=clip(fine*d.get('silver',1.)*(.231+.419*smooth(1217.,1225.,f)))
        ink+=tint*(salt-ink)
    # The thick layer responds in clumps. The second screen catches a
    # larger droplet before the darkening stroke passes across the film.
    coarse=smooth(1212.,1215.,f)*(1.-fine)
    patch=np.sin(.309*ux[None,:]-.127*vy[:,None]-.117*f)
    patch+=.67*np.cos(.153*ux[None,:]+.36*vy[:,None]+.079*f)
    # Variation at the scale of several dots, linked to the animated exposure.
    ink*=np.maximum(.106,1.+coarse*(.527*patch+.315*(seed-.5)))
    ink*=1.-coarse*(.13+.249*(1.-smooth(1216.,1218.,f)))
    holes=smooth(.009,.136,ink)
    # In the thin strip the pinholes close as the travelling highlight
    # crosses, then the larger squares develop above them.
    closed=.41+.489*smooth(1219.,1225.,f)-.599*smooth(1229.,1234.,f)
    ink*=1.-(1.-(closed-.162*luminous)*fine)*holes*(1.-micro)
    v1=np.maximum(ink,0.)**.832
    toner=.973*(v1/(v1+.572))**.874
    toner+=.019+(.073-.053*(1.-micro)*holes)*np.exp(-13.82*ink)
    toner+=.011*(1.-micro)*(1.-holes)
    lift=fine*smooth(1229.,1233.,f)
    parity=(np.floor(ux[None,:]*.25)+np.floor(vy[:,None]*.25))%2
    toner*=1.+lift*(.101-.257*(1.-parity))
    toner*=1.-fine*(.076-.027*smooth(1226.,1229.,f))*smooth(1214.,1219.,f)
    toner*=1.-coarse*.241*(1.-smooth(.045,.219,density))*smooth(1220.,1223.,f)*(1.-smooth(1227.,1230.,f))
    toner*=1.-.063*fine*smooth(1220.,1225.,f)*(1.-smooth(1228.,1232.,f))
    shade=(sample(zz)>500.)&(cov<.56)
    skin=np.maximum(over*.853,np.where(shade*(q<.12),mask*.45,skin))
    toner+=over*.298*micro
    scatter=blur(skin*toner,3.4*s)
    sub=1.-.72*chip*mask*(1.-q)*(1.-skin)
    rng=np.random.default_rng(8271+f)
    grain=rng.standard_normal(skin.shape,dtype='f')
    tonal=clip(toner+(.204-.079*fine)*grain*np.sqrt(toner)*(.381+.619*holes))
    out=skin*tonal+(1.-skin)*a*sub
    a+=amt*(out-a+d.get('halo',.16)*scatter*(1.-out))
def edge(y,alpha,d,info):
    h,w=y.shape;s=w/1920.;f=info['frame']
    X=(np.arange(w,dtype='f')+.5)/w;Y=(np.arange(h,dtype='f')+.5)/h
    x=X[None,:];t=Y[:,None]
    a=d.get('amount',1.)
    # Optical flag at camera right. It affects the air behind the structure,
    # leaving the illuminated castings independent of the backdrop.
    gate=smooth(.526,.703,x)*d.get('gate',.96)*(1.-clip(blur(alpha,2.8*s)))
    y-=gate*(y-.026)*(1.-.964*smooth(.089,.27,y))
    left=np.exp(-((x-d['u'])/d['w'])**2-((t-d['v'])/d['h'])**2)
    moving=d['scan']
    line=np.exp(-((.49*x+t-moving)/.153)**2-((x-.535)/.127)**2)
    screen=smooth(.36,.94,alpha)
    high=blur(y,2.31*s)
    ridge=np.maximum(y-high,0.)
    q=d['rim']*left+d['beam']*line
    q+=.211*np.exp(-((x-.47)/.116)**2-((t-.81)/.237)**2)
    glint=screen*(.057+.37*ridge+.19*high)*q
    veil=d['mist']*left*blur(alpha,24.*s)
    # The rotating post passes across a very narrow high key, with a dark return.
    lobe=smooth(.46,.62,x)*smooth(.94,.71,x)
    shade=1.-screen*(.173+.349*lobe)*(1.-smooth(.275,.777,y))*(1.-.78*left)
    y*=1.+a*(shade-1.)
    # The scattering veil never falls quite to black in the occluded metalwork.
    y+=a*screen*clip(1.-y)*(.016+.032*left)
    y+=a*(glint+veil)*(1.-y)
    off=round(.352*w);end=round(.756*w)
    # Grain in the specular hits. The surface has a short light-catching shoulder.
    tile=y[:,off:end]
    n=np.random.default_rng(339+f).standard_normal(tile.shape,dtype='f')
    spec=screen[:,off:end]*smooth(.058,.421,tile)
    r=tile-blur(tile,1.32*s)
    # The bright return runs along the enamel lip and the steel flats.
    # A coarser, vertically streaked grain scatters it on the exposed side.
    X=x[:,off:end]
    mask=smooth(.428,.492,X)*smooth(.681,.59,X)
    small=np.random.default_rng(5887+f).standard_normal((466,541),dtype='f')
    streak=cv2.resize(small,(tile.shape[1],tile.shape[0]),interpolation=cv2.INTER_CUBIC)
    edge=blur(tile,5.31*s)
    east=screen[:,off:end]*(1.-smooth(.402,.467,X))
    tile+=a*east*(.148-tile)*.271
    tile+=a*mask*screen[:,off:end]*(tile-edge)*.109
    tile+=a*spec*((.099+.03*mask)*n+.054*streak+.459*r)
    tile+=a*mask*screen[:,off:end]*smooth(.041,.61,tile)*.012
    np.clip(tile,0.,1.,out=tile)
