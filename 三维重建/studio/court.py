"""Street court • 11–13. Continuous tube typography, timber edge, the floating balls
and three banks of individually animated stadium lights. Metric scene scale in metres.
"""
from rig import *
from city import *
def pebble():
    if 'Basket leather' in G.m:return
    m=mat('Basket leather',.061,.062,.363,.011,101,grain=.321)
    mat('Basket rib',.009,.12,.512,.013,47)
    mat('Rib edge',.093,.117,.342,.009,126)
    mat('Ball trim',.124,.237,.239,.052,29,grain=.843)
    t=m.node_tree;nodes=t.nodes;c=t.links.new
    bs=bsdf(m)
    n=nodes.new('ShaderNodeTexVoronoi');n.location=(-764,-343)
    n.inputs['Scale'].default_value=193.;n.feature='SMOOTH_F1'
    n.inputs['Randomness'].default_value=.839;n.inputs['Smoothness'].default_value=.368
    tex=next(a for a in nodes if a.type=='TEX_COORD')
    c(tex.outputs['Object'],n.inputs[0])
    ramp=nodes.new('ShaderNodeValToRGB');ramp.location=(-511,-339)
    ramp.color_ramp.elements[0].position=.074;ramp.color_ramp.elements[1].position=.571
    ramp.color_ramp.elements[0].color=rgb(.939);ramp.color_ramp.elements[1].color=rgb(.039)
    c(n.outputs['Distance'],ramp.inputs[0])
    bump=nodes.new('ShaderNodeBump');bump.location=(-246,-403)
    bump.inputs['Distance'].default_value=.000693;bump.inputs['Strength'].default_value=.697
    c(ramp.outputs[0],bump.inputs['Height']);c(bump.outputs[0],bs.inputs['Normal'])
def basketball(n,pos=(0,0,0),r=.265,p=None,stitch=True):
    pebble()
    a=group(n,pos,p=p)
    body=ball('Ball • pebbled panels',(0,0,0),r,'Basket leather',112,a)
    for j in range(2):
        torus('Recessed seam',(0,0,0),r*.995,r*.014,'Basket rib',104,a,(90*j,0,0),8)
        if stitch:
            for k in [-1,1]:torus('Channel lip',(0,k*r*.014*j,k*r*.014*(1-j)),r*.9981,r*.0038,'Rib edge',104,a,(90*j,0,0),6)
    for s in [-1,1]:
        dots=[]
        for j in range(128):
            theta=TAU*j/128
            x=s*(.333+.349*(sin(theta)**2))
            t=sqrt(1.-x*x)
            dots.append((x,t*cos(theta),t*sin(theta)))
        curve('Curved seam',[(x*r*.997,y*r*.997,z*r*.997) for x,y,z in dots],r*.017,'Basket rib',a,cyclic=True)
        if stitch:
            for k in [-1,1]:
                curve('Curved welt',[tuple((V((x+k*.018,y,z))).normalized()*r*.999) for x,y,z in dots],r*.004,'Rib edge',a,cyclic=True,res=1)
    if stitch:
        plug=group('Valve',(0,0,0),(63,0,74),a)
        cyl('Valve',(0,0,r),r*.023,r*.005,BLACK,24,plug)
        cyl('Inlet',(0,0,r*1.004),r*.009,r*.004,DARK,18,plug)
    return a
def hanging_lamp(pos,r=.168,p=None,n='Catenary light',lens='Idle reflector'):
    pebble()
    g=group(n,pos,p=p)
    q=group('Shade',p=g);q.scale=v3(r/.168)
    prof=[(.172,-.071),(.174,-.059),(.168,-.054),(.159,-.004),(.118,.048),(.061,.08),(.018,.084)]
    lathe('Dome',(0,0,0),prof,'Ball trim',52,q,seal=False)
    torus('Crimp',(0,0,-.066),.17,.006,STEEL,48,q)
    cyl('Dish',(0,0,-.063),.161,.006,lens,48,q)
    lathe('Cable lug',(0,0,.08),[(.047,0),(.044,.036),(.029,.048),(.028,.061)],IRON,24,q)
    torus('Loop',(0,0,.162),.02,.006,STEEL,16,q,(90,0,0))
    return g
def rooftop(x=.0,y=.0,level=-.454):
    mat('Cut stone',.063,.167,.52,.478,9.,grain=.944)
    mat('Roof tar',.032,.37,.343,.276,26.,grain=.963)
    a=group('Sawn parapet   /   屋檐',(x,y,level))
    # Chipped triangular silhouette. The parapet edge is built from individual stones.
    outline=[(-8,-4.462),(2.933,-4.462),(2.317,-1.646),(2.247,-1.117),(1.963,-.753),(1.718,-.461),(1.683,-.112),(-8,-.112)]
    plate('Masonry',outline,2.816,'Cut stone',a,(0,.53,0),b=.008)
    rng=random.Random(151)
    for k in range(10):
        right=1.611+.117*max(0,k-1)+rng.uniform(-.088,.149)
        x=right
        while x>-6.277:
            length=rng.uniform(.31,.67)
            box('Weathered stone',(x-length*.5,-.879,-.225-k*.216),(length-.006,rng.uniform(.177,.234),.211),'Cut stone',.009,a,(rng.uniform(-.411,.311),0,rng.uniform(-.77,.77)))
            x-=length
    box('Cornice',(-3.159,-.121,-.117),(9.668,1.966,.212),'Roof tar',.024,a)
    box('Cap',(-3.142,-.136,-.041),(9.657,2.017,.071),'Cut stone',.009,a)
    for j in range(157):
        x,y=rng.uniform(-3.866,1.694),rng.uniform(-1.189,-.149)
        box('Stone chip',(x,y,rng.uniform(-.013,.008)),(rng.uniform(.017,.083),rng.uniform(.014,.063),rng.uniform(.008,.036)),rng.choice(['Roof tar','Cut stone','Concrete']),0,a,(rng.uniform(-31,27),rng.uniform(-24,11),rng.uniform(0.,179.)))
    return a
