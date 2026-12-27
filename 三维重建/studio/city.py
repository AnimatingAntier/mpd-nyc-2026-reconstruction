"""Reusable subway ironwork and New York street furniture. All dimensions in metres."""
from rig import *
def tiles(x0,x1,y0,y1,z=0.,w=1.15,h=.84,matname='Damp',seed=347,p=None,offset=True):
    rng=random.Random(seed)
    root=group('Paving   /   独立地砖',p=p)
    for j in range(math.ceil((y1-y0)/h)):
        y=y0+(j+.5)*h
        a=x0
        while a<x1-.008:
            xw=min((rng.choice([.8,1,1,1,1.2]) if offset else 1)*w,x1-a)
            if xw>.017:
                o=box('Paver', (a+xw*.5,y,z-.047+rng.uniform(-.002,.002)),(xw-.0085,h-.007,.093),matname,.008,root,seg=1)
                o.rotation_euler.z=rng.uniform(-.002,.002)
            a+=xw
    return root
def paving(hole=True,wet=True,extent=9,p=None):
    root=group('Station island   /   路面',p=p)
    tiles(-extent,extent,-8,-2.10,w=1.04,h=5.90/7,p=root)
    tiles(-extent,extent,2.10,8,w=1.25,h=.99,p=root)
    if hole:
        tiles(-extent,-3.30,-2.10,2.10,w=1.1,h=.84,p=root)
        tiles(3.30,extent,-2.10,2.10,w=1.1,h=.84,p=root)
    else:tiles(-extent,extent,-2.10,2.10,w=1.1,h=.84,p=root)
    rng=random.Random(712)
    if wet:
        for i in range(49):
            x,y=rng.uniform(-extent,extent),rng.uniform(-7,6)
            if abs(y)<2.3 and abs(x)<3.75:continue
            puddle((x,y,.002),rng.uniform(.12,.73),rng.uniform(.12,.41),p=root,seed=i)
    for j in range(130):
        x,y=rng.uniform(-extent,extent),rng.uniform(-7,5)
        if abs(y)<2.2 and abs(x)<3.5:continue
        box('Gravel',(x,y,.003),(rng.uniform(.012,.075),rng.uniform(.011,.038),.01),rng.choice(['Concrete','Paper',BLACK,IRON]),0,root,(rng.uniform(-16,16),0,rng.uniform(-180,180)))
    return root
def puddle(pos,rx,ry,p=None,seed=2135):
    rng=random.Random(seed);pt=[(0,0,0)];faces=[]
    N=32
    for j in range(N):
        t=j*TAU/N;u=1+.2*sin(5*t)+rng.uniform(-.2,.2)
        pt.append((rx*u*cos(t),ry*u*sin(t),.0004*sin(3*t)));faces.append((0,1+j,1+(j+1)%N))
    return mesh('Rain / 积水',pt,faces,'Puddle',p,pos)
def drain(pos,r=.55,p=None,heavy=False):
    a=group('Manhole / 铸铁井盖',pos,p=p)
    cyl('Cover',(0,0,.006),r,.012,IRON,64,a,b=.004)
    for rad1 in (.97,.91,.85,.25):torus('Concentric ridge',(0,0,.014),rad1*r,.0075,ALLOY,64,a,s=6)
    if heavy:
        for j in range(-7,8):
            for k in range(-7,8):
                if 4<j*j+k*k<48:box('Cast tread',(j*r*.12,k*r*.12,.013),(.076*r,.076*r,.015),ALLOY,0,a,(0,0,45))
    for j in range(8):
        t=TAU*j/8;cyl('Bolt',(r*.795*cos(t),r*.795*sin(t),.018),.018,.018,STEEL,6,a)
    return a
def fireplug(pos,p=None,turn=0.):
    a=group('Hydrant  /  消防栓',pos,(0,0,turn),p)
    lathe('Barrel',(0,0,0),[(.19,0),(.215,.028),(.21,.073),(.16,.097),(.17,.16),(.202,.17),(.202,.197),(.161,.213),(.152,.66),(.176,.686),(.193,.7),(.193,.731),(.17,.744),(.172,.81),(.198,.825),(.193,.868),(.149,.883),(.124,.932),(.106,.947),(.057,.96)],BLACK,40,a)
    for i,z in enumerate([.065,.19,.695,.824,.862]):
        torus('Sealing ring',(0,0,z),.195,.011,ALLOY,36,a)
    cyl('Operating nut',(0,0,.982),.047,.068,STEEL,5,a)
    for j in range(8):
        t=j*pi/4
        cyl('Collar stud',(.172*cos(t),.172*sin(t),.876),.016,.032,STEEL,6,a)
        rod('Casting fin',(.155*cos(t),.155*sin(t),.22),(.155*cos(t),.155*sin(t),.65),.009,IRON,8,a)
    for j,ang in enumerate([-90,0,90]):
        root=group('Valve '+str(j+1),(0,0,.58 if j==1 else .625),(90,0,ang),a)
        z=.136 if j==1 else .103
        lathe('Outlet',(0,0,0),[(z,.09),(z,.2),(z*1.16,.202),(z*1.16,.246),(z,.254),(z*.92,.284),(z*.68,.3)],IRON,24,root)
        cyl('Nut',(0,0,.32),.044,.054,ALLOY,5,root)
    for j in range(28):
        q=j/27
        torus('Chain',(-.31+.31*q,-.01-.292*q,.62-.29*sin(pi*q)),.017,.0039,STEEL,10,a,(90,68*(j%2),-38),s=4)
    return a
