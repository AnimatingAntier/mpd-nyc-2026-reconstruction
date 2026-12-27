"""Upper signs, lit masts and street wires. Scene 27 retains just the hard
sources and bright returns as the scan falls to black. Each sign has a pivot.
"""
from cycle_landing import *
from cycle_mobile import tension
from cycle_signal import boardmesh

def beacon(name,values,base=.281):
    return iron.gleam(name,values,base,.263,.286)

def meshbox(parent,side):
    sh=side
    g=group('穿孔灯架   /   Perforated casing',(-sh*.159,-.022,-.912 if sh>0 else -.981),(.0,.0,sh*21.5),parent,sz=.116)
    box('Cassette',(.0,.0,.0),(.176,.154,.693),PITCH,.017,g)
    mat0='Central strip '+('E' if side>0 else 'W')
    if side>0:
        beacon(mat0,[(891,.017),(895,.069),(900,.017),(911,.02),(916,.009),(918,.004),(919,3.981),(974,3.318)])
    else:beacon(mat0,.019)
    box('Strip',(-sh*.089,-.071,.0),(.061,.037,.663),mat0,.012,g)
    for j in range(4):
        x=-.074+.05*j
        box('Rib',(x,-.092,.0),(.021,.012,.689),DULL,.0022,g)
    for j in range(16):
        h=j*.0421-.316
        for i in range(3):
            x=-.05+.05*i
            box('Short web',(x,-.089,h),(.051,.011,.021),DULL if j%3!=1 else EDGE,.0016,g)
        for i in range(4):
            x=-.074+.05*i
            cyl('Cross pin',(x,-.098,h),.0054,.0059,PITCH,9,g,(90,0,0))
    for j in range(9):
        box('Locking plate',((j%2)*.039-.028,-.102,.268-j*.064),(.063,.009,.021),GLINT if j%5==2 else DULL,.002,g)
    for sign in [-1.,1.]:
        rod('Lower fastening',(-.072,.052,.293*sign),(.153*sh,.032,.294*sign),.0096,STEEL0,12,g)
    curve('Loop',[(-.056,.0,-.303),(-.049,.0,-.453),(-.047,.0,-.486),
          (.0,.0,-.501),(.083,.0,-.477),(.098,.0,-.435),(.101,.0,-.29)],.0084,GLINT if sh>0 else EDGE,g,soft=True)
    return g

