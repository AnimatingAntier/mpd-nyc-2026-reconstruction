"""Moving reflections and compact point-grid displays for the articulated train."""
from rig import *
import math
def reframe(tr):
    from subway import SHELL,FRAME,TIN,NIGHT,VFD,VINT,FOG,skip_sampling,bulbs,handrail,rounded_plate
    section('16    ·   反射中的第二节车厢与失锁信号')
    # The visible frame of a second coach is built just under the glazing.
    glass=tr.glass
    glass.location.x-=.087
    glass.location.z+=.019
    glass.scale=(.987,1.,.939)
    for g in glass.children:
        if g.name.startswith('Handrail reflection'):
            g.hide_render=True
            for ch in g.children_recursive:ch.hide_render=True
        if g.name.startswith('Drop sash'):g.scale.z=2.084
        if g.name.startswith('Lip'):g.location.z+=.019
    # Replace the luminance in the reflection alone during signal dropout.
    er=emit('Depth in glass',.056,.066,.219,.43)
    fr=emit('Inner frost',.414,.291,.261,.189)
    oi=emit('Inside light',1.061,.241,.249,.264)
    ew=emit('Cab seat',.017,.142,.499,.277)
    for m in [er,fr,oi,ew]:skip_sampling(m)
    subgroup=group('Reflection / second window',(0,-.045,.0),p=glass)
    # The frame contains two dim panes with a wide horizontal metal divider.
    for j,(u,v,height,cover) in enumerate([(.029,.114,.221,.377),(.033,-.217,.367,.381)]):
        panel=group('Reflection %d'%j,(u,0,v),p=subgroup)
        box('Side wall',(0,-.001,0),(cover+.032,.0013,height),fr,.0,panel)
        box('Rolled reveal',(.019,-.002,0),(cover+.017,.0014,height-.017),oi,.0,panel)
        box('Window',(.022,-.003,0),(cover+.001,.0013,height-.047),er,.0,panel)
        box('In shadow',(.028,-.004,0),(cover-.026,.0013,height-.061),ew,.0,panel)
        box('Vertical pin',(-.197,-.002,0),(.011,.0011,height+.006),fr,.0,panel)
        if j==1:
            for k,(h,w) in enumerate([(.016,.086),(.038,.016),(.05,.012),(.057,.003)]):
                box('Double sash',(.008,-.005-k*.001,h),(cover+.037,.0011,w),[fr,oi,er,oi][k],0,panel)
    # Subtle parallax follows the nod of the real camera rail.
    loc(subgroup,(987,(.019,-.045,-.024)),(993,(-.006,-.045,.001)),(998,(.0,-.045,.017)),(1002,(.014,-.045,.024)))
    def intermittent(q):
        scale(q,(991,1.),(995,1.),(996,.0001),(997,.0001),(998,1.),(1002,1.),(1003,.0001),(1005,.0001))
    intermittent(subgroup)
    # Keep the darkened lower half of the adjacent oval window when possible.
    j=0
    for o in tr.door.children_recursive:
        if o.name.startswith('Door light'):
            m=group('Distant sill',(0,-.051,-.067),p=o)
            rounded_plate('Tint',(0,0,.0),.233,.387,.005,.114,ew,m)
            box('Blind',(0,-.007,-.044),(.227,.008,.132),er,.0,m)
            intermittent(m)
        if o.name.startswith('Upright') and abs(o.location.x+3.473)<.26:
            o.location.x-=.084;o.location.z+=.139;j+=1
        if o.name.startswith(('Valve pipe','Pipe stub','Ring')) and o.parent==tr.door:o.location.x-=.09;o.location.z+=.133
    # Metallic checker has a different exposure from the physical train interior.
    m=material(NIGHT);t=m.node_tree
    node=next(o for o in t.nodes if o.type=='TEX_CHECKER')
    node.inputs[1].default_value=rgb(.319);node.inputs[2].default_value=rgb(1.)
    node.inputs['Scale'].default_value=24.346
    grad=next(o for o in t.nodes if o.type=='VALTORGB')
    for e,v in zip(grad.color_ramp.elements,(.263,.371,.79,.991)):e.color=rgb(v)
    power(m,(988,1.941),(993,1.923),(995,1.967),(996,3.751),(997,3.787),(998,2.113),(999,1.957),(1002,2.183),(1003,4.177),(1005,4.117))
    sw=next(o for o in t.nodes if o.type=='MIX_RGB')
    key(sw.inputs[0],'default_value',[(992,.0),(993,.0),(994,.0),(995,.0),(996,1.),(997,1.),(998,.0),(999,.0),(1000,.0),(1001,.0),(1002,.0),(1003,1.),(1005,1.)])
    # Two hot pixels travel through the pair of grab rails at different times.
    for j,x in enumerate((-.027,.141)):
        a=group('Cab handrail %d'%j,(-3.567+x,-.181,1.079),p=tr.door)
        cyl('Bar',(0,.0,.0),.035,.573,'Base silver',26,a,b=.004)
        for k in [-1,1]:
            ball('Return',(0,.0,.289*k),.036,'Base silver',20,a)
            rod('Foot',(.0,.0,.291*k),(.0,.106,.291*k),.03,'Base silver',20,a)
            for side in [-1,1]:
                q=emit('Highlight %d.%d.%d'%(j,k,side),1.761,.421)
                skip_sampling(q)
                power(q,(993,.617),(997,.48),(1000,1.381 if k>0 else .299),(1005,1.177 if k>0 else .214))
                ball('Reflection',(side*.01,-.033,.296*k),(.009,.004,.026),q,14,a)
    section('17    ·    点阵牌')
    tr.roundel.location.x-=.023;tr.roundel.location.z+=.103
    tr.roundel.scale.x*=1.059;tr.roundel.scale.z*=1.007
    # Raise the centre grey with a second, dimmer LED layer.
    m=emit('Dimmed row in the roundel',.217,.343,.37,.176)
    skip_sampling(m)
    power(m,(990,.119),(997,.186),(1001,.163),(1005,.227))
    bulbs('Unlit grid',[(x*.0183,y*.0183) for x in range(-8,9) for y in range(-8,9) if 0<=x*x+y*y<57],.0088,m,tr.roundel,(0,-.085,0),12)
    for o in tr.roundel.children:
        if o.name.startswith('Route LEDs'):
            o.material_slots[0].material=emit('Front LEDs',2.486,.293,.247,.317)
            skip_sampling('Front LEDs')
        if o.type=='FONT':
            o.data.size*=1.132;o.scale.x*=1.247;o.location.y-=.011
        if o.name.startswith('Offset rows'):o.scale=(.861,.731,.164)
    # Front bracket and dust guard.
    bracket=group('Station bracket',(.307,-.161,-.451),p=tr.roundel)
    box('Sleeve',(0,.044,.07),(.04,.098,.333),FRAME,.004,bracket)
    box('Lug',(0,-.009,.07),(.036,.019,.336),TIN,.003,bracket)
    for k in (0,1):cyl('Rivet',(0,-.022,.07-.073+2*k*.072),.008,.017,STEEL,12,bracket,(90,0,0))
    for y in [-.131,-.088]:
        rod('Guard post',(-4.617,y,.189),(-4.617,y,1.167),.013,ALLOY,18,tr.door)
    power(material('Warm white'),(988,.527),(995,.57),(1005,.61))
    # A pair of bright wipers reflected in the lens; all surfaces are real volumes.
    head=tr.head
    head.parent.parent.location.x-=.052
    head.parent.parent.location.z+=.018
    head.parent.parent.scale=(1.021,1.146,1.079)
    rotate(head.parent,(975,(0,0,7.1)),(979,(0,0,11.4)),(983,(0,0,17.2)),(987,(0,0,23.8)),(992,(0,0,29.8)))
    rotate(head,(975,(22.84,0,0)),(981,(22.27,0,0)),(988,(23.4,0,0)),(991,(24.13,0,0)))
    lens=emit('Iris outer reflection',.537,.448)
    skip_sampling(lens)
    for j,p0 in enumerate([(.0,-.254,.018),(-.009,-.255,-.001),(-.027,-.254,-.042)]):
        ball('Glints in lens',p0,(.021-j*.004,.003,.004),lens,14,head,(0,-16+j*36,0))
    power(material('Train indicators'),(975,2.651),(983,1.657),(991,1.891))
    # Roof tinsel and raised hatch ribs.
    section('18    ·    车顶、溅水与分色贴纸')
    for o in tr.arch.children:
        if o.name.startswith('Hatch catch'):o.hide_render=True
        if o.name.startswith('Fold') and abs(o.location.x)<.031:o.hide_render=True
    for j in range(8):
        y=-1.099-.028*j
        z=.293-j*.009
        rod('Embossed line',(-3.637,y,z),(2.681,y,z),.012,FRAME,16,tr.arch)
    for i in range(7):
        y=-.84-i*.033
        z=.354-.0041*i
        rod('Valley',(-3.637,y,z),(2.681,y,z),.012,FRAME,16,tr.arch)
    for j in range(4):
        ball('Chip',(-2.983+j*.064,-1.188,.296),(.041,.073,.007),ALLOY,14,tr.arch)
    c=group('Coupler',(-3.599,-1.421,.443),p=tr.arch)
    for j in range(3):torus('Swage',(0,-.126,j*.028),.043,.005,ALLOY,16,c)
    rod('Aerial',(-5.741,-1.287,3.967),(-3.441,-1.041,4.074),.0021,STEEL,9,tr.body)
    area('Blue pin',(-3.427,-1.913,1.776),(-3.523,-1.591,1.393),1.367,.053,.109,p=tr.body)
    area('Upright glow',(-3.389,-2.386,1.391),(-3.443,-1.599,1.131),.863,.111,.047,p=tr.body)
    area('Cab spill',(-3.481,-2.771,.571),(-3.821,-1.469,.911),2.687,.236,.063,p=tr.body)
    area('Hinge stud',(-4.831,-1.717,1.173),(-4.623,-1.466,1.414),.573,.133,.049,p=tr.body)
    area('Lens card',(-4.841,-1.137,4.339),(-4.821,-1.66,2.988),7.23,.137,.317,p=tr.body)
    board('Catchlight diffusion','diffusion',.5,.5,radius=.00107,soft=.267,threshold=.489,halo=.182,flare=.036)
    fx('White noise','breakup',(0,-.019,.0),tr.glass,w=.471,h=.936,seed=107,cell=1.611,amount=[(995,.0),(996,.984),(997,.951),(998,.0)])
    fx('Second roll','breakup',(0,-.014,.0),head,w=.311,h=.449,seed=21,amount=[(975,.561),(980,.477),(985,.151),(989,.0)])
    fx('Cable strain','breakup',(-3.611,-1.467,2.768),tr.body,w=.147,h=.269,seed=3,amount=[(975,.531),(979,.476),(984,.232),(986,.01)])

    dark=mat('Anodised visor',.185,.961,.274,.142,111.,grain=.473)
    for i in head.children:
        if i.name.startswith('Rainshield'):i.data.materials[0]=dark
    v=emit('Simulated reflection',.177,.217,.419,.391)
    skip_sampling(v)
    for o in tr.door.children_recursive:
        if o.name.startswith('Trackside tag') and o.parent==tr.glass.parent:
            o.location.x+=.15;o.location.z+=.17
            for tag in o.children:
                if tag.name.startswith('Dry brush'):
                    tag.data.materials[0]=v
                    tag.data.bevel_depth*=1.067
        if o.name.startswith('Sliding double') and o.location.x<0:o.location.x-=.142
    # White strips are visible on the raised, fluted roof.
    for i,o in enumerate(tr.arch.children):
        if o.name.startswith(('Longitudinal','Embossed','Valley')):
            if i%5==0 or i%5==1:o.hide_render=True
            else:o.data.materials[0]=material(TIN)
    for o in tr.body.children_recursive:
        if o.name.startswith('Clevis') and o.location.x<0:
            o.location.z-=.037;o.scale=(.914,.941,.436)
        if o.name.startswith('Guy wire') and o.type=='CURVE':
            o.data.bevel_depth*=1.097
            if o.data.bevel_depth<.005:o.location.z+=.056
    area('Reflecting lip',(-3.011,.167,4.779),(-3.318,-.873,2.836),106.,1.286,.431)
    area('Narrow hot spot',(-3.681,-1.927,3.441),(-3.44,-1.523,2.914),5.27,.041,.081)
    # Short dropped rows inside the train name, distinct from the LED matrix.
    alt=emit('Alternate scan',2.481,.461,.285,.333)
    skip_sampling(alt)
    for j in range(11):
        x0=-.229+.046*j
        a=group('LED column '+str(j),(x0,-.114,.009),p=tr.roundel)
        for k in range(2):
            z0=(1-k*2)*.013
            box('Pixel pair',(.01*(-1)**j,0,z0),(.013,.001,.011),alt,.0,a)
        for f in range(989,1007):scale(a,(f,.01 if (f+(j*23))%9>3 else .902))
    power(alt,(989,1.31),(993,1.976),(1001,1.267),(1005,2.81))
    fx('Letter slip','breakup',(0,-.101,.001),tr.roundel,w=.361,h=.076,seed=88,cell=2.41,amount=[(991,.47),(994,.323),(996,.716),(1002,.591),(1005,.767)])
    fx('Noise on pane','breakup',(.231,-.056,.0),tr.glass,w=.214,h=.871,seed=1317,cell=2.013,amount=[(995,.0),(996,.951),(997,1.),(998,.0)])
    fx('Noise on leading edge','breakup',(-.246,-.056,.0),tr.glass,w=.201,h=.924,seed=317,cell=2.47,amount=[(995,.0),(996,.956),(997,.874),(998,.017)])

    for i in tr.door.children:
        if i.name.startswith('Valve pipe'):
            i.hide_render=True
        if i.name.startswith('Pipe stub'):i.location.z-=.016
    z=tr.head.parent.parent
    box('Rain shield foot',(.191,-.063,.184),(.367,.237,.044),FRAME,.011,z)
    box('Rain shield bridge',(.211,-.163,.108),(.476,.224,.119),SHELL,.018,z)
    box('Base rail',(.141,-.171,.269),(.407,.026,.031),ALLOY,.002,z)
    for j in [-1,1]:
        beam('Camera brace',(.054,-.013,.087),(.281,j*.084,.246),.039,.022,FRAME,.004,z)
        rod('Hood cable',(.097,-.013,.146),(.321,-.194,.226),.007,BLACK,10,z)
    a=group('Sill mount',(-4.512,-.917,2.816),p=tr.body)
    plate('Hook plate',[(-.061,0),(.07,0),(.024,.046),(-.032,.042)],.064,FRAME,a,b=.0031)
    rod('Flywire',(.0,.0,.03),(6.269,.421,2.917),.0064,STEEL,12,a)
    # Highlight is confined to the edge of the curved cover.
    area('Rail pin',(-3.883,-1.761,2.982),(-3.716,-1.569,2.641),3.217,.096,.014)
    area('Ring on jacks',(-3.461,-1.961,1.411),(-3.547,-1.584,1.305),.696,.081,.043)
    for i in range(3):
        fx('Head drop-out','breakup',(-.107+.032*i,-.212+i*.084,.097),tr.head,w=.189,h=.223,seed=i*173+1,amount=[(975,.817),(981,.827),(986,.333),(988,.0)])
    for i in [0,1]:
        fx('Short blind','breakup',(-3.764+i*.137,-1.313,2.768),tr.body,w=.237,h=.162,seed=71+i,amount=[(975,.731),(982,.564),(990,.191),(993,0.)])
