"""Monochrome smoke, local specular response and horizontal video memory
faults. The optical gates work on a newly rendered multichannel scene.
No video or reference plates are read.
"""
import math
import cv2
import numpy as np
from film import clip,smooth,resize,blur,texture,mist
from cycle_optics import cloud_layers

def airlight(nx,ny,d,nodes,k):
    v,u=np.mgrid[0:ny,0:nx].astype('float32');u=(u+.5)/nx;v=(v+.5)/ny
    u-=float(d.get('u',.5))-.5;v-=float(d.get('v',.5))-.5
    t=(k-942.)/48*d.get('drift',.781)
    s=int(d.get('seed',486))
    # Distinct motion in front of and behind the structure. Horizontal shear
    # in the rear is strongest during the initial lateral movement.
    travel=.114*smooth(919,891,k)
    a=cloud_layers(1.56*(u+travel)-.041*t,.826*v-.015*t,s,t*.376)
    b=cloud_layers(1.271*(u+travel)+.106,.926*v-.051*t,s+123,t*.42)
    c=cloud_layers(4.7*(u+travel)-.067*t,2.107*v-.029*t,s+173,t*.391)
    a=blur(a,.0027*nx);b=blur(b,.0037*nx)
    n=.691*a+.53*b+.309*c
    wind=d.get('variation',1.)
    u1=u+(.017*a+.0032*c)*wind;v1=v+(.046*b+.0062*c)*wind
    widen=smooth(889,924,k)
    # Independent diffusing light sources with elliptical footprints.
    scatter=np.zeros_like(u)
    for p in nodes:
        if p['fx_type']!='street_smoke' or p.get('amount',1.)<.001:continue
        dy=v1-p['v'];dx=u1-p['u']-dy*p.get('skew',.0)*ny/nx
        soft=np.exp(-((dx/max(.001,p['w']))**2+(dy/max(.001,p['h']))**2))
        amp=p.get('amount',1.)*p['power']
        scatter+=amp*soft*clip(.641+.208*wind*p.get('turbulence',1.)*n)*1.583
    foot=smooth(.818,.986,v)
    light=(.028+.044*widen)*(.83+.142*n)*(1.-.523*foot)
    light*=smooth(.0,.074,u)*smooth(1.,.853,u)
    scatter=(scatter+light)*(1.-.81*smooth(.832,.974,u))
    ss=smooth(906,924,k)
    # Wide-angle rim aperture separates the lamps from the billowing vapor.
    fall=np.exp(-((u-.183)/.117)**2-((v-.371)/.164)**2)
    scatter*=1.-ss*fall*(.299-.064*c)
    scatter+=ss*(.091*np.exp(-((u-.028)/.047)**2-((v-.339)/.211)**2)+.047*np.exp(-((u-.927)/.061)**2-((v-.743)/.25)**2))
    scatter*=1.-ss*.29*np.exp(-((u-.658)/.093)**2-((v-.314)/.17)**2)
    scatter*=1.-.352*(1.-ss)*np.exp(-((u-.096)/.119)**2-((v-.396)/.177)**2)
    scatter+=(.024+.067*widen)*np.exp(-((u-.473)/.272)**2-((v-.921)/.133)**2)
    # The opening to the left remains luminous as the foreground closes in.
    scatter+=(.053+.031*widen)*np.exp(-((u-.169)/.112)**2-((v-.655)/.237)**2)
    scatter+=.058*(1.-widen)*np.exp(-((u-.079)/.109)**2-((v-.486)/.216)**2)
    scatter+=.052*widen*np.exp(-((u-.762)/.083)**2-((v-.372)/.287)**2)
    scatter+=.096*(1.-widen)*np.exp(-((u-.817)/.136)**2-((v-.531)/.367)**2)
    scatter*=1.-(.311-.17*widen)*smooth(.642,.99,v)
    # As the slide ends the west beam falls further down the staircase.
    scatter+=.058*(1.-ss)*np.exp(-((u-.157)/.177)**2-((v-.673)/.269)**2)
    scatter+=.027*ss*np.exp(-((u-.314)/.171)**2-((v-.767)/.128)**2)
    scatter*=1.-.156*ss*np.exp(-((u-.232)/.133)**2-((v-.273)/.32)**2)
    scatter*=1.-.218*ss*smooth(940,917,k)*np.exp(-((u-.729)/.23)**2-((v-.339)/.491)**2)
    scatter*=1.-.171*ss*smooth(942,919,k)*np.exp(-((u-.332)/.141)**2-((v-.168)/.48)**2)
    # Ambient spill through the open entrance and the long shadow behind the mobile.
    scatter*=1.-.832*np.exp(-((u-.57)/.139)**2-((v-.583)/.319)**2)
    return np.minimum(.887,scatter*d.get('fog',1.)),n

