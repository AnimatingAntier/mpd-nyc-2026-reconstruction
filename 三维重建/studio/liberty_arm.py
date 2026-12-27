"""Modelled arm, garment, joint-by-joint grip and the unlit torch.
The flame is embossed sheet metal, with independent lobes and profile curves.
"""
from liberty_crown import *
LANTERN=(-7.722,-1.571,8.18)
LAMP_ANGLES=(0,-15.21,0)
WIDE_LAMP=(-7.558,-1.703,8.092)
WIDE_TILT=(-4.91,-14.614,1.394)
FOLD='Wet mantle'
SLEEVE='Wet mantle • return'
GRIP='Aged bronze • right hand'
STEM='Fluted tube'
FIRE='Flame • blackened copper'
def textures():
    foundry(FOLD,.113,.206,.869,1.431,31.37,3.12)
    foundry(SLEEVE,.078,.249,.813,1.493,39.71,3.12)
    foundry(GRIP,.201,.317,.734,1.461,34.572,2.449)
    foundry(STEM,.147,.197,.819,1.217,3.61,.936)
    foundry(FIRE,.027,.439,.731,.72,.951,.716)
def limb(n,points,m,p,ref=(0.,-1.,0.),turn=0,ripple=.01,count=9,res=84,cols=58):
    q=extrude(points,ref,res,cols,rad(turn),ripple,count)
    return grid(n,q,m,p,close=True),q
