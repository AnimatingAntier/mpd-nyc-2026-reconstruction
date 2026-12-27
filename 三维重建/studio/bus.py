"""NYC crossing, 06–09. School bus assembly, rolling gear, cab, racks and glazing.
The common pivot is the front axle. The nose faces local -X.
"""
from rig import *
from city import *
from alley import security
BUS_PATH=[
#   source   x      z       nose pitch
    (235,  -.191, -1.45, 28.),
    (241,  -.397, -1.248,29.),
    (250, -1.091,  -.81, 29.7),
    (257, -1.538,  -.497,30.4),
    (264, -1.921,  -.284,29.),
    (269, -2.12,   -.222,28.6),
    (275, -2.361,  -.177,28.),
    (288, -2.757,  -.038,26.),
    (296, -3.014,   .131,25.1),
    (304, -3.383,   .337,24.28),
    (311, -3.946,   .627,23.7),
    (315, -4.224,   .809,23.1),
    (320, -4.791,  1.223,22.5),
    (324, -5.351,  1.464,20.55),
    (328, -6.168,  1.568,17.),
    (332, -7.004,  1.382,13.9),
    (335, -7.635,   .937, 8.7),
    (338, -8.36,    .473,  .71),
    (340, -8.799,   .482,-2.61),
    (344, -9.356,   .485,-1.02),
    (348, -9.967,   .445, 0.24),
    (352,-10.659,   .019,-3.6),
    (356,-11.281,  -.487,-9.2),
    (360,-11.943, -1.082,-14.6),
    (364,-12.528, -1.744,-21.3),
    (369,-13.164, -2.62, -32.2),
    (375,-13.799, -3.771,-45.9),
    (379,-14.035, -4.951,-50.7),
    (384,-14.24,  -7.871,-53.9),
    (389,-14.63, -10.121,-55.7),
    (396,-15.45, -12.661,-57.)]
def finish_bus_materials():
    mat('Coachwork',.084,.71,.247,.069,22,grain=.62)
    mat('Gunmetal trim',.123,.93,.162,.062,42,grain=.51)
    mat('Flecked black',.014,.324,.426,.12,32,grain=.76)
    mat('Chrome wet',.441,.974,.179,.031,37,grain=.29)
    mat('Reflector',.6,.91,.134,.0048,26)
    mat('Wheel sidewall',.027,.061,.42,.109,41,grain=.434)
    mat('Worn tread',.047,.18,.485,.16,62,grain=.56)
    mat('Worn leather',.034,.08,.478,.086,68,grain=.43)
    mat('Oxide',.101,.53,.472,.29,41,grain=.895)
    for n,f in [('Tinted glass',.27),('Windshield glass',.46)]:
        m=mat(n,.041,.497,.142,.027,24,grain=.381)
        tree=m.node_tree;new=tree.nodes.new;plug=tree.links.new
        b=bsdf(m);b.location=(-122,-104)
        tr=new('ShaderNodeBsdfTransparent');tr.location=(-141,207);tr.inputs[0].default_value=rgb(.938)
        m1=new('ShaderNodeMixShader');m1.inputs[0].default_value=f;m1.location=(216,161)
        out=next(a for a in tree.nodes if a.type=='OUTPUT_MATERIAL');out.location=(517,71)
        plug(tr.outputs[0],m1.inputs[1]);plug(b.outputs[0],m1.inputs[2]);plug(m1.outputs[0],out.inputs[0])
    emit('Main beam',12.4,.8,.056)
    emit('Running lights',2.51,.58,.126)
    emit('Route illuminated',1.794,.48)
    emit('Interior light',.338,.46,.291)
    power('Running lights',(240,.15),(264,2.411),(269,.784),(274,3.442),(288,1.431),(304,1.63),(321,3.53),(330,1.71),(367,.58),(374,3.28),(379,1.422))
def frontpanel(n,pos,w,h,d,r,m,p):
    return plate(n,rounded(w,h,r,9),d,m,p,pos,(0,0,-90),b=min(d*.21,.006))
def badge(n,txt,pos,sz,m,p,stretch=1.):
    return type3(n,txt,pos,sz,m,'FiraSans-Bold',p,(90,0,-90),stretch,depth=.0008)
