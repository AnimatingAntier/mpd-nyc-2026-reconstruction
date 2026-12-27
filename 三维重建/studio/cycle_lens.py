"""Shots 22–23 / the double punch-in.

The sensor size is keyed with holds, which crops a single full-aperture fisheye
without an intermediate enlargement of a rendered bitmap. It also avoids a blur
across the cuts. The lens is equidistant (theta is linear in sensor radius).
The three outer axles and three inner axles have constant offsets. Their motion
comes from the two cranks and from the bearing rotations below them.
"""
from rig import *
import pedal as pd
import cycle_iron as metal
import cycle_motion as M

def turns(ax,order,values):
    z=Matrix.Identity(3)
    for axis,deg in zip(order,values):z=z@Matrix.Rotation(rad(deg),3,axis)
    ax.rotation_euler=z.to_euler('XYZ',ax.rotation_euler)
    return ax
def angle_key(ax,seq,values,fr):
    turns(ax,seq,values)
    ax.keyframe_insert(data_path='rotation_euler',frame=local(fr))
def interpolation(block,style):
    animation=getattr(block,'animation_data',None)
    if not animation or not animation.action:return
    for layer in animation.action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                # Blender can put a camera and its data into separate slots of one Action.
                if bag.slot!=animation.action_slot:continue
                for fc in bag.fcurves:
                    for kp in fc.keyframe_points:kp.interpolation=style
def calibrate():
    cam=G.cam
    c=cam.data;c.type='PANO';c.panorama_type='FISHEYE_LENS_POLYNOMIAL'
    c.clip_start=.0015;c.clip_end=181.;c.fisheye_fov=rad(315)
    c.sensor_fit='HORIZONTAL';c.sensor_width=36
    # Using a linear lens polynomial gives control over overscan and sensor gate separately.
    c.fisheye_polynomial_k0=0.;c.fisheye_polynomial_k1=-1920./(36.*M.FOCAL)
    c.fisheye_polynomial_k2=0.;c.fisheye_polynomial_k3=0.;c.fisheye_polynomial_k4=0.
    c.lens=36*M.FOCAL/1920
    cam['projection']='等距鱼眼  ·  equidistant, linear angular polynomial'
    cam['crop_control']='相机数据 → Sensor Width / 摄影机传感器宽度，恒定插值'
    cam['preview']='用 Cycles 渲染视图查看鱼眼投影。实体预览不计算全景镜头。'
    cam.name='主相机   /   Equidistant fisheye'
    c.name='等距鱼眼  ·  两级画幅门'
    for k,a in M.GATES:
        if k>G.hi:continue
        c.sensor_width=36./a
        c.keyframe_insert(data_path='sensor_width',frame=max(1,local(k)),group='全画面放大  /  Sensor gate')
    interpolation(c,'CONSTANT')
    for k,pose in M.CAM.items():
        if not G.lo-1<=k<=G.hi+1:continue
        x,y,z,yaw,tilt,roll=pose
        cam.location=(x,y,z)
        cam.keyframe_insert(data_path='location',frame=local(k))
        angle_key(cam,'ZXYX',[-yaw,-tilt,roll,90],k)
    interpolation(cam,'LINEAR')
    interpolation(c,'CONSTANT')
    for k in range(G.lo,G.hi+1):
        atframe(k)
        expected=next(v for t,v in reversed(M.GATES) if k>=t)
        assert abs(36./c.sensor_width-expected)<.000008,(k,c.sensor_width,expected)

def wheel_light(tag,rim,spoke,bracket,stand,rack):
    data={}
    for role,val,v,rough,met in [('rim',rim,.46,.224,.79),('wire',spoke,.62,.236,.74),
                ('tab',bracket,.727,.192,.76),('strip',rack,.321,.206,.91),('stand',stand,.29,.19,.86),
                ('prism',bracket,.558,.29,.44),('nut',.026,.19,.21,.95)]:
        boost={'rim':1.462,'wire':2.62,'tab':.911,'stand':5.936,'strip':2.64,'prism':1.08}.get(role,1.)
        if tag=='C':boost=1.212 if role=='rim' else 1.058
        data[role]=metal.gleam(tag+' · '+role,[(k,a*boost) for k,a in val] if isinstance(val,list) else val*boost,v,rough,met)
    for role,minimum in [('rim',.54),('wire',.272),('tab',.436),('stand',.063),('strip',.106),('prism',.42)]:
        metal.returned_light(data[role],None,floor=minimum,hi=.69,level=.31,rim=.53,lower=.812)
    return data
def echo(name,vals,w,ratio=.7):
    rim=metal.gleam(name+' / 磨亮轮辋',vals,.452,.207,.84)
    wire=metal.gleam(name+' / 拉丝辐条',[(k,v*ratio)for k,v in vals],.53,.28,.71)
    metal.returned_light(wire,None,floor=.15,hi=.77,level=.36,rim=.37,lower=1.41)
    metal.split_rim(w,rim,wire)

