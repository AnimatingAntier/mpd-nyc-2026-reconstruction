"""Pedestrian signals and lamp arrays. LED faces use disconnected editable 3D cells.
The glyph library consists of line strokes, tuned by hand in units of the lamp aperture.
"""
from rig import *
from city import rim,plate,rounded,pole
def strokes(code):
    # x,z (-.5..+.5). The last number of each record is stroke radius.
    if code=='walk':
        return [((.06,.31),(.06,.313),.072),((.013,.176),(-.057,.015),.081),
                ((0,.203),(-.113,.154),.045),((-.113,.154),(-.19,.046),.04),
                ((.034,.158),(.131,.038),.048),((.131,.038),(.218,-.014),.032),
                ((-.049,.014),(-.257,-.323),.055),((-.023,-.018),(.13,-.134),.053),
                ((.13,-.134),(.129,-.322),.049)]
    if code=='wait':
        return [((.0,.297),(0,.301),.082),((0,.14),(0,-.051),.106),((-.128,.136),(-.133,-.044),.036),
                ((.128,.136),(.133,-.044),.036),((-.052,-.021),(-.061,-.334),.048),((.052,-.021),(.061,-.334),.048)]
    if code=='cross':return [((-.238,-.238),(.238,.238),.075),((-.238,.238),(.238,-.238),.075)]
    if code=='box' or code=='crown':
        pts=[(-.345,-.345),(.345,-.345),(.345,.345),(-.345,.345),(-.345,-.345)]
        seg=[(a,b,.028) for a,b in zip(pts,pts[1:])]
        if code=='crown':
            row=[(-.209,.095),(-.129,-.034),(0,.134),(.129,-.034),(.209,.095)]
            seg.extend((a,b,.028) for a,b in zip(row,row[1:]))
            seg.append(((-.214,-.149),(.214,-.149),.033))
        return seg
    if code=='sliver':return [((.381*cos(.06*i*pi),-.349*sin(.06*i*pi)),(.313*cos(.06*i*pi),-.249*sin(.06*i*pi)),.069) for i in range(1,16)]
    if code=='tick':return [((-.267,-.114),(-.079,-.226),.09),((-.079,-.226),(.316,.157),.092)]
    if code=='L':return [((-.123,.199),(-.123,-.202),.066),((-.123,-.202),(.147,-.202),.064)]
    if code=='fork':return [((-.213,-.186),(.213,-.186),.065),((0,-.164),(0,.141),.066),((-.164,.133),(.153,.133),.065)]
    if code=='N':return [((-.203,-.217),(-.203,.22),.047),((-.203,.22),(.195,-.217),.049),((.195,-.217),(.195,.22),.044)]
    if code=='Y':return [((0,-.237),(0,0),.05),((0,0),(.18,.22),.053),((0,0),(-.18,.22),.053)]
    if code=='full':return [((0,0),(0,.001),.466)]
    if code=='arrow':return [((-.25,0),(.25,0),.053),((0,.242),(.25,0),.058),((0,-.242),(.25,0),.058)]
    if code=='dot':return [((0,0),(0,.001),.069)]
    if code=='one':return [((0,-.26),(0,.26),.04),((-.09,.12),(0,.26),.041),((-.12,-.245),(.12,-.245),.04)]
    return []
def includes(x,z,record):
    u,v=record[0];dx=record[1][0]-u;dz=record[1][1]-v
    t=bound(((x-u)*dx+(z-v)*dz)/max(.00000001,dx*dx+dz*dz))
    return (x-u-t*dx)**2+(z-v-t*dz)**2<=record[2]**2
def leds(n,code,width,m,p,at=(0,0,0),resolution=15,ratio=.38,roundface=False):
    """One disconnected emissive cylinder face per pixel. Edit the geometry or replace a glyph."""
    key0=('leds',code,width,m,resolution,ratio,roundface)
    if key0 not in G.mesh:
        vertices=[];faces=[]
        step=width/resolution;r=step*ratio
        hz=strokes(code)
        for j in range(resolution):
            for k in range(resolution):
                x=(j+.5)/resolution-.5;z=(k+.5)/resolution-.5
                if roundface and x*x+z*z>.229:continue
                if not any(includes(x,z,line) for line in hz):continue
                i=len(vertices)
                for l in range(8):
                    theta=l*pi/4
                    vertices.append((width*x+r*cos(theta),0,width*z+r*sin(theta)))
                faces.append(tuple(range(i,i+8)))
        G.mesh[key0]=meshdata(n,vertices,faces,m)
    return create(n,G.mesh[key0],at,p=p)