def headlight(p,sign):
    row=group(('Near' if sign<0 else 'Far')+'    •    车头灯',(-1.035,sign*.966,.432),p=p)
    frontpanel('Light carrier',(0,0,0),.447,.316,.167,.049,'Coachwork',row)
    frontpanel('Bright lip',(-.089,0,0),.425,.267,.018,.041,'Chrome wet',row)
    for j in [-1,1]:
        y=j*.092
        frontpanel('Seal',(-.106,y,.02),.18,.167,.013,.012,RUBBER,row)
        frontpanel('Fresnel lens',(-.118,y,.02),.161,.141,.014,.015,'Main beam',row)
        for k in range(8):
            box('Flute',(-.128,y+(k-3.5)*.019,.02),(.006,.0026,.138),'Running lights',.0007,row)
    frontpanel('Indicator',(-.101,0,-.092),.311,.033,.024,.009,'Running lights',row)
    for i in [-1,1]:
        for k in [-1,1]:cyl('Torx',(-.101,i*.185,k*.102),.007,.012,STEEL,6,row,(0,90,0))
    spot('Headlight throw',(-.186,0,.006),(-3.53,0,.013),111,21,.143,.62,row)
    shaft=fx('Headlight cone','shaft',(-.143,0,.021),row,b_x=0.,b_y=0.,b_z=0.,radius=.098,slope=.164,reach=3.74,seed=sign+63,soft=.46,
             amount=[(240,.26),(246,.53),(252,1.128),(260,1.643),(264,.183),(274,.343),(286,.476),(309,.53),(318,1.108),(336,.72),(357,.39)])
    end=group('Optical axis',(-4.185,sign*.061,-.046),p=row)
    shaft['link_to']=end
    if sign<0:
        flag=fx('Beam tracking   /   左车灯','monitor',(-.189,-.096,.039),row,ink=1,width=.022,label='BUS_LGT\nF_LEFT',above=1,seed=410,
                amount=[(311,0.),(313,.841),(323,.356),(330,.815),(345,.721),(348,0.)])
    return row
def tire(n,root,x,sign,detailed=False):
    tire=group(n,(x,sign*1.055,0),p=root)
    # The spindle drives the tread, hub and lugs together.
    r=group('Wheel carrier',(0,0,0),(90 if sign<0 else -90,0,0),tire)
    lathe('Tyre',(0,0,0),[(.242,-.151),(.323,-.174),(.404,-.168),(.448,-.153),(.468,-.11),(.469,.116),(.443,.154),(.378,.168),(.29,.164),(.257,.154),(.244,.132)],'Wheel sidewall',72,r)
    for j in [-2,-1,0,1,2]:
        cyl('Tread rib',(0,0,j*.052),.478,.043,'Worn tread',72,r,b=.004)
    # Two directional lug bands. One editable mesh for each of 64 tread elements.
    for j in range(64):
        theta=TAU*j/64
        x0=.474*cos(theta);y0=.474*sin(theta)
        for k in [-1,1]:
            box('Chevron',(x0,y0,k*.098),(.02,.03,.089),'Wheel sidewall',.002,r,(k*17,0,360*j/64),seg=1)
        if j%2==0:
            box('Mark',(.39*cos(theta),.39*sin(theta),.169),(.029,.01,.002),'Worn tread',0,r,(0,0,360*j/64))
    for rr,t in [(.292,.0055),(.317,.004),(.384,.003),(.426,.0035)]:
        torus('Sidewall bead',(0,0,.164 if rr<.4 else .157),rr,t,'Wheel sidewall',64,r,s=6)
    lathe('Pressed rim',(0,0,0),[(.232,-.144),(.263,.143),(.279,.165),(.277,.175),(.254,.179),(.247,.152),(.221,.091),(.17,.061),(.106,.084),(.064,.135)],'Chrome wet',64,r)
    cyl('Hub centre',(0,0,.13),.119,.126,'Gunmetal trim',36,r,b=.009)
    cyl('Hub end',(0,0,.194),.088,.012,CHROME,24,r,b=.005)
    for j in range(10):
        a=j*TAU/10;cs=cos(a);sn=sin(a)
        cyl('Lug',(.138*cs,.138*sn,.112),.016,.061,ALLOY,6,r,b=.001)
        cyl('Cap',(.138*cs,.138*sn,.146),.011,.013,STEEL,12,r)
        ball('Slot',(.21*cs,.21*sn,.097),(.024,.042,.013),DARK,14,r,(0,0,j*36))
    for j in range(2):
        a=j*pi
        for k,c in enumerate('CITY•TRANSIT'):
            q=a+.58-k*.109
            type3('Emboss',c,(.347*cos(q),.347*sin(q),.17),.04,'Worn tread','FiraSans-Bold',r,(0,0,q*180/pi-90),depth=.001)
    spin=[]
    for f,x0,z0,ang in BUS_PATH:
        spin.append((f,(0.,((x0+.191)/.484)*180/pi,0.)))
    rotate(tire,*spin)
    return tire
