"""The underpass. Pavers, metal treads, junction cabinet, lamps, the receding
six-cell signal and handrails remain ordinary, separate world-space objects.
Only the camera introduces optical curvature.
"""
from rig import *
from cycle_iron import gleam
from pedal import catchlight

def stone():
    mat('Night asphalt',.038,.138,.699,.378,49.,grain=.902)
    mat('Washed paver',.267,.073,.635,.276,87.,grain=.526)
    mat('Step stone',.292,.041,.536,.161,77.,grain=.523)
    mat('Nosing',.347,.668,.463,.291,68.,grain=.791)
    mat('Metal tread',.111,.271,.433,.274,64.,grain=.756)
    mat('Rail zinc',.363,.89,.213,.019,81.,grain=.379)
    mat('Mast black', .077,.667,.31,.099,49.,grain=.513)

def paving():
    section('10  ·  广场     /   Paving')
    g=group('地砖网格  /  Pavement courses',(2.05,2.327,0.),(0,0,-42.36),sz=.43)
    w=.614;l=.876
    plane('柏油路  /  Rough macadam',(0.,2.,-.063),59.,45.,'Night asphalt')
    # The architecture casts two matte shadows across the landing.
    # Light flags stay outside the camera layer, including during a fisheye inspection.
    for label,where,extent,angle in [
       ('Canopy cut',(-1.319,1.196,.641),(1.981,1.634,.103),-6.7),
       ('Left wall',(-1.991,2.534,.717),(1.111,.783,.076),-27.),
       ('Wall on right',(3.635,1.726,.956),(1.556,4.714,.084),-21.),
       ('Right threshold',(2.971,4.772,.813),(1.826,1.114,.066),21.)]:
        b=box(label,where,extent,'Pitch',.012,rot=(0.,0.,angle))
        b.visible_camera=False;b.visible_glossy=False
    # Geometric joints and bevels catch the pool of light at the bottom edge.
    for j in range(-11,6):
        for i in range(-12,11):
            v=V(((i+.5)*w,(j+.5)*l,0))
            x=2.05+.739*v.x+.674*v.y;y=2.327-.674*v.x+.739*v.y
            if y>6.41-.237*x or x<-5.276 or x>6.291:continue
            box('瓷砖 %02d %02d'%(j+10,i+11),(*v.xy,-.032+random.uniform(-.0017,.0018)),(w-.015,l-.018,.061),'Washed paver',.0037,g,seg=1)
    # Tarmac band beyond the back edge of the landing.
    apron=group('Road lip',(-.337,3.944,.002),(0,0,-3.11))
    box('Gravel',(.0,1.51,0.),(11.07,2.962,.024),'Night asphalt',.002,apron)
    # Asphalt shoulder and a line of dressed stones, all in world space.
    # The seam changes its curvature naturally as it nears the edge of the lens.
    mat('Fine chips',.097,.198,.716,.519,88.,grain=.948)
    bank=group('边沟   /   Road shoulder',(-2.434,2.858,.021),(0.,0.,34.6),sz=.27)
    box('New asphalt',(-.56,1.531,0.),(6.938,3.167,.018),'Fine chips',.002,bank)
    for n in range(9):
        box('Curb stone',(-2.291+n*.532,-.056,.0),(.521,.064,.017),'Step stone',.003,bank)
    random.seed(203127)
    for n in range(1411):
        pebble=ball('Chip',(random.uniform(-2.44,1.93),random.uniform(.018,.814),.0091),
             .0081,random.choice(['Concrete','Nosing','Damp','Step stone']),5,bank)
        q=random.uniform(.45,1.341);pebble.scale=(q,q*.962,q*.582)
    flag=box('Street shutter',(-2.34,3.728,1.113),(3.97,1.681,.121),'Pitch',.012,rot=(0.,0.,22.3))
    flag.visible_camera=False;flag.visible_glossy=False
    sky=area('Across grit',(-3.216,2.347,.57),(-3.423,2.921,.0),129,2.223,.319)
    power(sky,(814,10.2),(820,43.),(830,47.3),(838,39.6),(845,54.7))
    dash=area('Stones along the rail',(-2.006,3.209,.517),(-2.245,3.424,.0),63,1.144,.19)
    power(dash,(814,13.),(820,52.4),(833,45.2),(838,54.2),(842,50.2),(845,46.7))
    hit=area('Strip across back edge',(-3.081,2.453,.669),(-3.483,3.568,.0),111,.91,.152)
    power(hit,(814,3.61),(819,39.08),(835,45.9),(842,55.7),(845,65.6))
    # A shutter above the near kerb cuts off the light across the paving.
    b=box('Column shadow',(-1.438,2.812,.61),(1.52,.477,.031),'Pitch',.007,rot=(0.,0.,26.))
    b.visible_camera=False;b.visible_glossy=False
    kerb=group('路缘踏口   /   Kerb cut',(-2.731,2.214,.012),(0,0,30.27),sz=.19)
    box('Inset road bed',(-.669,.363,0.),(1.964,.648,.04),'Fine chips',.004,kerb)
    box('Flagstone',(.582,.167,.009),(.408,.665,.057),'Metal tread',.004,kerb)
    box('Short reveal',(.356,.266,.011),(.017,.614,.023),'Night asphalt',.002,kerb)
    for j in range(6):
        box('Curb break',(-1.483+j*.289,.017,.023),(.264,.032,.034),'Metal tread',.0027,kerb)
    # Central drain and expansion cover plates.
    for j in range(3):
        h=group('Rain drain '+str(j),(-1.4+j*.477,3.821-.04*j,-.048),(0.,0.,-6.))
        box('Well',(0,0,0),(.469,.193,.041),DARK,.008,h)
        for k in range(17):
            box('Cast grate',(-.219+k*.027,.0,.024),(.011,.182,.023),IRON,.002,h)
    # Each dirt inclusion is a small opaque piece of aggregate.
    for i in range(219):
        x=random.uniform(-2.61,3.43);y=random.uniform(1.23,4.12)
        if x<-1.26 and y<2.:continue
        ob=ball('Loose aggregate',(x,y,-.0002),.0029,random.choice(['Concrete',IRON,'Damp']),6)
        ob.scale=(random.uniform(.3,2.3),random.uniform(.23,1.83),random.uniform(.17,.68))