def hand(p):
    # Four sets of three phalanges wrap around the shaft behind the thumb.
    palm=[(.643,.432,-2.896,.021,.038),(.622,.412,-2.684,.168,.247),(.599,.39,-2.368,.313,.374),
          (.499,.341,-2.067,.437,.553),(.419,.298,-1.764,.397,.583),(.341,.313,-1.562,.363,.586),
          (.246,.381,-1.33,.285,.471),(.174,.392,-1.251,.131,.227),(.061,.464,-1.201,.024,.031)]
    wide=G.lo==1511
    if wide:
        palm=[(.614,.387,-2.785,.027,.036),(.59,.343,-2.574,.248,.247),(.549,.336,-2.368,.417,.387),
          (.503,.347,-2.09,.424,.453),(.437,.363,-1.787,.338,.443),(.309,.346,-1.579,.287,.456),
          (.244,.398,-1.35,.278,.409),(.177,.417,-1.268,.132,.213),(.051,.466,-1.201,.02,.026)]
    limb('Thenar and palm  /  掌心',palm,GRIP,p,turn=-11,ripple=.022)
    for j in range(4):
        a=group(['Forefinger','Middle finger','Ring finger','Little finger'][j],(0.,0.,(-1.299-.342*j if wide else -1.247-.351*j)),p=p,sz=.061)
        r=[.162,.187,.179,.164][j]
        d=[.0,-.021,.006,.061][j]
        path=[(.394,.472,-.093,.097,.076),(.154,.544,-.028,1.07*r,1.04*r),(-.136,.558,.022,r,r),
             (-.387,.423,.018,r*1.08,r*1.104),(-.572,.233,.009,r,r),(-.567,.067+d,-.047,r*1.064,r*1.117),
             (-.493,-.193+d,-.089,r*1.019,r*1.118),(-.423,-.346+d,-.137,r,r),
             (-.227,-.396+d,-.167,r*.916,r*.943),(-.129,-.378+d,-.17,r*.827,r*.851),
             (-.041,-.509+d,-.171,r*.493,r*.601),(-.019,-.508+d,-.169,.009,.008)]
        if wide:
            # Bend at PIP and DIP, taper to a broad oval pad on the grip.
            reach=[1.247,1.112,1.177,1.101][j]
            if j==1:r*=.932
            path=[(x*(1.032 if x>0 else reach),y+.046,z+.014,w*.96,h*1.032) for x,y,z,w,h in path[:6]]
            lift=[-.017,.009,.122,.061][j]
            path[5:]=[(-.561*reach,.064+d,.051+lift,r*1.04,r*1.014),
                       (-.52*reach,-.099+d,-.023+lift,r*.928,r*1.017),
                       (-.449*reach,-.173+d,-.147+lift,r*1.01,r*1.074),
                       (-.341*reach,-.183+d,-.279+lift,r*.926,r*1.067),
                       (-.224*reach,-.213+d,-.403+lift,r*.618,r*.911),
                       (-.081*reach,-.291+d,-.451+lift,r*.461,r*.53),
                       (-.054*reach,-.291+d,-.462+lift,.019,.012)]
        q,v=limb('Finger casting',path,GRIP,a,(0,0,1),turn=-9,ripple=.009)
        for i in [39,57]:
            curve('Knuckle crease',v[i,5:21,:],.0027,COLD,a,res=1)
        if wide:
            ball('Nail',(-.34*reach,-.355+d,-.285+lift),(.072,.015,.109),GRIP,28,a,(10,-37,-28))
        else:ball('Nail',(-.281,-.472+d,-.158),(.101,.023,.087),DULL,28,a,(3,9,17))
    # Opposition and metacarpal pad. The thumb crosses in front on a diagonal.
    thumb=[(.849,.197,-2.644,.224,.164),(.762,-.059,-2.343,.261,.307),(.597,-.23,-2.049,.231,.269),
           (.453,-.427,-1.843,.231,.186),(.262,-.549,-1.631,.196,.19),(.034,-.614,-1.477,.18,.186),
           (-.213,-.561,-1.353,.173,.168),(-.353,-.474,-1.225,.164,.191),(-.379,-.443,-1.116,.129,.14),
           (-.377,-.419,-1.029,.046,.079),(-.366,-.408,-1.024,.006,.014)]
    if wide:
        # The thumb turns around the distal joint. The base continues into
        # the wrist, beneath the thenar pad, rather than ending on its surface.
        thumb=[(.502,.346,-2.819,.064,.036),(.558,.256,-2.609,.208,.149),(.608,.129,-2.32,.231,.261),
               (.551,-.012,-2.078,.244,.221),(.373,-.271,-1.838,.187,.14),(.221,-.481,-1.675,.141,.102),
               (.08,-.606,-1.501,.137,.128),(-.048,-.647,-1.381,.149,.134),(-.123,-.621,-1.235,.142,.147),
               (-.218,-.534,-1.121,.127,.132),(-.241,-.497,-1.054,.096,.088),(-.223,-.454,-.991,.011,.024)]
    q,v=limb('Thumb  /  拇指',thumb,GRIP,p,turn=4,ripple=.014)
    if wide:ball('Thumbnail',(-.194,-.659,-1.134),(.069,.013,.095),GRIP,28,p,(26,-21,-13))
    else:ball('Thumbnail',(-.399,-.586,-1.166),(.118,.032,.146),DULL,28,p,(16,-18,-12))
    curve('Thumb joint',v[55,13:28,:],.0037,COLD,p,res=1)
def lattice(p):
    # Raised arcade, medallions and paired spiral infills around the balcony.
    a=group('Lantern grille   /   环廊',p=p)
    for z,r,t,m in [(-.08,1.32,.041,EDGE),(.018,1.398,.073,DULL),(.11,1.327,.047,COPPER),(.18,1.27,.032,STEM),(.62,1.257,.043,DULL),(.717,1.23,.025,STEM),(.938,1.165,.022,DULL)]:
        torus('Balcony rim',(0,0,z),r,t,m,100,a,s=10)
    for j in range(24):
        h=group('Arcade  %02d'%(j+1),rot=(0,0,j*15),p=a,sz=.041)
        rod('Pillar',(1.284,0,.079),(1.179,0,.942),.021,STEM,12,h)
        for z,r in [(.183,1.289),(.613,1.248),(.687,1.23)]:ball('Cap',(r,0,z),.044,DULL,14,h)
        pts=[]
        for i in range(24):
            t=i/23.
            u=rad(15)*t
            z=.174+.427*sin(pi*t)**.8
            pts.append(((1.276-.036*z)*cos(u),(1.276-.036*z)*sin(u),z))
        curve('Arch',pts,.022,COPPER,h)
        for s in [-1,1]:
            a0=rad(7.5)
            t=np.linspace(.0,1.,47)
            y=s*(.073-.083*(1.-t*.814)*np.cos(t*TAU*1.22))
            z=.363+.107*np.sin(t*TAU*1.22)*(1.-t*.814)
            x=1.271-z*.047
            curve('Wrought scroll',np.stack([x*cos(a0)-y*sin(a0),x*sin(a0)+y*cos(a0),z],-1),.0121,DULL,h,res=1)
            rod('Cross strap',(1.284,0,.177),((1.279)*cos(a0*s),(1.279)*sin(a0*s),.616),.0112,COLD,10,h)
        cyl('Stud',(1.301,0,.406),.04,.112,COPPER,8,h,(0,90,0))
        ball('Outer jewel',(1.372,0,.413),.046,DULL,12,h)
    return a
