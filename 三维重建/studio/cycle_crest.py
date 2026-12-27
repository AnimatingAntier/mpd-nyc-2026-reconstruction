"""Reverse-lit bicycle crown. Frame 852 is the reference pose for this set.
The shallow orbit is a single camera move. All bicycle mounts are rigid. Wheels,
handle assemblies, racks, luggage, lamps and the brake levers stay separate.
"""
from rig import *
import numpy as np
from math import sin, cos, pi, tau as TAU
import pedal as pd
import cycle_iron as iron
import cycle_crest_pose as M
from cycle_lens import angle_key,interpolation
import cycle_passes as passes

def remove_group(ob,names):
    for q in list(ob.children):
        if q.name.startswith(names):
            for obj in reversed(list(q.children_recursive)):
                bpy.data.objects.remove(obj,do_unlink=True)
            bpy.data.objects.remove(q,do_unlink=True)

def worldpin(label,parent,root):
    v=M.PINS[label] if isinstance(label,str) else label
    return parent.matrix_world.inverted() @ root.matrix_world @ V(v)

def setup_camera(root):
    cam=G.cam;cam.parent=root
    c=cam.data;c.type='PERSP';c.sensor_width=36.;c.lens=M.LENS_MM
    c.dof.use_dof=True;c.dof.focus_distance=M.FOCUS-.216;c.dof.aperture_fstop=8.6
    c.dof.aperture_blades=8;c.dof.aperture_rotation=.41;c.clip_end=236.
    for k,v in M.CAMERA.items():
        cam.location=v[:3];cam.keyframe_insert(data_path='location',frame=local(k))
        angle_key(cam,'ZXYX',(*v[3:],90),k)
    for k,depth in [(846,-.024),(851,-.212),(863,-.149)]:
        c.dof.focus_distance=M.FOCUS+depth;c.dof.keyframe_insert(data_path='focus_distance',frame=local(k))
    interpolation(cam,'LINEAR')
    cam.name='主相机   /   Crest orbit';cam['edit']='物体位置及旋转控制小幅环绕。景深距离单独设键。'
    atframe(852)
def mount(tag,name,idx,parent,rate):
    q=M.MOUNT[tag]
    kit=pd.bike(name,q[:3],q[3:6],parent,idx=idx,fancy=True,speed=rate)
    a,steer,fw,rw,drive=kit
    a.scale=(q[6],)*3
    steer.rotation_euler.z=rad(q[7]);a['slot_id']=tag
    return kit
def horn(kit,root,kind,lever=.46,width=.017):
    """Raised swept handle with two separately clamped grips and cable returns."""
    fork=kit[2].parent
    width=width*1.18
    remove_group(fork,('Raised bar','Horizontal','Drops','Grip','Clamp','Lever','Knarled','Brake lever wire','Bell','Stem neck'))
    center=worldpin(kind+'C',fork,root)
    left=worldpin(kind+'L',fork,root) if kind+'L' in M.PINS else None
    right=worldpin(kind+'R',fork,root)
    if kind=='cross':
        inv=fork.matrix_world.inverted().to_3x3()@root.matrix_world.to_3x3()
        left=center+inv@V((-.069,.43,.129))
    bend=group('车把   /   '+kind,center,p=fork,sz=.055)
    rod('Forged stem',(.361,0,.697),center,.0149,'Baked enamel',16,fork)
    pd.spin_parts('Bar clamp','y',(0,0,0),width*1.63,.087,'Baked enamel',bend,24)
    for k,endpoint in enumerate((left,right)):
        offset=endpoint-center;direction=offset.normalized()
        sign=1 if offset.y>0 else -1
        def kp(distance,dx=0.,dz=0.):
            return offset*distance+V((dx,0,dz))
        strength=.041 if kind!='lone' else .033
        path=[(0.,0.,0.),kp(.124,-.012,-.007),kp(.209,-.023,.006),kp(.28,-.017,strength*1.22),
              kp(.347,.0,strength*1.73),kp(.44,.006,strength*1.81),kp(.66,.013,strength*.671),
              kp(.781,.015,.009),kp(1.)]
        curve('Rise and sweep',path,width,'Baked enamel',bend,res=3,soft=True)
        rod('Handgrip',kp(.617,.01,strength*.75),kp(1.016),width*1.65,'Ribbed grip',20,bend,.003)
        rod('Grip collar',kp(.599,.013,strength*.75),kp(.66,.013,strength*.62),width*1.82,'Clamp enamel',16,bend)
        rod('Closure',kp(.976),kp(1.016),width*1.51,IRON,20,bend,.003)
        for j in range(13):
            u=.667+j*.024
            rod('Grip rib',kp(u,.009,(1.-u)*strength*1.74),kp(u+.005,.009,(.995-u)*strength*1.74),width*1.671,'Ribbed grip',16,bend)
        # Brake blades have a sprung dog-leg and a rounded tip. Work in the
        # assembly's coordinates so the fork angle does not collapse the opening.
        inv=fork.matrix_world.inverted().to_3x3()@root.matrix_world.to_3x3()
        def p(u,dx,dy,dz):
            return offset*u+inv@V((dx,dy,dz))
        scale={'up':.9,'mid':1.,'cross':.82,'lone':.94}[kind]
        flip=1 if k else -1
        hinge=p(.628,-flip*.007,sign*.018,.016)
        pivot=p(.712,-.009,sign*.051,-.032*scale)
        beam('Lever mount',hinge,pivot,.035,.025,'Clamp enamel',.0042,bend)
        ball('Pivot',pivot,.0161,'Baked enamel',16,bend)
        ledge=p(.747,.0,sign*.071,-.064*scale)
        last=p(.989,.019*flip,sign*.088,-.094*scale)
        if kind=='lone' and k:last=p(.974,.101,sign*.088,-.066)
        blade=[pivot,ledge,p(.851,.002,sign*.08,-.081*scale),p(.917,.014*flip,sign*.086,-.079*scale),last]
        curve('Blade lever',blade,.0087,'Clamp enamel',bend,res=3,soft=True)
        ball('Lever tip',last,.0092,'Clamp enamel',12,bend)
        curve('Ferrule',[ledge,p(.61,-flip*.013,sign*.071,-.081*scale),p(.432,.0,sign*.064,-.053*scale),
               p(.221,.0,sign*.05,.012)],.0041,'Baked enamel',bend,soft=True)
        if kind=='mid' and k:
            curve('Thumb lever',[hinge,p(.71,.026,sign*.027,.034),p(.841,.041,sign*.047,.041),p(.971,.061,sign*.046,.081)],
                  .0092,'Clamp enamel',bend,soft=True)
        curve('Spiral housing',[kp(.612,.04,.024),kp(.471,.109,.063),kp(.14,.127,.033),
            V((.485,sign*.058,.573))-center,V((.499,sign*.051,lever))-center,V((.46,sign*.043,.338))-center],
            .00207,'Ribbed grip',bend,res=2,soft=True)
    return bend