def bin_(pos,p=None,r=.347):
    a=group('Waste basket / 路边垃圾筒',pos,p=p)
    lathe('Wire lining',(0,0,0),[(r*.78,0),(r*.85,.15),(r*.94,.97)],BLACK,40,a)
    for j in range(36):
        t=j*TAU/36
        rod('Basket rod',(.79*r*cos(t),.79*r*sin(t),.035),(r*cos(t),r*sin(t),.942),.012,ALLOY,8,a)
    for z,rr in [(.035,.79),(.13,.82),(.867,.97),(.93,1),(.975,1)]:
        torus('Hoop',(0,0,z),r*rr,.018,STEEL,40,a,s=8)
    cyl('Liner',(0,0,.98),r*.94,.012,DARK,36,a)
    return a
def garbage(pos,size=1.,p=None,seed=5):
    rng=random.Random(seed);a=group('Refuse bag / 皱褶袋',pos,p=p);a.scale=v3(size)
    mat('Bin liner',.009,.35,.231,.091,13.)
    N=36;pts=[];f=[]
    for j,(r,z) in enumerate([(.03,0),(.26,.023),(.31,.117),(.27,.39),(.17,.49),(.05,.57),(.03,.59),(.1,.67)]):
        for i in range(N):
            t=i*TAU/N;s=r*(1+.127*sin(t*7)+.096*sin(t*13)+rng.uniform(-.085,.085))
            pts.append((s*cos(t)+.075*sin(z*8),s*sin(t),z+(rng.random()-.5)*(.09 if j>1 else .02)))
            if j:
                k=i+j*N;b=(i+1)%N+j*N;f.append((k-N,b-N,b,k))
    mesh('Polyethylene',pts,f,'Bin liner',a,smooth=True)
    torus('Tie',(-.075,0,.585),.044,.009,IRON,16,a)
    return a
def grate(n,pos,width,height,count,p=None,tilt=0):
    a=group(n,pos,(0,0,tilt),p)
    for x in (-width*.5,width*.5):box('Jamb',(x,0,height*.5),(.115,.138,height+.035),IRON,.008,a)
    for z in (.06,height-.043):box('Header',(0,0,z),(width,.158,.086),BLACK,.009,a)
    for j in range(1,count):
        x=width*(j/count-.5)
        box('Upright · %02d'%j,(x,0,height*.5),(.022,.036,height-.06),IRON,.002,a,seg=1)
    return a
