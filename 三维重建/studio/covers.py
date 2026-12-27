"""Piloted covers and spotlights. Keys are hand placed in view coordinates,
then resolved with the moving camera into continuous, editable 3D paths."""
from rig import *
from corona import EDGE,CASE,ZINC
from city import drain
from pedal import catchlight
def framepoint(f,x,y,d):
    atframe(f);cam=G.cam;m=cam.matrix_world
    w=cam.data.sensor_width/cam.data.lens*d
    return m.translation + m.to_quaternion()@V(((x-.5)*w,(.5-y)*w*(867./1920.),-d))
def rotor(i,x,y,z,r,p):
    # Raised cast-iron lids lift off their bell housings.
    pod=group(['L','Heart','R'][i+1]+'   /   无刷电机',(x,y,z),p=p,sz=.081)
    cyl('Motor',(0,0,0),.084,.151,CASE,17,pod,b=.004)
    torus('Seal',(0,0,.02),r*.826,.0171,ALU,29,pod,s=6)
    lip=torus('Lip',(0,0,.031),r,.026,IRON,43,pod,s=9)
    for j in range(3):
        t=TAU*j/3.+.113
        beam('Spider',(0,0,-.017),(r*cos(t),r*sin(t),.016),.0271,.037,ALLOY,.003,pod)
    base=group('Bearing',(0,0,.041),p=pod,sz=.083)
    cyl('Flange',(0,0,.0),r*.951,.047,'Stamped',52,base,b=.005)
    lid=drain((0,0,.017),r*.961,base,heavy=False)
    for j in range(18):
        g=group('Plate ribs',(0,0,.0),(0,0,20.*j),lid,sz=.034)
        box('Raised grip',(r*.534,.0,.013),(r*.397,r*.104,.017),CASE,.0027,g,(0,0,-13.11))
    # Separate rotors under the lid provide motion parallax and shutter blur.
    vanes=group('Rotor',(0,0,-.033),p=pod,sz=.11)
    for j in range(6):
        s=group('Blade root',(0,0,0),(0,0,j*60.),vanes,sz=.031)
        box('Blade',(.503*r,0,0),(.863*r,.053,.012),ZINC,.002,s,(23,0,0))
    for f in range(G.lo-2,G.hi+6,4):
        sign=1 if i else -1
        rotate(vanes,(f,(0,0,sign*113*(f-G.lo))))
        rotate(base,(f,(0.,0,sign*6.7*(f-G.lo))))
        t=(f-G.lo)*.243+i*1.971
        rotate(pod,(f,(5.121*sin(t),i*24.71+4.611*cos(t),4.17*sin(t))))
        loc(base,(f,(0,0,.033+.041*(.5+.5*sin(t)))))
    return pod
