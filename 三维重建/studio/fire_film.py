"""05 • Optical exposure of the two walls, flying stair and wet street lights.

The six coverage passes come from Cycles material / object indices. The
sources for highlights are the lit surfaces, never a stored picture.
All motion and lenses are evaluated independently for each exposure.
"""
from math import exp,pi
import cv2
import numpy as np
from film import smooth,blur,resize,clip
from phosphor import expose

def locate(info):
    p={o['role']:(1920*o['u']+o.get('dx',0.),867*o['v']+o.get('dy',0.))
       for o in info['fx'] if o['fx_type']=='fire_pin'}
    def at(name,x,y):return p.get(name,(x,y))
    return at

def fields(im,info):
    h,w=im.shape
    tw=min(978,w);th=round(h*tw/w)
    v=np.linspace(0.,867.,th,dtype=np.float32)[:,None]
    u=np.linspace(0.,1920.,tw,dtype=np.float32)[None,:]
    def out(p):return cv2.resize(np.broadcast_to(p,(th,tw)),(w,h))
    return u,v,out

def flag(info,d,u,v):
    """A second lamp exposure for the wall, interested only in direct rays.
    Intersect the camera ray with the masonry and test its segment to the lamp
    against the articulated steel box. Return occlusion and contact weight.
    """
    p={o['role']:np.asarray(o['origin'],dtype=np.float32) for o in info['fx'] if o['fx_type']=='fire_throw'}
    if not {'key','origin','right','up','corner','rear','top','side'}<=p.keys():return None
    base=p['corner']
    basis=np.stack([p[n]-base for n in ('side','rear','top')],axis=1)
    if abs(np.linalg.det(basis))<1.e-6:return None
    inv=np.linalg.inv(basis)
    normal=np.cross(p['right']-p['origin'],p['up']-p['origin'])
    view=info['optics'];eye=np.asarray(view['eye'],dtype=np.float32)
    # Only evaluate the relevant tile. The shadow can cross the whole gate
    # if the user moves the light, so cull using the receiving wall plane.
    x=(u-960.)*(view['width']/1920.);y=(433.5-v)*(view['width']/1920.)
    r=[view['forward'][i]+x*view['right'][i]+y*view['up'][i]for i in range(3)]
    den=sum(q*b for q,b in zip(normal,r));ok=np.abs(den)>1.e-6
    k=np.dot(p['origin']-eye,normal)/np.where(ok,den,1.)
    light=inv@(p['key']-base)
    lo=np.zeros_like(k);hi=np.ones_like(k)
    for i,row in enumerate(inv):
        dist=row@(eye-p['key'])+k*sum(q*b for q,b in zip(row,r))
        delta=1./np.where(np.abs(dist)<1.e-7,1.e-7,dist)
        a=-light[i]*delta;b=(1.-light[i])*delta
        np.maximum(lo,np.minimum(a,b),out=lo)
        np.minimum(hi,np.maximum(a,b),out=hi)
    covered=(ok&(k>0.)&(hi>lo)).astype(np.float32)
    return blur(covered,max(.58,d.get('penumbra',3.4)*u.shape[1]/1920.))