def pole(truck,side):
    p=V(A.PIVOTS['postRight' if side>0 else 'postLeft'])
    x,y,z=(5.986,-.653,2.874) if side>0 else (-4.526,-.719,2.912)
    z0=1.021
    g=group('路灯主轴   /   Mast',(x,y,z),(.0,-.633 if side>0 else 1.386,.0),truck,sz=.171)
    lathe('铸铁杆   /   Tapered column',(.0,.0,.0),[(.079,z0-z),(.079,z0-z+.137),(.068,z0-z+.147),
         (.063,-1.32),(.063,-1.28),(.051,-.413),(.046,1.161),(.036,1.93)],PITCH,32,g)
    for i,h in enumerate([-1.73,-1.44,-1.272,-.733,-.247,.131,.287,.841,1.319,1.574,1.841,1.921]):
        r=.047 if i>5 else .066
        cyl('Taper collar',(.0,.0,h),r,.019,EDGE,29,g,b=.003)
        torus('Lip',(.0,.0,h+.006),r,.0027,STEEL0,29,g,s=7)
        for j in [-1.,1.]:
            cyl('Locking screw',(0.,j*r,h),.0094,.011,STEEL0,6,g,(90.,0.,0.))
    for i in range(3):
        z1=-1.645+i*.816
        rod('Back edge',(-.048,-.029,z1),(-.046,-.029,z1+.806),.0059,BRITE if side>0 and i in [1,2] else GLINT,11,g)
    rod('High catch',(-.041,-.023,.837),(-.028,-.026,1.756),.0041,GLINT,10,g)
    if side<0:
        for j in [-.212,-.088,.063]:
            rod('Conduit',(j,.008,-1.763),(j,.008,1.051),.0114,EDGE,12,g)
            rod('Flaring ridge',(j-.008,-.002,-.591),(j-.008,-.002,.289),.0081,BRITE,10,g)
            curve('Neck',[(j,.008,.987),(j,.009,1.273),(j*.914,.01,1.389),(.0,.0,1.421)],.0084,MID0,g,soft=True)
        for j in range(4):
            z1=-1.417+j*.597
            rod('Pipe clamp',(-.237,-.018,z1),(.069,-.018,z1+.042),.0075,STEEL0,12,g)
    else:
        rod('Side conduit',(.189,.031,-1.31),(.209,.031,1.113),.0133,EDGE,13,g)
        rod('Worn edge',(.177,.024,-.824),(.199,.024,.981),.0043,GLINT,10,g)
        for h in [-1.334,-.487,.841]:
            rod('Link',(.0,.021,h),(.203,.022,h),.0088,STEEL0,10,g)
    for j in range(3):
        t=-.043+.063*j
        curve('Slack wire',[(.0,t,1.874),(.041*side,t,1.644),(.142*side,t,1.371),
               (.18*side,t,1.114),(.109*side,t,.843),(.036*side,t,.986),(.0,t,1.447)],.0051,EDGE,g,soft=True)
    if side<0:
        for xoff,z1 in [(-.049,.08),(.042,-.686),(.061,-1.329)]:
            rod('Chrome stripe',(xoff,-.041,z1),(xoff,-.041,z1+.519),.0048,GLINT,12,g)
        t=group('Lower switch box',(-.074,.014,-1.696),p=g)
        box('Junction box',(.0,.0,.0),(.276,.13,.259),EDGE,.017,t)
        rod('Panel edge',(-.138,-.065,-.125),(.136,-.065,-.125),.0042,GLINT,10,t)
        area('Entry switch plate',(-.858,-.673,-.434),(-.149,-.05,-.881),2.819,.072,.23,g)
        area('West head catch',(.331,-.842,1.82),(.454,.0,1.309),3.246,.137,.097,g)
    else:
        area('East trim',(-.484,-.479,-.496),(-.074,.0,-.831),1.79,.137,.397,g)
    meshbox(g,side)
    return g

MID0=STEEL0

def bollard(parent):
    # Recessed electronic symbol below the two one-way plates. Each state is
    # a different set of wires with its own radiance and switching cue.
    target=group('信息灯   /   Changeable sign',A.PIVOTS['postLeft'],(.0,5.4,-6.7),parent,sz=.113)
    back=beacon('Route indicator',[(891,.001),(905,.001),(911,.051),(913,.878),(919,1.573),(943,1.348),(974,1.385)])
    box('Steel',(.0,.0,.0),(.241,.062,.299),PITCH,.013,target)
    box('Lit glass',(.0,-.036,.0),(.236,.011,.271),back,.002,target)
    cyl('Glass disc',(.0,-.043,.0),.103,.008,DULL,52,target,(90,0,0))
    box('Cap',(.084,-.049,-.057),(.039,.011,.041),DULL,.006,target)
    c1=beacon('C arrow',[(891,.0),(910,.013),(913,1.31),(938.49,1.033),(938.51,.0),(974,.0)],.024)
    c2=beacon('Crossing 8',[(891,.0),(938.49,.0),(938.51,1.193),(945,1.38),(974,1.311)],.024)
    curve('Round arrow',[(.029,-.055,.063),(-.003,-.055,.063),(-.069,-.055,.0),
            (-.003,-.055,-.063),(.03,-.055,-.061),(-.005,-.055,.0),(.029,-.055,.063)],.009,c1,target,cyclic=True)
    for j in [-1.,1.]:
        rim('8',(.0,-.058,.034*j),.117,.062,.027,.0127,c2,target,N=8)
    for j,q in enumerate([(891,.038),(911,.049),(916,1.),(974,1.)]):scale(target,q)
    return target