def station_gate(pos=(0,0,0),p=None,open_right=False,display=True,steps=True):
    g=group('Subway    /    地铁围栏与楼梯',pos,p=p)
    for side in [-1,1]:
        y=side*1.94
        run=group(('South' if side<0 else 'North')+'    /    栏杆', (0,y,0),p=g)
        box('Granite footing',(0,0,.156),(6.53,.343,.32),'Concrete',.025,run)
        box('Apron',(0,0,.348),(6.47,.282,.179),BLACK,.018,run)
        box('Hand rest',(0,0,1.614),(6.43,.205,.099),IRON,.012,run)
        for j in range(4):
            x=(j-1.5)*1.565
            grate('Panel %02d'%(j+1),(x,0,.399),1.56,1.156,19,run)
        for j in range(5):
            x=(j-2)*1.565
            box('Post shoe',(x,0,.454),(.255,.24,.38),IRON,.012,run)
            box('Upper socket',(x,0,1.555),(.224,.203,.164),IRON,.006,run)
            for z in (.441,1.502):box('Collar',(x,0,z),(.246,.23,.041),ALLOY,.005,run)
            if j in (0,4):
                box('Corner block',(x,0,.99),(.195,.214,1.27),IRON,.011,run)
                box('Capital',(x,0,1.698),(.242,.245,.142),BLACK,.014,run)
        if steps:
            rod('Stair rail',(-2.7,-side*.26,-1.72),(3.,-side*.26,1.184),.043,STEEL,24,run)
            for j in range(6):
                x=-2.51+j*.97
                rod('Stair stanchion',(x,-side*.26,.510*x-1.26),(x,-side*.26,.51*x-.355),.021,IRON,12,run)
    box('Back wall',(-3.133,0,.951),(.193,3.84,1.4),BLACK,.026,g)
    box('Back sill',(-3.135,0,.156),(.352,4.19,.32),'Concrete',.02,g)
    box('West rail',(-3.135,0,1.614),(.203,3.97,.104),IRON,.014,g)
    if not open_right:
        grate('East return',(3.133,0,.38),3.83,1.22,44,g,90)
        box('East base',(3.133,0,.18),(.27,3.9,.36),IRON,.013,g)
    if steps:
        for j in range(18):
            x=3.134-(j+.5)*.344;z=-.089-.17*j
            box('Stair  /  %02d'%(j+1),(x,0,z),(.357,3.632,.18),'Concrete',.005,g)
            box('Nosing',(x-.163,0,z+.092),(.03,3.575,.009),ALLOY,.002,g)
        for side in [-1,1]:box('Retaining wall',(0,1.89*side,-1.599),(6.53,.18,3.32),'Plaster',.01,g)
    if display:
        for side in [-1,1]:
            sign=group('Station panel  /  可编辑站名',(-.84,side*2.057,1.22),(0,0,180 if side>0 else 0),g)
            box('Sign',(0,0,0),(1.536,.063,.62),BLACK,.012,sign)
            type3('Station name','Motion Plus Design',(0,-.041,.129),.146,ALU,'FiraSans-Bold',sign,stretch=1.04)
            for i,num in enumerate("1237ACE"):
                x=-.58+i*.179
                cyl('Line',(x,-.037,-.11),.07,.019,'Paper',24,sign,(90,0,0))
                type3('Route '+num,num,(x,-.051,-.112),.131,'Ink','FiraSans-Heavy',sign)
    return g
def pole(n,pos,z=4.11,r=.085,p=None,m=IRON):
    root=group(n,pos,p=p)
    lathe('Base',(0,0,0),[(r*2,0),(r*2.38,.045),(r*2.38,.102),(r*1.8,.145),(r*1.46,.22),(r*1.26,.544),(r*1.51,.58),(r*1.51,.62),(r,.674)],m,32,root)
    cyl('Shaft',(0,0,(z+.64)*.5),r,z-.64,m,28,root)
    for h in [.192,.672,z-.148,z-.037]:
        torus('Band',(0,0,h),r*(1.65 if h<.3 else 1.1),r*.2,STEEL,28,root)
    return root
def globe(n,pos,m='White',p=None,r=.289):
    a=group(n,pos,p=p)
    ball('Opal / 灯罩',(0,0,0),r,m,48,a)
    torus('Equator / 固定箍',(0,0,0),r,.015,IRON,52,a)
    lathe('Throat',(0,0,0),[(.067,-r-.145),(.088,-r-.115),(.081,-r-.083),(.141,-r+.018),(.143,-r+.046)],IRON,32,a)
    return a
def lantern(n,pos,m=WHITE,p=None):
    root=group(n,pos,p=p)
    lathe('Crown',(0,0,0),[(.313,.231),(.318,.253),(.285,.278),(.234,.291),(.092,.44),(.065,.466),(.046,.535)],IRON,6,root,smooth=False)
    ball('Finial',(0,0,.514),.046,ALLOY,16,root)
    lathe('Cup',(0,0,0),[(.078,-.35),(.176,-.198),(.209,-.176),(.214,-.143)],IRON,6,root,smooth=False)
    for j in range(6):
        x,y=cos(j*pi/3),sin(j*pi/3)
        rod('Cage',(.202*x,.202*y,-.173),(.281*x,.281*y,.251),.014,IRON,8,root)
    ball('Practical',(0,0,.015),.089,m,32,root)
    return root

def newspaper(n,pos,rot=(0,0,0),p=None,seed=17,bend=.5,print_ink=True):
    """A curled sheet with columns of geometric newsprint following its ruled surface."""
    rng=random.Random(seed);a=group(n,pos,rot,p)
    def co(x,y):
        return (x*.458,y*.317,.051*bend*(cos(8*x+seed)*.48+sin(11*y-7*x)*.23+6*x*y+3*x*x))
    points=[];faces=[];mids=[]
    def tab(x,y,w,h,ink,raise_=0.):
        st=len(points)
        for ix,iy in [(x,y),(x+w,y),(x+w,y+h),(x,y+h)]:
            X,Y,Z=co(ix,iy);points.append((X,Y,Z+raise_))
        faces.append(tuple(range(st,st+4)));mids.append(ink)
    for i in range(12):
        for j in range(10):tab(i/12-.5,j/10-.5,1/12,.1,0)
    if print_ink:
        for j in range(3):
            for i in range(20):
                x=j*.306-.451;y=i*.034-.431
                if j==0 and 3<i<13:continue
                tab(x,y,rng.uniform(.188,.278),.012+rng.uniform(-.005,.006),1,.0024)
        for j in range(7):
            for i in range(6):tab(i*.044-.452,j*.038-.282,.044,.038,1,.0034)
        for i in range(13):
            tab(i*.071-.456,.298,.054,rng.uniform(.068,.12),1,.0024)
        for i in range(11):tab(i*.081-.456,.449,.081,.009,1,.002)
    page=mesh('Paper stock + print',points,faces,'Paper',a)
    page.data.materials.append(material('Ink'))
    for i,poly in enumerate(page.data.polygons):poly.material_index=mids[i]
    return a
