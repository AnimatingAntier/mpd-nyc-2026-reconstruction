"""The two portals and the timed release of the bus. Angles and positions are shared by all three cameras."""
from rig import *
from bus import *
from street import *
from signals import pedestrian,leds,gate,symbol
BUS_MATS=['Running lights','Main beam','Interior light']
def nyc_sign(pos,rot,p,scalev=1.):
    n=group('Bus Terminal Station   /   站牌',pos,(0,0,rot),p)
    n.scale=v3(scalev)
    box('Station plaque',(0,0,0),(2.919,.048,1.082),BLACK,.014,n)
    rim('Rim',(0,-.028,0),2.875,1.032,.049,.014,IRON,n)
    type3('Station title','+ 26 St-Motion Plus Design',(-1.295,-.037,.301),.212,'Route illuminated','FiraSans-Bold',n,stretch=1.057,align='LEFT')
    type3('Line','Bus Terminal Station',(-1.093,-.037,.134),.207,'Route illuminated','FiraSans-Bold',n,stretch=1.105,align='LEFT')
    for i,ch in enumerate('ACE 1237SNQ6'):
        if ch==' ':continue
        x=-1.023+.176*i
        if i>2:
            cyl('Circle',(x,-.042,-.061),.074,.012,'Interior light',28,n,(90,0,0))
            type3('Line '+ch,ch,(x,-.056,-.061),.135,'Ink','FiraSans-Heavy',n)
        else:type3('Line '+ch,ch,(x,-.052,-.061),.144,'Route illuminated','FiraSans-Heavy',n)
    for j in range(4):
        arc=group('Marker',(.218*j-.33,-.032,-.329),p=n)
        plate('Glyph',[(-.062,0),(-.013,.056),(-.013,.019),(.061,.019),(.061,-.019),(-.013,-.019),(-.013,-.056)],.006,'Aluminium',arc,rot=(0,-90,0))
    wallgraph('Line scratched',(-.352,-.059,-.182),n,334,.434)
    return n
def bed_and_rail(x,right,p):
    sign=-1 if not right else 1
    g=station_gate((x,0,0),p,open_right=True,display=False,steps=False)
    if not right:g.rotation_euler.z=pi
    for side in [-1,1]:
        box('Station side',(0,side*1.914,-2.177),(6.475,.092,4.353),'Concrete',.014,g)
        beam('Ramp',(2.831,side*1.718,1.16),(-2.763,side*1.71,-2.44),.062,.062,STEEL,.008,g)
        for j in range(5):
            z=-.564*j
            rod('Diagonal foot',(2.546-j*.874,side*1.711,z),(2.546-j*.874,side*1.711,z+.966),.031,IRON,12,g)
        nyc_sign((-.794,side*2.056,1.213),180 if side>0 else 0,g,.525)
    nyc_sign((-3.008,0,1.084),90,g,.972)
    box('Void',(0,0,-4.412),(6.5,3.99,.237),DARK,.01,g)
    return g
def lamp_arm(x,side,sign):
    y=1.941*side;root=group('Swivel   /   柔性灯杆',(x,y,1.72))
    loc(root,(250,(x,y,1.137)),(305,(x,y,1.178)),(327,(x,y,1.574)),(344,(x,y,1.72)))
    cyl('Pivot',(0,0,0),.142,.169,IRON,24,root,b=.009)
    lathe('Shaft',(0,0,0),[(.116,.06),(.113,.172),(.078,.228),(.051,2.342),(.087,2.363),(.087,2.407)],ALLOY,24,root)
    for z in [.071,.214,2.316]:torus('Collar',(0,0,z),.103 if z<1 else .066,.016,STEEL,24,root)
    globe('Moon',(0,0,2.673),'Lamp opal',root,.29)
    point('Glow',(0,.02,2.619),39 if sign>0 else 21,.33,root)
    node=group('Wire end',(0,0,2.353),p=root)
    keys=[]
    for f,a in [(250,0),(272,0),(288,1.21),(303,.3),(310,3.48),(321,12.6),(330,15.7),(339,10.2),(347,14.2),(356,11.38),(366,13.69),(376,10.431),(387,8.2),(399,13.)]:
        ax=sign*(a if side<0 else -.784*a)
        ay=side*a*.315
        if sign<0 and f<349:ax*=.17
        keys.append((f,(ay,ax,0)))
    rotate(root,*keys)
    if G.lo==312:loc(root,(312,(x,y,1.126)),(325,(x,y,1.198)),(347,(x,y,1.388)))
    if G.lo==264 and sign==1:
        loc(root,(264,(x,y,.873)),(288,(x,y,.955)),(311,(x,y,1.147)))
    if side<0:
        fx('Lamp sync','breakup',(0,0,2.633),root,w=.37,h=.661,cell=.711,seed=72,amount=[(302,0.),(307,.462),(310,1.646),(311,1.81),(312,0.)])
    if G.lo==348:
        loc(root,(348,(x,y,1.304)),(365,(x,y,1.361)),(385,(x,y,1.467)),(395,(x,y,1.439)))
        fx('Lamp monitor','monitor',(0,0,2.303),root,width=.013,ink=2,label='LGT' if side<0 else '',seed=3+int(abs(x)*5),amount=.59)
    return root,node,keys
def camera_tree(pos):
    t=pole('Switcher   /   多摄像头灯杆',pos,5.93,.063)
    from alley import security
    emit('Pale camera housing',1.42 if G.lo==264 else .77,.597,.19)
    for j in range(12):
        a=security((0,0,2.734+j*.209),57+sin(j*.74)*44,t,phase=j*3)
        a.scale=(.558,.53,.565)
        a.animation_data_clear()
        rotate(a,(254,(7,0,j*-5)),(269,(-14,0,13+j)),(296,(-3,0,16)),(318,(-16-j,0,25)),(343,(-13,0,54)),(363,(-28,0,99)),(393,(-15,0,123)))
        b=box('Camera top',(0,-.064,.149),(.304,.699,.058),'Pale camera housing',.009,a)
        for side in [-1,1]:
            box('Side strip',(side*.142,-.025,.067),(.014,.521,.128),'Pale camera housing',.006,a)
        if j%3:box('Breathing strip',(.0,-.394,.022),(.099,.018,.031),'Pale camera housing',.008,a)
        ball('Status',(.075,-.333,.028),.031,'White',12,a)
        for k in [-1,1]:box('Bracket',(k*.088,-.07,.122),(.024,.427,.015),ALLOY,.004,a)
        if j%3==0:
            cord('Camera lead',(0,-.021,2.751+j*.209),(-.256,.073,2.733+j*.209),.25,.013,BLACK,t)
    p=pedestrian(t,(-.267,0,2.143),.642,dots=False,static=True,icon='walk',upper='wait')
    p.rotation_euler.z=rad(-12.)
    if G.lo==312:rotate(p,(311,(0,0,89)),(329,(0,0,86)),(334,(0,0,49)),(340,(0,0,-5)),(347,(0,0,0)))
    rod('Support',(0,0,1.735),(-.275,0,1.735),.023,ALLOY,18,t)
    return t
