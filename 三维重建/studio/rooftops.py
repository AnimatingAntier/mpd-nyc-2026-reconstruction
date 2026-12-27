"""39 and 40   /   Reservoirs, receiver dish and flying street covers.
The same set of parts is dressed for two different camera angles.
The global sky, aerial scattering, steam sources and UI remain 3D controls.
"""
from corona import *
from city import drain
from mathutils import Quaternion
TAR='Bitumen';TIMBER='Wet cedar';STONE='Spalled stone';CAP='Sealed zinc';CAST='Gray boiler plate'
def roof_materials():
    metal()
    mat(TAR,.038,.279,.456,.71,15.,grain=.939)
    mat(STONE,.091,.296,.434,.794,11.,grain=.976)
    mat(CAP,.264,.707,.31,.077,29.,grain=.497)
    mat(CAST,.133,.656,.34,.147,26.,grain=.517)
    mat('Stucco',.164,.191,.561,.367,14.,grain=.938)
    mat('Terra',.097,.057,.637,.311,9.,grain=.697)
    mat('Vanished',.093,.31,.349,.166,21.,grain=.754)
    mat('Salt',.396,.31,.631,.218,13.,grain=.736)
    mat('Weathered brass',.279,.794,.224,.061,37.,grain=.623)
    mat('Radome',.108,.517,.39,.219,25.,grain=.792)
    mat('Stamped',.136,.749,.211,.127,43.,grain=.49)
    mat('Grid',.281,.739,.326,.066,79.,grain=.727)
    mat('Aperture',.004,.041,.613,.067,21.)
    for i in range(4):
        m=mat(TIMBER+str(i),[.113,.13,.123,.133][i],.563,.371,.718,12.3,grain=.954)
        t=m.node_tree;L=t.links.new;no=t.nodes
        tc=next(o for o in no if o.type=='TEX_COORD')
        vec=no.new('ShaderNodeVectorMath');vec.operation='MULTIPLY';vec.location=(-1055,-436)
        vec.inputs[1].default_value=(1.143,1.143,.697)
        L(tc.outputs['Object'],vec.inputs[0])
        noise=next(o for o in no if o.type=='TEX_NOISE')
        L(vec.outputs[0],noise.inputs[0])
        bsdf(m).inputs['Coat Weight'].default_value=.103
        bsdf(m).inputs['Coat Roughness'].default_value=.267
    # Tight pore scale in addition to the broad wet finish. Uneven patches break the wall reflections.
    for surface in [TIMBER+str(i) for i in range(4)]+[TAR,STONE]:
        m=material(surface);t=m.node_tree;no=t.nodes;L=t.links.new
        tc=next(o for o in no if o.type=='TEX_COORD')
        bump=next(o for o in no if o.type=='BUMP')
        bump.inputs['Strength'].default_value=.637
        fine=no.new('ShaderNodeTexNoise');fine.location=(-857,-783)
        fine.inputs['Detail'].default_value=3.37;fine.inputs['Scale'].default_value=57.7
        L(tc.outputs['Object'],fine.inputs[0])
        rough=no.new('ShaderNodeBump');rough.location=(-437,-723)
        rough.inputs['Distance'].default_value=.0147;rough.inputs['Strength'].default_value=.513
        L(fine.outputs[0],rough.inputs['Height']);L(rough.outputs[0],bump.inputs['Normal'])
        tint=next(o for o in no if o.type=='VALTORGB')
        tint.color_ramp.elements[0].position=.361
        tint.color_ramp.elements[1].position=.638
    for lab,v in [('Pilot',.571),('Cover light',5.73),('Neon bar',4.841),('Receiver',.236)]:
        em=emit(lab,v,.116,.271,.584)
        if hasattr(em.cycles,'emission_sampling'):em.cycles.emission_sampling='NONE'
def ladder(p,pos,height,cage=False,angle=0,width=.641,reach=.291):
    o=group(('Safety cage' if cage else 'Inspection ladder'),pos,(0,0,angle),p)
    a=width*.5
    for sign in [-1,1]:
        x=a*sign
        pts=[(x,-reach,-height),(x,-reach,-.53),(x,-reach,.23),(x,-reach*.933,.337),(x,-reach*.68,.407),(x,-.017,.413),(x,.137,.381),(x,.182,.296),(x,.182,.071)]
        curve('Rail',pts,.026,ALLOY,o,soft=True)
        for z in np.arange(-height+.13,-.117,1.361):
            rod('Standoff',(x,-reach,z),(x,.016,z),.017,CASE,11,o)
            box('Anchor',(x,.012,z),(.124,.041,.151),CASE,.014,o)
    for j,z in enumerate(np.arange(-.066,-height,-.291)):
        rod('Rung',(-a,-reach,z),(a,-reach,z),.021,CAP,11,o)
        if cage and j%4==0:
            loop=[(width*.723*cos(pi*k/18),-reach-.638*sin(pi*k/18),z) for k in range(19)]
            curve('Hoop',loop,.014,CASE,o)
    if cage:
        for i in range(6):
            a=pi*i/5.;x=width*.723*cos(a);y=-reach-.638*sin(a)
            rod('Safety rail',(x,y,-height+.173),(x,y,-.066),.012,ALLOY,9,o)
    return o
def elbow(n,points,r,parent,m=CAST):
    line=curve(n,points,r,m,parent,res=3,soft=True)
    return line
def tower_frame(p,pos,yaw,width,depth,height):
    o=group('Riveted support',pos,(0,0,yaw),p)
    for i in [-1,1]:
        for j in [-1,1]:
            x=i*width*.5;y=j*depth*.5
            box('Column',(x,y,-height*.5),(.174,.174,height),IRON,.013,o)
            box('Bearing',(x,y,-.221),(.313,.291,.441),CAST,.017,o)
            box('Shoe',(x,y,-height+.086),(.541,.461,.177),CAST,.019,o)
            for xx in [-1,1]:
                for z in [-.091,-.323]:
                    cyl('Rivet',(x+.106*xx,y+.159*j,z),.032,.043,ALLOY,8,o,(90,0,0))
            beam('Gusset',(x,y,-1.016),(x-.917*i,y,-.217),.103,.091,CAST,.006,o)
            beam('Gusset',(x,y,-.914),(x,y-.817*j,-.217),.103,.091,CAST,.006,o)
        for k in (0,1):
            b=group('Frame',p=o,rot=(0,0,90*k))
            w,h=(width,depth) if not k else (depth,width)
            for z in [-.164,-.647,-height+.411]:
                size=.261 if z>-.331 else .113
                box('I Beam',(0,i*h*.5,z),(w+.317,.119,size),CAST,.007,b)
                box('Rolled flange',(0,i*h*.5,z+size*.5),(w+.374,.247,.047),ZINC,.004,b)
            if height>1.8:
                for j in [-1,1]:
                    beam('Diagonal',(-w*.5,i*h*.5+.067*j,-.56 if j==1 else -height+.31),(w*.5,i*h*.5+.067*j,-height+.31 if j==1 else -.56),.087,.061,IRON,.004,b)
    for i in range(-3,4):box('Grating',(0,i*depth/6,.011),(width+.471,.194,.091),IRON,.005,o)
    return o
