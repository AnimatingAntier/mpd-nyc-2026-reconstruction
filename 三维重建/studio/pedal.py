"""City bicycles for the five viewpoints of the rolling column.
The centre of each rig is at axle height. Front wheel faces local +X. Mesh
topology may be shared, object transforms, cycles and constraints are independent.
"""
from rig import *
from city import tiles,pole
from signals import leds,shade
import numpy as np
RIM='Spun alloy';BIKE='Graphite';STRIPE='Reflector';SILK='Satin paint';TYRE='Blackwall'
def palette_cycle():
    mat(RIM,.526,.91,.263,.006,73.,grain=.081)
    mat(BIKE,.042,.613,.221,.016,38.,grain=.328)
    mat(SILK,.245,.64,.214,.018,49.,grain=.371)
    mat(STRIPE,.527,.574,.317,.019,51.)
    mat(TYRE,.021,.014,.461,.061,81.,grain=.476)
    mat('Puncture belt',.034,.109,.384,.035,122.,grain=.264)
    mat('Bicycle hub',.273,.864,.211,.013,54.,grain=.247)
    mat('Pedal',.044,.286,.343,.027,64.,grain=.357)
    mat('Grip',.022,.002,.451,.049,39.,grain=.26)
    mat('Saddle',.019,.061,.38,.019,74.,grain=.253)
    mat('Commuter',.156,.606,.223,.051,21.,grain=.376)
    mat('Polished spokes',.691,.863,.246,.014,44.,grain=.146)
    mat('Carrier',.127,.646,.282,.046,55.,grain=.377)
    mat('Amber reflector',.278,.57,.246,.143,82.,grain=.254)
    mat('Burnished paint',.367,.571,.255,.032,72.,grain=.156)
    for m in [RIM,BIKE,SILK,'Bicycle hub','Polished spokes','Commuter','Carrier']:
        b=bsdf(m);b.inputs['Coat Weight'].default_value=.41;b.inputs['Coat Roughness'].default_value=.122
def wires(n,tag,segments,r,m,p,cyclic=False,res=0):
    """Independent splines in a single editable bundle, cut to size in Edit mode."""
    k=('wires',tag,m,r)
    if k not in G.mesh:
        c=bpy.data.curves.new(n,'CURVE');c.dimensions='3D';c.resolution_u=2
        c.bevel_depth=r;c.bevel_resolution=res;c.use_fill_caps=not cyclic
        for pts in segments:
            sp=c.splines.new('POLY');sp.points.add(len(pts)-1);sp.use_cyclic_u=cyclic
            for point,xyz in zip(sp.points,pts):point.co=(*xyz,1.)
        c.materials.append(material(m));G.mesh[k]=c
    return create(n,G.mesh[k],p=p)
def spin_parts(n,axis,pos,r,w,m,p,N=56):
    return cyl(n,pos,r,w,m,N,p,rot=(90,0,0) if axis=='y' else (0,90,0),b=.0009)
def wheel(p,co,front=True,fancy=0,highlight=False,racer=False):
    o=group('Front wheel / 前轮' if front else 'Rear wheel / 后轮',co,p=p,sz=.10)
    o['radius_m']=.354;o['spokes']=32
    # Tyre and separate reflective bead / two flanges / hollow alloy profile.
    radius=.333;size=.021 if not racer else .0168
    torus('Tyre',(.0,0,0),radius,size,TYRE,96,o,(90,0,0),s=16)
    m='Polished spokes' if not highlight else 'Bright sidewall'
    if highlight and 'Bright sidewall' not in G.m:emit('Bright sidewall',.173,.646,.318,.357)
    for s in [-1,1]:
        torus('Reflective bead',(0,s*size*.857,0),.324,.0021,STRIPE if not highlight else m,88,o,(90,0,0),s=7)
        torus('Edge',(0,s*size*.908,0),.341,.001,'Puncture belt',88,o,(90,0,0),s=6)
    profile=[(.301,-.006),(.304,-.012),(.312,-.012),(.317,-.014),(.318,.014),(.312,.012),(.304,.012),(.301,.007),(.301,-.006)]
    lathe('Double walled rim',(0,0,0),profile,RIM if not highlight else m,96,o,(90,0,0),seal=False)
    for sg in [-1,1]:
        torus('Rim seam',(0,sg*.0122,0),.304,.00167,STEEL,80,o,(90,0,0),s=6)
        torus('Wear line',(0,sg*.013,0),.311,.00051,BLACK,80,o,(90,0,0),s=6)
    rod('Valve stem',(.0,0,.298),(.0,0,.273),.00237,CHROME,8,o)
    rod('Cap',(.0,0,.28),(.0,0,.27),.0031,BIKE,8,o)
    segments=[];tips=[];rubber=[]
    for j in range(32):
        t=j*TAU/32;s=-1 if j%2 else 1
        u=t+(-1 if j%4 in (2,3) else 1)*TAU*2.5/32.
        a=(.0254*cos(u),s*.032,.0254*sin(u))
        b=(.3045*cos(t),s*.002,.3045*sin(t))
        segments.append([a,b]);tips.append([V(a).lerp(V(b),.9371),b])
    wires('32 × crossed spokes',('spokes',fancy),(segments),.00191 if fancy else .00163,m,o,res=0)
    wires('Nipples','nipples',tips,.0027,'Bicycle hub',o,res=0)
    if fancy:
        for j in range(122):
            t=j*TAU/122
            for s in [-1,1]:
                vs=[]
                for k in range(4):
                    a=(k/3.)*.93;t0=t+.018*k
                    R=radius+size*cos(a)
                    vs.append((cos(t0)*R,s*size*sin(a),sin(t0)*R))
                rubber.append(vs)
        wires('Directional tread','grooves'+str(racer),rubber,.00091,'Puncture belt',o)
    lathe('Hub core',(0,0,0),[(.018,-.056),(.014,-.049),(.015,-.038),(.031,-.034),(.03,-.031),(.014,-.027),(.012,.024),(.017,.029),(.03,.031),(.031,.034),(.012,.038),(.012,.054)],'Bicycle hub',36,o,(90,0,0))
    for s in [-1,1]:
        spin_parts('Axle nut','y',(0,.061*s,0),.013,.011,STEEL,o,6)
        spin_parts('End bolt','y',(0,.068*s,0),.007,.007,BLACK,o,10)
    if fancy or not front:
        teeth=8 if front else 13
        for j in range(4):
            spin_parts('Cassette','y',(0,-.041-j*.003,0),.047-j*.006,.00176,STEEL,o,22)
        torus('Rotor',(0,.045,0),.068,.0049,ALU,36,o,(90,0,0),s=7)
        wires('Rotor spokes','rotor',[[((.014*cos(i*TAU/teeth)),.045,.014*sin(i*TAU/teeth)),(.067*cos(i*TAU/teeth+.38),.045,.067*sin(i*TAU/teeth+.38))] for i in range(teeth)],.0041,STEEL,o)
    if fancy or (front and racer):
        for sign in [-1,1]:
            box('Spoke reflector',(sign*.246,0,0),(.021,.012,.077),'Amber reflector',.005,o,(0,-sign*4,0))
    return o