def neon_nyc(pos=(0,0,0)):
    root=group('NYC   /   连续霓虹管',pos)
    emit('NYC core',.04,.139,.182)
    emit('Side bars',.02,.21,.31)
    # Centre letters as bent glass paths; each tube can be edited independently.
    box('Rear enamel',(0,.071,0),(1.5,.067,.601),IRON,.041,root)
    rim('Outer tube',(0,.017,0),1.531,.629,.023,.014,ALLOY,root)
    rim('Lip',(0,-.003,0),1.472,.581,.019,.007,STEEL,root)
    for k in [-1,1]:
        x=.646*k
        box('Foot',(x,.038,-.443),(.246,.329,.038),IRON,.009,root)
        rod('Standoff',(x,0,-.464),(x,.011,-.246),.019,ALLOY,14,root)
        rod('Brace',(x,.174,-.464),(x,.051,.141),.014,ALLOY,12,root)
    # Sixteen vertical returns under the three letters. Two bus bars feed the
    # tubes, each with its own delayed start, arc, electrodes and hot spot.
    for j in range(16):
        x=-.684+j*.0912
        unit=group('Loop  %02d   /   回弯灯管'%(j+1),(x,.003,0),p=root)
        pts=[(u,-.023,z) for u,z in rounded(.0456,.529,.0226,11)]
        mat_name='Neon loop  %02d'%(j+1)
        b=emit(mat_name,.017,.061,.199,.331)
        if hasattr(b.cycles,'emission_sampling'):b.cycles.emission_sampling='NONE'
        tube=curve('Vertical return',pts,.0089,mat_name,unit,cyclic=True,res=3)
        q=1.+.182*cos(j*2.847)
        power(b,(446,.0007),(453,.0041),(454,.0067),(455,.471*q),(456,.791*q),
            (458,.823*q),(462,.747*q),(467,.923*q),(474,1.171*q))
        for k in [-1.,1.]:
            rod('End cap',(0,.077,k*.216),(.0,-.031,k*.216),.009,ALLOY,8,unit)
    for z in (-.272,.272):
        box('Bus bar',(0,.013,z),(1.371,.017,.013),STEEL,.001,root)
    for side in [-1,1]:
        rod('Inside edge',(.734*side,.0,.301),(.734*side,0.,-.263),.007,EDGE if 'EDGE' in globals() else ALLOY,12,root)
    def neon(p,name,path):
        a=group(name,p=root)
        pts=[(p+x,-.059,z) for x,z in path]
        curve('Gas core',pts,.013,'NYC core',a,res=3)
        curve('Socket casing',[(x,-.043,z) for x,y,z in pts],.0147,'Side bars',a,res=3)
        for pt in [pts[0],pts[-1]]:
            x,y,z=pt
            rod('Electrode',(x,.069,z),(x,-.047,z),.016,STEEL,16,a)
        return a
    neon(-.363,'N',[(-.116,-.209),(-.116,.172),(-.114,.189),(-.104,.199),(-.089,.195),(-.08,.179),(.078,-.171),(.091,-.193),(.104,-.197),(.117,-.187),(.117,.212)])
    neon(0.,'Y',[(-.135,.209),(-.009,.019),(0,.011),(0,-.201)])
    neon(0.,'Y   /  return',[(.14,.212),(.004,.012)])
    c=[(.104,.081),(.104,.119)]+[(.104*cos(j*pi/23),.119+.087*sin(j*pi/23)) for j in range(24)]
    c+=[(-.104,-.121)]+[(-.104*cos(j*pi/23),-.121-.089*sin(j*pi/23)) for j in range(24)]+[(.104,-.07)]
    neon(.363,'C',c)
    for j in range(21):
        x=-.694+j*.069
        box('Cooling fin',(x,.12,0),(.038,.033,.439),BLACK,.004,root)
    power('NYC core',(446,.001),(451,.004),(454,.011),(455,11.81),(456,17.2),(460,14.73),(468,15.777),(474,15.77))
    power('Side bars',(446,0.),(453,.006),(454,.011),(455,1.31),(456,1.81),(466,1.16),(474,1.671))
    q=area('Practical spill',(0,-.116,-.252),(.062,-.839,-.433),14.,1.071,.046,root)
    power(q,(446,.03),(450,.16),(454,1.6),(455,3.81),(457,1.64),(469,3.87))
    return root
