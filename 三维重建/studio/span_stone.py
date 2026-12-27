"""03    •    Battered masonry, returned buttresses and the river plinth.
Dimensions use the pitch of the suspension rods as a one-metre modelling unit.
Each piece of ashlar is a separate, selectable object. Dressing profiles are linked.
"""
from span_motion import *

BED=.1286
STONE='Ashlar  |  dressed granite'
JOINT='Ashlar  |  recessed joint'
CEMENT='Shoe  |  weathered concrete'
DAMP='Shoe  |  slate cornice'
PIER2='Pier B  |  middle stone'
PIER3='Pier C  |  distant stone'

def limestone(n,v,grain,rough,bump,sc,scatter):
    m=mat(n,v,.024,rough,bump,sc,grain=grain)
    g=m.node_tree;link=g.links.new
    bs=bsdf(m)
    orig=bs.inputs['Base Color'].links[0].from_socket
    # Variation per stone, independent of the oscillator on its local face.
    info=g.nodes.new('ShaderNodeObjectInfo');info.location=(-904,835)
    mult=g.nodes.new('ShaderNodeMapRange');mult.location=(-664,811)
    mult.inputs['To Min'].default_value=1.-scatter
    mult.inputs['To Max'].default_value=1.+scatter
    link(info.outputs['Random'],mult.inputs[0])
    mul=g.nodes.new('ShaderNodeVectorMath');mul.operation='SCALE';mul.location=(-190,743)
    link(orig,mul.inputs[0]);link(mult.outputs[0],mul.inputs['Scale'])
    link(mul.outputs[0],bs.inputs['Base Color'])
    if n in (STONE,PIER2):
        # The quarry bed varies per block, even across instanced dressing profiles.
        stone=next(u for u in g.nodes if u.type=='TEX_NOISE')
        stone.noise_dimensions='4D'
        u=g.nodes.new('ShaderNodeMath');u.operation='MULTIPLY';u.location=(-1146,-145)
        u.inputs[1].default_value=41.218
        link(info.outputs['Random'],u.inputs[0]);link(u.outputs[0],stone.inputs['W'])
        stone.inputs['Roughness'].default_value=.647
        stone.inputs['Distortion'].default_value=.173
        grad=next(u for u in g.nodes if u.type=='VALTORGB').color_ramp
        grad.elements[0].position=.317
        grad.elements[1].position=.673
    return m

def minerals():
    limestone(STONE,.232,.826,.768,.557,10.283,.403)
    limestone(PIER2,.173,.796,.799,.564,9.937,.426)
    limestone(PIER3,.126,.718,.786,.351,14.617,.292)
    mat('Ashlar  |  weathered end',.067,.005,.902,.1143,12.,grain=.38)
    mat(JOINT,.017,.035,.887,.11,12.,grain=.573)
    mat(CEMENT,.161,.037,.798,.22,3.627,grain=.482)
    mat(DAMP,.132,.202,.472,.196,6.13,grain=.594)
    mat('Spall | core',.059,.034,.886,.227,9.194,grain=.968)
    mat('Spall | crown',.362,.144,.682,.34,9.736,grain=.848)
    mat('Ledge | dipped',.012,.12,.74,.093,5.218,grain=.57)
    mat('Ledge | arris',.204,.43,.398,.201,7.47,grain=.48)
    limestone('Ledge | wet flecks',.164,.65,.422,.447,11.69,.348)