def landing(y,z,alpha,d,info,aux):
    k=info['frame'];h,w=y.shape
    amount=d.get('amount',1.)
    if amount<.001:return
    fx=info['fx']
    silver=next((p for p in fx if p['fx_type']=='street_silver'),{})
    gate=next((p for p in fx if p['fx_type']=='street_gate'),{})
    nx=min(1040,w);ny=round(nx*h/w)
    smoke,n=airlight(nx,ny,d,fx,k)
    smoke=resize(smoke,w,h,cv2.INTER_CUBIC)
    m=resize(n,w,h,cv2.INTER_CUBIC)
    u=((np.arange(w,dtype=np.float32)+.5)/w)[None,:]
    v=((np.arange(h,dtype=np.float32)+.5)/h)[:,None]
    wide=smooth(891,919,k)
    air=clip(aux.get('Air',alpha))
    cast=clip(aux.get('Cast',alpha))
    ray=aux.get('Ray',0.*alpha)
    trim=clip(alpha-air)
    early=smooth(913,893,k)
    # AOVs give antialiased occlusion even along spokes and basket wires.
    rear=clip((alpha-cast)*1.48-.71*air)
    dark=clip(trim-rear)
    bg=clip(1.-alpha)
    loc=clip(air/(alpha+.0001))
    # Distance at which the bright side of the support comes in from the left.
    opening=smooth(906,894,k)
    # The exposed steel responds to the streak of light at the top of the stack.
    middle=1.-smooth(.33,.856,v)
    top=middle*np.exp(-((u-(.399-.1*early))/.129)**2-((v-.088)/.368)**2)
    kick=np.exp(-((u-(.391-.124*early))/.124)**2-((v-.216)/.246)**2)
    side=smooth(.437,.591,u)*smooth(.631,.362,v)
    gleam=top*.669+.331*kick
    sidefill=d.get('low_light',1.)*(.911*wide+.089)
    # A hidden child is removed by the desk. Absence must not restore gain.
    gains=silver.get('amount',0.)
    spec=(1.149-.017*wide)*silver.get('return_gain',1.124)
    boost=silver.get('flare',.31)*gleam*.367
    # Suppress unlit spokes by increasing the steepness of the silver toe,
    # especially in the elongated lens at the beginning.
    contrast=.337+.276*early+.288*side+.114*gleam
    value=np.power(clip(y),1.+contrast)
    value*=spec+boost*.76+.021*kick
    # A kicker rolls across the carrier; the front and rear halves fall into
    # shadow before the new lens has reached the full field.
    darkside=smooth(.441,.61,u)
    value*=1.-early*(.326*darkside+.193*smooth(.471,.131,u))
    value*=1.-.103*wide*smooth(.299,.747,v)*smooth(.498,.631,u)
    value=clip(value-.132*clip((value-.623)/.534)**2)
    # Over the lateral slide the light ribbon moves off the forward rim.
    pan=smooth(890,904,k)
    left_rim=np.exp(-((u-(.241+.044*pan))/.133)**2-((v-.387)/.344)**2)
    value*=1.-smooth(914,903,k)*.414*left_rim
    value*=1.-.115*wide*np.exp(-((u-.407)/.143)**2-((v-.33)/.312)**2)
    y+=amount*gains*loc*(value-y)
    # Small highlights survive the first cut while ambient chrome is rejected.
    etched=clip(y-.37*blur(y,w*.0017))
    y+=gains*amount*air*clip(etched-.281)*(.188+.147*early)*(1.-y)*silver.get('sharp',.678)/.678
    # Sculptural crest and fork return; diffusion acts on actual 3-D highlights.
    radiance=blur(clip((y-.326)*1.351)*air,w*.00112)
    glow=blur(radiance,w*.00483)*.911+blur(radiance,w*.0157)*.71
    y+=(1.-y)*gains*(radiance*.257+glow*silver.get('bloom',.76))*(.531+gleam*.147+boost*.26)*silver.get('blade',.769)/.769
    # A strip of negative fill passes under the foremost steel as the
    # street lights reappear. Roll it off as the crown clears the beam.
    burn=smooth(917,919,k)*(.13+.409*smooth(955,917,k))
    front=smooth(.521,.299,u)*smooth(.769,.49,v)
    # The shoulder of a chrome return survives the flag.
    gate_curve=clip((1.-y)*2.21)**.951
    y*=1.-amount*loc*burn*(.296+.613*front)*gate_curve
    y*=(1.-amount*loc*burn*(.174+.096*front)*smooth(.421,.894,y))
    y+=.136*loc*clip((y-.561)*2.91)*clip(1.-y)*smooth(917,919,k)
    y*=1.-amount*loc*.095*wide*smooth(.574,.321,u)*smooth(.638,.913,v)
    # The last part of the move uncovers a diffuse source behind the
    # left rail as the moving wheels leave the overhead reflection.
    exit_light=smooth(941,974,k)
    crown=amount*np.exp(-((u-.394)/.181)**2-((v-.152)/.319)**2)
    y*=1.-crown*loc*(.195*exit_light+.055*wide)*(.329+.671*smooth(.858,.482,y))
    y*=1.-amount*wide*loc*.306*smooth(.594,.287,y)*smooth(.706,.869,v)*np.exp(-((u-.447)/.091)**2)
    # Background haze seen through transparent film, shallow haze on the front
    # of the bicycle, and denser scattering around the rear balustrade.
    shade=(.042+.021*wide)*(.808+.121*m)+.017*top
    rear_depth=smooth(1.17,4.007,z-float(info['optics']['focus']))
    behind=(.238+.187*rear_depth)*smoke+(.034+.044*wide)+.021*m
    fill=smoke*bg+np.maximum(shade,.0)*air
    # Keep the thin distant pole behind the mist. Farther objects scatter
    # more of the incident light, especially while sliding out of the tunnel.
    distant=rear*smooth(.307,.205,cast/np.maximum(.001,alpha))*smooth(.601,.729,u)
    fill+=rear*behind+dark*(.005+.021*smoke)
    fill+=distant*(.599*smoke-.052+.018*wide)
    fill+=.032*smoke*rear*wide
    fill*=1.-crown*(.115*wide+.254*exit_light)
    fill+=exit_light*.077*np.exp(-((u-.159)/.181)**2-((v-.417)/.288)**2)*(bg+rear)
    fill+=.03*smooth(.155,.034,u)*smooth(.265,.58,v)*smooth(.764,.591,v)*dark*wide
    # Pedestrian underpass falls into shadow under the rear hoop.
    fill+=.076*wide*sidefill*smooth(.658,.917,v)*np.exp(-((u-.419)/.237)**2)*clip(1.-air-dark)
    fill*=d.get('scatter',1.)
    fill+=.011*(1.-wide)*air
    # During the early slide the rear wall belongs to a darker plane than the entrance.
    y*=1.-(.925*early+.186*wide)*clip(rear)
    # A restrained shoulder on reflected road markings, concrete and steel.
    edge_gate=trim*smooth(.519,.615,ray)
    deck=trim*smooth(.237,.409,ray)*(1.-smooth(.429,.551,ray))
    oblique=smooth(.573,.81,u)
    globe=trim*smooth(.955,1.114,ray)
    lane=smooth(1.452,1.338,ray)*globe
    edge_gate*=1.-.849*lane
    y+=amount*edge_gate*(1.-y)*clip(y*(.614+wide*.293))*(1.-.541*early*oblique)
    y+=amount*deck*y*clip(1.-y)*(.628*np.exp(-((u-.241)/.179)**2)-.411*smooth(.34,.74,u))
    west=smooth(.258,.167,u)*smooth(.581,.797,v)
    y*=1.-.76*early*west*edge_gate
    y*=1.-.111*wide*deck
    # Two banks of street furniture emerge as the lens changes. Distant
    # rails disappear into the mist on the close end of the same move.
    left_return=rear*smooth(.521,.272,u)*smooth(.263,.537,v)
    veil=left_return*smooth(913,899,k)
    y*=1.-.919*veil
    y*=1.-(.63+.21*exit_light)*distant
    fill+=veil*clip(.633*smoke-.047)
    # The very thin mast is in the mist, behind the gate, throughout.
    fill+=distant*(.048-.178*smoke)
    west_steps=smooth(.586,.731,v)*smooth(.261,.063,u)*edge_gate
    eastern=smooth(.678,.791,v)*smooth(.696,.769,u)*edge_gate
    y*=1.-(.167*opening+.264*smooth(900,901,k)*smooth(905,904,k))*eastern-.079*wide*eastern
    y*=1.-.499*opening*west_steps
    y*=1.-.539*wide*west_steps*smooth(.971,.87,v)*smooth(.131,.21,u)
    y*=1.-.611*smooth(908,903,k)*smooth(.843,.933,v)*smooth(.614,.641,u)*smooth(.799,.724,u)*edge_gate*smooth(.781,.694,ray)
    y*=1.-.771*opening*smooth(.703,.611,u)*smooth(.53,.591,u)*edge_gate*smooth(.843,.94,v)
    fill+=west_steps*.028*(1.-.91*early)
    y+=amount*(1.-y)*clip(fill)
    y*=1.-.574*distant*smooth(.447,.833,v)*smooth(.642,.744,u)
    # Micro-diffusion of the hard lighting. Restrict halos to shuttered lamps.
    signal=smooth(.712,1.271,ray)*(1.-.88*lane)
    strip=trim*smooth(1.463,1.599,ray)
    # The two high strips are slits in the housing. Attenuate stray light
    # on the edges without changing the animated position of either lamp.
    y*=1.-.233*amount*wide*strip*(1.-.574*smooth(.47,.83,u))
    signal*=1.-.751*strip*wide
    fire=clip((y-.438)*1.98)*clip(signal+edge_gate*.236+air*.114)
    fuzz=blur(fire,w*.00223)*.58+blur(fire,w*.00784)*.549
    y+=amount*(1.-y)*fuzz*(1.592+.447*early)
    echo=next((p for p in fx if p['fx_type']=='street_echo' and p['amount']>.002),None)
    memory=rail_sample(y,echo,k) if echo else None
    if gate.get('amount',.0)>.0:
        gate_out(y,air,ray,alpha,k,u,v,gate,w)
    if memory is not None:rail_return(y,memory,echo,k)
    defocus=d.get('defocus',.69)
    if defocus>0:
        sigma=w*.000516
        high=blur(y,sigma)
        edge=.247+.306*smooth(.14,.493,np.abs(u-.465))+.271*smooth(.661,.952,v)
        y+=amount*defocus*(high-y)*edge