def arcguard(n,co,angle1,angle2,m,p,front):
    a=group(n,co,p=p)
    key0=('Mudguard',angle1,angle2,m)
    if key0 not in G.mesh:
        pts=[];faces=[]
        for i in range(44):
            t=rad(mix(angle1,angle2,i/43))
            for j in range(9):
                u=1.341*(j/4-1.);r=.346+.024*cos(u)
                pts.append((r*cos(t),.031*sin(u),r*sin(t)))
                k=len(pts)-1
                if j and i:faces.append((k-10,k-9,k,k-1))
        G.mesh[key0]=meshdata('Stays',pts,faces,m,smooth=True)
    create(n+' • curved',G.mesh[key0],p=a)
    for s in [-1,1]:
        n0=6 if front else 164
        x=.367*cos(rad(n0));z=.367*sin(rad(n0))
        rod('Mudguard stay',(0,.046*s,.021),(x,s*.021,z),.0028,STEEL,8,a)
    if not front:
        box('Rear reflector',(-.369,0,.082),(.028,.061,.043),BIKE,.008,a,(0,-9,0))
        box('Rear prism',(-.381,0,.079),(.011,.051,.029),'Amber reflector',.004,a,(0,-9,0))
    return a
def basket(o,gauge=0):
    a=group('Basket / 车篮',(.668,0,.437),p=o,sz=.068)
    m='Carrier' if gauge else 'Commuter'
    loops=[];rails=[]
    def rect(t):
        w=.227+.109*t;h=.223+.166*t
        return [(x,y,.236*t) for x,y in rounded(w,h,.025+.012*t,4)]
    for t in [0,1]:loops.append(rect(t))
    wires('Basket rim','basket lips',loops,.0067,m,a,cyclic=True,res=1)
    for z in np.linspace(.04,.92,12):
        rails.append(rect(z))
    wires('Weft','lattice',rails,.00223 if gauge else .00151,m,a,cyclic=True)
    rails=[]
    for j in (-1,1):
        for k in range(-7,8):
            t=k/7*.9
            rails.append([(.111*j,.108*t,0),(.167*j,.194*t,.236)])
            rails.append([(.109*t,.112*j,0),(.169*t,.193*j,.236)])
        beam('Basket support',(-.101,.073*j,.024),(-.13,.045*j,-.418),.009,.006,ALLOY,.001,a)
    wires('Warp','basket irons',rails,.00253 if gauge else .00173,m,a)
    box('Perforated tray',(0,0,.007),(.231,.227,.018),m,.008,a)
    beam('Fork bracket',(-.118,0,.067),(-.227,0,.029),.019,.101,BLACK,.004,a)
    if gauge:
        box('Transit placard',(.145,0,.133),(.011,.157,.081),m,.004,a,(0,13,0))
        for j in range(3):box('Rule',(.151+(j-1)*.004,0,.133+(j-1)*.019),(.004,.113,.004),ALU,0,a,(0,13,0))
    return a
def seat(o):
    a=group('Saddle / 坐垫',(-.258,0,.683),p=o)
    rod('Post',(.018,0,-.114),(.003,0,.014),.0141,RIM,20,a)
    for s in [-1,1]:
        curve('Spring wire',[(-.097,s*.049,.041),(-.091,s*.047,.016),(0,s*.023,.011),(.059,s*.018,.044)],.003,STEEL,a,soft=True)
    if 'bike-seat' not in G.mesh:
        prof=[(-.144,.018,.054,.073),(-.128,.061,.041,.082),(-.101,.085,.03,.091),(-.064,.081,.027,.089),(-.022,.051,.03,.082),(.013,.032,.042,.084),(.073,.019,.047,.092),(.096,.008,.058,.087)]
        pts=[];faces=[]
        for i,(x,ry,za,zb) in enumerate(prof):
            for j in range(20):
                t=j*TAU/20;pts.append((x,ry*cos(t),mix(za,zb,.5+.5*sin(t))))
                k=len(pts)-1
                if i:faces.append((k-20,i*20-20+(j+1)%20,i*20+(j+1)%20,k))
        faces.append(tuple(range(19,-1,-1)));faces.append(tuple(range(140,160)))
        G.mesh['bike-seat']=meshdata('Seat contour',pts,faces,'Saddle',True)
    create('Skin',G.mesh['bike-seat'],p=a)
    return a
