"""46 • multiple shutter leaves for the return light and the reflective guide pass."""
import math,cv2
import numpy as np
import phosphor
from lockup import blur,res,sm,pulse,mottling,ambience

def illumination(l,a,info,ctrl):
    f=info['frame'];q=info['fx']
    k=next(d for d in q if d['fx_type']=='aperture')
    y,x=np.mgrid[:236,:524].astype(np.float32)
    x=(x+.5)*(1920./524.)-1920.*(k['u']-.5)
    y=(y+.5)*(867./236.)-867.*(k['v']-.5)
    def spot(u,v,rx,ry,skew=0.):
        dx=x-u;dy=y-v
        return np.exp(-(((dx-skew*dy)/float(rx))**2+((dy+skew*dx)/float(ry))**2))
    def ramp(xs):return float(np.interp(f,*zip(*xs)))
    def lerp(t,start,end):return start+(end-start)*t
    hot=sm(1577,1585,f);last=sm(1588,1593,f)
    # Scatter: three moving catches on the return side, seen between the
    # flanges. The mattes come directly from the transparent Cycles render.
    centers={(e['bank'],e['rank']):(e['u']*1920.,e['v']*867.,e['unit']*1920.,e['amount'])
        for e in q if e['fx_type']=='spill_way'}
    wash=np.zeros_like(x)
    ricochet=np.zeros_like(x);wash_metal=np.zeros_like(x)
    for (side,row),(u,v,s,gain) in centers.items():
        if row>8 or v<-180 or v>1140:continue
        if side=='E':
            dx=(.218+.591*(1.-sm(1576,1580,f)))*s
            if row==0:value=sm(1578,1581,f)*(.092-.036*hot)
            elif row==1:value=.122*sm(1576,1579,f)+.061*pulse(f,1583.5,1.75)
            else:value=(.16+.022*row)*(.73+.27*sm(1576,1579,f))
            if row>=2:value*=1.-.78*sm(1586,1592,f)
            wash+=gain*value*(1.182 if row<3 else .86)*spot(u-dx,v-(.33*s if row>1 else .0),(.57 if row<2 else .667)*s,.145*s+.008*s*row,.132-row*.07)
            wash_metal+=gain*.061*spot(u+s*1.27,v-.022*s,1.49*s,.182*s,-.014)
            wash_metal+=gain*.039*spot(u+s*.894,v+.143*s,1.14*s,.025*s,.004)
            if row==1:
                # A moving, hard edge against a veil just behind the flange.
                wash+=gain*.115*pulse(f,1583.24,1.69)*spot(u-.10*s,v-.013*s,.411*s,.091*s,.162)
            if row>1:
                wash_metal+=gain*.061*sm(1586,1589,f)*spot(u+.86*s,v-.113*s,.704*s,.166*s,.066)
                ricochet+=gain*.146*spot(u+1.031*s,v+.226*s,1.239*s,.162*s,.016)
        else:
            if row>=2:
                wash+=gain*.103*(1.-sm(1577,1583,f))*spot(u+.22*s,v-.437*s,.44*s,.154*s,.15)
            if row<4:
                wash_metal+=gain*.0590*spot(u-1.16*s,v-.149*s,1.31*s,.149*s,.047)
                wash_metal+=gain*.032*spot(u-1.327*s,v-.237*s,1.22*s,.028*s,.03)
    clear=1.-np.clip(a,0.,1.)
    leak=ramp([(1576,.0),(1579,.025),(1580,.114),(1582,.193),(1585,.379),(1587,.538),(1589,.491),(1591,.318),(1593,.119)])
    wash*=.627
    # Incidence on the far edge opens on the down stroke. There is a
    # faint diffuse exposure through the relief, in front of the web.
    passage=np.zeros_like(x);sideband=np.zeros_like(x)
    for (bank,row),(u,v,s,gain) in centers.items():
        if row>8 or v<-167 or v>1021:continue
        g=1. if bank=='E' else -1.
        h=.091 if bank=='E' else -.031
        # The stepped edge of the turned shaft only reflects near the stop.
        delay=row*.273+(.0 if bank=='W' else .281)
        strength=(1.-.036*row)*(.87 if row>2 else 1.21)
        core=.071*pulse(f-delay,1578.58,3.811)+.046*pulse(f-delay,1583.86,2.681)
        core+=.049*pulse(f-delay,1589.4,3.183)
        sideband+=gain*strength*core*spot(u+g*1.194*s,v-h*s,1.246*s,.071*s,g*.044)
        sideband+=gain*.61*core*spot(u+g*.84*s,v+.038*s,.863*s,.022*s,g*.036)
        if row<2:
            roll_gain=pulse(f,1590.5,3.03)*(.102 if row==0 else .087)
            passage+=gain*roll_gain*spot(u-.072*g*s,v-.146*s,.291*s,.359*s)
            passage+=gain*.381*roll_gain*spot(u+.711*g*s,v-.022*s,.976*s,.096*s,.028*g)
        elif row<8:
            roll_gain=pulse(f,1588.35+delay,2.593)*(.136 if bank=='E' else .132)
            passage+=gain*roll_gain*spot(u-g*.012*s,v+.217*s,.193*s,.512*s,-g*.141)
            passage+=gain*.417*roll_gain*spot(u-g*.153*s,v+.033*s,.246*s,.424*s)
    passage+=.104*pulse(f,1588.84,3.366)*spot(968.,744.,89.,294.,-.089)
    passage+=.04*pulse(f,1585.23,5.489)*spot(1012.,852.,94.,186.)
    passage+=.109*pulse(f,1582.46,1.636)*spot(1098.,414.,109.,31.,.18)
    passage*=.327*pulse(f,1587.31,2.213)+.008+.193*spot(941.,196.,181.,171.)*pulse(f,1591.,3.08)
    sideband*=.205+.225*pulse(f,1591.,1.962)
    wash+=leak*.689*spot(1048.,881.,112.+82.*pulse(f,1583,3.29),229.,-.103)
    wash+=.018*hot*spot(956.,508.,179.,502.)
    wash+=.059*sm(1585,1587.5,f)*spot(916.,231.,164.,116.,-.117)
    wash+=.014*hot*spot(1083.,437.,386.,221.,-.24)
    wash+=.708*ricochet*pulse(f,1589.87,2.46)
    wash+=.131*pulse(f,1588.8,1.948)*spot(952.,756.,79.,252.,.15)
    wash+=.138*pulse(f,1589.71,2.96)*spot(936.,358.,104.,76.,.212)
    wash*=.896+.184*sm(1584.,1586.,f)
    wash*=k['edge']*ctrl['return_light']*(.881+.306*sm(1584,1588,f))
    # Travelling specular window on a rolled flange, center is a live object.
    stray=np.zeros_like(x)
    dot=next((e for e in q if e['fx_type']=='nickel'),None)
    if dot:
        cx=dot['u']*1920.;cy=dot['v']*867.
        pos=sm(1580,1588,f)
        flare=sm(1588,1593,f)
        stray+=spot(cx-39.,cy-38.,41.,237.,-1.)*(.096+.15*pos)*sm(1581,1585,f)
        stray+=spot(cx-2.,cy,20.,124.,-.97)*(.111+.323*flare)*pos
        last_in=sm(1587.,1590.,f)
        stray+=spot(cx-143.-64.*last_in,cy+153.-16.*last_in,63.-21.*last_in,138.-13.*last_in,-.97)*(.247+.47*flare)*pos
        stray+=spot(cx-88.,cy+218.,36.,152.,-.94)*pos*.195
        stray+=spot(cx-115.,cy-115.,118.,204.,-1.)*.162*flare
        stray+=spot(0.,9.,233.,192.,.38)*.061*flare
        stray*=dot['amount']*dot['light']
    # Off-axis return optics only resolve briefly on the pull out.
    ex=ramp([(1576,2095),(1578,1851),(1581,1662),(1585,1561),(1591,1452),(1593,1401)])
    ey=ramp([(1576,607),(1578,691),(1581,746),(1584,708),(1588,667),(1593,521)])
    u0=ramp([(1576,2111.),(1578,1833.),(1580,1758.),(1582,1721.),(1585,1670.),(1588,1636.),(1593,1678.)])
    stray+=.389*spot(u0-11.,ey-21.,44.,60.,-.717)*pulse(f,1585.72,2.073)
    stray+=.16*spot(u0+33.,ey-51.,26.,57.,-.69)*pulse(f,1586.,3.13)
    stray+=.101*spot(u0-14.,ey+31.,33.,46.,-.53)*pulse(f,1586.6,2.42)
    stray+=.136*spot(u0+2.,ey-92.,122.,36.,.136)*pulse(f,1578.51,.864)
    for j in range(4):
        stray+=.303*spot(ex-86.+j*17.,153.+j*241.-61.*pulse(f,1581,1.76),18.,41.,-.812)*pulse(f,1582.3+.141*j,1.733)
        stray+=.153*spot(ex-76.+j*16.,73.+j*249.-46.*pulse(f,1581,1.62),13.,71.,.819)*pulse(f,1582.37+.142*j,1.719)
        stray+=.051*spot(ex-69.+j*16.,104.+j*246.-47.*pulse(f,1581,1.62),45.,94.,-.112)*pulse(f,1582.37+.142*j,1.719)
    stray+=.251*spot(ex-25.,49.,15.,69.,.456)*pulse(f,1587.,3.232)
    stray+=.167*spot(ex-19.,150.,22.,76.,-.4)*pulse(f,1585.,2.003)
    # Keep the reflected rims and the letter shutter separate from the ambient stop.
    noise=mottling()[:,(f-1576):524+(f-1576)]
    noise=1.+noise*.072*k.get('mist',1.)
    housing=spot(921.,491.,590.,425.)
    center=spot(962.,376.,231.,456.)
    left=spot(280.,448.,462.,529.)
    right=spot(1561.,445.,416.,511.)
    energy=(.005+.033*housing-.014*center+.021*left+.017*right)*(.88+.135*hot)
    energy+=.237*spot(468.,191.,116.,305.,.178)*sm(1586,1588,f)
    energy+=.064*spot(1443.,215.,102.,370.,-.14)
    energy+=.024*spot(1826.,694.,128.,243.)*pulse(f,1584,2.47)
    energy+=.036*spot(1128.,660.,184.,372.,-.167)*sm(1584,1589,f)
    energy+=.032*spot(1159.,370.,181.,312.)*sm(1581,1588,f)
    energy+=.033*spot(443.,261.,342.,305.)*pulse(f,1579,2.71)
    energy*=1.-.242*spot(536.,502.,236.,451.)-.217*spot(1126.,538.,264.,411.)
    energy*=k['shaft']*2.**info.get('exposure',0.)
    energy*=np.maximum(.075,1.-(.79*left+.722*right)*k['mask'])
    sh=l.shape
    # Luminance shoulder protects the grain in the chrome, while letting
    # the small inspection lamps exceed the specular stop.
    p=np.maximum(l,0.)
    radiance=(p/(1.+1.65*p))*res(energy,sh)
    metal=.901*(radiance/(.312+radiance))**(.639*info.get('contrast',1.))
    keylight=spot(471.,181.,121.,361.,.1)
    metal+=np.clip((p-.62)/1.36,0.,1.)*res(keylight,sh)*(.18+1.13*sm(1586,1588,f))
    metal*=ctrl['specular']
    veil=res((wash*noise).astype(np.float32),sh)*(.014+.986*clear)
    metal+=res(wash_metal,sh)*np.clip(a,0.,1.)*(.36+.204*sm(1585,1588,f))
    metal+=res((.009*hot*spot(956.,614.,358.,212.))*noise,sh)
    # Constant black density inside the frame. No grain is printed in the matte.
    floor=ramp([(1576,6.72),(1577,7.96),(1579,8.06),(1582,8.73),(1586,9.48),(1590,10.57),(1593,11.37)])/268.
    veil+=res(noise*stray,sh)*k['rim']*ctrl['cove']
    passage+=.059*pulse(f,1589.88,2.936)*spot(971.,375.,67.,62.,.115)
    passage+=.048*pulse(f,1593.13,2.91)*spot(942.,276.,77.,194.,-.026)
    passage+=.031*pulse(f,1591.27,2.621)*spot(1033.,315.,121.,83.,.252)
    a0=metal+veil*k['amount']
    a0+=res(((passage+sideband)*(1.+1.272*(noise-1.))).astype(np.float32),sh)*ctrl.get('spill',1.)*k['amount']*ctrl['return_light']
    a0*=res((.998-.184*left-.079*right)*(.926+.074*noise),sh)
    h,w=sh
    lit=(.922*a0/(1.+.183*a0)+floor+float(info.get('lift',.0))).astype(np.float32)
    lit=np.clip(lit,0.,.965)
    d=ctrl['diffusion']*w/1920.
    if d>.02:lit=lit*.74+.26*blur(lit,1.91*d)
    hot_lamp=np.maximum(lit-.24,0.)
    lit+=(1.-lit)*(.131*blur(hot_lamp,6.6*d)+.217*blur(hot_lamp,23.8*d))*ctrl['bloom']
    # Scatter through the eroded outer glass of the near reflector.
    leftglass=spot(123.,282.,142.,611.,-.94)
    shaded=res(.71*leftglass+.214*right+.12*left,sh)
    lit+=(blur(lit,max(.3,d*3.15))-lit)*shaded
    # A grazing key crosses the nickel cowl in the last arc. The
    # specular line and its two defocused reflections travel together.
    if dot and f>=1587:
        spin=sm(1587.,1592.,f)
        turn=sm(1590.,1593.,f)
        stop=sm(1591.,1594.,f)
        steer=dot['amount']*dot['light']*ctrl['cove']*k['rim']
        # Return is pinched between the absorbing folds of the flange.
        cut=spot(cx-74.,cy+75.,114.,259.,-.983)
        gate=spot(cx-44.,cy-82.,188.,285.,-.869)
        original=lit-floor
        clear=np.clip(1.-.614*spin*cut-.341*turn*gate,0.,1.)
        lit=floor+original*res(1.+steer*(clear-1.),sh)
        # Two narrow ribs catch the lamp before the next title exposure.
        c=spot(cx+13.,cy-18.,7.6,134.,-1.06)
        c+=.44*spot(cx-3.,cy-22.,3.57,221.,-1.068)
        c+=.261*spot(cx+3.,cy-11.,3.01,174.,-1.036)
        c*=ramp([(1587,0.),(1589,.052),(1591,.364),(1592,.357),(1593,.332)])
        # Disc at the edge of the lens follows the reflected direction.
        arrival=ramp([(1587,0.),(1588,.076),(1589,.284),(1590,.488),(1591,.577),(1592,.646),(1593,.731)])
        c+=arrival*spot(cx-209.,cy+127.,37.,138.,-.846)
        c+=arrival*.221*spot(cx-212.,cy+142.,28.,206.,-.36)
        c+=.253*spin*spot(cx-212.,cy+41.,33.,78.,-.359)
        c+=.174*spin*spot(cx-7.,cy+120.,11.6,47.,-1.06)
        c+=.111*spot(cx-57.,cy+139.,11.2,71.,-.98)*pulse(f,1589.82,1.33)
        c+=.143*turn*spot(cx-205.,cy+199.,24.,93.,-.6)
        crown=ramp([(1587,0.),(1589,.051),(1591,.157),(1592,.291),(1593,.491)])
        c+=crown*spot(cx+22.,cy-213.,58.,27.,-.031)
        c+=.716*crown*spot(cx-61.,cy-141.,48.,33.,-.379)
        c+=.231*crown*spot(cx-133.,cy-77.,37.,27.,-.51)
        c+=.243*stop*spot(cx-159.,cy-247.,189.,93.,.33)
        c+=.193*sm(1592.,1593.35,f)*spot(cx-168.,cy-211.,127.,47.,.04)
        lit+=(1.-lit)*res(c*steer*(1.+(noise-1.)*1.82),sh)
    # Each left-hand canopy masks the broad return, leaving the
    # fine rim in front. Catchlights still move with the polished leaves.
    cover=np.zeros_like(x)
    for (side,row),(u,v,unit,gain) in centers.items():
        if side!='W' or row>7:continue
        cover+=.811*gain*spot(u-2.558*unit,v+.02*unit,1.18*unit,.613*unit,.076)
    fall=sm(1585,1589,f)*ctrl.get('slats',1.)
    cut=fall*np.minimum(1.,cover+.47*spot(430.,341.,234.,523.))
    cut*=1.-.376*sm(1592,1595,f)
    stop=spot(753.,224.,227.,278.)
    braid=sm(1586,1591,f)*spot(1123.,623.,176.,283.,-.12)
    slip=spot(474.,201.,128.,375.,-.211)*sm(1584,1588,f)
    roll=1.-.841*cut-.236*slip+.237*braid+.291*stop*fall
    cover_plate=(.381*spot(309.,213.,407.,277.)+.47*spot(339.,513.,483.,206.))*(1.-sm(1582.,1588.,f))
    roll*=1.-cover_plate
    roll*=1.-sm(1586.,1589.,f)*(.42*spot(1234.,674.,237.,384.,.103)+.31*spot(1112.,416.,283.,283.))
    lit=floor+(lit-floor)*res(np.maximum(.05,roll),sh)
    floor_meter=next((e for e in q if e['fx_type']=='time_gate'),{})
    if f<1597:
        lit=phosphor.expose(lit,info,'lathe',ctrl['amount']*.821*floor_meter.get('fresnel',1.),ctrl['afterglow'],.226*ctrl['bloom'],.744,.809)
        lit=phosphor.expose(lit,info,'stays',ctrl['amount']*.848*floor_meter.get('recoil',1.),ctrl['afterglow'],.191*ctrl['bloom'],.451,.926)
    lit=phosphor.expose(lit,info,'return',ctrl['amount']*ctrl['return_light']*.736,ctrl['afterglow'],.266*ctrl['bloom'],1.016,.692)
    lit=phosphor.expose(lit,info,'rim',ctrl['amount'],ctrl['afterglow'],1.007*ctrl['bloom'],1.372)
    lit=phosphor.expose(lit,info,'scoop',ctrl['amount']*ctrl.get('scoops',1.),ctrl['afterglow'],.5*ctrl['bloom'],.645,.882)
    lit=phosphor.expose(lit,info,'silver',ctrl['amount']*.941,ctrl['afterglow'],.66*ctrl['bloom'],.639)
    gap=phosphor.bake(sh,info,'dampen',ctrl['amount']*ctrl.get('clevis',1.),ctrl['afterglow'])
    if gap is not None:lit-=np.maximum(lit-floor,0.)*blur(gap,.919*w/1920.)*.819
    lit=phosphor.expose(lit,info,'jaw',ctrl['amount']*ctrl.get('clevis',1.),ctrl['afterglow'],.394*ctrl['bloom'],.672,.882)
    # Hold out the soft side reflection from the return of the shafts.
    film=sm(1582.,1589.,f)
    fades=.443*spot(772.,644.,231.,427.)*film+.453*spot(1258.,241.,247.,357.)*sm(1585.,1588.,f)
    fades+=.292*spot(1419.,486.,313.,647.)*(1.-sm(1582.,1585.,f))
    fades+=.203*spot(713.,101.,359.,135.)*sm(1580.,1584.,f)
    fades+=.312*spot(1269.,567.,208.,217.)*sm(1585.,1589.,f)
    fades+=.277*spot(1428.,287.,122.,566.)*pulse(f,1584.,2.257)
    lit-=res(fades,sh)*np.maximum(lit-floor,0.)*np.clip(1.02-1.286*lit,.0,1.)
    lit+=res(.008*pulse(f,1591.37,3.976)*spot(916.,423.,806.,663.),sh)
    if f<1597:
        gain=ctrl.get('spindles',1.)*ctrl['amount']
        lit=phosphor.expose(lit,info,'cylindrical',gain,ctrl['afterglow'],.157*ctrl['bloom'],4.618,.827)
        lit=phosphor.expose(lit,info,'burnish',gain,ctrl['afterglow'],.283*ctrl['bloom'],1.51,.861)
    # A slight loss of focus on the extreme right as the rake turns.
    wrap=.717*spot(1649.,321.,283.,681.)*(1.-sm(1583.,1585.,f))
    if f<1585:
        lit+=res(wrap,sh)*(blur(lit,4.1*d)-lit)
    # Oblique vignetting on the front grille. The travelling highlights
    # are seen through a lower stop as the lens clears the housing.
    r0=sm(1585.,1590.,f)
    fade=(.235*spot(742.,603.,231.,316.,-.214)+.29*spot(1242.,404.,287.,533.,-.19))
    fade+=.186*spot(627.,159.,315.,187.,.25)
    shade=res(r0*fade,sh)
    lit-=shade*np.maximum(0.,lit-floor)*np.clip(1.181-lit*1.539,.0,1.)
    # A diffuse veiling reflection on the baffle. The rolled glass holds a
    # soft image while the short axial pins remain in the first focal plane.
    if f<1587:
        relief=spot(951.,402.,234.,541.)*.006*sm(1576.,1579.,f)
        relief+=.027*pulse(f,1578.7,3.217)*spot(1266.,637.,216.,277.,-.021)
        relief+=.031*pulse(f,1577.4,2.14)*spot(585.,658.,168.,292.,-.012)
        relief+=.063*pulse(f,1582.6,1.586)*spot(1073.,408.,93.,23.,.216)
        relief+=.021*pulse(f,1584.1,2.31)*spot(1311.,295.,195.,99.,.085)
        lit+=res(relief,sh)*ctrl.get('spill',1.)*k['amount']*ctrl['return_light']
        shutter=(1.-sm(1582.,1585.,f))*(.563*spot(1491.,665.,645.,621.)+.371*spot(526.,363.,257.,514.))
        shutter+=.348*pulse(f,1581.,2.871)*spot(981.,807.,235.,283.,.044)
        lit-=res(shutter,sh)*np.maximum(.0,lit-floor)*np.clip(1.-lit*2.4,.0,1.)
    if f>1586:
        flicker=sm(1587.,1593.,f)*(1.-sm(1593.,1596.,f))
        little=.079*spot(944.,392.,58.,13.,-.119)+.041*spot(1406.,289.,49.,195.,-.534)
        little+=.088*spot(127.,216.,47.,87.,-.817)+.074*spot(197.,242.,22.,99.,-.854)
        little+=.138*spot(216.,428.,38.,85.,-.81)*pulse(f,1591.,2.37)
        little+=.132*spot(234.,606.,52.,154.,-.867)*sm(1591.,1594.,f)
        little+=.123*spot(23.,533.,47.,33.)*sm(1592.,1594.,f)
        lit+=res(flicker*little,sh)*ctrl['cove']*k['rim']*(1.-lit)
    # The stainless steel is exposed on a coarser emulsion than the title.
    r=np.random.default_rng(72318+f)
    grain=r.standard_normal((871,1913),dtype='f')
    zone=np.clip((lit-.042)*6.03,0.,1.)*np.clip((.982-lit)*3.63,0.,1.)
    grain=res(grain,sh)
    lit+=grain*zone*.043*float(ctrl.get('grit',1.))*sm(1578.,1587.,f)
    # Defocus the inscription reflections and keep the stamped type crisp.
    if d>.04:
        cover=res(.146+.211*right+.221*left+.111*spot(856.,161.,550.,201.),sh)
        lit+=cover*(blur(lit,1.807*d)-lit)
    return np.clip(lit,0.,.99,out=lit)