def stocks(y,z,alpha,info,aux,d):
    """Shape a shuttered tungsten key and its off-axis bounce before the
    common lens. Geometry-specific response retains paint and metal detail."""
    if not aux or d.get('amount',1.)<.001:return
    f=info['frame'];h,w=y.shape
    u,v,large=fields(y,info);ref=locate(info)
    master=d.get('amount',1.)
    def mixpass(channel,gain,lamp):
        m=aux.get(channel)
        if m is not None:
            y[:]+=m*(large(gain)-1.)*y*master*d.get(lamp,1.)
    def gauss(x,z,a,b):
        return np.exp(-(((u-x)/a)**2+((v-z)/b)**2))
    # Negative in the shadow of the opposite building. The dark diagonal
    # is the projection of an upper landing. Wet brick catches the last ray.
    x,z0=ref('west',568.,266.)
    du,dv=u-x,v-z0
    late=smooth(195.,235.,f)
    underside=smooth(-31.,57.,dv+.314*du)
    lower=smooth(123.,278.,dv+.257*du)
    top=smooth(-211.,-127.,dv+.319*du)
    side=smooth(-203.,191.,du)
    cheek=smooth(191.,283.,du)
    key=(.159+.607*side)*(.701+top*.299)
    key+=.172*gauss(x+186.,z0-68.,143.,187.)
    key+=late*.191*gauss(x+64.,z0-189.,154.,111.)
    key*=1.-late*.294*gauss(x+19.,z0-68.,223.,159.)
    key*=1.-.168*underside-.591*lower
    key*=1.-.662*cheek
    key+=.232*gauss(x+21.,z0+93.,144.,58.)
    # Cut through the camera's top pan, changing the shape of the spill.
    key*=1.-.279*smooth(0.,27.,-dv-.366*du-126.)*smooth(13.,69.,du)
    key*=.747-.13*smooth(-193.,22.,dv)*smooth(-226.,-103.,du)*(1.-smooth(42.,137.,du))
    key+=.061*gauss(x-135.,z0-193.,271.,84.)*late
    key*=1.-.33*gauss(x-267.,z0+149.,146.,146.)
    key+=.094*gauss(x+134.,z0-122.,143.,188.)
    key+=late*.331*gauss(x-139.,z0-202.,344.,93.)
    key*=1.-.087*gauss(x+127.,z0-46.,163.,241.)*(1.-late)
    key+=.36*gauss(x-232.,z0-227.,219.,128.)*late
    key+=.156*gauss(x-128.,z0-177.,133.,118.)
    key*=1.-.082*gauss(x+56.,z0-62.,229.,133.)*smooth(201.,217.,f)
    key+=.411*gauss(x-24.,z0+285.,181.,133.)*smooth(196.,215.,f)
    key+=.382*gauss(x+150.,z0+317.,102.,101.)*smooth(193.,203.,f)*(1.-.84*late)
    mixpass('Air',key,'sweep')
    # Conical pool rakes up from the transformer to the old sign.
    x,z0=ref('door',1600.,536.)
    ax,az=ref('flood',1585.,73.)
    px,pz=ref('paint',1651.,276.)
    du,dv=u-x,v-z0
    start=smooth(187.,199.,f)
    tail=smooth(218.,241.,f)
    open0=np.interp(f,[187,191,195,199,205,212,225,239],[375,219,132,107,95,82,99,121])
    screen=smooth(open0-86.,open0+55.,v+.294*du)
    edge=smooth(229.-112.*tail,344.-104.*tail,du+.375*(219.-v))
    top=smooth(-248.,-92.,dv)
    hot=.697+.162*gauss(x-161.,z0-161.,173.,215.)+.081*top
    hot*=1.-edge*(.582+.217*tail)*(1.-top)
    hot*=1.-.331*smooth(126.,268.,dv)
    hot*=.042+.958*screen
    hot+=.346*gauss(px+43.,pz,213.+66.*tail,113.)*(.534+.631*tail)*start
    hot*=1.-.047*edge
    hot+=.21*gauss(x-126.,z0-74.,129.,171.)*(1.-start)
    hot+=.419*gauss(x-136.,z0+199.,84.,77.)*smooth(189.,215.,f)
    # Bracket throws an off-centre shadow below the glass.
    foot=gauss(ax-97.,az+106.,43.,88.)+.329*gauss(ax-71.,az+141.,67.,108.)
    hot*=1.-.419*foot
    # Falloff from the left side of the lamp box, where the short supports
    # overlap. Its lower end lifts away from the wall as the carriage passes.
    stop=ref('canopy',1370.,168.)
    ox,oy=stop
    arm=gauss(ox+133.,oy+31.,48.,74.)+.43*gauss(ox+103.,oy+19.,61.,56.)
    hot*=1.-.541*clip(arm)*d.get('hood',1.)*(1.-smooth(215.,232.,f))
    glass=smooth(187.,197.,f)*(1.-.47*smooth(223.,239.,f))
    hot*=1.- .412*glass*np.exp(-((v-az-97.+.374*(u-ax))/37.)**2)*smooth(-241.,-184.,u-ax)
    hot*=1.-.095*smooth(-66.,-23.,v-az)*smooth(238.,32.,v-az)
    hot*=1.-.132*smooth(209.,215.,f)*smooth(130.,218.,u-ax)
    # Hard umbra and softer penumbra on opposite sides of the conduits.
    off=du-.298*dv
    shadow=smooth(-155.,-65.,dv)*smooth(-66.,-4.,off)*(1.-smooth(163.,219.,off))
    bounce=smooth(114.,230.,off)*smooth(-184.,-16.,dv)
    hot*=1.-.821*shadow
    hot+=.514*bounce*(1.-tail*.919)
    hot*=1.-.372*tail*smooth(166.,298.,du)
    hot+=.144*gauss(x-102.,z0-265.,243.,119.)*smooth(189.,194.,f)
    # Keep the rim of the rotated searchlight in shadow even as the
    # surroundings pick up the diffuse fill from the upper strip.
    occlusion=flag(info,d,u,v)
    if occlusion is not None:hot*=1.-occlusion*d.get('shadow',.91)*.912
    hot*=1.-.176*gauss(x+168.,z0-96.,163.,197.)
    hot*=1.-.249*gauss(ax+126.,az-73.,328.,113.)
    hot+=.077*gauss(px-168.,pz+11.,151.,127.)*start
    hot+=.171*gauss(px+9.,pz+11.,139.,96.)*tail
    hot*=1.-.073*gauss(x-72.,z0-46.,148.,198.)*smooth(202.,211.,f)
    hot+=.178*gauss(x+246.,z0+122.,79.,152.)*smooth(196.,201.,f)
    hot+=.174*gauss(px-42.,pz-43.,156.,76.)
    hot*=1.-.107*gauss(x+54.,z0-303.,182.,86.)*smooth(206.,215.,f)
    hot+=.094*gauss(x-76.,z0-163.,115.,168.)*late
    mixpass('Cast',hot,'sweep')
    # Door, cable and the scratch marks are the same object pass. Give
    # the bevel one stop more latitude than the printed warning panel.
    m=aux.get('Grid')
    if m is not None:
        gain=.933-.127*tail+(.039*start-.233)*gauss(x,z0,98.,121.)
        gain*=1.-.664*smooth(85.,121.,du-.107*dv)
        gain*=1.-.171*gauss(x-26.,z0+19.,113.,166.)*(1.-start)+.191*(1.-start)
        scuff=(clip(y+.0001)**.871-y)*.623
        y+=master*d.get('metal',1.)*m*((y+scuff)*large(gain)-y)
    # Return flight and its rolling, narrow highlights.
    tx,tz=ref('front',1142.,437.)
    xx,zz=ref('edge',1028.,561.)
    pulse=smooth(195.,213.,f)*(1.-smooth(218.,234.,f))
    blade=smooth(-126.,-36.,v-tz+.363*(u-tx))
    rail=smooth(-252.,-105.,v-tz+.38*(u-tx))
    cut=smooth(-5.,66.,v-zz+.339*(u-xx))
    head=smooth(982.,1145.,u)*smooth(112.,26.,v)
    lift=.157+.409*late+.126*pulse
    semi=.753+.236*blade
    kr=(lift*(1.-rail)+semi*rail)*(1.-.77*head)
    kr*=1.-.278*gauss(1228.,122.,134.,146.)*(1.-late)
    kr+=cut*(.093-.05*pulse)
    kr+=.347*gauss(1245.,452.,342.,260.)*(1.-start)
    kr*=1.-.206*gauss(xx+165.,zz-53.,145.,62.)*pulse
    kr+=.161*gauss(xx+206.,zz+94.,279.,102.)*smooth(208.,218.,f)
    kr+=smooth(193.,205.,f)*(.182*gauss(xx+147.,zz-151.,236.,127.)+.185*gauss(xx+259.,zz+99.,279.,99.))
    kr*=1.-.349*cut
    kr+=.196*gauss(xx+98.,zz-121.,96.,189.)*pulse
    kr*=1.-.36*gauss(1236.,93.,117.,115.)*(1.-late)
    # The upper apron opens at the end closest to the wall, taking
    # individual 3D treads through an asymmetric sweep of fluorescent light.
    fall=smooth(-213.,13.,u-ox)
    rise=smooth(184.,188.,f)*(1.-smooth(207.,218.,f))
    rim=smooth(-216.,-102.,u-ox)*smooth(102.,13.,v-oy)
    threshold=np.interp(f,[187,191,193,195,197,200,204,209,216,223,232,239],
                        [-15.,1.,19.,23.,54.,119.,141.,139.,109.,52.,22.,8.])
    apron=rise*smooth(-35.,21.,v-oy+threshold-.27*(u-ox))*smooth(13.,-9.,v-oy-.278*(u-ox))
    light=apron*(.027+fall**2*.967)*.498
    light+=gauss(ox-2.,oy-46.,14.,77.)*smooth(189.,193.,f)*(.619-.26*late)
    light+=.226*gauss(ox-72.,oy+173.,103.,172.)
    kr=kr*(1.-rim*.821*(1.-pulse*.457))+light*d.get('grate',1.)
    kr*=1.-.545*gauss(ox-68.,oy-123.,208.,111.)*(1.-smooth(213.,223.,f))
    kr+=.464*gauss(ox-71.,oy-18.,109.,25.)*np.exp(-((float(f)-194.)/3.9)**2)
    kr*=1.-.371*gauss(ox-173.,oy-22.,156.,91.)*(1.-smooth(218.,232.,f))
    kr+=.326*gauss(ox-202.,oy-132.,178.,85.)*smooth(215.,228.,f)
    kr+=.635*gauss(ox-15.,oy-64.,25.,91.)*smooth(206.,218.,f)
    kr*=1.-.236*gauss(xx+126.,zz+155.,178.,146.)
    kr*=1.-.187*gauss(xx+131.,zz-158.,187.,128.)*smooth(210.,218.,f)
    kr+=.16*gauss(xx+138.,zz-15.,164.,55.)
    distance=v-oy-.273*(u-ox)
    cover=smooth(-287.,-64.,u-ox)*smooth(8.,-28.,u-ox)
    kr+=.399*cover*apron*(1.-smooth(208.,220.,f))*d.get('grate',1.)
    kr*=1.-.73*smooth(-54.,-144.,distance)*smooth(68.,-2.,u-ox)*(1.-smooth(205.,218.,f))
    mixpass('Ray',kr,'metal')
    bar=np.interp(f,[187,189,193,197,203,211,218,224,231,239],[.062,.137,.664,.733,.764,.822,.844,.871,.927,.932])
    m=aux.get('Press')
    if m is not None:y+=master*m*(d.get('filament',1.)*clip(y*1.027)**1.41*bar-y)
    m=aux.get('Fleck')
    if m is not None:
        traced=np.interp(f,[187,202,203,204,205,207,209,211,214,219,225,239],
                        [.032,.059,.088,.323,.501,.684,.864,1.035,1.071,1.058,1.081,1.087])
        # The warm-up begins at the tips and the cuff. Ionisation then
        # runs across the bent glass, following the actual lit curves.
        ix,iy=ref('arc',486.,527.)
        starter=smooth(203.,204.,f)*(1.-smooth(204.,209.,f))
        prime=3.22*gauss(ix+27.,iy-14.,3.9,4.9)+2.96*gauss(ix+1.,iy+20.,3.1,5.6)
        prime+=2.57*gauss(ix+16.,iy+41.,3.88,4.67)+1.49*gauss(ix-18.,iy+49.,4.,4.)
        prime+=2.11*gauss(ix-13.,iy+9.,3.,6.1)
        ignition=traced+large(prime)*starter
        y+=master*m*(d.get('arc',1.)*ignition-1.)*y
    y*=1.-large(gauss(ox-136.,oy-163.,194.,144.))*.416*(1.-smooth(210.,219.,f))
    # Black wings at the edges of the short exposure.
    y*=large(1.-.468*smooth(451.,684.,v)*smooth(934.,646.,u)*smooth(204.,225.,f)*.787)
    np.clip(y,0.,1.,out=y)