def transmission(o,fancy):
    a=group('Crankset / 脚踏',(-.088,0,-.038),p=o,sz=.098)
    spin_parts('Axle','y',(0,0,0),.034,.161,BLACK,a,24)
    for i in [0,1]:
        torus('Chain ring',(0,-.078+.004*i,0),.099-.019*i,.006,'Bicycle hub',56,a,(90,0,0),s=7)
    for i in range(5):
        t=TAU*i/5
        beam('Spider',(0,-.071,0),(.099*cos(t),-.071,.099*sin(t)),.009,.019,STEEL,.001,a)
    if fancy:
        wires('41 teeth','teeth',[[ (.097*cos(t),-.079,.097*sin(t)),(.108*cos(t),-.079,.108*sin(t))] for t in np.linspace(0,TAU,41,endpoint=False)],.0033,ALU,a)
    for s in [-1,1]:
        t=rad(26)+s*pi*.5
        x=.168*cos(t);z=.168*sin(t)
        beam('Crank arm',(0,.087*s,0),(x,.092*s,z),.015,.021,'Bicycle hub',.002,a)
        spin_parts('Pedal pivot','y',(x,.129*s,z),.007,.077,STEEL,a,12)
        foot=group('Pedal / 踏板',(x,.142*s,z),p=a,sz=.02)
        box('Tread',(0,0,0),(.077,.091,.019),'Pedal',.005,foot)
        for j in [-1,1]:
            box('Reflector',(j*.038,0,0),(.004,.058,.012),STRIPE,.001,foot)
    chain=[]
    for t in np.linspace(.5*pi,1.5*pi,15):chain.append((-.535+.049*cos(t),-.055,.049*sin(t)))
    for t in np.linspace(-.5*pi,.5*pi,19):chain.append((-.088+.104*cos(t),-.078,-.038+.104*sin(t)))
    curve('Chain',chain,.0053,STEEL,o,cyclic=True,res=1)
    if fancy:
        links=[]
        for i,pt in enumerate(chain):
            last=V(chain[i-1]);n=max(1,round((last-V(pt)).length/.013))
            for j in range(n):
                l=last.lerp(V(pt),j/n);links.append([l+V((0,-.006,0)),l+V((0,.006,0))])
        wires('Chain pins','rollers',links,.0027,ALLOY,o)
    return a
def bike(n,pos=(0,0,0),angle=(0,0,0),p=None,idx=0,fancy=False,speed=0.,bright=False):
    a=group(n,pos,angle,p,sz=.177)
    m=[BIKE,'Commuter',SILK,BLACK,'Burnished paint',BLACK,'Commuter'][idx%7]
    rear=(-.535,0,0);front=(.551,0,0);bb=(-.088,0,-.038)
    top=(-.22,0,.556);guide=(.393,0,.57);base=(.439,0,.382)
    add=idx%5
    a['model']=['Step-through','Diamond','Delivery','Road','Touring'][add]
    prop(a,'angular_speed',float(speed))
    rearwheel=wheel(a,rear,False,fancy,bright,add==3)
    if add!=3:arcguard('Rear fender',rear,32.,194.,m,a,False)
    crank=transmission(a,fancy)
    seat(a)
    rod('Seat tube',bb,(-.236,0,.612),.022,m,18,a)
    rod('Seat clamp',(-.23,0,.583),(-.238,0,.615),.026,STEEL,16,a)
    rod('Head tube',(.448,0,.366),(.388,0,.582),.026,m,24,a)
    for i in [0,1]:
        x=.448-.06*i;z=.366+.216*i
        rod('Bearing',(x-.003,0,z+.012),(x+.003,0,z-.012),.028,RIM,18,a)
    for s in [-1,1]:
        axle=(-.535,s*.057,0)
        rod('Seat stay',axle,(-.221,s*.013,.556),.0097,m,12,a)
        rod('Chain stay',axle,(-.088,s*.027,-.038),.0132,m,12,a)
        spin_parts('Dropout','y',axle,.019,.008,m,a,14)
    if add in [0,2,4]:
        curve('Step-through',[bb,(.014,0,.021),(.223,0,.076),(.334,0,.154),(.42,0,.395)],.0266,m,a,soft=True)
        curve('Main rail',[(-.139,0,.133),(.048,0,.147),(.281,0,.237),(.413,0,.514)],.0141,m,a,soft=True)
        plate('Chain cover',[(-.572,.026),(-.546,.065),(-.114,.085),(-.031,.078),(.018,-.013),(-.053,-.064),(-.14,.013)],.014,m,a,(0,-.085,0),b=.004)
    else:
        rod('Down tube',bb,base,.0215,m,24,a)
        rod('Top tube',top,guide,.0164,m,20,a)
        for k in range(5):
            v=V(bb).lerp(V(base),.381+k*.039)
            rod('Paint stripes',v,v+V((.009,0,.0071)),.0221,RIM,12,a)
    if add in (0,1,4):
        carrier=group('Rear rack',(-.571,0,.401),p=a,sz=.08)
        rim('Rack',(0,0,0),.404,.147,.033,.007,ALLOY,carrier,(90,0,0))
        for i in (-1,1):
            rod('Rack legs',(.038,i*.062,-.396),(-.137,i*.064,0),.0056,ALLOY,10,carrier)
            rod('Rack tie',(.043,i*.062,-.397),(.104,i*.062,0),.0056,ALLOY,10,carrier)
            rod('Upright',(.194,i*.059,0),(.297,i*.017,.104),.0056,ALLOY,10,carrier)
            rod('Bar',(-.161,i*.026,0),(.183,i*.026,0),.0041,ALLOY,8,carrier)
    # Steering axis is the sloping head tube, with front hub parented to it.
    axis=group('Steering axis',guide,(0,-15,0),p=a,sz=.061)
    turn=group('Handle angle  /  转向',p=axis,sz=.097)
    fork=group('Fork local axes',p=turn,rot=(0,15,0),sz=.03)
    fork0=group('Front set',tuple(-V(guide)),p=fork)
    fw=wheel(fork0,front,True,fancy,bright,add==3)
    if add!=3:arcguard('Front fender',front,47.,206.,m,fork0,True)
    rod('Head stem',(.394,0,.55),(.361,0,.71),.0146,RIM,18,fork0)
    rod('Stem neck',(.361,0,.698),(.446,0,.732),.014,STEEL,14,fork0)
    for s in [-1,1]:
        curve('Blade',[(.551,.053*s,0),(.51,.053*s,.061),(.457,.048*s,.312),(.443,.036*s,.353),(.437,.017*s,.376)],.013,m,fork0,soft=True)
        rod('Fork socket',(.455,.05*s,.323),(.442,.046*s,.368),.016,RIM,12,fork0)
    box('Fork crown',(.439,0,.37),(.037,.111,.038),m,.009,fork0)
    if add!=3:
        curve('Raised bar',[(.336,-.294,.831),(.381,-.163,.822),(.414,-.104,.797),(.417,-.082,.735),(.445,0,.727),(.417,.082,.735),(.414,.104,.797),(.381,.163,.822),(.336,.294,.831)],.0117,RIM,fork0,soft=True)
    else:
        rod('Horizontal',(.442,-.182,.734),(.442,.182,.734),.012,RIM,16,fork0)
    for s in [-1,1]:
        if add==3:
            curve('Drops',[(.441,s*.182,.736),(.518,s*.217,.711),(.569,s*.212,.664),(.532,s*.215,.593),(.391,s*.221,.586)],.0149,'Grip',fork0,soft=True)
        else:
            rod('Grip',(.332,s*.306,.831),(.375,s*.184,.824),.0184,'Grip',16,fork0,.003)
            rod('Clamp',(.378,s*.177,.822),(.383,s*.162,.821),.023,STEEL,16,fork0)
            curve('Lever',[(.39,s*.169,.821),(.419,s*.196,.803),(.416,s*.221,.801),(.411,s*.262,.799)],.0057,ALLOY,fork0,soft=True)
            if fancy:
                for j in range(11):
                    t=j/10
                    v=V((.335,.298*s,.831)).lerp(V((.369,.192*s,.826)),t)
                    torus('Knarled grip',v,.0186,.00083,BLACK,12,fork0,(90,0,s*19),s=5)
        end=(.398,s*.171,.823) if add!=3 else (.52,s*.206,.672)
        curve('Brake lever wire',[end,(.511,.147*s,.713),(.592,.11*s,.642),(.622,.056*s,.518),(.486,.043*s,.411),(.472,.033*s,.291)],.00299,CABLE,fork0,soft=True)
    curve('Cable',[(-.493,.059,.036),(-.436,.087,.314),(-.282,.043,.401),(.252,.041,.332),(.443,.039,.487),(.429,-.191,.641),(.381,-.157,.823)],.00286,CABLE,a,soft=True)
    if add in (0,2) or (add==4 and idx%2==0):basket(fork0,idx%2)
    else:
        spin_parts('Dynamo lamp','x',(.505,0,.461),.041,.056,STEEL,fork0,24)
        spin_parts('Lens','x',(.537,0,.461),.037,.009,'Amber reflector',fork0,24)
    if fancy or idx%3==0:
        torus('Bell lip',(.401,.129,.827),.024,.003,CHROME,24,fork0)
        ball('Bell',(.401,.129,.835),(.024,.024,.021),'Bicycle hub',20,fork0)
    lo=G.lo;hi=G.hi
    phase=27*idx%180
    for item,rate in ((fw,1.),(rearwheel,.951),(crank,.27)):
        rotate(item,(lo-1,(0,phase-rate*speed,0)),(hi+1,(0,phase+rate*speed*(hi-lo+1),0)))
    return a,turn,fw,rearwheel,crank