def positions(x,y,keys,target,offset=0.):
    result=[]
    for f,k in keys:
        q=Euler(angles(k))
        v=V((x,y,1.153+.567*smooth(306,343,f)))+q.to_matrix()@V((0,0,2.363-offset))
        result.append((f,target,tuple(v),(.405+sin(f*.098)*.14+.11*offset),.066))
    return result
def set_cross(n):
    section('01    ·    路口与两侧地铁')
    emit('Lamp opal',3.247,.87)
    floor=group('City block    /    城市路口')
    pavement('Floor • near',-19.73,8.3,-4.76,-2.1,p=floor)
    pavement('Floor • north',-19.73,8.3,2.1,8.874,p=floor)
    for j,(x1,x2) in enumerate([(-19.73,-15.476),(-9.025,-3.238),(3.237,8.3)]):
        pavement('Floor  %02d'%j,x1,x2,-2.1,2.1,p=floor)
    asphalt('Street   /   反射与斑马线',-4.77,w=35.,depth=14.8,p=floor,x=-5.9,cross=-5.348)
    bed_and_rail(0.,False,floor)
    bed_and_rail(-12.24,True,floor)
    section('02    ·    摇臂灯、监控杆与电缆')
    mx,my=(-7.599,-4.432) if n==7 else (-7.467,-3.924) if n==8 else (-7.951,-3.728)
    cameras=camera_tree((mx,my,.0))
    cameras.scale=(.86,.86,.886)
    bin_((mx-.451,my+.066,.012),r=.259)
    if n==7:
        scale(cameras,(264,(.86,.86,.868)),(300,(.86,.86,.861)),(305,(.76,.78,.822)),(308,(.484,.488,.732)),(311,(.001,.001,.004)))
        fx('Switcher crumble','breakup',(0,0,3.341),cameras,w=.417,h=2.113,seed=147,amount=[(293,.0),(302,.361),(307,1.066),(311,1.16)])
        fx('Discharge','breakup',(-1.157,-1.713,1.221),w=2.313,h=.881,seed=47,amount=[(298,.0),(304,.254),(311,.729)])
        bin_((-5.682,3.782,.012),r=.279)
        bin_((-5.882,4.68,.012),r=.26)
        for i in range(4):
            q=wallgraph('Heavy chalk',(-5.84+.683*i,3.638-.533*i,.019),seed=8863+i,sz=1.34)
            q.rotation_euler.x=rad(-90)
        for x in [-8.14,-6.319]:
            pole('Barrier ends',(x,5.571,.006),2.821,.043)
        cord('Loop',(-8.14,5.571,1.696),(-6.319,5.571,1.646),.26,.014,ALLOY)
        spot('Chalk wash',(-5.116,2.116,3.14),(-5.909,3.068,.019),67.,71.,.372,.868)
        bsdf('Lamp opal').inputs['Emission Strength'].default_value=5.468
    for sign in [1,-1]:
        x=-3.131 if sign>0 else -9.109
        for side in [-1,1]:
            arm,node,ks=lamp_arm(x,side,sign)
            if side==1:continue
            for j in range(3 if sign>0 else 1):
                cablekeys('Live spline — %d'%j,positions(x,side*1.94,ks,(mx,my,4.381+j*.244 if n==7 else 3.821+j*.264),j*.031),.011+.003*j,CABLE,N=30)
            for j in [0,1,2]:
                f=(x,-1.941,1.721)
                torus('Fitting',(x,-1.94,1.776+j*.026),.131,.011,ALLOY,32)
    cord('Upper service',(-13.24,3.413,8.635),(mx,my,5.002),1.036,.017,BLACK)
    cord('High wire',(-13.246,3.413,8.122),(.848,3.117,6.951),2.523,.011,BLACK)
    sec=pole('Back signal',(-.929,4.412,.0) if n==8 else (-2.167,4.412,.0),5.163,.051)
    if n==8:sec.rotation_euler.z=rad(-69)
    pedestrian(sec,(-.46,.0,3.982),.626,dots=True,static=True,icon='walk',upper='wait')
    for z in [3.642,4.363]:rod('Bracket',(-.486,0,z),(.06,0,z),.024,ALLOY,18,sec)
    cord('Remote wire',(-3.131,1.941,4.071),(sec.location.x,4.412,4.582),.136,.012,CABLE)
    for j in range(4):
        barrier('Track barrier',(-11.471+j*4.22,6.71,.011),4.238,.871)
        box('Plinth',(-11.431+j*4.22,6.864,.097),(4.327,.461,.152),'Concrete',.011)
    for x,y in [(-8.82,.64),(-4.393,4.348),(-6.291,-2.23)]:drain((x,y,.013),.382)
    section('03    ·    砖墙、画报与攀梯')
    box('West wall',(-14.171,3.786,6.83),(11.283,1.025,13.66),'Concrete',.033)
    box('West return',(-8.574,6.732,6.83),(.291,6.847,13.66),'Concrete',.021)
    for j in range(7):
        box('Ledge',(-14.171,3.234,.24+j*2.287),(11.283,.162,.071),IRON,.008)
    for x in [-9.98,-9.342,-10.197,-15.27,-15.421]:
        cyl('Riser',(x,3.159,5.264),.049,10.528,IRON,18)
        for j in range(5):cyl('Band',(x,3.159,.4+j*1.915),.063,.059,ALLOY,16)
    for j in range(32):rod('Rung',(-9.971,3.12,1.815+j*.263),(-9.362,3.12,1.815+j*.263),.018,STEEL,12)
    for j in range(0 if n==9 else 9):
        x=-15.312+j*.665;z=1.42+(j%3)*.772
        lines=[('MOTION',.294,.316,True),('PLUS +',.282,.099,True),('DESIGN',.133,-.039,False),('FESTIVAL',.132,-.159,False),('NEW  YORK',.084,-.337,False)] if not j%3 else [('ANIMATION',.203,.248,True),('FESTIVAL',.193,.082,True),('26',.591,-.236,False)] if j%2 else [('LIVE',.417,.263,False),('LOUDER',.216,.033,True),('NYC',.359,-.262,False)]
        a=poster('City bill %d'%j,(x,3.12-j*.043,z),1.168+(j%4)*.129,1.735+(j%3)*.382,lines,wear=.533,seed=67+j)
        a.rotation_euler.y=rad(7.5*sin(j*3.41))
    for j in range(15):wallgraph('Tag',(-14.079+(j%6)*.971,3.064,3.77+(j%5)*.752),seed=234+j,sz=1.15+.25*sin(j))
    if n==7:
        for x,y in [(-6.071,4.149),(-6.184,2.913)]:
            wallgraph('Pavement chalk',(x,y,.009),seed=int(abs(y)*72),sz=1.431).rotation_euler.x=rad(-90)
        area('Camera housing glint',(-8.815,-5.916,4.041),(-7.752,-4.491,3.511),63.,1.644,.591)
        area('Headlights higher',(-2.02,-2.61,2.139),(-2.629,-1.106,1.564),16.,.126,1.578)
        area('Grate kick',(-.902,-3.51,3.862),(-1.039,-1.184,1.252),62.,1.619,.39)
        spot('Station lamp',(-1.095,2.462,3.819),(-1.671,-.224,.183),307.,65.,.417,.73)
        area('Window cut',(-.675,1.638,2.569),(-3.754,-.387,1.345),72.,1.57,.414)
        area('Floor gobo',(-1.749,2.596,4.936),(-3.811,.045,.199),39.,2.966,.695)
        b=bsdf('Windshield glass');b.inputs['Emission Color'].default_value=rgb(1.)
        b.inputs['Emission Strength'].default_value=.486
        area('Back of cab',(-2.337,-.671,3.719),(-2.651,.143,1.607),151.,.297,1.724)
        area('Reflection across bonnet',(-2.186,1.06,3.153),(-3.981,-.031,1.844),97.,2.07,.314)
    bsdf('Puddle').inputs['Emission Color'].default_value=rgb(1.)
    bsdf('Puddle').inputs['Emission Strength'].default_value=.0053
    return floor