def flame(p):
    # Four thin curved tongues and their rolled seams rise off the lantern.
    a=group('Flame   /   造型铜焰',p=p)
    profiles_=[
    [(.0,.022,.362,.774,.846),(-.037,-.046,.786,.872,1.023),(-.087,-.057,1.29,.814,.928),
     (-.149,-.055,1.747,.709,.781),(-.137,-.04,2.117,.598,.557),(.091,-.019,2.39,.368,.421),
     (.281,.013,2.456,.18,.168),(.377,.0,2.59,.019,.021)],
    [(.063,-.181,.61,.561,.721),(.089,-.379,1.086,.547,.726),(.36,-.361,1.509,.438,.597),
     (.699,-.267,2.071,.331,.467),(1.082,-.053,2.442,.263,.372),(1.395,-.018,2.737,.211,.307),
     (1.628,.031,2.997,.129,.206),(1.761,.066,3.374,.053,.083),(1.77,.072,3.494,.011,.013)],
    [(-.49,-.063,.551,.461,.467),(-.647,-.181,.933,.517,.481),(-.699,-.134,1.433,.539,.563),
     (-.572,-.061,1.853,.441,.451),(-.278,.033,2.229,.316,.351),(-.017,.004,2.544,.249,.237),
     (.068,-.037,2.661,.106,.151),(.216,-.006,2.944,.014,.021)],
    [(-.247,-.561,.613,.347,.536),(-.221,-.664,1.081,.332,.483),(-.061,-.718,1.358,.241,.461),
     (.223,-.81,1.681,.161,.339),(.271,-.771,1.891,.147,.196),(.389,-.621,2.107,.109,.151),
     (.502,-.496,2.21,.04,.086),(.704,-.308,2.373,.021,.03)]]
    if G.lo==1511:
        from liberty_pose import copper_fire
        return copper_fire(a,FIRE,COLD)
    for j,sp in enumerate(profiles_):
        q,v=limb('Flame leaf %02d'%(j+1),sp,FIRE,a,turn=-16 if j%2 else 26,ripple=.071,count=5)
        curve('Fold',v[3:81,29],.0062,COLD,a,res=1)
    return a