# Composition measured from the hub centres; pose fields are X Y Z, tilt roll azimuth.
# This is a sculpture balancing on the rear tyre. It banks very slightly around its contact point.
STACK=[
(-.046,-.324,.779,4,-52,21),(.446,.19,1.473,27,-107,-18),(.177,-.166,1.966,49,-127,45),
(-.268,.406,2.168,-8,-78,-39),(.321,-.839,2.143,-22,-119,8),(-.406,-1.04,2.503,8,-28,67),
(-.037,.941,2.671,18,-44,-22),(.861,.116,2.673,14,-15,18),(-.721,-.247,2.357,39,15,-17),
(-1.061,.41,2.054,-19,7,26),(1.14,-.324,2.636,-23,12,-33),(-.136,-.219,2.792,17,-17,156),
(-.401,.413,3.021,13,-97,-45),(-.766,-1.37,3.168,13,-59,-14),(-1.07,-.542,2.94,-6,-32,109),
(-.12,-.814,3.499,-13,54,17),(.589,.426,3.382,24,21,-24),(1.164,.646,2.999,-19,1,144),
(-.479,1.313,3.382,14,73,-28),(-.937,.634,3.759,18,-23,12),(-1.236,-.25,3.712,9,-17,78),
(-.348,-.357,4.099,14,11,27),(.282,-.813,3.889,-37,-54,-45),(.509,.36,4.214,-28,-37,-18),
(-.6,-.849,4.343,7,13,62),(-.252,.667,4.49,48,-17,148),(-.154,.015,4.713,13,-13,37)]
def column(thick=1.):
    master=group('Axis   /   车阵支点',(-.359,-.496,.037),c=G.ctrl,sz=.294)
    kernel=group('Column / 局部坐标',(.359,.496,-.037),p=master,c=G.ctrl)
    # The base remains fixed through all cuts. The upper layer precesses slightly.
    for f,ax,ay,az in [(814,1.27,-1.21,11.23),(839,-1.41,1.29,-4.71),(852,1.09,2.74,-1.33),(872,.27,1.89,-6.97),(891,-.94,.316,-3.94),(916,.48,.375,.082),(939,-.18,-.611,1.933),(974,.27,-1.046,3.272)]:
        rotate(master,(f,(ax,ay,az)))
    rigs=[];rng=random.Random(63)
    for i,param in enumerate(STACK):
        if i in (0,4,9,15,20,24):
            section('1%01d    ·    车群第 %d 层    /    可分离单车'%(len([j for j in (0,4,9,15,20,24) if j<=i]),i+1))
        x,y,z,tx,ty,tz=param
        style=5 if i==0 else (i+2)%11
        if i in (7,10,21,22):style=2
        a,turn,fw,rw,cr=bike('%02d   /   Bicycle   •   单车'%(i+1),(x*thick,y,z),(tx,ty,tz),kernel,style,fancy=i in (0,10,13,21,24),speed=rng.uniform(-1.53,1.511))
        if i==0:
            a.location.z=.775
            a['spin']=0.
        else:
            amp=1. if i%3 else 2.
            for k in [813,841,866,892,925,948,978]:
                t=k*.0387+i*1.319
                rotate(a,(k,(tx+amp*1.041*sin(t),ty+amp*.782*cos(t+.793),tz+amp*.822*sin(t+2.1))))
        rig=SimpleNamespace(chassis=a,handle=turn,front=fw,rear=rw,crank=cr)
        baseline=rng.uniform(-17.1,18.34)
        for k in [814,847,875,898,929,973]:
            rotate(turn,(k,(0,0,baseline+sin(3.3*i+k*.107)*(3 if i<=4 else 8))))
        rigs.append(rig)
    return master,rigs
