"""42–44. A rail carries five programmable signs. Individual faces move on
separate bearings. The arms nest as the lens climbs. Flame, wrist and shaft are
arrays of real lamp faces, each face a disconnected cell.
"""
from rig import *
from corona import metal,EDGE,ZINC,CASE,LUG,REF,MASK
from case import nickel
from shelter import uvmesh,paper
from street import roadblock,building,cone,pavement,asphalt
from pedal import bike,catchlight,palette_cycle
from actuators import rubble,chips,stone
import numpy as np
LABELS=['05_Atlas','06_Peace','07_Lady','08_Proof','09_Supra','10_Store','11_Twelve','12_Pollen']
def inks():
    for i,file in enumerate(LABELS):
        if file not in G.m:paper(file,file,.483,.32,.718,.12)
def card(p,pos,w,h,idx=0,turn=0):
    if idx in [0,1,6]:
        vs=[(.5*w*cos(i*TAU/40.),0,.5*h*sin(i*TAU/40.)) for i in range(40)]
        uv=[(x/w+.5,.5-z/h) for x,y,z in vs]
    else:
        rng=random.Random(21+idx)
        uv=[(.017,.0),(.836,.0),(.919,.034),(.986,.0),(1.,rng.uniform(.16,.28)),(.989,.948),(.976,1.),(.671,.987),(.584,.962),(.578,.989),(0.,1.),(.0,.617),(.042,.582),(.0,.565)]
        vs=[(w*(x-.5),0,h*(.5-y)) for x,y in uv]
    m=LABELS[idx]
    q=uvmesh('Sticker   /   '+m,vs,[tuple(range(len(vs)))],uv,m,p)
    q.location=pos;q.rotation_euler.y=rad(turn)
    return q
def tag(p,x,z,sz,alfa,m,y=-.002):
    a=group('Grease pencil',(x,y,z),(0,alfa,0),p)
    for path in [[(-21,9),(-7,10),(-20,-4),(-3,3),(-11,-10)], [(-4,14),(-7,-6),(3,14),(4,-6),(8,7),(14,5),(-2,-9)],[(15,11),(26,13),(13,5),(22,1),(7,-5)], [(-25,-12),(-11,-10),(11,-8),(23,-11)], [(-18,14),(-9,-15)],[(7,13),(19,-11)]]:
        curve('Tag stroke',[(u*.02*sz,0,v*.02*sz) for u,v in path],.016*sz,m,a,res=2)
    return a
def painted():
    metal();inks();chips()
    nickel('Galvanised steel',.402,.382,24.,.317)
    nickel('Ground case',.193,.403,14.4,.293)
    nickel('Cable way',.054,.423,17.1,.32)
    mat('Tar sticker',.016,.262,.326,.132,121.,grain=.73)
    mat('Off Louver',.0016,.526,.447,.012,367.,spec=.12)
    for n,level in [('Louver',4.916),('Flicker',4.493),('Test white',3.741),('Dim type',.021)]:
        m=emit(n,level,.174,.427)
        if hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'
def polygon_mask(x,y,path):
    inside=np.zeros_like(x,dtype=bool)
    for (u,v),(a,b) in zip(path,path[1:]+path[:1]):
        if v==b:continue
        inside^=((v>y)!=(b>y)) & (x<(a-u)*(y-v)/(b-v)+u)
    return inside
def cellmesh(p,n,key,pixels,mat0='Louver',dot=.428):
    if key not in G.mesh:
        vs=[];fs=[]
        for x,z in pixels:
            i=len(vs)
            for j in range(10):
                a=j*TAU/10
                vs.append(((x+dot*cos(a))*.00694,0,(z+dot*sin(a))*.00694))
            fs.append(tuple(range(i,i+10)))
        G.mesh[key]=meshdata(n,vs,fs,mat0)
    return create(n,G.mesh[key],p=p)
def glyph(p,id0,animate=True):
    # Geometry is drawn by the sign painter in pitch units. y is positive up.
    z,x=np.mgrid[-32:33,-31:32].astype('float64')
    x+=.024*np.mod(z,2)+2.
    def mid(n,shapes,m='Louver'):
        lit=np.zeros_like(x,dtype=bool)
        for path in shapes:lit|=polygon_mask(x,z,path)
        return cellmesh(p,n,'ML '+n,zip(x[lit]-2,z[lit]),m)
    mid('01  •  Fluted grip',[[(-2.,-21.4),(2.2,-21.4),(2.,-30.3),(.3,-31.1),(-1.8,-30.1)],
        [(-6.75,.6),(6.57,.6),(5.34,-1.2),(2.23,-2.),(.48,-4.6),(-1.45,-5.6),(-4.74,-3.)],
        [(-5.,-1.48),(-3.,-3.),(-1.,-3.),(0.,-5.88),(-1.24,-7.28),(-4.26,-4.36)]])
    mid('02  •  Torch parapet',[[(-10.18,8.77),(10.25,8.77),(9.62,6.25),(-9.69,6.25)],
        [(-8.,5.28),(8.6,5.36),(8.09,4.68),(-7.99,4.68)],
        [(-7.,1.47),(7.,1.47),(7.,2.35),(-7.,2.35)]]+
        [[(i*3.04-1.,5.89),(i*3.04+.92,5.89),(i*2.44+.98,2.01),(i*2.44-.65,2.01)] for i in range(-2,3)]+
        [[(s*6.7,5.65),(s*8.41,5.65),(s*6.26,2.17),(s*5.7,2.17)] for s in [-1,1]])
    mid('03  •  Thumb and wrist',[[(-1.32,-10.28),(.21,-6.28),(3.06,-4.18),(7.55,-3.63),(10.51,-5.27),
        (13.78,-9.7),(15.13,-14.28),(20.35,-17.9),(20.64,-20.61),(17.96,-24.7),(12.14,-20.88),
        (7.98,-23.53),(4.56,-23.71),(3.18,-21.52),(2.93,-18.68),(5.57,-16.69),(4.04,-14.83),(4.01,-10.51),
        (6.15,-9.8),(5.75,-9.16),(3.06,-9.65),(1.69,-11.34),(-.38,-11.61)],
        [(7.34,-24.66),(12.23,-21.93),(17.05,-25.42),(13.03,-30.41),(11.56,-30.31)],
        [(1.84,-11.85),(3.36,-10.82),(3.23,-14.86),(3.98,-15.36),(1.78,-15.11)]])
    mid('04  •  Finger tips',[[(-8.67,-4.13),(-7.38,-3.41),(-1.56,-5.74),(-2.01,-8.74),(-7.91,-7.47),(-8.9,-6.48)],
         [(-8.56,-9.31),(-7.03,-8.53),(1.73,-11.21),(1.51,-13.77),(-.86,-13.53),(-7.93,-12.31),(-8.94,-11.11)],
         [(-8.47,-14.91),(-7.18,-13.89),(1.85,-15.11),(2.77,-16.22),(1.94,-17.83),(-7.81,-16.94),(-8.69,-16.49)],
         [(-7.96,-18.64),(-6.91,-18.31),(1.91,-19.39),(1.78,-20.72),(.69,-21.62),(-6.91,-21.11),(-8.07,-20.21)]])
    # Eight intervals of folding fire, stepped in time like the controller on a public sign.
    bank=[]
    for i in range(8):
        t=TAU*i/8;wind=sin(t)
        tip=28.94+2.03*cos(t-.45)
        k=4.66*wind+2.29
        matrix=[[(-9.,10.12),(-9.57,12.83),(-8.21,16.39+wind*2.),(-5.31,19.32+wind*2.5),(-2.83,22.6-2.1*wind),
            (-3.74+wind*2.46,25.64-2.*wind),(-1.05+wind*2,23.56-2*wind),(-1.17+wind*.8,21.04-2.3*wind),
            (k,tip-4.6),(k-2.26,tip),(k+1.87,tip-2.74),(k+2.5,tip-5.7),(k+1.65,tip-9.01),
            (2.32-1.*wind,16.97),(7.13,19.06+sin(t*2)*2),(7.95,22.+2.09*sin(t*2)),(9.5,18.4+1.8*sin(t*2)),
            (8.84,15.57),(8.02,14.17),(10.29,15.8),(7.62,10.01),(1.07,10.31),(2.55+wind,14.95),
            (1.04+wind,16.64),(0.,15.04),(-1.24,13.18),(-1.67,16.54),(-5.73,10.05)]]
        matrix.append([(-7.31,11.97),(-7.45,15.21),(-2.82,19.46),(.23,22.+wind*1.33),(k+1.,tip-3.87),(3.441+wind,19.71),(.139,17.77),(-3.97,14.26),(-4.03,13.37)])
        for j in range(2):
            a=(-1)**j*(7.69+2.49*cos(.62*t+j*5.))
            b=16.21+j*4+1.66*cos(t+2.89*j)+.56*i%2.
            matrix.append([(a-.89,b),(a+.48,b+1.98),(a+1.19,b-.41)])
        bank.append(mid('05  •  Flame %02d'%i,matrix,'Flicker'))
    if animate:
        for k,layer in enumerate(bank):
            seq=[]
            for f in range(G.lo-3,G.hi+3):
                live=(int((f-1440)*.832)+id0)%8==k
                prior=(int((f-1441)*.832)+id0)%8==k
                if f==G.lo-3:seq.append((f,1. if live else .00002))
                elif prior!=live:seq.extend([(f-.61,1. if prior else .00002),(f-.39,1. if live else .00002)])
            scale(layer,*seq)
    else:
        for i,c in enumerate(bank):c.hide_render=c.hide_viewport=i!=(id0%8)
    return bank