def profile(m,variant):
    """Sections cut in the arrises, with individual rolled or worn corners."""
    key=('span block',m,variant)
    if key not in G.mesh:
        rand=random.Random(9341+variant)
        w,d,h=.303,.156,BED
        shape=[(-.5,-.366),(-.456,-.5),(-.25,-.5),(.128,-.5),(.44,-.5),(.5,-.393),(.5,.5),(-.5,.5)]
        co=[];faces=[];n=len(shape)
        chipped=rand.randrange(0,5);p=rand.uniform(.006,.032)
        for k,(z,shrink) in enumerate([(-.5,.012),(-.405,.001),(.412,0),(.5,.012)]):
            for j,(x,y) in enumerate(shape):
                wear=rand.uniform(-.0096,.0096)
                dz=rand.uniform(-.0078,.0077)
                if j==chipped and k in (1,2,3):
                    wear+=rand.uniform(.002,.019)
                    if k==3:dz-=p
                co.append(((w-2*shrink)*x+rand.uniform(-.002,.002),(d-2*shrink)*y+wear,h*z+dz))
            if k:
                for j in range(n):
                    idx=(k-1)*n+j;nxt=(k-1)*n+(j+1)%n
                    faces.append((idx,nxt,nxt+n,idx+n))
        faces+=[tuple(reversed(range(n))),tuple(range(3*n,4*n))]
        G.mesh[key]=meshdata('Dressed %02d'%variant,co,faces,m)
        if m in (STONE,PIER2):
            # Short returns on the bedding faces accumulate dark, damp mortar.
            data=G.mesh[key];data.materials.append(material('Ashlar  |  weathered end'))
            for i in range(3):
                for j in (5,7):data.polygons[i*n+j].material_index=1
    return G.mesh[key]

def run(p,rng,row,axis,t0,t1,out,z,h,m,depth=.15,width=.252,interval=.0254,wobble=.0253,tag='Block'):
    """Return a course around a wall. Positive perimeter orientation has the wall on the left."""
    if t1-t0<.038:return
    yaw=axis*90
    a,b=round(cos(rad(yaw))),round(sin(rad(yaw)))
    cuts=[];t=t0;first=True
    while t1-t>.083:
        span=width*rng.uniform(.679,1.369)
        if first and (row+axis)%2:span*=.59
        if t1-(t+span)<.118:span=t1-t
        cuts.append((t,span))
        t+=span;first=False
    for k,(t,w) in enumerate(cuts):
        size=w-interval*rng.uniform(.571,1.544)
        normal=out+depth*.5+rng.uniform(-wobble,wobble)
        mid=t+w*.5
        obj=create('%s %02d.%02d'%(tag,row,k),profile(m,rng.randrange(42)),
            (a*mid-b*normal,b*mid+a*normal,z+rng.uniform(-.0059,.0059)),
            (rng.uniform(-2.42,2.42),rng.uniform(-2.65,2.65),yaw+rng.uniform(-1.25,1.25)),p)
        obj.scale=(size/.303,depth/.156,(h-rng.uniform(.005,.0137))/BED)

def solid(p,n,x0,x1,y0,y1,z0,z1,m=JOINT,bev=.009):
    return box(n,((x0+x1)*.5,(y0+y1)*.5,(z0+z1)*.5),(x1-x0,y1-y0,z1-z0),m,bev,p)

def recess(m,parent,x,y,r):
    """Cavity grime collects mainly along the re-entrant corner under the projecting rib."""
    m=material(m)
    t=m.node_tree;link=t.links.new
    bs=bsdf(m);original=bs.inputs['Base Color'].links[0].from_socket
    ref=t.nodes.new('ShaderNodeTexCoord');ref.location=(-1342,1116);ref.object=parent
    flat=t.nodes.new('ShaderNodeVectorMath');flat.location=(-1128,1116);flat.operation='MULTIPLY'
    flat.inputs[1].default_value=(1.,1.,0.);link(ref.outputs['Object'],flat.inputs[0])
    edge=t.nodes.new('ShaderNodeVectorMath');edge.location=(-926,1116);edge.operation='DISTANCE'
    edge.inputs[1].default_value=(x,y,0.);link(flat.outputs[0],edge.inputs[0])
    a=t.nodes.new('ShaderNodeMapRange');a.location=(-697,1116);a.interpolation_type='SMOOTHSTEP'
    a.inputs[1].default_value=.021;a.inputs[2].default_value=r;a.inputs[3].default_value=.066
    link(edge.outputs['Value'],a.inputs[0])
    mul=t.nodes.new('ShaderNodeVectorMath');mul.operation='SCALE';mul.location=(65,761)
    link(original,mul.inputs[0]);link(a.outputs[0],mul.inputs['Scale'])
    link(mul.outputs[0],bs.inputs['Base Color'])