def scatter_pages(total,lo,hi,bounds,p=None,seed=231,zones=(.07,3.8),travel=(-1.37,.18,.49),maxscale=1.):
    rng=random.Random(seed);a=group('Wind    /    新闻纸与传单',p=p)
    for j in range(total):
        x=rng.uniform(*bounds[:2]);y=rng.uniform(*bounds[2:]);z=rng.uniform(*zones)
        g=newspaper('Leaf %02d'%(j+1),(x,y,z),p=a,seed=j,bend=rng.uniform(.56,1.46),print_ink=j%4!=3)
        g.scale=v3(rng.uniform(.55,1.2)*maxscale)
        v=V(travel)*rng.uniform(.47,1.41)
        ta,tb,tc=[rng.uniform(-45,115) for l in range(3)]
        sa,sb,sc=[rng.uniform(-215,215) for l in range(3)]
        for k in range(5):
            t=k*.25;f=round(mix(lo,hi,t))
            co=V((x,y,z))+v*t+V((.17*sin(7*t+j),.233*cos(3*t+j),.283*cos(5*t-j)))
            co.z=max(.121,co.z)
            loc(g,(f,co));rotate(g,(f,(ta+t*sa,tb+t*sb,tc+t*sc)))
    return a
def poster(n,pos,w,h,lines,p=None,ang=0,wear=1.,seed=104):
    rng=random.Random(seed);g=group(n,pos,(0,0,ang),p)
    mat('Old print',.261,.09,.68,.113,17,grain=.9)
    mat('Poster ink',.029,.14,.514,.086,12,grain=.83)
    box('Black board',(0,0,0),(w,.046,h),'Poster ink',.008,g)
    for j,item in enumerate(lines):
        word,height,relative,inv=item[:4]
        z=relative*h
        if inv:box('Print margin',(0,-.026,z),(w*.92,.005,h*height*.88),'Old print',.001,g)
        type3('Paste up '+str(j+1),word,(0,-.031,z),h*height,'Poster ink' if inv else 'Old print','FiraSans-Heavy',g,stretch=min(1.235,w*1.49/max(.1,len(word)*height*h)))
    for i in range(int(93*wear)):
        x=rng.uniform(-.48,.48)*w;z=rng.uniform(-.5,.5)*h
        box('Scuff',(x,-.035,z),(rng.uniform(.004,.049)*w,.002,rng.uniform(.001,.016)*h),rng.choice(['Poster ink','Ink','Plaster']),0,g,(0,rng.uniform(-35,35),0))
    return g
def billboard(pos=(-3.16,0,0),p=None):
    g=group('Advertising board    /    地铁海报',pos,(0,0,-90),p)
    box('Rim',(0,0,2.498),(2.93,.172,1.789),IRON,.032,g)
    a=poster('Night bill',(0,-.09,2.511),2.761,1.608,[('READY',.246,.359,False),('TO ROLL',.234,.191,False),('N  Y  C',.149,-.392,True)],g)
    # Screen printed star and concentric graphic.
    for j in range(5):
        torus('Roll mark',(.135,-.046,-.182),.145+j*.051,.018 if j!=2 else .04,'Old print',40,a,(90,0,0),s=5)
    for j in range(11):
        t=j*TAU/11;b=.141 if j%2 else .063
        rod('Roll spoke',(.135+cos(t)*.36,-.047,-.182+sin(t)*.36),(.135+cos(t)*(.36+b),-.047,-.182+sin(t)*(.36+b)),.017,'Old print',6,a)
    for j in range(2):box('Header rail',(0,-.033,1.688+1.684*j),(3.04,.22,.088),IRON,.008,g)
    poster('Lower bill',(0,-.119,.903),2.626,1.06,[('Y   E A H   B A B Y',.15,.369,False),('EVERYDAY',.418,.029,True),('S T R E E T   C O D E',.158,-.286,False)],g)
    return g