PITCH=.526
LEVEL=1.317
CENTRE=.744
# Positions in guide-pitch units. The lower sign leads all four returns.
OFFSET=[(1478,0.),(1483,.002),(1485,.057),(1488,.19),(1490,.341),(1491,.543),(1492,.759),(1493,1.075),
        (1494,1.846),(1495,2.87),(1496,3.49),(1497,3.91),(1498,4.04),(1500,3.988),(1504,4.),(1512,4.)]
def travel(index,fraction):
    if index==0:return fraction
    # Swivel arm lags the carriage. The longer links park behind the leading head.
    clearance=(1.-fraction*.25)*index
    return fraction+clearance
def beacon(p,idx,animate=True):
    q=group('Head   •   %02d   /   滑架'%(idx+1),(0,0,LEVEL+PITCH*idx),p=p)
    hub=group('Bearing %02d   /   回转轴'%idx,(CENTRE,0,0),p=q)
    if animate:
        # Approach at different speeds, then lock the five masks facing the street.
        entry=1479-idx*4.553
        rotate(hub,(entry-19,(0,0,-79.)),(entry-13,(0,0,-72.)),(entry-8.4,(0,0,-56.)),(entry-3.9,(0,0,-22.)),(entry,(0,0,4.)),(entry+3.2,(0,0,-1.27)),(entry+6.,(0,0,0.)))
        loc(q,*[(f,(0,0,LEVEL+PITCH*travel(idx,t))) for f,t in OFFSET])
        # Individual nested brackets move in depth, no cut or duplicated plate is used.
        loc(hub,*[(f,(CENTRE,.066*idx*smooth(.048,2.6,t),0)) for f,t in OFFSET])
        if idx>0:
            scale(hub,*[(f,(1.-.029*idx*smooth(2.4,3.984,t),1.-.14*idx*smooth(1.40,3.78,t),
                         max(.19,1.-.207*idx*smooth(2.42,3.938,t)))) for f,t in OFFSET])
    face=group('Lantern %02d   /   防雨外壳'%idx,p=hub)
    plate('Rear casting',rounded(.47,.466,.046,8),.16,'Cable way',face,(0,.023,0),b=.006)
    plate('Front lip',rounded(.508,.502,.043,9),.061,'Ground case',face,(0,-.079,0),b=.004)
    dark='Off Louver'
    if G.lo==1460 and idx<4:
        # A passing reflection over the glass. The light is carried on the bearing,
        # so the blast has the true shape of the face even when it turns edge-on.
        dark=emit('Arc reflection %d'%idx,.0,.0016,.395,.526)
        if hasattr(dark.cycles,'emission_sampling'):dark.cycles.emission_sampling='NONE'
        center=1470.31-idx*4.67
        power(dark,(center-4,.0),(center-2.1,.147),(center-1.16,2.747),(center,17.31 if idx==2 else 2.911 if idx else 1.376),
              (center+.92,11.37 if idx==2 else 1.316),(center+2.377,.176),(center+3.46,.041),(center+4.791,.0))
    plate('Seal',rounded(.492,.494,.037,10),.013,dark,face,(0,-.113,0),b=.002)
    rim('Brushed frame',(0,-.113,0),.491,.488,.041,.0049,EDGE,face)
    rim('Soot line',(0,-.117,0),.477,.471,.038,.0027,MASK,face)
    for side in [-1,1]:
        for s in [-1,1]:
            cyl('Pin',(.244*side,-.077,.164*s),.0106,.058,LUG,14,face)
            cyl('Eyebolt',(.173*side,-.076,.247*s),.012,.033,EDGE,8,face)
        cyl('Shoulder',(0,0,.239*side),.057,.044,ZINC,20,face,b=.005)
        for j in range(7):box('Air slots',(.233*side,.036,(j-3)*.042),(.01,.096,.016),RUBBER,.005,face)
    sideglow=emit('Lantern trim %d'%idx,.047,.417,.237,.771)
    if hasattr(sideglow.cycles,'emission_sampling'):sideglow.cycles.emission_sampling='NONE'
    if G.lo==1460:
        power(sideglow,(1460,.076),(1463+idx,.143),(1466+idx,1.23),(1471+idx,.27),(1474+idx,.834),(1479,.127))
    else:power(sideglow,(1480,.314),(1486,.941),(1492,.41),(1498,.67),(1510,.741))
    curve('Casing edge',[(.193,-.117,-.244),(.227,-.117,-.236),(.242,-.117,-.21),(.244,-.117,.197),(.239,-.117,.229),(.217,-.117,.244),(.184,-.117,.244)],.0029,sideglow,face,soft=True)
    display=group('LED array   /   第 %d 块'%(idx+1),(0,-.121,0),p=hub,sz=.065)
    display.scale=(1.009,1.,.976)
    glyph(display,idx,animate)
    return hub,display