def chassis(root):
    a=group('Ladder frame   /   悬挂和底盘',p=root)
    for s in [-1,1]:
        box('Frame', (3.724,.597*s,.081),(9.371,.113,.202),'Oxide',.02,a)
        arch=[(6.217-.594*cos(j*pi/34),.574*sin(j*pi/34)) for j in range(35)]
        boundary=[(.931,-.06),(5.623,-.06)]+arch+[(6.811,-.06),(8.731,-.06),(8.731,.967),(.931,.967)]
        plate('Below windows',boundary,.112,'Coachwork',a,(0,1.206*s,0),b=.012)
        for z in [.092,.194,.587,.872]:
            for xa,xb in ([(.934,5.619),(6.818,8.687)] if z<.606 else [(.934,8.687)]):
                box('Fluted trim',((xa+xb)*.5,1.273*s,z),(xb-xa,.044,.084),'Gunmetal trim',.012,a)
                box('Catchlight',((xa+xb)*.5,1.296*s,z+.027),(xb-xa-.014,.006,.01),'Chrome wet',.001,a)
        for j in range(8):
            x=1.457+j*.966
            if abs(x-6.217)<.58:continue
            box('Panel seam',(x,1.265*s,.461),(.009,.005,.92),RUBBER,0,a)
            for z in [.279,.513,.68,.796]:cyl('Rivet',(x+.029,1.272*s,z),.009,.008,STEEL,12,a,(90,0,0))
        for j in range(5):
            x=1.178+j*1.778
            box('Reflector',(x,1.309*s,.158),(.101,.022,.042),'Reflector',.008,a)
        box('Mudguard',(.569,.951*s,-.096),(.054,.513,.446),RUBBER,.012,a)
    for j in range(13):box('Crossbeam',(-.32+j*.69,0,.044),(.112,2.043,.084),IRON,.006,a)
    for x in [0,6.217]:
        cyl('Axle',(x,0,0),.081,2.215,IRON,24,a,(90,0,0))
        ball('Hub',(x,0,-.029),(.19,.238,.186),IRON,24,a)
        for sign in [-1,1]:
            tire(('Left' if sign<0 else 'Right')+(' front' if not x else ' rear')+'   /   轮组',root,x,sign)
            rod('Shock tower',(x+.23,sign*.683,.262),(x-.061,sign*.683,-.042),.049,ALLOY,18,a)
            # Arched wing with distinct outer lip.
            wing=group('Fender',(x,sign*1.069,0),p=a)
            arc=[(cos(i*pi/28),sin(i*pi/28)) for i in range(29)]
            band=[(.62*u,.626*v-.015) for u,v in arc]+[(.541*u,.537*v-.014) for u,v in reversed(arc)]
            if x==0:
                plate('Front wing',band,.418,'Coachwork',wing,b=.012)
                curve('Lip',[(.584*u,sign*.211,.576*v-.012) for u,v in arc],.016,'Gunmetal trim',wing)
            else:
                plate('Wheel arch',band,.138,'Flecked black',wing,(0,sign*.193,0),b=.017)
                curve('Lip',[(.548*u,sign*.264,.546*v-.012) for u,v in arc],.012,'Gunmetal trim',wing)
    box('Diesel tank',(2.346,.05,-.099),(1.941,1.459,.484),BLACK,.087,a)
    for j in [-1,1]:box('Clamp',(2.346+j*.629,.05,-.101),(.073,1.492,.499),STEEL,.043,a)
    cyl('Transmission',(3.097,0,-.126),.067,6.307,ALLOY,18,a,(0,90,0))
    cyl('Tail pipe',(7.528,.752,-.171),.057,2.857,ALLOY,24,a,(0,90,0))
    return a