def light_cross(n):
    s=G.scene
    s['grain']=1.416;s['glare']=.734;s['contrast']=1.163;s['vignette']=.433
    area('Overcast',(-4.672,.042,7.032),(-3.737,0.,.18),206,6.657,3.771)
    area('Long edge',(-4.36,3.672,5.168),(-3.374,0.,1.753),293,4.511,.494)
    area('Window slash',(-7.15,2.327,3.594),(-4.487,-1.07,1.427),117.,3.135,.372)
    area('Bumper glint',(-5.743,-3.413,3.618),(-3.487,-.65,.911),71.,2.239,.312)
    area('Roof strip',(-1.433,-1.472,5.619),(-3.482,.14,1.077),36.,.19,1.31)
    area('Pit',(-1.716,1.36,-1.73),(-2.817,0.,1.19),51.,2.,.2)
    spot('West pool',(-5.813,-1.017,6.027),(-6.909,1.158,0.),281.,48.,.381,.631)
    spot('Poster wash',(-7.063,-1.683,6.739),(-11.548,3.307,2.635),309.,43,.337,.738)
    if n>=8:
        area('Night backdrop',(-6.087,9.465,5.823),(-6.214,-1.958,1.717),326.,10.973,5.613)
        area('Street reflection',(-5.36,3.337,8.073),(-6.614,-8.757,.016),319.,4.041,1.916)
        area('Lens slit',(-11.98,1.468,4.542),(-11.156,-4.731,1.21),143.,2.617,.328)
        area('Rear edge',(-1.524,5.837,4.759),(-2.017,-5.287,1.86),259.,5.459,.21)
        mat('Frosted far sash',.082,.19,.314,.111,31.,grain=.93)
        emit('Frosted far sash',1.817 if n==8 else .64,.082,.356)
        for o in bpy.data.objects:
            if o.name.startswith('Glass') and o.parent and o.parent.parent and o.parent.parent.name.startswith('Starboard'):
                if o.type!='MESH':continue
                o.material_slots[0].link='OBJECT'
                o.material_slots[0].material=material('Frosted far sash')
            if o.get('fx_type')=='shaft':o['mask']=.647
        area('Camera housing wash',(-8.155,-5.735,4.713),(-7.458,-3.786,3.113),52.,1.644,.512)
        area('Poster reading',(-10.821,-.688,4.821),(-12.279,3.016,3.074),181.,2.737,.832)
        area('Road reflection bank',(-4.657,-2.679,1.316),(-4.861,-8.758,-.077),37.,2.661,.274)
        spot('Camera side sheen',(-5.161,-6.238,3.271),(-3.333,-1.82,1.862),78,47.,.308,.628)
        if n==9:
            area('Wet tarmac rim',(-10.692,-1.144,1.877),(-11.268,-8.782,-.194),81.,1.557,.169)
            area('Moonlit signs',(.721,-12.887,3.361),(1.971,-9.677,.14),29.,1.312,1.93)
            area('Near rail',(-1.188,-4.188,3.376),(-1.296,-1.904,.969),12.,1.617,.199)
            area('Left edge strip',(-14.521,-.009,5.024),(-10.823,-5.851,.271),61.,2.633,.184)
            area('Sheet metal',(-1.16,-3.749,3.613),(.374,-9.973,1.152),81.,2.689,.245)
            area('Overhead reflector',(2.138,-2.314,6.427),(4.221,2.216,5.266),183.,1.601,.564)
            area('Portrait',(-12.317,-.074,4.329),(-12.333,3.174,5.032),44.,1.03,1.23)
        lamp=material('Lamp opal')
        bsdf(lamp).inputs['Emission Strength'].default_value=6.17
        if n==8:
            box('Dark foreground return',(-9.089,-4.679,2.93),(2.387,.321,6.128),BLACK,.013)
            for j in range(3):
                cyl('Drain pipe',(-8.626+.24*j,-4.841,2.945),.037,5.89,IRON,14)
            area('Rake on the hood',(-4.433,-2.089,4.643),(-3.953,-.215,1.442),111.,2.13,.133)
            area('Moving specular',(-5.314,2.041,3.831),(-6.583,-.04,1.619),121.,3.336,.183)
            point('Hot reflections',(-1.494,.957,2.998),26.45,.349)
    return s
def overhead():
    s=rig('07  •  巴士出站／俯拍',264,311,36,.0086)
    bus=schoolbus()
    bus.scale=(.95,.878,.872)
    loc(bus,*[(f,(x+.31*(1.-smooth(271,310,f))+.257*(1.-smooth(262,274,f)),0,z-.11*(1.-smooth(282,310,f))-.137*(1.-smooth(262,275,f))+.131*smooth(291,311,f))) for f,x,z,r in BUS_PATH])
    pressure(bus)
    set_cross(7)
    light_cross(7)
    s['exposure']=-.44;s['grain']=1.104;s['glare']=1.087;s['vignette']=.329
    custom(s,'exposure',(264,-.649),(278,-.647),(296,-.581),(311,-.298))
    s.cycles.adaptive_threshold=.047;s.cycles.adaptive_min_samples=7
    for f,ya,el,span,x,y,u,v,dist in [(264,42.7,24.6,11.189,-3.131,0,.534,.637,15.97),(285,40.2,25.1,11.267,-3.131,0,.544,.657,17.22),(311,35.31,25.9,11.533,-3.131,0,.529,.661,19.51)]:
        camera(ya,el,span,u,v,(x,y,0),dist=dist,frame=f,aperture=.651)
    fx('Feedback','breakup',(.443,0.,1.18),bus,w=1.896,h=1.86,seed=81,amount=[(269,0.),(275,.943),(282,1.051),(293,.825),(301,.133),(305,0.)])
    fx('Cab pressure behind screen','vapor',(.781,-1.41,2.148),bus,w=.67,h=.519,occlusion=.438,seed=752,spread=.88,speed=.944,
        amount=[(270,.0),(275,.37),(283,.99),(291,1.27),(296,1.44),(301,.17),(305,.0)])
    fx('Cab escape','vapor',(1.074,-1.471,1.532),bus,w=.889,h=.739,occlusion=.325,seed=621,spread=.857,speed=.991,
        amount=[(282,.0),(293,.361),(305,.91),(311,1.02)])
    fx('Horizontal slip','breakup',(.451,-.271,.386),bus,w=.713,h=.434,seed=27,amount=[(304,0.),(309,.439),(311,.543)])
    fx('Flare drift','vapor',(-3.167,.214,.516),w=4.717,h=3.131,seed=89,spread=.36,speed=.311,amount=.042)
    fx('Lamp mist','vapor',(-5.083,-1.134,2.037),w=4.44,h=3.796,seed=913,spread=.641,speed=.238,amount=.032)
    fx('Headlight slip','breakup',(-1.79,-.861,.125),bus,w=.491,h=.641,seed=527,amount=[(296,0.),(303,.467),(311,.966)])
    for f,name in [(264,'Portal'),(270,'Drive'),(276,'Feedback'),(297,'Clearance'),(309,'Cut')]:mark(f,name)
    finish(frame=303)

