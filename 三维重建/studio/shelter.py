"""Riverside stop • pressed metal, laminated glass, paper and surface waves.
The separate folds and all artwork can be replaced. No traced film frames.
"""
from rig import *
from city import *
from street import pavement,asphalt
import numpy as np

def paper(name,design,rough=.58,shine=.16,scale=1.,relief=.112):
    """Real UVs remain attached as the strips curl and tear."""
    m=mat(name,.3,.022,rough,relief,22.,spec=shine)
    b=bsdf(m);tree=m.node_tree;L=tree.links.new
    path=ROOT/'assets'/'print'/(design+'.png')
    im=bpy.data.images.load(str(path),check_existing=True)
    if not im.packed_file:im.pack()
    tex=tree.nodes.new('ShaderNodeTexImage');tex.image=im;tex.location=(-760,500)
    tex.label=design;tex.extension='EXTEND'
    gain=tree.nodes.new('ShaderNodeVectorMath');gain.operation='SCALE';gain.location=(-350,550);gain.label='Ink density'
    L(tex.outputs[0],gain.inputs[0]);gain.inputs['Scale'].default_value=scale
    L(gain.outputs[0],b.inputs['Base Color'])
    return m
def uvmesh(name,vs,faces,uv,material,p=None,smooth=False):
    o=mesh(name,vs,faces,material,p,smooth=smooth)
    layer=o.data.uv_layers.new(name='Ink plane')
    lut=np.asarray(uv,dtype='float32').copy()
    lut[:,1]=1.-lut[:,1]
    idx=np.empty(len(o.data.loops),dtype='int32')
    o.data.loops.foreach_get('vertex_index',idx)
    layer.data.foreach_set('uv',lut[idx].reshape(-1))
    return o
def paste(name,pos,w,h,m,p=None):
    x,y,z=pos;uv=[(0,0),(0,1),(1,1),(1,0)]
    return uvmesh(name,[(x+w*(u-.5),y,z+h*(.5-v)) for u,v in uv],[(0,1,2,3)],uv,m,p)
def rail(n,x,y,w,p):
    a=group(n,(x,y,0),p=p)
    for j in (0,.109):
        r=.141;h=.567;off=w*.5
        pts=[(-off,j,-.05)]
        pts+=[(-off+r*(1.-cos(i*pi/22)),j,h-r*(1.-sin(i*pi/22))) for i in range(12)]
        pts+=[(off-r*(1.-cos(i*pi/22)),j,h-r*(1.-sin(i*pi/22))) for i in range(11,-1,-1)]
        pts.append((off,j,-.05));curve('Bent stainless / 拉丝钢管',pts,.0195,ALU,a)
        for d in (-1,1):
            cyl('Footplate',(off*d,j,.008),.048,.014,IRON,20,a)
            torus('Steel collar',(off*d,j,.018),.021,.004,STEEL,18,a)
    return a
def tiletag(pos,w,h,m,p):
    o=group('X / NY',pos,p=p)
    box('Nameplate',(0,0,0),(w,.036,h),ALU,.004,o)
    box('Opaque sign',(0,-.021,0),(w-.016,.012,h-.014),m,.002,o)
    type3('Place','NEW YORK',(0,-.034,h*.123),h*.444,'Ink','Montserrat-Black',o,stretch=.91,tracking=.965)
    type3('Subtitle','CITY TRANSIT    034',(0,-.035,-h*.242),h*.139,IRON,'FiraMono-Bold',o,tracking=1.43)
    return o