def angular_reflector(wheel,tag,bands,shine='Condensation',spokes='Thread of light'):
    """Laced pips are distributed in groups of two or four. Anchored to the wheel."""
    iron.split_rim(wheel,material('Charcoal rim'),material('Black spokes'))
    g=group('出光段   /   Faceted bead '+str(tag),p=wheel,sz=.05)
    for j,(a,b) in enumerate(bands):
        curve('Polished sector %02d'%j,[(.312*cos(rad(t)),-.0144,.312*sin(rad(t)))for t in np.linspace(a,b,32)],.0037,shine,g,res=3)
    cold=[1,2,3,4,7,12,14,15,17,20,21,23,26,27,29,31]
    if tag==4:cold=[1,2,3,8,9,10,11,12,14,16,18,19,22,23,25,26,27]
    for j0 in cold:
        j=(j0+tag*7)%32
        t=j*TAU/32;s=-1 if j%2 else 1
        u=t+(-1 if j%4 in (2,3) else 1)*TAU*2.5/32.
        start=V((.0254*cos(u),s*.032,.0254*sin(u)))
        end=V((.3045*cos(t),s*.002,.3045*sin(t)))
        a=start.lerp(end,.189+.369*((j*21)%17)/16)
        rod('Spoke sleeve %02d'%j,a,end,.00227 if j%3 else .00176,spokes,9,g)
    return g

def saddle_springs(bike):
    saddle=next(q for q in bike.children if q.name.startswith('Saddle /'))
    for i in [-1,1]:
        spring=[(-.09+.023*cos(t),i*.067+.023*sin(t),-.021+t*.00164) for t in np.linspace(0,9*pi,79)]
        curve('Compression spring',spring,.0048,STEEL,saddle)
        box('Spring pad',(-.09,i*.067,-.018),(.059,.055,.017),'Baked enamel',.008,saddle)
        rod('Saddle beam',(-.117,i*.067,-.018),(.022,.0,-.008),.009,'Clamp enamel',12,saddle)
        ball('Leather gusset',(-.071,i*.058,.053),(.073,.038,.039),'Ribbed grip',20,saddle)
        ball('Pin',(-.098,i*.091,.043),.0087,STEEL,12,saddle)
    box('Saddle skirt',(-.073,0,.063),(.131,.184,.082),'Saddle',.033,saddle,seg=4)

def fitting(kit,root):
    """Cast basket carrier with a front lamp at the bottom of the stem."""
    fork=kit[2].parent
    remove_group(fork,('Basket /','Raised bar','Grip','Clamp','Knarled','Lever','Bell','Brake lever wire'))
    stay=group('灯架    /   Fork guide',(.504,0,.423),p=fork,sz=.057)
    for s in [-1,1]:
        rod('Fork strut',(.0,.062*s,0),(.22,.09*s,.067),.0081,'Baked enamel',15,stay)
        rod('Rack arm',(.02,.065*s,-.391),(.197,.089*s,.053),.0077,'Baked enamel',12,stay)
        box('Fork tie',(.114,.089*s,.044),(.234,.017,.029),'Clamp enamel',.004,stay,(0,-12,0))
    rim('Return lip',(.196,0,.062),.177,.21,.04,.0057,'Baked enamel',stay,(90,0,0))
    pd.spin_parts('Trap','x',(.209,0,.128),.04,.091,'Baked enamel',stay,22)
    pd.spin_parts('Glass','x',(.257,0,.128),.037,.011,STEEL,stay,22)
    for s in [-1,1]:
        curve('Outrider',[(.446,.0,.732),(.428,.134*s,.754),(.477,.159*s,.783),(.481,.271*s,.782)],.0182,'Baked enamel',fork,soft=True)
        rod('Hood',(.48,.159*s,.785),(.469,.294*s,.782),.0272,'Ribbed grip',20,fork,.006)
        curve('Brake cable',[(.48,.167*s,.766),(.608,.146*s,.744),(.623,.131*s,.587),(.511,.054*s,.361)],.0031,IRON,fork,soft=True)

def rack_top(kit):
    c=kit[0]
    remove_group(c,('Rear rack',))
    q=group('拱顶货架  /  Parcel rack',(-.556,0,.401),p=c,sz=.08)
    for j in (-1.,1.):
        y=j*.148
        rod('Downstay',(.024,.063*j,-.396),(-.181,y,0.),.0051,ALLOY,14,q)
        rod('Angle stay',(.024,.063*j,-.396),(.158,y,0.),.0057,STEEL,14,q)
        rod('Longitudinal',(-.209,y,0.),(.16,y,0.),.0074,'Clamp enamel',16,q)
        curve('Return lip',[(-.183,y,-.004),(-.218,y,.004),(-.227,y,.063),(-.204,y,.082),
              (.174,y,.076),(.187,y,.059),(.176,y,.011)],.0059,IRON,q,soft=True)
    rim('Flat bar',(0.,.0,.016),.439,.296,.06,.0068,STEEL,q,(90,0,0))
    for k in range(6):rod('Cross tie',(-.15+k*.061,-.138,.016),(-.15+k*.061,.138,.016),.0044,ALU,10,q)
    curve('Seat stop',[(.184,-.125,0),(.168,-.122,.187),(.172,-.109,.201),(.172,.118,.203),
          (.164,.132,.182),(.157,.129,0)],.0071,'Clamp enamel',q,soft=True)
    return q

def delivery(kit,root):
    """Box stack on a canted parcel shelf, caged by welded rods."""
    a=kit[0]
    remove_group(a,('Rear rack',))
    cage=group('后架方箱  /  Tool box',(-.639,1.023,.498),(-11.,-17.,29.),root,sz=.134)
    case=group('箱体   /   Hinged lid',p=cage,sz=.091)
    box('Base',(.0,.0,-.024),(.408,.361,.207),'Canvas',.017,case)
    box('Cover',(.0,.0,.097),(.431,.383,.057),'Ribbed grip',.009,case)
    box('Binder',(.0,0.,.063),(.419,.376,.013),'Clamp enamel',.002,case)
    for side in (-1,1):
        box('Hasp',(side*.146,-.194,.047),(.026,.016,.063),IRON,.004,case)
        for k in range(6):
            ball('Rivet',(side*.206,-.143+.054*k,-.096),.0042,ALLOY,12,case)
    rim('Rear tray',(.0,.0,-.153),.49,.476,.03,.0089,STEEL,cage,(90,0,0))
    box('Tray deck',(.0,.0,-.155),(.473,.461,.018),'Baked enamel',.008,cage)
    bpy.context.view_layer.update()
    for side in (-1,1):
        axle=M.PINS['caseAx'];pt=worldpin((axle[0],axle[1]+side*.062,axle[2]),cage,root)
        for k in [-1,1]:rod('Rack brace',pt,(.16*k,side*.192,-.157),.0066,STEEL,12,cage)
    # Keep the carrier together when the rear frame is moved.
    cage.parent=a;cage.matrix_parent_inverse=a.matrix_world.inverted()@root.matrix_world
    return cage