def neon():
    s=rig('11  •  浮动篮球与纽约霓虹',446,474,58,.0022)
    s['grain']=.586;s['glare']=1.127;s['vignette']=.401;s['contrast']=1.149
    s.cycles.adaptive_min_samples=8;s.cycles.adaptive_threshold=.049
    s.render.motion_blur_shutter=.411
    section('01    ·    霓虹招牌与楼顶')
    top=rooftop(level=-.418)
    top.scale.y=.517
    top.location.z+=.057
    n=neon_nyc()
    n.scale=(1.033,1.,1.079)
    emit('Idle reflector',.121,.093,.199)
    section('02    ·    架空线缆与灯罩')
    # Independent cable runs laid out at three depths.
    for j,(y,z,off) in enumerate([(-1.368,-.596,1.817),(-1.671,-.266,1.581)]):
        a=(-5.64,y,z+1.42);b=(6.,y+.87,z-.594)
        pts=sag(a,b,.326,.1,72)
        curve('Festoon',pts,.0041 if j!=3 else .0027,ALLOY)
    section('03    ·    篮球与移动机位')
    balls=[basketball('Floating basketball   %02d'%j,r=r,stitch=True) for j,r in enumerate([.293,.299,.276,.098])]
    for f,u,v,w,yaw,dist,pts in [
        (446,.562,.532,7.151,14.14,6.832,[(.523,.438,3.66),(.937,.486,3.82),(1.125,.501,3.92),(.185,.346,4.81),(.716,.841,2.826)]),
        (454,.513,.559,7.173,14.96,6.901,[(.342,.454,3.68),(.796,.492,3.76),(.981,.504,3.87),(.156,.352,4.74),(.551,.859,2.814)]),
        (462,.472,.564,7.224,15.88,6.874,[(.234,.483,3.698),(.692,.474,3.748),(.877,.487,3.814),(.102,.353,4.719),(.407,.899,2.767)]),
        (474,.432,.579,7.336,16.92,6.833,[(.134,.481,3.638),(.602,.467,3.731),(.803,.493,3.747),(.019,.351,4.62),(.233,.91,2.636)])]:
        cam=camera(yaw,6.047,w,u,v-.017,(0,0,0),dist=dist,frame=f,aperture=.461)
        cam.data.dof.focus_distance=dist*(.879 if f==446 else .957 if f==454 else 1.)
        cam.data.dof.keyframe_insert(data_path='focus_distance',frame=local(f))
        if f==462:
            garland()
        for idx,(ball0,pt) in enumerate(zip(balls,pts)):
            loc(ball0,(f,tuple(in_view(*pt))))
            rotate(ball0,(f,(33+17*idx,idx*54-(f-446)*2.693,-39+idx*14+(f-446)*.793)))
    # Catches on the far hemisphere move in the local frame of each ball.
    for j,parent in enumerate(balls):
        side=1 if j==0 else -1
        pt=group('Rim follow',p=None)
        follow=pt.constraints.new('COPY_LOCATION');follow.target=parent
        strip=area('Vertical catch',(.553*side,.231,.134),(0,.0,0),2.31,.093,.631,pt)
        power(strip,(446,.007),(452,.072),(454,.134),(455,3.146),(464,4.714 if j!=3 else .179),(474,4.41 if j!=3 else .19))
        cap=area('Cap reflection',(-.33,.236,.651),(.0,.0,.0),2.,.339,.093,pt)
        power(cap,(446,1.416),(452,2.821),(454,3.511),(455,2.189),(474,1.317))
        col=bpy.data.collections.new('Local reflection • '+str(j))
        for ob in parent.children_recursive:
            if ob.type in ('MESH','CURVE'):col.objects.link(ob)
        strip.light_linking.receiver_collection=col;cap.light_linking.receiver_collection=col
        kicker=area('Inner crescent',(.417*side+.059,.461,.026),(.073*side,0.,-.043),3.1,.21,.431,pt)
        kicker.light_linking.receiver_collection=col
        power(kicker,(446,.04),(453,.113),(455,9.316 if j!=3 else .141),(472,10.419 if j!=3 else .179))
    # Oncoming highlights track the balls, with no image maps.
    edge=area('Studio rim',(-.291,-1.047,1.961),(-.391,-2.764,.53),46.,2.836,.273)
    power(edge,(446,14.7),(453,24.8),(455,79.),(467,87.),(474,91.))
    tube=area('Key edge',(.467,-1.176,.686),(-.291,-2.376,.454),68.,.537,1.367)
    power(tube,(446,.971),(454,2.877),(455,47.72),(474,79.1))
    high=area('Upper bounce',(.344,-2.756,2.238),(.162,-2.614,.333),33.,1.661,.522)
    power(high,(446,7.82),(454,11.41),(455,27.),(468,29.),(474,32.))
    area('Wall nick',(-.379,-1.932,-.326),(-.219,-.483,-.713),1.53,2.116,.17)
    area('Warm metal',(1.487,.331,2.484),(-.47,-1.464,.146),5.38,.38,2.364)
    area('Roof shimmer',(-.369,-.683,.511),(-.209,.072,-.319),3.271,1.333,.267)
    # A grazing practical over the broken edges of the parapet.
    edge0=area('Cornice edge',(-.912,-.913,-.197),(.107,-.561,-.464),1.49,.773,.071)
    power(edge0,(446,.036),(454,.157),(455,2.11),(463,3.447),(474,5.381))
    for j in (0,1,2):
        lgt=area('Cable lamp • rim',(-1.816+j*2.116,-1.88,.774),(-1.717+j*2.116,-2.816,-.673),2.48,.21,.037)
        power(lgt,(446,2.24),(454,2.12),(455,3.49),(474,4.71))
    skywire=area('Cable glint',(-.559,-2.112,1.639),(.181,-1.731,.369),27.,.819,.072)
    power(skywire,(446,.317),(453,1.341),(455,24.),(474,27.))
    custom(s,'exposure',(446,-1.425),(454,-1.161),(455,-.348),(461,-.359),(474,-.376))
    board('Sky','sky',.744,.712,near=7.012,fall=6.37,cold=.046,hot=.264,amount=[(446,.332),(454,.494),(461,.71),(474,.803)],use_coverage=1,edge=.00183,seed=793,speed=.17,spread=.182)
    fx('Mist','vapor',(1.776,.902,-.661),w=4.917,h=2.349,seed=193,spread=.283,speed=.25,amount=[(446,.049),(453,.067),(462,.113),(474,.12)])
    fx('Window glow','vapor',(0,-.251,.01),w=.842,h=.661,seed=33,spread=.082,amount=[(454,.003),(455,.269),(458,.413),(463,.149),(469,.337),(474,.394)])
    fx('NYC diffusion','halation',(0,-.053,.015),n,width=.094,amount=[(446,.004),(454,.011),(455,.239),(456,.311),(458,.213),(462,.074),(469,.192),(474,.246)])
    fx('Fill behind','vapor',(.853,-2.976,.025),w=2.453,h=1.231,seed=6,spread=.223,white=.553,occlusion=.571,amount=[(446,.013),(454,.021),(455,.039),(474,.116)])
    for j in [0,1,2]:
        fx('After-image','shred',(0,0,.18),balls[j],w=.673,h=.201,seed=311+j*67,amount=[(446,.66 if j!=1 else .0),(452,.817 if j!=1 else .0),(455,.366 if j!=1 else .0),(459,.0)])
        fx('Frame tear','ripple',(0.,0,.193),balls[j],w=.478,h=.133,seed=217+j*31,amount=[(446,.576),(450,.741),(453,.911),(455,0.)])
    board('Haze glass','diffusion',.5,.5,radius=.00157,soft=.426,halo=.167,flare=.097,amount=[(446,1.137),(454,1.036),(455,.773),(474,.822)])
    s['streaks']=.27
    mark(446,'Dark');mark(452,'Ghost');mark(455,'NYC');mark(463,'Flight')
    finish(frame=462)