def vehicle(n,flight,scale0=1.,sweep=False,smoke=True,strength=.31,to_left=False):
    craft=group(n+'    /    Flight',c=G.ctrl,sz=.271)
    drive=group('Bank   /   姿态',p=craft,sz=.141)
    drive.scale=v3(scale0)
    for f,x,y,d,pitch,yaw,roll in flight:
        loc(craft,(f,framepoint(f,x,y,d)))
        rotate(drive,(f,(roll,pitch,yaw)))
    center=group('Lower frame',(0,0,-.043),p=drive)
    for j in (-1,1):
        rod('Skid',(-.441,.14*j,-.117),(.441,.14*j,-.117),.027,IRON,11,center)
        box('Yoke',(0,.134*j,-.041),(.883,.044,.124),CASE,.007,center)
        for k in [-1,1]:
            beam('Spacer',(.28*k,.117*j,-.119),(.539*k,.013*j,.143),.046,.069,ZINC,.007,center)
            box('Sprocket',(.251*k,.101*j,-.103),(.116,.097,.144),ALLOY,.013,center)
            cyl('Cap',(.251*k,.161*j,-.094),.049,.073,EDGE,12,center,(90,0,0),.004)
            cyl('Insert',(.251*k,.203*j,-.094),.017,.013,BLACK,6,center,(90,0,0))
    box('Belly',(0.,0.,-.097),(.571,.344,.177),IRON,.031,center,seg=3)
    for j in range(8):box('Louvres',(-.167+.047*j,0,-.181),(.016,.233,.021),STEEL,.003,center)
    for j in [-1,1]:
        for i in [-1,1]:
            rod('Arm',(.267*j,.127*i,.019),(.607*j,.047*i,.131),.037,CASE,13,center)
            rod('Ring support',(.291*j,.046*i,-.117),(.694*j,.066*i,.137),.026,STEEL,11,center)
        cord('Motor lead',(.113*j,.0,.0),(.647*j,.0,.119),.11,.013,CABLE,center,off=.113*j)
    pods=[rotor(i,i*.614,.074 if i else -.116,.071 if i else .151,.321 if i else .364,drive) for i in [-1,0,1]]
    lamp=group('Search lamp',((-.476 if to_left else .476),-.041,-.114),p=drive)
    lamp.rotation_euler=angles((0,84 if to_left else -84,0))
    cyl('Lamp shroud',(0,0,-.071),.117,.16,CASE,18,lamp,b=.011)
    torus('Lens ring',(0,0,-.143),.094,.017,ZINC,22,lamp)
    cyl('Lamp glass',(0,0,-.156),.086,.017,'Cover light',27,lamp,b=.003)
    for j in [1,-1]:
        ball('Signal',(.0,-.21*j,-.121),(.047,.019,.026),'Pilot',12,drive)
    # Gimbal orientation and cone are animated separately so editors can retarget the scan.
    ctl=group('Beacon   /   灯头追踪',p=craft,sz=.156)
    target=group('Aim '+n,p=ctl,sz=.123)
    origin=group('Lens    /    base',(0.,0.,-.171),p=lamp,sz=.046)
    if G.lo==1301:
        cast=[(1301,-1.741,1.221,-.716),(1309,-2.141,1.173,.171),(1313,-.21,.541,-2.317),(1317,2.781,.514,-1.337),(1323,3.411,.971,-1.637),(1329,3.171,.871,-2.141),(1336,3.783,1.33,-.79),(1343,3.29,1.141,-.536),(1354,3.719,1.747,-.731),(1364,3.637,1.817,-1.417)]
        reach=4.361
    elif sweep:
        cast=[(1365,5.441,2.11,-3.314),(1378,5.711,2.711,-2.43),(1388,5.719,3.141,-2.49),(1396,5.447,3.111,-2.617),(1403,6.151,2.61,-1.837),(1414,6.017,2.711,-.931),(1420,6.271,2.671,-.531),(1433,6.571,2.671,-.237)]
        reach=7.941
    elif to_left:
        # Trailing steam is opposite to the movement of the right-hand vehicle.
        cast=[(1365,-2.141,2.731,-1.771),(1396,-3.341,.271,-.841),(1433,-2.81,.231,-.147)]
        reach=5.717
    else:
        cast=[(1365,3.471,.663,-2.917),(1377,2.841,-1.411,-1.44),(1397,2.941,.037,-3.771),(1417,-.541,1.333,-3.611),(1433,2.461,1.741,-1.371)]
        reach=4.937
    for f,x,y,z in cast:loc(target,(f,(x,y,z)))
    if G.lo==1301: amount=[(1301,.0),(1307,.11),(1312,.067),(1315,.093),(1321,.191),(1333,.327),(1344,.364),(1356,.296),(1364,.329)]
    elif sweep: amount=[(1365,.0),(1373,.0),(1376,.173),(1397,.241),(1410,.296),(1426,.347),(1433,.407)]
    elif to_left:amount=[(1365,.0),(1405,.017),(1419,.037),(1433,.016)]
    else:amount=[(1365,.123),(1381,.074),(1404,.017),(1423,.0)]
    beam0=fx('Light cone '+n,'shaft',(0,0,-.047),origin,radius=.061,slope=.182 if not sweep else .157,soft=.347,reach=reach,b_x=0.,b_y=0.,b_z=0.,amount=amount)
    beam0['link_to']=target
    spot0=spot('Searchlight',(0,0,0),(-.1,0,-1.),314,20.61,.049,.24,origin)
    tr=spot0.constraints.new('DAMPED_TRACK');tr.target=target;tr.track_axis='TRACK_NEGATIVE_Z'
    for f,energy in amount:power(spot0,(f,energy*(3183 if sweep else 849)))
    # Soft strips reflected in the rotating metal, relative to the vehicle position.
    fill=area('Pilot light',(1.613,.114,.941),(0,0,0),384*strength,.619,.13,craft)
    area('Wing light',(-.371,.241,.937),(0,0,.017),123*strength,.411,.073,craft)
    area('Headlight',(.216,-.541,-.631),(0,.041,-.116),57*strength,.297,.211,craft)
    area('Silver slash',(.373,-.913,.317),(.11,-.031,.073),81*strength,.187,.057,craft)
    area('Edge line',(-.641,-.171,.533),(-.411,.011,.077),27*strength,.086,.057,craft)
    if smoke:smoketrail(n,craft,pods,sweep,to_left)
    return craft,drive,origin