def playground():
    section('01    ·    倾斜踏步与栏杆')
    mat('Stair stone',.092,.144,.513,.191,12.,grain=.768)
    mat('Stair nosing',.257,.613,.276,.089,46.,grain=.654)
    mat('Lower landing',.069,.247,.374,.348,14.,grain=.781)
    ground=group('Lower landing')
    tiles(-12,12,-9,4,.0,.941,.899,'Lower landing',seed=977,p=ground,offset=False)
    box('Risers below grade',(0,-2.521,-.207),(25.34,15.081,.314),'Concrete',0,ground)
    for sg in [-1,1]:
        a=group('左踏步' if sg==-1 else '右踏步',(sg*3.34,.0,0),p=ground)
        for j in range(12):
            x=sg*.315*j;z=(j+1)*.161
            box('Stair',(x,.02,z*.5-.001),(.313,4.191,z),'Stair stone',.009,a)
            box('Tread lip',(x-sg*.147,.02,z-.021),(.026,4.193,.046),'Stair nosing',.004,a)
            for k in [0,1]:
                box('Grip strip',(x-sg*(.107-k*.038),.02,z),(.014,4.171,.005),BLACK,.001,a)
        for y in [-1.947,1.922]:
            for x,z in [(-.417,.027),(.146,.165),(1.104,.707),(2.671,1.436)]:
                cyl('Baluster',(x*sg,y,z+.293),.024,.589,STEEL,14,a)
                cyl('Flange',(x*sg,y,z+.011),.056,.028,ALLOY,16,a,b=.003)
            pts=[(-.507*sg,y,.419),(-.664*sg,y,.413),(-.717*sg,y,.496),(-.716*sg,y,.611),(-.59*sg,y,.676),(-.168*sg,y,.676),(3.53*sg,y,2.562)]
            curve('Return rail',pts,.031,ALU,a,res=2,soft=True)
            curve('Secondary',[(x,y1+.016,z-.316) for x,y1,z in pts[4:]],.018,ALLOY,a)
        if sg==1:
            box('Plaque',(1.169,-2.087,.36),(.379,.027,.184),BLACK,.009,a)
            for i,lab in enumerate(['Motion','Plus    Design']):
                type3('Paste-up',lab,(1.016,-2.104,.388-i*.052),[.082,.048][i],emit('Name '+str(i),1.461,.411),'FiraSans-Heavy',a,tracking=.971,align='LEFT')
    box('Apron',(0,-4.183,.036),(13.23,4.432,.074),DARK,.001,ground)
    box('Lip',(0,-1.954,.007),(6.442,.164,.031),BLACK,.002,ground)
    box('Broken chalk',(0,-1.813,.018),(4.934,.025,.009),'Stair nosing',.002,ground)
    section('02    ·    围栏／通道')
    for x in [-5.721,5.764]:
        g=group('Chainlink',(x,1.135,0))
        w,h=3.421,2.429
        rim('Rail',(0,0,h/2),w,h,.036,.019,ALLOY,g)
        wireset=[]
        for d in [-1,1]:
            for i in range(78):
                x0=-w*.5-h+i*.078
                beg=max(0.,-w/2.-x0);end=min(h,w/2.-x0)
                if end-beg<.012:continue
                wireset.append([((x0+beg)*d,0,beg),((x0+end)*d,0,end)])
        wires('Fence mesh','chainlink',wireset,.0022,STEEL,g)
    for j in range(8):
        x=-8.434+j*2.014
        box('Rear wall',(x,4.901,.567),(2.009,.211,1.129),'Stair stone',.007)
        box('Cap',(x,4.719,1.143),(2.011,.23,.049),ALLOY,.007)
    # Second stair, behind the pile
    for j in range(14):
        x=-4.796+j*.257;z=(j+1)*.132
        box('Rear stair',(x,4.221,.071*j),(.347,1.718,z),IRON,.004)
    for i in [-1,1]:
        y=3.594+.583*i
        for d in [0,1]:
            curve('Rail',[(-4.86,y,.684+d*.31),(-1.37,y,2.139+d*.31),(-1.21,y,2.167+d*.31)],.022,ALLOY)
    for x in [-2.077,2.64]:
        g=group('Bike stand',(x,3.117,0))
        rim('Folding post',(0,0,.347),1.147,.687,.106,.022,ALLOY,g)
    for x in [-3.451,3.542]:
        a=pole('Far light pole',(x,5.846,0),4.916,.036)
        rod('Swan neck',(0,0,4.756),(-.422,0,4.951),.028,BLACK,12,a)
        box('Cap',(-.522,0,4.942),(.338,.174,.07),BLACK,.011,a)
        box('Opal',(-.522,0,4.878),(.291,.119,.023),emit('Soft cap',3.426,.411),.008,a)
    return ground