def pressure(bus):
    # The wide shot has a separate set of west-side jets and exit curves.
    # Keep the two earlier camera rigs intact, including keys past the edit.
    avenue = G.lo == 348
    # Sources have positions in metres, nozzle radius, velocity and keyed mass flow.
    for sign in [-1,1]:
        fx('Wheel jet','steam',(.207,sign*1.249,.126),bus,radius=.231,vx=-.653,vy=.767*sign,vz=.59,chaos=1.164,
            amount=[(267,0.),(276,1.1),(285,.21),(296,.56),(305,1.49),(311,1.76),(318,2.34),(324,.945),(328,0.)])
        fx('Door vapour','steam',(1.307,sign*1.374,.558),bus,radius=.213,vx=.91,vy=.409*sign,vz=1.13,chaos=1.126,
            amount=[(271,0.),(284,.611),(294,.122),(306,.56),(313,1.537),(321,1.86),(325,.475),(329,0.)])
        fx('Shaft pressure','steam',(-2.142,sign*1.436,.377),radius=.269,vx=-2.367,vy=.17*sign,vz=.91,chaos=1.483,
            amount=[(283,0.),(291,.49),(303,.294),(318,1.14),(328,.41),(335,0.)])
        fx('West jet','steam',(-9.023,sign*1.412,.156),radius=.209,vx=2.417,vy=.32*sign,vz=.942,chaos=1.483,
            amount=[(356,0.),(363,.467),(376,1.132),(380,1.322),(393,.168)])
    # Pressure builds inside the west-facing hood, and escapes to the curb.
    for side in [-1,1]:
        fx('Cold start – bumper','steam',(-1.376,side*1.079,.373),bus,radius=.282,vx=-1.357,vy=.341*side,vz=.422,chaos=1.737,
            amount=[(264,.0),(269,.227),(275,.968),(283,.624),(291,1.086),(302,.93),(308,.43),(313,.061),(318,.0)])
        fx('Side relief valve','steam',(.752,side*1.268,1.254),bus,radius=.288,vx=.941,vy=.647*side,vz=1.334,chaos=1.546,
            amount=[(265,.0),(272,.686),(282,.572),(293,.537),(304,.427),(310,.387),(317,.166),(322,.0)])
    fx('Windscreen wisp','steam',(.197,-.06,2.12),bus,radius=.194,vx=1.018,vy=-.736,vz=.739,chaos=2.1,
        amount=[(272,.0),(278,.414),(283,.682),(291,.862),(302,.158),(307,.0)])
    fx('Roof pressure','steam',(.977,-1.161,2.034),bus,radius=.337,vx=.569,vy=-.317,vz=1.28,chaos=1.337,
        amount=[(264,0.),(275,.643),(284,1.41),(293,1.606),(298,.457),(303,.018),(310,.0)])
    fx('Nozzle above step','steam',(1.363,-1.246,1.192),bus,radius=.341,vx=.199,vy=-.427,vz=1.63,chaos=1.62,
        amount=[(285,.0),(296,.631),(306,.784),(312,1.245),(317,.976),(327,.0)])
    fx('Door line','steam',(2.085,-1.367,.73),bus,radius=.311,vx=.68,vy=-.433,vz=.971,chaos=1.76,
        amount=[(293,.0),(306,.625),(316,1.116),(320,.791),(327,.361),(332,.0)])
    fx('Warm layer','steam',(-5.316,-.558,.383),radius=.558,vx=.421,vy=-.493,vz=.128,chaos=1.774,
        amount=[(315,.0),(322,.419),(329,.573),(334,.278),(338,.0)])
    fx('Street draught','steam',(-10.824,-1.241,.636) if avenue else (-10.575,-1.241,.803),
        radius=.527 if avenue else .643,vx=3.17 if avenue else 3.16,vy=.244 if avenue else .866,vz=.421 if avenue else 1.415,chaos=1.63,
        amount=[(357,.0),(370,.462),(380,.923),(388,.718),(392,.32),(395,.071)])
    fx('At pavement','steam',(-4.154,-.092,.191),radius=.429,vx=-1.23,vy=-1.315,vz=.611,chaos=1.897,
        amount=[(294,0.),(300,.29),(309,.45),(321,.933),(325,.781),(331,0.)])
    fx('Lower jet','steam',(-5.332,-.743,.166),radius=.373,vx=.92,vy=-.581,vz=.439,chaos=1.628,
        amount=[(311,0.),(318,.24),(322,1.167),(328,.893),(332,0.)])
    fx('Rear axle','steam',(6.141,-1.147,.243),bus,radius=.347,vx=.81,vy=-.697,vz=.8,chaos=1.221,
        amount=[(342,0.),(353,.082),(365,.396),(369,.633 if avenue else .74),(379,.518 if avenue else 1.215),(387,0.)])
    fx('West portal','steam',(-9.17,-.517,.297),radius=.547,vx=3.019 if avenue else 2.138,vy=-.793 if avenue else -.67,vz=.436 if avenue else 1.192,chaos=1.5,
        amount=[(362,0.),(367,.69),(371,.822),(381,1.542),(388,.234),(395,.0)])
    fx('Wheel enveloping jet','steam',(-.076,-1.617,.219),bus,radius=.337,vx=-.957,vy=-.341,vz=1.486,chaos=1.471,
        amount=[(295,0.),(306,.143),(312,.961),(318,1.324),(323,.913),(328,.02),(329,0.)])
    fx('Front counterflow','steam',(-4.559,-1.521,.877),radius=.438,vx=-1.343,vy=-.793,vz=1.581,chaos=1.816,
        amount=[(301,0.),(307,.32),(312,.914),(319,.74),(324,.107),(327,0.)])
    fx('Door upper flow','steam',(.763,-1.583,.775),bus,radius=.268,vx=.687,vy=-.42,vz=1.951,chaos=2.251,
        amount=[(302,0.),(309,.277),(316,.901),(319,1.288),(326,.355),(329,0.)])
    tail=fx('West cross wind','steam',(-8.984,-1.322,.824),radius=.559,vx=3.341,vy=-.137,vz=.728,chaos=2.23,
        amount=[(354,0.),(362,.153),(371,.613),(378,.794),(387,.411),(393,.017)])
    if avenue:loc(tail,(354,(-8.329,-.469,.536)),(367,(-7.311,-.421,.390)),(377,(-6.648,-1.118,.533)),(390,(-7.214,-1.023,.342)))
    else:loc(tail,(354,(-8.329,-.469,.536)),(367,(-7.582,-.393,.478)),(377,(-6.728,-.994,.737)),(390,(-6.214,-1.023,.342)))
    fx('West return flow','steam',(-10.727,-1.112,1.099),radius=.592,vx=-2.917 if avenue else -1.831,vy=-.399,vz=.896 if avenue else 1.167,chaos=1.632,
        amount=[(369,0.),(376,.061),(382,.197),(387,1.167),(392,1.216),(395,.832)] if avenue else
               [(369,0.),(376,.164),(382,.478),(387,.814),(392,.614),(395,.137)])
    fx('Volume control    /    蒸汽明暗','steam_settings',density=1.387,detail=.825,advect=.86,
       light=[(264,.921),(275,1.071),(285,.961),(294,.984),(309,.921),(321,.934),(328,.794),(337,.494),(344,.387),(351,.476)]+([(372,.693),(382,.771),(395,.883)] if avenue else [(372,.873),(382,1.009),(395,.819)]),
       amount=[(264,0.),(271,.667),(277,1.129),(309,1.042),(315,1.006),(323,.928),(332,.857),(338,.827),(348,.47),(354,.235)]+([(367,.783),(376,.816),(384,.937),(395,1.173)] if avenue else [(367,.798),(374,1.),(395,.85)]))