def structure(s,macro=False):
    section('01    ·    半透明竖板与黑铝檐口')
    g=group('Shelter   /    候车亭总成')
    mat('Dulled nickel',.123,.724,.267,.132,16.,grain=.704)
    mat('Old enamel',.169,.27,.397,.22,18.,grain=.823)
    mat('Spray white',.469,.047,.467,.157,23.,grain=.77)
    mat('Sidewalk rubber',.036,.13,.399,.041,26.,grain=.347)
    g2=group('屋盖 / Canopy',(0,-.015,3.193),p=g)
    box('Roof',(-.015,-.859,.006),(5.936,2.117,.094),'Dulled nickel',.033,g2)
    for x in [-2.94,-1.72,-.46,.841,2.173,2.929]:
        pts=[(x,.16,-.005),(x,-.058,-.054),(x,-.524,-.082),(x,-1.421,-.169),(x,-1.892,-.081),(x,-1.98,.048)]
        curve('Canopy ribs',pts,.047,ALLOY,g2,soft=True)
        cyl('End cap',(x,-1.94,.037),.097,.151,ALU,32,g2,(0,90,0),.009)
        for y in (-.31,-1.19,-1.77):
            cyl('Locking screw',(x,y,-.159),.021,.031,STEEL,6,g2)
    for j in range(12):
        y=-.086-j*.165
        box('Rib',(0,y,-.049),(5.797,.009,.013),ALLOY,.001,g2)
    rod('Rolled lip',(-2.89,-1.929,.015),(2.934,-1.929,.015),.041,ALU,32,g2)
    for x in [-2.667,-1.195,2.689]:
        a=group('Profile  /  挤压型材',(x,0,0),p=g)
        box('Slotted upright',(0,0,1.562),(.197,.253,3.124),'Dulled nickel',.011,a)
        box('Channel',(0,-.135,1.551),(.183,.02,3.101),'Old enamel',.003,a)
        for i in (-1,1):box('Bead',(i*.09,-.147,1.556),(.007,.012,3.107),STEEL,.002,a)
        for z in (.045,2.686,2.837):
            cyl('Nut',(0,-.151,z),.012,.008,ALU,6,a,(90,0,0))
        for x0 in [-.067,.067]:
            curve('Roof bracket',[(x0,-.064,2.673),(x0,-.197,2.942),(x0,-.31,3.066),(x0,-.826,3.123)],.049,'Dulled nickel',a,soft=True)
        for z in [.245,1.24,2.64]:
            curve('Overspray',[(-.088,-.156,z+.25),(-.072,-.156,z+.326),(.034,-.156,z+.211),(.083,-.156,z-.048),(.078,-.156,z+.039)],.014,'Spray white',a,soft=True)
        box('Foot',(0,-.041,.028),(.216,.337,.058),STEEL,.008,a)
    box('Apron',(0,.036,2.811),(5.294,.074,.564),BLACK,.008,g)
    for z in [2.451,.383]:
        box('Horizontal',(0,-.02,z),(5.436,.098,.113),'Dulled nickel',.014,g)
    for i in range(15):
        x=i*.36-2.56
        curve('Vertical scratches',[(x,-.083,.411),(x+.017,-.083,.336),(x+.042,-.083,.401),(x+.072,-.083,.357),(x+.063,-.083,.332)],.009,'Old enamel',g)
    for j in range(5):
        x=-2.713+j*1.176
        curve('Old paint',[(x,-.011,2.596),(x+.079,-.011,2.938),(x+.19,-.011,2.959),(x+.36,-.011,2.472),(x+.462,-.011,2.489),(x+.711,-.011,2.88),(x+.757,-.011,2.544)],.023,'Old enamel',g,soft=True)
    tiletag((-2.316,-1.94,3.083),.611,.223,emit('Weathered enamel',.49,.447),g)
    type3('Transit route','X / N Y',(-1.527,-1.923,3.077),.058,'Dull','FiraMono-Bold',g,tracking=1.086)
    box('Ad backing',(-1.931,.016,1.441),(1.264,.115,1.991),BLACK,.01,g)
    box('Tracker',(-.734,-.083,2.641),(.371,.124,.329),STEEL,.015,g)
    for i in range(3):
        for j in range(3):
            box('Day schedule',(-.843+.097*i,-.15,2.742-.09*j),(.072,.022,.061),[IRON,'Bone',BLACK][(i+j*j)%3],.006,g)
            type3('Run no.',str(31+j*6+i),(-.843+.097*i,-.166,2.742-.09*j),.038,'Ink','FiraMono-Bold',g)
    box('Louver',(.19,-.71,2.934),(.797,.238,.086),BLACK,.021,g)
    mm=emit('Tube dimmer',.004,.15)
    power(mm,(546,.0001),(548,.114),(550,5.6),(554,.26),(556,2.76),(558,.1),(559,2.9),(568,9.2),(582,8.23),(621,7.84))
    for j in range(2):
        rod('T5 / 站台灯管',(-.134,-.785+.084*j,2.889),(.514,-.785+.084*j,2.889),.019,mm,24,g)
    for j in range(12):
        x=-.134+j*.05748
        box('Anti-glare vanes',(x,-.736,2.888),(.006,.144,.061),IRON,.002,g)
    section('02    ·    长椅和回形栏杆')
    a=group('Bench   /    五条座板',(.668,-.443,.49),p=g)
    for j in range(5):
        y=-.22+j*.112
        box('Seat',(0,y,0),(3.762,.107,.089),'Dulled nickel',.009,a)
        for x in (-1.601,1.597):
            cyl('Nut',(x,y,.046),.011,.004,ALU,6,a)
    for x in [-1.533,1.551]:
        for d in [-1,1]:
            beam('Cast supports',(x+d*.213,.022,-.491),(x+d*.082,.014,0),.048,.427,ALLOY,.006,a)
            box('Heel',(x+d*.209,.022,-.472),(.116,.543,.044),STEEL,.004,a)
    box('Middle tie',(0,0,-.134),(3.254,.06,.078),IRON,.007,a)
    r1=rail('Bollard 01',.316,-1.436,1.762,g)
    r2=rail('Bollard 02',2.187,-1.436,1.748,g)
    if macro:return g
    section('03    ·    围挡与湿街')
    b=group('Environment  /  环境')
    pavement('Platform',-11,11,-1.891,2.47,.981,p=b)
    asphalt(y=-1.977,w=27.,depth=14.,cross=None,p=b)
    for j in range(5):
        x=-8+j*4.2
        box('Flanged steel barrier',(x,1.02,.602),(4.188,.167,.28),'Dulled nickel',.041,b)
        for z in (.493,.662):
            rod('Folded edge',(x-2.096,.927,z),(x+2.096,.927,z),.029,ALLOY,12,b)
        for i in [-1,1]:
            box('Support',(x+i*1.814,1.038,.377),(.104,.118,.762),IRON,.011,b)
            cyl('Rivet',(x+i*1.814,.908,.611),.027,.056,ALU,12,b,(90,0,0))
    # Editable strands, grouped by root system
    r=random.Random(44)
    mat('Tinder',.14,.06,.583,.046,61.,grain=.811)
    for x0 in (-4.191,-3.224,-1.51,.166,1.047,2.195,3.341,4.929):
        root=group('Grass clump',(x0,.7,0),p=b)
        pts=[];quads=[]
        for j in range(484):
            x=r.uniform(-.585,.585);y=r.uniform(-.264,.195);dx=r.uniform(-.197,.164)
            z=r.uniform(.135,.791);w=r.uniform(.003,.017);dy=r.uniform(-.026,.186);k=len(pts)
            for t in [0.,.571,1.]:
                l=x+dx*t*t
                pts.extend([(l,y+dy*t*t,t*z),(l+w*(1.-t*.91),y+dy*t*t,t*z)])
            quads.extend([(k,k+1,k+3,k+2),(k+2,k+3,k+5,k+4)])
        mesh('Reeds',pts,quads,'Tinder',root)
    for x,y,n in [(-4.226,-.744,'Lamp'),(3.798,-2.636,'Occluder')]:
        a=pole(n,(x,y,-.153 if x>0 else 0.),4.77,.093,b,ALLOY if x<0 else BLACK)
        for j in range(3):
            t=j*1.141+.29
            curve('Paint',[(.094*sin(i*.228+j-1),-.094*cos(i*.228+j-1),t+.109*i+.21*cos(.77*i)) for i in range(9)],.012,'Old enamel',a,soft=True)
        if x>0:
            loc(a,(533,(x+3.35,y,-.153)),(548,(x+2.177,y,-.153)),(549,(x+.128,y,-.153)),(559,(x-.446,y,-.153)),(582,(x-.012,y,-.153)),(624,(x+.413,y,-.153)))
    fireplug((3.81,-.943,0),b,45)
    box('Lost package',(1.492,-.51,.131),(.384,.309,.268),BLACK,.044,b,(0,0,-13))
    curve('Handle',[(1.235,-.689,.181),(1.166,-.751,.009),(1.486,-.731,.069),(1.508,-.707,.214)],.011,IRON,b,soft=True)
    return g,r1,r2