def cycle_signal(near=False):
    section('03    ·    路口灯与方向箭头')
    G.signs=[]
    for s in (-1,1):
        if near and s>0:continue
        x=(-4.241 if s==-1 else 4.912) if not near else -2.512
        g=pole('Left mast' if s<0 else 'Right mast',(x,-1.248 if not near else -1.927,0),5.639 if not near else 5.88,.058)
        for j in range(4):
            cord('Strain relief',(-s*.174,.194,2.23+j*.224),(0,.072,2.461+j*.262),.282,.009,CABLE,g)
        box('Signal controller',(0,-.087,1.84),(.261,.114,.81),ALLOY,.013,g)
        for j in range(12):
            box('Vent',(0,-.161,1.519+j*.058),(.186,.017,.017),BLACK,.002,g)
        for h in [2.571,3.447,4.627,5.471]:torus('Band',(0,0,h),.074,.0132,STEEL,24,g)
        if near:
            dest=.433
            box('Mast arm',(1.47,0,5.192),(3.18,.091,.077),IRON,.008,g)
            curve('Bracket',[(0,0,4.616),(.047,0,4.881),(.226,0,5.046),(1.876,0,5.088),(3.16,0,5.067)],.023,ALLOY,g,soft=True)
            g0=group('Directional signal',(2.804,0,5.209),p=g);g0.scale=(.91,.943,.911)
            plate('Top guard',rounded(1.166,.389,.163,8),.182,BLACK,g0,(0,.012,-.017),b=.016)
            box('Case',(0,.042,-.136),(1.124,.256,.134),BLACK,.031,g0)
            for s0 in [-1,1]:
                cyl('Bolt',(s0*.574,.003,-.043),.044,.07,IRON,12,g0,(0,90,0))
                box('Link',(s0*.494,.009,-.206),(.031,.086,.131),'Carrier',.006,g0)
            for i in range(3):
                x=.337*(i-1);d=group('Lamp '+str(i+1),(x,-.091,0),p=g0)
                cyl('Hood',(0,.0,.0),.151,.234,IRON,44,d,(90,0,0),.008)
                cyl('Glass',(0,-.121,0),.128,.013,GLASS,42,d,(90,0,0),.006)
                torus('Lip',(0,-.136,0),.134,.008,STEEL,36,d,(90,0,0))
                fac=emit('Traffic face '+str(i),.0,.032)
                fr=[874,879,886][i]
                power(fac,(fr-1,.0),(fr,3.466),(fr+1,8.141),(fr+2,5.21))
                traffic_lattice(d,i,fac)
                mm=emit('Optical sleeve '+str(i),.031,.076)
                power(mm,(fr-1,.0),(fr,1.341),(fr+1,1.761),(fr+2,1.134))
                torus('Lit sleeve',(-.011,-.073,.018),.129,.009,mm,52,d,(90,0,0),s=8)
                b=group('Arrow '+str(i+1),(x,-.051,-.421),p=g0)
                box('Case',(0,0,0),(.334,.193,.337),BLACK,.041,b,seg=3)
                rim('Seal',(0,-.099,0),.322,.322,.031,.009,ALLOY,b)
                box('Screen',(0,-.102,0),(.306,.014,.306),GLASS,.006,b)
                ma=emit('Turn signal '+str(i),.024,.023)
                fr=[884,868,867][i]
                power(ma,(fr-1,.0001),(fr,7.123),(fr+5,6.166))
                sym=arrow_bank(b,ma)
                sym.rotation_euler.y=rad(180 if i==0 else -90)
                if i==2:
                    fx('LED shift','mosaic',(.232,-.179,.011),b,w=[(865,.073),(868,.399),(874,.137),(882,.31),(886,.044),(890,.417)],h=.083,step=.038,seed=36,gain=1.82,amount=[(867,.0),(868,.94),(871,.11),(875,.68),(880,.37),(884,.86),(886,.09),(890,.954)])
                    fx('Block dropout','mosaic',(.371,-.131,.061),b,w=.221,h=.083,step=.039,seed=5,gain=1.41,amount=[(868,.0),(870,.78),(874,.12),(881,.34),(887,.366),(890,.847)])
            fx('Lost lock','shred',(0,-.141,-.368),g0,w=.714,h=.331,amount=[(867,.04),(874,.293),(881,.183),(886,.041),(890,.243)],seed=9)
            cord('Tension',(-.174,.027,6.791),(5.317,.162,3.44),.16,.009,BLACK,g)
        else:
            j=group('Outreach',(-s*.242,.0,4.013),rot=(0,0,s*37),p=g)
            box('Arm',(0,0,.173),(.979,.067,.061),ALLOY,.006,j)
            rod('Brace',(.42*s,0,.619),(-.471*s,0,.211),.017,STEEL,10,j)
            case=box('Signal housing',(-s*.254,0,0),(.698,.252,.291),BLACK,.033,j)
            for k in range(3):
                x=-s*.267+(k-1)*.211
                cyl('Lens',(x,-.126,0),.089,.105,GLASS,24,j,(90,0,0),.011)
                torus('Rim',(x,-.181,0),.084,.008,ALLOY,32,j,(90,0,0))
                leds('Dots','full',.134,emit('Routed light',5.271,.41) if k==(s+1) else 'Cast iron',j,(x,-.182,0),resolution=11,roundface=True)
            G.signs.append(j)
            if s<0:
                for k in range(2):
                    o=box('Street sign',(.368,.036,2.963+k*.235),(.943,.039,.184),IRON,.006,g,(0,0,-k*58))
                    type3('Street',['W  21  ST','10  AV'][k],(.368,-.003,2.963+k*.235),.107,'Bone','FiraSans-Bold',g,(90,0,-k*58))
                box('Marker',(.397,0,2.327),(.316,.051,.382),BLACK,.021,g)
                torus('Halo',(.397,-.029,2.327),.117,.012,'Dull',32,g,(90,0,0))
                type3('3','3',(.397,-.045,2.327),.256,'Dull','FiraSans-Heavy',g)
            else:box('Switch',(0,-.17,1.89),(.186,.042,.799),'Dull',.007,g)
    return G.signs

def collection_lights():
    area('Front silver',(-4.139,-3.926,5.767),(-.93,-.456,2.731),58.,1.214,.494)
    area('Steep edge',(.364,.714,6.421),(-.717,.334,3.251),497,.731,.217)
    area('Left edge',(-3.714,1.943,3.547),(-.974,-.486,2.853),256,.191,1.364)
    area('Right edge',(4.525,1.137,5.85),(.519,-.23,2.946),87,.121,2.382)
    area('Strip across handlebars',(-.493,-1.394,5.679),(-.21,-.481,2.319),58,1.291,.116)
    area('Front stripe',(3.327,-3.386,2.743),(-.094,-.479,1.779),21.611,.491,2.774)
def corner_lighting():
    spot('Left stair',(-1.681,-1.297,.534),(-3.811,-1.976,.427),34,41,.039,.673)
    spot('Tight rim right',(3.661,-2.593,1.221),(3.982,-2.004,.365),137,53,.021,.591)
    area('Lower landing',(-1.323,1.434,1.919),(-.367,-.63,.016),29.16,.326,.36)
    area('Low backlight',(-.627,1.613,.716),(-1.231,-.291,.061),4.73,.137,.247)
    spot('Right stairs',(2.831,-2.854,1.313),(3.577,-1.995,.189),156,39,.183,.751)
    area('Step light',(-3.058,1.162,2.623),(-3.571,-2.013,.349),18,.521,.217)
    area('Marquee left',(-5.953,-2.72,4.04),(-5.051,-1.423,3.684),12,.281,.31)
    area('Signal head',(4.471,-2.381,5.982),(4.481,-1.127,4.232),13.57,.191,.591)