def ashlar_shell(p):
    recess(STONE,p,.595,-2.152,.233)
    recess(CEMENT,p,.638,-2.323,.22)
    rng=random.Random(81933)
    # Through shaft and projecting front rib. Width is the half-section.
    W=1.977;K=.591;N=.671;front=-2.15;back=-.372
    z=.508
    total=64
    top=z+total*BED
    main=group('Shaft   ·   主墩',p=p)
    rib=group('Spur   ·   中肋',p=p)
    solid(main,'Core of shaft',-W+.048,W-.048,front+.051,back-.05,z,top)
    solid(rib,'Central core',-K+.036,K-.036,front-N+.052,front+.058,z,top)
    for row in range(total):
        zz=z+(row+.5)*BED
        # Splayed foot, straight body, small upper batter.
        flare=bound((1.481-zz)/.928)**1.227
        w=W+.187*flare;f=front-.178*flare;b=back+.164*flare;c=K+.055*flare;bay=f-N-.046*flare
        if row<8:
            solid(main,'Battered bed %02d'%row,-w+.072,w-.072,f+.063,b-.069,zz-.066,zz+.066)
            solid(rib,'Rib core %02d'%row,-c+.049,c-.049,bay+.059,f+.149,zz-.066,zz+.066)
        # Alternate the corner bond. The material recedes slightly at the head joints.
        end=.14 if row%2 else 0.;side=.14-end
        run(main,rng,row,0,-w+end,-c+.03,f,zz,BED,STONE,tag='West ashlar')
        run(main,rng,row,0,c-.034,w-end,f,zz,BED,STONE,tag='East ashlar')
        run(main,rng,row,1,f+side,b-side,-w,zz,BED,STONE,tag='Return')
        run(main,rng,row,3,-b+side,-f-side,-w,zz,BED,STONE,tag='Outer return')
        run(main,rng,row,2,-w+end,w-end,-b,zz,BED,STONE,tag='Header')
        run(rib,rng,row,0,-c+end,c-end,bay,zz,BED,STONE,tag='Spur face')
        for j in (1,3):
            l,r=(bay+side,f+.01) if j==1 else (-f-.01,-bay-side)
            run(rib,rng,row,j,l,r,-c,zz,BED,STONE,tag='Spur return')
    # A narrow wet arris catches the moving backlight. It follows the batter.
    rim=emit('Arris | reflected filament',.064,.044,.213,.68)
    rim.cycles.emission_sampling='NONE'
    power(rim,(111,.003),(113,.032),(116,.167),(120,.62),(125,1.325),(130,1.233),(135,1.173),(137,.505),(138,.194),(139,.022))
    arris=[]
    for i in range(56):
        zz=.756+.141*i
        fl=bound((1.481-zz)/.928)**1.227
        arris.append((-W-.187*fl-.006+rng.uniform(-.0031,.0031),front-.178*fl-.006+rng.uniform(-.003,.003),zz))
    curve('West edge catch',arris,.00477,rim,main,res=2)
    # Small metal anchors by the arris light up in succession on the last beat.
    eye=emit('Arris | anchor reflections',.19,.164,.19,.886)
    eye.cycles.emission_sampling='NONE'
    power(eye,(111,.0),(116,.003),(125,.063),(133,.083),(136,.171),(138,.073),(139,2.73))
    for j,zz in enumerate((1.863,2.181,2.449,2.732)):
        cyl('Edge pin',(-W-.012,front-.019,zz),.0168,.076,JOINT,12,main,(90,0,0),.003)
        cyl('Reflecting pin',(-W-.014,front-.059,zz),.0128 if j%2 else .0196,.009,eye,14,main,(90,0,0),.001)
    return main,rib