def prints(p,macro=False):
    section('04    ·    纸张与印版')
    mat1=paper('Wanders','03_Wanders',.579,.052,.722)
    if not macro:release_ink(mat1)
    mat2=paper('Old layer','02_Wheatpaste',.586,.147,.821,.261)
    mat3=paper('Weathered photograph','01_Cables',.292,.082,.977,.266)
    paste('Campaign | left',(-1.923,-.051,1.418),1.14,1.854,mat1,p)
    for cx,w in [(-1.931,1.171),(.742,3.598)]:
        rim('Pressure caps',(cx,-.074,1.442),w,1.901,.011,.009,ALLOY,p)
    box('Back light panel',(.745,.049,1.448),(3.673,.113,1.996),BLACK,.011,p)
    loc0=(-1.034,-.036,2.369)
    w=3.551;h=1.792
    if macro:
        paste('Bridge / back',(.741,-.049,1.473),w,h,mat3,p)
        return
    root=group('Ripped billboard  /  揭画起点',loc0,p=p)
    paste('Wheatpaste  /  底层旧胶',(w*.5,-.005,-h*.5),w,h,mat2,root)
    rng=random.Random(964)
    def cloud(u,n):
        return .0073*sin(65*u+n)+.0048*sin(198*u+n)+.022*sin(18*u+n)+.011*cos(41*u-n)+.043*cos(8*u+n)
    def fray(u,n,seed):
        return .0027*sin(408*u+n)+.0031*cos(1349*u+seed)+.0027*cos(2518*u*n+seed)+.0053*sin(125*u+4*sin(85*u+n))+.0051*sin(240*u+4*cos(63*u-n))+rng.uniform(-.005,.005)
    # Curled flaps attached to the unbroken bridge emulsion. Three differently timed tongues.
    J=407;E=21
    bounds=[]
    for j in range(J+1):
        u=j/J
        a=bound(-.029+.913*u+cloud(u,0)+fray(u,.73,314)+.028*sin(5.483*u),.0001,.977)
        b=bound(.418+.718*u+cloud(u,2.7)+fray(u,7.83,544)+.0087*sin(34*u),a+.011,.9999)
        a=bound(a+.0091*sin(318*u+sin(72*u))+.0242*sin(83*u)+.011*sin(202*u+3.1),.0001,.951)
        b=bound(b+.0084*sin(310*u+1.15)+.0169*sin(143*u+.13)+.016*sin(42.3*u+2.),a+.016,.9999)
        bounds.append([0,a,mix(a,b,.356)+fray(u,1.84,674)*.46,mix(a,b,.671)+fray(u,2.42,845)*.51,b,1.])
    mat('Peel shadow',.042,.21,.412,.193,54.,grain=.862)
    mat('Edge of ink',.093,.041,.61,.118,32.,grain=.967)
    mat('Laminate',.169,.619,.243,.126,42.,grain=.621)
    for ki in range(5):
        vs=[];uv=[];faces=[];Y=E if ki in [1,2,3] else 23
        b=ki in [1,2,3]
        for j in range(J+1):
            u=j/J
            for l in range(Y+1):
                t=l/Y;v=mix(bounds[j][ki],bounds[j][ki+1],t)
                # Tiny wrinkles at torn boundaries and adhesive roughness.
                y=-.011-.0017*sin(89*u+29*v)-.0007*cos(836*u+256*v)-.0004*sin(770*v+29*u)
                if not b:y-=.0027*exp(-10*min(t,1.-t))*(1+sin(124*u))
                vs.append((u*w,y,-v*h));uv.append((u,v))
                f=j*(Y+1)+l
                if j and l:faces.append((f-Y-2,f-Y-1,f,f-1))
        o=uvmesh(['Top remnant','Flap A   /   上卷','Flap B   /   中段','Flap C   /   末梢','Lower remnant'][ki],vs,faces,uv,mat3,root,True)
        if not b:
            # A thin curl catches raking light along the exposed torn edge.
            o.modifiers.new('Stock','SOLIDIFY').thickness=.00071
            continue
        o.shape_key_add(name='Pasted flat')
        verts=np.array(vs,dtype=np.float32);v=np.array(uv,dtype=np.float32)[:,1];y=verts[:,1];x=verts[:,0]/w
        ls=(np.arange(len(x))%(Y+1))/Y
        keys=[]
        for frame in list(range(536,624,3)):
            position=np.interp(frame,[536,546,555,561,570,578,585,593,604,613,622],[0,.057,.116,.18,.267,.359,.409,.556,.693,.813,.927])
            advance=(position+.025*(2-ki)+.015*np.sin(11*v+ki)+.007*np.sin(41*v+frame*.18)-.103*(ls-.5)+.013*np.sin(ls*8.2+x*5.7))
            advance=advance*np.clip((frame-535)*.077,0.,1.)
            dist=np.maximum((advance-x)*w,0.)
            weight=np.minimum(dist*7.8,1.)
            radius=.028+(.046+.028*np.sin(ki+frame*.27+3*v)+.019*np.sin(v*25))*weight
            angle=dist/radius
            xyz=verts.copy()
            xyz[:,0]+=dist-radius*np.sin(angle)
            xyz[:,1]-=radius*(1-np.cos(angle))+weight*(.026+.0137*np.sin(v*41-ki+frame*.51))+.009*weight*np.sin(ki*3+frame*.45)
            xyz[:,2]+=weight*(.058*np.sin(ki+v*18+frame*.139)-.007*np.cos(51*x+.3*frame)+.111*np.cos(ki+frame*.12)-.127*np.minimum(x,.865))
            a=o.shape_key_add(name='Peel %04d'%frame,from_mix=False)
            a.data.foreach_set('co',xyz.reshape(-1))
            key(a,'value',[(frame-3,0.),(frame,1.),(frame+3,0.)])
            keys.append(a)
        # Linear interpolation maintains unit blending across successive shapes.
        action=o.data.shape_keys.animation_data.action
        for lay in action.layers:
            for st in lay.strips:
                for bag in st.channelbags:
                    for c in bag.fcurves:
                        for k in c.keyframe_points:k.interpolation='LINEAR'
    # Slivers that remain attached irregularly as three bands come away from the wall.
    tears=random.Random(187)
    for i in range(75):
        u=tears.uniform(.018,.914);j=int(u*J)
        v=bounds[j][1 if i%2 else 4]
        if v>.969:continue
        sy=1. if i%2 else -1.
        size=tears.uniform(.022,.146);width=tears.uniform(.006,.042)
        anchor=group('Frayed edge %02d'%i,(u*w,-.023,-v*h),p=root)
        face=[]
        phase=tears.uniform(0,6.28)
        for j in range(9):
            t=j/8.;cw=width*(1.-t**1.631)
            x=size*(t*.893+.167*sin(t*3.1415+phase))
            y=-size*(.068+.24*sin(t*4+phase)*t)
            z=-sy*size*(t*.457+.068*sin(t*7+phase))
            face.extend([(x,y,z),(x+cw*.171,y-.011*t,z-cw*sy)])
        mesh('Torn strip',face,[(2*j,2*j+1,2*j+3,2*j+2) for j in range(8)],tears.choice(['Peel shadow','Edge of ink','Laminate','Peel shadow']),anchor)
        start=int(np.interp(u,[0,.136,.18,.409,.693,.925],[537,554,560,585,604,621]))
        scale(anchor,(start-2,.0001),(start+2,1.))
        rotate(anchor,(start,(6,0,4)),(start+4,(tears.uniform(24,76),tears.uniform(-14,9),-18)),(start+12,(21,1,-9)))
    fx('Poster   /   扰动画面','ripple',(-1.875,-.101,1.23),p,w=.614,h=1.421,seed=737,amount=[(539,0.),(551,.036),(561,.19),(572,.071),(585,.174),(598,.096),(615,.063),(621,.065)])
    for j in range(11):
        start=545+j*6;u=(start-539)/86
        pos=(w*u*.837,-.09,-h*(.201+.641*u))
        a=newspaper('Flaking scrap '+str(j+1),pos,p=root,bend=1.26,seed=j+94,print_ink=j%2==1)
        size=rng.uniform(.112,.346);target=(pos[0]+rng.uniform(.531,1.164),rng.uniform(-1.363,-.617),pos[2]+rng.uniform(-.681,.841))
        loc(a,(start,pos),(start+11,target),(start+24,(target[0]+.61,-1.925,target[2]-.326)))
        rotate(a,(start,(90,45,0)),(start+11,(-66,100,231)),(start+24,(-271,145,477)))
        scale(a,(start-1,.0001),(start+4,size),(start+15,size),(start+27,.0001))