def wheel_detail(wh,carrier,mats):
    """The abrasion rings follow the wheel. There is no screen-space wheel."""
    for ob in wh.children:
        if ob.name.startswith('32 × crossed spokes'):
            # The far half of the lacing is shaded by its near flange.
            ob.data=ob.data.copy();ob.data.bevel_depth=.001527
            shade=metal.gleam('背光  /  Rear spoke bundle',[(814,.016),(829,.286),(836,2.541),(839,1.576),
                (842,.751),(844,.381),(845,.311)],.136,.398,.794)
            metal.returned_light(shade,None,(-.39,.53,.73),.042,.64,.411,.296,1.001)
            ob.data.materials.append(shade)
            for j,p in enumerate(ob.data.splines):
                p.material_index=j%2
        elif ob.name.startswith(('Rim seam','Wear line','磨痕')):
            metal.assign(ob,'Guard enamel' if ob.name.startswith('Rim seam') else STEEL)
        elif ob.name.startswith('Nipples'):
            ob.data=ob.data.copy();ob.data.bevel_depth=.00224
    # Contact marks are short curved scratches with independent radii.
    gen=random.Random(5518)
    for sign in (-1.,1.):
        scratches=[];facets=[]
        for j in range(187):
            center=TAU*gen.random();length=gen.uniform(.001,.074)
            if j%4:
                r=gen.uniform(.3061,.316);off=gen.uniform(.013,.0143)
            else:
                r=gen.uniform(.325,.3352);off=.0216+(r-.325)*.51
            arc=[]
            for n in range(5):
                t=center+length*n*.25
                a=r+gen.uniform(-.00044,.00044)
                arc.append((a*cos(t),sign*off,a*sin(t)))
            (scratches if j%3 else facets).append(arc)
        pd.wires('制动擦痕   /   Brake ring',('brake streak',sign),scratches,.000624,'Rolled tyre mark',wh,res=1)
        pd.wires('轮缘高光   /   Skim',('skims',sign),facets,.00047,mats['rim'],wh,res=1)
    # The upper reflector moves independently from the rack, clamped to
    # the rolled edge of the mudguard.
    plate0=next(o for o in carrier.children if o.name.startswith('后反光片'))
    plate0.location=(-.332,0,.207)
    plate0.rotation_euler.y=rad(-46.)
    plate0.scale=(.81,.692,1.11)
    rack=next(o for o in carrier.children if o.name.startswith('后货架'))
    rack.scale=(.862,1.02,1.)
    rack.location.x=-.045*rack.scale.x
    for q in rack.children:
        if q.name.startswith(('Rack extension','Compression bar','Rack crossmember')):
            metal.assign(q,'Guard enamel')