def folded_bike(rear,root):
    """The delivery bike has a lowered saddle and a handle folded onto the top tube."""
    a,t,fw,rw,drive=rear
    remove_group(a,('Saddle /','Seat tube','Seat stay','Top tube','Seat clamp','Head tube','Cable','Down tube','Paint stripes','Bearing'))
    f=fw.parent
    remove_group(f,('Raised bar','Blade','Fork socket','Fork crown','Head stem','Stem neck','Lever','Grip','Clamp','Bell','Knarled','Brake lever wire','Dynamo','Lens'))
    # A hollow hinge links both halves. Local cast weights follow the actual folded parts.
    seatpoint=worldpin((.304,1.037,-.062),a,root)
    socket=worldpin((.395,.992,-.231),a,root)
    neck=worldpin((.802,.977,-.271),f,root)
    seat=pd.seat(a)
    if not seat:seat=next(o for o in a.children if o.name.startswith('Saddle /'))
    seat.location=seatpoint;seat.rotation_euler.y=rad(2.17);seat.scale=(1.073,.919,.971)
    plate=group('折叠接头  /  Pivot clamp',socket,p=a,sz=.044)
    rod('Lowered seat post',socket,seatpoint,.016,pd.RIM,18,a)
    for s in (-1,1):
        rod('Twin stay',(-.535,.044*s,.0),socket,.0093,'Clamp enamel',12,a)
        rod('Short blade',(.551,.051*s,0),neck,.011,'Baked enamel',12,f)
        pd.spin_parts('Folding joint','y',(0,.037*s,0),.036,.011,STEEL,plate,12)
    rod('Hinge plate',(-.086,0,-.038),socket,.021,'Baked enamel',18,a)
    rod('Floor tube',socket,worldpin((.802,.977,-.271),a,root),.017,pd.RIM,16,a)
    cap=group('折叠短把  /  Turned grip',neck,p=f,sz=.051)
    rod('Folded bar',(-.063,-.184,.031),(.181,.086,-.041),.0159,'Baked enamel',16,cap)
    rod('Cap',(.072,-.033,-.014),(.181,.086,-.041),.023,'Ribbed grip',16,cap)
    return seat,cap


def carrier_insert(bike,root):
    """Spring-loaded rear platform, heel guard and bungee hook on the near wheel."""
    carrier=group('近轮箱架   /  Outboard rack',(-1.291,-.127,.071),(17.,-26.,31.),root,sz=.128)
    frame=group('快拆支架   /   Cast frame',p=carrier,sz=.09)
    for sy in [-1,1]:
        curve('Welded arch',[(-.319,sy*.125,-.103),(-.32,sy*.131,-.021),(-.301,sy*.127,.0),(-.245,sy*.128,.019),
            (.101,sy*.131,.019),(.139,sy*.12,.012),(.159,sy*.115,-.057)],.014,'Baked enamel',frame,soft=True)
        beam('Rail',(-.29,sy*.129,-.073),(.121,sy*.129,-.073),.02,.051,'Clamp enamel',.0063,frame)
        for j in range(9):
            rod('Lattice rail',(-.294+.046*j,sy*.13,-.073),(-.297+.047*j,sy*.13,.011),.0054,'Clamp enamel',14,frame)
        ball('Lock',(.106,sy*.132,-.044),.019,'Baked enamel',14,frame)
    box('Liner',(-.077,.0,-.067),(.443,.242,.029),'Ribbed grip',.009,frame)
    pad=box('Parcel',(-.067,0,-.013),(.323,.231,.063),'Canvas',.016,frame,seg=3)
    for j in [-1,1]:
        rim('Webbing',(-.04+j*.117,0,-.015),.253,.137,.021,.0081,'Clamp enamel',frame,(0,0,90))
    bpy.context.view_layer.update()
    for j in [-1,1]:
        pin=carrier.matrix_world.inverted() @ bike[0].matrix_world @ V((-.535,j*.055,0))
        rod('Rack tie',pin,(-.239,j*.119,-.068),.009,'Baked enamel',14,frame)
        rod('Rack tie',pin,(.113,j*.119,-.068),.012,'Baked enamel',14,frame)
        box('Locking lever',pin+V((.043,.014,-.003)),(.196,.022,.03),'Baked enamel',.006,frame,(0,21.,0))
    hook=group('活动后撑  /  Heel guard',(-.212,.0,-.089),p=carrier,sz=.042)
    for j in [-1,1]:
        path=[(.091,j*.131,0.),(.196,j*.136,-.142),(.201,j*.139,-.221),(.182,j*.147,-.359),(.037,j*.194,-.555)]
        curve('Heel bow',path,.0172,'Baked enamel',hook,soft=True)
        rod('Stay',(.021,j*.107,0.),(.193,j*.139,-.218),.0123,'Clamp enamel',16,hook)
    rod('Bridge',(.039,-.2,-.548),(.039,.207,-.548),.0129,'Clamp enamel',16,hook)
    carrier.parent=bike[0]
    carrier.matrix_parent_inverse=bike[0].matrix_world.inverted()@root.matrix_world
    return carrier

def backlit_bar(base,root):
    steel=group('后排伸缩柄  /   Raised grip',(-2.488,-.61,-.28),(-12.,18.,33.),root,sz=.048)
    pd.spin_parts('Tail end','y',(0,.0,.072),.023,.173,'Ribbed grip',steel,18)
    rod('Receiver',(0,0,.072),(.021,0,-.048),.0141,'Baked enamel',16,steel)
    rod('Straight handle',(.012,0,-.014),(.342,-.187,.031),.011,'Clamp enamel',16,steel)
    ball('Cap',(.0,-.071,.069),.022,ALLOY,12,steel)
    bpy.context.view_layer.update()
    p=steel.matrix_world.inverted() @ base[0].matrix_world @ V((.441,.071,.34))
    rod('Return',(.341,-.187,.031),p,.015,'Clamp enamel',18,steel)
    steel.parent=base[0];steel.matrix_parent_inverse=base[0].matrix_world.inverted()@root.matrix_world
    return steel


def commuter_low(root):
    """The lower city bike has a deep chaincase and a half apron on its wheel."""
    section('18  ·  半罩式链盒   /  Shrouded chain')
    q=pd.bike('J   /   黑色链盒',(-.686,-1.46,-1.096),(7.3,-9.6,125.1),root,idx=5,fancy=True,speed=.382)
    b,t,front,rear,drive=q
    b.scale=(1.037,)*3;t.rotation_euler.z=rad(-7.)
    remove_group(front.parent,('Raised bar','Grip','Clamp','Knarled','Brake lever','Bell','Lever','Dynamo','Lens','Basket /'))
    remove_group(b,('Saddle /','Cable'))
    for w in (front,rear):
        iron.split_rim(w,'Charcoal rim','Black spokes')
    # A black spoke guard fixed to both seat stays.
    apron=group('车裙    /   Spoke guard',(-.535,.0,0.),p=b,sz=.062)
    rt=.325
    for side in [-1,1]:
        arc=np.linspace(47.,145.,36)
        pts=[(rt*cos(rad(theta)),rt*sin(rad(theta)))for theta in arc]
        pd.plate('Skirt',[(.0,.028),*pts],.003,'Ribbed grip',apron,(.0,side*.042,0.),b=.0019)
        curve('Stainless rim',[(x,.046*side,z) for x,z in pts],.0051,'Baked enamel',apron)
        for angle in [55,111,137]:
            rod('Luggage brace',(-.531,.067*side,.011),(-.535+.362*cos(rad(angle)),.046*side,.362*sin(rad(angle))),.009,'Clamp enamel',15,b)
        a=front.parent
        curve('Folded bar',[(.443,.0,.727),(.418,.065*side,.739),(.371,.111*side,.724),(.267,.141*side,.683)],
              .018,'Baked enamel',a,soft=True)
        rod('Thick grip',(.321,.129*side,.704),(.229,.144*side,.668),.026,'Ribbed grip',14,a,.005)
    passes.pair(b,.009,1.083)
    for ob in front.parent.children:
        if ob.name.startswith('Front fender'):passes.slash(ob,.418)
    return q