def garland():
    """Place the lamps at their focus distances. Their wire geometry drifts with the camera."""
    emit('Cable key',.427,.326)
    for j,(u,v,d,r) in enumerate([(.558,.747,4.421,.198),(.791,.823,5.734,.159),(1.037,.838,4.681,.199),(.369,.874,2.891,.139)]):
        pt=in_view(u,v,d)
        root=hanging_lamp(pt,r,n='Street shade %02d'%j)
        z=pt.z+r*.942
        c1=V((pt.x,pt.y,z))
        A=c1+V((-4.241,-.038,.316+j*.163))
        B=c1+V((4.241,.039,.037-j*.093))
        curve('Festoon lead',[(A.lerp(B,t/50).x,A.lerp(B,t/50).y,z+((t-25)/25)**2*.121-(t-25)*(.0041+.0048*j)) for t in range(51)],.0047,'Ball trim')
    A=in_view(-.19,.176,5.087)
    B=in_view(1.174,.45,5.237)
    cord('Sky filament',A,B,.021,.00282,'Chrome')
    line=sag(A,B,.021,0.,42)
    t=curve('Cable catchlight',line[14:30],.00256,'Cable key')
    power('Cable key',(446,.03),(454,.086),(455,7.611),(462,9.237),(474,8.631))
    A=in_view(-.041,.392,5.386)
    B=in_view(.464,.627,5.116)
    cord('Thread',A,B,.019,.00217,'Chrome')
    curve('Lower cable glint',sag(A,B,.019,0.,42)[26:41],.00231,'Cable key')

def stadium_materials():
    mat('Flood rear',.094,.784,.274,.102,21,grain=.68)
    mat('Glass rim',.222,.728,.245,.073,29,grain=.492)
    mat('Dust',.262,.34,.316,.187,52,grain=.819)
    mat('Net',.329,.01,.754,.038,101,grain=.247)
    mat('Off reflector',.024,.41,.411,.039,23,grain=.423)
    emit('Border',.112,.489,.413)
    emit('Net fiber',.067,.233,.419)
    emit('Scratch',.068,.162,.299)
    mat('Plexi',.03,.439,.215,.0098,39,grain=.318)
    m=material('Plexi');tree=m.node_tree;add=tree.nodes.new;con=tree.links.new
    tr=add('ShaderNodeBsdfTransparent');tr.location=(-28,437);tr.inputs[0].default_value=rgb(.978)
    mixnode=add('ShaderNodeMixShader');mixnode.location=(177,247);mixnode.inputs[0].default_value=.231
    con(tr.outputs[0],mixnode.inputs[1]);con(bsdf(m).outputs[0],mixnode.inputs[2])
    out=next(a for a in tree.nodes if a.type=='OUTPUT_MATERIAL');out.location=(465,128)
    con(mixnode.outputs[0],out.inputs[0])
    power('Border',(475,.002),(479,.023),(480,.028),(481,.531),(485,.933),(492,.674),(497,.691),(516,.527))
    power('Scratch',(475,.0),(481,.16),(488,.086),(496,.114),(516,.082))
    power('Net fiber',(475,.012),(484,.194),(494,.136),(516,.151))