def outer(parent):
    section('21   ·   外转架     /    carrier')
    foot=group('01 摆动   /   Rock at contact patch',M.FOOT,p=parent,sz=.3)
    crown=group('02 倾轴   /   Crown',V(M.CROWN)-V(M.FOOT),p=foot,sz=.36)
    turns(crown,'XY',M.LEAN)
    drum=group('03 转角   /   Outer spindle',p=crown,sz=.442)
    flex=group('04 倾摆   /   Bearing',p=drum)
    spider=group('05 三车座   /   Rigid carrier',(M.OUTER_ARM,0,0),p=flex,sz=.19)
    spider['arm_m']=M.OUTER_ARM
    spider['edit']='移动固定安装点调节回转半径。子车架随轴转动。'
    for k,(tilt,angle,x,y) in M.OUTER.items():
        if not G.lo-1<=k<=G.hi+1:continue
        rotate(foot,(k,(tilt,0,0)));rotate(drum,(k,(0,0,angle)))
        angle_key(flex,'XY',(x,y),k)
    section('22A   ·   大轮、双脚撑与行李架     /    Outer A')
    A=group('A   /   主后轴',p=spider,sz=.18)
    pack=pd.bike('A • 城市车   /   Roadster',(.535,0,0),p=A,idx=9,fancy=True,speed=-.71)
    mats=wheel_light('A',[(814,.01),(819,.029),(822,.27),(824,.786),(831,1.82),(836,3.21),(838,3.741),(841,3.852),(843,3.63),(844,2.74),(845,1.26)],
        [(814,.01),(821,.06),(823,.37),(828,1.61),(834,4.132),(838,5.252),(841,3.17),(843,1.77),(844,.737),(845,.417)],
        [(818,.009),(822,.17),(827,.81),(834,1.41),(838,3.65),(842,4.256),(843,2.92),(844,.014),(845,5.613)],
        [(818,.001),(823,.04),(832,.43),(838,.817),(841,.452),(843,.397),(845,.318)],
        [(818,.001),(824,.045),(832,.53),(838,.92),(842,1.18),(845,.113)])
    # A soft mineral coating breaks up the reflected strip at macro distance.
    for role,frequency,lo,hi in [('rim',173.,.127,1.37),('stand',103.,.181,1.47),('tab',114.,.651,1.149)]:
        m=mats[role];g=m.node_tree;inp=bsdf(m).inputs['Emission Color']
        prior=inp.links[0].from_socket
        cc=g.nodes.new('ShaderNodeTexCoord');cc.location=(-1431,1612)
        nt=g.nodes.new('ShaderNodeTexNoise');nt.location=(-1133,1613)
        nt.inputs['Scale'].default_value=frequency;nt.inputs['Detail'].default_value=4.16
        g.links.new(cc.outputs['Object'],nt.inputs['Vector'])
        rr=g.nodes.new('ShaderNodeMapRange');rr.location=(-811,1636);rr.label='磨砂散射'
        rr.inputs['From Min'].default_value=.282;rr.inputs['From Max'].default_value=.663
        rr.inputs['To Min'].default_value=lo;rr.inputs['To Max'].default_value=hi
        g.links.new(nt.outputs['Fac'],rr.inputs[0])
        weight=g.nodes.new('ShaderNodeMath');weight.operation='MULTIPLY';weight.location=(116,974)
        g.links.new(prior,weight.inputs[0]);g.links.new(rr.outputs[0],weight.inputs[1]);g.links.new(weight.outputs[0],inp)
    carrier=metal.closeup(pack,mats)
    mat('Rolled tyre mark',.048,.51,.426,.269,117.,.291,.676)
    wheel_detail(pack[3],carrier,mats)
    # Pitch the step-through frame at the rear dropout. The heavy carrier is latched upright.
    carrier.parent=A;carrier.location=(0,0,0)
    hinge=group('A 车身俯仰',p=A,sz=.074)
    pack[0].parent=hinge
    rotate(hinge,(814,(0,-8,0)),(824,(0,-11,0)),(833,(0,-22.5,0)),(838,(0,-29.1,0)),(842,(0,-33,0)),(845,(0,-39,0)))
    for ob in pack[0].children:
        if ob.name.startswith('Chain cover'):ob.scale.z=.332
        if ob.name.startswith('Saddle /'):ob.location.z=.596;ob.scale=(.91,.94,.864)
        if ob.name.startswith('Chain stay'):metal.assign(ob,mats['strip'])
        if ob.name.startswith('Seat tube'):metal.assign(ob,'Guard enamel')
    stand=next(o for o in carrier.children if o.name.startswith('双脚撑'))
    # The two bends at the base are offset, and the entire U can swing on its axle.
    # Foot pads and the return spring are children of the same hinge.
    path=[[0,-0.079,0.004],
          [-0.016435,-0.067912,-0.043883],
          [-0.014576,-0.070476,-0.068071],
          [0.024527,-0.096637,-0.107886],
          [0.037756,-0.156436,-0.167841],
          [0.09485,-0.201811,-0.366504],
          [0.097075,-0.187963,-0.410312],
          [0.099896,-0.143576,-0.442492],
          [0.106203,-0.086529,-0.459727],
          [0.103988,0.085635,-0.489623],
          [0.099272,0.142267,-0.475998],
          [0.092612,0.176575,-0.422513],
          [0.08075,0.183139,-0.373731],
          [0.031975,0.13676,-0.178191],
          [0.036499,0.076808,-0.118064],
          [0.002226,0.067143,-0.074122],
          [0.000489,0.070398,-0.046704],
          [0,0.079,0.004]]
    hoop=next(o for o in stand.children if o.name.startswith('U 形钢管'))
    hoop.data.bevel_depth=.01079
    for knot,co in zip(hoop.data.splines[0].points,path):knot.co=(*co,1.)
    for part in list(stand.children):
        if part.name.startswith(('Foot pad','回位簧')):bpy.data.objects.remove(part,do_unlink=True)
    for i,j in [(7,8),(9,10)]:
        rod('压扁脚套   /   Skid',path[i],path[j],.0117,'Guard enamel',18,stand,.0011)
    coil=[]
    top=V(path[0]);bottom=V(path[4])
    for i in range(111):
        u=i/110;theta=u*TAU*12
        coil.append(top.lerp(bottom,u)+V((.0067*cos(theta),.0067*sin(theta)-.0102,0.)))
    curve('撑脚拉簧   /   Return spring',coil,.00117,STEEL,stand,res=2)
    rotate(stand,(814,(0.,0.,0.)),(832,(0.,3.41,0.)),(837,(0.,6.5933,0.)),
           (838,(0.,5.0476,0.)),
           (839,(0.,3.884,0.)),
           (840,(0.,3.3537,0.)),
           (841,(0.,2.7838,0.)),
           (842,(0.,1.3528,0.)),
           (843,(0.,-1.0918,0.)),
           (844,(0.,-8.3411,0.)),
           (845,(0.,-18.0911,0.)))
    for member in pack[0].children:
        if member.name.startswith(('Step-through','Seat stay','Chain stay')):metal.assign(member,'Guard enamel')
    rotate(pack[1],(814,(0,0,-19)),(821,(0,0,-17)),(829,(0,0,4)),(839,(0,0,11)),(845,(0,0,-7)))
    section('22B   ·   镀铬前叉   /   Crossing fork')
    bh=group('B • 短摆臂  /  Fork yoke',p=spider)
    B=group('B   /   辅轮转向',M.SIDE_B,p=bh,sz=.135)
    # This front wheel faces local -X. The whole steering head is therefore on its own hinge.
    hanger=group('B • 转向节',p=B,rot=(0,0,180),sz=.06)
    packB=pd.bike('B • 亮圈弯把  /  Racing fork',(-.551,0,0),p=hanger,idx=3,fancy=True,speed=1.41)
    # Fork, brake lever, separate brake cable and a shaped lamp on the near horn.
    bar=group('B   /   Handlebar extenders',p=packB[2].parent,sz=.081)
    polished=metal.gleam('Hood / chrome',[(818,.002),(829,.068),(834,.534),(838,1.04),(842,.431),(845,.893)],.347,.246,.81)
    for sign in (-1,1):
        curve('Brake housing',[(.46,.198*sign,.735),(.434,.231*sign,.758),(.396,.269*sign,.781),(.375,.317*sign,.79),(.397,.34*sign,.776)],.012,polished,bar,res=2,soft=True)
        rod('Palm rest',(.382,.289*sign,.794),(.366,.357*sign,.785),.017,'Grip',12,bar)
        curve('Control wire',[(.393,.33*sign,.777),(.485,.295*sign,.815),(.522,.211*sign,.73),(.47,.067*sign,.411)],.0029,STEEL,bar,res=2,soft=True)
        rod('Lever',(.469,.198*sign,.731),(.463,.312*sign,.698),.0058,ALU,10,bar)
    pd.spin_parts('Lamp barrel','x',(.477,-.31,.751),.029,.097,IRON,bar,22)
    pd.spin_parts('Lamp face','x',(.528,-.31,.751),.024,.011,polished,bar,20)
    echo('B',[(814,.01),(820,.027),(821,.093),(822,1.236),(824,2.82),(829,4.41),(833,5.23),(836,5.68),(838,3.24),(840,1.56),(841,.311),(843,.326),(845,.277)],packB[2],.412)
    # Only the bevel on the near face of the narrow fork catches the strip.
    brow=metal.gleam('B / Disc bevel',[(818,.0),(829,.34),(837,1.37),(839,2.78),(841,6.12),(844,6.14),(845,.32)],.47,.198,.801)
    metal.returned_light(brow,None,(.52,.3,-.86),.046,.741,.449,.43,.381)
    for sgn in [-1.,1.]:
        torus('B / Slender bead',(0,.0147*sgn,0),.311,.0031,brow,96,packB[2],(90,0,0),s=8)
    # Raked auxiliary grip. Its elbow and two short controls follow the steering yoke.
    hood=group('竖向副把  /   Bullhorn',(-.167,.035,.49),(0.,-18.,-12.),hanger,sz=.046)
    hood.scale=(1.,-1.,1.)
    curve('Clamp',[(.0,.0,.0),(.036,.025,-.077),(.069,.031,-.211),(.12,.031,-.349),(.159,.029,-.457)],.0121,'Guard enamel',hood,soft=True)
    curve('Rising horn',[(0,0,0),(-.016,-.026,.102),(.032,-.091,.157),(.171,-.156,.202)],.0124,STEEL,hood,soft=True)
    rod('Grip',(.113,-.131,.186),(.248,-.188,.229),.0176,'Grip',20,hood,.003)
    rod('Knuckle',(.123,-.13,.185),(.137,-.137,.19),.021,polished,16,hood)
    curve('Lever return',[(.119,-.137,.192),(.148,-.102,.162),(.221,-.137,.119),(.283,-.152,.141)],.0071,IRON,hood,soft=True)
    cord('Housing',(.241,-.079,.143),(.156,.018,-.252),.031,.003,STEEL,hood,.054)
    curve('Bar end extension',[(.182,-.159,.215),(.225,-.217,.219),(.244,-.283,.247),(.259,-.324,.264)],.0175,'Guard enamel',hood,soft=True)
    pd.spin_parts('Friction collar','y',(.244,-.287,.25),.0221,.027,polished,hood,18)
    for o in list(packB[2].children):
        if o.name.startswith('Spoke reflector'):bpy.data.objects.remove(o,do_unlink=True)
    section('22C   ·   内侧并行车     /    Twin')
    ch=group('C • 联接臂  /  Subcarrier',p=spider)
    twin=group('C   /   后层后轴',M.SIDE_C,p=ch,sz=.12)
    second=pd.bike('C • 双脚撑  /  Twin',(.535,0,0),p=twin,idx=4,fancy=True,speed=.63)
    reflect=wheel_light('C',[(818,.002),(824,.047),(831,.621),(837,.88),(842,.226),(844,.165),(845,2.743)],[(818,.001),(832,.046),(840,.067),(844,.259),(845,1.738)],
        [(818,.001),(832,.052),(844,.046),(845,1.025)],.011,.109)
    carrier2=metal.closeup(second,reflect,False);carrier2.parent=twin;carrier2.location=(0,0,0)
    propstand=next(o for o in carrier2.children if o.name.startswith('双脚撑'))
    rotate(propstand,(814,(0,0,0)),(831,(0,6.,0)),(836,(0,-18.,0)),(842,(0,-46.,0)),(845,(0,-52.,0)))
    hinge2=group('C 车身俯仰',p=twin,sz=.063)
    second[0].parent=hinge2
    rotate(hinge2,(814,(0,-13,0)),(824,(0,-15,0)),(834,(0,-25,0)),(844,(0,-24,0)))
    rotate(second[1],(814,(0,0,16)),(825,(0,0,25)),(838,(0,0,-22)),(845,(0,0,-23)))
    # Keep the two inside wheels in shade, with the occasional narrow specular return.
    for seg,wt in [(second[2],.033),(pack[2],.056)]:
        face=metal.gleam('Inside wall',[(814,.0),(820,.012),(826,.039),(831,.049),(837,wt),(841,.084),(845,.06)],.063,.447,.67)
        radial=metal.gleam('Dark radial',[(814,.0),(822,.017),(831,.01),(836,.063),(845,.032)],.11,.371,.87)
        metal.split_rim(seg,face,radial,radial)
    for k,v in M.PIVOTS.items():
        if not G.lo-1<=k<=G.hi+1:continue
        angle_key(A,'ZXY',(v[0]+{843:-.27,844:-2.1,845:3.4}.get(k,0),v[1],v[2]),k)
        angle_key(bh,'ZY',v[3:5],k)
        angle_key(B,'ZXY',(v[5]-4.75*exp(-.47*(k-837)**2),v[6],v[7]-16.-22.*smooth(825,838,k)),k)
        angle_key(ch,'ZY',v[8:10],k)
        angle_key(twin,'ZXY',v[10:13],k)
    for o in (drum,flex,foot,A,bh,B,ch,twin):interpolation(o,'LINEAR')
    return drum,A,B,twin