def hinges(main,up,root):
    """A shallow, U-section yoke spans the raised wheels. Each tie is pinned
    to the axle. The tyre clearance can be set from the two nested empties."""
    lower=group('后货架顶衬  /  Upright saddle',(-1.247,-.198,.239),(-7.,-15.,12.),root,sz=.101)
    for j in (-1,1):
        rod('Pressure strut',(-.049,j*.062,-.016),(-.048,j*.078,.284),.0273,'Baked enamel',18,lower)
        rod('Pressure tube',(-.049,j*.073,-.022),(-.212,j*.082,-.237),.023,'Baked enamel',22,lower)
        pd.spin_parts('Shoulder bolt','y',(-.048,j*.081,.193),.037,.022,'Clamp enamel',lower,18)
    cross=group('橡胶夹垫   /   Sheath',(-.03,.0,.213),(-4.,-26.,-4.),lower,sz=.065)
    box('Strap',(.0,.0,.0),(.129,.209,.091),'Ribbed grip',.019,cross)
    for k in [-1.,1.]:
        box('Binder',(k*.046,0,.0),(.014,.219,.102),'Clamp enamel',.007,cross)
        ball('Button',(k*.046,-.112,.011),.0096,STEEL,12,cross)
    curb=group('一体护板   /   Pressed guard',(-1.11,-.226,-.331),(-7.,-7.,19.),root,sz=.151)
    for j in [-1,1]:
        pts=[(-.054,j*.064,.084),(.102,j*.071,.117),(.201,j*.072,.118),(.269,j*.075,.102),(.37,j*.079,.034),
              (.45,j*.074,-.19),(.566,j*.043,-.451),(.589,j*.049,-.506)]
        curve('Crossing fork',pts,.029,'Baked enamel',curb,res=3,soft=True)
        curve('Return stay',[(.151,j*.071,.116),(.052,j*.072,.034),(-.022,j*.08,-.122),(-.137,j*.083,-.393)],.021,'Clamp enamel',curb,soft=True)
        rod('Trailing stay',(.094,j*.07,.101),(.149,j*.089,.281),.017,'Clamp enamel',20,curb)
    box('Crown',(.119,0,.111),(.146,.202,.103),'Ribbed grip',.031,curb,seg=3)
    for part in [lower,curb]:
        part.parent=main[0];part.matrix_parent_inverse=main[0].matrix_world.inverted()@root.matrix_world
        passes.pair(part,.034,.971)
    # A polished bead on the tyre towards the shaft.
    guard=next(v for v in up[0].children if v.name.startswith('Rear fender'))
    for j in (-1,1):
        curve('Trim bead',[(.371*cos(rad(t)),j*.022,.371*sin(rad(t)))for t in np.linspace(53.,161.,48)],.0049,'Planished edge',guard,res=2)
    for ob in up[0].children:
        if ob.name.startswith('Rear fender'):
            for part in ob.children:
                if part.name.startswith('Rear fender'):iron.assign(part,'Baked enamel')
    # Sheath the high lamp to catch the beginning of the cast shadow.
    stem=group('车灯后罩   /   Reflector back',(-1.816,.534,1.021),(-4.,28.,-9.),root,sz=.061)
    box('Back hood',(.0,.0,.0),(.141,.209,.172),'Ribbed grip',.026,stem,seg=3)
    pd.spin_parts('Bezel','z',(.0,0,.083),.071,.027,'Clamp enamel',stem,24)
    stem.parent=up[2].parent;stem.matrix_parent_inverse=up[2].parent.matrix_world.inverted()@root.matrix_world
    passes.pair(stem,.251,.921);passes.slash(stem,2.18)