def rail(p,idx,animate=True):
    q=group('Support %02d  /  联动连杆'%idx,(0,0,LEVEL+PITCH*(idx-.5)),p=p)
    if animate:
        loc(q,*[(f,(0,.028*idx*smooth(.6,4.,t),LEVEL+PITCH*(idx-.5+(5-idx)*t/5))) for f,t in OFFSET])
        if idx in [1,2,3,4]:
            scale(q,*[(f,(1.,1.,max(.000037,1.-.999963*smooth(3.921,3.975,t)))) for f,t in OFFSET])
    cyl('Runner',(0,0,0),.109,.088,'Cable way',36,q,b=.006)
    rod('Lug',(.057,0,0),(.461,0,0),.024,'Cable way',20,q,.003)
    rod('Rod',(.27,0,.0),(.84,0,0),.029,CASE,24,q,.003)
    for x in [.38,.496,.53,.769,.828]:
        cyl('Bearing ring',(x,0,0),.033,.014,ALLOY,24,q,(0,90,0),.002)
    cyl('Spindle',(CENTRE,0,0),.04,.069,IRON,24,q,b=.004)
    if animate and G.lo>1479 and 0<idx<5:
        for part in q.children:
            key(part,'hide_render',[(1496,False),(1497,True)])
            key(part,'hide_viewport',[(1496,False),(1497,True)])
    return q
def inputbox(p):
    p=group('Electrical switch unit   /   信号箱',(-.299,.036,1.467),(0,0,-37),p)
    p.scale=(1.161,1.06,1.024)
    w=.263;h=.942
    box('Back plate',(0,0,0),(w,.248,h),'Cable way',.009,p)
    box('Hinged lid',(0,-.116,0),(w+.005,.031,h-.012),'Ground case',.006,p)
    rim('Lid rivet seam',(0,-.134,0),w-.009,h-.019,.011,.0033,EDGE,p)
    box('Rain cap',(0,0,h/2),(w+.028,.296,.014),ALLOY,.0036,p)
    for s in [-1,1]:
        cyl('Galvanised latch',(-w*.48,-.133,s*.348),.008,.109,CASE,16,p)
        for j in range(4):
            box('Fin',(s*.134,.011,.296-j*.025),(.011,.129,.013),LUG,.003,p)
    cyl('Roof fastening',(0,0,.487),.027,.022,ALLOY,8,p,b=.004)
    for i,(x,z,u,v,idi,ang) in enumerate([
        (-.056,.326,.098,.129,3,-3),(.038,.302,.112,.053,5,19),(.021,.261,.073,.092,7,-12),(.101,.192,.077,.034,5,82),
        (-.052,.147,.082,.028,5,-16),(.063,.014,.102,.046,4,-19),(-.009,.031,.069,.06,2,-10),(.068,-.048,.049,.065,0,17),
        (-.071,-.091,.045,.056,6,-23),(.046,-.178,.061,.07,6,24),(-.034,-.291,.119,.032,4,-32),
        (-.007,-.332,.099,.076,3,-33),(-.022,-.341,.104,.041,4,16),(.016,-.391,.066,.022,5,-22),(.11,.403,.072,.093,0,10)]):
        card(p,(x,-.1351-.00029*i,z),u,v,idi,ang)
    tag(p,-.035,.092,.132,-18,'Sticker',-.143)
    tag(p,.052,.116,.083,-12,'Paper',-.147)
    tag(p,-.049,-.223,.089,17,MASK,-.146)
    type3('Scrawl','A21',(-.064,-.147,-.371),.032,REF,p=p,rot=(90,-7,0),depth=.00031)
    # Salt, rain streaks and torn adhesive.
    rng=random.Random(352)
    for j in range(63):
        x=rng.uniform(-.126,.126)
        w0=rng.uniform(.00072,.00212)
        z=rng.choice([.46,-.461, .411,-.442])
        k=1. if z<0 else -1.
        curve('Peeling varnish',[(x,-.149,z),(x-.0011,-.149,z+k*.021),(x-.00251,-.148,z+k*rng.uniform(.019,.113))],w0,rng.choice([LUG,ALU,'Cable way',EDGE]),p,res=0)
    cord('Ground tail',(-.074,-.161,-.077),(-.02,-.189,-.467),.032,.0049,CABLE,p)
    return p
def greenroom(p):
    u=group('Blades   /   街牌',(0,0,LEVEL+4*PITCH),p=p)
    for k in [0,1]:
        v=group('Cross  •  '+['GREENE','BROOME'][k],(0,-.009 if not k else .043,.199 if not k else -.017),(0,-3.47 if not k else 2.69,-22 if not k else 1.741),u)
        w=.667 if not k else .711
        origin=-(w*.5+.023) if not k else (w*.5+.051)
        mat1='Tar sticker'
        plate('Blade',rounded(w,.204,.0098),.014,mat1,v,(origin,0,0),b=.003)
        rim('Reflective border',(origin,-.009,0),w-.008,.193,.0094,.0039,REF if not k else ZINC,v)
        t=('GREENE','BROOME')[k]
        mat2='Test white' if not k else 'Dim type'
        x=-.453 if not k else (.32 if G.lo>1479 else .333)
        type3(t,t,(x,-.011,-.018),.31 if not k else .316,mat2,'FiraSans-Bold',v,stretch=.508 if not k else .57,depth=.00069,tracking=.912)
        if k and G.lo>1479:box('Pole cast shadow',( .123,-.014,.0),(.097,.006,.194),'Tar sticker',.001,v)
        type3('Top line','NEW YORK CITY' if k else 'MOTION    PLUS    DESIGN',(x-.012,-.011,.071),.032,REF if not k else ALLOY,'FiraSans-Bold',v,stretch=.941,tracking=1.184)
        if not k:
            for j,(x,z,width,height,index,ang) in enumerate([(-.361,.003,.105,.176,7,-3),(-.27,-.036,.174,.136,3,-21),(-.181,.04,.177,.09,5,-20),(-.241,-.042,.119,.119,0,-3),(-.339,-.042,.164,.037,5,-50),(-.297,.038,.142,.041,5,-46)]):
                card(v,(x,-.012-.00069*j,z),width,height,index,ang)
            tag(v,-.128,-.048,.073,-2,REF,-.021)
        cyl('Clamp',(0,0,0),.107,.044,ZINC,40,v,b=.005)
    return u