def inner(parent):
    section('23   ·   内转架     /   Spindle')
    stator=group('06 内圈轴座  /   Shoulder pivot',M.SHAFT[:3],p=parent,sz=.316)
    turns(stator,'XY',M.SHAFT[3:])
    sun=group('07 内圈转角  /   Inner spindle',p=stator,sz=.271)
    for k,v in M.INNER.items():
        if G.lo-1<=k<=G.hi+1:rotate(sun,(k,(0,0,v[0])))
    interpolation(sun,'LINEAR')
    movers=[]
    for j,(tag,mount,roll) in enumerate([('D',M.ARM_D,4.),('E',M.ARM_E,-14.),('F',M.ARM_F,8.)]):
        section('23'+tag+'    ·    '+['边箱车','亮圈车','并行后轮'][j])
        r,h,a=mount
        if tag=='D':h-=.039;r+=.013
        swing=group(tag+' • 角差',p=sun)
        hub=group(tag+' • 转轴',(r,0,h),p=swing,sz=.14)
        for k,v in M.INNER.items():
            if not G.lo-1<=k<=G.hi+1:continue
            rotate(swing,(k,(0,0,a+(v[6+j] if j else 0.))))
            angle_key(hub,'ZXY',(*v[2*j+1:2*j+3],roll),k)
        interpolation(swing,'LINEAR');interpolation(hub,'LINEAR')
        movers.append(hub)
        pack=pd.bike(tag+' • '+['硬壳后箱','镀铬通勤车','小货架'][j],(.535,0,0),p=hub,idx=[9,2,1][j],fancy=True,speed=[-.49,1.65,.71][j])
        rotate(pack[1],(814,(0,0,21-j*23)),(823,(0,0,-25+j*19)),(845,(0,0,15+j*12)))
        if j==0:
            metal.pannier(pack[0])
            metal.tire_profile(pack[3],.344,.031)
            for ob in pack[0].children:
                if ob.name.startswith('硬壳边箱'):
                    ob.rotation_euler.y=rad(7.7);ob.location.z=.427;ob.scale=(.927,.846,.951)
            for ob in pack[3].children:
                if ob.name.startswith('Spoke reflector'):metal.assign(ob,'Guard enamel')
            echo(tag,[(814,.002),(820,.017),(824,.048),(829,.074),(838,.102),(845,.104)],pack[3],.46)
        if j==1:
            fold=group('E 车身俯仰',p=hub,sz=.061)
            pack[0].parent=fold
            rotate(fold,(814,(0,-17,0)),(818,(0,13,0)),(820,(0,25,0)),(822,(0,29,0)),(824,(0,37,0)),(830,(0,44,0)),(845,(0,59,0)))
            for ob in pack[0].children:
                if ob.name.startswith('Chain cover'):metal.assign(ob,'Guard enamel')
            echo(tag,[(814,.001),(817,.009),(818,.217),(819,1.442),(820,2.684),(821,3.844),(822,.644),(823,.586),(829,.191),(841,.25)],pack[3],1.352)
            for ob in pack[0].children:
                if ob.name.startswith(('Seat stay','Top tube','Chain stay')):metal.assign(ob,'Guard enamel')
            metal.eyes(hub,metal.gleam('E / Tabs',[(814,.009),(818,.083),(820,.201),(822,.151),(836,.376),(842,.247)],.447,.287,.72))
            metal.twin_leg(hub,metal.gleam('E / Folded stand',.056,.338,.201,.91))
        if j==2:
            echo(tag,[(814,.007),(817,.064),(819,.173),(821,.86),(823,3.58),(826,2.46),(830,.442),(836,.397),(845,.693)],pack[3],1.54)
    return sun,movers