def cluster(root):
    section('10   ·   冠顶城市车   /   High arc')
    up=mount('upper','A   /   拱顶货架车',9,root,.488)
    section('11   ·   前景大车筐   /   Step-through')
    mid=mount('town','B   /   前景通勤车',0,root,-.481)
    section('12   ·   近侧圆轮   /   Outboard')
    main=mount('hero','C   /   近侧辐条',9,root,.751)
    section('13   ·   箱笼与后轮   /   Delivery')
    rear=mount('box','D   /   工具车',6,root,-.747)
    section('14   ·   雾层交叉   /   Inset')
    cross=mount('rise','E   /   二排弯把',4,root,-.391)
    side=mount('shade','F   /   斜穿暗轮',1,root,.814)
    section('15   ·   画面两端   /   Fringes')
    rt=mount('lone','G   /   右侧单车',6,root,-.752)
    lt=mount('left','H   /   左侧飞轮',1,root,.711)
    section('16   ·   下层重叠   /   Weave')
    fg=mount('captain','I   /   前层斜管',2,root,-1.031)
    bpy.context.view_layer.update()
    section('20   ·   加工件    /    Hand finishes')
    fg[0].location+=V((-.274,0,.124));fg[0].rotation_euler.z-=rad(16.)
    fg[0].scale=(1.169,)*3
    fitting(fg,root)
    remove_group(fg[0],('Saddle /','Seat clamp'))
    remove_group(mid[0],('Rear rack',))
    remove_group(lt[0],('Saddle /',))
    for prt in [mid[0],up[0]]:
        for chair in prt.children:
            if chair.name.startswith('Saddle /'):
                for o in chair.children:
                    if o.name.startswith(('Skin','Saddle skirt','Leather gusset')):iron.assign(o,'Ribbed grip')
    leftcap=group('末端短把  /  Curved grip',(-2.759,-.82,-.488),(13.,24.,-26.),root,sz=.06)
    rod('Grip',(-.033,.0,.0),(.08,.0,.0),.024,'Ribbed grip',17,leftcap,.006)
    pd.spin_parts('Reverse clamp','y',(.014,-.01,-.021),.028,.056,IRON,leftcap,16)
    bpy.context.view_layer.update()
    hook=leftcap.matrix_world.inverted()@lt[0].matrix_world@V((-.234,.015,.571))
    curve('Stem',[(-.04,.0,.011),(-.067,.036,-.083),(-.081,.072,-.147),(-.081,.117,-.166),hook],.0091,'Faint alloy',leftcap,soft=True)
    bar=leftcap.matrix_world.inverted()@lt[0].matrix_world@V((.423,.0,.362))
    curve('Return bar',[hook,hook+V((.061,.0,-.014)),bar+V((-.061,.0,.221)),bar],.0084,'Condensation',leftcap,soft=True)
    rod('Stem',(0,0,0),(.164,.18,-.04),.011,IRON,18,leftcap)
    curve('Return hood',[(-.011,.0,.003),(-.051,.009,.019),(-.064,.037,-.061),(-.084,.066,-.121),hook],.0061,'Condensation',leftcap,soft=True)
    rod('Connector',(.011,0,-.015),(.139,.062,-.02),.012,'Baked enamel',16,leftcap)
    leftcap.parent=lt[0];leftcap.matrix_parent_inverse=lt[0].matrix_world.inverted()@root.matrix_world
    carrier_insert(main,root)
    back=backlit_bar(mid,root)
    saddle_springs(up[0])
    saddle_springs(mid[0])
    upperbar=horn(up,root,'up',width=.0141)
    lamp=group('中央车灯   /   Barrel',(.494,0,.631),p=up[2].parent,sz=.044)
    pd.spin_parts('Headlamp shell','x',(.0,.0,.0),.058,.093,'Baked enamel',lamp,24)
    pd.spin_parts('Lens','x',(.051,.0,.0),.053,.013,STEEL,lamp,28)
    horn(mid,root,'mid',width=.0119)
    crossbar=horn(cross,root,'cross',width=.0111)
    crossbar.scale=(1.013,.992,1.013)
    horn(rt,root,'lone',width=.0146)
    shelf=rack_top(up)
    shelf.location.x=-.643;shelf.location.z=.427
    shelf.scale=(1.129,.861,1.111)
    shelf.rotation_euler.z=rad(-11.)
    up[3].location.z=.057;up[3].location.x=-.501
    up[3].rotation_mode='XYZ'
    for o in up[0].children:
        if o.name.startswith(('Rear fender',)):o.location.z+=.057;o.location.x+=.034
    for j in [-1,1]:
        rod('Seat support',(-.501,j*.055,.057),(-.218,j*.102,.567),.012,'Baked enamel',12,up[0])
        rod('Axle brace',(-.501,.061*j,.057),(-.535,.058*j,.0),.017,'Baked enamel',14,up[0])
    up[3].scale=(1.083,1.083,1.083)
    up[2].scale=(1.046,1.046,1.046)
    for ob in up[0].children:
        if ob.name.startswith('Rear fender'):ob.scale=(1.088,1.088,1.088)
        if ob.name.startswith('Saddle /'):ob.location.z-=.042;ob.scale=(1.335,1.14,1.409)
    for ob in mid[0].children:
        if ob.name.startswith('Saddle /'):ob.location.z-=.031
    basket=next(o for o in mid[2].parent.children if o.name.startswith('Basket /'))
    basket.scale=(.887,.947,.817);basket.location=(.593,0,.383)
    # Narrow open wire frame instead of the dense woven carrier on the other bikes.
    remove_group(basket,('Warp','Weft','Perforated tray'))
    for k in (-1,1):
        for j in (-1,1):
            rod('Corner wire',(.111*k,.11*j,.0),(.161*k,.188*j,.237),.0043,STEEL,12,basket)
            rod('Fork stay',(.111*k,.11*j,.0),(-.056,.05*j,-.446),.0046,'Clamp enamel',12,basket)
        rod('Base tie',(.104*k,-.117,.004),(.104*k,.117,.004),.0037,ALU,12,basket)
    rim('Waist band',(.001,.001,.125),.288,.316,.029,.0036,ALLOY,basket,(90,0,0))
    remove_group(cross[2].parent,('Basket /',))
    remove_group(cross[0],('Rear rack','Saddle /'))
    remove_group(side[0],('Saddle /',))
    remove_group(side[0],('Rear rack',))
    case=delivery(rear,root)
    darkseat,darkgrip=folded_bike(rear,root)
    remove_group(main[0],('Rear rack','Rear fender','Saddle /','Seat clamp'))
    # A hinged, folded seat lies within the main frame.
    cushion=pd.seat(main[0])
    if not cushion:cushion=next(o for o in main[0].children if o.name.startswith('Saddle /'))
    cushion.location=(-.191,.0,.324);cushion.rotation_euler.y=rad(21.1)
    # The headlamp remains on the rack. Its unused long control tail is clipped to the carrier.
    remove_group(rt[0],('Cable',))
    # The bar rises from a diagonally returned stem just inside the frame edge.
    rt[0].location+=V((.354,0,-.271))
    # Lean beneath the hoods at the lower right, while retaining their position in the gate.
    ends=next(q for q in rt[2].parent.children if q.name.startswith('车把'))
    bpy.context.view_layer.update()
    left=worldpin('loneC',rt[2].parent,root)
    ends.location=left
    remove_group(rt[2].parent,('Forged stem','Head stem',))
    short=group('转角颈管   /   Offset neck',left,p=rt[2].parent,sz=.051)
    elbow=worldpin((1.427,-.536,-1.215),rt[2].parent,root)
    anchor=worldpin((1.692,-.531,-1.461),rt[2].parent,root)
    curve('Bent stem',[left,elbow,anchor,(.393,.0,.57)],.016,'Baked enamel',rt[2].parent,soft=True)
    rod('External diagonal',elbow,anchor,.0233,IRON,18,rt[2].parent)
    ball('Weather seal',elbow,.031,STEEL,16,rt[2].parent)
    remove_group(rt[2].parent,('Brake lever wire',))
    for ob in rt[2].parent.children:
        if ob.name.startswith('Front wheel'):ob.scale=(.893,)*3
    side[1].rotation_euler.z=rad(-38.74)
    remove_group(rear[0],('Cable',))
    for o in main[3].children:
        if o.name.startswith(('Spoke reflector','Rotor')):bpy.data.objects.remove(o,do_unlink=True)
    # The inner stays surround the clear hole through the central wheel.
    core=group('近轮护箍  /   Outboard stay',(-.535,.0,.0),p=main[0],sz=.052)
    for j in (-1.,1.):
        rod('Forward rail',(.002,.072*j,.021),(.243,.103*j,.39),.006,STEEL,12,core)
        pd.spin_parts('Axle skirt','y',(.0,.076*j,.0),.043,.013,'Baked enamel',core,24)
    for wheel in [lt[3],lt[2]]:
        angular_reflector(wheel,6,[(121.,191.)],'Faint alloy','Washed tip')
    angular_reflector(side[2],6,[(-29.,52.)],'Condensation','Thread of light')
    # Extra attachments on raking-light side. A folded fork with a slotted
    # dropout crosses the lower wheel before its two feet meet the mudguard.
    saddle_bow=group('前叉与挂钩   /   Fork crown',(-.122,.402,-.491),p=root,sz=.071)
    for j in [-1,1]:
        p0=(.039,.055*j,-.019);b0=(.713,.082*j,-.132)
        curve('Knee',[p0,(.086,.064*j,.0),(.196,.071*j,.127),(.439,.094*j,.011),b0],
              .0314,'Baked enamel',saddle_bow,soft=True)
        rod('Spur',p0,(-.074,.039*j,.293),.014,'Clamp enamel',16,saddle_bow)
        rod('Bright blade',p0,(-.196,j*.012,-.434),.0111,'Faint alloy',14,saddle_bow)
        pd.spin_parts('Riveted joint','y',p0,.034,.022,'Baked enamel',saddle_bow,24)
    rod('Binder',(-.074,.0,.287),(-.112,-.023,.331),.024,'Baked enamel',16,saddle_bow)
    saddle_bow.parent=cross[0];saddle_bow.matrix_parent_inverse=cross[0].matrix_world.inverted()@root.matrix_world
    angular_reflector(rear[2],4,[(131.,216.)],'Condensation','Planished edge')
    angular_reflector(rear[3],3,[(146.,204.)],'Condensation','Planished edge')
    angular_reflector(cross[3],1,[(49.,144.)])
    for rig0,scatter,cut in ((up,.036,.24),(mid,.009,.63),(main,.029,.46),(rear,1.01,.32),
        (cross,.071,.74),(side,.439,.741),(rt,.012,.027),(lt,.893,.519),(fg,.016,.937)):
        passes.pair(rig0[0],scatter,cut)
    passes.pair(case,.066,1.709)
    passes.pair(back,.149,.824)
    passes.pair(leftcap,.193,.634)
    passes.pair(saddle_bow,.196,.358)
    for part in (lt[0],lt[2].parent):
        for ob in part.children:
            if ob.name.startswith(('Down tube','Top tube','Chain stay','Blade','Head tube')):iron.assign(ob,'Faint alloy')
    passes.slash(saddle_bow,2.106)
    for ob in leftcap.children:
        if ob.name.startswith('Return hood'):passes.pair(ob,.113,.218)
        if ob.name.startswith(('Stem','Return bar')):
            passes.pair(ob,.192,.081);iron.assign(ob,'Planished edge')
    for ob in (lt[2].parent,lt[0]):
        for part in ob.children:
            if part.name.startswith(('Down tube','Seat stay','Blade','Seat tube')):
                passes.pair(part,.472,.12);iron.assign(part,'Washed tip')
    for ob in (lt[3],lt[2]):
        for part in ob.children:
            if part.name.startswith(('32 × crossed spokes',)):iron.assign(part,'Thread of light')
            if part.name.startswith(('Tyre','Double walled rim','Reflective bead')):passes.pair(part,.939,.497)
    passes.slash(lt[3],.917);passes.slash(lt[2],.462)
    for wheel in [lt[2],lt[3],side[2]]:
        for ob in wheel.children:
            if ob.name.startswith('出光段'):passes.pair(ob,.137,.067)
    for ob in fg[0].children:
        if ob.name.startswith('Rear wheel'):iron.split_rim(ob,'Charcoal rim','Black spokes')
    passes.pair(up[2].parent,.619,.427)
    passes.pair(next(q for q in up[2].parent.children if q.name.startswith('车把')),.037,.182)
    passes.pair(up[2],1.097,.173)
    passes.pair(main[2].parent,.561,.398)
    passes.pair(rear[2],1.041,.087)
    passes.pair(rear[3],.992,.117)
    passes.pair(cross[2],.611,.477)
    passes.pair(main[3],.024,.687)
    for ob in main[3].children:
        if ob.name.startswith('32 × crossed spokes'):iron.assign(ob,'Soft spokes')
    passes.pair(cross[3],.867,.552)
    passes.pair(side[2],.932,.431)
    passes.pair(rt[2],.337,.088)
    passes.pair(shelf,.026,.394)
    for part in main[0].children:
        if part.name.startswith(('Seat stay', 'Chain stay')):part.scale.x*=1.13
    # The dark bead is pronounced on the tyre towards camera.
    torus('Tyre shoulder',(.0,0,.0),.327,.0287,pd.TYRE,112,main[3],(90,0,0),s=18)
    # The bag and its rack are rigidly attached to the outboard carrier.
    for group0 in main[0].children:
        if group0.name.startswith('近轮箱架'):
            group0.scale=(1.128,1.052,1.219)
            for part in group0.children_recursive:
                if part.name.startswith(('Welded arch','Rail','Rack tie','Lattice rail')):iron.assign(part,'Ribbed grip')
    passes.slash(case,.721)
    passes.slash(darkseat,5.721);passes.slash(darkgrip,6.335)
    passes.slash(rear[2],.134);passes.slash(rear[3],.112)
    passes.slash(side[2],.031);passes.slash(cross[3],.084)
    passes.slash(up[2],.327)
    for f,b in [(rear[2].parent,1.333),(side[2].parent,1.771),(lt[0],1.213)]:
        for part in f.children:
            if part.name.startswith(('Front fender','Rear fender')):passes.slash(part,b)
    for part in cross[0].children:
        if part.name.startswith(('Top tube','Seat tube','Seat clamp','Seat stay','Main rail','Cable')):passes.pair(part,.53,.261)
    for part in side[0].children:
        if part.name.startswith(('Seat tube','Top tube','Head tube','Saddle /')):passes.pair(part,.87,.43)
    for part in side[2].parent.children:
        if part.name.startswith(('Raised bar','Clamp','Grip','Lever','Head stem','Stem neck','Bell','Dynamo','Lens','Knarled','Brake lever wire')):
            passes.pair(part,1.26,.046)
    for part in cross[2].parent.children:
        if part.name.startswith('车把'):passes.pair(part,.025,.741)
    for part in main[0].children:
        if part.name.startswith(('Chain stay','Seat stay','Chain cover')):passes.pair(part,.046,.317)
    for part in (side[2],side[3],fg[2],fg[3]):
        for ob in part.children:
            if ob.name.startswith(('32 × crossed spokes',)):iron.assign(ob,'Black spokes')
    for part in main[0].children:
        if part.name.startswith('Seat tube'):passes.pair(part,.231,.371)
    for part in lt[0].children:
        if part.name.startswith('Saddle'):passes.pair(part,.171,.47)
    for piece in (fg[0],mid[0]):
        for ob in piece.children:
            if ob.name.startswith('Saddle /'):ob.scale=(1.057,1.136,1.241)
    for part in rear[0].children:
        if part.name.startswith(('Saddle','Seat tube','Seat stay','Top tube')):passes.pair(part,1.16,.083)
    for part in rear[2].parent.children:
        if part.name.startswith(('Raised bar','Clamp','Grip','Lever','Head stem','Stem neck','Bell','Dynamo','Lens','Knarled','Brake lever wire')):
            passes.pair(part,1.36,.071)
    passes.slash(lamp,4.701)
    for part in (side[2],lt[3],lt[2]):
        for ob in part.children:
            if ob.name.startswith('出光段'):passes.pair(ob,.127,.097)
        for ob in part.parent.children:
            if ob.name.startswith('Front fender'):passes.pair(ob,1.011,.196)
    passes.pair(lamp,.072,.721)
    passes.pair(darkseat,.947,.271)
    passes.pair(darkgrip,.973,.091)
    passes.pair(side[3],.216,.987)
    for ob in side[2].parent.children:
        if ob.name.startswith(('Front fender','Blade','Head','Basket /')):passes.pair(ob,1.186,.036)
    passes.slash(rear[3],.019)
    passes.slash(rear[2],.024)
    passes.slash(main[2],.851)
    for ob in up[0].children:
        if ob.name.startswith(('Head tube','Step-through')):passes.slash(ob,1.941)
    for ob in up[2].parent.children:
        if ob.name.startswith('Forged stem'):passes.slash(ob,2.519)
    for a0 in (up[2].parent,mid[2].parent):
        for o in a0.children:
            if o.name.startswith('车把'):
                for q in o.children:
                    if q.name.startswith(('Handgrip','Rise and','Grip rib','Blade','Lever','Pivot','Grip collar')):passes.pair(q,.014,.819)
    for ob in mid[0].children:
        if ob.name.startswith('Saddle /'):passes.pair(ob,.023,.934)
    for part in (rear[2],rear[3],cross[3]):
        for ob in part.children:
            if ob.name.startswith(('出光段','Nipples')):passes.pair(ob,.217,.046)
            if ob.name.startswith('32 × crossed spokes'):passes.pair(ob,1.317,.017)
            if ob.name.startswith(('Spoke reflector','Rotor')):bpy.data.objects.remove(ob,do_unlink=True)
    extra=iron.gleam('湿亮铜丝',3.79,.411,.213,.841)
    iron.returned_light(extra,None,(-.622,.32,.709),floor=.015,level=.693,hi=.845,rim=.526,lower=1.417)
    for ob in basket.children:
        if ob.name.startswith(('Basket rim','Waist band','Corner wire','Base tie','Fork stay')):iron.assign(ob,extra)
    for part in (up[3],mid[3]):
        for ob in part.children:
            if ob.name.startswith(('32 × crossed spokes','Reflective bead')):iron.assign(ob,extra)
    hinges(main,up,root)
    for ob in mid[0].children:
        if ob.name.startswith('Saddle /'):
            for part in ob.children:
                if part.name.startswith(('Skin','Leather gusset','Saddle skirt')):iron.assign(part,'Dry rubber')
    return up,mid,main,rear,cross,side,rt,lt,fg

