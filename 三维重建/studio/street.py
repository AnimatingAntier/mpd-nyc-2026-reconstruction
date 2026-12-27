"""Reconfigurable street props. Building windows are disconnected panes in editable meshes."""
from rig import *
from city import *
def pavement(label,x1,x2,y0,y1,step=.867,matname='Road tiles',p=None,seed=76):
    mat('Road tiles',.071,.254,.364,.271,10.,grain=.962)
    mat('Drier stone',.101,.161,.465,.351,9.,grain=.939)
    mat('Wet stone',.061,.437,.311,.327,11.,grain=.976)
    r=random.Random(seed+int(abs(x1)*378.))
    cols=math.ceil((x2-x1)/step);rows=math.ceil((y1-y0)/step)
    dx=(x2-x1)/cols;dy=(y1-y0)/rows
    g=group(label,(x1,y0,0),p=p)
    box('Mortar',((x2-x1)*.5,(y1-y0)*.5,-.127),(x2-x1,y1-y0,.196),'Concrete',0,g)
    for i in range(cols):
        for j in range(rows):
            m=r.choice([matname]*11+['Drier stone']*2+['Wet stone']*2)
            box('Granite paver',((i+.5)*dx,(j+.5)*dy,r.uniform(-.0018,.0018)-.039),(dx-.004,dy-.005,.078),m,.004,g,(r.uniform(-.16,.16),r.uniform(-.11,.11),r.uniform(-.131,.131)),seg=1)
    for i in range(int(cols*rows*.28)):
        puddle((r.uniform(.2,x2-x1-.21),r.uniform(.16,y1-y0-.14),.0024),r.uniform(.101,.338),r.uniform(.069,.211),g,i+seed)
    return g
def asphalt(n='Rain street',y=-4.6,w=38.,depth=11.,p=None,seed=736,x=0.,cross=-8.52):
    r=random.Random(seed)
    mat('Oil on tar',.052,.37,.26,.351,23,grain=.872)
    mat('Patch',.027,.546,.192,.348,21,grain=.958)
    mat('Faded stripe',.25,.26,.39,.191,34,grain=.71)
    a=group(n,(x,y,-.162),p=p)
    box('Tarmac',(0,-depth*.5,-.129),(w,depth,.245),'Oil on tar',.005,a)
    for i in range(int(w/1.072)+1):
        box('Kerbstone',(w*-.5+i*1.072,.003,.036),(1.064,.222,.254),'Drier stone',.012,a)
    for j in range(132):
        rx,ry=r.uniform(.17,1.38),r.uniform(.073,.416)
        q=puddle((r.uniform(-w*.47,w*.47),r.uniform(-depth+.4,-.391),-.006),rx,ry,a,j+37)
        q.data.materials[0]=material('Patch')
    if cross is not None:
        for k in range(12):
            v=-.823-k*.87
            if v<.566-depth:break
            box('Crosswalk',(cross,v,-.004),(3.46,.317,.002),'Faded stripe',0,a)
            for j in range(9):
                xx=cross+r.uniform(-1.712,1.713)
                box('Stripe loss',(xx,v+r.uniform(-.146,.148),-.002),(r.uniform(.006,.265),r.uniform(.011,.107),.001),'Oil on tar',0,a,(0,0,r.uniform(-23,23)))
    return a