def undercarriage(parent):
    section('24   ·   下支点与篮筐     /    Stabiliser')
    root=group('08   /   车阵下支点',(.081,2.38,0.),p=parent,sz=.19)
    rotate(root,(814,(0.,0,6.5)),(821,(0.,0,2)),(831,(0,0.,0)),(845,(0,0,-3.4)))
    # A basket, a single supported tyre and the two wheels at the left foot remain readable in silhouette.
    for j,(x,y,z,i,b,h,kind) in enumerate([
        (.161,.028,.356,1,0,-88,0),(.056,.122,.847,8,-7,-96,6),
        (-.997,-.446,.959,7,1,-21,1),(-.509,.219,1.441,21,-62,26,1),
        (.229,.537,1.044,-27,55,92,0),(-.114,.168,1.49,13,-112,-71,1),
        (.107,.13,1.468,17,-95,49,3),(-.033,.202,1.692,27,-26,139,6)]):
        a=pd.bike('下段   '+str(j+1),(x,y,z),(i,b,h),root,idx=kind,fancy=j==0,speed=.23*(-1)**j)
        a[1].rotation_euler.z=rad([-7,-16,1,28,5,11,-21,-13][j])
        if j==0:
            # A detachable front platform and a layered basket in front of the axle.
            base=a[2].parent
            rotate(a[1],(814,(0,0,-13.)),(819,(0,0,-17.)),(824,(0,0,-14.5)),(834,(0,0,-12.)),(845,(0,0,-5.5)))
            steel=metal.gleam('Front safety rails',2.342,.461,.197,.88)
            bucket=next(o for o in base.children if o.name.startswith('Basket /'))
            bucket.scale=(1.014,.956,1.137);bucket.location=(.522,0,.762)
            bucket.rotation_euler.y=rad(13.5)
            bucket.rotation_euler.x=rad(-6.8)
            # Two folded links support the higher basket from the head tube.
            lip=metal.gleam('篮筐上的折边  /  Folded steel',2.517,.56,.194,.69)
            for sign in (-1.,1.):
                rod('Trailing stay',(.405,.058*sign,.693),(.427,.091*sign,.819),.0087,ALU,12,base)
                rod('Diagonal',(.497,.047*sign,.393),(.609,.091*sign,.75),.0067,STEEL,10,base)
            rod('Rim lip',(.17,-.161,.235),(.17,.159,.235),.0068,lip,14,bucket)
            for side in [-1.,1.]:
                rod('Stem rail',(.563,side*.069,.183),(.63,side*.104,.74),.0064,steel,12,base)
                beam('Front support',(.439,side*.029,.391),(.501,side*.076,.775),.0092,.0091,IRON,.003,base)
            rail=group('前车筐支座  /  Front porteur rack',(.723,0,.201),p=base)
            rim('Lower guard',(.007,.0,.0),.451,.397,.119,.0069,steel,rail,(90,0,0))
            for sign in (-1,1):
                rod('Brace',(.18,.181*sign,0),(-.078,.107*sign,.538),.0057,ALU,12,rail)
                rod('Link',(-.077,.06*sign,-.172),(.034,.181*sign,0),.0073,steel,10,rail)
            for ob in bucket.children:
                if ob.name.startswith('Basket rim'):metal.assign(ob,'Guard enamel')
            for i in range(3):
                box('Woven reinforcement',(.156,0,.043+i*.069),(.019,.316,.017),'Grip',.0012,bucket,rot=(0,12,0))
        if j==2:
            for wh in a[2:4]:
                for part in wh.children:
                    if part.name.startswith(('32 × crossed spokes','Reflective bead','Double walled rim')):metal.assign(part,'Guard enamel')
            # The front wheel emerges from behind the left side of the
            # pack on a separate, fixed-length carrier under the main shaft.
            knuckle=group('下架分度转轴  /  Lower swing bearing',(.0,.0,.997),p=root,sz=.091)
            a[0].parent=knuckle;a[0].location=(.759,.0,.0)
            a[0].rotation_euler=(rad(-3.77),rad(4.08),rad(2.33))
            rotate(knuckle,(814,(.0,.0,71.)),(818,(.0,.0,82.)),(820,(.0,.0,98.7)),
                (824,(.0,.0,171.6)),(830,(.0,.0,192.1)),(835,(.0,.0,201.94)),
                (842,(.0,.0,207.5)),(845,(.0,.0,212.4)))
            pin=V(a[0].location)+a[0].rotation_euler.to_matrix()@V((-.535,0.,0.))
            rod('Axial pin',(.0,.0,.0),pin,.016,IRON,14,knuckle)
            # A smaller rim at the rear of the same mount remains visible
            # through the new spokes as the bearing turns.
            follower=group('小轮叉头   /   Lateral fork',(.973,.431,.149),(.0,-11.,-19.),knuckle,sz=.063)
            follower.scale=(.757,.757,.757)
            wt=pd.wheel(follower,(.33,0.,.0),False,False)
            for sign in (-1.,1.):
                rod('Lower blade',(.33,sign*.057,.0),(.301,sign*.047,.414),.0121,'Guard enamel',12,follower)
            rod('Fork shoulder',(.301,-.047,.414),(.301,.047,.414),.023,STEEL,12,follower)
            shoulder=V(follower.location)+follower.rotation_euler.to_matrix()@(V((.301,0.,.414))*.757)
            tie=V(a[0].location)+a[0].rotation_euler.to_matrix()@V((.439,0,.382))
            rod('Shoulder tie',tie,shoulder,.021,IRON,14,knuckle)
            echo('脚架内轮',[(814,.0),(821,.012),(824,.021),(840,.038),(845,.086)],wt,.417)
            echo('散轮',[(814,.00),(820,.016),(824,.097),(834,.143),(845,.157)],a[2],.721)
            rotate(a[1],(814,(0,0,26.)),(819,(0,0,-39.)),(824,(0,0,-5.)),
                (830,(0,0,-3.)),(835,(0,0,-3.)),(842,(0,0,-23.)),(845,(0,0,-27.)))
    return root