def symbol(n,code,width,m,p,at=(0,0,0)):
    a=group(n,at,p=p,sz=.042)
    for pt,pt2,t in strokes(code):
        x=(pt[0]*width,0,pt[1]*width);y=(pt2[0]*width,0,pt2[1]*width)
        if (V(x)-V(y)).length<.011*width:cyl('Dot',x,width*t,.002,m,20,a,(90,0,0))
        else:
            rod('Stroke',x,y,t*width,m,10,a)
            if code in ['walk','wait','crown','box']:
                for c in [x,y]:ball('End',c,t*width,m,10,a)
    return a
def gate(o,start,end=None):
    if start is not None:scale(o,(start-.45,.0001),(start,1.))
    if end is not None:scale(o,(end-.5,1.),(end,.0001))
    return o
def shade(n,pos,w,h,depth,p,roundface=False):
    if roundface:
        pts=[(-w*.5*cos((j/32-.059)*pi),h*.5*sin((j/32-.059)*pi)) for j in range(37)]
    else:
        path=rounded(w,h,.092,7)
        pts=[(-w*.5,-h*.344)]+list(reversed(path[:16]))+[(w*.5,-h*.344)]
    vs=[];fs=[];top=max(z for x,z in pts)
    for i,(x,z) in enumerate(pts):
        ratio=bound((z+.5*h)/h)
        l=depth*(.64+.36*ratio)
        if roundface:l=depth*(.36+.64*bound((z/h+.062)/.171)**.51)
        for q,dr in [(0,1.),(-l*.93,1.014),(-l,1.013),(-l+.002,.953),(-.003,.943)]:
            vs.append((x*dr,q,z*dr))
        if i:
            for j in range(4):
                a=i*5+j;fs.append((a-5,a,a+1,a-4))
    return mesh(n,vs,fs,BLACK,p,pos,smooth=True)
def pedestrian(p,pos=(0,0,0),size=1.,phase=0,dots=False,static=False,icon='walk',upper='cross',lamp=WHITE):
    body=group('Pedestrian head / 行人灯',pos,p=p);body.scale=v3(size)
    box('Die cast shell',(0,0,0),(.572,.249,1.083),IRON,.067,body,seg=4)
    box('Back cover',(0,.145,0),(.476,.099,.984),BLACK,.037,body,seg=3)
    rim('Outer rib',(0,-.112,0),.552,1.054,.068,.012,ALLOY,body)
    box('Split lip',(0,-.133,0),(.548,.031,.028),ALLOY,.004,body)
    for s in [-1,1]:
        cyl('Boss',(0,0,s*.546),.068,.093,STEEL,24,body,b=.004)
        for z in [-.387,.378]:
            cyl('Hinge',(s*.286,-.087,z),.022,.126,ALLOY,12,body,b=.003)
        for z in [-.463,.45]:cyl('Steel lock',(s*.232,-.131,z),.014,.022,CHROME,6,body,(90,0,0))
    for row,z in enumerate([.247,-.247]):
        box('Glass',(0,-.136,z),(.483,.052,.467),GLASS,.025,body)
        rim('Rubber seal',(0,-.16,z),.471,.448,.057,.009,RUBBER,body)
        shade('Rainscreen',(0,-.153,z),.494,.473,.146,body)
        if static:parts=[(upper if not row else icon,None,None)]
        else:
            if row==0:parts=[('box',75+phase,80+phase),('crown',80+phase,92+phase),('cross',92+phase,102+phase),('wait',102+phase,None)]
            else:parts=[('walk',None,103+phase),('walk',103+phase,None)]
        for code,start,end in parts:
            if dots:o=leds('Matrix • '+code,code,.432,lamp,body,(0,-.167,z),17,.36)
            else:o=symbol('Pictogram • '+code,code,.447,lamp,body,(0,-.17,z))
            gate(o,start,end)
    box('Bottom reflector',(0,-.028,-.539),(.452,.156,.012),'Aluminium',.005,body)
    return body