def weather(s,mode):
    # Layered rolling fog behind the structure, plus thinner crossing swirls.
    col=board('After the storm','sky',.531,.206,w=.447,h=.587,near=24.33,fall=5.391,hot=.116,cold=.006,spread=.256,height=.317,bokeh=.0012,amount=.736,speed=.542)
    if mode==26:col['near']=17.257;col['hot']=.084
    if mode==27:
        col['near']=15.376;custom(col,'amount',(901,.19),(908,.013),(916,.049),(918,.101))
    for j,(x,y,z,w,h,a) in enumerate([(-2.993,1.841,2.361,1.582,2.194,.288),(.974,2.466,4.654,2.391,2.124,.303),(3.127,2.611,2.383,2.141,2.691,.237),(.141,.29,.192,4.163,.477,.041),(-3.181,1.671,.727,2.541,1.893,.063),(-1.798,2.748,4.673,1.687,2.785,.233),(-3.292,2.31,2.441,.943,1.269,.313)]):
        mist=fx('雾层 • '+str(j),'vapor',(x,y,z),w=w,h=h,seed=773+j*223,speed=.219 if j<4 else .347,spread=.196 if j!=6 else .393,amount=a)
        if mode==26:mist['amount']=a*(.216 if j==6 else .446)
        if mode==27:custom(mist,'amount',(901,a*.176),(909,a*.03),(918,a*.048))
def wide(mode):
    from cycle_wide import build
    build(mode)
def clump():wide(26)
def scan():wide(27)
def street_bikes():wide(28)

def catchlight(n,pos,to,width,height,strength):
    m=emit('Reflection  '+n,strength,.081)
    if hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'
    o=plane(n,pos,width,height,m)
    aim(o,to);o.visible_camera=False;o.visible_shadow=False;o.visible_diffuse=False;o.visible_volume_scatter=False
    return o
def glints():
    # Reflected strips create the fine white contours which define the chrome.
    catchlight('Fly rail',(-.42,-.136,6.433),(-.021,-.172,2.811),4.731,.611,5.4)
    catchlight('Side stripe',(-3.724,.342,3.173),(-.14,.24,2.938),.296,5.61,5.173)
    catchlight('Rear bar',(1.737,3.41,4.18),(-.363,0.,3.11),3.051,.371,2.7)
    catchlight('Right stripe',(4.399,-.461,3.157),(.45,-.207,3.287),.219,3.416,3.1)
    catchlight('Front streak',(-1.761,-3.16,3.874),(-.321,-.602,3.014),3.294,.072,1.77)
    area('Upper left kicker',(-1.957,-1.61,6.084),(-.311,.443,3.718),187,.216,.091)
    area('Thin horizontal',(-3.147,-1.753,3.891),(-.457,.021,3.281),28,.148,1.317)
    spot('Upper carriage',(-2.61,-2.307,5.077),(-.387,-.213,3.993),513,46,.091,.819)
    spot('Rim of rear wheel',(-1.548,-.29,1.713),(-.473,-.311,.391),21,35,.077,.389)
    q=area('Wardrobe rim',(-4.77,-.011,4.667),(-4.86,-1.427,3.79),47,.119,1.421)
    area('Marker on right',(5.34,-.072,3.813),(5,-1.61,4.077),13,.16,1.471)

def silver():
    # Cold overhead sheen, modulated by the actual surface normal and view direction.
    # 'Bounce' in the material node tree controls the silver edge of each metal.
    for name,k in [(RIM,2.681),('Polished spokes',3.831),(BIKE,1.111),('Commuter',.974),('Carrier',1.714),('Burnished paint',1.316),(SILK,1.84),('Bicycle hub',1.767),('Saddle',.396)]:
        m=material(name);nt=m.node_tree;N=nt.nodes.new;L=nt.links.new
        if hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'
        g=N('ShaderNodeNewGeometry');g.location=(-1291,671)
        dot=N('ShaderNodeVectorMath');dot.operation='DOT_PRODUCT';dot.location=(-1021,718);dot.inputs[1].default_value=(-.437,.308,.845)
        L(g.outputs['Normal'],dot.inputs[0])
        ang=N('ShaderNodeLayerWeight');ang.location=(-935,996)
        ang.inputs[0].default_value=.511
        d=N('ShaderNodeMath');d.operation='MULTIPLY';d.inputs[1].default_value=.62;d.location=(-779,681);L(dot.outputs[1],d.inputs[0])
        h=N('ShaderNodeMath');h.operation='MULTIPLY_ADD';h.inputs[1].default_value=.413;h.location=(-606,661);L(ang.outputs['Facing'],h.inputs[0]);L(d.outputs[0],h.inputs[2])
        ramp=N('ShaderNodeMapRange');ramp.location=(-397,718);ramp.inputs['From Min'].default_value=.622;ramp.inputs['From Max'].default_value=.783
        L(h.outputs[0],ramp.inputs[0])
        b=bsdf(m);L(ramp.outputs[0],b.inputs['Emission Color'])
        val=N('ShaderNodeValue');val.location=(-321,941);val.label='Bounce  /  反射条亮度'
        val.outputs[0].default_value=k*2.053;L(val.outputs[0],b.inputs['Emission Strength'])
        if name=='Polished spokes':b.inputs['Metallic'].default_value=.521
    area('Traffic rim R',(4.331,-1.431,5.131),(4.711,-1.141,4.131),49.14,.137,.097)
    area('Traffic rim L',(-4.511,-1.741,5.131),(-4.137,-1.141,4.179),87.368,.164,.143)
    area('Grating light',(-.616,.197,.396),(-.578,-.361,.031),1.631,.407,.036)
    area('Stair shadows',(-1.033,1.414,2.187),(.377,-.619,.0),8.49,.137,.074)

def overpass():
    import cycle_crossing
    cycle_crossing.build()

def crest():
    import cycle_crest
    cycle_crest.build()

def fisheye():
    import cycle_lens
    cycle_lens.build(False)
def fisheye_negative():
    import cycle_lens
    cycle_lens.build(True)