def torch(root):
    section('31    ·    火炬手柄、灯座与环廊')
    a=group('Torch   /   火炬',WIDE_LAMP if G.lo==1511 else LANTERN,WIDE_TILT if G.lo==1511 else LAMP_ANGLES,root)
    lathe('Fluted pedestal',(0,0,0),[(.071,-4.922),(.174,-4.887),(.232,-4.806),(.237,-4.711),
         (.161,-4.657),(.163,-4.61),(.217,-4.53),(.286,-4.473),(.368,-4.248),(.366,-4.13),(.338,-4.081),(.358,-1.072),
         (.441,-1.023),(.533,-.952),(.548,-.856),(.624,-.811),(.637,-.742),(.66,-.663),(.747,-.514),(.911,-.319),
         (1.146,-.158),(1.316,-.094),(1.321,.096),(1.078,.141),(1.048,.291),(1.022,.657),(1.115,.717)],STEM,84,a)
    for z,r,t,m in [(-4.63,.192,.026,COPPER),(-4.547,.252,.038,STEM),(-4.131,.391,.032,DULL),(-4.067,.374,.019,EDGE),(-1.014,.469,.041,DULL),(-.901,.567,.047,COPPER),(-.833,.606,.036,DULL),(-.151,1.171,.061,DULL)]:
        torus('Pedestal ring',(0,0,z),r,t,m,68,a)
    for j in range(24):
        k=group('Rib   %02d'%j,rot=(0,0,j*15),p=a,sz=.042)
        rod('Vertical flute',(.352,.0,-4.119),(.367,0,-1.036),.022 if G.lo==1511 else .027,DULL,12,k)
        curve('Basket flute',[(.594,0,-.81),(.697,.0,-.631),(.827,.0,-.395),(1.031,0,-.233),(1.242,0,-.12)],.044,COPPER,k,res=3,soft=True)
        if j%2==0 or G.lo==1511:
            ball('Fluted stop',(.314,0,-4.335),(.043,.053,.177),COPPER,20,k,(0,19,0))
    if G.lo==1511:
        lathe('Spun collar',(0,0,0),[(.399,-1.788),(.412,-1.401),(.403,-1.131),(.498,-.981)],GRIP,72,a)
        # Raised bronze flutes on the exposed portion below the grip.
        for j in range(12):
            d=j*TAU/12
            x,y=cos(d),sin(d)
            curve('Flute bead',[(.292*x,.292*y,-4.431),(.399*x,.399*y,-4.178),(.385*x,.385*y,-4.092),(.389*x,.389*y,-2.478)],.0121,EDGE,a,res=3,soft=True)
        torus('Lower eyelet',(0.,0.,-4.947),.094,.032,STEM,48,a,(90,0,0))
    if G.lo==1511:
        # Lower ferrule and fluted grip, independent of the flame and palm.
        for part in a.children:
            part.scale.z*=1.036
            part.location.z*=1.036
            part.scale.x*=1.018
            part.scale.y*=1.018
    gallery=lattice(a)
    if G.lo==1511:
        for part in gallery.children:
            if part.name.startswith('Balcony rim') and part.location.z>.562:
                part.scale.z*=.662
        for j in range(36):
            g=group('Gallery palmette %02d'%j,rot=(0,0,j*10),p=gallery,sz=.03)
            curve('Cast leaf',[(1.31,0,.112),(1.29,.0,.226),(1.32,.053,.457),(1.341,.093,.527),(1.309,.12,.573)],.017,COPPER,g,res=2,soft=True)
            ball('Flower stop',(1.33,.054,.451),(.05,.043,.087),EDGE,12,g,(-16,22,-31))
            rod('Flame stay',(1.303,.0,.573),(1.4,.014,.709),.018,DULL,10,g)
        for j in range(24):
            h=group('Skirt rivet %02d'%j,rot=(0,0,j*15+7.5),p=a,sz=.02)
            curve('Inner cove',[(.647,0,-.814),(.69,-.017,-.612),(.87,-.061,-.372),(1.139,-.094,-.241)],.023,STEM,h,res=2,soft=True)

    if G.lo==1511:
        gallery.scale=(1.034,1.04,1.074)
        gallery.location.z-=.103
        from liberty_ferrule import lamphouse
        lamphouse(a)
        for j in range(18):
            g=group('Outer medallion %02d'%j,rot=(0,0,20*j+.713),p=gallery,sz=.033)
            t=np.linspace(0.,TAU,46)
            y=.174*np.sin(t);z=.391+.221*np.cos(t)
            x=1.343-.073*(z-.39)-.113*y**2
            curve('Repoussé oval',np.stack([x,y,z],axis=1),.0141,ALLOY,g,res=1)
            for sign in [-1.,1.]:
                t=np.linspace(0.,TAU*1.31,39)
                x=1.341-.023*np.cos(t);y=sign*(.074+.11*np.cos(t)*np.exp(-.23*t))
                z=.377+.144*np.sin(t)*np.exp(-.23*t)
                curve('Copper curl',np.stack([x,y,z],axis=1),.011,DULL,g,res=1)
        for j in range(36):
            q=rad(10.*j)
            ball('Bolt on skirt',(1.355*cos(q),1.355*sin(q),.111),.021,EDGE,10,gallery)
    section('32    ·    四层铜焰')
    f=flame(a)
    if G.lo==1511:f.scale=(1.071,1.036,1.102);f.rotation_euler.y=rad(.734)
    section('33    ·    手掌、指节与握姿')
    grasp=group("Fist   /   包握角度",rot=(0.,0.,-29.95 if G.lo==1511 else -31.75),p=a,sz=.097)
    hand(grasp)
    return a,f