def building(pos,w=7.,dep=7.,h=14.,p=None,seed=82,angle=0,density=.206,unit=.646,tiered=True):
    rng=random.Random(seed)
    mat('Black façades',.017,.224,.611,.35,2.8,grain=.864)
    for j,pow in enumerate([.051,.413,1.3,4.181,8.831]):
        # Emissive city lights are visible in the lens but excluded from direct sampling.
        q=emit('Tower lights '+str(j),pow)
        if hasattr(q.cycles,'emission_sampling'):q.cycles.emission_sampling='NONE'
    group0=group('Tower  %03d'%seed,pos,(0,0,angle),p)
    n=rng.choice([1,1,2,2,3]) if tiered else 1
    col=max(3,round(w/unit))
    step=w/col
    prev=0
    for tier in range(n):
        height=h if tier==n-1 else (h-rng.choice([1.84,2.18])*(n-tier-1))
        if height<=prev:continue
        tw=w*(1.-.19*tier);td=dep*(1.-.188*tier)
        g=group('Setback %d'%tier,(0,0,prev),p=group0)
        H=height-prev
        box('Facade',(0,0,H*.5),(tw,td,H),'Black façades',0,g)
        box('Cornice',(0,0,H-.051),(tw+.117,td+.116,.103),IRON,.004,g)
        for j in [0,1,2]:
            span,depth=(tw,td) if not j else (td,tw)
            v=group('Windows %.2f'%depth,rot=(0,0,[0,90,-90][j]),p=g)
            cols=max(2,int(span/step));rows=max(1,int(H/(1.271*step)));WW=span/cols;HH=H/rows
            width=WW*rng.uniform(.376,.653);high=HH*rng.uniform(.487,.684)
            points=[];faces=[];vals=[]
            for row in range(rows):
                lightrow=rng.uniform(.45,1.271)
                for c in range(cols):
                    value=rng.random()
                    if value>density*lightrow:continue
                    x=(c+.5)*WW-.5*span
                    z0=row*HH+.112;z1=z0+high*rng.choice([.61,.884,1.,1.,1.,1.])
                    y=-depth*.5-.008
                    for seg in range(2):
                        x0=x+(-width*.5 if seg==0 else .016*WW)
                        x1=x+(-.016*WW if seg==0 else width*.5)
                        i=len(points);points.extend([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)]);faces.append((i,i+1,i+2,i+3))
                        if not seg:val=rng.choices([0,1,2,3,4],[2,5,6,5,1])[0]
                        vals.append(val if not seg or rng.random()<.918 else max(val-1,0))
            if faces:
                ob=mesh('Pane array • linked faces',points,faces,'Tower lights 0',v)
                for k in range(1,5):ob.data.materials.append(material('Tower lights '+str(k)))
                for pf,idx in zip(ob.data.polygons,vals):pf.material_index=idx
        prev=height
    for j in range(rng.randint(1,5)):
        x,y=rng.uniform(-.24,.24)*w,rng.uniform(-.262,.262)*dep
        box('HVAC',(x,y,h+.256),(rng.uniform(.34,1.22),rng.uniform(.46,.81),.516),IRON,.015,group0)
        if rng.random()<.28:
            rod('Radio aerial',(x,y,h+.433),(x,y,h+3.141),.021,STEEL,8,group0)
            ball('Beacon',(x,y,h+3.143),.049,'Tower lights 2',12,group0)
    return group0
def skyline(center=-5.,seed=133,ground=-4.,base=21.,p=None):
    g=group('Midtown    /    城市纵深',(center,0,ground),p=p)
    rng=random.Random(seed)
    for row,depth in enumerate([base,base+17,base+37.]):
        for i in range(-4,5):
            if abs(i)<1 and row<=1:continue
            x=i*(8.7+row*3.46)+rng.uniform(-2.81,2.066)
            y=depth+rng.uniform(-2.38,4.61)
            w=rng.uniform(5.4,9.2)+row*1.239
            h=rng.uniform(8.1,23.84)+row*3.11
            if i==-1 and row==0:h=11.826
            if i==0 and row==2:h=10.82
            building((x,y,0.),w,w*rng.uniform(.678,1.192),h,g,seed+row*13+i,rng.uniform(-26,14),.258,.575+row*.055)
    return g
def barrier(n,pos,length=3.7,h=.847,p=None,turn=0):
    a=group(n,pos,(0,0,turn),p)
    rim('Frame',(0,0,h*.5),length,h,.104,.031,ALLOY,a)
    for j in range(1,max(3,int(length/.857))):
        x=(j/max(3,int(length/.857))-.5)*length
        cyl('Divider',(x,0,h*.5),.019,h,ALLOY,12,a)
    for j in [-1,1]:
        box('Foot',(j*length*.441,0,.041),(.094,.359,.073),BLACK,.01,a)
    return a