def infill(drum,sun):
    section('25   ·   捆束与冠部     /   Bundled frames')
    keys=[(-.064,.137,.746,26,57,-120,3),(-.099,.003,.51,48,58,-33,4),
          (.141,.071,.467,3,-67,61,3),(.202,-.091,.912,26,-52,21,9),
          (.173,.304,.673,18,43,-1,1),(.44,-.159,.773,36,4,-3,1),
          (.031,-.341,.644,34,-49,-83,9),(-.098,-.319,.657,28,72,107,2),
          (.342,.114,.493,11,-61,121,3),(.121,.03,.381,24,41,67,1)]
    for j,(x,y,z,i,b,h,kind) in enumerate(keys):
        if j in (0,7):z-=.266
        if j in (3,5):z-=.534
        if j in (4,9):y-=.102;z+=.197
        a=pd.bike('冠部   '+str(j+1),(x,y,z),(i,b,h),drum if j%2 else sun,idx=kind,speed=.61*(-1)**j)
        rotate(a[1],(814,(0,0,j*6-15)),(824,(0,0,13-j*4)),(845,(0,0,3*j-14)))
        if j in (4,9):
            a[1].animation_data_clear()
            rotate(a[1],(814,(0,0,54.)),(820,(0,0,61.)),(827,(0,0,84.)),(837,(0,0,75.)),(845,(0,0,67.)))
            for q in a[2:4]:
                metal.split_rim(q,'Guard enamel','Guard enamel','Guard enamel')
    # A pair of crossing raked top tubes catches the high edge light as the axis turns.
    section('25G  ·   顶层短车架    /    Folding bicycle')
    g=group('G  侧倾角',(-.744,2.367,3.037),p=drum.parent.parent.parent,sz=.125)
    tube=pd.bike('折叠车   /   Top tube',(.535,0,0),p=g,idx=4,fancy=True,speed=-1.721)
    g.scale=(.757,.757,.757)
    arm=group('上排转臂   /   Relay',(-.722,2.51,2.303),p=g.parent,sz=.13)
    g.parent=arm;g.location=(-.062,-.183,1.158)
    rotate(arm,(814,(-23.,-13,32)),(817,(-11,-6,17)),(818,(-3,-5,12)),(820,(14,1,5)),(822,(-3,2,1)),(825,(-31,31,1)),(834,(-49,27,5)),(845,(-51,27,9)))
    rod('Crossbar',(-.062,-.183,1.158),(.0,.0,.0),.015,'Guard enamel',16,arm)
    rotate(g,(814,(9.,81.,-54.)),(818,(15.,58.,-41)),(820,(10.,49.,-28)),(823,(21.,63.,-47)),(833,(27.,74.,-44)),(845,(21.,67.,12.)))
    echo('折叠车',[(814,.038),(818,2.97),(820,5.135),(822,.356),(824,.041),(836,.116)],tube[3],1.147)
    section('26   ·   交织车把    /    Crown rake')
    for i,q in enumerate([(-.141,.212,1.986,31,-9,16,3),(-.304,.482,2.261,34,56,12,3),(-.073,.611,2.337,48,33,3,1)]):
        x,y,z,rx,ry,az,kind=q
        m=group('折叠轴   '+str(i+1),(x,2.041+y,z),p=drum.parent.parent.parent)
        pd.bike('细管车   '+str(i+1),p=m,idx=kind,fancy=i==1,speed=.533)
        rotate(m,(814,(rx-32,ry-46,az-159)),(818,(rx-14,ry-14,az-113)),(821,(rx-20,ry-41,az-32)),(824,(rx,ry,az)),(836,(rx+24,ry+53,az+61)),(845,(rx+39,ry+81,az+89)))