def gate_out(y,air,ray,alpha,k,u,v,d,w):
    amp=d.get('amount',1.)
    if d['early']+d['upper']+d['black']+d['relight']<.001:return
    high=smooth(d.get('threshold',.376)*.397,.86,y)
    x=d.get('split_x',.263);h=d.get('split_y',.187)
    feather=max(.08,d.get('shutter',.73)/.73)
    r=d.get('right_x',.581);b=d.get('right_y',.772)
    # Top left and bottom right shutters reverse on the return cut.
    if d['relight']>.001:
        left=smooth(x+.021*feather,x-.042*feather,u)*smooth(h+.048+.003*feather,h+.048-.004*feather,v)
        right=smooth(r-.003,r+.003,u)*smooth(b-.047,b-.039,v)*smooth(.963,.955,v)
        patch=np.maximum(left,right)
        signal=smooth(1.,1.313,ray)
        y*=1.-d['relight']*amp*patch*(1.-np.maximum(signal,air))
    if d['early']+d['upper']+d['black']<.001:return
    # A short transition to the bright-only pass. Preserve the signal lenses,
    # then let the cold metal disappear progressively toward the loading dock.
    lamps=smooth(.866,1.17,ray)
    building=clip(1.-air)
    hot=clip(air+lamps)
    upper=smooth(.9,.581,v)*np.exp(-((u-.43)/.244)**2)
    metal=(.323+.691*high)*(.106+1.117*upper)*smooth(.813,.572,v)
    metal*=.276+.724*np.exp(-((u-.422)/.168)**2-((v-.201)/.393)**2)
    metal*=1.-.681*smooth(.491,.673,u)
    anchor=np.exp(-((u-.442)/.142)**2-((v-.294)/.321)**2)
    # Only a very small, moving area of the object remains reflective in the scan.
    arc_open=smooth(.321,.502,u)*.713+.248
    metal*=.389+.659*arc_open+.378*anchor
    metal*=1.-.849*smooth(.422,.272,u)*smooth(.098,.328,v)
    metal*=1.-.698*smooth(.417,.584,v)*smooth(.489,.337,u)
    metal*=1.-.282*np.exp(-((u-.353)/.098)**2-((v-.138)/.21)**2)
    cut=clip(hot*(lamps+metal*d.get('keep',.942)*smooth(.027,.543,y)))
    faint=clip(.006+.51*high)*smooth(.11,.93,y)
    # Residual outline of the handrails and a single square of reflected pavement.
    rails=clip(1.-smooth(.887,.96,v))*smooth(.613,.765,v)*smooth(.76,.58,u)
    bits=smooth(.86,.949,u)+smooth(.169,.066,u)
    residual=faint*(.31*rails+.239*bits)
    if k>=913:residual+=bits*.229*smooth(.303,.691,ray)
    # Legible trim on the two switch panels and the small enamel sign,
    # independently of the bicycles' closing shutter.
    if k>=913:
        upright=smooth(.608,.45,v)*.127+smooth(.426,.516,v)*smooth(.797,.682,v)*.731
        plate=smooth(.919,.961,u)+smooth(.097,.052,u)
        residual+=upright*plate*smooth(.718,.757,ray)*smooth(1.121,.893,ray)
    if k>=907:
        residual+=.65*smooth(.924,.944,u)*smooth(.833,.881,v)*smooth(.975,.92,v)*smooth(.527,.652,ray)
    residual*=1.-.928*bits*smooth(.681,.877,v)*smooth(.838,.971,u)
    residual*=1.-.95*bits*smooth(.211,.021,v)
    # The square of paint at the very bottom survives in the black exposure.
    residual+=.84*smooth(.939,.971,u)*smooth(.793,.885,v)*smooth(.949,.90,v)*smooth(.55,.642,ray)
    dark=clip(cut+building*residual)*d.get('decay',1.)
    dark*=1.-.864*smooth(.71,.811,u)*smooth(.294,.121,v)*smooth(.807,1.419,ray)
    if d['early']>.001:
        tl=smooth(x+.021*feather,x-.014*feather,u)*smooth(h+.007*feather,h-.006*feather,v)
        br=smooth(r-.033,r+.034,u)*smooth(b-.006,b+.006,v)
        left=smooth(x+.187,x-.047,u)*smooth(.216,.663,v)*.437
        eco=clip(smooth(.36,.173,u)*smooth(.227,.646,v))
        body=.072+.447*smooth(.301,.356,u)*smooth(.637,.519,u)*smooth(.953,.236,v)
        keep=np.maximum.reduce([dark,clip(tl+br),left,clip(.456*eco+.433*body)])
        stay=.893*hot*(.578+.559*high)+lamp_factor(lamps)
        stay*=1.-.263*smooth(.386,.21,u)*smooth(.147,.385,v)*air
        keep=np.maximum(keep,stay)
        y*=1.-amp*d['early']*(1.-clip(keep))
    if d['upper']>.001:
        left=smooth(x+.23,x+.063,u)*smooth(.559,.793,v)*.394
        stairs=smooth(.718,.85,u)*smooth(.694,.867,v)*.406
        light=clip(.009+left+stairs*d.get('stairs',1.)+.251*upper)
        y*=1.-amp*d['upper']*(1.-np.maximum(light,dark))
        y+=d['upper']*amp*air*(1.-y)*(.274*y+.113*smooth(.037,.189,y))*upper
    if d['black']>.001:
        low=smooth(.371,.161,u)*smooth(.486,.923,v)*.106
        ghost=clip(dark+low*.068)*clip(.079+smooth(.997,.701,v)+lamps)
        ghost+=.388*residual*building*bits*smooth(.773,.923,v)
        ghost*=1.-.926*air*smooth(.42,.229,u)*smooth(.174,.341,v)
        ghost*=1.-.413*air*smooth(.4,.272,u)*smooth(.342,.22,v)
        ghost*=1.-.447*air*smooth(.418,.667,v)*smooth(.548,.389,u)
        ghost=clip(ghost)
        ghost*=1.-.741*smooth(.926,.989,u)*smooth(.372,.045,v)*building
        ghost*=1.-.874*smooth(.919,.977,u)*smooth(.196,.424,v)*smooth(.516,.426,v)*building
        if k==908:ghost=np.maximum(ghost,smooth(.69,.828,u)*smooth(.711,.849,v)*.41)
        y*=1.-amp*d['black']*(1.-ghost)
        y[:]=np.maximum(0.,y-.0069*amp*d['black'])
        # Restore a few glints at the upper edge without filling the spokes.
        upper_metal=smooth(.241,.396,u)*smooth(.611,.47,u)*smooth(.509,.199,v)
        y+=air*amp*d['black']*(1.-y)*(.024+.14*y)*upper_metal
        y+=.092*amp*d['black']*upper_metal*blur(y,.00197*w)
        # A few broken scan rows survive even when the wheel edges are lost.
        if k>=910:
            q=np.random.default_rng(7004+int(k))
            nh=max(4,round(y.shape[0]*1920./w/1.67))
            micro=cv2.resize(q.random((nh,47),dtype='float32'),(w,y.shape[0]),interpolation=cv2.INTER_NEAREST)
            ripple=clip(micro*1.438)
            y*=1.-amp*d['black']*air*(1.-ripple)*smooth(.083,.174,v)*smooth(.602,.382,v)*.841
        y+=(1.-y)*amp*d['black']*(.38*blur(y,.00114*w)+.57*blur(y,.00441*w))