def stairs():
    section('11  ·  台阶与钢扶手    /   Stairs')
    # High landing at left, six risers, separate inset panels, strips and screws.
    g=group('左侧楼梯  /  Subway stair',(-4.332,1.215,0.),(0,0,30.27),sz=.33)
    width=4.108;run=.334;rise=.097
    mat('Grip mat',.054,.116,.589,.213,142.,.28,.769)
    mat('Worn grip',.076,.104,.497,.247,97.,.27,.862)
    mat('Washed cement',.174,.073,.577,.314,43.,.32,.881)
    mat('Rolled black strip',.048,.516,.371,.272,64.,.29,.61)
    mat('Punched clamp',.168,.593,.427,.237,112.,.53,.847)
    mat('Tarnished edge',.237,.562,.49,.461,95.,.58,.91)
    # Feed the mottled albedo of the paving back through the soft return,
    # so chipped concrete and the aluminium trim keep their own grain.
    for material_name,level,base in [('Nosing',.974,.347),('Metal tread',.214,.111),
            ('Worn grip',.174,.076),('Grip mat',.078,.054),('Punched clamp',.339,.168),
            ('Tarnished edge',.832,.237),('Washed cement',.315,.174),('Rolled black strip',.114,.048)]:
        shader=bsdf(material_name)
        slate=material(material_name)
        slate.cycles.emission_sampling='NONE'
        slate.node_tree.links.new(shader.inputs['Base Color'].links[0].from_socket,shader.inputs['Emission Color'])
        shader.inputs['Emission Strength'].default_value=level/base*(.818 if G.lo==814 else 1.)
    zinc=gleam('Inset seam',.46,.395,.31,.66)
    cool=gleam('Rail abrasion',.841 if G.lo>814 else .037,.452,.243,.837)
    # Horizontal sections are measured in metres on the local planes of the
    # six steps, so perspective comes from the camera. The end of each insert
    # and its loosely aligned fastening clamp are separate pieces.
    grad=(.076,.075,.071,.063,.055,.044)
    for i in range(6):
        depth=(i-.5)*run;z=(6-i)*rise
        unit=group('踏步 %d    /    Step'%(i+1),(depth,.0,z),p=g,sz=.096)
        box('Concrete return %02d'%(i+1),(0.,-width/2,-z*.5-.036),(run+.002,width,z+.057),'Step stone',.008,unit)
        box('Aluminium edge',(.157,-width*.5,0.),(.064,width+.008,.021),'Nosing',.005,unit)
        box('Return lip',(.168,-width*.5,-.023),(.041,width,.021),'Metal tread',.003,unit)
        for j in range(4):
            box('Milled groove',(.136+.0136*j,-width*.5,.011),(.0039,width,.0027),'Punched clamp' if j!=2 else 'Rolled black strip',.0004,unit,seg=1)
        box('Pale concrete',(-.025,-.415,-.001),(.299,.771,.014),'Washed cement',.006,unit)
        box('End cap',(-.011,-.012,.006),(.332,.022,.027),'Tarnished edge',.003,unit)
        # A shorter auxiliary mat at the end, and two folded steel corner flanges.
        carrier=group('调整片  /  Inset support',(-.022,-1.348+.012*i,.009),p=unit,sz=.043)
        box('Recess',(.0,-.06,.0),(.277,1.068,.013),'Rolled black strip',.003,carrier)
        box('Rubber',(-.031,.162,.016),(.185,.597,.033),'Worn grip',.003,carrier)
        box('Pressed rib',(.071,.119,.024),(.033,.677,.026),'Metal tread',.004,carrier)
        for j in range(3):
            c=-.432+j*.138
            box('Inset pad',(.0,c,.017),(.221,.108,.026),'Worn grip',.005,carrier)
            box('Bead',(-.018,c+.058,.024),(.247,.012,.009),'Tarnished edge',.001,carrier)
        for j in (0,1):
            yy=.474-.861*j
            box('Saddle clip',(-.038,yy,.02),(.149,.092,.037),'Tarnished edge' if j else 'Nosing',.005,carrier)
            cyl('Screw',(-.007,yy,.039),.017,.006,'Rolled black strip',10,carrier)
            box('Slot',(-.007,yy,.043),(.019,.003,.001),STEEL,.0,carrier)
        y0=-2.097+sum(grad[:i])
        for j in range(4):
            y=y0-.661*j
            if y-.079<-width:continue
            L=min(.663,width+y)
            d=group('黑胶踏面 %d   /   Grip'%(j+1),(-.023,y,.011),p=unit,sz=.064)
            box('Drop-in tile',(.0,-L*.5,.0),(.284,L-.016,.022),'Worn grip',.005,d,seg=2)
            box('Rolled edge',(.125,-L*.5,.013),(.019,L,.007),'Rolled black strip',.002,d)
            box('Metal divider',(-.009,.0,.011),(.302,.057,.026),'Nosing',.0036,d,rot=(0,0,11.66-j*.513))
            box('Edge inlay',(-.009,.0,.026),(.298,.024,.002),zinc,.0006,d,rot=(0,0,11.66-j*.513))
            if i==0:
                box('Mat on landing',(-.457,-L*.5,-.015),(.602,L-.018,.031),'Worn grip',.008,d)
                box('Long return',(-.473,-.093,.011),(.586,.053,.027),'Nosing',.0025,d,rot=(0,0,11.1))
            for sd in (-1.,1.):
                cyl('Flush head',(.167,sd*.137,.003),.009,.007,STEEL,8,d)
        # Split boundary plates leave small highlights beside the strip.
        box('Weld',(-.133,y0+.272,.017),(.013,.487,.029),'Tarnished edge',.002,unit)
        box('Notch',(-.028,y0+.103,.017),(.228,.162,.017),'Punched clamp',.002,unit)
        for p in (-.09,.078):
            rod('Clip',(.121,y0+.078+p,.029),(.177,y0+.067+p,.041),.011,STEEL,12,unit)
    box('Upper landing',(-1.36,-width/2,.261),(2.068,width,.586),'Grip mat',.017,g)
    box('Curb',(-1.116,-width/2,.569),(.099,width+.167,.052),'Nosing',.013,g)
    box('Gutter',(-1.29,-width/2,.564),(.132,width,.031),'Night asphalt',.006,g)
    box('Mast plate',(-.628,-2.009,.566),(.477,.462,.028),'Rolled black strip',.018,g)
    box('Service panel',(-.659,-.808,.576),(.319,.456,.028),'Tarnished edge',.008,g)
    # Polished railing with a circular return at each end. The upright sits
    # on the last block, separately from the emergency signal above.
    rail=group('左扶手  /  Stair rail',p=g,sz=.16)
    for x,y,z,dz in [(-.351,-.17,.593,.389),(1.789,-.177,.005,.308)]:
        rod('Post',(x,y,z),(x,y,dz+z),.0214,'Rail zinc',18,rail)
        rod('Hot face',(x+.016,y-.011,z+.031),(x+.016,y-.011,dz+z-.014),.0057,cool if x<0 else STEEL,10,rail)
        cyl('Foot',(x,y,z+.008),.077,.03,IRON,24,rail,b=.004)
        for i in range(3):
            t=TAU*i/3;cyl('Anchor',(x+.054*cos(t),y+.054*sin(t),z+.028),.009,.012,STEEL,6,rail)
    path=[(-.637,-.169,.912),(-.659,-.169,.927),(-.675,-.169,.954),(-.65,-.169,.978),
          (-.603,-.169,.981),(-.371,-.169,.977),(-.258,-.169,.969),(-.083,-.167,.93),
          (.626,-.147,.657),(1.343,-.129,.361),(1.517,-.127,.32),(1.776,-.154,.313),
          (1.967,-.154,.308),(2.009,-.153,.282),(2.012,-.15,.245),(1.98,-.148,.22)]
    curve('Curved return',path,.0221,'Rail zinc',rail,res=4,soft=True)
    curve('Reflected edge',[(x+.016,y-.006,z+.012)for x,y,z in path[6:12]],.00547,cool,rail,res=3,soft=True)
    right=group('右侧连廊   /   Secondary stairs',(1.392,3.733,.0),(0,0,-40.75),sz=.36)
    right.scale=(1.15,.636,1.143)
    tread=gleam('磨亮的侧踏板',.731 if G.lo!=814 else .698,.261,.463,.87)
    mat('Recessed stone',.012,.04,.621,.145,62.,.19,.52)
    for j in range(6):
        z=.114*(j+1);y=.224*j+.113
        box('Dark stair',(0,y,z*.5-.047),(1.433,.23,z+.079),'Recessed stone',.009,right)
        box('Riser',(0,y-.101,z-.003),(1.437,.048,.023),tread,.003,right)
    box('Platform',(0,3.,.279),(1.43,3.336,.79),'Night asphalt',.017,right)
    for sig in (-1,1):
        x=.641*sig
        for y,z in [(-.105,0.),(1.527,.67)]:
            rod('Upright',(x,y,z),(x,y,z+.62),.016,STEEL,16,right)
            rod('Chamfer',(x+.011,y-.011,z+.019),(x+.011,y-.011,z+.398),.0055,tread,10,right)
            cyl('Shoe',(x,y,z+.018),.041,.05,IRON,16,right,b=.005)
        curve('Side rail',[(x,-.171,.515),(x,-.168,.587),(x,-.109,.619),(x,.066,.621),(x,1.323,1.29),(x,1.725,1.29),(x,1.772,1.21)],.0154,'Rail zinc',right,res=2,soft=True)