def backboard():
    a=group('Basket    /   篮架与网袋')
    # The basket is mounted on a real transparent, double-rimmed backboard.
    pole('Galvanized post',(0,.68,-2.162),5.978,.115,a,'Flood rear')
    for j in [-1,1]:
        rod('Vertical hook',(.576*j,.161,2.992),(.576*j,.167,3.877),.03,STEEL,18,a)
        for z in [3.016,3.854]:
            rod('V support',(0,.68,3.136),(.576*j,.167,z),.025,IRON,18,a)
            cyl('Bolt',(.576*j,-.071,z),.017,.054,'Glass rim',8,a,(90,0,0))
    for i in [-1,1]:
        for j in [-1,1]:
            x=.811*j;z=3.477+.463*i
            box('Clip',(x,.015,z),(.107,.123,.106),IRON,.012,a)
    box('Glass',(0,0,3.476),(1.852,.034,1.069),'Plexi',.009,a)
    rim('Frame',(0,-.007,3.476),1.899,1.111,.014,.031,STEEL,a)
    for x,z,w,h in [(0,3.997,1.858,.069),(0,2.951,1.858,.068),(-.907,3.475,.064,1.102),(.907,3.475,.064,1.102),
                    (0,3.574,.647,.046),(0,3.129,.647,.045),(-.302,3.356,.041,.448),(.302,3.356,.041,.448)]:
        box('White enamel stripe',(x,-.029,z),(w,.007,h),'Border',.001,a)
    # Thin surface abrasions. Independent curves organized under a parent.
    scuff=group('Hairline marks  /  有机玻璃划痕',(0,-.020,3.482),p=a)
    rng=random.Random(1976)
    for j in range(151):
        x=rng.uniform(-.82,.768);z=rng.uniform(-.446,.379)
        rng2=min(.281,rng.uniform(.031,.197))
        phi=rng.uniform(-2.57,2.6)
        dx=cos(phi)*rng2;dz=sin(phi)*rng2
        curve('Etch',[(x,0,z),(x+.72*dx,0,z+.75*dz),(bound(x+dx,-.882,.885),0,bound(z+dz,-.476,.446))],rng.uniform(.00033,.00187),'Scratch',scuff,res=0)
    box('Rim foot',(0,-.101,3.016),(.28,.132,.166),IRON,.014,a)
    box('Spring',(0,-.239,3.072),(.217,.207,.053),STEEL,.006,a)
    for j in [-1,1]:
        beam('Angle bracket',(j*.116,-.139,2.966),(j*.186,-.402,3.051),.029,.031,STEEL,.003,a)
    net=group('Hoop    /   篮圈和篮网',(0,-.565,3.076),p=a)
    torus('Hoop',(0,0,0),.322,.023,'Glass rim',88,net,s=14)
    torus('Wire',(0,0,-.027),.322,.004,ALLOY,64,net,s=7)
    for j in range(12):
        theta=TAU*j/12
        hook=torus('Hook',(.32*cos(theta),.32*sin(theta),-.028),.017,.004,STEEL,14,net,(90,0,theta*180/pi),6)
        for direction in [-1,1]:
            knots=[]
            for k in range(8):
                q=theta+direction*k*pi/12
                r=.319-.132*smooth(0.,6.,k)
                r+=sin(k*pi/2)*.012+sin(3*q+k*.914)*.005
                z=-.04-k*.082+.011*sin(q*4.+k*.31)
                knots.append((r*cos(q)-.016*k/7,r*sin(q),z))
            curve('String',knots,.0043,'Net fiber',net,res=2,soft=True)
            if direction>0:
                for c in knots[1:-1]:ball('Knot',c,.0077,'Net',10,net)
            q=theta+direction*pi/12
            curve('Knot loop',[knots[5],(.178*cos(q),.178*sin(q),-.647),(.142*cos(theta),.142*sin(theta),-.719),knots[-1]],.0035,'Net fiber',net,res=1,soft=True)
    return a
def stadium_lamp(p,pos,material_name='Off reflector',size=1.,n='Projector'):
    g=group(n,pos,p=p)
    g.scale=v3(size)
    lathe('Cowl',(0,0,0),[(.053,-.237),(.094,-.209),(.142,-.151),(.169,-.061),(.171,.051),(.178,.061),(.179,.091),(.17,.106),(.151,.106),(.148,.073)],
           'Flood rear',48,g,(90,0,0),seal=False)
    cyl('Heat sink',(0,.198,0),.101,.108,ALLOY,32,g,(90,0,0),b=.007)
    for j in range(4):torus('Fin',(0,.169+j*.021,0),.108,.013,IRON,28,g,(90,0,0),s=7)
    torus('Seal',(0,-.106,0),.162,.011,'Glass rim',48,g,(90,0,0),s=9)
    cyl('Face',(0,-.082,0),.151,.021,material_name,48,g,(90,0,0),.004)
    for side in [-1,1]:
        z=.155*side
        cyl('Socket',(z,.032,0),.039,.059,STEEL,20,g,(0,90,0),.004)
        cyl('Bolt',(z*1.16,.031,0),.024,.02,ALLOY,6,g,(0,90,0))
        box('Side yoke',(z*1.196,.143,0),(.021,.271,.052),ALLOY,.004,g)
    box('U yoke',(0,.283,0),(.393,.039,.054),IRON,.005,g)
    return g