def lamp_factor(lamps):return clip(.917*lamps)

def delay(y,d,f):
    """Two offset video-memory bands. Read a row of rendered highlights,
    quantize it into packets and hold selected bright words to the right.
    Only the currently developed floating point render is sampled.
    """
    amp=d.get('amount',1.)
    if amp<.001:return
    h,w=y.shape
    k=float(f);s=w/1920.
    seed=int(d.get('seed',124.))
    lo=d.get('v',.311)>.47
    width=w*max(.001,d['w']);bound=h*max(.001,d['h'])
    a=max(0,round(h*d['v']-bound*.5));b=min(h,round(h*d['v']+bound*.5))
    x0=round(d['u']*w)
    start=max(0,round(x0-width*(.635 if lo else .963)))
    core_end=round(x0+width*(.288 if lo else .255))
    total_end=core_end+round(d.get('tail',.22)*w*(.638 if lo else .389))
    end=min(w,total_end)
    if b-a<4 or end-start<5:return
    p=y[a:b,start:end]
    m,n=p.shape
    v=((np.arange(m,dtype=np.float32)+.5)/m)[:,None]
    u=((np.arange(n,dtype=np.float32)+start-x0)/width)[None,:]
    q=np.random.default_rng(seed*301+round(7*f*d.get('speed',.78)))
    r=np.random.default_rng(seed*407)
    def scan(g,n0,cols=1):
        a0=g.random((max(2,round(m/(n0*s))),cols),dtype='float32')
        return cv2.resize(a0,(n if cols>1 else 1,m),interpolation=cv2.INTER_NEAREST)
    fragment=scan(q,3.7,16)
    flutter=scan(q,1.15)
    line=scan(r,1.78)*.53+flutter*.34+scan(r,3.3)*.33
    gaps=smooth(.113,.387,scan(r,12.7)+.23*scan(q,5.4))
    bright=clip((p-.091)*1.233)
    # Collect the energy of the moving wheels, including highlights in the
    # row just above the lower gate when the bottom of the picture is black.
    down=cv2.resize(bright,(18,m),interpolation=cv2.INTER_AREA)
    strength=clip(np.max(down,axis=1,keepdims=True)*2.34+np.mean(down,axis=1,keepdims=True)*2.09)
    guide=.311+.467*line+.301*strength
    blocks=scan(r,29.,5)
    if lo:
        high=smooth(.331,.199,v)
        hold=(.36+.598*high)*(.753+.34*scan(r,7.3,7))
        front=-.599+.211*high+.184*scan(r,13.)-.218*(1.-amp)
        left=smooth(front,front+.09,u)
        main=1.-smooth(.264,.291,u)
        reach=1.-smooth(.284,.36,u)
        extension=.379*(1.-smooth(.208+.434*high,.329+.477*high,u))
        endgate=.17+.493*high
        envelope=left*(main+.33*extension+endgate*(1.-reach))
        envelope*=1.-smooth(.863,1.,v)*smooth(.0,.284,u)
        # One very narrow long read through the upper rows.
        long_read=np.exp(-((v-.077)/.087)**2)
        envelope+=.479*long_read*smooth(-.08,.11,u)
        body=(.106+.177*hold)*guide
    else:
        front=-.818+.252*scan(r,19.7)-.199*line
        left=smooth(front,front+.461,u)
        rectangle=1.-smooth(.231,.261,u)
        echo=1.-smooth(.863,.936,u)
        edge=1.-smooth(.883,1.,v)
        envelope=left*(.749*rectangle+.267*echo)
        envelope*=1.-.641*smooth(.554,.649,u)*smooth(.281,.691,v)
        envelope*=.79+.253*edge
        body=(.173+.146*smooth(.409,.039,v))*guide
    if f>=919:
        # The final buffer is read out over the newly exposed right wheel.
        envelope*=smooth(-.48,-.06,u)*1.137
        if not lo:
            envelope=np.maximum(envelope, .763*smooth(.173,.351,u)*smooth(.588,.432,u))
    envelope*=smooth(.0,.053,v)*smooth(1.,.934,v)
    pattern=clip((line-.231)*1.616)*(.694+.519*fragment)*(.761+.42*blocks)
    echo0=(body*(.213+.846*pattern)*gaps)
    roll=clip(amp*envelope)
    p+=roll*(echo0-p*(.444 if f>=919 else (.271 if lo else .589)))
    # A handful of lines keep the image but slip their horizontal registration.
    drift=scan(q,1.74)
    idx=(drift[:,0]>.688)
    if idx.any():
        yy=np.where(idx)[0]
        rows=yy[:,None]
        x=np.arange(n,dtype=np.float32)[None,:]
        q0=np.rint(np.maximum(.0,x-(drift[idx]-.641)*64*s)).astype('int32')
        p[idx]+=roll[idx]*d.get('edge',.711)*.531*(p[rows,q0]-p[idx])