def mast():
    section('12   ·   指路牌与灯杆    /    Cross street')
    g=group('M • 路口立柱',(-3.847,-.897,.564),(-14.649,6.274,-2.13),sz=.372)
    g.scale=(.715,.715,.715)
    case=gleam('Mast indicator',[(814,.269),(817,.204),(818,.67),(826,.979),(835,1.204),(845,1.976)],.385,.45,.33)
    lathe('Signal mast',(0,0,0),[(.177,0),(.177,.051),(.137,.069),(.13,.19),(.11,.222),(.106,.313),(.092,4.56),(.091,4.91),(.094,4.935),(.097,4.96)],'Mast black',48,g)
    for j,h in enumerate([.228,.373,.55,.619,1.53,1.621,3.713,4.589,4.919]):
        cyl('Lock collar',(0,0,h),.117,.038,STEEL if j%3 else IRON,28,g,b=.004)
    # The cabinet has real thickness, a hinged cover, visible lock and flexible conduit.
    h=group('配电柜  /  Junction box',(.168,.178,1.197),(0,0,86.),g,sz=.143)
    box('Signal control',(0,0,0),(.381,.183,.842),'Mast black',.017,h)
    box('Door panel',(0,-.099,0),(.342,.019,.821),case,.009,h)
    box('Handle',(-.107,-.113,-.056),(.019,.026,.057),IRON,.002,h)
    for j in [-1,1]:
        cyl('Lock bolt',(.08,-.111,j*.385),.012,.008,'Mast black',12,h,(90,0,0))
        box('Piano hinge',(.156,-.093,j*.281),(.014,.026,.133),'Rail zinc',.0018,h)
    curve('Armoured tail',[(.076,-.032,-.436),(.076,-.032,-.591),(.045,-.022,-.664),(-.097,.0,-.66),(-.149,.067,-.576),(-.149,.127,-.47)],.017,STEEL,h,soft=True)
    curve('Flexible supply',[(.014,.0,.461),(.013,0,.689),(.077,.0,.798),(.109,.061,.814),(.109,.234,.591),(.1,.232,.401)],.011,IRON,h,soft=True)
    skirt=gleam('Mast base abrasion',1.349 if G.lo>814 else .28,.278,.354,.74)
    for j in (0,.214,.419,.551):
        cyl('Collar glint',(0,0,j+.016),.179 if not j else .122,.01,skirt,32,g,b=.002)
    rod('Cabinet lower return',(.123,-.094,.025),(.089,-.05,.964),.011,skirt,12,g)
    trace=gleam('Edge tracer',.154,.323,.314,.79)
    rod('Mast glint',(.08,.078,.113),(.056,.081,4.832),.013,trace,10,g)
    rod('Conductor',(.113,-.136,.241),(.083,-.124,4.771),.014,trace,10,g)
    cyl('Long supply',(.0,-.137,2.131),.018,3.866,'Mast black',12,g)
    foot=group('独立底脚   /   Mast shoe',(.046,.014,.294),p=g,sz=.085)
    rod('Tubular foot',(.0,.0,-.288),(.0,.0,.087),.038,'Rail zinc',16,foot)
    cyl('Collar',(.0,.0,-.064),.066,.114,STEEL,24,foot)
    cyl('Shoulder',(.0,.0,-.115),.08,.024,trace,20,foot)
    box('Plate',(.0,.0,-.263),(.237,.281,.048),'Rail zinc',.009,foot)
    for j in (-1,1):
        rod('Stiffener',(.0,j*.017,-.056),(.0,j*.119,-.247),.013,trace,12,foot)
        rod('Post reveal',(.061,j*.115,1.606),(.047,j*.123,4.537),.0089,trace,12,g)
    # Horizontal cantilever and bracing. Their curves on film are from the lens.
    rod('Cantilever',(0,0,4.678),(.11,-4.953,4.724),.073,'Mast black',24,g)
    rod('Top truss',(.0,0,4.943),(.06,-2.91,4.73),.018,'Rail zinc',12,g)
    rod('Stay',(-.011,.006,4.283),(.09,-1.571,4.708),.016,'Rail zinc',12,g)
    for j in range(3):
        q=group('Blind signal',(.149,-2.371-j*.233,4.428),(0,0,84.),g)
        box('Back',(0,0,0),(.214,.229,.428),IRON,.022,q)
        for sig in (-1,1):cyl('Access cover',(0,-.117,.097*sig),.09,.018,BLACK,20,q,(90,0,0))
    k=group('ONE WAY    /   单向指示牌',(.09,.202,4.96),(0,14,72.),g)
    box('Signboard',(0,0,0),(.874,.048,.253),BLACK,.017,k)
    shell=gleam('Sign edge',.062,.41,.47,.172)
    plate('Arrow',[(-.411,.072),(.242,.072),(.242,.112),(.412,0),(.242,-.113),(.242,-.072),(-.411,-.072)],.01,shell,k,(0,-.028,0))
    type3('ONE WAY','ONE WAY',(-.087,-.04,0),.128,DARK,p=k,stretch=.946)