def hood(root):
    a=group('Bonnet    /    引擎盖和散热格栅',p=root)
    shape=[(-.945,.237),(-1.006,.464),(-.993,1.012),(-.953,1.129),(-.82,1.166),(.541,1.282),(.75,1.285),(.894,1.192),(.943,.285)]
    plate('Bonnet',shape,1.61,'Coachwork',a,b=.067)
    frontpanel('Grille frame',(-1.012,0,.743),1.518,.801,.092,.07,'Gunmetal trim',a)
    frontpanel('Grille core',(-1.064,0,.735),1.366,.674,.032,.034,'Flecked black',a)
    rim('Chrome lip',(-1.089,0,.744),1.405,.704,.041,.019,'Chrome wet',a,(0,0,-90))
    for j in range(11):
        z=.431+j*.06
        box('Louver',(-1.091,0,z),(.061,1.32,.027),'Chrome wet',.004,a,(0,-15,0))
        box('Shade',(-1.079,0,z+.012),(.015,1.322,.017),'Gunmetal trim',.002,a)
    for j in range(5):box('Louver brace',(-1.098,(j-2)*.216,.736),(.018,.024,.658),STEEL,.003,a)
    plate('Badge',[(-.057,0),(0,-.068),(.057,0),(0,.073)],.016,'Reflector',a,(-1.128,0,.77),(0,0,-90))
    badge('MPD badge','+',(-1.14,.001,.772),.09,'Ink',a)
    box('Bumper',(-1.146,0,.172),(.237,2.44,.241),'Gunmetal trim',.048,a)
    box('Upper cap',(-1.173,0,.28),(.175,2.407,.039),'Chrome wet',.012,a)
    frontpanel('Plate',(-1.268,0,.188),.326,.169,.018,.012,'Bone',a)
    badge('Plate type','M P D   2 6',(-1.281,0,.178),.061,'Ink',a,1.14)
    badge('State','NEW YORK',(-1.281,0,.237),.022,'Ink',a,1.08)
    for sign in [-1,1]:
        for j in range(2):
            frontpanel('Vent',(-1.272,sign*(.768+.191*j),.166),.165,.108,.02,.029,RUBBER,a)
        for j in range(4):
            cyl('Bumper bolt',(-1.272,sign*(.299+.106*j),.153),.014,.013,ALLOY,6,a,(0,90,0))
        for j in range(10):
            box('Heat vent',(.33+j*.036,sign*.812,.879),(.022,.017,.184),'Gunmetal trim',.003,a,(0,-11,0))
        curve('Shoulder line',[(-.953,sign*.794,.797),(-.266,sign*.817,.846),(.72,sign*.824,.938)],.014,STEEL,a)
        curve('Hood seam',[(-.66,sign*.773,1.145),(.64,sign*.772,1.263)],.006,ALLOY,a)
        box('Hinge',(.638,sign*.824,1.013),(.101,.042,.05),STEEL,.011,a)
        box('Indicator arm',(-.821,sign*.931,.562),(.444,.564,.106),'Coachwork',.026,a)
        cyl('Fender signal',(-.84,sign*.983,.656),.078,.097,'Gunmetal trim',32,a,(0,90,0))
        cyl('Glass',(-.888,sign*.983,.656),.062,.009,'Running lights',28,a,(0,90,0))
        headlight(root,sign)
        # Outside convex safety mirrors, triangular support.
        m=group('Convex mirror',(-.743,sign*.854,.549),p=a)
        for i in [-1,1]:
            rod('Support',(.218*i,0,0),(-.139,sign*.214,.932),.013,'Chrome wet',16,m)
            cyl('Foot',(.218*i,0,0),.046,.068,ALLOY,16,m,b=.007)
        rod('Stem',(-.139,sign*.214,.932),(.072,sign*.317,1.001),.015,STEEL,20,m)
        ball('Convex',(.099,sign*.328,1.054),(.058,.141,.101),CHROME,36,m,(0,24,sign*11))
        ball('Visor',(.081,sign*.328,1.064),(.047,.157,.106),BLACK,32,m,(0,24,sign*11))
    return a
