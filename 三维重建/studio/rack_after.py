"""The four-lamp optical return on shots 46, 47, 48.
Sources: scene-linear Cycles, its coverage, and projected animated curves.
No previous image is needed to develop a frame. Curves are evaluated at
each past shutter time with the camera and the geometry at that instant.
"""
import numpy as np,cv2
from lockup import sm,pulse,res,blur,mottling
from phosphor import expose

def falls(f):
    # Independent withdrawal of the lights behind the star and the lamps
    # facing camera. The name is still held while the rear lamp runs out.
    def key(xs):return float(np.interp(f,*zip(*xs)))
    return (key([(1647,1.),(1656,.938),(1661,.773),(1665,.56),(1669,.304),
              (1671,.173),(1673,.088),(1675,.028),(1676,0.)]),
            key([(1655,1.),(1661,.997),(1666,.974),(1669,.891),(1670,.832),(1671,.769),(1672,.692),
              (1673,.566),(1674,.405),(1675,.264),(1676,0.)]))

def negative(l,a,info,gate,c):
    import rack_print,rack_bounce
    f=info['frame'];q=info['fx'];sh=l.shape;h,w=sh;scale=w/1920.
    if f<1590:return rack_print.illumination(l,a,info,gate)
    k=next(d for d in q if d['fx_type']=='aperture')
    y,x=np.mgrid[:320,:710].astype(np.float32)
    x=(x+.5)*(1920./710.)-1920.*(k['u']+c['u']-1.)
    y=(y+.5)*(867./320.)-867.*(k['v']+c['v']-1.)
    # Lamp centring and shaping are deliberately separate from model motion.
    def key(xs):return float(np.interp(f,*zip(*xs)))
    def spot(u,v,rx,ry,r=0.):
        dx=x-u;dy=y-v
        return np.exp(-(((dx-r*dy)/float(rx))**2+((dy+r*dx)/float(ry))**2))
    def S(z):
        a=np.clip(z,0.,1.);return a*a*(3.-2.*a)
    def pr(z):return res(z.astype(np.float32),sh)
    slide=int(f-1576)%92
    dust=1.+.038*res(mottling()[:,slide:524+slide],x.shape)*k.get('mist',1.)
    recede=sm(1596,1617,f)
    floor=key([(1590,10.),(1594,11.23),(1600,11.82),(1608,10.86),(1616,9.7),(1625,8.3),(1641,7.83),(1664,12.13),(1669,10.5),(1673,6.72),(1676,6.04)])/255.
    frame,front=falls(f)
    # Back lighting. The reverse side is revealed only where the alpha of
    # the moving structure allows the beam to pass between the rods.
    reveal=sm(1592.,1599.,f)
    top=key([(1592,.014),(1595,.19),(1598,.353),(1602,.392),(1608,.374),
             (1613,.245),(1619,.216),(1621,.116),(1624,.0)])
    zenith_x=key([(1593,796),(1597,842),(1603,813),(1608,861),(1615,837),(1622,736)])
    zenith_y=key([(1593,149),(1598,185),(1605,216),(1616,245),(1622,258)])
    top*=1.-.27*pulse(f,1603.5,5.079)
    sky=top*spot(zenith_x,zenith_y,234.,72.,.081)
    sky+=.21*top*spot(682.,165.,463.,141.,.056)
    sky+=.157*spot(491.,16.,147.,237.,.197)*sm(1591.,1595.,f)
    sky+=.038*spot(594.,209.,187.,416.)*sm(1603.,1614.,f)
    sky+=.07*sm(1618.,1625.,f)*spot(560.,109.,117.,182.,.36)
    sky*=k['edge']*c['upper_lamp']
    sky*=.013+.987*S((y-109.+27.*recede)/101.)*S((1053.-x)/177.)*S((x-462.)/209.)
    sky*=.93-.41*spot(746.,111.,349.,101.)
    sky*=.452+.548*S((y-112.)/99.)
    sky*=1.-.9*spot(665.,269.,94.,62.)
    sky+=.073*spot(835.,215.,98.,39.)*pulse(f,1603.,7.77)
    sky+=.074*sm(1614.,1622.,f)*spot(434.,103.,99.,133.,.33)
    sky+=sm(1611.,1621.,f)*(.554*spot(448.,121.,81.,47.,1.297)+.11*spot(501.,83.,117.,203.,.296))
    sky*=1.-.581*sm(1615.,1622.,f)*spot(624.,208.,264.,59.)
    toe=key([(1604,.0),(1606,.084),(1607,.25),(1608,.47),(1611,.577),(1616,.676),(1624,.82),(1632,.861),(1653,.87)])
    puddle=toe*.681*spot(471.,836.,187.,331.,-.138)
    puddle+=toe*.16*spot(424.,906.,219.,231.,-.084)
    puddle+=.143*spot(1370.,846.,58.,192.,.379)*sm(1604.,1610.,f)
    puddle+=.033*spot(1526.,634.,181.,239.,-.379)*sm(1593.,1612.,f)
    horizon=key([(1606,796.),(1609,695.),(1613,604.),(1619,561.),(1624,525.),(1650,495.)])
    puddle*=k['edge']*c['lower_lamp']*S((y-horizon)/94.)*(.26+.74*S((x-322.)/212.))
    puddle+=sm(1613.,1623.,f)*(1.-.396*sm(1628.,1660.,f))*(.152*spot(529.,605.,115.,27.,.207)+.113*spot(603.,781.,94.,178.))
    puddle+=.28*spot(572.,808.,119.,98.,.27)*pulse(f,1608.,2.84)
    puddle*=1.-.157*sm(1631.,1649.,f)*spot(526.,726.,204.,244.)
    core=sm(1607,1615,f)*(.127*spot(919.,353.,375.,72.)+.022*spot(883.,397.,291.,127.))
    core+=sm(1611,1617,f)*.049*spot(879.,491.,312.,48.)
    core+=.044*spot(943.,797.,98.,153.)*sm(1590,1604,f)*(1.-recede)
    core+=.091*sm(1614.,1623.,f)*(spot(845.,383.,311.,73.)+spot(1113.,390.,147.,53.))
    beacon=spot(1293.,32.,145.,218.,-.321)*sm(1597.,1607.,f)
    sky+=.041*beacon
    # The glancing white window arrives between the two west arms. Its
    # width reaches full travel before the background light is cut off.
    slit_x=key([(1594,221),(1601,429),(1604,361),(1606,268),(1608,171),(1612,113),(1616,119),(1624,176)])
    slit_y=key([(1597,681),(1602,555),(1605,509),(1608,460),(1610,441),(1613,418),(1619,444),(1628,489)])
    full=sm(1602.,1607.,f)
    through=key([(1595,.006),(1601,.021),(1602,.086),(1603,.324),(1604,.686),(1605,.975),(1606,1.28),
              (1608,1.319),(1610,1.063),(1612,.821),(1614,.489),(1616,.231),(1621,.105),(1632,.126),(1654,.082)])
    window=through*spot(slit_x,slit_y,129.+302.*full,135.+47.*full,.18*sm(1606.,1613.,f))
    window+=.244*spot(380.,558.,128.,85.,-.26)*pulse(f,1614,2.93)
    window+=.19*spot(371.,484.,93.,141.)*pulse(f,1605,2.48)
    window+=.167*spot(395.,348.,118.,125.)*pulse(f,1609,2.36)
    # The aperture at the rear is narrower than the front gate. The
    # iris is coupled to the yoke carrier and the closing diaphragm.
    loc=next((el for el in q if el['fx_type']=='yoke_hub' and el['side']=='W'),None)
    piston=loc['u']*1920. if loc is not None else 490.
    reach=S((piston+63.-x)/88.)
    width=key([(1598,33.),(1601,44.),(1604,64.),(1606,67.),(1608,88.),(1612,78.),(1616,71.),(1624,104.)])
    side_y=slit_y-.124*(x-369.)*sm(1604.,1612.,f)
    clip=width+.44*np.maximum(0.,x-269.)-abs(y-side_y)
    gap=S((clip+42.)/76.)
    window*=c['opening']*reach*(.036+.964*gap)*(.377+.623*S((x-132.)/137.)+.619*full*(1.-S((x-76.)/97.)))
    window*=.02+.98*sm(1604.1,1606.,f)+.94*spot(384.,511.,128.,104.)*(1.-sm(1604.1,1606.,f))
    window*=1.-.58*sm(1612.,1619.,f)
    # Feather over the front corner of each reflector and keep the opening using the light in the glass.
    window*=.187+.813*sm(1603.1,1605.1,f)
    window*=.222+.778*S((x-153.)/177.)+.79*sm(1605.,1607.,f)*(1.-S((x-152.)/182.))
    window*=1.-.351*sm(1610.,1613.,f)*spot(321.,397.,416.,125.,.29)
    window+=.112*spot(406.,507.,74.,72.,-.189)*pulse(f,1604.,.864)
    window+=.12*(1.-sm(1611.,1617.,f))*c['opening']*spot(101.,449.,142.,69.)*pulse(f,1608.,2.12)
    # The crescent is a reflection at the periphery, not a second white background.
    rack_bounce.aperture(x,y,f,loc,window,sky,c,k)
    matte=1.-np.clip(a,0.,1.)
    bg=pr((sky+core+puddle+window)*dust)*(.007+.993*matte)*gate['return_light']
    interior=spot(967.,499.,425.,576.)
    lowers=spot(944.,627.,461.,301.,-.097)
    shoulders=spot(487.,286.,143.,427.,.0)+spot(1389.,381.,134.,419.,.0)
    # Restrained metallic response. Specular catches on cylindrical glass
    # are held separately from emissive shutter afterglow.
    power=.0038+.019*interior+.017*lowers+.032*shoulders
    power*=1.-.247*recede
    power+=.138*beacon
    power+=.149*spot(937.,362.,487.,147.,-.037)*sm(1606.,1615.,f)
    power+=.137*spot(940.,507.,463.,85.,.013)*sm(1603.,1615.,f)
    power+=sm(1609.,1615.,f)*(.047*spot(609.,421.,213.,132.,.038)+.051*spot(1183.,413.,228.,152.,-.041))
    power+=.102*sm(1611.,1619.,f)*spot(932.,571.,493.,48.)
    power+=.071*sm(1614.,1623.,f)*spot(517.,594.,121.,46.)
    power+=.226*spot(556.,71.,54.,183.,.193)*pulse(f,1595.6,3.97)
    power+=.041*spot(431.,467.,122.,264.)*pulse(f,1605.,5.44)
    power+=.045*spot(158.,292.,226.,152.,-.521)*sm(1615.,1622.,f)
    power+=.025*spot(1494.,296.,347.,311.)*sm(1613.,1626.,f)
    power+=.143*spot(1278.,112.,107.,209.,-.291)*pulse(f,1597.,3.818)
    power+=.066*spot(478.,668.,44.,192.,-.461)*pulse(f,1595.,3.8)
    power*=float(k['shaft'])*float(gate['specular'])*2.**info.get('exposure',0.)
    energy=l.clip(0.,15.)
    metal=(energy/(energy+.39))**(.82*info.get('contrast',1.))*pr(power)
    flash=pr(.95*spot(510.,81.,85.,261.,.188)*pulse(f,1595.,4.1)+.421*spot(1330.,102.,43.,118.,-.55)*pulse(f,1601.,3.))
    metal+=pr(sm(1616.,1625.,f)*(.013*spot(854.,378.,222.,149.)+.041*spot(1052.,373.,202.,69.))
              +.004*sm(1618.,1623.,f)*spot(949.,464.,498.,67.))*a
    metal+=flash*np.clip((energy-.37)/2.47,0.,1.)
    metal+=pr(.031*spot(830.,163.,213.,120.)*reveal+.009*spot(948.,504.,268.,521.)*(1.-recede))*a
    # Tungsten bulb moving down the west edge. The edge yields to the
    # rim of the rear dish as it comes round. No frame-to-frame image warp.
    phi=key([(1591,-138),(1594,-52),(1598,23),(1602,73),(1606,119),(1608,144),(1612,192),(1618,261),(1624,301),(1638,308)])
    dx=key([(1592,-201),(1594,-42),(1596,6),(1599,72),(1602,42),(1604,-39),(1606,-78),(1609,-131),(1611,-211),(1617,-477)])
    cy=key([(1592,0),(1596,17),(1599,58),(1602,168),(1604,251),(1606,387),(1608,524),(1612,652),(1616,809),(1621,988)])
    throw=key([(1590,0.),(1592,.1),(1593,.483),(1594,.856),(1596,1.28),(1599,1.68),(1602,1.53),(1604,1.51),
             (1606,1.49),(1608,1.31),(1611,1.21),(1614,.777),(1617,.178),(1620,0.)])
    # A rough iris at the edge makes the top and bottom reflected ridges
    # move together, but exposes a dim gap between the glints.
    limit=phi-(y-cy)*.411+147.*S((320.-y)/256.)*(1.-sm(1601.,1606.,f))
    cut=S((limit-x+63.)/110.)
    up=spot(dx,cy,208.,342.,-.271)
    up+=.769*spot(13.,361.,93.,279.)*pulse(f,1602.5,4.83)
    up+=.573*spot(68.,149.,260.,178.,-.9)*pulse(f,1598.8,2.56)
    up+=.492*spot(-7.,448.,92.,198.)*pulse(f,1595,3.8)
    up*=throw*(.15+.85*cut)
    up*=1.-.44*spot(4.,185.,87.,33.,-.285)*pulse(f,1594.,1.65)
    up*=1.-.343*spot(61.,510.,101.,35.,-.13)*pulse(f,1599.,2.86)
    up*=1.-pulse(f,1605.97,4.86)*(.557+.163*S((432.-y)/197.))
    up*=1.-.286*pulse(f,1604.,4.19)*S((y-388.)/113.)
    up*=1.-.78*S((y-396.)/350.)*(1.-sm(1608.,1614.,f))
    up+=.29*spot(-3.,433.,146.,401.)*pulse(f,1609.,2.76)
    for t in range(5):
        up+=.237*spot(14.,444.+t*64.+(f-1595)*4.1,76.,21.3,.115)*pulse(f,1598.,3.17)
    up*=c['upper_lamp']
    # A rotating blade first reflects the upper lamp and then clips it to
    # the west edge, with an iris fringe and an out-of-focus second order.
    bias=key([(1592,-90.),(1594,69.),(1596,235.),(1598,348.),(1600,337.),(1602,214.),(1604,57.),(1606,-124.),(1609,-268.)])
    grad=key([(1593,.6),(1596,.971),(1599,.99),(1602,.596),(1604,.189),(1606,.434)])
    cut_top=bias-y*grad+.012*y+35.*np.sin(y*.024+f*.33)+16.*np.sin(y*.048-f)
    rim=S((cut_top+84.-x)/121.)
    upper=key([(1592,.0),(1593,.569),(1594,.849),(1596,1.084),(1598,1.37),(1601,1.366),(1603,1.064),(1605,.434),(1607,.0)])
    glass=upper*rim
    edgex=key([(1592,-31.),(1594,16.),(1596,66.),(1598,74.),(1601,114.),(1603,124.),(1605,105.),(1607,91.),(1609,68.),(1611,41.),(1613,15.),(1615,-88.)])
    end=key([(1593,456.),(1596,514.),(1599,533.),(1602,519.),(1605,612.),(1607,695.),(1611,734.)])
    start=key([(1594,207.),(1597,86.),(1600,16.),(1603,7.),(1605,118.),(1608,279.),(1611,337.),(1615,449.)])
    edge0=edgex+.015*(y-382.)+8.*np.sin(y*.05-f*.053)+3.*np.sin(y*.19-f*.23)
    glass+=S((edge0+49.-x)/96.)*S((y-start+73.)/144.)*S((end-y+39.)/94.)*1.101
    glass+=.669*spot(63.,315.,39.,135.,-.89)*pulse(f,1594.,1.743)
    glass+=.446*spot(92.,237.,115.,197.,.0)*pulse(f,1604.,2.13)
    glass+=.42*spot(3.,556.,99.,201.,-.012)*pulse(f,1606.,2.72)
    glass*=1.-.661*spot(34.,491.,108.,34.,-.07)*pulse(f,1597.,3.72)
    glass+=.22*spot(33.,634.,86.,219.)*pulse(f,1598.,3.19)
    for j in range(4):glass+=.302*spot(21.,459.+74*j+3.983*(f-1594),51.,21.,-.012)*pulse(f,1597.9,3.56)
    up=up*(.105+.071*sm(1606.,1612.,f))+.953*glass*c['upper_lamp']
    up*=1.-.42*spot(78.,117.,111.,61.,-.226)*pulse(f,1595.3,1.34)
    up+=.29*spot(5.,330.,58.,116.,-.781)*pulse(f,1594.,2.18)+.337*spot(20.,416.,70.,32.)*pulse(f,1594.,2.32)
    level=key([(1603,.0),(1605,.177),(1607,.58),(1609,1.08),(1613,1.39),(1618,1.696),(1626,1.82),(1634,1.907)])
    py=key([(1604,460.),(1608,604.),(1612,760.),(1617,888.),(1624,957.),(1648,955.)])
    half=key([(1605,57.),(1608,83.),(1611,116.),(1614,168.),(1620,231.),(1626,224.),(1667,224.)])
    dx=half-15.*sm(1617.,1625.,f)+(y-691.)*.612-.00066*(y-691.)**2-18.*spot(318.,764.,59.,63.,.794)
    iris=S((dx+113.-x)/147.)
    down=level*spot(9.,py,369.,412.,.185)*(.096+.904*iris)
    down+=sm(1607.,1612.,f)*.46*spot(-32.,617.,211.,189.,.61)
    down+=.218*spot(52.,632.,194.,202.)*pulse(f,1607.1,2.6)
    # The narrow spring shadow rolls across the broad louvre shadow and
    # crosses back on the eccentric as the light retreats.
    arm=key([(1615,.0),(1627,.0),(1645,.237),(1658,.703),(1664,.791),(1671,.977),(1676,1.)])
    rake=key([(1616,.71),(1628,.93),(1645,.33),(1656,.72),(1662,.974),(1668,1.)])
    down*=1.-.726*sm(1616.,1622.,f)*spot(282.-24.*arm,759.+9.*arm,23.+28.*arm,87.+21.*arm,-1.21)
    down*=c['lower_lamp']*S((y-374.+x*-.407)/264.)*1.57
    down+=c['lower_lamp']*.311*spot(89.,507.,203.,144.,.322)*sm(1612.,1618.,f)
    needle_x=key([(1614,279.),(1627,295.),(1645,271.),(1661,299.),(1667,301.),(1675,291.)])
    needle_y=key([(1614,786.),(1627,788.),(1645,777.),(1661,801.),(1667,813.),(1675,826.)])
    angle=.883-.521*arm
    needle=spot(needle_x,needle_y,61.+79.*arm,8.44-2.816*arm,angle)
    down*=1.-rake*sm(1614.,1620.,f)*needle*(1.-.143*arm)
    # The shutter narrows the beam as it sweeps into the lower corner.
    down*=key([(1602,.071),(1604,.143),(1607,.111),(1609,.225),(1611,.357),(1613,.493),(1618,.581),(1624,.649)])
    down*=.838+.162*iris
    down*=1.-.721*spot(117.,415.,276.,146.,.011)*sm(1611.,1617.,f)
    down+=sm(1612.,1618.,f)*c['lower_lamp']*.312*spot(32.,519.,94.,72.,-.449)
    down*=1.-sm(1626.,1663.,f)*(.59*spot(256.,688.,51.,47.,-.12)+.172*spot(221.,620.,84.,87.,-.79))
    down+=.119*c['lower_lamp']*spot(108.,547.,76.,58.,-.513)*sm(1617.,1629.,f)
    edge=spot(1943.,897.,131.,118.,.537)*pulse(f,1612.,5.7)*.163
    edge+=spot(1897.,777.,122.,113.,.283)*pulse(f,1606.,4.89)*.068
    edge+=spot(1927.,854.,214.,73.,.163)*pulse(f,1615.6,1.1)*.081
    # Bleed at the inner side of the left glass. A silver fringe travels
    # under the knuckle, with a smaller reflection in the lower right.
    ridge=.101*spot(198.,366.,83.,18.,.312)*sm(1613.,1623.,f)+.109*spot(192.,354.,81.,14.,.39)*sm(1616.,1625.,f)
    ridge+=.211*spot(359.,251.,72.,12.,.85)*sm(1617.,1627.,f)
    ridge+=.093*spot(1563.,305.,111.,22.,-.673)*sm(1612.,1627.,f)
    ridge+=.052*spot(1629.,361.,89.,29.,-.561)*sm(1612.,1627.,f)
    inner=spot(319.,494.,167.,142.)*pulse(f,1609.,2.8)
    glimmer=spot(379.,452.,109.,74.,-.251)*pulse(f,1605.8,1.73)
    # Light leaking round the inside of the flare, in front of the glass.
    veil=(.492*spot(175.,467.,264.,73.,.136)*pulse(f,1608.8,2.23)+.117*inner+.07*glimmer)
    veil+=.59*spot(68.,457.,148.,88.)*pulse(f,1608.9,2.44)
    veil+=.20*spot(178.,426.,189.,73.,.011)*pulse(f,1612.45,1.59)
    veil*=.78+.18*sm(1607.,1612.,f)
    veil+=.034*spot(29.,431.,254.,87.)*sm(1615.,1622.,f)
    veil+=spot(569.,84.,23.,99.,.164)*pulse(f,1597.,2.53)*.201
    # Small lamp lobe on the rolled housing and the outer knuckle.
    ridge+=.18*spot(1363.,136.,14.,52.,-.52)*pulse(f,1599.6,3.4)
    ridge+=.126*spot(1338.,38.,10.,72.,-.439)*pulse(f,1598.1,3.47)
    ridge+=.167*spot(1337.,212.,7.,47.,-.46)*pulse(f,1599.9,3.2)
    ridge+=.119*spot(803.,188.,146.,38.,.106)*pulse(f,1602.,6.6)
    ridge+=.133*spot(479.,747.,9.,39.,-.18)*pulse(f,1594.1,2.82)
    ridge+=.098*spot(493.,731.,17.,41.,-.051)*pulse(f,1594.5,2.857)
    ridge+=.047*spot(935.,477.,12.,221.,-.046)*pulse(f,1605.,6.3)
    ridge+=.09*spot(1014.,373.,103.,12.,.083)*pulse(f,1593.8,4.39)
    ridge*=1.-.431*sm(1627.,1664.,f)*spot(259.,283.,377.,209.)
    ridge+=.095*spot(296.,314.,89.,21.,.459)*sm(1618.,1625.,f)
    rack_bounce.shutter(x,y,f,up,down,veil,spot,k,c)
    west=pr((up+down+edge)*(.94+.06*dust)*gate['cove']*k['rim']*c['travel'])
    y0=floor+metal+bg+pr((ridge*k['rim']+veil*c['opening'])*dust)+float(info.get('lift',0.))
    y0=y0*frame+west
    # The lower backlight is caught by the collar and the surrounding
    # gear well. The rear of the reflector is allowed to remain black.
    bezel=sm(1614.,1622.,f)*(.722*spot(430.,571.,62.,62.,.438)+.314*spot(372.,313.,161.,61.,-.644))
    bezel+=sm(1614.,1618.,f)*(.369*spot(404.,482.,73.,57.,.811)+.58*spot(355.,526.,56.,37.,-.77))
    y0-=pr(bezel)*np.maximum(0.,y0-frame*floor)
    # A short shoulder prevents flat white clipping of the moving light.
    def shoulder(v):return np.minimum(v,.736)+.215*(1.-np.exp(-4.52*np.maximum(0.,v-.736)))
    y0=shoulder(np.maximum(y0,0.))
    y0-=pr(.045*spot(276.,374.,422.,653.)*sm(1595.,1600.,f))*np.maximum(.0,(y0-.421)*1.94)
    # An optical dissolve occurs after the glass has bloomed into the toe.
    if front<1.:y0-=(1.-front)*np.minimum(y0,shoulder(west))
    if f>=1652:
        # Project a travelling flag past the filament. A neutral dissolve
        # alone would extinguish the centre before the hot edge recedes.
        corner=sm(1665.,1675.,f)
        retraction=key([(1651,.0),(1662,.047),(1665,.101),(1667,.226),(1669,.475),
                         (1670,.634),(1671,.812),(1672,.926),(1673,.977),(1675,1.)])
        u=np.maximum(0.,x-61.)
        z=y-528.-86.*corner-.668*u-.00204*u*u
        rim=S((z+139.-16.*corner)/(226.-44.*corner))
        shut=1.-retraction*(1.-rim)
        shut*=1.-.606*corner*S((x-231.-.497*(y-656.))/137.)
        y0-=pr(1.-shut)*np.minimum(y0,shoulder(west)*front)
        y0=np.maximum(0.,y0-.00529*sm(1667.,1672.,f))
    # An edge of the moving foreground reflector defocuses before the
    # aperture is clear. Blur only the part of the negative near the lamp.
    glare=spot(76.,449.,211.,178.)*pulse(f,1609.61,4.032)+.229*spot(124.,362.,406.,638.)*pulse(f,1602.6,6.48)
    glare+=.273*spot(183.,497.,317.,241.)*sm(1613.,1616.,f)
    y0+=pr(np.minimum(.927,glare)*(1.-.271*spot(268.,513.,151.,147.)))*(blur(y0,13.24*scale)-y0)
    d=gate['diffusion']*scale
    if d>.01:
        hot=blur(np.maximum(y0-.236,0.),6.92*d)
        y0+=gate['bloom']*(.197*hot+.123*blur(hot,20.4*d))*(.966-y0)
        y0+=(blur(y0,2.213*d)-y0)*pr(.103+.424*spot(61.,635.,206.,418.))
    if f<1599:
        initial=rack_print.illumination(l,a,info,gate)
        aperture=sm(1590.2,1596.,f)
        switch=gate['handoff']*(aperture-(1.-sm(1593.,1599.,f))*aperture*.77*spot(354.,147.,361.,353.))
        t=pr(switch.clip(0.,1.));y0=initial+(y0-initial)*t
        y0+=np.maximum(0.,shoulder(west*1.076)-y0)*pr(.989*spot(46.,174.,651.,727.))*sm(1591.,1594.5,f)
    # Historical geometry samples do not read other EXR files. Changing a
    # light, the camera, or a rod updates that entire sequence on the next render.
    gain=gate['amount']*c['amount']*sm(1588.,1595.,f)*frame
    for ch,ctl,amt,dly,hal,defocus,top in [
           ('lip','shaft_lips',1.045,1.,.151,.989,.957),
           ('clasp','rod_trails',.801,1.,.239,.438,.929),
           ('flange','vanes',1.421,1.,.236,.479,.886),
           ('diagonal','yoke_sheen',1.089,1.,.274,.626,.904)]:
        y0=expose(y0,info,ch,gain*amt*c[ctl],dly*gate['afterglow'],hal*gate['bloom'],defocus,top)
    if f>=1607:
        y0=expose(y0,info,'shield',gain*c.get('shield',1.),gate['afterglow'],.177*gate['bloom'],.449,.917)
    if f<1606:
        y0=expose(y0,info,'lathe',gain*.914*c.get('fresnel',1.),gate['afterglow'],.19*gate['bloom'],.559,.887)
    if f<1612:
        y0=expose(y0,info,'stays',gain*c.get('recoil',1.),gate['afterglow'],.213*gate['bloom'],.387,.912)
    y0=expose(y0,info,'polish',gain*.713*c.get('fresnel',1.),gate['afterglow'],.155*gate['bloom'],.51,.867)
    if f<1624:
        y0=expose(y0,info,'catch',gain*c.get('escapement',1.),gate['afterglow'],.131*gate['bloom'],.469,.911)
    if f<1607:
        y0=expose(y0,info,'scoop',1.11*gate['scoops']*sm(1592.,1596.,f),gate['afterglow'],.36*gate['bloom'],.732,.857)
    v=sm(1592.,1596.,f)*(1.-sm(1608.,1613.,f))
    if v:
        # Take the centre of the dark exposure below the glass and introduce
        # microscopic variation in the registered nickel lines.
        cover=pr(v*(.496*spot(586.,319.,204.,386.)+.328*spot(1112.,429.,262.,218.)+.232*spot(1374.,497.,136.,411.)))
        y0-=(y0-floor)*cover*(1.-np.minimum(1.,y0*2.))
    if f>=1608:
        # Crown cap corners sink more quickly than the edge of the lower reflector.
        cover=.31*sm(1612.,1620.,f)*spot(504.,411.,143.,133.)
        cover+=.47*sm(1612.,1617.,f)*spot(1000.,404.,226.,144.)
        cover+=.526*sm(1607.,1616.,f)*spot(1429.,461.,121.,321.)
        cover+=.441*sm(1614.,1624.,f)*spot(261.,411.,207.,89.)
        y0-=pr(cover)*np.maximum(0.,y0-floor*frame)*(1.-np.minimum(1.,y0*2.3))
    y0=expose(y0,info,'brass',gain*c.get('brass',1.),gate['afterglow'],.209*gate['bloom'],.426,.927)
    if f>1610:
        # The left hand lock and the top of the pressure shield are
        # mostly in the shadow of the upper crossbar after seating.
        q0=sm(1610.,1621.,f)
        shoulder_cut=(.437*spot(1241.,449.,187.,82.)+.279*spot(762.,429.,211.,89.))
        shoulder_cut+=.457*spot(423.,302.,93.,113.,.33)
        shoulder_cut+=.391*spot(944.,580.,326.,75.,.043)
        shoulder_cut+=.41*spot(319.,515.,112.,57.,-.692)
        shoulder_cut+=.304*spot(1291.,477.,238.,132.,.24)
        y0-=pr(q0*np.minimum(shoulder_cut,.736))*np.maximum(0.,y0-floor*frame)*np.clip(1.1-y0*1.47,.0,1.)
    fall=(.39*spot(175.,216.,486.,184.)+.496*spot(145.,189.,162.,463.))*pulse(f,1605.661,5.362)
    fall+=.406*spot(296.,544.,212.,213.)*pulse(f,1610.43,5.72)
    y0-=pr(fall)*np.maximum(.0,y0-floor)*np.clip((.781-y0)*1.927,.0,1.)
    foil_gain=gate['amount']*c.get('return_vane',1.)*sm(1588.,1596.,f)*(frame**.429 if frame else 0.)
    y0=expose(y0,info,'leaf',foil_gain*(1.-.136*sm(1634.,1647.,f)),gate['afterglow'],.253*gate['bloom'],1.19,.945)
    y0=expose(y0,info,'brightwire',foil_gain,gate['afterglow'],.147*gate['bloom'],.569,.913)
    rack_bounce.grade(y0,info,c,f,frame)
    if 1657<f<1676:
        rack_bounce.halide(y0,info,c,f,front,frame)
    return np.clip(y0,0.,.98,out=y0)