def stadium():
    section('02    ·    后置投射灯组')
    tower=group('Rear tower   /   后排')
    pole('Tower centre',(0,1.124,-1.46),6.814,.108,tower,'Flood rear')
    for u in [-1,1]:
        rod('Paired rail',(.517*u,.98,3.91),(.517*u,.98,5.409),.021,STEEL,14,tower)
    for i,z in enumerate([5.232,4.882,4.349,3.999]):
        m='Flood back %02d'%i
        emit(m,.001,.451,.347)
        power(m,(475,0.),(480,0.),(481,5.9-i*.39),(485,5.7),(497,6.52),(504,4.87),(516,5.614))
        box('Lamp rail',(0,.834,z),(1.225,.087,.039),IRON,.009,tower)
        rod('Mount',(0,.804,z),(0,1.153,z),.041,ALLOY,16,tower)
        for j in range(3):stadium_lamp(tower,((j-1)*.384,.571,z),m,.953)
    section('03    ·    可转灯翼')
    for side in [-1,1]:
        for rail in range(2):
            x=(1.442+.429*rail)*side
            p=group('Light wing   %d     %d'%(side,rail),(x,-.163-rail*.428,0.))
            pole('Post',(0,.233,-1.393),6.497,.068,p,'Flood rear')
            for j in [-1,1]:
                rod('Rib',(j*.496,.264,3.323),(j*.496,.264,5.298),.013,ALLOY,12,p)
            m='Flood wing %d.%d'%(side,rail)
            emit(m,.001,.518,.311)
            onset=483+2*rail
            power(m,(475,0.),(onset-.416,0.),(onset,3.811),(490,5.739),(496,4.896),(500,3.371),(509,6.219),(516,5.7))
            for k,z in enumerate([5.144,4.728,3.967,3.546]):
                g=group('Gimbal %d'%k,(0,0,z),(0,-side*(32. if k<2 else 13.6),0),p)
                box('Lamp rail',(0,.251,0),(1.184,.052,.077),ALLOY,.005,g)
                for j in range(3):
                    lamp=stadium_lamp(g,((j-1)*.381,0,0),m,.947)
                    phase=.277*(j+rail)+.193*k
                    rotate(lamp,(475,(47,0,side*19)),(481,(33,0,side*5)),(483+phase,(3,0,0)),
                          (486+phase,(0,0,-12*side)),(490+phase,(-16.,0,-10*side)),(494+phase,(-6,0,-11*side)),(496+phase,(4,0,-4*side)),
                          (503,(1.,0,-6*side)),(509,(-8,0,7*side)),(516,(-4.,0,3*side)))
                if k<2:
                    fx('Light bleed','ripple',(0,-.079,0),g,w=.684,h=.324,seed=31+rail+k+side,amount=[(485,.0),(490,.163),(494,.197),(499,0.),(506,.097),(513,.149)])
            if G.lo==475:
                p.rotation_euler.z=rad(-side*(52.75+rail*4.2))
                p.location.x=side*(1.264+.416*rail)
                p.location.z=-.319+.08*rail
            else:
                p.rotation_euler.z=rad(-side*30.47)
                p.location=(side*(2.011+.714*rail),.736-rail*.791,-.368)
                if side<0:
                    p.location.x=-15.861-rail*1.163
                    power(m,(496,.0),(500,0.),(509,0.),(516,0.))
    point('Backboard spill',(0,.007,4.714),12.,.273)
    return tower

def stadium_env(mode):
    s=G.scene
    s['exposure']=-.647;s['glare']=1.154;s['contrast']=1.117;s['vignette']=.382;s['grain']=.897;s['streaks']=.584
    s.cycles.adaptive_threshold=.049;s.cycles.adaptive_min_samples=8
    s.render.motion_blur_shutter=.36
    section('01    ·    篮架')
    stadium_materials();pebble()
    emit('Idle reflector',.01,.18)
    backboard();stadium()
    section('04    ·    铁丝围栏和架空电缆')
    mat('Arena wall',.036,.218,.534,.295,12,grain=.98)
    box('Stand back',(0,5.37,3.183),(29.,.278,14.1),'Arena wall',.017)
    for x in [-6.,-3.27,-2.014,2.456,3.622,5.624]:
        cyl('Drainpipe',(x,5.097,3.96),.081,14.63,BLACK,20)
        for j in range(9):cyl('Hose clamp',(x,5.097,j*.987),.091,.071,ALLOY,20)
    for i in range(2):
        center=group('Access ladder',((2*i-1)*2.873,4.986,0.))
        for k in [-1,1]:rod('Upright',(k*.266,0,-.716),(k*.266,0,7.831),.019,ALLOY,12,center)
        for j in range(31):rod('Rung',(-.258,0,j*.255),(.258,0,j*.255),.016,ALLOY,12,center)
    for j in range(5):cord('Utility',(-9.817,1.221,4.113+j*.207),(5.716,3.274,1.341+j*.159),.826+j*.027,.006 if j!=2 else .009,STEEL)
    for j in [-1,1]:
        x=j*4.171
        rod('Chainlink support',(x,2.26,-.348),(x,2.26,6.093),.035,ALLOY,16)
    for j in range(66):
        x=-9.566+j*.171
        for k in [-1,1]:rod('Link',(x,3.873,5.893),(x+2.*k,3.873,7.893),.002,ALLOY,6)
    # Real lamp banks light the screen; strips supply a restrained grazing edge on the ball.
    key1=area('Wall rake',(-3.762,3.413,5.318),(-2.163,4.901,3.041),34.,2.135,.737)
    edge=area('Court rim',(-.176,.172,5.369),(.113,-1.626,3.432),148.,1.837,.215)
    top=area('Silver bar',(-2.29,-1.717,4.771),(.381,-.123,3.064),46.2,.15,2.181)
    area('Floor skim',(1.361,2.158,.696),(2.213,-.613,3.121),26.,.719,.814)
    area('Pole catch',(2.673,1.761,4.011),(.417,-.229,2.643),31.7,.617,.073)
    if mode==12:
        custom(s,'exposure',(475,-1.385),(480,-1.227),(481,-.717),(488,-.945),(496,-.834))
        power(edge,(475,2.027),(480,3.373),(481,121.),(494,112.))
        power(top,(475,.337),(480,2.383),(481,34.),(494,26.))
    board('Light scatter','diffusion',.5,.5,radius=.00206 if mode==12 else .00153,soft=.61 if mode==12 else .457,halo=.302,flare=.641,width=.259,amount=[(475,1.064),(482,.431),(490,.606),(496,.839),(501,.611),(516,.571)])
    board('Hanging dust','sky',.457,.563,near=13.918 if mode==12 else 16.057,fall=5.991,hot=.137,cold=.026,spread=.237,speed=.464,bokeh=.00117,amount=.537)
    fx('Dust in the lights','vapor',(.341,1.844,3.741),w=6.273,h=3.247,seed=235,spread=.296,amount=[(475,.084),(480,.089),(481,.117),(496,.079),(516,.067)],white=.781)
    if mode==13:
        area('Near edge',(.311,-4.134,4.172),(-3.271,-3.866,2.782),28.,.931,.144)
        area('Ball slash',(-3.041,-1.079,5.081),(-2.991,-2.877,3.352),49.,.314,1.283)
        spotlight=area('Height',(-1.004,-1.992,4.484),(-.438,-.727,3.471),18.,1.002,.593)
    return s