def mast(x,y,id,p,r=.063):
    a=pole('Mount %02d'%id,(x,y,-2.51),3.427,r,p)
    box('Controller',(0,.04,2.249),(.25,.246,1.035),BLACK,.04,a)
    for j in range(6):box('Gill',(.128,.04,2.05+j*.036),(.007,.157,.012),IRON,.002,a)
    rod('Swivel arm',(0,0,3.154),(0,-.84,3.154),.043,ALLOY,16,a)
    for t in [.148,.648,.814]:cyl('Ferrule',(0,-t,3.154),.058,.208 if t==.148 else .051,CHROME,20,a,(90,0,0))
    for t in [1.765,2.753,3.154]:
        cyl('Guide',(0,0,t),.09,.113,ALLOY,20,a,b=.009)
    return a
def walk_array():
    from walk_drum import walk_array as assemble
    return assemble()

def three_face(p,idx,row,codes,offset=0.):
    # Three circular Fresnel apertures on a common hinge.
    pole2=group('Traffic bar / 横向三灯组 %02d'%(idx*2+row+15),p=p)
    box('Back cover',(0,.056,0),(1.089,.172,.36),BLACK,.033,pole2,seg=4)
    for k in [-1,0,1]:
        box('Bright rear lip',(.366*k,.126,.183),(.315,.022,.005),'Edge light',.003,pole2)
    for side in [-1,1]:
        box('End block',(.542*side,0,0),(.036,.177,.372),IRON,.009,pole2)
        cyl('End axle',(.574*side,.081,0),.046,.093,STEEL,20,pole2,(0,90,0))
    lenses=[]
    for j,code in enumerate(codes):
        x=(j-1)*.365
        home=group('Lamp • %d   /   独立灯头'%(j+1),(x,0,0),p=pole2)
        box('Casing',(0,0,0),(.354,.213,.371),'Lacquer',.029,home,seg=4)
        box('ID plate',(0,.114,.023),(.216,.018,.139),ALLOY,.005,home)
        for i in range(4):box('Gill',(0,.119,(i-1.5)*.034),(.192,.016,.013),IRON,.002,home)
        cyl('Light rim',(0,-.109,0),.177,.081,BLACK,52,home,(90,0,0),.009)
        cyl('Absorber',(0,-.152,0),.168,.012,'Felt',52,home,(90,0,0))
        torus('Skirt',(0,-.162,0),.167,.007,STEEL,60,home,(90,0,0),8)
        hood=shade('Visor',(0,-.166,0),.349,.352,(.145 if idx>0 and row>0 else .212 if idx>0 else .224),home,True)
        hood.data.materials[0]=material('Baffle')
        for k in [-1,1]:
            cyl('Hinge',(.173*k,-.109,.025),.013,.114,STEEL,12,home)
            ball('Rivet',(.174*k,-.127,-.105),.007,ALLOY,10,home)
        leds('Diodes • dark','full',.341,'Idle lamp',home,(0,-.163,0),15,.417,True)
        bank=group('Symbol relay    /   图形切换',(0,-.166,.0),p=home)
        a=(408+idx%4+j)
        b=(427+idx%3+j)
        c=(431+idx%3+j)
        sequence=[(None,a,('full','sliver','tick','full','full','dot','full','N')[(j+idx*3+row)%8]),(a,b,code),(b,c,('Y','one','one','N','full','dot')[(j+idx+row*3)%6]),(c,None,('one','full','dot','N','Y')[(j+row+idx+1)%5])]
        for start,end,mark0 in sequence:
            pat=leds('Display '+mark0,mark0,.342,'White cells',bank,resolution=15,ratio=.435,roundface=True)
            if mark0 not in ('full','sliver'):pat.delta_scale=v3(.937)
            if mark0=='Y':pat.rotation_euler.y=pi
            if mark0=='N' and (idx+row)%2==1:pat.rotation_euler.y=pi
            gate(pat,start,end)
        lenses.append(bank)
        for j2 in [-1,0,1]:
            ball('Pilot',(j2*.022,-.14,.173),.0052,'Dull',10,home)
    for j in [-1,1]:
        box('Clamp plate',(0,.126,.142*j),(1.147,.065,.023),ALLOY,.004,pole2)
    t=offset
    k=4.8 if idx>0 and row==1 else (3.1 if idx>0 else 0.)
    x0=(11.0 if row>=1 else 17.17) if idx<=0 else (9.43 if row==1 else 13.42)
    rotate(pole2,(385+t,(166,0,-2)),(393+t,(154,0,1)),(397+t,(149,0,4)),(401+t,(137,0,8)),(403+t,(79,0,18)),(406+t,(x0-1.9,0,33-k)),(411+t,(x0+.67,0,38-k)),(418+t,(x0,0,37-k)),(427+t,(x0-.72,0,36-k)),(442+t,(x0+.37,0,35-k)),(446+t,(x0,0,36-k)))
    return pole2,lenses