def stop(kind):
    data={15:('候车亭',533,548),16:('站台反白',549,558),17:('更换海报',559,621)}
    title,lo,hi=data[kind]
    s=rig(str(kind)+'  •  '+title,lo,hi,39,.0046)
    s['contrast']=1.172;s['exposure']=.204;s['grain']=1.19;s['glare']=1.03;s['vignette']=.326
    g,r1,r2=structure(s)
    prints(g)
    if kind==15:
        g.scale.z=1.051;r1.location.x-=.32;r2.location.x-=.233
    elif kind==16:
        s['negative']=1.;s['lift']=-.071
        s['exposure']=-.714
    if kind==15:
        camera(-25.7,-1.17,10.289,.543,.856,dist=15.641,frame=533)
        camera(-23.4,-1.31,10.124,.545,.862,dist=15.378,frame=548)
    else:
        for f,p in [(549,(-6.32,9.044,.476,.893,17.2)),(559,(-3.31,8.967,.474,.895,20.8)),(583,(-.981,8.26,.457,.896,25.062)),(621,(.12,7.851,.454,.894,27.868))]:
            yaw,w,u,v,d=p
            camera(yaw,-.724,w,u,v,dist=d,frame=f)
    section('05    ·    漫游纸屑')
    scatter_pages(9,533,624,(-5.867,5.291,-1.919,-.222),seed=995,zones=(.048,3.12),travel=(-3.427,-.227,.906),maxscale=.413)
    fire=bpy.data.objects.get('Hydrant  /  消防栓')
    if fire:
        fire.scale=v3(.809)
        if kind==15:fire.location.x-=.245
    o=bpy.data.objects.get('Lamp');o.location.x=-4.958
    weather_stop(g,r1,r2,kind)
    mat('Spot underpass',.061,.17,.644,.36,8.,grain=.93)
    area('Edge / left',(-5.287,-2.691,2.718),(-1.791,0.,1.235),128,1.071,.401)
    spot('Shop window',(-4.772,-4.13,2.57),(-1.714,-.45,1.717),403 if kind!=15 else 449,37,.136,.837)
    area('Silver line',(4.593,.114,3.668),(1.381,-1.05,.46),39.4,.391,1.115)
    power(area('反射卡 / 右',(-.548,-5.832,1.37),(0,-.266,1.7),11,1.69,.49),(545,4.7),(559,13.1),(581,15.4),(621,15.1))
    p=area('T5 / 发光面',(.19,-.718,2.817),(-.21,-.771,.117),7,.562,.166,g)
    power(p,(533,.011),(548,.12),(553,9),(555,2.7),(558,.04),(559,8),(563,5.6),(568,9.84),(581,6.9),(621,7.13))
    keylight=area('Platform edge',(-3.194,-1.531,1.641),(-.446,-1.466,.266),37.3,.317,.63)
    keylight.data.diffuse_factor=.4
    area('Across the pavement',(-4.314,-1.34,.917),(-1.076,-2.551,-.067),45,.191,.553)
    spot('Key on kerb',(-5.162,-3.113,2.051),(-2.042,-1.923,-.171),479,34,.159,.738)
    spot('Rail reflection',(3.22,-3.558,1.791),(2.317,-1.444,.46),54.,31,.063,.628)
    spot('Left rim of hydrant',(2.17,-1.57,1.417),(3.801,-.946,.636),27.,29,.066,.688)
    area('V edge',(-1.367,-.274,2.341),(.172,-.142,.898),1.052,.071,.767)
    if kind==17:
        custom(s,'exposure',(559,.066),(569,.112),(583,.132),(621,.216))
        area('Cove light',(.153,-.821,2.776),(-1.204,-.333,.427),3.636,.163,.32)
        spot('Light on bench',(-1.727,-3.775,.892),(-.715,-.441,.306),32,23,.036,.394)
        spot('Right shoulder',(2.61,-1.433,1.34),(3.744,-.915,.48),22,43,.067,.34)
        o=bpy.data.objects.get('Occluder')
        loc(o,(559,(3.411,-2.636,-.153)),(582,(3.792,-2.636,-.153)),(624,(4.226,-2.636,-.153)))
    if kind==15:
        custom(s,'exposure',(533,-.389),(540,-.053),(548,.104))
        a=point('Sodium',(-4.83,-.901,3.98),118,.23)
        power(a,(533,69.4),(546,143.6))
        ball('Luminous crown',(-4.932,-.83,4.472),.182,'Arc')
        fx('Atmosphere on left','vapor',(-4.899,-1.015,3.953),w=1.58,h=1.745,amount=[(533,.092),(546,.226)],seed=99)
    fx('Ground mist','vapor',(-3.14,-1.916,.05),w=4.619,h=.787,amount=.027,speed=.33)
    fx('Lamp mist','vapor',(-.211,-.867,2.683),w=1.78,h=1.706,amount=[(547,.016),(559,.039),(585,.036)],speed=.16)
    fx('Broad reflection','vapor',(-1.188,-2.366,1.121),w=3.44,h=1.809,amount=.018,seed=14)
    fx('T5 cone','shaft',(.19,-.738,2.826),p=g,b_x=-.09,b_y=-.826,b_z=.242,radius=.247,reach=1.789,slope=.302,soft=.852,amount=[(554,0.),(559,.046),(568,.081),(582,.057)])
    fx('Error','monitor',(-2.649,-.218,.128),p=g,alert=0,ink=1,width=.026,seed=6,amount=.849)
    fx('Bus station','monitor',(-2.418,-.234,2.788),p=g,ink=2,width=.031,seed=31,amount=.67)
    fx('Flasher','readout',(-2.399,-.238,2.63),p=g,ink=0,label='BUS   /',size=9.3,amount=.72)
    fx('Flasher 2','readout',(-2.359,-.238,2.579),p=g,ink=0,label='STATION',size=9.3,amount=.72)
    if kind>15:
        entrance=[(554,0.),(556,1.),(563,.31),(569,.78),(597,.81),(621,.92)]
        for j,r in enumerate([r1,r2]):
            x=-.712 if j==0 else .718
            fx('Register '+str(j),'monitor',(x,-.007,.55),r,seed=j*16,ink=2,width=.021,amount=entrance)
            fx('Label / 1','readout',(x,-.007,.283),r,ink=0,label='ROAD BARRIER',size=9,amount=entrance)
            fx('Label / 2','readout',(x,-.007,.226),r,ink=0,label='00'+str(j),size=9,amount=entrance)
            fx('Bar','route',(x-.215,-.007,.349),r,b_x=r.location.x+x-.064,b_y=-1.44,b_z=.349,ink=2,amount=entrance)
        boxref=fx('Pole','monitor',(2.69,-.192,1.161),g,width=.017,amount=[(558,0.),(559,.627),(588,.423)],ink=2,seed=33)
        z=fx('Protect','monitor',(3.413,-.136,1.107),g,width=.014,amount=[(559,0.),(564,.526)],ink=2,seed=47)
        dest=group('Scan point',(4.123,-.264,1.613),p=g,c=G.fx)
        loc(dest,(568,(4.126,-.264,1.614)),(595,(4.065,-.264,1.705)),(613,(4.116,-.264,1.617)),(621,(4.122,-.264,1.724)))
        z=fx('EYE','micro',(0,0,0),p=dest,amount=[(562,0.),(568,.92)],ink=2)
        for j,(start,parent,end,at) in enumerate([((-2.263,-.144,2.619),g,boxref,551),((.955,-.061,.522),r1,dest,563),((.714,-.011,.55),r2,dest,560)]):
            o=fx('Route '+str(j),'route',start,parent,b_x=0.,b_y=0.,b_z=0.,arrow=0,ink=2,amount=[(at-1,0.),(at,.656),(at+7,.642)],travel=[(at-1,.01),(at+9,1.)])
            o['link_to']=end
        ring=fx('Focus lock','register',(.94,-.038,.502),r1,width=.129,amount=[(563,0.),(565,.862),(573,.87),(582,.72),(621,.788)],close=[(564,.001),(574,.45),(582,1.)],ink=1)
        board('Margin','ticks',.951,.012,amount=[(566,0.),(571,.718),(589,.891)],length=.84)
        board('MEHDI  HADI','credit', .674,.398,name_a='MEHDI',name_b='HADI',amount=[(569,0.),(571,.802),(573,.4),(577,.994),(584,.954)],font_h=.0193,tracking=.229,aspect=.67,glitch=[(569,1.),(573,.93),(577,.318),(581,0.)],register=[(568,0.),(572,.972),(584,.804),(591,0.)])
    mark(lo,'进场');mark(hi,'转场')
    finish(frame={15:545,16:554,17:603}[kind])