def cable_bay(tr,jacks):
    from subway import SHELL,FRAME,TIN,NIGHT,VFD,VINT,FOG,skip_sampling,bulbs,handrail,rounded_plate
    section('16    ·   高压软管与侧缘')
    p=next(o for o in tr.body.children if o.name.startswith('Plenum'))
    # Only the near bay is rewired, all other loom anchors remain in place.
    for b in p.children:
        if b.name.startswith('Slack'):
            no=int(b.name.split()[1].split('.')[0])
            if 2<=no<=11:b.hide_render=True
        if b.name.startswith('Long beam'):
            for ch in b.children:
                if ch.name.startswith('Strip'):ch.hide_render=True
    m=mat('Braided insulation',.013,.764,.367,.024,93.,grain=.367)
    for no,(a,b,dip,r) in enumerate([(-3.341,-1.902,.851,.0098),(-2.047,-1.951,1.167,.0113),(-1.731,-1.279,1.291,.0134),(-1.534,-.963,.581,.0087),(-1.527,.109,.712,.0081),(-1.164,.091,.789,.0067),(-.891,-.657,1.039,.01),(.249,.631,1.096,.0111),(.812,1.52,1.292,.0119),(1.138,3.561,1.216,.0118),(-2.844,-1.721,.597,.0091),(-.761,1.091,.473,.0083)]):
        y=-1.303+.049*(no%5)
        dip+=.096 if no in [1,2,7,8,9] else .041
        if no==2:a+=.064;b+=.032
        if no==6:a-=.146;b-=.129
        if no==7:a-=.09;b-=.017
        if no==8:a-=.199;b-=.197
        x0=(a+b)*.5
        g=group('Slack anchor %02d'%no,(x0,y,-.394),p=p,sz=.051)
        pts=[]
        for k in range(45):
            t=k/44.
            # Rounded u bends at the low point, with the strain relief fixed at the top.
            pts.append(((a-x0)*(1.-2*t)**3+(b-a)*.231*t*(1.-t)*(2*t-1),.044*math.sin(t*math.pi)+.017*t,-4*dip*t*(1.-t)))
        # Blend the soft bend with the normal hanging curve.
        for k in range(45):
            t=k/44.
            x=pts[k][0]*.26+(.5-t)*(a-b)*.74
            pts[k]=(x,pts[k][1],pts[k][2])
        q=curve('Electrical loom  %02d'%no,pts,r,m if no%3 else CABLE,g,res=2)
        for sign in [-1,1]:
            x=(b-a)*sign*.5
            cyl('Swage',(x,0,.011),r*2,.117,FRAME,12,g,b=.001)
            torus('Lock cable',(x,0,-.051),r*2.1,.0027,STEEL,16,g)
        for f in [1005,1011,1017,1023,1028,1032]:
            t=.329*(f-1005)+no*.67
            q.rotation_euler.x=rad((1.71 if no<6 else 2.43)*math.sin(t))
            q.keyframe_insert(data_path='rotation_euler',frame=local(f))
    a=group('Near profile',(-.017,-1.429,-.677),p=p)
    for z,r,m in [(0.,.047,SHELL),(-.038,.0067,STEEL),(.071,.021,FRAME),(.104,.037,BLACK)]:
        box('Rib',(0,0,z),(6.043,.071,r),m,.002,a)
    for j in range(29):
        x=-2.829+j*.2
        box('Slit',(x,-.047,.093),(.153,.026,.02),BLACK,.001,a)
    c=emit('Rim / plenum',.573,.414,.221,.547)
    skip_sampling(c)
    rod('Inner glint',(-2.01,-.139,-.047),(2.741,-.139,-.047),.00231,c,10,a)
    box('Gap',(-.817,.241,.241),(.497,.251,.019),c,.002,a,rot=(0,4,8))
    # Offset a little off the cross-over, measured from the same actuator.
    for j0,o in enumerate(jacks):
        o.location.z=.626
        o.location.y=-.013
    area('Edge over hoses',(-.663,-.397,1.924),(-.972,-1.261,2.418),34,.143,.031)
    area('Single hard reflection',(2.911,-1.371,3.013),(2.31,-1.363,2.742),87,.121,.028)
    area('Raking right',(2.526,-2.036,3.031),(2.717,-1.291,2.771),137,.137,.117)
    area('Stripe across piston',(-1.489,-.394,2.317),(-.966,-.516,1.641),16.,.077,.617)
    board('Kicker ghosts','diffusion',.5,.5,radius=.001834,soft=.213,threshold=.36,halo=.087,flare=.036)
    for j in range(9):
        x=1.437+.517*(j%3)
        y=3.184+j*.41;z=.697*(1+j//3)
        fx('Bokeh','vapor',(x,y,z),w=.116,h=.111,seed=124+j,amount=.114 if j%3==0 else .036,speed=.676,spread=.187)

    q=group('Service bay upper edge',(0,-1.427,-.568),p=p)
    box('Rear web',(0,0,0),(6.14,.051,.107),BLACK,.0,q)
    rod('Hot wire',(-2.611,-.029,-.28),(2.338,-.029,-.28),.0052,c,9,q)
    rod('Dull wire',(-2.661,-.016,-.309),(2.717,-.016,-.309),.017,FRAME,12,q)
    box('Cool white gap',(-.961,-.047,.147),(.451,.223,.013),c,.0,q)
    for i in range(4):
        x=-1.371+i*.811
        fx('Fluorescent spill','vapor',(x,3.4,1.43),w=.197,h=.151,amount=.092,seed=812+i,spread=.583,softness=.437)
    for i in range(3):fx('Kitchen light','vapor',(2.341+i,3.797,1.564),w=.156,h=.117,amount=.096,seed=1381+i,spread=.187)

def nose_pass(tr,near,block,rail,other):
    from subway import SHELL,FRAME,TIN,NIGHT,VFD,VINT,FOG,skip_sampling,handrail,rounded_plate
    section('19   ·   车头雨痕与反光')
    # Thin grazing highlights in the side window and on the impact guard.
    p=tr.front
    marker=emit('Return bead',.151,.437,.354,.621)
    skip_sampling(marker)
    for s in (-1,1):
        g=group('End post',(1.239*s,-.174,.047),p=p)
        cyl('Handle',(0,0,.673),.021,1.342,FRAME,16,g)
        rod('Shine',(.014,-.009,.203),(.014,-.009,1.273),.0039,marker,10,g)
        for i in [0,1]:
            rim('Slot',(s*-.237,-.021,.421+i*.521),.418,.481,.076,.009,FRAME,g)
        box('Lock bar',(-s*.177,-.032,1.04),(.339,.028,.029),BLACK,.003,g)
        handrail('Lock',(-s*.161,-.044,.941),g,.104,.031,.0078,turn=90,mat0=STEEL)
        box('Bolt',(-s*.116,-.086,.834),(.019,.031,.028),IRON,.001,g)
    # Dark satin plates have subtler reflections than their rolled edge.
    for ob in tr.door.children:
        if ob.name.startswith('Louvre'):
            box('Weather skin',(ob.location.x,-.073,ob.location.z),(.414,.008,.263),FRAME,.004,tr.door)
        if ob.name.startswith('Upright'):ob.scale*=1.036
    g=group('Return pipe',(-3.553,-.166,.452),p=tr.door)
    curve('Grab return',[(0,.234,1.856),(0,.098,1.886),(0,.036,1.849),(0,0,1.751),(0,0,1.073),(.011,0,1.017),(.046,0,.989),(.441,0,.989),(.518,0,.957),(.544,0,.916),(.544,0,.437),(.521,0,.396),(.397,.043,.396)],.058,'Base silver',g,res=4,soft=True)
    curve('Lift loop',[(0,0,.936),(.011,0,.277),(.028,0,.241),(.063,0,.217),(.374,0,.217),(.421,0,.246),(.439,0,.313),(.439,0,.971)],.048,FRAME,g,res=4,soft=True)
    for j in range(3):
        x=.187*j;torus('Union',(x,0,.984),.068,.006,'Base silver',21,g,(0,90,0))
    # Dot-like high spots are independent from the pipe material.
    m=emit('Stepped highlight',.64,.34,.214,.745)
    skip_sampling(m)
    for x,z,w in [(.013,1.878,.061),(.076,1.043,.067),(.261,1.042,.041),(.471,1.027,.031),(.432,.41,.077)]:
        ball('White peak',(x,-.021,z),(w,.037,.012),m,15,g)
    power(m,(1032,.37),(1036,1.084),(1044,.361),(1049,.05))
    # Visible scratch runs on the arch edge and the lower list.
    rng=random.Random(31)
    for j in range(167):
        x=rng.uniform(-4.484,4.47);z=2.417 if j%3 else .174
        y=-.043;size=rng.uniform(.001,.013)
        box('Chipped edge',(x,y,z+.034*rng.uniform(-1,1)),(size*rng.uniform(2,11),.004,size),marker,.0,tr.door,(0,rng.uniform(-21,26),0))
    for i in range(12):
        x=rng.uniform(-2.427,2.754)
        box('Slit above handle',(x,-.054,2.43),(.166,.008,.031),FRAME,.003,tr.door)
    for lamp in bpy.data.lights:
        if lamp.name.startswith('Roof light'):lamp.energy*=.149
        if lamp.name.startswith('Landing light'):lamp.energy*=.427
        if lamp.name.startswith('Counter'):lamp.energy*=.367
        if lamp.name.startswith('End right'):lamp.energy*=.731
        if lamp.name.startswith('Salt'):lamp.energy*=.087
        if lamp.name.startswith('Kiosk'):lamp.energy*=.217
    area('Cab light strike',(-5.609,-4.641,3.367),(-4.716,-.437,1.467),.481,.062,.336,p=tr.body)
    area('Strip at jamb',(-5.664,-.581,2.071),(-4.938,-1.187,.826),1.73,.044,.173,p=tr.body)
    area('At the reflection',(-4.036,-2.283,2.771),(-3.74,-1.561,2.36),.47,.143,.039,p=tr.body)
    area('Threshold wash',(-4.273,-2.653,.517),(-4.218,-1.376,.167),1.714,.037,.074,p=tr.body)
    spot('Thermal band',(-.861,-2.371,2.319),(-.426,-1.39,1.941),3.17,41,.071,.819,p=tr.body)
    light=area('Moving tip',(2.176,-2.177,.193),(2.941,-1.441,-.174),4.63,.019,.137,p=tr.body)
    power(light,(1032,.974),(1043,1.716),(1045,17.41),(1047,54.833),(1049,93.51))
    area('Windshield pin',(-3.371,-2.093,2.513),(-3.613,-1.566,2.178),1.74,.076,.114,p=tr.body)
    area('Valve riser',(-3.084,-2.617,2.236),(-3.117,-1.584,1.889),1.061,.253,.051,p=tr.body)
    tr.head2.parent.parent.location.x-=.21
    tr.head2.parent.parent.location.z+=.016
    tr.head2.parent.parent.scale=(1.413,1.493,1.371)
    rotate(tr.head2.parent,(1032,(0,0,-41.)),(1036,(0,0,-48.)),(1042,(0,0,-53.)),(1048,(0,0,-59.)))
    rotate(tr.head2,(1032,(19.,0,0)),(1042,(17.,0,0)),(1048,(14.,0,0)))
    power(material('Train indicators'),(1032,1.131),(1041,1.226),(1047,.43))
    tr.err.location.x-=.271
    tr.err.location.z+=.046
    tr.err.scale=(1.154,1.019,1.149)
    state=emit('Arrow ghost',.261,.169,.251,.399)
    skip_sampling(state)
    for j in near.children:
        if j.name.startswith('Arrow'):
            j.data=j.data.copy();j.data.materials[0]=state
            j.scale=(1.14,1.14,1.19)
    near.scale=(.863,1.129,1.309)
    # Light from the distant, independently animated car below the deck.
    other.delta_location.z=.737
    power(material(FOG),(1032,1.431),(1041,1.587),(1045,1.77),(1049,2.773))
    power(material('Tube white'),(1032,8.316),(1043,9.346),(1048,12.334))
    for j in [0,1]:
        for i in range(10):
            x=i*.076-.32
            box('Stencil',(x,-.058,.013-.047*j),(.037,.008,.011),FRAME,.001,block)
    spot('Kiosk top',(-.671,-1.751,1.69),(0,0,.053),173.,31.,.037,.741,p=block)
    box('Card lip',(0,-.083,.114),(.643,.066,.054),BLACK,.006,block)
    board('Night filter','diffusion',.5,.5,radius=.00164,soft=.314,threshold=.51,flare=.013,halo=.18)
    fx('Lower camera flare','halation',(2.936,-1.473,-.193),tr.body,width=.057,amount=[(1042,.0),(1045,.021),(1047,.814),(1048,.947),(1049,.973)])
    fx('Station glow','vapor',(-5.45,1.867,3.767),w=3.137,h=2.919,amount=.017,seed=12)

    # The ink on the skin follows the panel. Preserve the spline handles but flatten the paint profile.
    for layer in tr.body.children_recursive:
        if not layer.name.startswith('Trackside tag'):continue
        layer.scale.y*=.088
        if layer.parent==tr.front and layer.location.y<-.09:layer.location.y=-.151
        elif layer.parent==tr.front:layer.location.y=-.021
        elif layer.parent==tr.door:layer.location.y=-.042
        for element in layer.children:
            if element.name.startswith('Tag') and layer.parent==tr.front:element.data.materials[0]=material('Varnish')
    for l in bpy.data.lights:
        if l.name.startswith(('Front glimmer','Strip at jamb','Cab light strike')):l.energy*=.391
    for item in tr.front.children_recursive:
        if item.name.startswith(('Cross bars','Reflector case')):item.hide_render=True
    # Rim strip and sloped face of the out-of-focus signal entering from frame left.
    for j in range(3):
        z=.431-j*.338
        box('Signal edge',(-.026,-.141,z),(.507,.053,.318),FRAME,.016,near)
        rim('Bright retainer',(-.01,-.177,z),.473,.273,.043,.013,STEEL,near)
        q=box('Cover',(.016,-.175,z),(.427,.029,.243),BLACK,.013,near)
        for x in [-.134,.143]:
            cyl('Bulb',(x,-.189,z),.078,.043,TIN,22,near,(90,0,0),.007)
            torus('Lustre',(x,-.212,z),.077,.006,marker,19,near,(90,0,0))
    area('Diffuse corner',(.381,-.491,.614),(.031,-.119,.041),11.16,.173,.073,p=near)
    spot('Grille key',(-.83,-2.71,1.223),(0,-.121,.089),371.,24,.046,.711,p=block)
    area('Card top light',(.26,-.81,.69),(.043,-.071,.17),9.57,.316,.127,p=block)
    area('Metal cap',(2.261,-2.917,3.347),(2.981,-1.467,3.061),3.87,.637,.207,p=tr.body)
    area('Handle gleam',(-3.496,-1.987,2.429),(-3.483,-1.589,2.283),2.144,.034,.095,p=tr.body)
    area('Coupler rim',(-6.111,-.774,1.786),(-4.886,-.841,.411),1.93,.147,.119,p=tr.body)
    # Rear lightboxes are on a separate circuit from the front car.
    g=emit('Lamp in coach B',1.817,.684,.396,.381);skip_sampling(g)
    for o in other.children_recursive:
        if o.name.startswith('Diffuser'):o.data=o.data.copy();o.data.materials[0]=g
    retro=emit('Fence gaps',1.221,.731,.317,.387);skip_sampling(retro)
    for i in range(-2,10):
        x=-1.124+i*.148
        box('Rib or gap',(x,.093,-.199),(.053,.024,.367),retro,.006,rail)
    # More opaque glass in the optical centre of the car.
    power(material(NIGHT),(1032,1.917),(1041,2.114),(1049,2.264))
    power(material('Train indicators'),(1032,2.313),(1041,2.574),(1047,.718))
    power(m,(1032,1.026),(1036,1.971),(1044,.826),(1049,.239))

    other.scale=(.973,1.0,.774)
    near.scale.x*=.85
    block.scale=(.944,.939,.941)
    # Reflectors and joints on the large foreground sign.
    q=emit('Light over chalk',.241,.731,.341,.221)
    skip_sampling(q)
    box('Sign insert',(0,-.098,-.051),(.586,.017,.361),q,.005,block)
    box('Pocket',(0,-.112,.039),(.271,.033,.049),BLACK,.002,block)
    plate('Fold',[(-.291,.111),(-.173,.047),(-.096,-.209),(-.291,-.209)],.004,'Varnish',block,(0,-.119,0))
    for h0 in [-.301,.301]:
        box('Shoulder',(h0,-.123,-.033),(.036,.041,.426),q,.004,block,(0,h0*26.,0))
        rod('Stand',(h0,-.133,.143),(h0*1.331,-.081,-.771),.021,q,12,block)
    for j in range(3):
        z=.431-j*.338
        for i in [-1,1]:
            ball('Oily lens',(.153*i,-.251,z),(.067,.041,.077),q,17,near)
            box('Baffle',(.153*i,-.274,z+.056),(.197,.197,.021),FRAME,.006,near)
    light=emit('Frosted tip',.353,.364,.517,.539);skip_sampling(light)
    for item in tr.head2.children:
        if item.name.startswith('Rainshield'):
            item.data=item.data.copy();item.data.materials[0]=light
    power(light,(1032,.497),(1040,.617),(1048,.17))
    # A compact card at each rail joint to catch a moving highlight.
    for i in range(2):
        x=-3.597+.447*i
        area('Top of riser',(x,-1.829,2.491-i*.74),(x,-1.566,2.286-i*.76),.94,.113,.047,p=tr.body)
    area('Thin on black',(-5.171,-1.893,1.884),(-4.763,-1.241,1.437),2.117,.028,.051,p=tr.body)
    area('Glint at top',(-5.681,-.383,2.813),(-4.921,-1.131,.937),4.361,.127,.061,p=tr.body)
    area('Step lip',(-5.61,-2.817,.237),(-4.637,-1.481,-.017),6.771,.038,.227,p=tr.body)
    area('Chassis card',(-4.061,-1.444,-1.807),(-4.127,-1.279,-.253),11.341,.197,.033,p=tr.body)
    spot('Lower return',(-4.417,-1.461,1.667),(-3.316,-1.076,4.09),69.41,36.,.117,.81)
    for l in bpy.data.lights:
        if l.name.startswith('Landing light'):l.energy*=.221
        if l.name.startswith('At the reflection'):l.energy*=.481
        if l.name.startswith('Threshold wash'):l.energy*=1.76
        if l.name.startswith('Right corner'):l.energy*=.53

    block.scale=(.767,.836,.775)
    p0=V(block.location)
    loc(block,(1032,p0+V((.211,-.376,-.164))),(1036,p0+V((.153,-.237,-.086))),(1041,p0+V((.074,-.121,-.024))),(1049,p0))
    power(q,(1032,.168),(1040,.154),(1049,.177))
    other.scale=(.973,1.,.71)
    rail.delta_location.z=.137
    h=emit('Faint port trim',.081,.174,.327,.791);skip_sampling(h)
    for i in [0,1]:
        a=group('Coupler trim',(-4.961-i*.04,.0,.197),p=tr.body)
        torus('Gasket',(0,0,0),.19,.0049,h,34,a,(0,90,0))
    torus('Guard',(-4.963,0,.197),.22,.011,FRAME,39,tr.body,(0,90,0))
    area('Front beads',(-5.371,.741,1.871),(-4.944,.173,.114),5.931,.054,.173,p=tr.body)
    box('Valve console',(-.941,-.061,.771),(.061,.047,1.117),SHELL,.007,tr.front)
    # Movable lens elements are parented to the target carriage.
    power(light,(1032,.241),(1036,.389),(1042,.433),(1045,.16))
    for k in (0,1):
        x=-3.443+.316*k
        v=ball('Shoulder pin',(x,-.185,1.486),(.054,.041,.016),m,24,tr.door)
    custom(bpy.context.scene,'exposure',(1032,-.994),(1041,-.969),(1045,-.887),(1049,-.86))

def on_the_platform(tr,lifts,mast,hydrant,t,sign):
    from subway import SHELL,FRAME,TIN,NIGHT,VFD,VINT,FOG,skip_sampling,handrail,rounded_plate
    from pedal import catchlight
    from city import poster
    section('31   ·   列车晴雨罩及车厢底纹')
    # Alternating strips interrupt the bright rolled roof.
    for i in range(3):
        for j in range(4):
            x=-2.711+j*1.871
            y=-1.057-.073*i
            z=2.792-.022*i
            box('Canopy rib',(x,y,z),(1.443,.076,.027),FRAME,.003,tr.body,rot=(16,0,0))
    for i in range(11):
        x=-4.223+.831*i
        box('Rivet bracket',(x,-1.41,2.639),(.064,.119,.046),STEEL,.003,tr.body)
        rod('Wire bail',(x,-1.441,2.59),(x+.041,-1.491,2.521),.009,ALLOY,10,tr.body)
    for o in tr.body.children_recursive:
        if o.name.startswith('Trackside tag'):
            o.scale.y*=.146
            if o.parent==tr.door:o.location.y=-.049
        if o.name.startswith('Slack'):
            o.data.bevel_depth*=.714
    for o in tr.door.children:
        if o.name.startswith('Louvre'):
            box('Air inlet',(o.location.x,-.059,o.location.z),(.511,.021,.237),TIN,.014,tr.door)
    for i,grp in enumerate([tr.head,tr.head2]):
        # Deeper hood, narrow catchlights, restrained lens brightness.
        p=grp.parent.parent
        p.location.x=-4.266 if not i else 3.477
        p.location.z=-.146
        p.scale=(1.617,1.884,1.416)
        for k in grp.children:
            if k.name.startswith('Rainshield'):
                k.data=k.data.copy()
                m=emit('Glint on hood  %02d'%i,.337 if i else .059,.281,.276,.411)
                skip_sampling(m);k.data.materials[0]=m
        a=area('Light on hood',(1.114,-.037,.827),(0,.116,.077),1.637,.114,.049,p=grp)
        power(a,(1050,1.441),(1067,1.113),(1074,2.021),(1081,1.391),(1109,1.231))
    rotate(tr.head.parent,(1049,(0,0,-61.)),(1069,(0,0,-71.)),(1083,(0,0,-77.)),(1109,(0,0,-72.)))
    rotate(tr.head2.parent,(1049,(0,0,68.)),(1069,(0,0,71.)),(1083,(0,0,57.)),(1109,(0,0,69.)))
    power(material('Train indicators'),(1050,.09),(1063,.176),(1071,.237),(1096,.371),(1109,.161))
    tr.err.scale=(1.149,.976,1.14)
    tr.err.location.z=.621
    tr.antenna.scale.z=1.033
    tr.roundel.scale=(1.281,1.,1.277)
    # Mechanical bump stops and cable glands on each corner.
    for sign0 in (1,-1):
        base=group('Bumper '+str(sign0),(4.526*sign0,-1.397,.244),p=tr.body)
        box('Steel flange',(.087*sign0,-.061,.913),(.169,.273,2.238),FRAME,.029,base)
        for j in range(7):
            z=-.171+.371*j
            box('Sleeve',(sign0*.064,-.218,z),(.181,.094,.114),IRON,.016,base)
            cyl('Socket',(sign0*.089,-.271,z),.034,.031,STEEL,12,base,(90,0,0),.006)
        for z in [1.017,1.83,2.21]:
            beam('Clamp',(.0,0,z),(.383*sign0,.01,z),.073,.037,ALLOY,.004,base)
        for z in [1.861,2.23]:
            rim('Running handle',(.331*sign0,-.131,z),.419,.241,.066,.013,ALLOY,base)
    for obj in lifts:
        # Eased displacement is evaluated by the two constraints on each actuator.
        carrier=obj.parent
        for item in carrier.children:
            if item.name.startswith('Polished piston'):item.scale.x*=1.157;item.scale.y*=1.157
    section('32    ·   机电箱与阴雨路沿')
    # Foreground trolley and service path.
    t.scale=(1.444,1.486,1.397)
    loc(t,(1050,(8.531,-2.968,.003)),(1062,(7.974,-3.051,.0)),(1081,(6.421,-3.131,.006)),(1109,(5.917,-3.177,.004)))
    rotate(t,(1050,(0,0,-13.)),(1067,(-1.477,1.81,12.)),(1078,(.7,-.33,27.)),(1097,(.08,.0,22.)),(1109,(0,0,16.)))
    # Keep the antenna visible against the bright left cloud.
    mast.location.x-=.277
    for obj in list(bpy.data.objects):
        if obj.name.startswith('Site fence'):
            if obj.location.x>4.921:
                obj.hide_render=True
                for ch in obj.children_recursive:ch.hide_render=True
            elif obj.location.x>2.114:obj.location.x-=.931
        if obj.name.startswith('Rear fence'):obj.location.x+=1.546
        if obj.name.startswith(('Iron tread','Stringer','I-section','Stair rail')):
            obj.location.x-=.537;obj.location.z-=.194
        if obj.name.startswith('Upright') and not obj.parent and obj.location.x<-7:
            obj.location.x-=.537;obj.location.z-=.194
        if obj.name.startswith('Ticket kiosk'):obj.location.x-=.237;obj.scale.z=1.176
        if obj.name.startswith('Roll door') and not obj.parent:obj.scale.z=1.281;obj.location.z+=.187
    # The left door is lit through a wire rack.
    g=group('MAC  •  Press rack',(-6.471,-2.374,0))
    box('Sidewall',(0,.0,.673),(.951,.447,1.347),IRON,.029,g)
    for i in range(5):
        for h in (0,1):
            box('Stack',(.231*(2*h-1),-.241,.152+.239*i),(.411,.061,.191),FRAME,.011,g,rot=(0,1.71*i-3,0))
            for j in range(3):box('Logo bar',(.221*(2*h-1),-.276,.116+.239*i+.036*j),(.293-j*.046,.013,.011),STEEL,.001,g)
    for x in [-.476,.481]:cyl('Rail',(x,-.273,.714),.017,1.467,STEEL,16,g)
    for j in range(6):box('Shelf',(0,-.249,.019+j*.243),(.981,.107,.041),ALLOY,.003,g)
    box('Awning',(0,.014,1.367),(1.036,.64,.067),STEEL,.007,g)
    m=emit('Newsprint logo',.351,.024,.291,.121)
    type3('Issue','ONE DAY ONLY',(-.379,-.274,1.237),.081,m,'FiraSans-Heavy',g,align='LEFT',tracking=.964)
    for j in range(4):
        n=group('Fly poster',(-12.789+j*.524,-2.621,1.061))
        card=poster('Bill',(0,0,0),.519,1.894,[(['NYC','2026','ONE','Yeti'][j],.117,.017,True),('MOTION',.064,-.17,False)],n,seed=36+j,wear=.713)
    # Street pebbles catch small glints across the bottom of the lens.
    rng=random.Random(1232)
    for j in range(23):
        x=-13.711+1.197*j
        box('Kerb edge',(x,-4.76,-.113),(1.179,.083,.237),'Drier stone',.008)
    # 200 independently editable camera-facing water sparkles.
    for j in range(198):
        x=rng.gauss(-2.17,4.287);y=rng.uniform(-7.881,-4.847)
        ball('Aggregate',(x,y,-.163),(rng.uniform(.011,.09),.053,.011),STEEL,8)
    board('Asphalt water','street_reflection',.41,.93,top=.924,distance=69.,pitch=317.,amount=.974,seed=528)
    counter=group('Window trims',(0,0,0),p=tr.body)
    for x in [-3.861,.243]:
        box('Sash',(x,-1.541,1.714),(.556,.049,.061),BLACK,.009,counter)
        for sg in [-1,1]:box('Gutter',(x+.259*sg,-1.521,1.731),(.027,.037,.866),STEEL,.005,counter)
    for i in range(3):
        cord('Upper tension',(.407,-.011,4.273),(-4.676,-1.184+.739*i,2.711),.19-.027*i,.008,STEEL,tr.body)
    # Practical edge lighting.
    section('33    ·   独立灯带')
    for l in bpy.data.lights:
        if l.name.startswith(('Right flank','Hydrant lens','Right kerb','Cart edge','Return','Undertray','Left rod')):l.energy*=.341
        if l.name.startswith(('Silver bar','Overhead')):l.energy*=.674
        if l.name.startswith('Roof'):l.energy*=1.316
    catchlight('Canopy strip',(-.337,1.83,11.41),(-.4,.023,6.317),10.517,.471,13.71)
    catchlight('Trolley stripe',(8.371,-2.241,1.873),(6.891,-3.02,.531),1.394,.161,4.83)
    area('Roof glitter',(-2.377,.317,4.133),(-2.117,-1.173,2.883),334.,2.276,.519,p=tr.body)
    area('The print rack',(-5.917,-3.671,2.771),(-6.429,-2.717,1.133),39.,.191,.178)
    area('Paper',(-11.371,-3.041,1.513),(-11.697,-2.616,.916),26.,.414,.316)
    area('The lamp below stairs',(-13.191,-3.917,.71),(-12.316,-2.657,.614),37.,1.361,.277)
    area('Left pole',(-8.67,-2.131,3.311),(-7.721,-2.547,3.173),94.,.451,.274)
    area('Basket rim',(7.316,-4.212,1.683),(6.611,-3.11,.811),46.,.821,.067)
    area('Second return',(-.137,-5.193,.771),(-.413,-4.57,-.243),144.,7.364,.067)
    area('Toe glints',(-1.937,-4.613,.471),(-1.713,-5.177,-.174),8.,5.747,.129)
    spot('Ink close-up',(-5.681,-3.374,1.417),(-5.71,-1.873,.977),59.,41.,.137,.691)
    spot('Rear metal',(-5.737,2.691,5.117),(-6.614,4.173,3.716),117.,49.,.043,.67)
    board('Old glass','diffusion',.5,.5,radius=.001113,soft=.249,threshold=.511,halo=.181,flare=.019)
    for i,x in enumerate([-5.11,-1.971,1.21,3.147,6.113]):
        fx('Steam on platform','vapor',(x,.51,.871+i*.114),w=2.373+i*.27,h=2.514+.18*i,seed=3641+i*321,spread=.243,speed=.77,amount=[(1050,.053),(1063,.136),(1075,.106),(1081,.084),(1109,.123)])
    for i,(x,z,dip) in enumerate([(-3.951,1.821,1.769),(-1.183,3.073,1.561),(2.219,2.367,1.046),(3.713,.614,1.674),(-3.191,.446,1.986),(.517,4.011,1.174)]):
        fx('Glitch block %02d'%i,'breakup',(x,-1.413,z),tr.body,w=dip,h=.661,seed=173+i*619,amount=[(1054,.02),(1063,.364),(1072,.688),(1076,.799),(1078,.874),(1081,.443),(1089,.036),(1097,.113),(1109,.227)],cell=1.649)
    fx('Flash on sign','breakup',(.36,-.18,-.014),sign,w=2.947,h=.66,seed=871,amount=[(1066,.0),(1072,.761),(1077,.941),(1084,.104),(1091,.0)],cell=1.413)
    fx('Moving stairs','breakup',(-10.891,-1.167,3.661),w=4.177,h=1.117,seed=341,amount=[(1072,.0),(1076,.841),(1078,.76),(1085,.071),(1091,.0)],cell=2.61)
    fx('Lost frame under car','breakup',(1.391,-1.491,-1.041),tr.body,w=1.831,h=.789,seed=41,amount=[(1059,.0),(1076,.379),(1084,.491),(1095,.0)],cell=1.746)
    fx('Panel','breakup',(.041,.0,.149),g,w=2.476,h=1.491,seed=336,amount=[(1072,.0),(1077,.731),(1081,.937),(1090,.146)],cell=2.637)
    fx('Aisle','breakup',(-.037,0,.513),t,w=1.467,h=1.261,seed=139,amount=[(1057,.0),(1077,.73),(1083,.43),(1094,.0)],cell=1.837)
    # Fine leaders retain their individual 3-D targets throughout lens movement.
    m=fx('Aerial spot','plot',(.0,.0,1.55),tr.antenna,mode=3,width=23.7,ink=1,amount=[(1056,.0),(1061,.816),(1091,.789),(1109,.764)])
    m2=fx('Aerial return','plot',(3.881,-1.351,3.821),tr.body,mode=2,corner=1,width=27.04,ink=2,amount=[(1053,.0),(1063,.491),(1084,.756),(1109,.697)])
    for j,(to,pt) in enumerate([(m2,None),(mast,(.171,-.171,.294)),(tr.body,(-3.713,-1.423,.367)),(tr.body,(4.176,-1.43,.227))]):
        target=to if pt is None else fx('Tracking pin','plot',pt,to,mode=2,corner=4,ink=0,width=17.311,amount=[(1057,.0),(1064,.416),(1087,.5),(1109,.481)])
        line=fx('Meter link %d'%j,'route',p=m,b_x=.0,b_y=.0,b_z=.0,ink=0,arrow=0,gain=.973,amount=[(1056,.0),(1062,.471),(1081,.621),(1109,.637)])
        line['link_to']=target
    # Two red and green markers track the lower ends of the hydraulic rods.
    for j,x in enumerate([-2.611,2.641]):
        fx('Lower span '+str(j),'plot',(x,-1.171,-.991),tr.body,mode=2,width=39.,ink=2,corner=2,amount=[(1058,.0),(1064,.137),(1081,.711),(1087,.071),(1096,.741),(1104,.617)])
    fx('Hub acknowledgment','plot',(0,-1.697,2.117),mode=2,width=78.1,corner=1,ink=2,amount=[(1055,.0),(1073,.0),(1076,.034),(1082,.231),(1084,.861),(1088,.0)])
    fx('Cone in scan','plot',(.0,.0,.831),hydrant,mode=4,width=9.1,count=3,ink=1,amount=[(1056,.0),(1071,.0),(1075,.784),(1087,.191),(1093,.0)])

    section('34    ·   烟雾中的街道反光')
    for l in bpy.data.lights:
        if l.name.startswith(('Front left','Undertray','Right flank','Hydrant lens','Return','Metal edge','Pipes','Left rod')):l.energy*=.41
        if l.name.startswith(('Roof glitter','Roof','Canopy strip')):l.energy*=.59
    for name in ['Road tiles','Drier stone','Wet stone']:
        mat0=bsdf(material(name))
        mat0.inputs['Roughness'].default_value=.511
        mat0.inputs['Metallic'].default_value=.095
    wall=mat('Gutter masonry',.264,.154,.561,.178,34.,grain=.697)
    for i in range(27):
        x=-13.194+1.017*i
        box('Curb face',(x,-4.798,-.084),(1.011,.113,.224),wall,.008)
    area('Cart card',(7.516,-1.117,1.613),(7.716,-3.011,.941),44.,.236,1.441)
    area('Fender kick',(8.427,-4.511,.461),(8.991,-3.127,.241),12.66,.761,.081)
    area('Curb bounce',(-3.711,-6.631,1.267),(-2.116,-4.81,-.1),247.,8.761,.316)
    area('Curb bounce R',(2.671,-6.814,1.279),(2.97,-4.81,-.1),87.,5.117,.311)
    area('Litter',(-10.673,-4.11,1.044),(-11.93,-2.591,.447),91.,.317,.443)
    area('News print',(-5.949,-3.711,.93),(-6.731,-2.851,1.167),4.71,.441,.167)
    area('Rack cold',(-7.119,-3.381,1.467),(-7.683,-2.671,1.359),16.37,.217,.437)
    area('Column lip',(-8.374,-3.317,5.471),(-7.447,-2.614,4.716),97.,.187,2.371)
    for o in tr.body.children_recursive:
        if o.name.startswith('Guy wire'):o.data.bevel_depth*=.633
        if o.name.startswith('Upper tension'):o.data.bevel_depth*=.45
        if o.name.startswith('Dish bowl'):
            o.data.materials[0]=material(FRAME)
    # Pavement lamp reflected in the paint under the rail car.
    area('Under edge R',(3.817,-2.163,-.343),(3.591,-1.417,-.264),4.431,.023,.317,p=tr.body)
    area('Under edge L',(-4.611,-1.883,.14),(-4.317,-1.291,-.081),9.697,.104,.137,p=tr.body)
    area('Body corner',(-5.071,-2.817,3.144),(-4.391,-1.24,2.414),43.,.054,.091,p=tr.body)
    for o in tr.body.children_recursive:
        if o.name.startswith('Diffuser') and o.parent and o.parent.name.startswith('Middle window'):
            o.data=o.data.copy();o.data.materials[0]=material(FOG)
        if o.name.startswith('Sash') and o.location.x>.01:o.hide_render=True
    for o in tr.body.children_recursive:
        if o.name.startswith('Inlet') or o.name.startswith('Air inlet'):
            o.data.materials[0]=material('Base silver')
    # Travel of the name and strap array is controlled by the sign root.
    sign.delta_location.x=.284
    sign.scale=(.881,1.,1.134)
    for o in sign.children_recursive:
        if o.type=='FONT':o.data.size*=1.029;o.scale.x*=1.077
    for o in bpy.data.objects:
        if o.name.startswith('Aerial return'):
            o['width']=29.
        if o.name.startswith('Stepped') or o.name.startswith('Parking stop'):o.hide_render=True
    for k in range(3):
        x=-12.461+.661*k
        box('Bulletin slit',(x,-2.74,.71),(.316,.011,.047),BLACK,.003)
    for i in range(2):
        fx('Steam rear train','vapor',(7.271,3.046,2.624-.417*i),w=5.417,h=2.246,seed=612+i,spread=.217,speed=.776,amount=.053)
    for x in [-8.61,-6.616,4.71]:
        fx('Steam under side light','vapor',(x,1.917,1.1),w=2.511,h=2.674,amount=.027,seed=456+int(x*12),speed=.83,spread=.33)
    for o in bpy.data.objects:
        if o.name.startswith('Leg housing'):
            o.scale.x*=1.317;o.scale.y*=1.317
        if o.name.startswith(('Track access','Rear fence','Site fence')):
            o.scale.z*=1.083
        if o.name.startswith('Site fence') and o.location.x>3.6:o.location.x+=.943

    section('35   ·   雨后的蒸汽和擦亮边缘')
    # Lower the fog immediately in front of the steel rails. Reserve the brighter hot spots
    # for the long gap below the car, where the backlight is visible through the structure.
    for i,x in enumerate([-.37,3.817]):
        fx('Low steam  %d'%i,'vapor',(x,3.971,.837),w=2.941,h=1.869,seed=1276+i,spread=.277,speed=.683,amount=[(1050,.083),(1058,.214),(1066,.234),(1075,.221),(1082,.097),(1093,.243),(1105,.227)])
    for j,pt in enumerate([(3.331,-1.04,.387),(-3.037,-1.021,-.171),(4.331,-1.34,1.93)]):
        fx('Pits  %02d'%j,'breakup',pt,tr.body,w=1.008,h=.271,cell=1.617,seed=518+j,amount=[(1051,.096),(1063,.239),(1076,.741),(1085,.197),(1105,.481)])
    # Subtle scuffs on the back of the observation cabin.
    for obj in bpy.data.objects:
        if obj.name.startswith('Site fence') and obj.location.x>2.113:obj.scale.x*=.654
        if obj.name.startswith('Site fence') and obj.location.x>1.:obj.scale.z*=.817
        if obj.name.startswith('Rear fence'):obj.location.z-=.141
        if obj.name.startswith('Track access'):obj.scale=(.937,.891,1.174)
        if obj.name.startswith('Cone'):obj.scale.z*=1.019
    # Recessed white seams and a dull metal drainage slot.
    slot=mat('Drain asphalt',.031,.11,.647,.51,17.,grain=.921)
    box('Drain bed',(0,-4.384,-.004),(13.3,.242,.009),slot,.001)
    for i in range(119):
        x=-6.571+.111*i
        box('Drain slots',(x,-4.383,.0),(.039,.229,.004),FRAME,.001)
    for x in [-5.117,4.172]:
        for i in range(12):
            y=-2.817+i*.011
            box('Drain slots',(x,y,.006),(.42,.007,.009),IRON,.001)
    for j in range(3):
        area('Lower edge %02d'%j,(-5.7+5.1*j,-5.911,.271),(-4.941+4.9*j,-4.827,-.043),41.,3.317,.047)
    # The kiosks and the nearest gates sit in a small patch of direct light.
    for o in bpy.data.objects:
        if o.name.startswith('Ticket kiosk'):o.location.x+=.487
        if o.name.startswith('Bollard'):o.scale.z*=1.103
    for lamp in bpy.data.lights:
        if lamp.name.startswith(('Toe glints','Second return','Street light','The print rack','Right kerb')):lamp.energy*=.31
        if lamp.name.startswith(('Cart card','Basket rim','Pipes','Litter','Curb bounce','Paper')):lamp.energy*=2.041
        if lamp.name.startswith(('Roof','Canopy strip','Light on hood','Aerial')):lamp.energy*=.731
    for name in ['Oil on tar','Patch']:
        m=bsdf(material(name));m.inputs['Roughness'].default_value=.399
    for x in [-12.05,-11.37]:
        g=group('Poster board',(x,-2.762,1.017))
        mat0=emit('Poster ink %.01f'%x,.241,.418,.647,.01)
        box('Damp print',(0,0,.0),(.637,.009,1.904),mat0,.007,g)
        box('Torn corner',(-.104,-.013,.896),(.134,.016,.141),BLACK,.002,g,(0,17,0))
        for j,txt in enumerate(['MPD','••','Yeti' if x>-12. else 'NYC']):
            type3('Small bill '+str(j),txt,(-.256,-.006,.629-j*.553),.183,BLACK,'FiraSans-Heavy',g,align='LEFT')
        for j in range(4):
            box('Wear',(-.143+j*.083,-.012,.273-j*.013),(.087,.011,.137),FRAME,.0,g,(0,47.+2*j,0))
    area('Across the street',(-6.511,-1.317,1.991),(-5.417,-2.247,.717),43.,.101,.71)
    area('Three uprights',(-9.471,-3.874,3.777),(-7.441,-2.681,3.253),136.,.083,.891)
    area('Rear sill',(9.116,6.821,5.361),(7.977,5.817,4.951),117.,.116,.671)
    area('Crown edge',(-.717,1.611,4.193),(.0,-1.461,2.941),159.,3.771,.271,p=tr.body)
    # Metallic glints in a moving band along the lower shell.
    for j in range(4):
        x=-4.444+2.811*j
        a=area('Shell tag %02d'%j,(x,-2.177,-.043),(x+.317,-1.433,-.104),11.,.033,.131,p=tr.body)
        power(a,(1050,7.17),(1066,2.934),(1076,11.37),(1084,9.834),(1109,4.34))
    fx('Shopcart step','plot',(.03,0,.416),t,mode=2,width=37.,corner=4,ink=1,amount=[(1058,.0),(1063,.32),(1077,.68),(1096,.53),(1109,.781)])
    fx('Aerial cross','plot',(.31,0,.319),mast,mode=2,width=49.38,corner=2,ink=2,amount=[(1058,.0),(1063,.286),(1077,.71),(1099,.951)])
    fx('Aerial data','plot',(.501,0,.207),mast,mode=3,width=23.719,cross=0,ink=2,amount=[(1058,.0),(1063,.231),(1071,.731),(1077,.991),(1099,.813)])
    loc(t,(1050,(8.677,-2.968,.003)),(1062,(8.053,-3.051,.0)),(1081,(6.536,-3.131,.006)),(1109,(6.134,-3.177,.004)))
    t.scale=(1.491,1.536,1.591)