def plaza_at_night():
    section('06   ·   弧形踏步   /   鱼眼前景')
    stairs=bpy.data.objects['左踏步']
    stairs.location.x=-4.346;stairs.location.y=-4.416
    stairs.rotation_euler.z=rad(5.76)
    stairs.scale=(1.339,1.781,.981)
    # Flat upper landing beyond the fifth step.
    for j in stairs.children:
        if j.location.x < -1.511 or j.type=='CURVE':j.hide_render=True
    box('Interchange',(-2.643,.021,.468),(1.893,4.19,.94),'Stair stone',.009,stairs)
    for y in [1.738,-1.782]:
        curve('Handrail',[(-1.655,y,1.357),(-1.461,y,1.35),(-.155,y,.662),(.293,y,.596),(.602,y,.596),(.727,y,.414),(.727,y,.022)],.022,ALU,stairs,res=2,soft=True)
        rod('Edge',(-1.671,y,.937),(-1.671,y,1.367),.021,ALU,10,stairs)
    bpy.data.objects['右踏步'].location=(4.371,2.467,.0)
    bpy.data.objects['Apron'].location.z=-.167
    m=material('Lower landing');t=m.node_tree
    ramp=next(b for b in t.nodes if b.type=='VALTORGB')
    for e in ramp.color_ramp.elements:e.color=rgb(e.color[0]*2.27)
    b=bsdf(m);b.inputs['Metallic'].default_value=.149
    TRIM_FISH=mat('Gap / matte asphalt',.0013,.01,.767,.036,44.,spec=.009)
    # Shadow joints remain independent of the slab texture and lamp animation.
    for j in range(10):
        x=-2.597+j*.941
        box('Expansion joint',(x,-.347,.0047),(.019,7.658,.011),TRIM_FISH,.0008)
        y=-4.505+j*.899
        box('Brake seam',(.96,y,.0047),(8.927,.021,.011),TRIM_FISH,.0008)
    side=spot('Late light on lower landing',(2.121,2.918,3.464),(2.061,1.327,.084),8913.,59.,.032,.697)
    power(side,(814,18523.),(826,12134.),(839,6013.),(845,6381.))
    spot('Far edge of puddle',(1.371,1.967,2.567),(.566,.519,.0),2413,63,.127,.473)
    area('Nosings',(-5.511,-3.967,1.998),(-5.641,-4.173,.564),122,.086,.974)
    area('Rail clips',(-4.137,-2.143,1.671),(-4.512,-1.216,.713),84,.147,.037)
    # Thin pools of reflective metal on the step edges.
    for j in range(6):
        z=(j+1)*.161
        for v in [1.981,1.362,.69,.082,-.437,-1.096,-1.702]:
            box('Joint',(-j*.315,v,z+.002),(.312,.025,.009),ALLOY,.001,stairs)
        box('Wet lip',(-j*.315+.137,.011,z+.001),(.012,4.172,.008),ALU,.002,stairs)
    edge=area('High stair edges',(-2.113,-4.178,1.11),(-4.933,-4.183,.471),324.,2.516,.221)
    power(edge,(814,1331.),(826,1041.),(838,754.),(845,638.))
    p=spot('Left pool',(-.066,.113,3.537),(-3.682,-1.831,.361),3275,43,.037,.543)
    power(p,(814,7981),(828,5571),(839,3997),(845,3573))
    r=spot('Off stair bounce',(1.61,-2.554,3.393),(2.113,2.527,.016),6178,59.,.151,.729)
    power(r,(814,9713.),(822,8176.),(833,6369.),(845,3637.))
    area('Practical left',(-4.711,-4.937,2.293),(-6.76,-6.116,2.172),166.,.176,1.933)
    side=group('Stairwell  /  rear exit',(1.369,2.481,.01),rot=(0,0,4.61))
    for j in range(8):
        z=(j+1)*.141
        box('Step',(0,.23*j,z*.5),(1.44,.224,z),'Stair stone',.007,side)
        box('Step nose',(0,.23*j-.114,z-.009),(1.438,.014,.016),'Stair nosing',.002,side)
    for sgn in [-1,1]:
        rod('Rail',(sgn*.673,-.184,.61),(sgn*.673,1.681,1.631),.024,ALLOY,12,side)
        for t in [0,1]:
            rod('Post',(sgn*.673,-.184+t*1.865,.03+t*.969),(sgn*.673,-.184+t*1.865,.61+t*1.021),.023,ALLOY,12,side)
    spot('Stair kicker',(2.431,1.114,3.14),(1.168,3.071,.571),733.,42.,.047,.681)
    g=group('Exit lights / 楼梯边灯',(.833,3.878,1.426),(0,0,-9.2))
    m=emit('Exit lamps',4.07,.111,.23)
    for j in range(8):
        for k in range(3):
            box('Lamp',(k*.097,0,j*.162),(.047,.065,.071),m,.013,g)
    box('Bracket',(.093,.084,.533),(.344,.081,1.42),BLACK,.017,g)

def traffic_lattice(parent,idx,light):
    """Irises of the three overhead signals. Each circle contains 6 × ring index radial LEDs."""
    section('03    ·    路口灯与方向箭头')
    radius=.112
    verts=[];faces=[]
    for k in range(9):
        N=1 if k==0 else k*6
        for j in range(N):
            an=TAU*(j+.117*k)/N
            x=k*radius*cos(an)/8;z=k*radius*sin(an)/8
            base=len(verts)
            for L in range(9):
                turn=TAU*L/9;verts.append((x+.00471*cos(turn),0,z+.00471*sin(turn)))
            faces.append(tuple(range(base,base+9)))
    p=mesh('Concentric LED rings '+str(idx+1),verts,faces,light,p=parent,pos=(0,-.136,0))
    p['lamps']=len(faces)
    return p

def arrow_bank(parent,material0):
    verts=[];faces=[]
    size=.243;step=size/23
    for j in range(23):
        x=(j-11)*step
        for k in range(23):
            z=(k-11)*step
            line1=x<.051 and abs(z)<=.014
            line2=x+.933*abs(z)<=.134 and x+.933*abs(z)>.093 and abs(z)<.11
            if not (line1 or line2):continue
            a=len(verts)
            for i in range(6):
                theta=TAU*i/6
                verts.append((x+step*.44*cos(theta),0,z+step*.44*sin(theta)))
            faces.append(tuple(range(a,a+6)))
    return mesh('Arrow • 点阵板',verts,faces,material0,p=parent,pos=(0,-.117,.0))