def arm(root):
    textures()
    lantern,fire=torch(root)
    section('34    ·    抬起的前臂与衣褶')
    a=group('Arm   /   右臂',p=root)
    sp=[(-2.587,.427,-1.631,.947,1.046),(-2.746,.36,-.381,1.101,1.122),
        (-3.496,.182,.468,1.046,1.037),(-4.014,-.063,1.531,1.013,.91),(-4.61,-.295,2.464,.903,.861),
        (-4.921,-.588,3.128,.847,.872),(-5.214,-.776,3.736,.811,.756),(-5.464,-.898,4.291,.763,.692),
        (-5.731,-1.018,4.873,.641,.574),(-5.937,-1.149,5.397,.532,.488),(-6.11,-1.197,5.817,.515,.51),
        (-6.31,-1.181,6.27,.46,.493),(-6.46,-1.178,6.489,.354,.369),(-6.496,-1.142,6.631,.204,.187)]
    if G.lo==1511:
        from liberty_pose import RIGHT_ARM,cast_arm
        q,v=cast_arm(RIGHT_ARM,GRIP,a)
    else:
        sp=[(x-.229*bound((z-1.7)*.316)-.174*bound((z-.12)*.481),y,z,w*.915,h*.897) for x,y,z,w,h in sp]
        q,v=limb('Arm • repoussé',sp,GRIP,a,turn=24,ripple=.0061,count=7,res=152,cols=89)
    for j in ([] if G.lo==1511 else [53,99,131]):
        curve('Joined sheet',v[j],.0053,STEM,a,cyclic=True,res=2)
    for j in ([] if G.lo==1511 else [0,35,71]):
        curve('Long seam',v[22:125,j],.0037,COLD,a,res=1)
    # Deep folded bronze. Overlapping sleeves cover the shoulder where it meets the street.
    points=[(-4.686,-.386,2.662,.511,.477),(-4.526,-.287,2.326,.814,.816),
          (-4.224,-.179,1.941,.956,.968),(-3.918,.176,1.171,1.099,1.051),
          (-3.236,.119,.146,1.26,1.09),(-2.34,.121,-.201,1.297,1.027),
          (-.806,.411,-.191,1.417,1.046),(.577,.291,-.251,1.61,1.17),
          (1.498,.377,-.521,.939,.976)]
    points=[(x+.168 if G.lo==1511 else x,y+.197,z-.209 if x>=-2.42 else z-.046,w*.873,h*.854) for x,y,z,w,h in points]
    limb('Mantle • main volume',points,SLEEVE,a,turn=68,ripple=.092,count=5,res=149,cols=109)
    from liberty_drape import royal
    royal(a)
    # Neck merges into shoulder below the jaw.
    limb('Neck',[(.39 if G.lo==1511 else .44,.383,-1.336,1.34,1.312),(.614 if G.lo==1511 else .391,.418,.271,.83 if G.lo==1511 else 1.294,.693 if G.lo==1511 else 1.186),
        (.261 if G.lo==1511 else .093,.431,1.344,1.117 if G.lo==1511 else 1.251,1.181),(.056,.287,2.342,1.137,1.178)],COPPER,a)
    return a,lantern,fire