def arena():
    s=rig('12  •  篮架追光／正面',475,496,41,.0027)
    stadium_env(12)
    section('05    ·    聚焦与投射')
    ball0=group('Airborne  /  篮球控制')
    skin=basketball('Ball',r=.244,p=ball0)
    rotate(skin,(475,(-22,0,-17)),(483,(11,6,2)),(496,(32,13,0)))
    # Narrow downward-facing projector under the ball.
    shell=lathe('Aperture',(0,0,-.239),[(.015,-.008),(.033,-.006),(.045,.007),(.029,.012)],IRON,32,ball0)
    cyl('Lamp',(0,0,-.249),.012,.006,'White',18,ball0)
    cone=fx('Pin spot','shaft',(0,0,-.251),ball0,b_x=0.,b_y=0.,b_z=0.,radius=.018,reach=2.486,slope=.29,seed=61,soft=.745,
            amount=[(475,.036),(480,.091),(481,.577),(486,.609),(492,.642),(496,.736)])
    cone['link_to']=group('Aperture target',(0,0,-2.8),p=ball0)
    outline=fx('Ball tracking','hoop',(0,-.221,0),ball0,amount=[(475,0.),(477,0.),(478,.831),(482,.774),(490,.812),(496,.718)],width=.086,label='BBALL_NYC')
    for f,span,dist,focus,ratio,z,ap in [(475,9.401,12.61,2.623,.53,5.442,.261),(478,9.258,12.814,4.344,.553,5.462,.196),(481,9.235,12.924,10.343,.564,5.713,.467),(485,9.227,13.274,12.02,.604,5.964,.517),(491,8.928,13.412,13.356,.635,6.849,.521),(496,8.847,13.363,13.586,.662,7.53,.534)]:
        cam=camera(.367,-4.78,span,.497,.506,(0,0,3.49),dist=dist,frame=f,aperture=ap)
        cam.data.dof.focus_distance=focus
        cam.data.dof.keyframe_insert(data_path='focus_distance',frame=local(f))
        cam.data.dof.keyframe_insert(data_path='aperture_fstop',frame=local(f))
        loc(ball0,(f,tuple(in_view(.498+.004*sin(.224*f),ratio,z))))
        if f==478:
            emit('Tracking hardware',.168,.42,.27)
            section('06    ·    近景灯与轨道')
            for sign in [-1,1]:
                p=group('Near lighting rig',in_view(.5+sign*.519,.393,3.233),rot=(0,0,-sign*41.))
                for i in [-1,0,1]:
                    v=stadium_lamp(p,(i*.592,0.,0.),'Off reflector',1.661)
                    v.rotation_euler.x=rad(47)
                box('Carrier',(0,.364,-.286),(1.522,.195,.114),ALLOY,.01,p)
                box('Carrier edge',(0,.252,-.232),(1.612,.023,.046),'Tracking hardware',.003,p)
                area('Lamp housing trim',(-sign*.59,.027,.817),(0,.248,.0),1.27,.417,.084,p)
                area('Knife',(-sign*.347,-.476,.143),(0,.022,.0),.216,.121,.14,p)
                direction=cam.rotation_euler.to_matrix()@V((sign,0.,0.))
                center=p.location.copy()
                loc(p,(475,center-direction*.039),(481,center+direction*.083),(485,center+direction*.387),(491,center+direction*.716),(496,center+direction*.834))
    beside=area('Close fixture rims',(.131,-9.717,3.977),(.571,-9.056,3.282),11.,1.039,.094)
    power(beside,(475,6.),(480,6.42),(484,3.),(487,.45))
    area('Ball fill',(-.386,-7.889,3.311),(.0,-5.296,2.081),1.,.519,.217)
    area('Graphite dome',(-.391,-6.426,5.521),(0,-6.117,3.319),4.11,.567,.071)
    for f,t in [(475,'Rack focus'),(478,'Acquire'),(481,'Ignition'),(484,'Bank A'),(486,'Bank B'),(494,'Approach')]:mark(f,t)
    finish(frame=486)