def fracture(p,x,y,z,points,r=.015,seed=31):
    rng=random.Random(seed);q=[]
    for (a,b),(j,k) in zip(points[:-1],points[1:]):
        for i in range(5):
            q.append((x+mix(a,j,i/5)+rng.uniform(-.009,.009),y+rng.uniform(-.002,.004),z+mix(b,k,i/5)+rng.uniform(-.012,.012)))
    q.append((x+points[-1][0],y,z+points[-1][1]))
    o=curve('Concrete fault',q,r,'Spall | core',p,res=1)
    o2=curve('Delaminated lip',[(a,y+.002,c+r*.835) for a,b,c in q],r*.524,'Spall | crown',p,res=1)
    for i,k in enumerate(o.data.splines[0].points):
        g=sin((i+.2)*pi/len(q))**.79*rng.uniform(.65,1.21)
        k.radius=g;o2.data.splines[0].points[i].radius=g
def flake(p,xyz,rx,rz,rng):
    verts=[];faces=[]
    n=rng.randint(6,12)
    poly=[(j*TAU/n,rng.uniform(.59,1.3)) for j in range(n)]
    for k,t in enumerate([1.,.84,.31]):
        for a,r in poly:
            verts.append((rx*t*r*cos(a),(.009,-.016,-.035)[k]+rng.uniform(-.008,.01),rz*t*r*sin(a)))
        if k:
            for j in range(n):
                v=(k-1)*n+j;u=(k-1)*n+(j+1)%n
                faces.append((v,u,u+n,v+n))
    faces.append(tuple(range(2*n,3*n)))
    o=mesh('Peeled render',verts,faces,'Spall | core',p,xyz)
    o.data.materials.append(material('Spall | crown'))
    for f in o.data.polygons[n:]:f.material_index=1

def shoe(p):
    g=group('Shoe   ·   外扩混凝土脚',p=p)
    solid(g,'Facing slab',-2.153,2.153,-2.323,-.205,-.973,.512,CEMENT,.029)
    solid(g,'Spur foundation',-.638,.638,-3.033,-2.293,-.973,.512,CEMENT,.023)
    # Broken plaster and a cut in the weather face. Geometry shadows the stone below.
    fracture(g,.75,-2.328,-.029,[(0,.16),(.024,.107),(.095,.012),(.126,-.139),(.192,-.188),(.465,-.192),(.729,-.199),(.913,-.249),(1.021,-.324)],.036)
    fracture(g,.998,-2.326,-.181,[(0,0),(.056,-.043),(.074,-.148),(.113,-.22)],.011,216)
    fracture(g,-2.03,-2.325,.296,[(.04,0),(.064,-.18),(.037,-.361),(.053,-.527),(.194,-.401),(.267,-.339)],.011,65)
    rng=random.Random(63)
    for x,y,z,r,d in [(-.453,-3.031,.218,.052,.113),(.177,-3.031,.083,.111,.066),(.254,-3.031,.035,.071,.046),
        (-1.86,-2.321,.153,.147,.229),(-1.808,-2.321,-.011,.116,.143),(1.33,-2.324,.24,.072,.041),
        (1.65,-2.322,-.172,.087,.051),(-.013,-3.032,-.749,.063,.039),(1.49,-2.323,.365,.147,.036),(1.58,-2.324,.313,.041,.057),(1.299,-2.324,.255,.063,.04),(1.093,-2.326,.151,.041,.023)]:flake(g,(x,y-.002,z),r,d,rng)
    return g