def facades(n):
    section('04    ·    夜空与楼群')
    skyline(-6.082,seed=143,ground=-6.78,base=18.11)
    loft=building((-14.131,18.031,-5.167),8.611,6.251,13.015,seed=226,angle=-12,density=.338,unit=.46,tiered=False)
    tower=building((4.671,22.491,-6.089),6.55,7.263,16.852,seed=523,angle=14,density=.413,unit=.41,tiered=False)
    if n==9:
        building((9.111,12.583,-6.962),7.317,6.189,24.381,seed=687,angle=-8,density=.384,unit=.363,tiered=False)
        # Setback clock tower visible above the west wall.
        peak=group('Spire',(-7.124,11.377,5.132),(0,0,13));peak.scale=(.648,.68,.843)
        for j in range(4):
            w=2.107-j*.521;z=.832+j*1.116
            box('Tier',(0,0,z),(w,w,1.685),'Black façades',.073,peak)
            for k in range(5):
                if (j+k*3)%7 in [3,6]:continue
                x=(k-2)*w/5
                box('Lit slot',(x,-w*.5-.006,z),(.126,.041,.357),'Tower lights 2',.014,peak)
        box('Basement',(0,0,-3.419),(2.11,2.114,6.97),'Black façades',.011,peak)
        rod('Spire',(0,0,4.281),(0,0,7.523),.044,ALLOY,8,peak)
    # Smaller panes imply the correct distant scale at this focal length.
    for ob in bpy.data.objects:
        if not ob.name.startswith('Pane array'):continue
        data=ob.data
        for j in range(0,len(data.vertices),8):
            vs=[data.vertices[j+k] for k in range(8)]
            center=sum((v.co for v in vs),V((0,0,0)))/8.
            for v in vs:v.co=center+(v.co-center)*.596
    return loft
def follow(bus):
    # Keep screen-space link lines projected from the same objects as the mesh.
    a=fx('Wheel lock','cross',(0,-1.254,.0),bus,ink=1,width=.011,amount=[(312,.25),(317,.8),(320,.991),(340,.667)])
    b=fx('Pivot marking','monitor',(-3.134,-2.142,1.703),ink=1,width=.024,label='0_24',seed=61,bar=29,amount=.76)
    c=fx('Litter bin lock','monitor',(-7.963,-3.948,.778),ink=2,width=.038,label='STR CONE\n  02_1X',above=1,seed=89,bar=47,amount=.94)
    d=fx('Camera 12','monitor',(-7.585,-4.079,3.223),ink=2,width=.025,seed=619,amount=[(316,0.),(329,.38),(337,.76),(341,.731)])
    e=fx('Roof clearance','monitor',(.537,-1.,2.512),bus,ink=2,width=.018,seed=47,amount=.692)
    for name,src,tar in [('Wheel to post',a,b),('Pole distance',c,d),('Height link',d,e)]:
        q=fx(name,'route',src.location,src.parent,b_x=0.,b_y=0.,b_z=0.,ink=2,amount=[(312,.194),(323,.539),(335,.811),(337,.68)])
        q['link_to']=tar
    fx('Upper reference','monitor',(-1.331,4.123,3.608),ink=1,seed=99,width=.032,amount=.813)
    fx('End panel','monitor',(8.732,-1.226,2.013),bus,ink=2,seed=426,width=.014,amount=.841)
    fx('Behind panel','breakup',(8.222,-1.226,.783),bus,w=.429,h=1.476,seed=631,amount=[(340,0.),(344,.873),(346,.346)])
    fx('Brake feedback','breakup',(6.33,-1.311,-.028),bus,w=.621,h=.537,seed=673,amount=[(335,0.),(340,.625),(345,.81)])
def side():
    s=rig('08  •  巴士扬起／侧面',312,347,35,.0032)
    bus=schoolbus()
    scale(bus,(310,(.965,.943,.968)),(319,(.972,.921,.947)),(328,(.99,.96,.968)),(343,(.99,.96,.99)))
    loc(bus,*[(f,(x-.714*(1.-smooth(327,339,f)),0,z-.08*(1.-smooth(323,335,f))+.271*(1.-smooth(312,322,f))-.129*smooth(322,328,f)*(1.-smooth(330,336,f)))) for f,x,z,a in BUS_PATH])
    set_cross(8);light_cross(8);facades(8);pressure(bus);follow(bus)
    s.render.motion_blur_shutter=.263;s['exposure']=-.548;s['contrast']=1.192;s['grain']=1.021;s['glare']=.96;s['vignette']=.24
    s.cycles.adaptive_min_samples=7;s.cycles.adaptive_threshold=.05
    for f,yaw,el,u,v,span,dep in [(312,4.18,3.936,.697,.897,9.144,16.13),(327,3.13,2.571,.704,.902,9.518,17.71),(347,2.47,1.529,.648,.872,10.14,18.21)]:
        camera(yaw,el,span,u,v,(-3.132,-1.13,0),dist=dep,frame=f,aperture=1.267)
    board('Night volume','sky',.54,.261,fall=16.216,near=20.284,hot=.597,cold=.248,amount=.931,seed=7,speed=.348,bokeh=.00527)
    fx('Escape valve','vapor',(1.074,-1.471,1.532),bus,w=.829,h=.767,occlusion=.617,seed=621,spread=.937,speed=.991,
        amount=[(312,1.13),(318,.436),(323,.097),(326,.0)])
    fx('Steam over wheel','vapor',(.392,-1.571,.141),bus,w=.787,h=.914,occlusion=.584,seed=532,spread=.893,speed=.751,
        amount=[(312,.91),(319,.653),(323,.119),(326,.0)])
    fx('Raised dust','vapor',(-4.671,3.567,2.417),w=7.11,h=4.217,seed=13,spread=.52,speed=.423,amount=.054)
    for j in range(3):
        cord('Camera service',(-7.459,-3.936,3.834+j*.162),(-2.615,-2.012,3.637+j*.061),.565+j*.078,.0155+j*.003,BLACK)
    fx('Moving distortion','breakup',(3.432,-1.124,1.47),bus,w=3.194,h=.641,seed=422,amount=[(333,0.),(338,.434),(343,.659),(347,.621)])
    custom(s,'exposure',(312,-.538),(325,-.549),(334,-.438),(347,-.276))
    for f,name in [(312,'Pressure'),(320,'Jets'),(328,'Crest'),(338,'Contact'),(344,'Rebound')]:mark(f,name)
    finish(frame=320)