def signals():
    section('13   ·   连桥灯组    /    Vanishing point')
    mat('Signal graphite',.038,.413,.263,.017,47.,grain=.53)
    go=gleam('Signal glass',7.39 if G.lo!=814 else 3.76,.416,.27,.12)
    trail=gleam('Signal sequence',[(814,3.),(817,4.713),(818,8.16),(820,8.773),(821,6.38),(822,.517),(823,0.),(845,0.)],.006,.516,.028)
    for n in range(10):
        lens=go if n==0 else trail
        dist=2.74+.557*n+.014*n*n
        z=2.449-.132*n
        tower=group('灯列  %02d  /  Station'%(n+1),(.433*dist+.051*n,.893*dist,z),(0,0,-25.),sz=.157)
        tower.scale=(.747,.747,.747)
        if n==0:
            rod('Stem',(-.565,0,-2.08),(-.565,0,.244),.0236,'Mast black',20,tower)
            cyl('Cap',(-.565,0,.242),.033,.038,STEEL,16,tower)
            rod('Cross-arm',(-.572,0,.04),(.006,0,.032),.0167,STEEL,12,tower)
            rod('Gusset',(-.565,0,-.061),(-.117,0,.03),.008,ALLOY,12,tower)
            rod('Lamp hanger',(-.565,0,-.171),(-.411,0,-.171),.0146,STEEL,12,tower)
            box('Walk signal',(-.489,-.004,-.438),(.122,.106,.198),'Signal graphite',.012,tower)
            for j in [-1,1]:box('Small bulb',(-.489+j*.023,-.062,-.429),(.032,.014,.031),go,.002,tower)
        if n==1:
            rod('Column',(-.573,.0,-1.558),(-.573,.0,.21),.025,IRON,16,tower)
            rod('Rail',(-.573,.0,.0),(.01,.0,.0),.013,STEEL,12,tower)
        box('Backplate',(0,0,0),(.287,.116,.2),'Signal graphite',.014,tower)
        for j in range(3):
            for i in range(2):
                x=(j-1)*.087;h=(.5-i)*.081
                cyl('Cap',(x,-.072,h),.039,.065,IRON,24,tower,(90,0,0),.004)
                cyl('LED',(x,-.109,h),.032,.014,lens,24,tower,(90,0,0),.002)
                if i==1:
                    for ang in (0,90):box('Diffuser cross',(x,-.121,h),(.075,.007,.012),lens,.002,tower,(0,ang,0))
    distant=group('远端十字灯   /   Distant beacon',(15.82,-5.37,4.411),(-4,21,-83.),sz=.317)
    rim('Square bezel',(0,0,0),.441,.441,.061,.026,go,distant)
    for angle in (0,90):box('Cutout',(0,-.01,0),(.49,.017,.061),go,.004,distant,(0,angle,0))
    ball('Centre lamp',(0,0,.0),.063,go,12,distant)