def lighting(A,B,twin,group2):
    section('31   ·   反射光片   /   Bounce')
    pd.catchlight('Armature',(-2.233,.131,4.41),(-.161,.664,2.63),1.616,.286,5.15)
    pd.catchlight('Rail',(-.87,.003,3.91),(-.346,.741,2.386),2.607,.114,4.711)
    pd.catchlight('Long streak',(1.701,2.834,2.853),(-.043,1.145,2.37),.143,2.317,7.561)
    pd.catchlight('Hard sky',(.614,1.617,4.24),(-.214,1.81,2.16),1.673,.181,8.451)
    pd.catchlight('Pavement',(-.18,1.162,1.26),(-.08,1.084,2.144),1.728,.08,3.094)
    area('Back edge',(.51,3.446,3.663),(.017,1.83,2.181),265,.322,.095)
    area('White line',(-1.14,1.25,3.531),(-.071,1.364,2.346),71,.066,.634)
    area('Reflected tunnel',(1.315,1.127,3.024),(-.403,1.511,2.611),51,.261,.11)
    area('Rack light',(-.614,1.273,3.144),(.12,1.896,2.3),26,.029,.521)
    spot('Bicycle signal',(-.363,-.562,2.61),(.561,2.239,2.179),96,37,.059,.67)
    area('Axle back',(.257,1.18,1.561),(-.167,1.696,1.788),9,.329,.064)
    for i,t in enumerate([A,B,twin]):
        a=area('刀口条灯  '+str(i+1),(.114,-.421,.303),(0,0,0),1.0,.066,.411,p=t)
        power(a,(814,.001),(823,.18),(834,[1.12,.77,.03][i]),(841,[2.13,.44,.08][i]),(844,.017),(845,[.028,.11,.66][i]))
    a=area('撑脚反射',(-.391,-.311,-.217),(0,-.144,-.221),.5,.093,.58,p=A)
    power(a,(818,.01),(829,.32),(838,2.62),(842,.731),(844,.01))
    e=area('抛光轮圈',(0.,-.49,.093),(.1,0,.096),.374,.075,.34,p=group2[1])
    power(e,(816,.01),(817,.01),(818,.08),(819,2.11),(820,2.61),(822,.633),(826,.26),(840,.04))