def stream(root):
    section('24   ·   背层细管    /   Downstage')
    layouts=[
        (-2.136,.99,.471,-18,-7,128,.976,6,-16),
        (-2.538,.696,-.412,31,14,132,1.024,1,27),
        (-1.246,1.224,-.431,17,14,-62,.898,4,11),
        (-1.416,-.039,-1.027,28,-36,93,.913,3,1),
        (-.67,-.347,-1.313,12,18,41,1.154,4,37),
        (-.34,-.799,-1.576,44,21,55,.977,3,19),
        (-1.349,-.864,-1.452,18,19,164,.932,1,-38),
        (-1.833,-.051,-1.613,-6,14,-28,1.021,9,-18),
        (-2.429,.341,-1.21,-14,-13,-58,1.113,0,73),
        (-2.882,.781,-.951,-29,17,133,.879,6,-33),
        (-.331,.913,-1.72,12,-25,-94,1.12,1,-16),
        (.611,-.395,-1.987,36,34,65,1.007,0,-37)]
    for j,u in enumerate(layouts):
        x,y,z,i,b,h,f,kind,st=u
        a,t,front,rear,drive=pd.bike('捆扎车架   %02d'%(j+1),(x,y,z),(i,b,h),root,idx=kind,speed=.277*(-1)**j)
        a.scale=(f,f,f);t.rotation_euler.z=rad(st)
        air,cast=[(1.063,.18),(1.047,.24),(.937,.461),(.024,.949),(.103,.87),(.041,.92),
                  (.017,.842),(.22,.88),(.64,.54),(1.021,.36),(.39,.57),(.514,.35)][j]
        passes.pair(a,air,cast)
        if j in (0,1):
            passes.slash(rear,.157);passes.slash(front,.079)
            saddle=next(o for o in a.children if o.name.startswith('Saddle /'))
            passes.slash(saddle,2.514);passes.pair(saddle,1.098,.033)
        if j in (0,1,9):
            for wh in [front,rear]:
                iron.split_rim(wh,'Charcoal rim','Soft spokes')
            for part in [a,front.parent]:
                for ob in part.children:
                    if ob.name.startswith(('Grip','Lever','Raised bar','Head tube','Seat','Stem','Head stem')):passes.pair(ob,1.128,.117)
        if j==0:
            for h0 in [a,front.parent]:
                for q in h0.children:
                    if q.name.startswith(('Top tube','Chain cover','Seat tube','Seat stay','Head tube','Rear rack','Chain stay','Main rail','Blade','Step-through','Down tube')):
                        passes.pair(q,1.273,.033)
                for ob in h0.children:
                    if ob.name.startswith(('Saddle /','Raised bar','Rear rack','Bell','Dynamo','Lens','Lever','Stem neck','Grip','Clamp','Knarled','Brake lever wire','Head stem')):
                        passes.pair(ob,1.473,.0);passes.slash(ob,.0)
            for ob in front.parent.children:
                if ob.name.startswith('Front fender'):passes.slash(ob,1.77);passes.pair(ob,.908,.079)
            angular_reflector(front,2,[(95,153)],'Faint alloy','Soft spokes')
        if j in (3,7,8,9):
            iron.split_rim(front,'Charcoal rim','Black spokes');iron.split_rim(rear,'Charcoal rim','Black spokes')
    section('25   ·   线束缆与扎带   /   Tethers')
    for j in range(3):
        path=[(-1.718,-.638,-.691+j*.026),(-1.751,-.38,-.118),(-1.521,-.114,.137),(-1.396,.157,.274),
              (-.974,.32,.11),(-.548,.516,-.106),(-.272,.701,-.31),(-.173,.615,-.438)]
        curve('Brake bundle',[(x+j*.012,y,z)for x,y,z in path],.0036,CABLE,root,res=1,soft=True)
    # Crossed elastic luggage ties.
    for k in [-1,1]:
        cord('Bungee',(-1.641+k*.123,-.719,-.21),(-.661,.342,-.011),.031,.0045,'Clamp enamel',root)