def stop_wide():stop(15)
def stop_inverse():stop(16)
def stop_front():stop(17)

def origami(pos):
    section('07    ·    折纸船／八片折角')
    root=group('Paper skiff  /  整船',pos)
    boatink=mat('Wet paper • underside',.006,.03,.738,.017,112.,spec=.05,grain=.867)
    paper1=paper('Illustration','05_Crest',.71,.141,.874,.052)
    paper2=paper('Faded interior','04_Regatta',.737,.11,.27,.047)
    edge=mat('Crease',.26,.07,.79,.091,87.,grain=.74)
    def fold(n,vs,ink,uv=None,thick=.00047):
        if uv:
            o=uvmesh(n,vs,[list(range(len(vs)))],uv,ink,root)
        else:
            o=mesh(n,vs,[list(range(len(vs)))],ink,root)
        t=o.modifiers.new('Stock / 厚度','SOLIDIFY');t.thickness=thick;t.offset=0.
        t=o.modifiers.new('Rolled crease / 折边','BEVEL');t.width=.00019;t.segments=2
        return o
    a=(-.119,.002,.125);b=(.104,.002,.128)
    c=(-.082,-.032,-.008);e=(.073,-.018,-.008)
    d=(.059,-.057,.048);bb=(.001,.029,.071)
    fold('01    /    内舷右折',[(.003,.035,.026),d,b,(.001,.031,.084)],paper1,[(.282,.697),(.515,.625),(.922,.094),(.441,.096)])
    fold('02    /    内舷左折',[a,(-.081,.012,-.004),(.066,.018,-.005),(.08,.045,.041),bb],paper2,[(.217,.13),(.157,.62),(.276,.439),(.367,.31),(.311,.36)])
    fold('03    /    横向折痕',[(.003,.035,.026),(.066,.018,-.005),(.104,.002,.128),d],boatink)
    fold('04    /    内梢',[(-.074,-.018,-.007),(-.071,.016,-.004),(.073,.017,-.005),(.073,-.018,-.007)],boatink)
    apex=(.008,.001,.122);tl=(-.036,-.009,.029);tr=(.044,-.011,.03)
    fold('05    /    印章 · 左',[apex,tl,(.006,-.015,.026)],paper2,[(.558,-.098),(.383,.519),(.55,.596)])
    fold('06    /    印章 · 右',[apex,(.006,-.015,.026),tr],paper2,[(.56,-.098),(.552,.591),(.728,.516)])
    fold('07    /    印章背面',[apex,tr,(.004,.024,.023),tl],boatink)
    fold('08    /    外舷左折',[a,c,e,d],boatink)
    fold('09    /    外舷右折',[d,e,b],mat('Stern • ink blue',.043,.089,.554,.061,77.,spec=.14,grain=.65))
    curve('Stern edge',[b,d],.00031,edge,root)
    curve('Prow edge',[a,d],.00029,boatink,root)
    for j in range(5):
        curve('Fold ridges',[(.073-.00037*j,-.018+.0001*j,-.004),(.07-.00013*j,-.03,.033),b],.00024,'Ink',root)
    for i in range(5):
        t=i/4;f=517+15*t
        loc(root,(f,(pos[0]+.006*t,pos[1]+.013*t,pos[2]+.0013*sin(8.55*t))))
        rotate(root,(f,(-1.564*cos(6.64*t),-.34+1.971*sin(6.242*t),-4.38+4.371*t+1.132*cos(3.181*t))))
    return root