def column(p,animate=True):
    cyl('Signal pole',(0,0,2.931),.096,5.863,'Galvanised steel',52,p,b=.006)
    lathe('Plinth',(0,0,0),[(.243,0),(.246,.027),(.217,.073),(.186,.472),(.177,.524),(.116,.562),(.105,.581)],'Ground case',12,p,smooth=False)
    for z in [.064,.514,.564,.608,.837,1.643,2.371,3.019,3.148,3.41,3.502,3.719,3.842,4.92]:
        cyl('Compression wrap',(0,0,z),.098,.045 if z>2. else .031,LUG,48,p,b=.002)
    for z in [1.106,1.698]:
        beam('Steel stays',(-.289,.038,z),(.312,.038,z),.054,.032,ALLOY,.006,p)
    inputbox(p);greenroom(p)
    for j in range(5):
        k=group('Driver module',(.279,.258,LEVEL+j*PITCH),(0,0,-21),p)
        box('Timer switch',(0,0,0),(.231,.195,.434),'Ground case',.025,k)
        for a in [-1,1]:
            cyl('End bolt',(0,0,.218*a),.061,.045,'Cable way',12,k,b=.004)
        card(k,(0,-.099,-.098),.116,.061,4,-16)
        cyl('Thumb screw',(.057,-.101,-.14),.015,.015,'Ground case',18,k,(90,0,0))
        if animate and j<4:
            loc(k,*[(f,(.279,.258,LEVEL+PITCH*travel(j,t))) for f,t in OFFSET])
            scale(k,*[(f,max(.0001,1.-smooth(1.79+.301*j,2.52+.34*j,t))) for f,t in OFFSET])
    for i in range(6):rail(p,i,animate)
    return [beacon(p,i,animate) for i in range(5)]

def receptacle(p):
    q=group('Dustbin  /  不锈钢垃圾筒',(-.601,-.097,.0),p=p)
    lathe('Stainless bottom',(0,0,0),[(.281,0.),(.302,.026),(.318,.06),(.318,.113),(.272,.122)],'Ground case',60,q)
    cyl('Inner bag',(0,0,.431),.269,.708,BLACK,40,q,b=.018)
    for i in range(28):
        a=group('Perforated baffle',(0,0,0),(0,0,i*360/28),q)
        for s in [-1,1]:
            beam('Outer strip',(.292,.018*s,.084),(.295,.018*s,.754),.018,.023,'Galvanised steel',.003,a)
            beam('Flared top',(.295,.018*s,.754),(.34,.019*s,.912),.019,.023,'Galvanised steel',.003,a)
    for z,r,h in [(.1,.317,.061),(.713,.309,.023),(.841,.333,.032),(.938,.352,.017)]:
        cyl('Ring band',(0,0,z),r,h,'Ground case',64,q,b=.008)
        torus('Folded lip',(0,0,z+h*.44),r-.005,.009,EDGE,64,q)
    cyl('Opening',(0,0,.946),.332,.005,BLACK,48,q)
    ss=[(-.017,-.007,.98),(.047,-.031,1.076),(.172,-.023,1.042),(.151,-.045,.974),(.203,-.126,.95),(.01,-.097,.95)]
    mesh('Trash • folded page',ss,[(0,1,2,3),(0,3,4,5)],'White',q)
    return q
def stage(num):
    lo,hi,label,sp={42:(1460,1479,'街角火炬信号',57),43:(1480,1493,'火炬灯箱',51),44:(1494,1510,'灯箱收拢',51)}[num]
    s=rig(str(num)+'  •  '+label,lo,hi,sp,.0018)
    s['glare']=.601;s['vignette']=.243;s['contrast']=1.224;s['exposure']=-.313
    s.render.motion_blur_shutter=.258 if num==42 else .108
    s.cycles.adaptive_min_samples=9;s.cycles.adaptive_threshold=.049
    painted()
    section('01    ·    立杆与滑动轴承')
    p=group('Programmable crossing   /   火炬组')
    lamps=column(p)
    section('02    ·    垃圾桶与反光纸片')
    bin0=receptacle(p)
    bin0.location.x=-.584
    bin0.scale=(.961,.961,.949)
    section('03    ·    路灯反射与光带')
    area('Left glissando',(-3.043,-.995,2.739),(-.117,-.084,1.86),206.,1.268,3.48)
    area('Axle lights',(-1.163,.836,2.641),(-.148,.041,2.),48.,.451,2.36)
    area('Low edge',(-1.354,-.879,.167),(-.429,-.11,1.16),38.,.87,.136)
    area('Lower lamp bounce',(.375,-.439,.251),(-.29,0,.894),4.7,.374,.071)
    area('Grazing tab',(2.48,.54,2.194),(.447,0,2.186),31.16,.113,3.626)
    catchlight('Distant strip',(1.832,.752,2.29),(.24,0,1.68),.18,3.6,1.18)
    catchlight('Lamp rim',(-1.983,-1.294,2.312),(-.1,0,2.16),.182,4.56,1.7)
    # Separate the bin from the pole lights so its sunward half alone catches the flare.
    steel=bpy.data.collections.new('Light receivers • supporting pole')
    for item in p.children:
        if item==bin0:continue
        for child in [item]+list(item.children_recursive):
            if child.type in ('MESH','FONT','CURVE'):steel.objects.link(child)
    for lamp in G.lights.objects:
        if lamp.type=='LIGHT':lamp.light_linking.receiver_collection=steel
    basket=bpy.data.collections.new('Light receivers • outer basket')
    for child in bin0.children_recursive:
        if child.type in ('MESH','FONT','CURVE'):basket.objects.link(child)
    for lamp in [area('Bin glimmer',(-1.076,-.771,.811),(-.601,-.247,.613),7.651,.081,1.271),
             area('Bin side',(-1.127,.317,.481),(-.477,-.041,.597),21.03,.137,.61)]:
        lamp.light_linking.receiver_collection=basket
    if num==42:
        catchlight('Wet exposure',(-1.03,-1.004,1.492),(.39,.0,2.035),.468,1.91,7.41)
        catchlight('Moving strip',(-.044,-1.192,2.392),(.369,.0,2.25),.133,2.772,3.74)
        wide_stage(p,s,lamps,bin0)
    else:close_stage(p,s,lamps,num)