def side_court():
    s=rig('13  •  篮架追光／掠镜',497,516,39,.0028)
    stadium_env(13)
    s['glare']=1.176;s['vignette']=.365;s['exposure']=-.855
    for f,ya,el,w,dist,u,v in [(497,-39.71,-10.836,9.01,12.412,.43,.529),(505,-36.68,-12.029,8.949,12.174,.422,.526),(516,-32.642,-11.386,8.839,11.941,.411,.513)]:
        camera(ya,el,w,u,v,(0,0,3.477),dist=dist,frame=f,aperture=.643)
        if f==497:
            section('05    ·    移动前景灯组')
            pos=in_view(.936,.578,3.623)
            mast=group('Slide in',pos,(0,0,-44.))
            rotate(mast,(497,(11,22,-32.)),(506,(-7.,8,-38)),(516,(9.,-14,-33.)))
            for z in [-.507,.01,.52]:
                box('Bar',(0,.422,z),(1.74,.137,.102),IRON,.007,mast)
                for i in [-1,0,1]:
                    q=stadium_lamp(mast,(i*.861,0.,z*1.3),'Off reflector',2.178)
                    rotate(q,(497,(-37,0,2.3)),(506,(-28,0,-5)),(516,(-1,0,-11)))
            rod('Carrier',(.141,.447,-2.414),(.141,.447,1.883),.078,IRON,18,mast)
            area('Flank on sliding rig',(.699,-1.457,.884),(.091,-.171,.217),2.77,.731,.063,mast)
            area('Sliding rig upper slit',(-.867,-.357,.973),(-.191,-.116,.111),1.18,.131,.716,mast)
            direction=G.view[-3]
            loc(mast,(497,pos))
            section('06    ·    篮球与轨迹')
            ballA=basketball('Challenge  1',in_view(.063,.501,8.618),.254)
            ballB=basketball('Challenge  2',in_view(.143,.56,9.412),.249)
            ballC=basketball('Strike',r=.268)
            for j,o in enumerate([ballA,ballB,ballC]):
                rotate(o,(497,(j*28+13,-11,7+j*64)),(516,(j*28+27,-41+j*27,64+j*23)))
            # Two overhead industrial cables and lamps crossing at distinct depths.
            for j in range(2):
                u=.107+.113*j;v=.851-.118*j;d=8.579+j*2.116
                light=hanging_lamp(in_view(u,v,d),.106+.029*j)
                q=light.location+V((0,0,.121+j*.023))
                for k in range(1+2*j):
                    cord('Suspension',q+V((-5.,0.,1.03+.037*k)),q+V((5.,0.,-.357+.037*k)),.319,.006,ALLOY)
                if j:
                    cone=fx('Spill','shaft',(0,0,-.068),light,b_x=0.,b_y=0.,b_z=0.,radius=.058,reach=1.655,slope=.51,amount=.147,seed=18,soft=.64)
                    cone['link_to']=group('Ground',(0,0,-2.02),p=light)
            fx('Lower dust','vapor',in_view(.137,.856,10.43),w=1.604,h=1.182,seed=41,spread=.262,white=.677,amount=.374)
            # Upper left parapet below the lamp.
            top=rooftop()
            top.location=in_view(.0,.898,10.671)
            top.scale=(.227,.316,.48)
        if f!=497:
            tx,ty=(1.008,.511) if f==505 else (1.065,.712)
            loc(mast,(f,tuple(in_view(tx,ty,3.59))))
        xx={497:-.336,505:-.082,516:.277}[f]
        loc(ballC,(f,(xx,-.571,3.389-.012*sin(f*.71)+.057*smooth(503,515,f))))
    for j,o in enumerate([ballA,ballB]):
        pivot=group('Floating specular   /   %d'%j)
        pivot.constraints.new('COPY_LOCATION').target=o
        area('High rim',(-.193,.346,.219),(0,0,0),13.57,.641,.083,pivot)
        area('Leather sheen',(-.446,-.173,-.027),(0,0,0),2.373,.056,.674,pivot)
        area('Ball glint',(.442,.654,.746),(0,0,0),7.521,.822,.099,o)
        area('Left catch',(-.922,.218,.362),(0,0,0),4.21,.098,.756,o)
    area('Rear light catch',(1.138,.263,3.916),(.271,-.536,3.687),28.,.612,.087)
    fill=area('Ball face edge',(-.827,-1.368,4.152),(-.027,-.527,3.573),24.,.481,.392)
    power(fill,(497,34.7),(501,22.4),(506,26.7),(516,18.41))
    for q in [ballA,ballB]:
        loc(q,(497,tuple(q.location)),(516,tuple(q.location+V((-.481,.094,-.056)))))
    one=fx('Ball 1','monitor',(0,-.024,0),ballA,label='BBALL',ink=1,width=.034,bar=29,amount=.953)
    two=fx('Ball 2','monitor',(0,-.019,0),ballB,ink=1,width=.028,amount=[(500,0.),(504,.611),(516,.737)])
    pin=group('Trajectory axis    /    去旋转')
    pin.constraints.new('COPY_LOCATION').target=ballC
    end=fx('Trajectory','monitor',(0.,0.,.493),pin,ink=2,width=.031,label='_BBALL\nVRLD',above=1,seed=242,amount=.94)
    spot0=fx('Lamp coordinate','monitor',(0,0,.113),light,width=.027,ink=1,amount=[(499,0.),(508,.654)])
    spotcol=area('Lamp cut',(-.168,.041,.36),(.0,0.,.0),3.14,.474,.073,light)
    fx('Lamp pool','vapor',(.0,-.19,-.578),light,w=1.16,h=.856,seed=863,spread=.237,amount=.243,white=.622)
    for src in [one,two,spot0]:
        link=fx('Triangulate','route',src.location,src.parent,b_x=0.,b_y=0.,b_z=0.,ink=2,
                amount=[(499,.0),(505,.918)],travel=[(499,0.),(506,1.)])
        link['link_to']=end
    for f,t in [(497,'Side'),(501,'Lock'),(507,'Ring'),(514,'Rotate')]:mark(f,t)
    finish(frame=508)