def water(pos):
    section('06    ·    波前和水滴')
    a=group('Rain puddle   /   水面',pos)
    # Cohesive radial wakes are real surface elevations, not a film displacement.
    m=mat('Settling water',.0031,.241,.075,.0027,26.7,.528)
    b=bsdf(m)
    b.inputs['IOR'].default_value=1.334
    b.inputs['Coat Weight'].default_value=.568;b.inputs['Coat Roughness'].default_value=.027
    n,mn=398,249
    x,y=np.meshgrid(np.linspace(-.441,1.218,n),np.linspace(-.321,1.145,mn))
    x=x.ravel();y=y.ravel()
    xyz=np.zeros((len(x),3),'float32');xyz[:,0]=x;xyz[:,1]=y
    q=np.arange(n*mn).reshape((mn,n));ids=q[:-1,:-1].reshape(-1)
    tris=np.stack([ids,ids+1,ids+1+n,ids+n],axis=1)
    o=mesh('Radial wave field / 雨波',xyz.tolist(),tris.tolist(),m,a,smooth=True)
    o.shape_key_add(name='Flat film')
    for i in range(-1,17):
        f=517+i;t=i/24
        z=.000064*np.sin(38*x+26*y+1.47*np.cos(x*6+y*21)+7.19*t)+.000105*np.cos(66*y-2.17*x+7.4*t)+.000037*np.sin(167*y-23*x+.16*np.sin(768*y))+.000021*np.cos(189*y+48*x+53*np.cos(9*y+3.1*x+1.456*t))
        for j,(rx,ry,amp,age) in enumerate([(.027,.013,.00097,.76),(.153,.11,.000493,.898),(-.152,.318,.00062,.232),(.53,.49,.00038,.991),(.194,.031,.000521,-.209)]):
            radius=np.hypot(x-rx,y-ry)
            arrival=(t+age)*.214
            sig=np.clip((t+age)*7,0.,1.)
            z+=amp*sig*np.cos((radius-arrival)*193)*np.exp(-((radius-arrival)/.052)**2)*math.exp(-.71*(t+age))
        z+=.0019*np.exp(-((np.hypot((x-.019)*.47,y)-.048)/.012)**2)
        a1=o.shape_key_add(name='Wave %d'%f,from_mix=False)
        xyz[:,2]=z
        a1.data.foreach_set('co',xyz.reshape(-1))
        key(a1,'value',[(f-1,0.),(f,1.),(f+1,0.)])
    for j,(x,y,r,i) in enumerate([(.137,.104,.004,5),(.222,.019,.0049,6),(.757,.748,.0063,12),(.281,.184,.0029,14)]):
        drop=ball('Raindrop',(x,y,.1),r,m,18,a)
        loc(drop,(i+514,(x+.004,y,.089)),(i+517,(x,y,-.002)),(i+518,(x,y,.003)),(i+522,(x,y,-.012)))
        scale(drop,(514+i,(.467,.5,1.237)),(517+i,(1.,1.,1.14)),(519+i,(1.28,1.24,.67)),(522+i,.064))
    mat('Water meniscus',.0068,.466,.071,.022,56.)
    rng=random.Random(801)
    for j in range(160):
        rad=rng.uniform(.0008,.0123);x=rng.uniform(-.701,1.931);y=rng.uniform(.445,1.24)
        ball('Stone',(x,y,.0017),(rad*2.,rad,rad*.241),'Wet stone',9,a)
    return a
def boat():
    s=rig('14  •  水面折纸船',517,532,92,.0036)
    s.cycles.adaptive_threshold=.047;s.cycles.adaptive_min_samples=12
    s['exposure']=-.26;s['contrast']=1.073;s['grain']=.97;s['glare']=.767;s['vignette']=.39
    s.render.motion_blur_shutter=.318
    g=structure(s,True);prints(g,True)
    section('05    ·    路沿与湿地')
    pavement('Platform',-7.5,8.5,-1.893,2.128,.97)
    asphalt(y=-1.966,w=17.78,depth=8.,cross=None)
    pos=(-.848,-4.325,-.1573)
    water(pos);skiff=origami(pos)
    for f,x,z,d in [(517,-.563,.89,.982),(525,-.575,.891,.971),(532,-.588,.891,.96)]:
        camera(-2.281,-1.589,.976*d/.96,.5,z,(x,-4.325,-.1573),dist=d,frame=f,aperture=1.106)
    area('Canopy reflection',(-3.862,-2.338,1.278),(-1.26,.008,.812),158,1.119,.379)
    area('Pavement streaks',(-2.72,-1.962,.479),(-.225,-3.835,-.167),4.37,.683,.165)
    area('Softbox   /   foreground',(-.92,-3.971,.107),(-.738,-4.294,-.101),.147,.108,.134)
    area('Origami key',(-.759,-4.422,.103),(-.849,-4.31,-.084),1.37,.106,.157)
    area('Blade on the right',(.762,-1.641,.596),(-.421,-1.457,.411),19.34,.086,.337)
    area('Narrow rim',(-.621,-2.344,.791),(-.641,-.144,.404),16,.809,.113)
    spot('Glint',(-1.748,-3.283,.466),(-.715,-4.432,-.151),3.576,37,.029,.23)
    fx('Station glow','vapor',(-.643,-1.735,.421),w=4.161,h=2.26,amount=.029,seed=39)
    area('Streak across edge',(-1.951,-2.164,.443),(-1.146,-2.317,-.145),28,.086,.158)
    area('Rim / curb',(-.827,-2.091,.098),(-.353,-2.011,-.117),2.113,.358,.076)
    mat('Bench uprights',.118,.729,.214)
    for j in range(4):
        x=.041+j*.61
        curve('Handrail on bench',[(x,-.747,0),(x,-.747,.468),(x-.113,-.736,.612),(x-.149,-.47,.653),(x-.03,-.24,.61),(x,-.23,.515)],.025,'Bench uprights',g,soft=True)
    area('Backedge shard',(-1.328,-2.553,.116),(-.618,-3.311,-.147),1.983,.053,.336)
    spot('Billboard beacon',(-1.582,-1.211,.832),(-1.946,.063,.783),73,24,.122,.61)
    area('Back edge of the bench',(-.37,-.813,.791),(-.623,-1.477,.377),1.231,.74,.091)
    detail_macro(g)
    s['exposure']=-.158
    mark(517,'漂移');mark(524,'涟漪');finish(frame=525)

def litter_cup(pos,scale0,rot):
    """Small waxed paper cup tipped onto its side, including its rolled rim and cap."""
    a=group('Paper cup on kerb   /   纸杯',pos,rot)
    a.scale=v3(scale0)
    mat('Coffee paper',.463,.022,.391,.073,71,grain=.57)
    mat('Coffee ink',.067,.076,.384,.132,46,grain=.619)
    lathe('Stock',(0,0,0),[(.052,-.109),(.052,-.102),(.079,.107),(.079,.116),(.076,.11),(.047,-.099)],'Coffee paper',36,a,seal=False)
    cyl('Base',(0,0,-.105),.051,.004,'Coffee ink',32,a,b=.001)
    torus('Foot',(0,0,-.111),.05,.002,'Coffee paper',32,a)
    torus('Rim',(0,0,.114),.081,.004,'Coffee paper',32,a)
    for t in [.038,.058]:
        torus('Line',(0,0,t),.066+.126*t,.00176,'Coffee ink',36,a)
    lathe('Collar',(0,0,0),[(.059,-.058),(.062,-.055),(.071,.028),(.069,.031)],'Coffee ink',32,a,seal=False)
    for k in range(19):
        t=k*TAU/19.
        rod('Stripes',(.0623*cos(t),.0623*sin(t),-.045),(.0716*cos(t),.0716*sin(t),.017),.00091,'Coffee paper',6,a)
    return a