def tank(n,pos,r,h,leg,turn=0,cage=True,pipe_yaw=41.,cap=.63,small=False):
    # Origin on the roof eave, not at the ground. A diameter change keeps all hoops concentric.
    tank=group(n,pos,(0,0,0),sz=.267)
    tank['radius_m']=r;tank['wall_height_m']=h
    cyl('Barrel',(0,0,-h*.5),r-.037,h,CAST,72,tank)
    count=64 if not small else 48
    for j in range(count):
        a=TAU*j/count
        mid=group('Stave %02d'%(j+1),(r*sin(a),-r*cos(a),0.),(0,0,360.*j/count),tank,sz=.054)
        box('Wet boards',(0,0,-.5*h),(2*r*tan(pi/count)-.007,.069,h-.026),TIMBER+str((j*31+j//3)%4),.0043,mid)
        if j%4==0:
            box('Spline',(.057,0,-.5*h),(.021,.081,h-.11),CAST,.002,mid)
    for k,d in enumerate([.013,.159,.318,.537,.631,.749,.843,.909,.957,.991]):
        rr=.027 if k<3 else .029
        if k in [0,4,7,9]:rr=.041
        z=-h*d
        torus('Steel hoop %02d'%k,(0,0,z),r+.034,rr,CAP,80,tank,s=8)
        if k in [3,5,7]:
            cyl('Band',(0,0,z-.014),r+.044,.081,CAST,76,tank,b=.003)
        for side in [-1,1]:
            t=group('Clasp',(0,0,z),(0,0,31.17*side+k*1.71),tank,sz=.04)
            box('Coupler',(0,-r-.051,0),(.174,.041,.067),CASE,.004,t)
            for a in [-.053,.053]:cyl('Nut',(a,-r-.079,0),.019,.031,ALU,7,t,(90,0,0))
    lathe('Roof',(0,0,0),[(r-.031,-.083),(r+.231,-.071),(r+.247,-.051),(r+.251,-.011),(r+.117,.031),(.253,cap),(.16,cap+.013)],CAP,83,tank)
    cyl('Collar',(0,0,cap+.129),.186,.283,CAST,19,tank,b=.009)
    cyl('Top',(0,0,cap+.279),.226,.036,CASE,21,tank,b=.008)
    for i in range(16):
        a=TAU*i/16
        rod('Seam',(.213*sin(a),-.213*cos(a),cap),((r+.167)*sin(a),-(r+.167)*cos(a),.009),.011,ALLOY,7,tank)
    # Two separate downpipes enter the head of the cylinder.
    for j,a in enumerate([pipe_yaw,pipe_yaw-73.41]):
        q=group('Service line '+str(j+1),(0,0,0),(0,0,a),tank)
        x=-r-.297;z=-.433-j*.31
        elbow('Riser',[(0,x,-h-leg+.466),(0,x,-h-.471),(0,x,z-.261),(0,x+.017,z-.073),(0,x+.086,z-.017),(0,x+.167,z),(0,-r+.031,z)],.066 if j==0 else .047,q,CAP)
        for zz in np.arange(-h-leg+.674,z,1.81):
            cyl('Joint',(0,x,zz),.081,.117,ALLOY,17,q,b=.006)
            if zz>-h:rod('Brace',(0,x+.016,zz),(0,-r,zz),.02,CASE,12,q)
        cyl('Union',(0,-r-.061,z),.114,.067,EDGE,16,q,(90,0,0),.004)
    if cage:ladder(tank,(-r-.043,0,-.381),h+.271,True,-90,.511,.161)
    tower_frame(tank,(0,0,-h-.042),turn,r*1.601,r*1.477,leg)
    return tank

def dish(pos,poses,size=1.,h=2.31,top=5.21,tilt=17.,angles0=(19.,-21.),p=None):
    pole=group('接收天线   /   mast',pos,p=p)
    cyl('Foundation',(0,0,.189),.137,.379,CASE,21,pole,b=.011)
    cyl('Pole',(0,0,top*.5),.0371,top,STEEL,16,pole)
    for j in [-1,1]:
        beam('Stay',(j*.463,0,0),(.0,0,.811),.046,.061,CASE,.005,pole)
        beam('Stay',(0,j*.347,.0),(.0,0,.611),.041,.043,IRON,.005,pole)
    for z in [.624,.967,1.046,1.661,h,h+.281,top-.227]:
        cyl('Bearing',(0,0,z),.061,.066,CASE,19,pole,b=.0041)
    for i in range(5):
        z=top-i*.483
        rod('Mast crossbar',(0,0,z),(.716,.0,z),.0147,EDGE,8,pole)
        rod('Sleeve',(.266,-.161,z-.17),(.619,.071,z+.17),.008,ALLOY,7,pole)
    pivot=group('Dish · 独立偏航',(0,0,h),(0,0,0),pole)
    for f,yaw in poses:rotate(pivot,(f,(0.,0.,yaw)))
    rod('Feed arm',(0,-.044,0),(0,-.311,.104),.041,ZINC,15,pivot)
    box('Drive',(0,-.083,-.056),(.217,.241,.179),ALLOY,.011,pivot)
    hoop=group('Elevation',(0,-.297,0),(90.-tilt,0,0),pivot,sz=.116)
    hoop.scale=(size,size,size)
    profile=[]
    for j in range(18):
        r=.811*j/17.+.001;profile.append((r,r*r*.263))
    lathe('Reflector',(0,0,0),profile+[(r,h-.018) for r,h in profile[::-1]],'Radome',68,hoop)
    torus('Rim',(0,0,.173),.815,.021,'Salt',67,hoop)
    torus('Lip',(0,0,.14),.809,.017,CAP,67,hoop)
    for a in [-1,1]:
        rod('Reflector brace',(a*.443,-.619,.151),(.0,-.296,.791),.014,CASE,11,hoop)
        for b in [-1,1]:
            cyl('Fastener',(a*.103,b*.089,.019),.014,.043,IRON,9,hoop)
    rod('LNB',(0,-.311,.74),(0,-.308,.863),.043,CAP,16,hoop)
    box('Converter',(0,.0,1.291),(.143,.176,.433),IRON,.013,pole)
    for i in range(3):box('Jack',(.047,-.09,1.219+.067*i),(.047,.019,.031),'Receiver',.0021,pole)
    return pole,pivot

def block(n,corner,w,h,d,yaw,mat0=STONE,over=.121,parapet=True):
    # Origin = the leftmost point of the front edge.
    o=group(n,corner,(0,0,yaw),sz=.433)
    box('Walls',(.5*w,.5*d,-.5*h),(w,d,h),mat0,.021,o)
    box('Edge',(.5*w,.5*d,-.064),(w+over,d+over,.16),CAST,.0171,o)
    if parapet:
        for i in [0,d]:
            box('Parapet',(.5*w,i,.161),(w,.206,.457),mat0,.011,o)
            box('Cap',(.5*w,i,.399),(w,.241,.047),CAP,.006,o)
        for i in [0,w]:
            box('Parapet',(i,.5*d,.161),(.196,d,.451),mat0,.011,o)
            box('Cap',(i,.5*d,.397),(.226,d,.046),CAP,.007,o)
    for x in np.arange(1.631,w,.924):
        box('Panel joint',(x,-.001,-.5*h),(.011,.013,h-.26),TAR,.002,o)
    return o
def vent(p,pos,angle,w,h,period=.193,mesh=False):
    b=group('Louvre',pos,(0,0,angle),p)
    box('Opening',(0,0,0),(w,.081,h),'Aperture',.011,b)
    for z in np.arange(-.5*h+period*.37,h*.5,period):
        box('Fin',(0,-.084,z),(w+.019,.153,min(.047,period*.24)),CAST,.004,b,(29,0,0))
    if mesh:
        for x in np.arange(-.5*w,w*.5,.214):
            box('Stile',(x,-.173,0),(.023,.036,h),CAP,.0021,b)
    for sign in [-1,1]:
        box('Top sill',(0,-.097,.5*h*sign),(w+.081,.163,.067),ALLOY,.008,b)
        box('Frame',(w*.5*sign,-.086,0),(.047,.144,h),ALLOY,.004,b)
    return b
def fan(p,pos,r,turn=0):
    o=group('Fan ring',pos,(0,0,turn),p)
    cyl('Vent',(0,0,0),r,.113,BLACK,52,o,(90,0,0),.017)
    torus('Rim',(0,-.071,0),r,.044,ZINC,60,o,(90,0,0))
    for i in range(7):torus('Safety grid',(0,-.161,0),r*(.23+i*.113),.014,CAP,48,o,(90,0,0),s=6)
    for i in range(8):
        a=TAU*i/8
        rod('Spider',(0,-.166,0),(r*cos(a),-.166,r*sin(a)),.016,CAP,8,o)
    hub=group('Rotor',(0,-.091,0),p=o)
    rotate(hub,(G.lo-2,(0,0,0)),(G.hi+2,(0,(G.hi-G.lo+4)*39.,0)))
    for i in range(5):
        leaf=group('Blade pivot',(0,0,0),(0,i*72.,0),hub,sz=.067)
        plate('Blade',[(.01*r,-.04*r),(.62*r,-.381*r),(.91*r,-.141*r),(.86*r,.163*r),(.111*r,.047*r)],.019,CAST,leaf,(0,0,0),rot=(11,0,0),b=.007)
    cyl('Hub',(0,-.171,0),.14*r,.041,EDGE,22,o,(90,0,0),.014)
    return o
def condenser(pos,angle,w,d,high=True):
    b=block('Compressor',pos,w,8.141,d,angle,'Vanished',.041,False)
    vent(b,(w*.5,-.04,-.961),0,w*.93,1.641,.241,True)
    box('Back trim',(w+.043,.5*d,-1.136),(.093,d,2.271),CAP,.019,b)
    for i in [-1,1]:
        fan(b,(w+.133,d*(.5+i*.239),-1.281),min(.774,d*.21),90)
        box('Brace',(w*.5,-.081,-1.032+.997*i),(w,.19,.111),CAST,.006,b)
    vent(b,(w+.113,d*.49,-.214),90,d*.937,.311,.076)
    for i in range(11):
        box('Rib',(w+.086,d*(i+.5)/11,-4.041),(.171,.111,3.781),CASE,.011,b)
    box('Control',(w+.184,d*.734,-3.66),(.211,.914,1.871),CAST,.014,b)
    for j in [-1,1]:
        elbow('Drain',[(.241+j*.093,-.111,-.73),(.041,-.216,-.715),(-.181,-.311,-.891),(-.207,-.317,-1.371),(-.207,-.317,-6.119)],.034,b,STEEL)
    # Return duct extruded along a smooth right angle, with independent bands.
    duct=group('Discharge',(w+.047,d*.21,-2.813),(0,0,90),b)
    half=.461;size=.364
    for i in range(9):
        a=i*pi/18.;x=.516*sin(a);z=-.516*(1.-cos(a))
        box('Quarter bend',(0,-x,z),(2*half,.157,2*size),CAST,.019,duct,(math.degrees(a),0,0))
    box('Lower intake',(0,-.533,-1.944),(2*half,2*size,3.19),'Vanished',.027,duct)
    for i in range(5):box('Collar',(0,-.533,-.671-i*.666),(.971,.771,.047),CASE,.007,duct)
    return b
def chimneys(pos,angle):
    p=block('Skylight',pos,7.641,3.671,4.113,angle,TAR,.11,False)
    for j in range(8):
        for k in range(16):
            x=.11+.526*k-.269*(j%2)
            box('Brick',(x,-.011,-.213-j*.227),(.51,.116,.213),'Terra',.017,p)
        for k in range(8):
            y=.294+.526*k-.269*(j%2)
            box('Brick',(7.643,y,-.213-j*.227),(.114,.517,.211),'Terra',.013,p)
    box('Header',(3.819,2.014,.141),(7.761,4.273,.281),TAR,.021,p)
    o=group('Skylight prism',(3.111,1.687,.274),p=p)
    for i in [-1,1]:
        box('Glass',(0,i*.617,.513),(5.441,1.621,.061),GLASS,.007,o,(-i*39.31,0,0))
        for j in range(8):
            x=(j/7-.5)*5.47
            beam('Frame',(x,1.267*i,.0),(x,0,1.071),.089,.094,CAP,.009,o)
    for i in [-1,1]:
        box('Frame',(0,1.271*i,0),(5.611,.143,.11),ZINC,.008,o)
        box('Frame',(i*2.713,0,.0),(.173,2.837,.131),ZINC,.008,o)
        beam('Stroke',(i*2.732,0,1.086),(i*2.732,0,.0),.091,.093,ZINC,.006,o)
    box('Ridge',(0,0,1.071),(5.617,.189,.141),CASE,.011,o)
    for j in range(2):
        q=group('Exhaust '+str(j+1),(-1.84+.996*j,.041,1.071),p=o)
        r=.237+.136*j;h=.827+.367*j
        cyl('Exhaust',(0,0,.5*h),r,h,CAST,32,q,b=.004)
        for i in [-1,1]:box('Cowl support',(i*r,0,h+.123),(.067,.099,.334),CASE,.003,q)
        cyl('Cowl',(0,0,h+.277),r*1.4,.093,CASE,28,q,b=.011)
        lathe('Cover',(0,0,h+.287),[(r*1.41,0.),(.11,.126),(.011,.144)],CAST,28,q)
        torus('Rib',(0,0,h),r+.021,.027,ALLOY,21,q)
    return p
def outlets(corner,width,angle,inside,pipe_pos,high=.617):
    t=V((cos(rad(angle)),sin(rad(angle)),0))
    o=block('前景女儿墙',V(corner)-width*t,width,5.61,2.147,angle,TAR,.069,False)
    for i in [-.177,-.291]:
        elbow('Rim line',[(.0,-.087,i),(width-.413,-.084,i),(width-.071,-.091,i-.039),(width+.037,.11,i),(width+.049,2.231,i)],.029,o,IRON)
    for j in range(3):
        x=width*.871+.267*j
        elbow('Clasp',[(x,-.106,-3.87),(x,-.106,-.361),(x,-.073,.031),(x,.217,.116),(x,.411,-.011),(x,.423,-.619)],.0261,o,STEEL)
    # Two independent outlets, one sealed with a thick black elbow.
    a=group('Drainage',pipe_pos,(0,0,22.3 if G.lo==1301 else -18.4))
    elbow('U trap',[(0,0,-1.131),(0,0,-.41),(0,.0,-.067),(.04,.0,0.),(.117,.0,.023),(.471,0,.021),(.547,0,-.031),(.56,0,-.174),(.56,0,-.819)],.067,a,'Salt')
    m=emit('Elbow porcelain',2.341,.361,.414,.279)
    if hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'
    elbow('Coating',[(.0,-.003,-.07),(.018,-.003,-.027),(.044,-.003,.003),(.117,-.003,.022),(.421,-.003,.021)],.069,a,m)
    for z in [-.053,-.307,-.596,-.844]:
        cyl('Coupling',(0,0,z),.084,.057,CAP,17,a,b=.006)
    for x in [.143,.416]:cyl('Collar',(x,0,.021),.086,.051,CASE,21,a,(0,90,0),.006)
    b=group('Overflow',inside,(0,0,14))
    elbow('Swan',[(.341,-.113,-1.786),(.341,-.113,-.66),(.341,-.113,-.271),(.27,-.111,-.091),(.13,-.111,-.017),(-.171,-.111,.0),(-.536,-.111,.0),(-.971,-.111,-.03),(-1.111,-.131,-.316),(-1.119,-.131,-.98)],.174,b,TAR)
    for x in [-.411,-.817]:cyl('Splice',(x,-.111,-.01),.201,.071,CASE,19,b,(0,90,0),.012)
    if G.lo==1301:b.scale=(.989,.917,1.19);b.rotation_euler.z=rad(6.717)
    return o,a,b
def mast(pos,w=4.21,h=4.71):
    o=group('VHF',pos)
    cyl('Aerial',(0,0,h*.5),.061,h,IRON,17,o)
    for j in range(3):cyl('Wrap',(0,0,h*(.417+.178*j)),.081,.071,CASE,17,o)
    rack=group('Yagi',(0,0,h-.641),(2,-11,17),o)
    rod('Boom',(-w*.44,0,0),(w*.61,0,0),.034,IRON,9,rack)
    for j in range(11):
        x=w*(.101*j-.391)
        rod('Element',(x,-.666,.0),(x,.666,.0),.017,CASE,8,rack)
    for j in [-1,1]:
        h=group('Reflector',(-w*.41,0,0),(0,-j*58.,0),rack)
        rod('Shaft',(.0,.0,.0),(.177,0,.971*j),.033,IRON,13,h)
        for z in [.161,.876]:rod('Dipole',(.17*z,-.681,j*z),(.17*z,.683,j*z),.014,STEEL,9,h)
    return o

def roof39():
    # Near corner and distant eave pass each other as the camera cranes up.
    section('10    ·    东侧水塔')
    a=tank('East tank',(-4.117,4.38,2.004),2.683,5.174,5.613,-27.941,False,30.317,.677)
    section('11    ·    西侧水塔')
    b=tank('West tank',(4.611,-2.471,7.691),2.614,5.671,2.87,-46.31,False,-37.41)
    section('12    ·    机房与接收天线')
    wall=block('Machine room',(-1.981,-.317,-.941),8.446,6.731,6.017,-54.71,STONE,.033,False)
    vent(wall,(1.086,-.057,-1.431),0,1.917,2.25,.226,True)
    ladder(wall,(8.447,2.821,-.011),6.211,False,90)
    elbow('Conduit',[(2.31,-.063,-4.117),(2.31,-.063,-.863),(2.311,-.06,-.331),(2.433,-.064,-.24),(4.21,-.063,-.241),(6.816,-.071,-.241)],.043,wall,CAP)
    for j in [2.69,4.175,6.241]:box('Clip',(j,-.081,-.24),(.05,.087,.164),CASE,.007,wall)
    box('Foundation',(0,0,-.5),(.779,.681,1.071),CAST,.034)
    t,pan=dish((0,0,0),[(1301,55.4),(1321,56.7),(1333,56.1),(1364,59.117)],1.094,2.283)
    for j in range(2):
        cord('Trunk',(.136,.0,4.411-.244*j),(6.531,-1.6,.789-.07*j),1.39+.847*j,.012,CABLE,off=.433)
        cord('Down lead',(-.031,0,1.617),(-1.789+j*.4,-.941,-1.717),.416,.013,CABLE,off=.071)
    section('13    ·    下层女儿墙与供水')
    o,pipe,sg=outlets((3.041,-10.741,-3.943),7.81,-54.91,(3.444,-9.436,-3.528),(.104,-8.717,-4.123))
    elbow('Sill',[(-.319,-.096,-.74),(2.714,-.086,-.733),(3.887,-.086,-.706),(4.091,-.089,-.441),(4.346,-.087,-.381),(5.673,-.091,-.381),(6.941,-.113,-.391),(7.39,-.116,-.631)],.086,o,TAR)
    for i in range(4):box('Retainer',(3+.819*i,-.143,-.64),(.054,.149,.636),IRON,.018,o)
    cyl('Rod',(2.401,-9.71,-2.031),.041,4.643,CASE,13)
    hood=group('Intake',(-2.01,-3.814,-3.613),(0,0,24.31))
    box('Duct',(0,.0,-1.471),(1.047,1.143,2.861),CAST,.033,hood)
    vent(hood,(-.531,.0,-.417),-90,.981,.614,.091)
    o1=group('Intake cover',(.0,.0,-.401),p=hood)
    plate('Cap',[(-.517,-.041),(-.517,.431),(-.211,.411),(.119,.361),(.361,.184),(.519,-.031)],1.241,CASE,o1,b=.017)
    label=type3('Model','WTR.07',(-.161,-.633,-.109),.079,'Salt','FiraMono-Bold',p=hood)
    return a,b,wall,t,pipe,hood,sg
def roof40():
    section('10    ·    东侧水塔')
    a=tank('East tank',(-6.101,4.077,3.411),2.517,5.237,5.683,-26.741,True,47.31,.816)
    section('11    ·    西侧水塔')
    b=tank('West tank',(6.163,-.871,6.317),2.574,5.013,2.241,-29.31,False,-57.13)
    section('12    ·    第三座水塔')
    c=tank('Third tank',(13.517,4.071,2.601),1.63,3.897,5.641,-19.37,False,-39.6,.451,True)
    ant=mast((13.517,4.071,2.99),4.941,4.13)
    for i in range(2):cord('Catenary',(13.517,4.071,6.45-.716*i),(7.241,-.31,1.661),2.531+i*.416,.011,CABLE,off=1.371)
    section('13    ·    机房与双联压缩机')
    wall=block('Machine room',(.391,-.091,-1.099),7.871,8.21,5.516,-33.,STONE,.041,False)
    # Bring back the right edge of the condenser and clear the gap between the roofs.
    wall.scale.x=.779
    wall.location.x+=1.479
    wall.location.y-=1.13
    vent(wall,(7.936,2.691,-1.876),90,3.743,.786,.118)
    ladder(wall,(7.874,1.31,.041),6.917,False,90,.61,.244)
    for dx in (0.,.17):
        elbow('Conduit',[(7.763,.214,-.097),(7.579,-.031,-.116),(7.461,-.08,-.211),(7.441,-.081,-.664),(7.221,-.081,-.797),(6.841-dx,-.081,-.81),(6.691-dx,-.081,-.91),(6.657-dx,-.081,-1.604),(6.659-dx,-.081,-4.837)],.021,wall,ZINC)
    for i in range(3):
        box('Conduit clips',(6.57,-.073,-1.713-.781*i),(.413,.111,.033),CAST,.006,wall)
    box('Access panel',(5.032,-.081,-2.711),(1.517,.091,2.864),'Vanished',.019,wall)
    box('Lintel',(4.971,-.166,-1.237),(1.917,.211,.137),CASE,.011,wall)
    for x in [.66,-.19]:cord('Cloth conduit',(5.27+x,-.091,-.041),(4.109,-.091,-1.91),.473,.057,CABLE,wall)
    a1=condenser((-2.317,1.913,-.116),-40.17,3.338,3.193)
    t,pan=dish((.063,-.019,0.),[(1365,80.),(1376,67.),(1389,57.),(1406,41.),(1424,30.7),(1433,24.3)],1.031,2.934,6.631,13.41)
    for i in range(3):
        cord('Aerial wire',(.081,.041,4.497+.316*i),(4.0,-.431,.0),1.671-.43*i,.011,CABLE,off=.137)
    section('14    ·    天窗与排气竖井')
    p=chimneys((-12.317,-5.146,-5.171),-37.6)
    o=block('Lower level',(-8.72,-9.714,-5.934),10.213,3.746,5.741,-7.,TAR,.166,False)
    for j in range(6):
        for i in range(12):box('Brick',(.3+i*.611-j%2*.291,-.021,-.16-.211*j),(.589,.117,.199),'Terra',.011,o)
    section('15    ·    近景井口')
    fore,pipe,sg=outlets((8.297,-15.341,-5.421),6.317,-46.61,(7.391,-13.721,-5.231),(4.137,-12.629,-5.237))
    vent(fore,(1.741,-.016,-1.141),0,2.621,1.317,.296)
    for j in range(5):
        box('Service stripe',(.713+1.171*j,-.031,-.331),(.771,.071,.117),CAST,.011,fore)
    box('Cable race',(1.641,-.111,-.351),(2.43,.133,.087),CAST,.017,fore)
    # A narrow vertical theatre blade behind the tank.
    section('16    ·    天际线竖招牌')
    blade=group('STR_LAB',(18.337,10.237,-2.376),(0,0,2.71))
    box('Sign',(0,0,0),(.633,.336,3.747),IRON,.026,blade)
    cyl('Mast',(-.337,0,-.976),.047,5.614,ALLOY,14,blade)
    rim('Border',(0,-.194,0),.563,3.693,.043,.013,ALLOY,blade)
    # Tubes are bent curves. Every centreline remains a separate neon object.
    neon={
        'S':[(.9,.9),(.73,1),(.23,.94),(.13,.71),(.31,.566),(.73,.419),(.82,.252),(.691,.077),(.314,.016),(.071,.11)],
        'I':[(.5,0),(.5,1)],
        'M':[(.151,0),(.151,1),(.501,.521),(.86,1),(.86,0)],
        'L':[(.169,1),(.169,.014),(.827,.014)],
        'A':[(.119,0),(.507,1),(.887,0),(.714,.374),(.277,.374)],
        'B':[(.173,0),(.173,1),(.616,1.),(.841,.86),(.813,.641),(.653,.531),(.167,.531),(.591,.531),(.873,.371),(.839,.14),(.611,0),(.173,0)]}
    for j,a0 in enumerate('SIM LAB'):
        if a0==' ':continue
        curve(a0,[((x-.5)*.311,-.213,1.421-.486*j+.377*y) for x,y in neon[a0]],.022,'Neon bar',blade,soft=a0=='S')
    box('Foot',(0,0,-1.797),(.931,.344,.377),CAST,.017,blade)
    curve('Infinity',[(.186*cos(TAU*j/32.),-.211,-1.796+.091*sin(2*TAU*j/32.)) for j in range(32)],.019,'Neon bar',blade,cyclic=True)
    curve('Flask',[(x-.376,-.23,z+1.64) for x,z in [(-.111,.311),(.111,.311),(.071,.283),(.071,.181),(.211,-.04),(.21,-.177),(.114,-.241),(-.117,-.241),(-.211,-.19),(-.206,-.047),(-.07,.163),(-.071,.286),(-.111,.311)]],.026,'Neon bar',blade)
    for j in range(3):rod('Water',(-.51,-.23,1.531-.041*j),(-.23,-.23,1.531-.041*j),.018,'Neon bar',9,blade)
    # Two service arms on the small tank unfold once the scan reaches it.
    for j in range(2):
        g=group('Service arm',(1.41,-.701,-1.876-j*2.11),p=c)
        box('Beam',(.777,0,0),(1.574,.113,.161),IRON,.008,g)
        beam('Diagonal',(.491,0,-.021),(1.741,.0,-.961),.111,.096,CAP,.007,g)
        rotate(g,(1401+j*3,(0,0,103)),(1429+j,(0,0,-9.67)),(1435,(0,0,-3.1)))
    section('17    ·    下方屋面与电缆')
    block('Roof deck',(-14.821,-3.04,-5.951),36.031,3.79,19.711,4.137,TAR,.24)
    block('Shadow deck',(-11.781,-7.893,-6.017),22.884,5.947,7.417,-1.417,TAR,.24,False)
    for i in range(6):
        x=-8.013+i*4.677
        cyl('Vent',(x,5.314,-4.317),.247,3.417,IRON,21)
        cyl('Skirt',(x,5.314,-2.711),.374,.131,TAR,23,b=.021)
    # A grazing sliver on the skylight and a rim on the centre fan.
    area('Shed glint',(-3.931,-7.34,-2.14),(-7.684,-7.336,-4.377),135,.17,.141)
    area('Hatch corner',(-4.613,-10.413,-3.331),(-6.414,-7.514,-4.113),133,.236,.437)
    area('Dish face',(1.613,-1.883,4.374),(.14,-.347,2.731),29,.131,.337)
    area('Rim fan',(.441,-2.741,.411),(.567,.431,-1.617),33,.241,.076)
    area('Vent beam',(.234,-11.494,-6.612),(-.087,-11.731,-6.717),6,.137,.061)
    return a,b,c,wall,t,pipe,a1,p
def roof_lighting(wide):
    s=G.scene
    if wide:
        # Hot chrome is caught only by a narrow right-hand source.
        area('Right roof',(19.91,6.117,9.337),(6.813,-1.64,.216),15681,2.114,5.113)
        area('Lower spill',(10.171,-4.137,.741),(7.311,-2.31,-1.347),391,.399,.241)
        fx('High wisps','vapor',(-2.311,-2.44,3.311),w=11.761,h=3.013,angle=-26.,amount=[(1365,.056),(1389,.116),(1417,.093),(1433,.145)],seed=511,spread=.481,occlusion=.966,speed=.173,white=.594)
        area('Principal edge',(-.381,7.615,6.174),(-4.417,2.996,1.74),5216,.717,1.341)
        area('Silver fan',(1.461,2.411,2.341),(.163,1.316,-.117),631,.491,.377)
        area('Receiver rim',(-.59,1.961,2.961),(.0,-.151,2.831),117,.377,.047)
        area('Right dish',(2.771,3.131,4.913),(.317,-.441,2.671),381,.847,.391)
        area('Air conditioning',(3.241,-1.717,1.331),(.411,.731,-1.391),171,.417,.141)
        area('Front rail',(5.741,-7.741,-2.143),(4.771,-12.617,-5.311),338,.347,.237)
        area('Outer bricks',(-4.411,-14.171,-3.381),(-7.741,-8.116,-5.117),9,.417,.391)
        area('Brick side',(3.431,-8.611,-6.171),(-5.111,-8.177,-6.711),26,.371,.207)
        area('Back shaft',(4.617,16.71,8.117),(-4.317,3.741,2.491),5591,2.461,3.031)
        area('Edge fan',(5.443,.047,4.137),(-.113,-.417,-1.114),1449,1.371,.371)
        area('Aerial glint',(16.441,-1.117,6.37),(14.673,3.617,1.141),1113,2.741,1.311)
        area('Sky frame',(-1.917,-7.131,1.719),(-7.611,-6.161,-3.67),271,1.161,.487)
        area('Edge light',(11.418,-11.334,6.411),(7.171,-13.416,-5.416),683,3.77,3.441)
        area('Bottom lamp',(-3.319,-7.64,-7.717),(-.618,-8.431,-6.191),54,.84,.711)
        catchlight('Reservoir',(8.871,3.17,3.976),(-5.617,2.971,.06),1.333,6.619,4.71)
        catchlight('Leak',(17.897,2.317,4.176),(1.11,-1.761,1.261),1.071,11.131,3.11)
        sky=board('West light','rooffog',.901,.171,w=.553,h=1.081,near=[(1365,21.83),(1391,25.71),(1433,29.317)],far=[(1365,51.),(1391,61.),(1433,64.)],
            density=.0317,floor=.049,ceiling=1.237,darken=.883,structure=.126,disturb=.02,brightness=.678,cloud_pitch=.01,front=.281,shadow_air=.116,cloud_speed=.761)
        s['exposure']=-.911;s['glare']=.646;s['vignette']=.221;s['grain']=.739
    else:
        area('Elbow',(-.127,-8.417,-4.047),(.191,-8.741,-4.291),1.771,.167,.047)
        area('Raking key',(1.413,1.111,4.417),(-3.773,2.691,1.84),419,2.48,1.443)
        area('Back of dish',(2.116,3.741,3.618),(-.111,.0,1.071),411,.637,2.771)
        area('Corner light',(6.417,-6.918,2.311),(3.041,-5.817,-1.311),31,1.417,.467)
        area('Pipe rim',(4.71,-7.113,-1.717),(2.741,-10.47,-3.21),86,.371,.24)
        area('Card',(-1.244,-6.144,-1.731),(.571,-8.891,-3.871),64,1.211,.391)
        area('Side wall',(5.747,-10.741,-1.417),(3.546,-9.917,-4.716),86,.276,.173)
        catchlight('Sky',(-.411,-.611,1.771),(-2.718,3.51,1.361),2.443,4.281,3.661)
        catchlight('Dish',(.616,-2.311,6.141),(-.24,-.057,2.173),.719,3.717,2.217)
        sky=board('East light','rooffog',.569,.143,w=[(1301,.221),(1312,.261),(1333,.346),(1364,.412)],h=.753,
            near=[(1301,12.14),(1311,11.97),(1334,8.571),(1364,9.17)],far=34.613,density=[(1301,.036),(1312,.043),(1333,.061),(1364,.071)],
            floor=[(1301,.097),(1312,.114),(1331,.155),(1364,.128)],ceiling=1.001,darken=.871,structure=.151,disturb=.041,brightness=[(1301,.414),(1315,.524),(1336,.669),(1364,.706)],front=.367,shadow_air=.164,cloud_pitch=.01151,cloud_speed=.643)
        loc(sky,(1301,(.561,.089,0.)),(1333,(.569,.141,0.)),(1364,(.571,.191,.0)))
        s['exposure']=-.793;s['glare']=.741;s['vignette']=.321;s['grain']=.734
    if wide:
        # Narrow reflected gantry strips draw out rain beads, leaving the drums black.
        catchlight('Wet wall',(10.37,-6.711,-.941),(7.87,-.77,-2.331),.273,5.271,4.677)
        area('Flashing edge',(10.117,-1.913,-.316),(7.881,-2.116,-1.715),214,.247,.611)
        area('Cross ray',(11.217,-12.941,-3.171),(7.916,-13.171,-5.914),376,.113,.711)
        area('Cap face',(5.311,-.087,1.417),(3.831,-.137,-1.141),121,.071,.281)
    if wide:
        spot('West tank piping',(9.143,3.717,4.113),(7.427,-.67,4.137),1611,63,.073,.717)
        area('Ladder flash',(11.173,-3.479,-1.793),(8.714,-2.843,-2.413),1341,.179,2.71)
        area('Roof access',(4.173,-1.61,2.171),(2.397,-2.413,-1.014),77,.347,.211)
        area('Corner back',(10.421,-11.039,-3.231),(7.163,-12.619,-5.317),571,.261,.711)
        catchlight('Barrel rim',(14.541,10.317,6.214),(6.317,-.633,3.631),1.287,9.813,4.117)
    else:
        fx('近塔雾层','vapor',(-5.331,.241,-.47),w=6.13,h=7.714,amount=[(1301,.113),(1336,.279),(1364,.243)],seed=314,spread=.271,occlusion=.971,speed=.317,white=.487)
        fx('Water tower penumbra','vapor',(-6.617,-1.211,-.167),w=5.31,h=6.97,amount=[(1301,.079),(1326,.311),(1347,.221),(1364,.253)],seed=374,spread=.177,occlusion=.971,speed=.407,white=.279)
        area('Wet elbow',(4.674,-8.341,-3.04),(3.341,-9.37,-3.51),14,.047,.213)
        area('East riser',(1.173,6.417,2.837),(-3.77,4.07,.367),1739,.197,2.617)
        area('Elbow flash',(4.417,-9.741,-2.071),(3.473,-9.616,-3.741),35,.243,.274)
        spot('Rear glint',(4.317,-7.413,-1.63),(3.11,-9.713,-3.711),83,47,.063,.937)
        area('Skim',(5.117,-10.49,-3.376),(3.039,-10.811,-4.711),93,.337,.41)
        catchlight('Riser reflection',(1.713,3.41,2.447),(-4.317,4.117,-.237),1.313,4.341,3.711)
    board('Aerial perspective','diffusion',.5,.5,radius=.00106,soft=.221 if wide else .24,threshold=.417,flare=.019,halo=.157)
    return sky
def setup(wide):
    s=rig('40  •  屋顶追光',1365,1433,47,.00113) if wide else rig('39  •  搜寻光锥',1301,1364,46,.00101)
    s['contrast']=1.333;s.render.motion_blur_shutter=.224
    s.cycles.blur_glossy=.167;s.cycles.adaptive_threshold=.044;s.cycles.sample_clamp_indirect=5.341
    roof_materials()
    if wide:
        rows=[(1365,.67,-12.89,24.573,31.14,.474,.517),(1371,.44,-12.36,26.874,34.86,.477,.51),(1379,.246,-11.69,28.615,37.87,.481,.514),(1392,0.,-10.71,30.711,41.038,.49,.518),(1411,-.636,-10.41,31.964,42.171,.497,.52),(1433,-1.897,-10.31,33.174,43.51,.503,.517)]
    else:
        rows=[(1301,0.,-23.4,15.611,23.116,.51,.569),(1315,-1.637,-21.371,15.871,23.313,.526,.531),(1332,-4.71,-18.071,16.141,23.871,.556,.462),(1348,-7.44,-14.671,16.371,24.211,.579,.393),(1364,-9.67,-12.54,16.481,24.51,.591,.349)]
    for f,a,e,w,d,u,v in rows:camera(a,e,w,u,v,(0,0,0),dist=d,frame=f)
    roof_lighting(wide)
    return s
def pursuit():
    s=setup(False)
    objects=roof39()
    import covers
    craft=covers.fly39()
    tracking39(objects,craft)
    mark(1301,'天线');mark(1317,'井盖巡灯');mark(1336,'雾');finish(frame=1341)
def skyline():
    s=setup(True)
    objects=roof40()
    import covers
    fleet=covers.fly40()
    tracking40(objects,fleet)
    mark(1365,'拉远');mark(1382,'Saad Moosaje');mark(1419,'回扫');finish(frame=1403)

def visible(f,gain=.877,start=4):
    return [(f,0.),(f+start,gain)]
def flash(f):
    return [(f-2,0.),(f,.877),(f+2,.351),(f+4,.0)]
def radio(n,p,pos,w,f,ink,mode=0,label='',above=0,delay=4,**other):
    return fx(n,'beacon',pos,p,ink=ink,width=w,label=label,mode=mode,above=above,amount=visible(f,.897,delay),**other)
def trace(n,a,b,f,delta=9,pip=1):
    o=fx(n,'route',(0,0,0),a,amount=visible(f,1.,4),b_x=.0,b_y=.0,b_z=.0,arrow=0,
         travel=[(f,0.),(f+delta,1.)],pip=pip,gain=1.209)
    o['link_to']=b
    return o
def tracking39(objects,craft):
    a,b,wall,dish,pipe,hood,sg=objects
    top=group('Upstage signal',(7.06,-8.171,1.543),c=G.ctrl)
    tick=radio('01 / PIPE',pipe,(-.141,-.117,-.159),.028,1318,2,1,flash=flash(1323))
    mark=radio('02 / ROOF',sg,(-.666,-.317,-.07),.031,1329,2,2,'OH_PAP\nROF_NYC',flash=flash(1334))
    radio('03 / LOCK',hood,(-.851,-.569,-.473),.0171,1303,1,4,'//',flash=flash(1307))
    radio('04 / ANTENNA',dish,(-.058,-.217,1.219),.029,1334,1,0,'ROOF\nANT//')
    radio('05 / ANTENNA',dish,(-.014,-.147,.436),.028,1334,1,5)
    trace('06 / ROUTE',tick,top,1320,11)
    trace('07 / ROUTE',mark,top,1331,14)
    fx('08 / DATA','mosaic',(.223,-.637,-.301),hood,w=.831,h=.533,step=.077,tip=1.23,gain=.937,angle=9.1,
       amount=[(1328,.0),(1333,.033),(1337,.319),(1343,.83),(1355,.791),(1364,.721)],seed=47,cut_away=1.)
    fx('09 / DATA','readout',(.041,-.71,.141),hood,label='WND/87',size=10.471,amount=visible(1331),ink=0)
    for j in range(3):fx('10 / BAR','readout',(-.769,-.616,-.871-.46*j),hood,label='—',ink=0,amount=visible(1334+j),size=23.4)
    fx('11 / GLOW','halation',(.173,-.047,.0),pipe,width=.017,amount=visible(1302,.13))
def tracking40(objects,fleet):
    a,b,c,wall,dish,pipe,ac,chim=objects
    # The credit occupies screen space. Its distortion timing is independent of the camera.
    o=board('Saad Moosaje','credit',.19,.134,name_a='SAAD',name_b='MOOSAJE',font_h=.02021,aspect=.704,tracking=.148,gap_gain=1.96,jitter=.773,reach=.694,
        glitch=[(1373,.0),(1374,1.11),(1376,1.04),(1379,.79),(1382,.0)],amount=visible(1372,.961,3))
    loc(o,(1373,(.049,.114,.0)),(1376,(.156,.112,.0)),(1383,(.191,.134,.0)),(1410,(.228,.154,.0)),(1433,(.247,.173,.0)))
    lock=radio('EAST 01 / AIR INTK',ac,(.031,-.113,-.214),.022,1363,2,4,'//')
    radio('EAST 02 / AIR INLET',ac,(.441,-.217,-.147),.031,1364,2,3,'WND/TNR\n//003',1)
    radio('EAST 03 / DISH',dish,(-.119,-.097,1.411),.028,1363,1,0,'ROOF\nAERIAL')
    radio('EAST 04 / DISH',dish,(-.061,-.081,.581),.03,1363,1,5)
    sensor=radio('EAST 05 / CHIM',chim,(1.917,1.687,2.1),.034,1375,2,0,flash=flash(1381))
    radio('EAST 06 / CHIM',chim,(1.183,1.661,1.681),.023,1375,1,3,'ROOF_\n_/OX')
    radio('EAST 07 / CHIM',chim,(1.371,1.717,1.543),.0171,1401,1,5)
    lamp=radio('EAST 08 / FRAME',chim,(5.87,1.661,1.317),.019,1383,1,2,flash=flash(1389))
    nose=radio('EAST 09 / TANK',a,(.0,.038,.884),.021,1376,1,3,flash=flash(1391))
    trace('Link • lead',sensor,lock,1378,9,2)
    trace('Link • vents',lamp,lock,1384,8,2)
    trace('Link • water',nose,lock,1381,8,1)
    for i in range(4):
        fx('Tick','readout',(.127,-2.971,-5.173-.971*i),a,label='—',size=22.37,ink=0,amount=visible(1395+i,.817))
    fx('EAST • mosaic','mosaic',(.53,-2.817,-2.369),a,w=1.093,h=1.073,step=.151,tip=.931,seed=17,angle=.0,gain=.861,
       amount=[(1384,.0),(1393,.241),(1402,.321),(1411,.39),(1420,.211),(1432,.61)],scroll=[(1384,.0),(1433,1.)])
    fx('WEST • mosaic','mosaic',(.06,-1.967,-.761),c,w=1.087,h=1.076,step=.143,seed=149,angle=3.115,gain=.981,
       amount=[(1396,.0),(1401,.111),(1409,.261),(1414,.07),(1424,.166),(1431,.491)])
    radio('WEST 01 / CLNT',c,(1.743,-.041,-1.73),.023,1412,2,6)
    pump=radio('WEST 02 / VENT',c,(1.837,-1.041,-3.571),.034,1394,2,2)
    base=radio('WEST 03 / TOP',c,(1.119,-1.541,-2.834),.017,1396,2,2,hollow=1)
    coupler=radio('WEST 04 / PIPE',pipe,(-.174,-.091,-.128),.026,1404,2,1,flash=flash(1415))
    lid=radio('WEST 05 / MAIN',None,(6.097,-13.337,-5.191),.019,1407,2,2,'HUB_PR\nHS_NYC',hollow=1)
    trace('Beam • long',lock,base,1395,22,1)
    trace('Beam • short',base,pump,1399,15,2)
    trace('Beam • return',lid,base,1415,11,2)
    trace('Beam • drain',coupler,base,1409,14,1)
    for k,(craft,drive,origin) in enumerate(fleet):
        if k==0:
            fx('Motion • low','beacon',(-.831,-.181,-.341),drive,ink=1,width=.014,mode=7,amount=[(1365,.826),(1381,.413),(1404,.66),(1417,.0),(1429,.86)])
    # Bright printer's smear on the vertical theatre sign.
    sign=next(o for o in G.scene.objects if o.name=='STR_LAB')
    fx('NEON • bloom','halation',(-.216,-.311,1.641),sign,width=.026,amount=visible(1418,.641,11))
    for i in range(5):
        fx('NEON • ROLL','readout',(.111+i*.131,-.297,1.487-.021*i),sign,label='///',size=14.41,ink=0,amount=visible(1423+i,.477))