def cab(root):
    g=group('Cab    /    司机室',p=root)
    box('Fire wall',(.898,0,.746),(.468,2.396,.96),'Coachwork',.097,g)
    for x,z,dz in [(.671,1.197,.073),(.781,2.097,.162)]:
        box('Windshield edge',(x,0,z),(.142,2.42,dz),'Gunmetal trim',.022,g)
    for j in [-1,0,1]:
        y=j*1.182
        beam('Mullion',(.662,y,1.21),(.771,y,2.15),.066,.097,'Gunmetal trim',.011,g)
        beam('Drip strip',(.603,y,1.21),(.712,y,2.16),.012,.047,STEEL,.003,g)
    for sign in [-1,1]:
        r=group('Windscreen',(.72,sign*.588,1.65),(0,6.8,-90),g)
        plate('Pane',rounded(1.102,.81,.042),.007,'Windshield glass',r,(0,.005,0))
        rim('Gasket',(0,-.018,0),1.112,.844,.055,.029,RUBBER,r)
        rim('Rim',(0,-.043,0),1.108,.848,.055,.006,ALLOY,r)
        cyl('Wiper knuckle',(.18*sign,-.09,-.462),.034,.104,ALLOY,22,r,(90,0,0))
        rod('Wiper',(.18*sign,-.082,-.441),(-.241*sign,-.082,-.037),.012,IRON,12,r)
        rod('Blade',(-.422*sign,-.079,-.292),(-.057*sign,-.079,.267),.021,BLACK,12,r)
        rod('Wiper glint',(-.422*sign,-.1,-.292),(-.057*sign,-.1,.267),.004,STEEL,10,r)
        m=group('Mirror stand',(.98,1.229*sign,1.747),p=g)
        for k in [-1,1]:
            curve('Mirror loop',[(.03,0,.243*k),(-.072,sign*.303,.232*k),(-.323,sign*.342,.147*k),(-.367,sign*.353,.139*k)],.013,'Chrome wet',m,soft=True)
        box('Rearview back',(-.367,.348*sign,.009),(.092,.211,.46),BLACK,.031,m,(0,0,sign*18))
        box('Rearview mirror',(-.329,.379*sign,.009),(.03,.193,.419),CHROME,.012,m,(0,0,sign*18))
        cyl('Reflector',(.781,1.238*sign,1.064),.038,.044,'Running lights',28,g,(90,0,0))
    # Pilot desk
    box('Dashboard',(.892,.062,1.088),(.529,2.193,.17),IRON,.041,g)
    rod('Column',(1.047,.69,.672),(1.367,.69,1.33),.031,BLACK,18,g)
    torus('Steering wheel',(1.367,.69,1.33),.19,.022,RUBBER,52,g,(0,35,0))
    rod('Spokes',(1.367,.499,1.33),(1.367,.881,1.33),.026,ALLOY,16,g)
    # Destination panel
    frontpanel('Cap',(.781,0,2.31),2.493,.456,.322,.169,'Coachwork',g)
    frontpanel('Destination',(.607,0,2.292),1.185,.322,.048,.081,'Flecked black',g)
    rim('Destination bezel',(.575,0,2.292),1.178,.342,.089,.009,'Chrome wet',g,(0,0,-90))
    badge('Event','MOTION',(.566,.342,2.378),.104,'Route illuminated',g,1.081)
    badge('Event','PLUS       ',(.566,.342,2.288),.104,'Route illuminated',g)
    badge('Event','DESIGN',(.566,.342,2.205),.104,'Route illuminated',g,1.151)
    badge('Destination text','NYC',(.564,-.27,2.278),.146,'Gunmetal trim',g,1.129)
    for s in [-1,1]:
        for j in range(2):
            y=s*(.781+j*.264)
            cyl('Louvre',(.556,y,2.287),.124,.171,BLACK,32,g,(0,90,0),.012)
            cyl('Baffle',(.468,y,2.287),.102,.012,'Chrome wet',32,g,(0,90,0))
            cyl('Lens',(.459,y,2.287),.082,.016,'Running lights',32,g,(0,90,0))
            for k in range(12):
                aa=k*TAU/12
                ball('Emitter',(.442,y+.076*cos(aa),2.287+.076*sin(aa)),.014,'Main beam',12,g)
    for k in [-1,0,1]:
        box('Clearance light',(.689,.162*k,2.553),(.213,.094,.052),ALLOY,.014,g)
        box('Clearance lens',(.583,.162*k,2.558),(.02,.076,.039),'Running lights',.006,g)
    return g