def level(f):
    rate=np.interp(f,[187,194,198,201,205,209,213,216,220,224,239],
                       [.91,.73,.799,.765,.68,.634,.64,.584,.467,.366,.709])
    return rate

def optics(y,z,alpha,info,aux,d):
    """Diffuse the physical practicals and let the double rail, bulb and
    handplate write their own light. The marks are printed after this lens."""
    f=info['frame'];h,w=y.shape;s=w/1920.
    master=d.get('amount',1.)
    if master<.001:return
    ref=locate(info);u,v,large=fields(y,info)
    tw=u.shape[1];th=v.shape[0];k=tw/1920.
    front=ref('front',1145.,436.)
    beam=ref('edge',1022.,539.)
    west=ref('west',563.,267.)
    head=ref('arc',486.,527.)
    fil=ref('flood',1595.,62.)
    def gauss(x,z,a,b):return np.exp(-(((u-x)/a)**2+((v-z)/b)**2))
    def small(q):return cv2.resize(q,(tw,th),interpolation=cv2.INTER_AREA)
    def soft(q,sig):return blur(q,sig*k)
    t=smooth(187.,195.,f)
    room=np.interp(f,[187,193,200,205,211,214,221,226,230,239],[.0,.01,.126,.31,1.,1.0,.87,.411,.042,.003])
    metal=aux.get('Ray');val=small(y)
    # Simulated shutter scatter from the two slanted banks of rails.
    glow=np.zeros_like(val)
    if metal is not None:
        xx,zz=beam
        rail=small(metal*y)
        rail*=gauss(front[0]+71.,front[1]-27.,272.,255.)
        strays=soft(rail,5.14)
        sh=soft(rail,17.3)
        glow+=room*(.366*strays+.324*sh+.228*soft(rail,42.6))
        bloom=gauss(xx+177.,zz-61.,166.,129.)
        band=(.211*room+.212*gauss(xx+16.,zz,194.,84.))*bloom
        glow+=sh*band
        # The beam catches three narrow edges at different phases.
        core=np.maximum(rail-.298,0.)*1.5
        echo=cv2.blur(core,(1,max(1,round(19*k))))
        glow+=.257*soft(echo,3.3)
    if 'Fleck' in aux:
        neon=small(aux['Fleck']*y)
        glow+=d.get('arc',1.)*(.046*soft(neon,2.12)+.141*soft(neon,5.4)+.314*soft(neon,14.1)+.531*soft(neon,36.7))
    if 'Press' in aux:
        arc=small(aux['Press']*y)
        glow+=t*d.get('filament',1.)*((.243+.237*room)*soft(arc,6.4)+(.299+.241*room)*soft(arc,14.7)+.074*soft(arc,48.1))
    # The curve in the glass turns its transmitted light into a low
    # broad aureole. The dark interruptions are real occluding rods.
    if 'Fleck' in aux:
        palm=gauss(head[0]-4.,head[1]+57.,31.,13.)
        glow+=soft(neon,8.1)*.567*palm
        glow+=.331*soft(neon,18.7)*palm
        corona=soft(neon,1.419)
        radiant=smooth(203.,208.,f)
        glow+=d.get('arc',1.)*radiant*(.043*corona+.117*soft(neon,7.61))
        glow+=d.get('arc',1.)*radiant*.073*soft(neon,15.)*gauss(head[0]+5.,head[1]+8.,81.,104.)
    glow*=d.get('bloom',1.)
    if 'Cast' in aux:
        # Top bracket cuts across the tube. A secondary key moves with
        # the swinging arm and throws an elongated, soft-edged shadow.
        ox,oy=ref('canopy',1362.,184.)
        ax,ay=fil
        dw=(u-ax+111.)-.311*(v-ay-163.)
        dh=(v-ay-149.)+.28*(u-ax+98.)
        band=np.exp(-((dw/47.)**4+(dh/64.)**4))
        phase=smooth(188.,195.,f)*(1.-smooth(215.,227.,f))
        blade=soft(band.astype(np.float32),8.33)*phase
        upper=smooth(121.,84.,v-oy+.376*(u-ox))*smooth(-89.,-4.,v-oy+.376*(u-ox))
        strength=smooth(-11.,46.,u-ox)*smooth(288.,121.,u-ox)
        blade=np.maximum(blade,.386*upper*strength*smooth(213.,222.,f))
        y*=1.-aux['Cast']*large(blade)*d.get('hood',1.)*.96
        glow*=1.-.521*blade
        glow+=.075*gauss(ox-374,oy+468,286.,204.)*soft(val,27.)
    if 'Press' in aux:
        rack=smooth(198.,206.,f)
        lightwash=rack*(.78+.41*smooth(214.,222.,f))*(1.-.969*smooth(227.,237.,f))
        glow*=1.-.312*gauss(*fil,181.,123.)
        # The moving diffuser blooms across the adjacent cell but does not
        # wash out the perforated shade at the right end of the housing.
        skirt=gauss(fil[0]+7.,fil[1]+14.,202.,88.)
        filament=soft(arc,24.9)
        glow+=d.get('filament',1.)*d.get('bloom',1.)*lightwash*skirt*(.49*filament+.14*soft(arc,9.6))
    # Halation in the air on the wet street and bloom around the wall fixture.
    bloom=soft(val,11.8)
    x,z0=west
    glow+=.017*gauss(x-169,z0-136,471,275)
    glow+=.054*bloom
    glow+=.071*soft(val,31.1)*gauss(x+10.,z0+101.,297.,401.)
    glow+=.064*soft(val,14.3)*gauss(x-6.,z0+257.,216.,176.)
    xx,zz=ref('paint',1651.,276.)
    smoke=gauss(xx-67.,zz+27.,184.,101.)*room
    glow+=.31*soft(val,26.9)*smoke
    flare=gauss(xx-206.,zz+146.,47.,99.)*smooth(189.,197.,f)
    glow+=.337*soft(val,26.)*flare
    glow+=.131*soft(val,27.4)*gauss(xx-99.,zz-13.,144.,117.)
    y+=master*(1.-y*.9)*large(glow)
    # Retain the black grooves around the tubes as the lamp crosses
    # the shoulder of the film response.
    if 'Press' in aux:
        shoulder=large(gauss(*fil,176.,114.))
        y-=master*d.get('filament',1.)*shoulder*np.maximum(.0,y-.754)*.438
    diffusion=d.get('film',1.)*master
    if diffusion>0.:
        mask=gauss(front[0]+58.,front[1]+1.,289.,231.)*room
        soften=large(mask*.534+.689*smoke+.077*gauss(*head,178.,109.)+.082*gauss(*west,347.,194.))
        y+=diffusion*soften*(blur(y,6.33*s)-y)
        y+=diffusion*(.376+.437*soften)*(blur(y,1.37*s)-y)
        if 'Press' in aux:
            y+=diffusion*lightwash*large(skirt)*.531*(blur(y,4.23*s)-y)
    if 'Grid' in aux:
        # Local contact contrast on the hand-painted lettering and pitted casting.
        rough=y-blur(y,2.84*s)
        y+=master*rough*(1.-large(smoke)*.7)*(aux['Grid']*.357+aux['Cast']*.479+aux['Air']*.381+aux['Ray']*.276)
    # The fast highlight glances off the edge of the top tread. Only
    # its first streak crosses the full width of the landing.
    before=y.copy()
    expose(y,info,'flash',master*d.get('grate',1.)*.795,d.get('echo',1.),.694,1.55,.932)
    ox,oy=ref('canopy',1362.,184.)
    foot=v-oy-.252*(u-ox)
    sweep=smooth(194.,200.,f)*(1.-smooth(211.,219.,f))
    taper=1.-.842*(1.-smooth(-132.,-47.,foot))*sweep
    taper*=1.-.65*(1.-smooth(-174.,-23.,u-ox))*smooth(194.,199.,f)
    dim=.95-.75*smooth(216.,232.,f)
    mask=1.-(1.-dim*taper)*(1.-smooth(ox+15.,ox+89.,u))*(1.-smooth(75.,201.,foot))
    y[:]=before+(y-before)*large(mask)
    # Streaks from the lamp overlap the last few letters on the cement.
    # Add contrast on the fouled surfaces only, controlled by the same stop.
    if 'Grid' in aux and d.get('weather',1.)>0.:
        a=blur(y,max(.71,s*10.36))
        r=large(gauss(west[0]+96.,west[1]-106.,412.,274.))
        effect=aux['Cast']*.217+aux['Air']*(.316+.241*r)+aux['Grid']*.23
        y+=master*d.get('weather',1.)*effect*(y-a)
    glowfar=.057*smooth(191.,218.,f)*gauss(west[0]-197.,west[1]-227.,204.,109.)
    y+=master*large(glowfar)*.74
    shade=gauss(west[0]-242.,west[1]+104.,186.,259.)
    shade+=.34*gauss(west[0]-312.,west[1]-18.,224.,332.)
    aperture=np.clip(1.-.421*shade,.387,1.)
    y*=large(aperture)
    if 'Fleck' in aux:
        # Lens toe around the deeply recessed glass. Keep the lit
        # centre and let the attached lugs and the wall fall into shade.
        gate=gauss(head[0]-2.,head[1]+1.,119.,120.)
        gate+=.217*gauss(head[0]+86.,head[1]+33.,87.,151.)
        halo=large(gate)*master
        y-=.327*halo*y*clip(1.-y*2.28)
        y+=.823*master*d.get('arc',1.)*aux['Fleck']*np.maximum(0.,y-.391)*(1.-y)
    # Preserve fine lines and let the second exposure fall into the black.
    rate=level(f)
    # The short print rides the emulsion and breaks up at low exposure.
    # Isolate it from the coloured readout, which bypasses the wet glass.
    amp=d.get('wires',1.)*master*rate
    if 187<=f<=223 and amp>0.:
        before=y.copy()
        expose(y,info,'diagram',amp,d.get('echo',1.),.607,.58,.952)
        g=np.random.default_rng(53000+f)
        flake=resize(g.standard_normal((417,928),dtype=np.float32),w,h)
        salt=resize(g.standard_normal((117,313),dtype=np.float32),w,h)
        scatter=(.151*flake+.13*salt-.068)*d.get('weather',1.)
        y+=np.clip(scatter,-.813,.357)*(y-before)
    else:expose(y,info,'diagram',amp,d.get('echo',1.),.609,.57,.952)
    np.clip(y,0.,.961,out=y)