def rail_sample(y,d,k):
    """Read the bent rail and post before the scanner closes. Intermediate
    values are luminance, never a stored plate. The read head can be offset
    independently from the tracked write head."""
    h,w=y.shape;s=w/1920.
    rx=d['read_x']*s;ry=d['read_y']*s
    sw=max(2,round(d['width']*s*.5));sh=max(2,round(d['height']*s*.5))
    samples=[]
    for delta,off,ww,hh in [(0.,.0,sw,sh),(63.,12.,round(.64*sw),round(1.81*sh))]:
        x=round(rx+delta*s);top=round(ry+off*s)
        if x<ww+1 or x>=w-ww-1 or top-hh<0:continue
        z=y[top-hh:top+hh,x-ww:x+ww]
        gate=np.hanning(ww*2).astype('float32')[None,:]
        yy=((np.arange(z.shape[0],dtype='float32')-hh)/hh)[:,None]
        fall=smooth(.99,.398,np.abs(yy)) if not delta else smooth(-.694,-.513,yy)
        part=clip((z-(.091 if k<905 else .131))*2.46)*np.sqrt(gate)*fall
        samples.append((delta,off,ww,hh,part))
    return samples

def rail_return(y,memory,d,k):
    w=y.shape[1];s=w/1920.
    x=(d['u']*1920.+d['offset_x'])*s;y0=(d['v']*867.+d['offset_y'])*s
    strength=d['amount']*d.get('mix',.92)
    n=max(0,min(10,round(d['taps'])))
    for delta,off,ww,hh,part in memory:
        if delta and k>=908:continue
        for j in range(n):
            tx,ty=j*d['stride'],(.71 if k>=905 else -.63)*j
            if k<=899 and j==0 and k<893:continue
            if n==4:
                tx+=(-.021,-.223,-.341,.0)[j]*d['stride']
                ty-=6.*int(j>1)
            if 905<=k<=907:ty+=0. if j==1 else 7.
            if k>=908:ty-=j*2.9
            px=round(x+(delta+tx)*s)-ww;py=round(y0+(off+ty)*s)-hh
            patch=part
            if k>=905:
                patch=cv2.resize(patch,(size0:=max(round(2*ww*.849),1),max(1,round(patch.shape[0]*(.787 if k<=908 else .549)))))
                px+=ww-size0//2;py+=round(.22*hh)
            l=max(0,px);r=min(w,px+patch.shape[1]);t=max(0,py);b=min(y.shape[0],py+patch.shape[0])
            if l>=r or t>=b:continue
            a=patch[t-py:b-py,l-px:r-px]
            p=y[t:b,l:r]
            a=cv2.dilate(a,np.ones((1,max(2,round(1.32*s))),'uint8'))
            p+=(1.-p)*a*strength*(.963 if delta else 1.09)