def close_stage(p,s,lamps,num):
    section('04    ·    隔街窗口与景深')
    # Separated point sources resolve into lens-shaped specular circles in the long lens.
    rng=random.Random(816)
    bokeh=group('Distant focal plane   /   虚焦灯光')
    for k in range(5):
        m=emit('Office lamp '+str(k),[.31,.98,4.1,14.7,64.][k])
        if hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'
    for i in range(141):
        y=rng.uniform(10.7,21.21)
        x=(-.931+rng.gauss(0,.143) if i<107 else 1.051+rng.gauss(0,.137))*(y+5.917)/5.917-.023*y+.288
        z=rng.uniform(-3.,8.57)
        radius=rng.uniform(.044,.107)
        ball('Distant window',(x,y,z),radius,'Office lamp '+str(rng.randrange(0,5 if i<107 else 3)),16,bokeh)
    # Keep the far tower just inside the narrow field during the quick up-tilt.
    for f,t in OFFSET:
        loc(bokeh,(f,(0,0,t*.936)))
    for i in range(5):cord('Catenary',(0,12.,4.26+(.08*i)),(6.61,11.,8.604),1.741+.187*i,.014,ALU,off=.311*i)
    for f,a in OFFSET:
        v=np.interp(f,[1478,1483,1488,1490,1491,1492,1493,1494,1495,1496,1497,1498,1500,1504,1512],
                   [.556,.56,.544,.537,.535,.546,.562,.589,.52,.509,.539,.583,.601,.616,.621])
        z0=LEVEL+PITCH*a
        cb=camera(-1.37,3.05-2.12*a,2.293,.698,v,focus=(CENTRE,-.121,z0),dist=5.917,frame=f,aperture=1.227)
    board('Mist','sky',.617,.49,w=.747,h=.916,hot=.311,cold=.024,spread=.219,seed=65,amount=.941,near=6.597,fall=2.116,bokeh=.0058,speed=.133,use_coverage=1)
    spot('Wet paper',(-.759,-.494,.819),(-.529,-.04,.986),49.,21.,.036,.51)
    spot('Sticker wash',(-.716,-.433,2.084),(-.371,-.107,1.854),18.,31.,.113,.773)
    spot('Floor glints',(-.592,-.372,.87),(-.363,-.073,1.121),18.,19.,.026,.24)
    spot('Blade light',(-1.037,-.708,3.764),(-.622,.068,3.568),54.,21.,.063,.49)
    a=area('Slide flash',(.436,-.782,2.051),(.292,.174,1.801),17.,.098,1.38)
    power(a,(1483,.014),(1487,.173),(1493,2.481),(1494,4.71),(1496,1.064),(1497,.2),(1499,.11))
    b=area('Guide rail rim',(.36,.53,2.18),(.09,0,2.388),47.,.117,2.391)
    power(b,(1481,.017),(1487,4.),(1493,41.),(1495,77.),(1498,13.),(1505,19.))
    s['glare']=.887
    s['contrast']=1.551;s['exposure']=-.617;s['grain']=.883
    s.cycles.adaptive_min_samples=11
    if num==43:
        for i in range(4):
            board('Diffused background','vapor',.471+.183*i,.99+.034*sin(i),w=.204,h=.101,white=.691,depth=7.3,softness=.3,occlusion=1.,speed=.17,spread=.284,seed=183+i,amount=[(1480,.301),(1485,.32),(1490,.161),(1492,.009)])
    a=spot('Grazed lettering',(-.489,-.263,1.251),(-.37,-.184,1.011),33.,24.,.041,.28)
    b=spot('Blade flare',(-1.163,-.398,3.792),(-.597,.181,3.64),102.,19.,.104,.439)
    c=area('Rail kick',(.164,.061,1.218),(.383,.126,1.323),1.,.075,.31)
    loc(c,*[(f,(.124,.021,LEVEL+t*PITCH)) for f,t in OFFSET])
    power(c,(1483,.016),(1488,1.24),(1494,4.19),(1496,.91),(1499,.21))
    # Two independent bounce cards split the shadow across the central occluder.
    box0=next(a for a in p.children if a.name.startswith('Electrical switch unit'))
    for lamp in G.lights.objects:
        if lamp.type!='LIGHT':continue
        if lamp.name in ['Left glissando','Low edge','Axle lights','Lower lamp bounce','Grazing tab']:
            power(lamp,(1480,lamp.data.energy*.056),(1486,lamp.data.energy*.019),(1492,lamp.data.energy*.097),
                  (1494,lamp.data.energy*.121),(1497,lamp.data.energy*.061))
        if lamp.name in ['Wet paper','Floor glints','Grazed lettering','Sticker wash']:
            receivers=bpy.data.collections.new('Box • '+lamp.name)
            for o in box0.children_recursive:
                if o.type in ('CURVE','FONT','MESH'):receivers.objects.link(o)
            lamp.light_linking.receiver_collection=receivers
    strip=area('Steel • soft strip',(-.987,-.537,2.331),(-.063,.0,2.077),7.,.674,2.371)
    pole=next(a for a in p.children if a.name.startswith('Signal pole'))
    rc=bpy.data.collections.new('Pole exposure')
    rc.objects.link(pole)
    for o in p.children:
        if o.name.startswith('Compression wrap'):rc.objects.link(o)
    strip.light_linking.receiver_collection=rc
    power(strip,(1480,3.1),(1485,4.7),(1489,6.81),(1492,77.3),(1494,133.7),(1497,81.7),(1503,127.),(1510,136.))
    loc(strip,*[(f,(-.89,-.483,LEVEL+PITCH*t)) for f,t in OFFSET])
    boxloc=box0.location.copy()
    loc(box0,*[(f,(boxloc.x,boxloc.y,boxloc.z+dz)) for f,dz in [(1480,.012),(1489,.016),(1491,.046),(1493,.137),(1494,.061),(1495,.0)]])
    switch=area('Edge on cabinet',(-.516,-.461,2.033),(-.346,-.12,1.848),12.7,.136,.161)
    switch.light_linking.receiver_collection=receivers
    frontstrip=area('Top of steel box',(-.693,-.441,2.171),(-.361,-.007,1.836),11.,.131,.073)
    frontstrip.light_linking.receiver_collection=receivers
    understrip=area('Bottom of steel box',(-.474,-.346,.931),(-.37,-.041,1.014),9.71,.049,.21)
    understrip.light_linking.receiver_collection=receivers
    glow=area('Corner • rear',(-.179,-.466,1.891),(-.163,-.041,1.76),5.73,.137,.123)
    glow.light_linking.receiver_collection=receivers
    fx('Lacquer • edge','halation',(-.051,-.141,-.421),box0,width=.058,amount=.377)
    # A pale blade and the reflective edges of the individual return cylinders
    # pass through the iris between the two speed ramps of the travelling head.
    sidecard=emit('Actuator reflector',.091,.271,.366,.714)
    if hasattr(sidecard.cycles,'emission_sampling'):sidecard.cycles.emission_sampling='NONE'
    power(sidecard,(1480,.0),(1486,.0),(1489,.011),(1491,.811),(1493,4.91),(1495,7.711),(1496,.881),(1497,.127),(1501,.331),(1510,.311))
    for j,a in enumerate([a for a in p.children if a.name.startswith('Driver module')]):
        box('Moving card',(-.061,-.106,.0),(.051,.023,.386),sidecard,.009,a)
        cyl('Return stem',(-.087,-.074,.011),.014,.419,'Galvanised steel',12,a,b=.003)
    marker=area('Slit bounce',(.161,-.217,2.876),(.277,.131,2.954),4.937,.16,.599)
    loc(marker,*[(f,(.213,-.211,LEVEL+t*PITCH+.029)) for f,t in OFFSET])
    power(marker,(1480,.0),(1487,.0),(1491,.097),(1494,.53),(1495,.371),(1497,.217),(1504,.613),(1510,.611))
    crossarm=next(o for o in p.children if o.name.startswith('Blades'))
    area('Street lettering',(-.447,-.481,3.876),(-.344,-.047,3.577),19.47,.246,.183)
    fx('Blade • flare','halation',(-.527,-.011,.19),crossarm,width=.071,amount=[(1494,.0),(1498,.261),(1501,.414),(1504,.297),(1510,.317)])
    fx('Cabinet • rim','halation',(-.067,-.146,.391),box0,width=.077,amount=[(1480,.24),(1488,.291),(1492,.316),(1495,.0)])
    board('Storefront diffusion','diffusion',.5,.5,threshold=.517,soft=.163,radius=.00143,halo=.194,flare=.01)
    # The plate rack folds behind the ONE illuminated head. Two short
    # keepers on each carrier remain visible during the telescope move.
    for k in range(4):
        rack=group('Nested carriage  %02d'%(k+1),p=p)
        bar=rod('Return',(.069,.023,0),(.611,.027,-.011),.027,MASK,18,rack,.003)
        eye=rod('Bright end',(.359,.027,-.011),(.496,.027,-.011),.029,EDGE,18,rack,.003)
        cap=box('Cam block',(.152,.019,0),(.216,.067,.071),BLACK,.006,rack)
        hz=LEVEL+PITCH*(1+k)
        path=[]
        for f,t in OFFSET:
            full=LEVEL+PITCH*t
            z=np.interp(f,[1480,1490,1494,1495,1496,1497,1498,1501],
               [hz,hz+.1,full-.153+k*.174,full-.243+k*.15,full-.197+k*.067,full-.236+k*.021,full-.279,full-.281])
            path.append((f,(0.,-.06+.007*k,z)))
        loc(rack,*path)
        for part in [bar,eye,cap]:
            key(part,'hide_render',[(1490,True),(1491,False),(1497,False),(1498,True)])
            key(part,'hide_viewport',[(1490,True),(1491,False),(1497,False),(1498,True)])
    # rolling data delay travelling up from the grip to the last row
    board('Vertical sample • drag','scanline',.606,.536,w=.196,h=.553,seed=128,burn=1.491,span=1.063,
        amount=[(1482,0.),(1485,.381),(1487,.916),(1491,.768),(1493,.713),(1495,.781),(1497,.271),(1499,.12),(1501,.0)])
    if num==43:
        mark(1480,'Lock the masks');mark(1484,'Rail engages');mark(1491,'Smear')
    else:
        mark(1494,'Telescoping brackets');mark(1498,'Green room');mark(1505,'Top stop')
    finish(frame=1487 if num==43 else 1506)