def body(root):
    a=group('Passenger cabin    /    客舱',p=root)
    # Continuously curved roof, side rain gutters and two vents.
    outline=[(-1.283,2.001),(1.283,2.001),(1.298,2.248)]
    for i in range(10):
        ang=(i+1)*pi/20;outline.append((.973+.325*cos(ang),2.248+.302*sin(ang)))
    outline.extend([(.621,2.573),(0,2.59),(-.621,2.573)])
    for i in range(10):
        ang=pi*.5+i*pi/20;outline.append((-.973+.325*cos(ang),2.248+.302*sin(ang)))
    outline.extend([(-1.298,2.248)])
    plate('Roof skin',outline,7.983,'Coachwork',a,(4.764,0,0),(0,0,90),b=.044)
    for i in range(10):
        x=1.128+i*.808
        curve('Roof joint',[(x,y*1.002,z+.001) for y,z in outline[2:]],.006,'Gunmetal trim',a)
    for j in [2.69,6.83]:
        box('Air vent housing',(j,0,2.614),(.729,.716,.075),BLACK,.028,a)
        for k in range(9):box('Air vent louver',(j+(k-4)*.071,0,2.661),(.031,.630,.023),ALLOY,.003,a)
    box('Floor',(4.895,0,.411),(7.713,2.329,.196),IRON,.033,a)
    for s in [-1,1]:
        side=group(('Port' if s<0 else 'Starboard')+'   /   车窗',(0,1.227*s,0),p=a)
        box('Upper drip rail',(4.772,.068*s,2.084),(7.926,.071,.041),'Gunmetal trim',.009,side)
        box('Seat rail',(4.94,-.258*s,1.826),(7.18,.025,.025),ALLOY,.005,side)
        box('Lower rail',(4.819,0,.993),(7.815,.128,.159),'Coachwork',.012,side)
        for j in range(12):
            x=1.876+j*.613
            box('Pillar',(x,0,1.519),(.081,.092,1.018),'Coachwork',.022,side)
            box('Seal',(x,.045*s,1.519),(.05,.021,.967),BLACK,.005,side)
            if j==11:continue
            w=.563;u=x+.3065
            box('Rail',(u,0,1.51),(w,.072,.046),'Gunmetal trim',.004,side)
            for k in [-1,1]:
                z=1.51+k*.222
                win=group(('Drop light' if k==1 else 'Pane')+'  %02d'%(j+1),(u,0,z),p=side)
                plate('Glass',rounded(w-.013,.396,.054),.008,'Tinted glass',win)
                rim('Rubber bead',(0,s*.014,0),w-.013,.398,.059,.021,RUBBER,win)
                rim('Steel trim',(0,s*.036,0),w,.414,.057,.007,ALLOY,win)
                if j in [2,7,8] and k==1:
                    win.location.z-=.133;win.location.y-=.042*s
            if j%3==1:rod('Handle',(u-.05,.035*s,1.461),(u+.05,.035*s,1.461),.011,STEEL,10,side)
        for j in range(3):
            x=.812+j*.361
            box('Cab pillar',(x,0,1.519),(.056,.088,.966),'Coachwork',.012,side)
            rim('Cab window',(x+.178,s*.02,1.513),.331,.896,.066,.017,IRON,side)
            plate('Pane',rounded(.323,.883,.061),.007,'Tinted glass',side,(x+.179,0,1.514))
        if s<0:
            for j in [0,1]:
                x=1.169+.431*j
                rim('Fold door',(x,-.092,.929),.394,2.024,.061,.026,'Gunmetal trim',side)
                plate('Door glass',rounded(.308,.616,.061),.016,GLASS,side,(x,-.083,.544))
        box('Rear corner',(8.667,0,1.551),(.137,.107,.953),'Coachwork',.016,side)
        type3('Fleet number','1 9 2 6',(7.862,.088*s,.443),.131,ALLOY,'FiraMono-Bold',side,(90,0,0 if s<0 else 180))
    # Actual seat rows behind the glass.
    for j in range(10):
        for s in [-1,1]:
            x=1.612+j*.713
            if s<0 and not j:continue
            chair=group('Seat   %02d'%(j+1),(x,s*.718,.614),p=a)
            box('Seat cushion',(0,0,.219),(.424,.755,.096),'Worn leather',.043,chair)
            box('Seat back',(.211,0,.481),(.116,.735,.504),'Worn leather',.052,chair,(0,7,0))
            ball('Head restraint',(.258,-s*.138,.743),(.106,.161,.143),'Worn leather',18,chair)
            for sign in [-1,1]:rod('Leg',(.171,.262*sign,-.13),(.181,.261*sign,.294),.017,STEEL,10,chair)
    for sign in [-1,1]:
        for j in [1.94,3.62,5.29,6.962]:
            box('Interior strip',(j,sign*.569,1.978),(1.282,.042,.029),'Interior light',.004,a)
    box('Rear panel',(8.677,0,1.137),(.137,2.414,2.202),'Coachwork',.036,a)
    for s in [-1,1]:
        box('Rear window',(8.758,s*.613,1.525),(.026,1.126,.782),GLASS,.011,a)
        for z in [.393,.636,2.18]:
            cyl('Tail light',(8.769,s*1.075,z),.091,.061,ALLOY,24,a,(0,90,0))
            cyl('Lens',(8.803,s*1.075,z),.067,.01,'Running lights',24,a,(0,90,0))
    box('Bumper',(8.734,0,.102),(.211,2.602,.159),IRON,.028,a)
    return a
