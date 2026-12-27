"""Relight the rear shutter through the moving coverage of the four shells.
The beam passes through two separate cylindrical lenses. A stud and a flange
partially occult each lobe. Positions of the lobes follow the clevis.
"""
import numpy as np
from lockup import sm,pulse,res,blur
import cv2

def aperture(x,y,f,hub,window,sky,c,k):
    def step(z):z=np.clip(z,0.,1.);return z*z*(3.-2.*z)
    def spot(a,b,rx,ry,t=0):
        dx=x-a;dy=y-b
        return np.exp(-np.square((dx+t*dy)/rx)-np.square((dy-t*dx)/ry))
    def keys(points):return float(np.interp(f,*zip(*points)))
    hx=hub['u']*1920 if hub else 503.
    hy=hub['v']*867 if hub else 441.
    gain=c['opening']*c.get('skirt',1.)
    if f>1591:
        # The luminous ceiling slides behind the nickel blind.
        t=sm(1590,1598,f)*(1.-sm(1618,1624,f))
        sky*=1.+t*(.17*spot(835.,213.,209.,81.)-.427*spot(804.,87.,223.,75.))
        sky+=t*k['edge']*c['upper_lamp']*(.164*spot(655.,178.,132.,54.,.09)+.176*spot(561.,167.,88.,58.))
        sky+=sm(1591,1596,f)*(.227*spot(554.,69.,34.,132.,.21)+.054*spot(474.,115.,151.,184.))*(1.-sm(1602,1606,f))*k['edge']*c['upper_lamp']
        sky+=.23*spot(518.,143.,53.,45.,-.14)*pulse(f,1606.,2.847)*k['edge']*c['upper_lamp']
        sky+=.086*spot(549.,117.,93.,49.,-.23)*sm(1609.,1614.,f)*(1.-sm(1617,1624,f))*k['edge']*c['upper_lamp']
    if f<=1595:return
    a=sm(1597.,1601.,f)*(1.-sm(1606.,1609.,f))
    early=keys([(1596,0.),(1599,.021),(1600,.096),(1601,.192),(1602,.209),(1603,.372),
                (1604,.771),(1605,1.11),(1606,1.23),(1608,1.11),(1611,.0)])
    upper=hy-9.+.096*(hx-x)
    # Diaphragm envelope. Its lower edge catches a finger of light much
    # earlier than the centre of the opening.
    slit=step((x-hx+keys([(1601,144.),(1602,162.),(1603,215.),(1604,292.),(1605,352.),(1606,481.)]))/89.)
    r=36.+(x-hx+221.)*.578
    cut=step((r+38.-abs(y-upper))/42.)*step((hx+26.-x)/67.)
    leaves=spot(hx-72.,hy+41.,79.,49.,-.816)*.668+spot(hx-102.,hy-13.,89.,53.,-.58)*.451
    wipes=.23+.727*spot(hx-157.,hy+11.,167.,137.,-.211)
    v=keys([(1600,.34),(1602,.87),(1604,.31),(1605,.127),(1607,.0)])
    led=early*gain*slit*cut*(leaves*v+.814*wipes)
    edge=spot(hx-106.,hy+32.,121.,14.,-.735)*pulse(f,1602.,1.89)
    led+=.286*gain*spot(hx-78.,hy+53.,62.,9.,-.72)*pulse(f,1602.6,2.326)
    led+=.17*gain*edge
    l=sm(1602.,1606.,f)*(1.-sm(1609.,1613.,f))
    edge_lamp=.346*pulse(f,1605.,.983)*spot(266.,hy+13.,116.,34.,-.046)
    led+=gain*edge_lamp
    led*=1.-.299*step((354.-x)/108.)*pulse(f,1604.,.801)
    led*=1.-.188*spot(372.,506.,105.,64.,.638)*pulse(f,1604.,1.274)
    led*=1.-.233*spot(327.,524.,155.,106.,.261)*pulse(f,1604.,1.343)
    led*=1.-.617*step((y-hy-.321*(x-342.)-38.)/51.)*step((493.-x)/121.)*pulse(f,1604.69,1.931)
    window*=1.-a
    led*=1.-(.29+.544*step((318.-x)/127.))*pulse(f,1604.,.864)
    window+=a*np.maximum(0.,led)
    window+=a*gain*.347*spot(369.,hy-65.,167.,39.,-.574)*pulse(f,1604.89,1.541)
    # Roll lamp towards the bottom knuckle as it locks. Further west, the
    # inspection light dies away progressively behind a blind.
    closing=sm(1608.,1614.,f)
    window*=1.-closing*(.467*spot(232.,358.,344.,132.,.232)+.363*spot(349.,410.,141.,177.,.181))
    window*=1.-.563*sm(1610.,1615.,f)*step((398.-x)/158.)
    after=sm(1610.,1614.,f)
    window+=gain*after*(.463*spot(hx-145.,hy+101.,93.,51.,.559)+.249*spot(hx-70.,hy+89.,113.,24.,-.71))*(1.-.381*sm(1616.,1622.,f))
    window+=gain*.072*spot(hx-165.,hy-98.,114.,74.,.811)*after
    window+=gain*after*(.221*spot(hx-141.,hy+107.,134.,64.,.55)+.107*spot(hx-95.,hy-109.,111.,41.,.747))*sm(1617.,1624.,f)
    window*=1.-.184*l*step((412.-x)/243.)
    window+=gain*sm(1612.,1618.,f)*(.238*spot(hx-119.,hy-124.,77.,18.,.675)+.209*spot(hx-112.,hy+96.,71.,26.,-.651))
    window*=1.-.681*spot(237.,512.,186.,168.,.14)*sm(1617.,1624.,f)
    window+=gain*sm(1616.,1623.,f)*(.126*spot(hx-82.,hy-114.,73.,59.,-.568)+.269*spot(hx-83.,hy+102.,73.,49.,.581))
    window+=gain*pulse(f,1604.7,1.108)*.374*spot(305.,482.,136.,38.,.611)
    window*=1.-.534*closing*spot(135.,625.,325.,97.,.399)