def light_setup(root):
    section('30   ·   逆光与高光条    /   Silver returns')
    area('Chrome flash',(-1.897,-.28,1.972),(-1.674,-.721,-.224),57,.156,.048,p=root)
    area('Canopy',(-.421,-1.267,1.036),(-1.342,-.771,-.541),34,.141,.035,p=root)
    area('Arc light',(.789,1.02,.93),(-.886,-.816,-.357),146,.133,.067,p=root)
    area('Understrip',(-2.909,.791,-.551),(-2.317,-.227,-1.023),522,.129,.381,p=root)
    area('Saddle edge',(-2.381,-.307,.947),(-1.925,-.722,.257),29,.081,.079,p=root)
    area('Above right',(1.443,2.815,2.517),(-.347,.157,-.237),346,.088,1.636,p=root)
    area('Haze backlight',(-2.231,2.7,1.191),(-1.18,.0,.0),203,.529,.174,p=root)
    area('Rear edge',(-4.354,.14,1.817),(-2.031,.111,-.716),134,.087,.416,p=root)
    area('Front bevel',(-2.167,-1.854,1.961),(-1.54,-.931,-.467),15,.36,.212,p=root)
    area('Lower edge',(-.041,1.14,.098),(-.764,-.21,-1.111),18,.256,.043,p=root)
    area('Hood rim',(-1.991,.61,1.812),(-1.479,-.934,-.481),431,.151,.036,p=root)
    area('Twin bead',(-3.157,-.221,.671),(-2.19,-.871,-.884),77,.078,.058,p=root)
    area('High basket',(-2.337,-.257,1.071),(-2.083,-.701,-.264),23,.041,.047,p=root)
    area('Ends',(2.256,.081,-.527),(1.402,-.543,-1.014),236,.092,.056,p=root)
    spot('Handle glint',(-3.428,-1.016,.947),(-1.801,-.501,.017),103,31,.071,.511,p=root)
    spot('Pannier',(2.183,-1.154,1.053),(.341,.61,-.469),38,61,.061,.624,p=root)
    for n,p,v,w,h,i in [
        ('Ribbon A',(-2.066,1.117,2.721),(-1.41,-.161,.0),3.184,.12,12.4),
        ('Ribbon B',(-2.912,-.141,.327),(-1.073,-.37,-1.101),.079,2.131,12.7),
        ('Spoke glint',(-1.516,2.44,-.827),(.111,1.131,-.813),.171,2.61,7.9),
        ('Left strip',(-3.078,-.711,1.336),(-1.728,-.137,-.5),.251,1.891,4.3),
        ('Negative fill',(.846,.641,1.331),(-.208,-.733,.0),3.91,.177,5.4)]:
        o=pd.catchlight(n,p,v,w,h,i);o.parent=root