def plinth(p):
    g=group('Ledge   ·   叠涩基座',p=p)
    rng=random.Random(5183)
    z=-.973
    for i,(w,a,b,h,c,m) in enumerate([(2.842,-2.706,.276,.061,.898,'Ledge | arris'),
                (2.814,-2.68,.251,.216,.883,DAMP),(2.703,-2.564,.141,.644,.793,CEMENT),
                (2.842,-2.716,.285,.064,.902,'Ledge | dipped'),(2.82,-2.7,.257,.247,.877,DAMP),
                (2.437,-2.426,.09,.214,.672,DAMP),(2.29,-2.295,-.09,5.454,.686,CEMENT)]):
        solid(g,'Abacus %02d'%i,-w,w,a,b,z-h,z,m,min(h*.186,.019))
        solid(g,'Spur step %02d'%i,-c,c,a-.738,a+.039,z-h,z,m,min(h*.191,.019))
        if i in (1,4):
            for k in range(2):
                zz=z-(k+.5)*h*.5
                for l,r in [(-w,-c),(c,w)]:run(g,rng,k,0,l,r,a-.034,zz,h*.5,m,width=.32,interval=.009,tag='Coping')
                run(g,rng,k,0,-c,c,a-.783,zz,h*.5,m,tag='Coping')
                run(g,rng,k,1,a,b,-w-.025,zz,h*.5,m,tag='West ledge')
        z-=h
    # Separate pitched stones on the shelf produce broken facet reflections.
    for i in range(6):
        for j in range(18):
            o=box('Coping tile',(-2.793+.122*i,-2.626+.157*j,-.976+rng.uniform(-.006,.008)),
                  (.121,.156,.035),'Ledge | wet flecks',.005,g,(rng.uniform(-8.,8.),rng.uniform(-7.,7.),rng.uniform(-2.3,2.3)),1)
    fracture(g,.827,-2.569,-1.275,[(0,0),(.033,-.137),(.126,-.311),(.29,-.433)],.023,241)
    fracture(g,1.791,-2.566,-1.257,[(0,0),(.134,-.22),(.472,-.248),(.601,-.399),(.703,-.441)],.021,507)
    return g

def secondary_shaft(p,label,l,r,a,b,m,seed,bed=.127,start=-1.842,high=8.644,face=True):
    rng=random.Random(seed)
    g=group(label,p=p)
    solid(g,'Recessed bedding',l+.045,r-.045,a+.043,b-.044,start,high,JOINT)
    for j in range(int((high-start)/bed)):
        z=start+bed*(j+.5)
        if face:run(g,rng,j,0,l,r,a,z,bed,m,width=.30,tag='Secondary ashlar')
        run(g,rng,j,1,a+.146,b,-r,z,bed,m,width=.322,tag='Pier turn')
        run(g,rng,j,3,-b,-a-.14,l,z,bed,m,width=.318,tag='Return face')
        run(g,rng,j,2,-r,l*(-1),-b,z,bed,m,width=.338,tag='Backing')
    return g

def piers():
    minerals()
    near=section('01    ·    近墩与基座   /   FOREGROUND')
    f=truck('Pier A   ·   近墩',NEAR)
    ashlar_shell(f);shoe(f);plinth(f)
    mid=section('02    ·    中墩错动   /   CENTRE')
    m=truck('Pier B1   ·   中墩西翼',MIDDLE)
    # The two returns slide behind each other at different depths.
    secondary_shaft(m,'Centre pilaster',0.,2.123,4.151,5.576,PIER2,4231)
    m2=truck('Pier B2   ·   中墩东翼',RETURN)
    b=secondary_shaft(m2,'Recessed eastern wing',-4.321,0,4.33,5.484,PIER2,92)
    # At the last beat the long section follows through from behind the central buttress.
    scale(b,*[(row[0],((row[RETURN]-row[MIDDLE]-2.036)/4.321,1.,1.)) for row in MOVE])
    loc(b,(111,(0,0,0)),(128,(0,0,0)),(133,(0,-.072,0)),(136,(0,-.113,0)),(139,(0,-.167,0)))
    far=section('03    ·    远墩   /   FAR')
    g=truck('Pier C   ·   远墩',FAR)
    secondary_shaft(g,'Back shaft',0.,4.122,9.94,11.732,PIER3,5719,start=-.031)
    secondary_shaft(g,'Back rib',1.281,2.764,9.62,10.12,PIER3,1201,start=-.03)
    solid(g,'Lower bearing',0.,4.122,9.94,11.713,-2.405,-.015,'Ledge | dipped',.014)
    solid(g,'Inset below the rib',1.284,2.755,9.645,10.125,-2.405,-.012,'Ledge | dipped',.014)
    return (near,f),(mid,m,m2),(far,g)