def schoolbus(detail=True):
    finish_bus_materials()
    section('11    ·    巴士总控／前轴作为原点')
    root=group('School bus   /   动画总控')
    section('12    ·    转向与车轮')
    chassis(root)
    section('13    ·    车头与双灯组')
    hood(root)
    section('14    ·    驾驶室与风挡')
    cab(root)
    section('15    ·    车身与乘客舱')
    body(root)
    loc(root,*[(f,(x,0,z)) for f,x,z,r in BUS_PATH])
    rotate(root,*[(f,(.42*sin(f/4),r,.24*sin(f*.123))) for f,x,z,r in BUS_PATH])
    return root

def glimpse():
    s=rig('06  •  栏杆与车灯',240,263,61,.0016)
    s['contrast']=1.129;s['exposure']=-.5;s['vignette']=.493;s['glare']=.797;s['grain']=1.18
    s.render.motion_blur_shutter=.457
    s.cycles.adaptive_min_samples=15;s.cycles.adaptive_threshold=.041
    bus=schoolbus()
    # Stagger the two headlamp cones to show the optical split through the railing.
    emit('Far pin',6.931,.38,.19)
    for o in bpy.data.objects:
        if o.name.startswith('Far') and '车头灯' in o.name:
            for item in o.children:
                if item.type=='MESH' and item.active_material in (material('Main beam'),material('Running lights')):
                    item.material_slots[0].link='OBJECT';item.material_slots[0].material=material('Far pin')
                if item.get('fx_type')=='shaft':
                    item['mask']=.673;item['slope']=.08;item['radius']=.053
                    item['link_to'].location.z=.563
                if item.type=='LIGHT':item.data.energy=42.
    for o in list(bpy.data.objects):
        if o.name.startswith('Near') and '车头灯' in o.name:
            fx('Front bloom','halation',(-.124,.012,.041),p=o,width=.038,amount=[(240,.0),(247,.32),(251,.825),(255,.38),(260,.884),(263,1.07)])
            for c in o.children:
                if c.get('fx_type')=='shaft':c['radius']=.081;c['slope']=.074;c['mask']=.798;c['link_to'].location.z=-.172
            # Separate optical centre for the lower filament. The fork follows the pitching chassis.
            lower=fx('Cutoff ray','shaft',(-.127,.0,-.067),o,b_x=0.,b_y=0.,b_z=0.,radius=.041,slope=.061,reach=3.317,soft=.43,
                seed=26,amount=[(240,.14),(246,.246),(253,1.191),(259,1.174),(263,.56)])
            tip=group('High beam • return',(-3.421,.047,-.447),p=o)
            lower['link_to']=tip
    section('01    ·    前景栏杆与斜撑')
    power('Main beam',(240,2.449),(246,4.19),(251,8.71),(256,10.31),(261,7.73),(263,4.21))
    for sgn in [-1,1]:
        y=sgn*1.847
        box('Rail foot',(-2.209,y,.189),(9.03,.096,.047),IRON,.006)
        for j in range(-24,24):
            x=-2.39+j*.096
            box('Stanchion',(x,y,.859),(.015,.023,1.453),IRON,.002)
            if j%17==0:box('Upright',(x,y-.001,.751),(.193,.155,1.582),BLACK,.018)
            z=.891+.0011*j
            box('Spindle',(x,y,z),(.035,.026,.031),ALLOY,.003,None,(0,42,0))
            cyl('Ring',(x,y,z-.063),.014,.014,STEEL,12)
        beam('Lower handrail',(-4.733,y+.154,1.471),(-1.71,y+.154,-.496),.077,.079,BLACK,.009)
        rod('Lower rail',(-4.733,y+.154,1.504),(-1.71,y+.154,-.452),.012,STEEL,16)
        box('Wall at portal',(-1.816,y,-.983),(8.1,.071,2.267),IRON,.01)
    box('Stairwell side',(-1.041,2.914,0.),(16.9,.16,7.01),'Plaster',.008)
    for j in range(8):
        box('Join',(-5.4+j*.866,2.811,.221),(.017,.033,4.91),STEEL,.002)
    area('Horizon',(-4.311,1.847,3.228),(-2.671,2.811,1.033),64.,2.614,.561)
    area('Reflection strip',(-3.43,-.07,2.481),(-1.67,-.88,.26),16,.239,1.36)
    area('Paint edge',(-3.11,-1.541,1.31),(-2.214,-.718,.47),6.72,.66,.19)
    area('Slashed reflection',(-3.159,-1.147,1.443),(-2.397,-.591,.78),27.,.89,.044)
    area('Top',(-1.646,.164,3.01),(-2.217,-.688,.531),15,1.63,.199)
    flood=area('Across the station mouth',(-2.441,.691,2.345),(-2.815,2.761,1.183),37.,2.4,.191)
    power(flood,(240,49.),(246,28.),(251,15.3),(258,6.6),(263,4.52))
    for j in range(5):
        box('Far handrail',(-2.425,2.72,.311+j*.483),(4.471,.032,.057),IRON,.005)
    spot('Reflecting bevel',(-3.822,-1.611,1.318),(-2.282,-.961,.644),39.,77,.057,.89)
    custom(s,'exposure',(240,-.109),(248,-.277),(255,-.39),(263,-.173))
    s['glare']=.793;s['grain']=.559
    for f,pt in [(237,(-2.291,-.979,.422)),(246,(-2.534,-.979,.47)),(252,(-2.689,-.979,.561)),(258,(-2.767,-.979,.721)),(263,(-2.764,-.979,.514))]:
        cam=camera(4.07,1.373,2.269,focus=pt,dist=3.93,frame=f,aperture=.536)
        cam.data.dof.focus_distance={237:4.087,246:3.781,252:3.344,258:3.593,263:3.697}[f]
        cam.data.dof.keyframe_insert(data_path='focus_distance',frame=local(f))
    fx('Backlight scatter','vapor',(-2.719,.21,.612),w=2.89,h=1.41,seed=3,amount=[(240,.117),(249,.116),(256,.072),(263,.144)],spread=.346,speed=.23)
    board('Rack focus','diffusion',.5,.5,radius=.00467,soft=.691,threshold=.416,halo=.056,flare=.0,
        amount=[(240,1.01),(245,.896),(252,.438),(257,.497),(263,.611)])
    mark(240,'Defocus');mark(254,'Beam');mark(260,'Cab clears post')
    finish(frame=257)