def cast_lighting():
    return [
     area('Upper arm contour',(-5.898,1.894,6.874),(-5.247,-.893,4.186),1571.,.316,1.128),
     area('Arm edge east',(-3.694,1.027,5.416),(-5.368,-.635,4.17),198.,.139,1.871),
     area('Shoulder light',(-3.551,1.99,4.476),(-3.,.471,2.2),779.,1.183,.281),
     area('Arm bounce',(-7.447,-1.738,.944),(-4.776,-.681,2.647),49.,1.374,.31),
     area('Basket silver',(-5.916,-.794,7.954),(-7.041,-1.341,7.413),161.,.596,.632),
     area('Nail light',(-8.571,-2.681,5.94),(-7.,-1.627,6.231),33.,1.088,.634),
     area('Palm glint',(-9.71,-2.331,7.171),(-7.041,-1.811,6.195),87.,.308,1.27)]

def dew(v,p,seed,rims=False):
    # A disconnected low-poly droplet field. Geometry catches the rim light at grazing angles.
    m=mat('Rain droplets',.46,.893,.132,.019,113.)
    bsdf(m).inputs['Coat Weight'].default_value=.584
    rng=np.random.default_rng(seed)
    if rims:
        # Droplets collect where the draped sheet rolls into the rim, clustered in the deeper flutes.
        n=3967 if len(v)>90 else 2804
        ii=np.rint((len(v)-1)*(1.-.216*rng.random(n)**2.67)).astype('int32')
        j=rng.integers(1,v.shape[1]-1,size=n)
        centers=v[ii,j].copy()
        centers[:,1]-=.009+.017*transit((ii.astype(float)-141.)/9.)
    else:centers=v[rng.integers(46,len(v)-7,size=1573),rng.integers(0,v.shape[1],size=1573)]
    t=np.arange(7)*TAU/7
    poly=np.asarray([[.0,.0,1.]]+[[cos(a),sin(a),.18] for a in t]+[[.72*cos(a+.31),.72*sin(a+.31),-.61] for a in t]+[[0.,0.,-1.]])
    faces=[]
    for j in range(7):
        a=j+1;b=(j+1)%7+1
        faces.extend([(0,a,b),(a,a+7,b+7),(a,b+7,b),(15,b+7,a+7)])
    r=.0037+.0237*rng.random(len(centers))**3.21
    if rims:r*=.824
    if G.lo==1434:r*=.644 if rims else .531
    vs=centers[:,None,:]+poly[None,:,:]*r[:,None,None]
    fs=np.arange(len(centers))[:,None,None]*16+np.asarray(faces)[None,:,:]
    o=mesh('Droplets on gathered cloth',vs.reshape((-1,3)).tolist(),fs.reshape((-1,3)).tolist(),m,p,smooth=True)
    for n,d in enumerate([.258,1.641,5.519]):
        name='Wet specular '+str(n)
        if name not in G.m:
            light=emit(name,d*(.581 if G.lo==1434 else 1.),.238,.121,.941)
            if hasattr(light.cycles,'emission_sampling'):light.cycles.emission_sampling='NONE'
            if G.lo>1500:power(light,(1510,d*1.12),(1566,d*1.12),(1570,d*.343),(1574,.0))
        o.data.materials.append(material(name))
    k=rng.choice([0,1,2,3],len(centers),p=[.456,.176,.222,.146])
    if rims:
        k=k*rng.choice([0,1],len(k),p=[.263,.737])
        k[(ii/len(v)<.867) & (rng.random(len(k))<.833)]=0
        k[centers[:,2]<.484]=0
    else:k[centers[:,2]<1.21]=0
    ids=np.broadcast_to(k[:,None],(len(k),len(faces))).copy()
    ids[:,:7]=0
    ids[:,19:24]=np.where(np.arange(len(k))[:,None]%3,0,k[:,None])
    o.data.polygons.foreach_set('material_index',np.asarray(ids.reshape(-1),dtype=np.int32))
    return o