def wide():stage(42)
def low():stage(43)
def high():stage(44)

def kiosk(pos,p=None):
    a=group('Pay point  /  计时器',pos,p=p)
    box('Lower stand',(0,0,.471),(.391,.347,.942),IRON,.031,a)
    box('Body',(0,0,1.146),(.327,.349,.589),BLACK,.026,a)
    box('Hood',(0,0,1.445),(.369,.387,.036),ALLOY,.007,a)
    box('Keypad',(0,-.18,.984),(.252,.043,.352),RUBBER,.012,a)
    for k in range(4):
        for j in range(3):
            box('Key',((j-1)*.076,-.208,.781+k*.067),(.044,.012,.026),WHITE if k<3 else 'Dull',.004,a)
    box('Ticket slot',(0,-.183,1.197),(.147,.014,.028),'Dull',.001,a)
    box('Light',(0,0,1.577),(.25,.239,.231),BLACK,.013,a)
    type3('P','P',(0,-.127,1.577),.191,'Dull',p=a)
    return a
def corner_steam(p):
    fx('Under the street','steam_settings',density=1.431,detail=.814,advect=.318,light=.736,amount=.933,dissipation=1.176)
    for j,(x,y,z,r,v,w) in enumerate([(-5.74,5.813,.034,.196,1.52,1.06),(-4.618,6.231,.041,.253,1.116,.842),
          (-3.52,6.811,.061,.189,.677,.59),(-3.09,6.479,.044,.147,.93,.492),(-2.656,6.4,.003,.132,1.17,.571),
          (1.477,6.83,.131,.299,.578,.83),(1.833,6.712,.051,.196,1.88,1.31),(2.17,6.259,.116,.255,1.36,1.37),
          (2.696,6.481,.072,.192,1.169,.962),(3.023,6.781,.048,.138,.57,.614),(3.68,6.113,.063,.187,.736,.739),
          (4.07,6.539,.022,.219,.691,.683),(4.82,7.021,.016,.193,.576,.758),(5.516,6.152,.037,.167,1.402,.826)]):
        fx('Street vent  %02d'%j,'steam',(x,y,z),p,radius=.797*r,vx=.944 if x>1 else .713,vy=.147*cos(j*2),vz=.441*v,chaos=1.671,amount=[(1460,w),(1467,w*.78),(1472,w*(1.+.43*sin(j*2.))),(1479,w*.67)])