def detail_macro(g):
    section('08    ·    路沿小物与折射灯光')
    g.location.x=.212
    q=next(o for o in bpy.data.objects if o.name.startswith('Bollard 01'))
    q.location.x-=.437;q.location.z+=.053
    l=litter_cup((-2.431,-1.677,.113),1.556,(84.3,25.,-121.))
    litter_cup((.416,-.589,.071),.893,(82.,16.,43.))
    a=group('Split rail    /    增补',(-.212,-.932,.0),p=g)
    for j in range(3):
        x=-.371+j*.467
        curve('Arc',[(x,.041,.001),(x,.041,.394),(x+.034,-.013,.552),(x+.107,-.11,.606),(x+.24,-.134,.606)],.018,ALLOY,a,soft=True)
        cyl('Collar',(x,.041,.262),.022,.13,STEEL,24,a,b=.004)
    area('Cup catch',(-2.387,-2.22,.431),(-2.431,-1.677,.076),6.793,.381,.146)
    spot('Hard edge on bench',(-1.916,-1.569,.817),(-.51,-1.626,.594),17.,31.,.084,.417)
    blocker=box('Negative fill    /    水面黑旗',(-1.394,-3.319,-.064),(1.044,.017,.131),DARK,.001)
    for attr in ('visible_camera','visible_shadow','visible_diffuse','visible_transmission','visible_volume_scatter'):
        setattr(blocker,attr,False)
    area('Wake',(-1.346,-3.516,.017),(-.938,-4.254,-.153),.13,.163,.028)
    area('Rain strip',(-1.151,-3.071,.014),(-.939,-3.84,-.153),.281,.282,.009)
    area('Left fringe',(-1.661,-2.219,.196),(-.706,-3.287,-.103),5.717,.041,.113)
    area('Rail mirror',(-.275,-1.881,1.021),(-.016,-1.187,.451),6.1,.219,.036)
    area('Dark edge',(-.884,-1.851,.811),(-2.063,.011,.717),12.,.061,.278)
    area('Left pillar',(-2.161,-.639,.343),(-2.411,.083,.369),2.961,.066,.241)
    r=random.Random(14)
    mat('Scattered sand',.038,.487,.211,.37,56.,grain=.833)
    for j in range(390):
        x=r.uniform(-1.531,.262);y=r.uniform(-3.597,-2.211)
        w=r.uniform(.004,.014)
        ball('Silt',(x,y,-.16),(w,w*.783,w*.691),'Scattered sand',8)
    for j in range(7):
        x=-.764+.019*j+.009*sin(j*3);y=-4.21+.041*sin(j*2.14)
        r=.00321+.00186*cos(j*3.7)
        ball('Bubble',(x,y,-.15681+.00036*cos(j)),(r*1.2,r,r*.53),'Settling water',16)
    fx('Spray','vapor',(-1.631,-2.048,.15),w=2.417,h=.837,spread=.129,white=.857,amount=.102,seed=527,occlusion=.887)
    board('Rain glass','diffusion',.5,.5,radius=.0023,soft=.442,flare=.156,halo=.24,threshold=.391,amount=.77)

def release_ink(m):
    """Agitate the emulsion without shifting the edges of the original paper."""
    tree=m.node_tree;node=tree.nodes.new;L=tree.links.new
    uv=node('ShaderNodeTexCoord');uv.location=(-2231,585);uv.label='Layout UV'
    tex=next(q for q in tree.nodes if q.type=='TEX_IMAGE')
    noise=node('ShaderNodeTexNoise');noise.location=(-1997,579);noise.noise_dimensions='4D';noise.label='Gelatin • 波动'
    noise.inputs['Scale'].default_value=8.8;noise.inputs['Detail'].default_value=5.2
    noise.inputs['Roughness'].default_value=.55;noise.inputs['Distortion'].default_value=.317
    L(uv.outputs['UV'],noise.inputs['Vector'])
    off=node('ShaderNodeVectorMath');off.operation='SUBTRACT';off.location=(-1751,571);off.label='Re-centre'
    off.inputs[1].default_value=(.5,.5,.5);L(noise.outputs['Color'],off.inputs[0])
    q=node('ShaderNodeVectorMath');q.operation='SCALE';q.location=(-1543,589);q.label='Ripples • 振幅'
    L(off.outputs[0],q.inputs[0])
    s=node('ShaderNodeVectorMath');s.operation='ADD';s.location=(-1292,591)
    L(uv.outputs['UV'],s.inputs[0]);L(q.outputs[0],s.inputs[1]);L(s.outputs[0],tex.inputs['Vector'])
    key(noise.inputs['W'],'default_value',[(517,.137),(545,.32),(560,.496),(589,.745),(621,1.233)])
    key(q.inputs['Scale'],'default_value',[(517,.039),(547,.052),(555,.073),(565,.061),(576,.117),(594,.146),(600,.073),(619,.116),(622,.097)])