def directions(parent,pole0):
    truck=move('upperPlate','指路牌位移   /   Street blades',parent)
    g=group('指向板   /   ONE WAY',A.PIVOTS['upperPlate'],(.0,.0,-6.),truck,sz=.171)
    m=beacon('Street blade stroke',[(891,3.985),(899,4.539),(902,.019),(918,.0017),(919,.0007),(974,.0006)])
    box('Way blade',(.0,.0,.0),(.62,.028,.121),PITCH,.011,g)
    box('One way',(-.199,.011,.159),(.574,.031,.171),MATTE,.011,g)
    rim('Frame',(-.195,-.011,.16),.541,.146,.013,.0031,EDGE,g)
    plate('Arrow',[(-.178,-.033),(.081,-.033),(.081,-.063),(.163,.0),(.081,.063),(.081,.033),(-.178,.033)],
          .007,MATTE,g,(-.171,-.015,.157))
    type3('Way name','5  AVENUE',(.018,-.047,.0), .088,'Ink','FiraSans-Bold',g,tracking=1.2)
    box('End',(-.036,-.024,.0),(.279,.013,.123),m,.006,g)
    for i,h in enumerate([.0,.158]):
        anchor=group('Blade mount',(-.193,.02,h),p=g,sz=.046)
        tension('Plate strut',pole0,(0.,.041,.234+h),anchor,.009,EDGE,.231)
    for k,v in [(891,(4.,-9.,9.19)),(900,(.0,-3.47,10.)),(907,(.0,-.87,-.3)),(922,(.0,.0,-5.2)),(974,(.0,.0,-6.))]:
        rotate(g,(k,v))
    g.scale=(.892,)*3
    return truck

def cap_mount(mast,target,side):
    link=group('横臂主轴   /   Boom',(.0,.0,.0),p=mast,sz=.107)
    for i,(z,u,d) in enumerate([(1.829,.139,.0),(1.622,.066,.042),(1.919,.214,-.011)]):
        joint=group('Front anchor',(.146*side,.036,u),p=target,sz=.031)
        pivot=(-.076*side,d,z)
        cyl('Clamp',(.0,.0,z),.052,.04,EDGE,24,link,b=.009)
        rod('Bracket',(.0,.0,z),pivot,.012,STEEL0,14,link)
        tension('灯臂   /   Cross member',link,pivot,joint,.0122 if i<2 else .0036,EDGE if i<2 else GLINT,.786)
        if i<2:
            q=group('Edge',(.146*side,.03,u+.008),p=target,sz=.029)
            tension('Worn edge',link,(-.076*side,d-.006,z+.009),q,.005,BRITE if i==0 else GLINT,.791)
    rod('Strap',(.146*side,.031,-.057),(.146*side,.031,.218),.0068,STEEL0,14,target)

def left_lamps(parent,mast):
    truck=move('upperLeft','路口灯头   /   Turning signals',parent)
    full=group('西侧信号架   /   Signals W',A.PIVOTS['upperLeft'],(.0,.0,.0),truck,sz=.117)
    cap_mount(mast,full,-1.)
    g=group('束光灯   /   Turntable',p=full,sz=.113)
    g.scale=(1.187,1.08,1.138)
    for k,an in [(891,(5.,3.,1.)),(911,(3.,-4.,7.4)),(919,(4.,-.4,9.1)),(923,(-6.,4.,28.4)),
                 (928,(-11.,9.,58.7)),(934,(-13.,9.,77.24)),(942,(-19.,10.,83.44)),(974,(-23.,12.,91.7))]:
        rotate(g,(k,an))
    interpolation(g,'LINEAR')
    stop=beacon('Signal cluster',[(891,.01),(899,.03),(901,.993),(905,2.411),(917,2.43),(920,1.794),(924,.556),(928,.19),(937,.094),(974,.056)])
    arrow=beacon('Direction cluster',[(891,.09),(901,.613),(912,1.226),(919,1.271),(924,.456),(931,.061),(974,.064)])
    for i in range(4):
        a=group('细筒   /   Unit %d'%(i+1),((i-1.5)*.083,.0,.03+(.039 if i==1 else -.024 if i==2 else .0)),p=g,sz=.044)
        box('Upper casing',(.0,.0,.014),(.077,.141,.144),PITCH,.014,a)
        cyl('Glass',(.0,-.064,.017),.0294,.028,stop,24,a,(90,0,0),.002)
        torus('Hood rim',(.0,-.078,.018),.0374,.0043,STEEL0,22,a,(90.,0.,0.),7)
        box('Panel',(.0,.0,-.099),(.077,.154,.104),PITCH,.007,a)
        curve('Arrow',[(.014,-.079,-.093),(-.017,-.079,-.071),(-.017,-.079,-.124)],.0051,arrow,a)
        for q in [-.104,.0,.05]:
            box('Lip',(.0,-.033,q+.042),(.081,.164,.006),EDGE,.002,a)
    rod('Strip',(-.223,-.016,.159),(.211,-.016,.159),.0117,TUBE,11,g)
    rod('Cold line',(-.186,-.023,-.131),(.186,-.023,-.131),.0064,GLINT,11,g)
    for i in [-1.,1.]:
        rod('Hot diagonal',(i*.163,-.093,.089),(i*.163,-.093,-.124),.0046,GLINT,11,g)
    box('Clamp',(-.123,.0,.153),(.063,.217,.041),TUBE,.009,g)
    spring=group('Joint',(.0,.017,.028),p=full,sz=.041)
    curve('Harness',[(-.213,.037,.167),(-.164,.093,.297),(-.136,.022,.241),(.014,.053,.019)],.01,STEEL0,spring,soft=True)
    return full