def wide_stage(p,s,lamps,bin0):
    from taxicab import sedan
    s['glare']=1.017;s['vignette']=.253;s['contrast']=1.31;s['exposure']=-.301;s['grain']=.911
    for i,title in [(1460,'Standby'),(1465,'Third pivot'),(1470,'Turn'),(1476,'Fifth pivot'),(1479,'Snap')]:mark(i,title)
    # Take up the slack in the carriage as each head swings round.
    for a in list(p.children):
        if a.name.startswith(('Blades','Driver module','Support ','Head   ')):
            key(a,'delta_location',[(1460,(0,0,-.542)),(1466,(0,0,-.396)),(1473,(0,0,-.204)),(1479,(0,0,-.094))])
    arrow=group('Additional One Way',(0,0,3.926),(0,-25,0),p)
    loc(arrow,(1460,(0,0,3.931)),(1467,(0,0,4.186)),(1479,(0,0,4.497)))
    box('Plaque',(0,0,0),(.923,.029,.269),MASK,.013,arrow)
    rim('Border',(0,-.016,0),.907,.253,.011,.006,REF,arrow)
    plate('Arrow',[(-.407,0),(-.224,.109),(-.218,.066),(.379,.066),(.379,-.066),(-.218,-.066),(-.224,-.109)],.01,REF,arrow,(0,-.018,0))
    type3('ONE WAY','ONE WAY',(-.029,-.024,0),.162,BLACK,p=arrow,stretch=.84)
    section('04    ·    道路与隔离墩')
    street=group('Wet crossroads')
    pavement('Quay',-12.,12.,12.6,16.,1.07,p=street)
    mat('Oil on tar',.031,.498,.249,.221,76.,grain=.891)
    mat('Patch',.027,.634,.149,.069,31.,grain=.766)
    asphalt('Rain',12.6,31.,22.,street,318,cross=None)
    box('Concrete island',(-.179,.016,-.123),(3.73,1.021,.274),'Wet stone',.042,street)
    for j in range(5):
        box('Curb',(-1.68+.723*j,-.448,-.148),(.719,.201,.261),'Drier stone',.014,street,(0,0,j%3-1))
    rubble('Lost asphalt',-.221,-.319,3.61,.231,38,.091,street,182,z0=.009)
    for j,(x,y,z,sz,angle) in enumerate([(-1.394,-.159,.076,.173,-9),(-.921,-.103,.037,.162,26),(.324,-.096,.071,.185,-11),(1.03,-.231,.052,.124,26),(1.479,-.136,.081,.148,36)]):
        stone('Granite',(x,y,z),(sz,sz*.627,sz*.474),(6,9,angle),j+2,street,True)
    # Disparate broken curb lengths and one surviving anchor protrude from the foreground.
    for j,(x,z,w,rz) in enumerate([(-1.331,.046,.391,6.),(-.787,.076,.361,0.),(-.409,.019,.291,-1.),(.07,.064,.483,-7.),(.851,.041,.462,11.3),(1.363,.019,.391,-5.)]):
        box('Chipped stone',(x,-.177,z-.093),(w,.491,.294),'Drier stone',.017,street,(1.,rz*.41,rz))
        rubble('Concrete flakes',x,-.169,w-.043,.276,17,.077,street,971+j,z0=z+.036)
    box('Cast break',(.344,-.211,.14),(.378,.313,.163),CASE,.011,street,(-20,13,-7))
    box('Top edge',(.344,-.266,.203),(.337,.221,.034),ALLOY,.011,street,(-20,13,-7))
    cone((3.321,4.347,-.19),.642,street)
    # Broken car, folding barriers and a striped post across the street.
    wreck,sign=sedan(False)
    wreck.location=(-5.617,9.951,-.56);wreck.rotation_euler=angles((-4.8,-12.,5.))
    for j in range(2):
        roadblock((-4.064+j*.897,11.496+j*.316,-.041),1.951,street,-31)
    k=group('Bollard',(-4.862,8.136,-.159),p=street)
    cyl('Body',(0,0,.911),.134,1.822,IRON,32,k,b=.006)
    for j in range(4):cyl('Stripe',(0,0,.437+j*.413),.135,.21,'Bone',28,k)
    lathe('Base',(0,0,0),[(.33,0),(.34,.124),(.296,.392),(.136,.47)],ALLOY,10,k)
    pay=kiosk((7.711,12.183,0),street);pay.scale=(1.627,1.184,.871)
    palette_cycle()
    bike('Parked cycle',(6.431,12.514,.044),(0,0,-14),street,1,True,0.,True)
    pole0=group('Utility pole',(5.986,12.996,0),p=street)
    cyl('Mast',(0,0,2.49),.076,4.98,'Cable way',22,pole0)
    for i,h in enumerate([2.817,3.109,3.493,3.789]):
        g=group('Wayfinding',(0,0,h),(0,0,(-1)**i*31),pole0)
        box('Road sign',((i%2-.5)*.352,0,0),(.812,.043,.177),BLACK,.006,g)
        type3('Street',['BOWERY','4TH AVE','E 10 ST','BROADWAY'][i],((i%2-.5)*.352,-.026,0),.143,ALLOY,p=g,stretch=.797)
    for j in range(4):
        cord('Main line',(0,.125,3.247-.087*j),(5.99,13.,3.861-.237*j),.597+.086*j,.009 if j else .016,CABLE,street)
        cord('Street line',(5.99,13.,3.861-.237*j),(12.3,8.124,4.118-.23*j),.156,.012,CABLE,street)
        cord('Sloping line',(0,.341,2.819+j*.016),(7.52,15.,9.534+j*.21),2.241-.18*j,.019,'Dull',street)
    section('05    ·    楼群与街道反光')
    for i,(x,y,w,dens) in enumerate([(-14.6,30.,7.157,.171),(-9.146,32.7,5.132,.148),(-4.027,34.827,6.684,.003),(12.676,33.717,9.178,.07)]):
        building((x,y,-2.1),w,4.81,16.,street,713+i,4 if i<2 else -11,dens,.431,False)
    for j in range(10):
        x=-12.601+j*.877
        box('Arcade',(x,22.67,.78),(.463,.126,1.56),'White' if j in [0,1,2,3,5,7,9] else IRON,0,street)
    area('Bicycle overlight',(6.77,12.361,2.317),(6.2,12.987,.321),1627.,1.838,.417)
    area('Curb lights',(10.471,6.673,2.136),(2.717,1.387,-.157),1437.,3.814,.479)
    area('Silver rain',(-4.986,10.816,2.52),(-4.,6.,-.165),56.,4.37,1.09)
    area('Raking car light',(-6.672,15.201,3.146),(-5.137,9.97,1.05),1127.,3.74,.491)
    area('Street catenary',(4.656,5.873,6.991),(3.16,5.81,3.471),587.,5.311,1.742)
    spot('Hot near ground',(-2.656,-1.634,.201),(-.891,-.482,-.081),351.,26.,.114,.273)
    spot('Stickers',(-.71,-.673,2.591),(-.368,-.096,1.867),6.,16.,.041,.51)
    for j,(a,d) in enumerate(lamps):
        entry=1479-j*4.553
        c=point('Reflected sweep %d'%j,(-.037,-.226,.018),1.,.098,a)
        power(c,(entry-14,0.),(entry-10.5,2.7),(entry-9.7,9.721),(entry-6.7,.89),(entry-3.,.03))
        fx('Reflection • iris','halation',(0,-.127,0),d,width=.045,amount=[(entry-14,0.),(entry-11.2,.214),(entry-9.7,.51),(entry-7.7,.217),(entry-3,.0)])
    fx('Leading pulse','shred',(.251,.153,1.57),w=.337,h=.29,seed=721,amount=[(1476,0.),(1479,.71)])
    for f,e,sp,u,v,dist in [(1460,-2.43,9.671,.481,.491,18.73),(1468,-2.51,9.211,.477,.493,17.351),(1479,-2.39,8.651,.472,.487,15.28)]:
        camera(0,e,sp,u,v,(0,0,1.824),dist=dist,frame=f,aperture=.673)
    board('Street mist','sky',.716,.347,w=.634,h=.819,near=24.61,fall=17.52,hot=.33,cold=.046,speed=.156,amount=.936,spread=.261,bokeh=.001571,seed=457,use_coverage=1)
    for o in G.lights.objects:
        if o.type=='LIGHT' and o.name in ['Raking car light','Silver rain','Bicycle overlight','Curb lights','Street catenary']:
            o.data.specular_factor=.043
            o.visible_glossy=False
    area('White band',(-4.231,7.573,2.042),(-4.213,12.592,.547),127.,.281,1.172).visible_glossy=False
    area('Street island',(-1.917,-1.046,.066),(-1.166,-.331,-.073),46.,.78,.139)
    spot('Bicycle profile',(6.01,11.657,1.827),(6.21,12.932,.57),621.,39.,.17,.731).visible_glossy=False
    catchlight('Broken fixture',(6.96,8.168,.787),(4.72,1.342,.0),5.77,.391,3.941)
    catchlight('Window sill',(-5.48,9.5,1.681),(-4.217,-.627,.0),2.67,.074,.38)
    for i in range(4):
        fx('Mist tail '+str(i),'vapor',(-3.832+i*.34,5.341,.044),w=1.557,h=.451,white=.611,spread=.682,seed=31+i,speed=.692,amount=.143)
    area('Bicycle strip',(6.617,13.671,1.881),(6.131,12.798,.362),837.,1.397,.127).visible_glossy=False
    for i in range(4):
        fx('Ground cloud '+str(i),'vapor',(2.11+i*.734,6.78,.223),w=1.787,h=.469,white=.775,spread=.393,seed=71+i,speed=.321,amount=.301)
    for j in [2,3]:
        fx('Glint in glass','halation',(.133,-.068,.061),lamps[j][1],width=.027,amount=[(1473,.0),(1475,.036),(1479,.116 if j==2 else .142)])
    a=area('Pan return',(.257,-.427,2.526),(.388,.094,2.434),.01,.081,.819)
    power(a,(1472,.01),(1476,.91),(1479,11.83))
    # Front panel catchlights and a sill between the parked cycle and ticket meter.
    lit=emit('Chipped strip',4.57,.137,.426,.411)
    if hasattr(lit.cycles,'emission_sampling'):lit.cycles.emission_sampling='NONE'
    for j in range(4):
        box('Reflective kerb',(5.867+.7*j,12.257,.071),(.674,.37,.035),'Chipped strip',.009,street)
    area('Crossbar glint',(-3.176,9.141,2.477),(-3.316,11.741,.371),438.,.276,.91)
    side=area('Side mirror',(.051,.034,1.734),(.342,.141,1.721),3.1,.077,1.081)
    loc(side,(1460,(.073,.001,2.546)),(1467,(.06,.013,2.181)),(1478,(.089,.011,2.7)))
    power(side,(1460,1.),(1466,2.17),(1470,9.4),(1476,11.3),(1479,4.1))
    area('Upper pole',(-.791,-.51,2.419),(-.014,.0,2.311),16.,.391,1.17)
    area('Post lettering',(-.697,-.573,3.621),(-.392,.0,3.307),3.87,.074,.291)
    area('Water sheen',(6.871,5.537,.437),(3.,1.4,-.163),127.,1.311,.091)
    area('Skim at pole',(-.817,-.916,.047),(-.097,-.44,-.094),3.71,.151,.061)
    fx('Brightness spill','halation',(-.374,.038,.036),next(k for k in p.children if k.name.startswith("Blades")),amount=.394,width=.033)
    board('Stray light on tarmac','street_reflection',.5,.5,distance=31.,pitch=674.,seed=853,level=-.169,top=.791,amount=.941,glint=.553,glint_u=.971,glint_w=.173)
    # Limit the steel wear to the original pole lights and keep the stickered box in half shadow.
    cabinet=next(o for o in p.children if o.name.startswith('Electrical switch unit'))
    focus=bpy.data.collections.new('Corner • broad spill control')
    for child in street.children_recursive:
        if child.type in ['MESH','CURVE','FONT']:focus.objects.link(child)
    for child in p.children:
        if child in [cabinet,bin0]:continue
        for obj in [child]+list(child.children_recursive):
            if obj.type in ['MESH','CURVE','FONT']:focus.objects.link(obj)
    for l in G.lights.objects:
        if l.type=='LIGHT' and not l.name.startswith(('Bin ','Stickers','Street island','Hot near ground','Low edge')):
            l.light_linking.receiver_collection=focus
    area('Behind meter',(6.733,13.341,1.811),(6.77,12.521,.61),1177.,.161,.37)
    area('Road sparkle',(11.641,4.916,.964),(3.884,2.047,-.174),2117.,.926,.941)
    area('Kerbstone rim',(.473,-.867,.311),(.647,-.171,.026),13.,.157,.077).light_linking.receiver_collection=focus
    area('Intersecting flare',(-2.97,-.89,.071),(-1.71,-.441,-.047),61.,.091,.311).light_linking.receiver_collection=focus
    chip=area('Corner • sticker',(-.627,-.417,2.334),(-.411,-.031,1.857),8.167,.073,.111)
    edge0=area('Casing skim',(-.69,-.376,1.136),(-.389,.0,.996),1.497,.041,.113)
    sticker_box=bpy.data.collections.new('Cabinet only')
    for ob in cabinet.children_recursive:
        if ob.type in ('CURVE','FONT','MESH'):sticker_box.objects.link(ob)
    chip.light_linking.receiver_collection=sticker_box;edge0.light_linking.receiver_collection=sticker_box
    for name in ('Road sparkle','Water sheen','Curb lights','Behind meter','Street island','Skim at pole','Kerbstone rim','Hot near ground','Intersecting flare'):
        lamp=next((o for o in G.lights.objects if o.name==name),None)
        if lamp:
            if name in ('Road sparkle','Water sheen','Behind meter','Curb lights'):lamp.data.energy*=.369
            ground=bpy.data.collections.get('Street only')
            if not ground:
                ground=bpy.data.collections.new('Street only')
                for ob in street.children_recursive:
                    if ob.type in ('CURVE','FONT','MESH'):ground.objects.link(ob)
            lamp.light_linking.receiver_collection=ground
    board('Street lens','diffusion',.5,.5,radius=.00139,soft=.351,threshold=.641,flare=.03,halo=.213)
    corner_steam(street)
    finish(frame=1471)