def traffic():
    s=rig('10  •  翻转式灯阵',396,445,39,.0028)
    s['glare']=.698;s['vignette']=.327;s['contrast']=1.31;s['exposure']=-.543;s['grain']=.774
    s.render.motion_blur_shutter=.338;s.cycles.adaptive_min_samples=7
    mark(396,'Folded lenses');mark(403,'Hinges');mark(415,'N Y');mark(429,'Relay');mark(438,'Interference')
    mat('Baffle',.166,.522,.336,.021,36,grain=.137)
    mat('Lacquer',.043,.721,.243,.073,26,grain=.482)
    mat('Felt',.005,.18,.517,.017,72,grain=.492)
    rimlight=emit('Edge light',1.27,.536,.337)
    power(rimlight,(396,.129),(400,.106),(404,.057),(409,.013),(415,.005))
    emit('Idle lamp',.011,.039,.271)
    emit('White cells',6.581,.714,.268)
    section('01    ·    钢管横梁')
    base=group('Semaphore array   /   同步组')
    for j in range(-12,12):
        x=j*.728
        a=pole('Service pole',(x,2.187,-2.73),6.27,.073,base)
        for z in [1.603,2.641,3.164,3.802,4.352,5.111,5.623,6.18]:
            cyl('Coupling',(0,0,z),.084,.111,ALLOY,20,a,b=.007)
        for z in [1.616,2.564,3.482,4.163,5.362]:
            rod('Span',(x,2.186,z-2.344),(x+.728,2.186,z-1.996),.018,STEEL,12,base)
            box('Timer',(x+.215,2.252,z-2.224),(.216,.151,.317),BLACK,.021,base)
        for z in [2.238,2.527]:
            rod('Feed line',(x,2.182,z),(x,-.649,z+.149),.018,CHROME,14,base)
    section('03    ·    双排三灯与摇臂')
    centers=[]
    for i in range(-4,5):
        x=i*.778+.037
        z=2.063+.311*i
        y=-i*.714-.461
        mast0=group('Pivot set  /   %02d'%(i+5),(x,y,z),p=base)
        loc(mast0,(391,(x,y,z+.491)),(396,(x,y,z+.235)),(399,(x,y,z+.193)),(409,(x,y,z+.034)),(415,(x,y,z+.028)),(422,(x,y,z+.024)),(445,(x,y,z+.056)))
        if i>0:loc(mast0,(391,(x,y,z-.013)),(396,(x,y,z-.151)),(399,(x,y,z-.173)),(403,(x,y,z-.104)))
        if i<=-1:loc(mast0,(391,(x,y,z+.871)),(396,(x,y,z+.614+max(0,-i-1)*.178)),(399,(x,y,z+.537+max(0,-i-1)*.166)),(403,(x,y,z+.288+max(0,-i-1)*.153)))
        for row in ([-1,0,1] if i in [1,2] else [0,1]):
            dropdown=group('Drop link',(.149*row,.012,-.478*row),p=mast0)
            sh=3.544*i+row*4.162-2.383
            table=[['full','one','N'],['full','N','full'],['one','N','sliver'],['one','Y','tick'],['full','dot','N'],['full','dot','N']]
            codes={(-2,0):['full','tick','fork'],(-2,1):['one','full','N'],(-1,0):['full','fork','full'],(-1,1):['N','tick','N'],(0,0):['full','one','N'],(0,1):['N','Y','Y'],(1,-1):['sliver','dot','full'],(1,0):['full','fork','full'],(1,1):['full','Y','N'],(2,0):['full','one','dot'],(2,1):['N','Y','one']}.get((i,row),table[(i+row*3+6)%6])
            head,lamps=three_face(dropdown,i,row,codes,sh)
            if row==1:centers.append(lamps[1])
            for j in [-1,1]:
                x1=.492*j
                beam('Cantilever',(x1,2.734,1.001),(x1,.219,.0),.035,.052,ALLOY,.005,dropdown)
                rod('Adjuster',(x1,.174,.016),(x1,1.37,.978),.013,CHROME,14,dropdown)
            cyl('Axle',(0,.163,0),.046,1.21,STEEL,24,dropdown,(0,90,0))
            if row:
                rod('Link bar',(.597,.089,.0),(.502,.086,.57),.023,STEEL,12,dropdown)
        for j in range(4):
            y0=.23*j+.239
            rod('Slit strip',(-2.561,y0,.478+j*.141),(.187,y0,.478+j*.141),.013 if j else .021,CHROME,12,mast0)
        cord('Drop loop',(-.187,.217,.346),(.11,.184,-.586),.421,.008,BLACK,mast0)
    section('05    ·    焦外灯位')
    for x in [-2.,1.1,2.6,3.61]:
        for z in [2.24,2.626,2.883]:
            rod('Gleam',(x-1.112,.166,z),(x+.383,.143,z+.089),.006,'Dull',12)
    reverse=area('Return under lamps',(-.124,-2.443,1.328),(.697,-.014,2.238),32.,3.342,.172)
    power(reverse,(396,31.),(400,26.),(405,1.96),(415,.254))
    line=area('Casing glint',(-.133,-2.044,2.597),(-.288,-.259,2.231),12.,5.216,.051)
    power(line,(396,21.),(399,18.),(405,.3))
    area('Upper graze',(2.346,-1.51,2.754),(.851,-.467,2.016),27.1,1.143,.49)
    area('Post edge',(.295,2.632,1.417),(-.11,1.613,1.344),10.81,2.683,.216)
    area('Right rim',(3.877,-1.492,3.265),(.643,-.714,2.631),86.,2.236,.411)
    area('Chase',(2.672,1.892,1.113),(.612,-.836,1.814),43.,2.276,.72)
    area('Left blade',(-3.386,1.631,3.614),(-.392,-.828,2.634),29.,3.217,.267)
    area('Floor strip',(.717,1.126,.634),(.63,-.813,1.847),19.,3.78,.041)
    area('Top ribbon',(.673,-.391,4.265),(.013,-.561,2.013),18.,3.04,.081)
    area('Wall raking',(5.812,1.101,1.332),(1.138,2.731,1.341),16.,.913,2.61)
    area('Gloss bar',(1.819,-.467,3.448),(.066,0,2.316),17.,2.744,.072)
    area('Reflected end light',(3.832,1.826,1.724),(.726,-.172,1.842),84.,.197,1.629)
    area('Back stop strip',(-1.317,1.472,2.982),(.104,-.269,2.311),14.3,2.873,.054)
    area('Hinge strips',(-.615,-1.916,2.963),(.129,.172,2.61),6.6,2.461,.081)
    area('Hood edges',(2.181,-3.711,1.242),(.847,-1.513,2.141),35.,2.733,.141)
    area('Hood tops',(2.419,-2.451,3.204),(.997,-1.751,2.317),26.,1.733,.071)
    p=area('Early reflection',(2.117,-3.677,1.336),(.54,-1.224,2.611),32.,1.341,.219)
    power(p,(396,129.),(401,93.),(407,.41))
    for f,x,zc,w,dist,ya,e,focus in [(396,-.367,1.157,3.478,5.481,-2.262,.625,1.672),(402,-.14,1.273,3.715,5.612,-1.244,.458,1.418),(411,.063,1.987,3.984,5.747,-.877,.537,.243),(421,.041,1.986,3.963,5.817,-.544,.651,.197),(430,-.026,1.997,3.957,5.89,-.346,.715,.221),(445,-.393,2.067,3.883,5.971,-.251,1.477,.432)]:
        cb=camera(ya,e,w,.5,.5,(x,0,zc),dist=dist,frame=f,aperture=.412 if f>=411 else 6.76)
        cb.data.dof.keyframe_insert(data_path='aperture_fstop',frame=local(f))
        cb.data.dof.focus_distance=dist+focus-(1.645 if f<406 else 1.167)
        cb.data.dof.keyframe_insert(data_path='focus_distance',frame=local(f))
    for j in [2,4,5,6]:
        a=centers[j]
        fx('Signal horizontal breakup','shred',(0,0,0),a,w=.556 if j==5 else .359,h=.315,seed=253+j,amount=[(426+j,0.),(435+j,.521),(445,1.15)])
    fx('Upper alias','shred',(.817,-.141,2.639),w=.484,h=.138,seed=73,amount=[(436,0.),(445,.938)])
    for j in range(2):
        fx('Smear sweep','ripple',(-1.29+j*1.514,-.99,1.214+j*.578),w=.854,h=.409,seed=517+j,amount=[(436+j,0.),(442+j,.61),(445,1.021)])
    blade=area('Side ribbon',(.417,-.851,.033),(-.327,.295,1.965),76.,2.146,.157)
    power(blade,(396,19.7),(401,18.8),(405,9.3),(409,.18))
    lip=area('Strip on hinge',(3.916,-1.034,1.467),(0,.327,1.765),56.,.193,2.647)
    power(lip,(396,84.),(402,43.1),(409,2.35))
    key0=area('Long nose reflector',(3.216,-2.643,1.239),(.39,-.871,2.267),32.,.161,2.084)
    power(key0,(396,78.4),(400,66.6),(409,1.26))
    for j in range(-5,5):
        x=j*.769
        rod('Signal rail edge',(x-.399,2.138,.724),(x+.359,2.142,1.113),.007,CHROME,10)
    f0=area('Louver rim',(-1.274,-.416,2.959),(-.516,.194,2.218),8.71,1.98,.029)
    power(f0,(396,.47),(410,2.116),(420,16.4),(445,8.7))
    renderbar=emit('Trailing edges',1.67,.126)
    power(renderbar,(396,.01),(406,.05),(413,2.73),(428,2.49),(445,1.98))
    for j,(a,b) in enumerate([((-2.17,.831,2.623),(-.214,.367,2.549)),((-1.327,.39,2.888),(-.413,.228,2.618)),((-1.179,-.021,2.632),(.082,.168,2.743)),((-1.171,.241,2.66),(.722,.121,2.757))]):
        rod('Arc strip',a,b,.0059,renderbar,10)
    board('Backdrop haze','sky',.872,.721,near=6.723,fall=3.866,hot=.218,cold=.007,amount=[(396,.009),(405,.201),(417,.834),(445,.884)],seed=7,speed=.148,bokeh=.00684,spread=.087)
    custom(s,'exposure',(396,-.071),(403,-.697),(407,-.938),(419,-.695),(431,-.586),(445,-.294))
    area('Lower graze',(1.811,-1.524,.903),(.025,-.863,2.121),12.,1.82,.468)
    ribbon=area('Specular ribbon',(1.217,-.197,2.783),(.87,.672,2.548),18.,2.346,.087)
    power(ribbon,(396,.0),(406,.01),(413,11.4),(425,16.),(445,13.))
    for j,u,v in [(0,.777,.661),(1,.591,.611),(2,.974,.056),(3,.347,.943)]:
        board('Dropout %d'%j,'breakup',u,v,w=.204 if j<2 else .176,h=.067 if j==2 else .116,cell=1.263,seed=831+j,amount=[(433+j,0.),(440+j,.34),(445,1.098)])
    board('Partial horizontal failure','breakup',.262,.944,w=.173,h=.102,cell=.812,seed=579,amount=[(436,0.),(441,.674),(445,.993)])
    board('Lens scatter','diffusion',.5,.5,radius=.00153,soft=.371,halo=.163,flare=.053,amount=.916)
    finish(frame=419)