def light_cross_signal(n,pos,r=.494,p=None):
    a=group(n,pos,p=p)
    def octagon(radius):
        return [(radius*cos((i+.5)*TAU/8.),radius*sin((i+.5)*TAU/8.)) for i in range(8)]
    plate('Back plate',octagon(1.085*r),.119,IRON,a,b=.013)
    plate('Screen',octagon(1.04*r),.021,'Flecked black',a,(0,-.068,0),b=.004)
    curve('Rim',[(x,-.085,z) for x,z in octagon(1.063*r)],.013,STEEL,a,cyclic=True)
    for i in range(4):
        t=i*pi/2+.778
        cyl('Screw',(.89*r*cos(t),-.091,.89*r*sin(t)),.012,.027,ALLOY,8,a,(90,0,0))
    m=group('Indicator   /   旋转加号',(0,-.086,0),p=a)
    leds('All dots','full',r*1.905,GLASS,a,(0,-.078,0),13,.366,True)
    for i in range(11):
        for j in range(11):
            if (i-5)**2+(j-5)**2>=24 or abs(i-5)>1 and abs(j-5)>1:continue
            sub=group('Plus   %02d • %02d'%(i,j),((i-5)*r*.159,0,(j-5)*r*.159),p=m)
            cyl('Light',(0,-.004,0),.068*r,.003,'Lamp opal',16,sub,(90,0,0))
            if abs(i-5)>1:
                if r>.45:scale(sub,(348,1.),(357,.781),(362,1.),(376,.917),(384,.311),(391,1.))
                else:scale(sub,(348,.0001),(354,.0001),(361,1.),(374,1.),(380,.0001),(387,1.))
    rotate(m,(348,(0,0,0)),(355,(0,42,0)),(360,(0,85,0)),(365,(0,149,0)),(370,(0,266,0)),(376,(0,361,0)),(388,(0,481,0)),(395,(0,540,0)))
    return a
def fixtures():
    section('05    ·    指示灯与引导线')
    support=gantry((1.303,2.431,.013),10.281,6.571)
    loc(support,(348,(1.303,2.431,.013)),(356,(1.303,2.431,1.137)),(365,(1.303,2.431,1.884)),(385,(1.303,2.431,1.572)),(395,(1.303,2.431,1.027)))
    cyl('Telescopic post',(1.303,2.431,1.566),.117,3.132,ALLOY,32)
    sig=light_cross_signal('Long range indicator',(2.876,2.121,5.161),.412,support)
    sig.location.x-=1.303;sig.location.y-=2.431
    rod('Suspension',(1.573,-.292,5.481),(1.573,-.016,6.53),.043,ALLOY,12,support)
    pole('Close signal',(1.357,-10.576,-.14),3.348,.049)
    board0=light_cross_signal('Octagon  /   近灯',(1.357,-10.576,3.264),.488)
    cone((-1.617,-10.084,-.17),.896)
    cone((.81,-9.918,-.17),.935)
    cord('Barrier rope',(-1.617,-10.084,.329),(.81,-9.918,.287),.251,.019,BLACK)
    roadblock((2.996,-9.917,-.151),1.789,angle=-7.5)
    for j in range(6):
        box('Debris',(.861+j*.246,-10.51+.05*sin(j),-.119),(.302,.155,.059),'Concrete',.015,None,(0,0,j*83))
    emit('Small retrofit',3.147,.55)
    roadblock((2.227,-10.221,-.15),1.566,angle=1.227)
    for i in range(7):
        box('Road sign bulb',(.768+.441*i,-.232,5.682),(.097,.117,.038),'Small retrofit',.006,support)
    board('Overhead light','micro',.5,.356,ink=1,amount=.653,label='+.33')
    a=fx('Traffic detection','monitor',(0,-.124,-.011),board0,width=.027,ink=2,seed=66,amount=.873,bar=42)
    b=fx('Barrier detection','monitor',(-1.617,-10.084,.39),width=.019,ink=2,seed=111,label='STR _CONE',amount=.82)
    c=fx('Overhead','monitor',(0.,-.03,6.135),support,width=.026,ink=2,seed=56,label='SIGN',amount=.677)
    d=fx('Station','monitor',(-3.125,-1.991,3.652),width=.013,ink=2,seed=132,amount=.682)
    for n,i,j in [('Angle',a,b),('Diagonal',a,c),('Cable',c,d)]:
        x=fx(n,'route',i.location,i.parent,b_x=0.,b_y=0.,b_z=0.,ink=2,amount=.61)
        x['link_to']=j
    for x,y,h in [(-13.121,-2.236,.36),(-10.325,-2.238,.361),(0.,-3.478,.621),(2.796,-3.389,.357),(-4.727,.247,.516)]:
        fx('Marker','pin',(x,y,h),width=.0023,ink=2,amount=.58)
    fx('Bus index','readout',(-11.763,-2.284,.129),label='SUB_STR',ink=0,size=12.,amount=.75)
    fx('Gantry','readout',(2.132,-.354,4.916),support,label='SIGN LFT, 06_YET',ink=0,size=13.,amount=.8)
    fx('Cutover','breakup',(0,-.03,-.02),board0,w=.732,h=1.041,amount=[(360,0.),(366,.794),(372,1.16),(383,1.48),(388,1.177),(391,0.)],seed=67)
    fx('Smoke tear','breakup',(-9.132,-1.419,1.213),w=2.036,h=1.032,seed=21,amount=[(381,0.),(388,.736),(394,1.167)])
    return board0