def smoketrail(n,craft,pods,sweep,to_left):
    # Sources are stored in world space. The volume solver follows the vehicle's reference frame.
    if G.lo==1301:
        enable=[(1301,.0),(1311,.0),(1315,.774),(1320,1.253),(1325,1.143),(1333,.891),(1342,1.224),(1349,1.03),(1358,.517),(1364,.427)]
        light=.783;density=10.1;mode=0
    elif sweep:
        enable=[(1365,.237),(1379,.517),(1393,.573),(1403,.349),(1412,.447),(1422,.417),(1433,.291)]
        light=.687;density=7.7;mode=1
    elif to_left:
        enable=[(1365,.092),(1374,1.23),(1387,.461),(1393,.0),(1433,.0)]
        light=.757;density=11.614;mode=2
    else:
        enable=[(1365,.211),(1387,1.39),(1397,.933),(1401,.317),(1417,.137),(1433,.017)]
        light=.637;density=8.13;mode=3
    fx('Trail '+n,'roof_plume',(0.,0.,0.),craft,slot=mode,amount=1.,light=light,density=density,detail=.633 if mode==0 else .691)
    for i,pod in enumerate(pods):
        angle=TAU*i/3.
        jet=fx('Steam port '+str(i+1),'roof_jet',(0.,-.071,.137),pod,slot=mode,radius=.153 if G.lo==1301 else .151,chaos=.741,
               amount=enable,vx=sin(angle)*.916,vy=cos(angle)*.719,vz=1.117+i*.174)

def fly39():
    section('20    ·    探照灯一号')
    f=[
        (1299,.159,1.296,19.81,-3.,71.,11.),
        (1304,.143,.977,19.017,-11.,52.,4.),
        (1308,.142,.858,18.771,-18.,19.41,12.7),
        (1312,.139,.811,18.471,-26.,-7.,-1.41),
        (1315,.141,.771,18.344,-15.,-21.,-5.),
        (1318,.141,.733,18.111,8.17,-33.,-7.17),
        (1323,.143,.713,18.511,19.7,-29.7,-8.31),
        (1329,.143,.709,18.731,23.01,-17.31,-4.7),
        (1335,.149,.681,18.417,12.41,-21.17,-11.61),
        (1342,.141,.656,18.217,8.74,-15.3,-11.417),
        (1349,.148,.623,17.861,10.71,-13.3,-11.4),
        (1355,.152,.597,17.477,11.71,-11.17,-14.71),
        (1362,.16,.571,17.117,13.91,-13.17,-24.1),
        (1366,.167,.547,17.03,15.17,-16.71,-19.3)]
    craft,drive,lamp=vehicle('A1',f,.921,strength=.231)
    # Short downward cones while the flying lid lifts clear of the wall.
    for i in [-1,0,1]:
        q=group('Scan start',(.641*i,.031,-.134),p=drive)
        l=fx('Start beam','shaft',(0,0,0),q,b_x=0.,b_y=0.,b_z=0.,radius=.076,reach=1.811,slope=.094,soft=.691,amount=[(1301,.0),(1306,.33),(1312,.171),(1316,.0)])
        l['link_to']=group('Guide',(.217*i,.086,-.617),p=q)
    return craft,lamp
def fly40():
    section('20    ·    探照灯一号')
    primary=[(1362,.019,.191,24.861,21.,-19.,-14.),(1366,.046,.216,25.181,22.,-21.,-17.),(1373,.104,.271,27.41,24.,-29.,-19.),(1381,.133,.299,29.361,23.13,-21.,-9.),(1394,.163,.313,31.381,24.,-17.,-3.),(1405,.174,.327,32.016,20.113,-23.,-1.),(1416,.169,.341,32.47,12.,-19.,-4.),(1427,.17,.352,33.181,6.17,-17.3,-2.),(1435,.18,.374,33.47,4.31,-16.,-3.71)]
    a=vehicle('A2',primary,.741,sweep=True,strength=.25)
    section('21    ·    探照灯二号')
    intercept=[(1362,1.119,.664,24.341,-37.3,37.,21.),(1369,1.066,.581,25.719,-28.,39.,7.),(1376,.891,.541,26.01,17.,11.,-16.),(1382,.841,.505,26.471,20.,17.,-8.17),(1392,.796,.479,26.33,21.6,26.,-5.77),(1409,.747,.376,26.183,22.4,24.74,3.),(1421,.726,.357,25.01,16.1,13.141,2.7),(1435,.695,.351,24.741,12.4,14.1,-3.4)]
    b=vehicle('B',intercept,.891,to_left=True,strength=.387)
    section('22    ·    探照灯三号')
    middle=[(1363,.573,.721,27.731,11.,-18.,-12.),(1374,.527,.684,30.121,-6.,-19.,-13.),(1384,.525,.706,31.341,-15.,-46.,-11.),(1394,.489,.761,34.441,-47.,-71.,4.),(1401,.471,.746,35.877,13.,-55.,-16.),(1408,.446,.676,36.324,52.,-26.,-19.),(1418,.368,.624,38.917,35.,-14.,-9.),(1423,.374,.571,40.177,11.,-14.,-23.),(1436,.474,.387,42.437,4.7,-4.,-27.)]
    c=vehicle('C',middle,.811,strength=.177)
    return a,b,c