def shutter(x,y,f,up,down,veil,spot,k,c):
    # Lamp in front of the rim. This is the light that obscures the
    # outside of the lattice for about four frames on the fast passage.
    def key(p):return float(np.interp(f,*zip(*p)))
    def step(z):z=np.clip(z,0.,1.);return z*z*(3.-2.*z)
    amp=c.get('skirt',1.)
    t=sm(1597.6,1601.,f)*(1.-sm(1606.,1609.,f))
    u=sm(1605.5,1607.,f)*(1.-sm(1611.,1615.,f))
    d=key([(1597,82.),(1601,99.),(1603,103.),(1605,95.),(1607,66.),(1610,57.)])
    sta=.19+.81*step((d+63.-x+8.*np.sin(y*.069-.053*f)+4.*np.sin(y*.191))/95.)
    up*=1.-t*(1.-sta)*.926
    up*=1.-.148*spot(99.,294.,283.,445.)*t
    up*=1.-.611*u*spot(118.,608.,136.,93.,.639)
    up*=1.-.281*u*spot(33.,251.,153.,163.)
    b=key([(1590,-38.),(1594,91.),(1596,249.),(1597,352.),(1598,379.),(1600,348.),(1602,268.),(1605,129.)])
    q=b-y*.784+11.*np.sin(y*.067+f*.6)+4.4*np.sin(y*.221+f*.21)
    up+=amp*c['upper_lamp']*step((q-x+21.)/66.)*pulse(f,1597.316,1.88)*.839
    up+=amp*c['upper_lamp']*(.12*spot(241.,139.,89.,35.,.73)+.23*spot(169.,202.,87.,51.,.626))*pulse(f,1596.9,1.52)
    # A narrow caustic appears in the shoulder glass while the side opening
    # is still closed. Shadows of the strips fall in front of this light.
    veil*=1.-.597*sm(1608.,1612.,f)*(1.-sm(1612.,1617.,f))*spot(412.,362.,174.,174.)
    veil+=amp*(.237*spot(355.,553.,64.,23.,-.182)+.071*spot(261.,504.,72.,15.,.21)+.117*spot(321.,471.,61.,22.,.41))*pulse(f,1605.,1.028)
    veil+=amp*(.362*spot(226.,529.,121.,32.)+.125*spot(261.,443.,177.,37.,.21))*pulse(f,1607.87,2.555)
    veil+=amp*.19*spot(214.,447.,211.,58.,-.271)*pulse(f,1612.47,1.473)
    veil+=amp*.044*spot(203.,359.,125.,17.,.264)*sm(1615.,1622.,f)
    down*=1.-.23*spot(116.,639.,209.,99.,-.502)*pulse(f,1608.,4.23)
    down+=amp*c['lower_lamp']*.109*spot(131.,591.,122.,108.,-.89)*sm(1613.,1621.,f)
    down+=amp*c['lower_lamp']*.186*spot(227.,704.,77.,185.,.39)*sm(1615.,1624.,f)
    down*=1.-.534*spot(207.,476.,172.,133.,-.335)*sm(1614.,1622.,f)

def grade(img,info,c,f,level):
    # Halide clusters only become prominent in the reflected light. Uniform
    # dark surfaces retain fine grain from the global negative.
    h,w=img.shape
    weights=.0505*float(c.get('field_grain',1.))
    if weights<=0:return img
    r=np.random.default_rng(18652+f)
    a=r.standard_normal((867,1920),dtype='f')
    a=.816*a+res(r.standard_normal((447,968),dtype='f'),a.shape)*.442
    v=res(img,a.shape,cv2.INTER_AREA)
    t=np.clip((v-.046)*3.81,0.,1.)*np.clip((.896-v)*2.272,0.,1.)
    y,x=np.ogrid[:867,:1920]
    k=np.exp(-np.square((x-814.)/244.)-np.square((y-174.)/126.))
    t*=.646+.676*k
    img+=res(a*t,img.shape)*weights*level
    return img

def halide(img,info,c,f,front,frame):
    """Fast stock comes up only under the moving reflector on the fade.
    Uniform blacks and the type are left out of the coarse emulsion."""
    h,w=img.shape
    k=float(c.get('field_grain',1.))
    if k<=0:return
    amp=float(np.interp(f,[1657,1662,1667,1671,1673,1674,1675,1676],
                           [0.,.011,.017,.043,.061,.037,.014,.0]))*k
    rows,cols=459,601
    tmin=round(h*(867.-rows)/867.)
    xmax=round(w*cols/1920.)
    region=img[tmin:,:xmax]
    r=np.random.default_rng(75811+f)
    a=r.standard_normal((rows,cols),dtype='f')*.914
    a+=res(r.standard_normal((rows//2,cols//2),dtype='f'),a.shape)*.463
    v=res(region,a.shape,cv2.INTER_AREA)
    y,x=np.ogrid[:rows,:cols]
    t=np.clip((v-.033)*5.132,0.,1.)*np.clip((.983-v)*3.36,0.,1.)
    t*=np.clip((cols-x-32.)/211.,0.,1.)*np.clip(y/101.,0.,1.)
    region+=res(a*t,region.shape)*amp