def paint():
    pd.palette_cycle();iron.metal_set()
    mat('Dry rubber',.003,.0,.803,.113,79.,grain=.336)
    mat('Baked enamel',.081,.751,.224,.019,98.,grain=.217)
    mat('Clamp enamel',.066,.758,.372,.034,113.,grain=.274)
    mat('Ribbed grip',.011,.021,.557,.132,89.,grain=.506)
    mat('Canvas',.016,.112,.571,.15,73.,grain=.415)
    soft=iron.gleam('Washed tip',5.51,.322,.311,.756)
    iron.returned_light(soft,None,(.52,-.091,.842),.046,.818,.618,.376,1.66)
    chip=iron.gleam('Planished edge',9.73,.503,.184,.847)
    iron.returned_light(chip,None,(.41,-.34,.861),.293,.818,.593,.387,1.66)
    faint=iron.gleam('Faint alloy',2.92,.276,.269,.723)
    threads=iron.gleam('Soft spokes',2.34,.234,.37,.617)
    iron.returned_light(faint,None,(.646,.126,.719),.013,.793,.637,.362,1.12)
    iron.returned_light(threads,None,(-.817,.226,.614),.031,.743,.562,.315,1.12)
    mat('Charcoal rim',.065,.734,.376,.021,96.,grain=.392)
    mat('Black spokes',.035,.621,.479,.025,128.,grain=.373)
    wall=iron.gleam('Condensation',27.613,.329,.139,.795)
    needles=iron.gleam('Thread of light',13.778,.461,.211,.822)
    iron.returned_light(wall,None,direction=(.797,.15,.644),floor=.086,hi=.693,level=.557,rim=.392,lower=1.12)
    iron.returned_light(needles,None,direction=(-.694,.318,.786),floor=.019,hi=.812,level=.423,rim=.313,lower=1.11)
    for n,k in [(pd.RIM,1.483),('Polished spokes',1.733),(ALLOY,1.378),(STEEL,1.212),(pd.BIKE,.677),
                ('Bicycle hub',1.07),('Commuter',.791),('Burnished paint',.604),('Baked enamel',.364),(pd.SILK,.66),('Carrier',1.49)]:
        iron.returned_light(n,k,(-.648,.363,.708),floor=.0,hi=.958,level=.781,rim=.419,lower=.0)
def optical():
    # Depth anchors for foreground haze. All optical parameters are keyable Blender properties.
    board('逆光体积   /   Scattered light','crown_beam',.643,.211,amount=1.,hot=.756,cold=.122,w=.914,h=1.37,
          drift=.736,seed=24,texture=.065,fall=.312,near=M.FOCUS-.038,range_m=1.731,
          angle=[(846,21.8),(856,19.6),(863,18.1)],distance=.266,shadow=2.7,radius=.0029,oblique=.531,
          cover=.719,core=.337,scale_rays=1.,feather=.014)
    board('左边逆流   /   Far veil','crown_mist',.157,.493,w=.173,h=.622,near=M.FOCUS-.724,fall=.533,angle=-24.,
          amount=[(846,.624),(852,.52),(859,.318),(863,.191)],seed=629,speed=1.08,spread=.47)
    board('边缘回卷   /   Foil','crown_mist',.081,.732,w=.213,h=.481,near=M.FOCUS-1.27,fall=.428,angle=-16.,
          amount=[(846,.318),(853,.393),(863,.099)],seed=835,speed=.864,spread=.472)
    board('右侧穿光   /   High veil','crown_mist',.587,.536,w=.197,h=.226,near=M.FOCUS+.116,fall=.571,angle=24.,
          amount=[(846,.328),(852,.512),(856,.664),(863,.191)],seed=387,speed=1.03,spread=.302)
    board('高反差底片  /   High gamma','silver',.5,.5,contrast=1.481,amount=1.176)
    board('散射条纹  /  Crossing bands','crown_rays',.5,.5,distance=.106,radius=.00271,amount=2.112,
           angle=[(846,21.6),(853,19.),(863,17.8)],oblique=.574)
    board('侧光填充   /   Side bank','crown_fill',.108,.694,w=.167,h=.464,angle=-6.,amount=[(846,.838),(851,.863),(856,.773),(863,.473)],
          seed=106,speed=1.443,spread=.388,white=.856)
    board('暗面投影   /   Street umbra','crown_shadow',.493,.813,w=.298,h=.411,
          drift=[(846,-.051),(852,-.011),(863,.084)],amount=.857,fall=.193,seed=46)
    board('乳剂   /   Reversal diffusion','diffusion',.5,.5,soft=.173,radius=.00097,flare=.017,halo=.062)
def build():
    s=rig('24  •  逆光车群',846,863,108,.000371)
    s['grain']=.811;s['contrast']=1.42;s['glare']=.576;s['exposure']=-1.478;s['vignette']=.179
    s.cycles.adaptive_threshold=.026;s.cycles.adaptive_min_samples=11;s.cycles.sample_clamp_indirect=7.8
    s.cycles.blur_glossy=.183;s.cycles.filter_width=1.131;s.render.motion_blur_shutter=.181
    root=group('01  /  光轴与堆栈',(0,0,5.31),(-16.3,0,0),c=G.ctrl,sz=.613)
    root['edit']='车群和相机共用局部基准。单独改变下层车群可以移动模型。'
    crown=group('02  /  车群总控',p=root,sz=.414)
    setup_camera(root);paint()
    cluster(crown);commuter_low(crown);stream(crown);light_setup(root);optical()
    passes.attach(s,True)
    mark(846,'转入逆光');mark(852,'上排车架转正');mark(857,'边缘透光');mark(863,'雾线切出')
    finish(frame=852)