def avenue_cues(bus):
    """09 • The bus coasts towards the west ramp and drops past the raised column.
    The cue list is kept here so adjustments to this view leave 06–08 untouched.
    """
    poses=[(348,-10.187,.391,.16),(352,-10.887,-.148,-4.87),
           (356,-11.762,-.73,-10.58),(360,-12.512,-1.253,-16.96),
           (364,-13.245,-1.923,-24.3),(369,-13.91,-2.739,-34.7),
           (375,-14.771,-3.957,-46.26),(379,-15.199,-4.613,-48.4),
           (382,-15.588,-5.167,-49.34),(384,-15.844,-6.31,-51.33),
           (387,-16.083,-8.928,-52.87),(391,-16.364,-10.472,-54.18),
           (396,-16.883,-12.912,-57.)]
    loc(bus,*[(f,(x,0,z)) for f,x,z,a in poses])
    rotate(bus,*[(f,(.36*sin(f/4),a,.29*sin(f*.139))) for f,x,z,a in poses])
    power('Frosted far sash',(348,.948),(355,.683),(363,.354),(371,.085),(381,.048),(389,.034))
    power('Interior light',(348,.541),(357,.418),(365,.221),(373,.115),(381,.041))
    # Exterior paint sits in shadow. The side panels only catch a reflection of the street.
    mat('Blackened brick',.029,.136,.596,.273,19.,spec=.219,grain=.669)
    for ob in bpy.data.objects:
        if ob.name in ('West wall','West return'):
            ob.material_slots[0].link='OBJECT'
            ob.material_slots[0].material=material('Blackened brick')
        if ob.type=='LIGHT':
            base=ob.name.split('.')[0]
            ob.data.energy*={'Poster wash':.21,'Poster reading':.38,'Dancer wash':.40,'Portrait':.326,'Glow':.527,
                  'Street reflection':.322,'Road reflection bank':.27,'Wet tarmac rim':.213,'Overcast':.717,
                  'Sliver over tarmac':.716,'Rear edge':.566,'Night backdrop':.427,'Long edge':.734,
                  'Camera housing wash':1.322,'Left edge strip':.424,'Reflected window':.853,'Inside portal':.116}.get(base,1.)
    for m in ['Oil on tar','Patch','Pitted gutter','Faded stripe','Coachwork']:
        shader=bsdf(m)
        shade=.477 if m=='Coachwork' else (.731 if m=='Faded stripe' else .689)
        shader.inputs['Specular IOR Level'].default_value=.111 if m!='Coachwork' else .256
        if m!='Coachwork':shader.inputs['Metallic'].default_value=.168
        for a in material(m).node_tree.nodes:
            if a.type=='VALTORGB':
                for e in a.color_ramp.elements:
                    e.color=rgb(e.color[0]*shade)
    # The taxiway stripes are a relief on the road; place them above the ripple mesh.
    stripe=bsdf('Faded stripe');stripe.inputs['Emission Color'].default_value=rgb(.11)
    stripe.inputs['Emission Strength'].default_value=.301
    for ob in bpy.data.objects:
        if ob.name.startswith(('Crosswalk','Stripe loss')):
            ob.location.z+=.008
            ob.location.x+=.39
    section('07    ·    对岸栏杆与缆索')
    barrier('Across the block',(-6.137,3.532,.029),6.596,1.36)
    barrier('Square fence',(-2.184,3.514,1.482),3.197,.744)
    cord('From gantry to brickwork',(-9.863,3.093,7.246),(1.307,2.327,6.002),1.165,.012,BLACK)
    cord('Tram wire',(-8.13,-3.712,4.158),(1.298,2.432,5.238),1.173,.019,CABLE)
    cord('Low wire',(-8.13,-3.717,3.986),(-1.211,3.826,4.192),.933,.014,CABLE)
    area('Rear scatter',(-7.034,3.117,2.619),(-6.678,-.128,1.358),72.1,3.268,1.093)
    # Recesses of the pier do not carry any baked poster light.
    area('Post kick',(-10.452,-3.556,2.988),(-8.328,-3.481,2.671),14.9,1.382,.267)
    area('Near curb',(.091,-10.741,1.873),(1.405,-10.289,1.352),16.4,.783,.68)
    spot('Portal catch',(-11.991,2.792,3.377),(-13.172,-.107,.467),217.,69.,.112,.883)
    fx('Bus wake','breakup',(-12.558,-1.071,2.714),w=2.863,h=1.929,seed=376,amount=[(382,.0),(386,.818),(391,.936),(395,.981)])
    fx('Dissolve at curb','shred',(-11.486,-1.228,2.311),w=3.166,h=1.393,seed=128,amount=[(382,.0),(386,.146),(391,.262),(395,.526)])

def wide():
    s=rig('09  •  巴士入地／街口',348,395,34,.0053)
    bus=schoolbus()
    set_cross(9);light_cross(9);facades(9);pressure(bus)
    fixtures();night_bills();avenue_cues(bus)
    s['glare']=.897;s.render.motion_blur_shutter=.316;s['exposure']=-.496;s['grain']=.981;s['vignette']=.322;s['contrast']=1.112
    s.cycles.adaptive_threshold=.046;s.cycles.adaptive_min_samples=7
    for f,yaw,el,u,v,span,dep in [(348,.368,2.153,.438,.787,23.122,36.761),(364,.237,1.92,.435,.824,22.518,36.062),(375,.156,1.713,.431,.819,21.801,35.621),(395,-.069,1.127,.426,.809,20.883,34.816)]:
        camera(yaw,el,span,u,v,(-6.12,-1.832,0.),dist=dep,frame=f,aperture=2.791)
    board('Street    /    反光纹理','street_reflection',.5,.887,top=.838,distance=32.,amount=1.315,seed=721,glint=.427,glint_u=.594,glint_w=.153,pitch=383.,polarize=.91,floor=.124)
    board('Low clouds','sky',.525,.277,near=[(348,42.443),(395,40.496)],fall=20.641,hot=.612,cold=.446,amount=.948,seed=90,speed=.37,bokeh=.000872,spread=1.184)
    for i in range(3):
        fx('Drifting vapour','vapor',(-6.634+1.984*i,13.+i,2.12+i*3.129),w=6.84,h=5.911,white=.728,seed=i*134,amount=.174,spread=.714,speed=.32)
    fx('Fog bank','vapor',(-4.871,7.091,5.526),w=5.172,h=7.233,white=.644,seed=431,amount=.374,spread=.397,speed=.28)
    fx('Backdraft','vapor',(-6.661,2.649,1.182),w=3.764,h=2.617,white=.922,seed=923,amount=[(348,.043),(361,.12),(371,.143),(381,.124),(389,.143),(395,.171)],spread=.794,speed=.581)
    for f,t in [(348,'Level street'),(357,'Nose dives'),(375,'Towards portal'),(385,'Cleared'),(391,'Smear')]:mark(f,t)
    finish(frame=363)