def lamps():
    section('32   ·   站台光路    /    Underpass')
    # Soft-edged, intersecting pools separated by the long shadow of the column.
    area('White pool',(1.09,2.97,1.921),(1.493,1.97,.0),53,.462,.481)
    spot('Forward pool',(1.115,2.47,2.459),(1.182,1.742,.0),4976 if G.lo==814 else 3091,46,.183,.573)
    spot('Lower landing',(-.691,4.317,2.372),(-.293,3.142,.0),1765 if G.lo==814 else 1327,41,.141,.421)
    area('Stair wash',(-3.867,2.748,1.727),(-4.15,1.007,.337),97 if G.lo==814 else 99,.257,.496)
    spot('Tread and riser',(-3.89,-1.861,2.697),(-3.461,.242,.337),1303 if G.lo==814 else 1301,83,.221,.592)
    spot('Stair key',(-2.456,.461,2.237),(-3.54,.797,.193),716,49,.153,.547)
    spot('High landing',(-4.74,.881,2.431),(-4.863,-.871,.285),561,42,.171,.71)
    spot('Shallow skim',(-3.256,-3.281,1.719),(-2.761,-1.281,.468),301,61,.185,.68)
    spot('North landing',(-3.175,1.383,2.077),(-3.637,1.06,.465),227,47,.12,.621)
    spot('Paving rim',(.717,2.515,1.817),(1.717,2.392,.0),757,41,.211,.473)
    spot('Pedestrian path',(.143,2.711,2.017),(.593,3.334,.0),1523,40,.237,.527)
    spot('Junction cabinet',(-1.992,-.739,3.727),(-3.644,-.643,1.548),336,21,.061,.626)
    area('Black pole softbox',(-4.247,.071,2.886),(-3.568,-.201,3.226),19,.095,1.615)
    spot('Back stairs',(2.967,2.317,3.741),(1.761,4.1,.44),96,28,.13,.52)
    spot('Puddle across the rail',(-1.708,2.519,3.274),(-3.36,1.049,.219),768,41,.118,.433)
    spot('Below the steps',(-2.332,2.127,2.131),(-2.894,1.812,.014),361,41,.085,.537)
    spot('Tarmac seam',(-.381,2.433,1.961),(-1.571,4.14,.01),1226,52,.121,.528)
    area('Tungsten spill',(-.803,2.873,1.26),(-.121,2.217,1.493),11,.186,.72)
    spot('Sidelight across landing',(.321,2.585,2.55),(1.228,2.921,.01),3904 if G.lo==814 else 2681,47,.187,.674)
    spot('Foot of the column',(.903,1.874,2.467),(.318,2.404,.404),734,39,.171,.468)
    spot('Pool edge',(1.491,2.188,2.217),(1.347,1.441,.01),667,48,.279,.623)
    spot('Far pool',(-.319,4.111,2.163),(-1.296,3.122,.011),1288,46,.236,.533)
    spot('Right curb',(2.06,1.14,2.227),(2.12,1.355,.0),1186,58,.27,.819)
    spot('Paving near right',(1.047,.773,2.56),(1.314,.854,.0),893 if G.lo==814 else 701,44,.115,.737)
    spot('Under rim',(1.781,3.146,3.09),(1.122,2.34,.0),1472 if G.lo==814 else 788,45,.174,.711)
    spot('Hot pool',(2.42,1.517,2.143),(2.527,.831,.0),571,45,.26,.71)
    spot('Raking light',(-2.923,3.127,1.841),(-3.415,1.46,.331),457,36,.077,.668)
    spot('Mast base',(-3.365,-.582,1.781),(-3.788,-.834,.771),38,24,.091,.655)
    fx('路面余烟   /   Vapour over tiles','vapor',(1.974,2.614,.571),amount=.021 if G.lo==814 else .079,w=1.464,h=.441,occlusion=.911,spread=.614,seed=817,angle=-4.,speed=.427)
    step=spot('Landing through canopy',(1.453,3.411,2.629),(1.318,2.748,.035),3161,44,.113,.539)
    power(step,(814,2357),(832,1124),(838,2214),(842,5614),(845,5903))
    spot('Over-bridge kick',(-.18,3.764,4.891),(.028,1.88,2.13),736,39,.081,.256)
    catchlight('Zinc strip',(-1.887,-2.08,2.141),(-3.277,.744,.517),2.84,.277,8.73)
    catchlight('Reflectors',(-4.862,.614,3.418),(-3.784,-.811,2.721),.147,2.38,7.52)
    spot('Short grip wash',(-2.581,1.451,1.637),(-3.031,1.493,.16),36,53.,.213,.573)
    area('Top of cabinet',(-2.65,-.53,1.631),(-3.715,-.63,1.263),6.14,.33,.173)
    # Raking tungsten spill passes under the canopy flags. Short, horizontal
    # pools leave a band of light across the tiles behind the revolving hub.
    for j,(x0,y0,energy) in enumerate([(-1.99,2.145,5.6),(-1.292,2.871,13.7),(-.616,3.288,23.3),
                                         (.088,3.121,27.1),(-.751,2.284,1.3)]):
        a=area('Floor streak '+str(j),(x0,y0,.421),(x0+.081,y0+.013,-.04),energy,1.217,.452)
        a.rotation_euler.z=rad(26 if j<2 else -7)
        power(a,(814,energy*1.29),(819,energy*2.613),(825,energy*1.375),(837,energy*1.822),
                (843,energy*2.321),(845,energy*3.031))
    # A soft, broken pool of shadow under the stair. Only light rays see
    # these flags. It leaves the far ends of the joints in the light.
    for j,(x0,y0,w0,h0) in enumerate([(-1.371,2.159,1.036,.843),(-.877,2.021,.496,.489)]):
        b=box('Paving flag '+str(j),(x0,y0,.309),(w0,h0,.013),'Pitch',.003,rot=(0,0,21.))
        b.visible_camera=False;b.visible_glossy=False
    # Backlit haze projected at a real depth, with the cut supplied by a separate vertical reflector.
    fx('隧道口  /  Street haze','vapor',(-.087,4.4,3.955),amount=.039 if G.lo==814 else .071,w=2.32,h=1.34,occlusion=.978,spread=.311,seed=538,angle=5.,speed=.617)
    fx('漏光   /   Corner spill','vapor',(.528,4.26,4.106),amount=.112 if G.lo==814 else [(818,.153),(825,.271),(837,.382),(842,.613),(845,.361)],w=.91,h=1.177,spread=.166,occlusion=.964,seed=611,angle=-8.,speed=.357)
    fx('左壁反射  /  Side wall','vapor',(-6.29,-3.17,1.013),amount=.003 if G.lo==814 else .029,w=3.06,h=6.79,spread=.137,seed=86,angle=-2.,speed=.217)
    glow=gleam('Stair aperture',[(814,4.946),(817,4.661),(818,1.447),(825,1.793),(832,2.041),(839,2.132),(845,3.47)],.146,.45,.08)
    # The left edge of the aperture falls off in the scattering layer.
    nt=glow.node_tree
    co=nt.nodes.new('ShaderNodeTexCoord');co.location=(-1004,437)
    sep=nt.nodes.new('ShaderNodeSeparateXYZ');sep.location=(-782,455)
    amp=nt.nodes.new('ShaderNodeMapRange');amp.location=(-517,477);amp.clamp=True
    amp.inputs['From Min'].default_value=.217;amp.inputs['From Max'].default_value=.86
    amp.inputs['To Min'].default_value=.059;amp.inputs['To Max'].default_value=1.11
    nt.links.new(co.outputs['Generated'],sep.inputs[0]);nt.links.new(sep.outputs['X'],amp.inputs[0])
    nt.links.new(amp.outputs[0],bsdf(glow).inputs['Emission Color'])
    mesh('顶部漏光  /  Bridge slit',[(.596,4.237,4.642),(1.099,4.237,4.646),(1.046,4.237,4.069),(.736,4.237,3.16),(.47,4.237,3.219)],
         [(0,1,2,3,4)],glow)

def plaza():
    stone()
    paving()
    stairs()
    mast()
    signals()
    lamps()