def build(negative=False):
    lo,hi,tag=(814,817,'22  •  车阵反白') if negative else (818,845,'23  •  鱼眼下的旋转车阵')
    s=rig(tag,lo,hi,144,.00029)
    s['exposure']=-1.743;s['contrast']=1.449;s['glare']=1.036;s['grain']=.734;s['vignette']=.182
    s.render.motion_blur_shutter=.025;s.cycles.blur_glossy=.117;s.cycles.sample_clamp_indirect=8.5
    s.cycles.adaptive_threshold=.024;s.cycles.adaptive_min_samples=12;s.cycles.filter_width=1.17
    pd.palette_cycle();metal.metal_set();calibrate()
    master=group('车阵  /  Bicycle assembly',c=G.ctrl,sz=.6)
    master['animation']='内外转轴与接地点摆动，前景三车的安装位置和大小全程固定。'
    drum,A,B,C=outer(master)
    sun,small=inner(master)
    undercarriage(master)
    infill(drum,sun)
    lighting(A,B,C,small)
    from cycle_plaza import plaza
    plaza()
    metal.backscatter(4.24 if not negative else .398,1.493)
    if not negative:
        inside=area('Centre highlight',(.697,1.091,3.472),(.563,2.044,2.151),117,.047,.347)
        power(inside,(818,173),(822,118),(832,248),(839,337),(845,257))
        spot('Kick back',(-.823,3.961,2.137),(-.773,1.624,2.932),121,27,.136,.516)
        area('Backlit weave',(.373,2.107,3.951),(.061,1.784,2.303),213,.128,.216)
        spot('Rim seam',(-.883,.734,3.09),(.183,1.641,2.05),337,36,.054,.518)
        strip=area('Crown spill',(.621,2.853,3.177),(-.131,2.261,2.096),118,.389,.188)
        power(strip,(818,226),(823,89),(830,239),(839,404),(842,694),(845,772))
        area('Crown diffuser',(-.112,3.26,2.233),(.362,1.837,2.241),244,.193,.821)
        area('Cable edges',(-.421,2.926,3.61),(.047,1.903,2.259),143,.031,.741)
        area('Porteur plate',(.841,1.512,1.357),(.188,1.697,.933),33,.086,.157)
        pd.catchlight('Flank',(.359,3.227,2.936),(.02,2.198,2.35),1.136,.269,19.16)
        # A narrow jump in the return on the left bend is due to its attitude.
        sky=area('Curbstone glint',(-.863,.011,2.417),(.07,.377,2.134),2,.141,.36)
        power(sky,(818,.011),(836,.08),(839,1.816),(842,3.297),(844,.63),(845,.056))
    board('Silver print','silver',.5,.5,contrast=1.63,amount=1.613)
    board('Lens cloth','diffusion',.5,.5,radius=.00119,soft=.239,threshold=.446,flare=.031,halo=.178)
    board('近摄镜组  /  Glass return','lens_return',.5,.5,near=.378,defocus=.541,radius=.00094,
          threshold=.446,halo=.078 if negative else .104,texture=.024,blade=.593,low_light=.283)
    if negative:
        s['negative']=1.;s['glare']=.854;s['exposure']=-2.941
        mark(814,'反白  /  Silver negative')
    else:
        mark(818,'等距鱼眼');mark(821,'第一组轮圈转侧');mark(824,'外转架进入前景')
        mark(838,'画幅门 1   /   ×1.18333');mark(842,'画幅门 2   /   ×1.43260')
        mark(845,'胎面越过光轴')
    finish(frame=815 if negative else 839)