def night_bills():
    from shelter import paper,paste
    section('06    ·    街头张贴与地面光')
    ink=paper('09    /    AIR TIME','05_AirTime',.693,.11,1.043,.227)
    paste('Air Time    /    街舞',(-15.292,3.045,4.312),2.36,3.151,ink)
    ink=paper('09    /    FESTIVAL','06_Rock',.746,.032,.289,.213)
    paste('Rock    /    音乐节',(-13.028,2.711,2.822),1.526,2.269,ink)
    ink=paper('09    /    RIPS','07_Torn',.724,.069,.453,.283)
    paste('Flake    /    撕纸',(-11.21,2.75,3.51),2.221,3.192,ink)
    lines=[('MOTION',.358,.462,True),('PLUS +',.338,.171,True),('DESIGN',.225,-.081,True),('FESTIVAL',.229,-.263,True),('NEW YORK',.105,-.629,False)]
    poster('09    /    M+ D',(-14.328,2.693,2.331),1.439,1.853,lines,wear=.83,seed=672)
    poster('09    /    ANIMATION',(-10.561,2.671,3.418),1.307,.996,[('ANIMATION',.266,.219,True),('FESTIVAL',.322,-.039,True)],wear=.773,seed=77).rotation_euler.y=rad(-4.5)
    # A small backlit poster in a projecting metal lightbox.
    a=group('Projection    /    竖灯箱',(-15.101,-.491,2.388),(0,0,18))
    box('Tin frame',(0,0,0),(.779,.211,1.79),IRON,.024,a)
    box('Ink',(0,-.11,0),(.721,.011,1.735),BLACK,.005,a)
    emit('Poster lamp',1.184,.73)
    for j,name in enumerate(['MOTION','PLUS','DESIGN']):
        type3('Word • '+name,name,(0,-.13,.375-j*.336),.292,'Poster lamp',p=a,stretch=.566)
    for j in [-1,1]:
        rod('Tie',(0,.03,j*.629),(.168,3.118,j*.629),.019,IRON,12,a)
        cyl('Lightbox lock',(0,.129,j*.889),.05,.079,ALLOY,18,a)
    for k in range(23):
        y=3.013;z=.693+.282*k
        box('Stone seam',(-14.174,y+.205,z),(11.146,.011,.015),BLACK,.001)
        for j in range(14):
            x=-19.383+j*.83-.412*(k%2)
            box('Perpend',(x,y+.205,z+.14),(.013,.01,.284),BLACK,.001)
    for m in ['Oil on tar','Patch','Faded stripe']:
        b=bsdf(m);tree=material(m).node_tree
        node=next(s for s in tree.nodes if s.type=='BUMP')
        node.inputs['Strength'].default_value=.692
        noise=next(s for s in tree.nodes if s.type=='TEX_NOISE')
        noise.inputs['Scale'].default_value=10.82 if m=='Oil on tar' else 26.7
        noise.inputs['Detail'].default_value=6.72
        noise.inputs['Roughness'].default_value=.677
        layers=tree.nodes.new('ShaderNodeBump');layers.location=(-120,-374)
        n=tree.nodes.new('ShaderNodeTexNoise');n.location=(-672,-548)
        n.inputs['Detail'].default_value=5.1;n.inputs['Scale'].default_value=2.214
        s=tree.nodes.new('ShaderNodeVectorMath');s.operation='MULTIPLY';s.location=(-957,-356)
        s.inputs[1].default_value=(2.688,5.374,.551)
        tree.links.new(noise.inputs[0].links[0].from_socket,s.inputs[0])
        tree.links.new(s.outputs[0],n.inputs[0]);tree.links.new(n.outputs['Fac'],layers.inputs['Height'])
        tree.links.new(node.outputs[0],layers.inputs['Normal']);tree.links.new(layers.outputs[0],b.inputs['Normal'])
        layers.inputs['Distance'].default_value=.047;layers.inputs['Strength'].default_value=.543
    lamp=area('Dancer wash',(-14.187,-.779,5.211),(-14.316,3.012,4.038),74.,2.59,1.381)
    lamp=area('Sliver over tarmac',(-.638,-1.861,1.13),(-2.272,-10.444,-.13),89.,1.186,.168)
    area('Reflected window',(-13.17,-3.145,1.213),(-12.632,-7.012,-.171),89.,.467,.096)
    fx('Western lamps','vapor',(-8.951,-.728,4.563),w=2.361,h=3.263,seed=47,spread=.443,speed=.357,amount=.139)
    fx('Rushing mist','vapor',(-7.989,-.619,1.873),w=3.741,h=2.446,seed=57,spread=.752,speed=.611,amount=[(348,.054),(360,.134),(368,.168),(380,.338),(392,.119)])
    spot('Inside portal',(-13.749,-.611,-.873),(-13.693,-2.082,.279),179.,109,.317,.91)
    spot('Portal wash',(-13.131,.715,.771),(-13.637,-2.552,.0),78.,84,.421,.77)

    # Low ripples break the artificial single reflection on the pavement.
    import numpy as np
    r=np.random.default_rng(46)
    nx,ny=626,257
    yy,xx=np.mgrid[0:ny,0:nx];xx=-16.63+xx*18.81/(nx-1);yy=-13.5+yy*8.51/(ny-1)
    xx+=r.uniform(-.009,.009,xx.shape);yy+=r.uniform(-.011,.011,yy.shape)
    d=(np.sin(xx*4.414+yy*5.29)+np.sin(yy*7.24-xx*1.235)+1.26*np.sin(xx*3.19-yy*4.63))*.00146
    d+=r.standard_normal(xx.shape)*.00283
    zz=d-.1677
    idx=np.arange(nx*ny).reshape((ny,nx))[:-1,:-1].reshape(-1)
    vs=np.stack([xx,yy,zz],axis=-1).reshape((-1,3))
    faces=np.vstack((np.stack((idx,idx+1,idx+nx),axis=-1),np.stack((idx+1,idx+nx+1,idx+nx),axis=-1)))
    mat('Pitted gutter',.023,.481,.179,.23,32,grain=.773)
    g=mesh('Rain on concrete    /    路面凹凸',vs.tolist(),faces.tolist(),'Pitted gutter',smooth=True)
    a=group('Pavement flotsam',(1.081,-10.159,-.156))
    r=random.Random(189)
    for j in range(72):
        w=r.uniform(.027,.24)
        box('Shard',(r.uniform(-1.318,1.416),r.uniform(-.671,.516),r.uniform(-.013,.026)),(w,w*r.uniform(.242,.596),w*.123),r.choice([IRON,STEEL,'Concrete',RUBBER]),.005,a,rot=(r.uniform(-14,13),r.uniform(-19,21),r.uniform(0,180)))
    for i in [0]:
        x=-.897
        pole('Remote cross', (x,4.044,.03),4.86,.029)
        pedestrian(None,(x-.197,4.034,4.174),.573,dots=False,static=True,upper='cross',icon='cross')
        fx('Lock • distant', 'monitor',(x-.211,3.982,4.213),width=.0091,ink=1,amount=.827,seed=i*61+789)
    cord('Sagging wire',(-9.694,3.16,7.285),(-.438,4.071,4.941),2.184,.017,BLACK)
    cord('Sagging wire',(-9.694,3.16,8.982),(-.438,4.071,4.941),1.821,.014,BLACK)
    fx('Vehicle feedback','breakup',(-10.284,-1.492,2.253),w=.949,h=1.267,seed=87,amount=[(348,.324),(357,.846),(363,1.087),(368,.613),(375,.0)])
    fx('Vehicle break','breakup',(-10.812,-1.08,1.732),w=2.319,h=.877,seed=911,amount=[(372,.0),(377,.672),(384,.471),(389,.76),(395,1.14)])
    fx('Rim lights','vapor',(-7.039,5.618,4.207),w=5.341,h=5.123,white=.458,seed=347,amount=.181,spread=.687,speed=.507)