def weather_stop(g,r1,r2,k):
    section('07    ·    站台细节、湿痕与环境灯')
    # Worn edges, a scratched transit plate and a hand-painted band on the bench.
    mat('Old spray',.101,.224,.477,.146,32,grain=.963)
    mat('Scuffed aluminium',.13,.674,.279,.27,36,grain=.839)
    mat('Eroded ink',.018,.1,.453,.336,39,grain=.942)
    rand=random.Random(133)
    for j in range(92):
        x=-2.317+rand.uniform(-.293,.293);z=3.079+rand.uniform(-.103,.101)
        b=rand.uniform(.001,.008)
        box('Enamel chip',(x,-1.979,z),(b*rand.uniform(.3,3.3),.0004,b*rand.uniform(.5,2.3)),rand.choice(['Spray white','Eroded ink',STEEL]),p=g,rot=(0,rand.uniform(-64.,64.),0))
    for j in range(47):
        x=-1.197+j*.081
        z=.494+rand.uniform(-.033,.026)
        curve('Seat paint',[(x,-.719,z-.017),(x+.031,-.719,z+.026),(x+.087,-.719,z+rand.uniform(-.037,.036))],rand.uniform(.003,.013),rand.choice(['Spray white','Old spray','Scuffed aluminium']),g,res=2)
    for j in range(68):
        x=-1.195+j*.058
        z=.524+rand.uniform(-.021,.021)
        rod('Exposed metal',(x,-.719,z),(x+.035,-.719,z-.002),.0025,STEEL,7,g)
    for x in [-2.667,-1.195,2.689]:
        for j in range(7):
            a=j*.453+.162+rand.uniform(-.041,.071)
            path=[(x-.077,-.155,a-.058),(x-.024,-.156,a+.039),(x+.071,-.157,a+.018)]
            curve('Graffiti',path,.008 if j%2 else .015,'Spray white' if j%3 else 'Old spray',g,soft=True)
    for r in (r1,r2):
        for off in (0,.113):
            for j in (-1,1):
                x=.882*j
                for z in [.037,.061,.521]:cyl('Inset',(x,off,z),.021,.012,STEEL,16,r,b=.002)
            for j in range(9):
                x=-.682+j*.162+rand.uniform(-.018,.008)
                rod('Abrasion',(x,off-.018,.563),(x+.017,off-.018,.565),.0021,'Scuffed aluminium',9,r)
    # Loose objects visible as the strip of paper unfolds.
    litter_cup((1.597,-1.728,.067),.841,(87.,-11,153.))
    litter_cup((-5.016,-1.183,.076),1.086,(88.,13,-52.))
    for j in range(4):
        x=-2.044-j*.051
        rod('Dropped pencil',(x,-1.216,.012),(x+.119,-1.293,.009),.0044,rand.choice([STEEL,'Old enamel','Wood' if 'Wood' in G.m else BLACK]),8)
    for x in [-4.818,-3.15,-1.611,.738,2.674,3.318,4.753]:
        for j in range(6):
            w=rand.uniform(.06,.25)
            box('Dried glue',(x+rand.uniform(-.215,.217),.921,.599+rand.uniform(-.059,.059)),(w,.004,rand.uniform(.028,.097)),'Old spray',.001,rot=(0,rand.uniform(-21,21),0))
    # Parallel narrow highlights emphasize the rails, the ply and the puddles.
    area('Seat end',(-.681,-1.849,.651),(-1.168,-.753,.471),6.43,.131,.034)
    area('Canopy return',(-3.31,-1.851,3.793),(-1.917,-1.715,3.077),9.07,.119,.629)
    area('Edge above the station name',(-1.961,-2.484,3.417),(-2.341,-1.991,3.038),1.71,.753,.093)
    spot('Wet nose',(-3.834,-3.34,.735),(-2.141,-1.919,.003),38.,68.,.193,.924)
    area('Rail sheen',(-.926,-3.974,.874),(-.271,-1.479,.398),26.61,3.287,.048)
    area('Rail end',(.711,-2.391,.584),(1.478,-1.468,.374),3.78,.15,.031)
    spot('Lower edge',(-2.731,-2.463,.496),(-.563,-.451,.353),57.61,22.,.091,.486)
    spot('Wet spot on iron',(2.991,-2.137,1.444),(3.76,-1.014,.684),36.,21.,.047,.811)
    spot('Cast iron edge',(3.724,-.636,1.483),(3.831,-.926,.514),18.,29.,.043,.611)
    area('Raking sidelight',(-1.107,-.337,2.183),(-.117,-.037,1.088),3.36,.047,1.313)
    spot('Door frame',(-3.749,-1.76,1.237),(-2.721,-.081,1.246),33.,56.,.548,.807)
    area('Faded number',(-3.334,-1.907,.881),(-1.892,-.063,1.166),7.221,.671,.787)
    if k==15:
        area('Left reflection card',(-3.016,-.804,.44),(-3.586,-3.093,-.172),98.63,1.926,.107)
        area('Gutter kick',(-2.511,-1.387,1.126),(-4.161,-4.782,-.171),47.6,.719,.131)
        area('Back glint',(-2.219,-.794,.97),(.311,-3.417,-.17),37.24,.736,.131)
        spot('Bounce on ground',(-4.291,-1.473,2.133),(-3.691,-3.091,-.17),436.,67,.157,.867)
        area('Rim on rail',(2.645,-1.626,1.396),(2.296,-1.466,.487),8.91,.043,.914)
        area('Outside hydrant',(4.577,-.258,1.821),(3.421,-.844,.481),23.4,.219,.041)
        area('Street fixture',(-5.393,-.146,1.668),(-4.969,-.731,2.447),6.814,.071,.946)
        fx('Street lamp flare','halation',(-5.526,-.965,4.371),width=.099,amount=.733)
        fx('Shaft from street light','vapor',(-5.353,-.913,3.727),w=1.796,h=3.041,angle=-9.,amount=.094,spread=.253,seed=27)
        board('Broken reflection','street_reflection',.21,.972,top=.874,distance=17.61,amount=.681,pitch=1027.,seed=512)
        fx('Low street scatter','vapor',(-2.784,-1.928,.749),w=5.393,h=1.947,white=.416,amount=.129,seed=312,spread=.517)
        board('Lens','diffusion',.5,.5,radius=.00113,soft=.282,flare=.284,halo=.161,amount=.62)
    if k==17:
        mat('Battled steel',.038,.594,.521,.29,25.,grain=.936)
        mat('Bottom wear',.052,.09,.437,.21,41.,grain=.667)
        base=group('Patch at foot of pillar',(-1.186,-.182,.191),p=g)
        box('Plate',(0.,0.,0.),(.192,.022,.361),'Battled steel',.005,base)
        for q in (-1,1):
            for t in (-1,1):cyl('Rivet',(.078*q,-.014,.151*t),.006,.012,STEEL,8,base,(90,0,0))
        for j in range(37):
            x=-.085+rand.random()*.169;z=-.17+rand.random()*.332
            rod('Wear',(x,-.013,z),(x+.012,-.013,z+.006),.0021,'Bottom wear',6,base)
        # Each strip is placed in the actual scene so it rakes across the wrinkled stock.
        sheen=area('Backlit transfer',(.296,-1.317,.991),(.237,-.153,1.357),3.144,1.171,.051)
        power(sheen,(559,.39),(575,1.982),(589,2.368),(607,2.311),(621,2.149))
        area('Distant top light', (3.391,-.014,2.172),(3.856,-.834,.713),24.,.29,.097)
        tube=area('Fluorescent spill on poster',(-.596,-1.457,2.379),(-1.099,-.267,1.546),4.16,.114,.811)
        area('Fence catch',(.16,-1.568,.923),(-.014,-1.437,.452),1.26,.386,.071)
        area('Slip on iron',(3.98,-1.061,.845),(3.731,-.951,.55),.857,.457,.052)
        spot('Bench pool',(-1.279,-1.871,.716),(-.976,-.49,.331),24.,45.,.041,.672)
        area('Curb strip',(-1.797,-2.233,.147),(-1.584,-1.897,-.067),5.52,1.941,.062)
        fx('Glass on lamp','halation',(.181,-.809,2.884),p=g,width=.049,amount=[(559,.151),(568,.328),(577,.315),(621,.312)])
        fx('Glimmer','breakup',(-.376,-.116,.522),g,w=.643,h=.276,amount=[(559,.12),(567,.417),(582,.124),(593,.321),(602,.04)],seed=481)
        board('Pinpoint lens','diffusion',.5,.5,radius=.00122,soft=.219,halo=.205,flare=.261,amount=.774)
    return g