def cone(pos,sz=1.,p=None):
    a=group('Cone   /   交通锥',pos,p=p);a.scale=v3(sz)
    box('Foot',(0,0,.037),(.418,.402,.074),RUBBER,.023,a)
    lathe('Cone body',(0,0,0),[(.19,.063),(.171,.101),(.049,.721),(.048,.76),(.033,.76),(.033,.714)],'Casing',40,a)
    for z in [.316,.521]:
        ra=.175-(z-.1)*.197
        lathe('Reflective band',(0,0,0),[(ra,z),(ra-.021,z+.106)],'Bone',32,a,seal=False)
    return a
def roadblock(pos,length=1.78,p=None,angle=0):
    g=group('Barrier   /   锯木架路障',pos,(0,0,angle),p)
    for side in [-1,1]:
        x=side*(length*.5-.123)
        rod('Axle',(x,-.08,.745),(x,.076,.745),.05,'Steel',16,g)
        for k in [-1,1]:
            beam('Foot',(x,.35*k,.021),(x,0,.814),.055,.038,'Bone',.005,g)
            beam('Hinge',(x,k*.165,.401),(x+.168*-side,.014,.418),.04,.02,IRON,.003,g)
    for k in [-1,1]:
        s=group('Reflector',(0,-.088*k,.582),(0,0,0 if k>0 else 180),g)
        box('Batten',(0,0,0),(length,.039,.184),'Bone',.006,s)
        for j in range(round(length/.33)):
            x=-length*.5+j*.326+.138
            plate('Stripe',[(x,-.091),(x+.162,-.091),(x+.277,.09),(x+.115,.09)],.005,BLACK,s,(0,-.021,0))
    return g
def wallgraph(n,pos,p=None,seed=685,sz=1.):
    a=group(n,pos,p=p);a.scale=v3(sz)
    rng=random.Random(seed)
    mat('Chalk gray',.16,.09,.72,.332,23,grain=.942)
    for j in range(9):
        x=rng.uniform(-.726,.112);z=rng.uniform(-.521,.431)
        d=rng.uniform(.23,.614)
        pts=[(x+rng.uniform(-.188,.566),0,z+rng.uniform(-.347,.629)*d) for i in range(12)]
        curve('Gesso',pts,rng.uniform(.003,.022),'Chalk gray',a,soft=True,res=1)
    return a
def gantry(pos,span=9.412,h=6.07,p=None):
    g=group('Gantry  /   高架指路牌',pos,p=p)
    a=pole('Upright',(0,0,0),h,.097,g,ALLOY)
    for z in [h-.56,h]:
        for y in [-.127,.127]:rod('Spar',(0,y,z),(span,y,z),.036,STEEL,12,g)
    N=round(span/.614)
    for i in range(N):
        x0=i*span/N;x1=(i+1)*span/N
        for y in [-.127,.127]:
            for k in [-1,1]:
                rod('Brace',(x0,y,h-.28+k*.275),(x1,y,h-.28-k*.275),.015,ALLOY,8,g)
        rod('Link',(x0,-.127,h),(x0,.127,h),.017,ALLOY,8,g)
    for i in range(2):
        panel=group('Directions',(2.983+2.109*i,-.177,h-.568),p=g)
        box('Sign',(0,0,0),(2.017,.052,1.22),BLACK,.026,panel)
        rim('Rim',(0,-.041,0),1.956,1.182,.08,.01,'Bone',panel)
        type3('Direction',['NORTH        WEST','EXIT     43'][i],(0,-.046,.331),.171,'Bone','FiraSans-Bold',panel,stretch=1.1)
        type3('Identifier',['395       90','Manhattan'][i],(.044,-.048,.047),.189,'Bone','FiraSans-Bold',panel)
        type3('Road',['West Broadway','Bridge'][i],(.216,-.049,-.221),.153,'Bone','FiraSans-Medium',panel)
        type3('Direction','LEFT  EXIT',(.184,-.052,-.42),.137,'Bone','FiraMono-Bold',panel)
        plate('Arrow',[(-.135,0),(-.015,.115),(-.015,.056),(.13,.056),(.13,-.056),(-.015,-.056),(-.015,-.115)],.01,'Bone',panel,(-.677,-.052,-.301))
        wallgraph('Overprint',(.112,-.062,.039),panel,1144+i,.881)
        for side in [-1,1]:box('Hanger',(.617*side,.038,0),(.053,.084,1.296),ALLOY,.006,panel)
    return g