def right_lamps(parent,mast):
    truck=move('upperRight','东侧灯头   /   Western target',parent)
    g=group('东侧信号架  /  Signals E',V(A.PIVOTS['upperRight'])+V((.045,.0,.0)),(.0,-23.,-13.),truck,sz=.11)
    cap_mount(mast,g,1.)
    for k,a in [(891,(-3.,-6.,13.9)),(905,(-3.,-8.,7.8)),(919,(-9.,-19.1,-11.3)),
                (943,(-12.,-23.,-27.6)),(974,(-13.,-21.1,-25.9))]:rotate(g,(k,a))
    m=beacon('三角灯  /  Direction signs',[(891,.001),(900,.009),(910,.033),(918,.05),(919,.668),(926,.741),(974,.802)])
    for i in range(3):
        a=group('Matrix %d'%(i+1),((i-1)*.097,.0,.0),p=g,sz=.056)
        box('Case',(.0,.01,.0),(.092,.124,.157),PITCH,.007,a)
        box('Window',(.0,-.054,.0),(.079,.009,.137),DULL,.004,a)
        coords=[(.0061*(x-6)+.0031*abs(y-9),.0069*(y-9))for y in range(19)for x in range(1,9)]
        boardmesh('Chevrons',a,coords,.00282,m,-.063,8)
        rim('Lip',(.0,-.053,.0),.081,.132,.008,.003,EDGE,a)
    for y,z,r in [(.013,.126,.007),(.014,.164,.008),(.0,-.084,.006)]:
        rod('Spar',(-.233,y,z),(.264,y,z),r,EDGE,13,g)
        rod('Rim',(-.206,y-r,z),(.249,y-r,z),.0027,GLINT,10,g)
    rod('Brace line',(-.244,-.003,.198),(.276,.0,.198),.0032,GLINT,10,g)
    joint=group('Tension cable',(-.221,.006,.193),p=g,sz=.037)
    tension('Aerial stay',mast,(-.013,.021,1.978),joint,.0034,GLINT,.984)
    return g

def distant(street,key):
    ctrl=move(key,'远光   /   '+key,street)
    g=group('灯带   /   Strip',A.PIVOTS[key],p=ctrl,sz=.11)
    right='Right' in key
    m=beacon('灯箱散射   /   '+key,3.472 if right else 2.181)
    w=.515 if right else .355
    box('Edge',(.0,.0,.0),(w,.108,.019),MILK,.008,g)
    for i in range(13):
        x=(i-6)*w/13
        box('Glass tile',(x,-.066,0.),(w/13*.96,.041,.026+random.random()*.0187),m,.004,g)
    passes.pair(g,.0,.91);passes.slash(g,1.64)
    return g
def build(street):
    output={}
    for side in [-1,1]:
        tag='Left' if side<0 else 'Right'
        section('26    ·    西侧灯柱  /  West' if side<0 else '27    ·    东侧灯柱  /  East')
        truck=move('post'+tag,'灯柱  /   '+tag,street)
        body=pole(truck,side)
        if side<0:
            low=bollard(truck)
            directions(truck,body)
            ctrl=left_lamps(truck,body)
        else:ctrl=right_lamps(truck,body)
        passes.pair(truck,.0,.981);passes.slash(truck,.752)
        passes.slash(ctrl,1.362)
        if side<0:passes.slash(low,1.151)
        output['signal'+tag]=ctrl
        output['strip'+tag]=distant(street,'light'+tag)
    return output
