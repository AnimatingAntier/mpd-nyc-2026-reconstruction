"""03 • Travelling cable saddles, vertical suspenders and two stay fans.
Each hanger is a separate axis in Blender. The four banks, and each fan,
can also be moved as complete rigs independently of the stonework.
"""
from span_metal import *

def cable_coats():
    # The outer rods retain a faint interrupted specular line at the edge of the light.
    glint('West | silver wire',.248,.002,(1.21,1.,1.741),253,(.475,.631),False,.311,.082,.78)
    glint('West | wire shadow',.013,.03,(1.,1.,.194),417,(.411,.576),False,.32,.029,.82)
    glint('West | diagonal',[(111,.00005),(125,.00006),(133,.00022),(136,.00035),(138,.0004),(139,.0008)],.014,(1.3,1.4,2.),233,(.367,.553),False,.342,.034,.53)
    glint('West | strand return',[(111,.0),(118,.001),(127,.0014),(134,.0017),(136,.087),(137,.113),(138,.467),(139,1.57)],.581,(1.,1.,2.84),17,(.356,.681),False)
    glint('West | rear thread',[(111,.048),(118,.073),(127,.137),(134,.296),(139,.558)],.041,(1.2,2.,.377),357,(.399,.616),False,.216,.047,.641)
    glint('West | slender',[(111,.859),(118,.918),(127,1.43),(134,2.27),(139,3.311)],.003,(8.,2.,.516),218,(.414,.584),False)
    # The reflection travels from one bank to the next with the swing.
    phases=(111,113,116,121,126,131,135,138,139)
    rods=(
       (.0001,.0001,.0002,.006,.012,.012,.006,.002,.001),
       (.002,.002,.005,.011,.023,.038,.024,.015,.005),
       (.005,.009,.014,.021,.038,.051,.043,.029,.021),
       (.009,.031,.034,.039,.055,.066,.08,.119,.148),
       (.028,.041,.057,.069,.07,.089,.115,.156,.17),
       (.062,.073,.084,.079,.083,.088,.117,.147,.193),
       (.069,.078,.091,.081,.071,.084,.127,.169,.221),
       (.045,.061,.069,.066,.063,.089,.099,.159,.204))
    for n,row in enumerate(rods):
        glint('East | rod %d'%n,list(zip(phases,row)),.518,(.79,1.47,.216),386+n*9,(.361,.626),False,.263,.068,.76)
    glint('East | stay haze',[(111,.053),(113,.041),(116,.0283),(121,.015),(124,.0003)],.736,(.8,1.,.417),42,(.31,.587),False,.45,.019,.51)
    glint('East | stay flare',[(111,.032),(116,.021),(124,.002)],.688,(.8,1.,.417),17,(.31,.587),False,.45,.015,.56)
    glint('East | rear wire',[(111,.012),(116,.0026),(121,.0049),(126,.0061),(139,.0051)],.183,(1.414,.19,.51),991,(.321,.627),False)
    glint('East | needle light',[(111,.316),(118,.467),(128,.624),(138,.984),(139,1.656)],.0,(4.,1.,.762),731,(.514,.623),False)

    glint('East | column side',[(111,.056),(113,.038),(116,.014),(119,.007),(121,.002),(125,.001)],.526,(1.,1.,.256),652,(.376,.634),False)
    glint('East | split wire',[(111,.106),(116,.141),(126,.139),(139,.354)],.0,(2.,2.,1.04),711,(.516,.608),False)
    glint('West | return fan',[(111,.002),(116,.012),(121,.021),(126,.036),(132,.047),(137,.056),(139,.072)],.633,(2.,2.,.541),141,(.392,.589),False,.34,.017,.18)

def lost_focus(o,fac=1.):
    # Bundled tension wires resolve into a narrower silver core at the focus pull.
    scale(o,*[(t,(1+fac*(r-1.),1+fac*(r-1.),1.))for t,r in
              [(111,1.472),(113,1.273),(116,1.124),(121,1.013),(126,.914),(131,.903),(136,.787),(139,.571)]])
    return o

def cleat(p,z,r,m=WEB):
    cyl('Bushing',(0,0,z),r,.156,m,12,p,b=.009)
    for k in (-1,1):
        cyl('Thrust washer',(0,0,z+k*.079),r*1.17,.023,EDGE,16,p,b=.003)
    box('Eye bar',(0,0,z-.21),(r*.917,r*1.826,.309),m,.012,p,seg=1)
    rod('Pin',(-r*.823,0,z-.284),(r*.823,0,z-.284),r*.44,EDGE,10,p)

def suspenders(refs,steel):
    cable_coats()
    (_,pier),_,(_,farpier)=refs
    w,bk,e,pm=steel
    main=section('09    ·    竖直吊杆   /   HANGERS')
    left=group('Hangers W   ·   西侧前排',(.017,0,0))
    right=group('Hangers E   ·   东侧前排',(.006,0,0))
    westback=group('Far W   ·   西侧后排',p=bk)
    eastback=group('Far E   ·   东侧后排')
    # The two hanger tracks have distinct end offsets at the expansion bearing.
    for j in range(-12,1):
        rodset=group('Suspender W %02d'%abs(j),(j,-.005,.0),p=left)
        top=13.235-abs(j)*.408+.012*j*j
        rod('Tension rod W',(0,0,-.53),(0,0,top), .0161,'West | wire shadow',14,rodset)
        rod('Reflected tine',(-.012,-.002,.206),(-.012,-.002,top),.0039,'West | silver wire',8,rodset)
        cleat(rodset,.034,.064)
    for j in range(7,26):
        a=group('Suspender E %02d'%j,(j+.274,.006,.0),p=right)
        top=14.361-min(j-7,14)*.432
        dial=min(max(j-9,0),7)
        lost_focus(rod('Outer wire E',(0,0,-.085),(0,0,top),.0219,'East | rod %d'%dial,14,a))
        if j in (9,10,11,12,13):
            lost_focus(rod('Polished foot',(.006,-.017,.688),(.006,-.017,3.109),.0156,'East | column side',12,a),.876)
        rod('Internal tie E',(0,0,-2.289),(0,0,-.073),.0181,COLD,14,a)
        rod('Twisted shadow',(.016,.006,-2.111),(.016,.006,top),.0064,DULL,10,a)
        cleat(a,-1.29,.049)
        cyl('Flanged sleeve',(0,0,-.051),.039,.116,EDGE,14,a)
    for j in range(-16,3):
        x=1.083*j-3.92
        a=group('Suspender rear W %02d'%abs(j),(x+.041,AWAY+.063,0.),p=westback)
        rod('Far trace',(.0,0,0.),(-.023,.0,11.641),.0142,'West | rear thread',10,a)
        rod('Dark side',(.013,.006,.0),(.013,.006,11.641),.0068,WEB,9,a)
        # Short disconnected specular catches, independent of the core.
        for h in range(5):
            z=.077+((h*1.513+j*.877)%4.66)
            rod('Borrowed silver',(-.009,-.021,z),(-.009,-.021,z+.424),.0152,'West | slender',8,a)
        cyl('Junction barrel',(0,0,.169),.048,.376,EDGE,16,a)
    for j in range(7,22):
        a=group('Suspender rear E %02d'%j,(j+.26,AWAY+.046,0.),p=eastback)
        rod('Far rod E',(0.,0,-1.173),(.102,.0,11.611),.0164,'East | rear wire',12,a)
        rod('Filament E',(-.011,-.012,-.061),(.091,-.012,11.611),.0058,'East | needle light',9,a)
        rod('Saddle tie E',(.139,-.087,.129),(.172,-.087,11.533),.0092,'East | split wire',11,a)
        cleat(a,.121,.046)
    # Supporting catenaries run above the crop. Their junctions remain modelled for camera edits.
    for k,source in enumerate([left,right]):
        pts=[]
        for j in range(-14,3) if k==0 else range(6,28):
            z=13.235-abs(j)*.408+.012*j*j if k==0 else 14.361-min(j-7,14)*.432
            pts.append((j+(.274 if k else 0.),0,z))
        curve('Supporting cable',pts,.086,DULL,source,res=3)
        curve('Outer strand',[(x,y+.116,z+.061)for x,y,z in pts],.038,EDGE,source,res=2)

    section('10    ·    两组扇形斜索   /   STAYS')
    front=group('Stay saddle   ·   前排索鞍',p=pier)
    fan1=group('Fan W   ·   细斜拉索',p=front)
    fan2=group('Fan E   ·   近景斜拉索',p=front)
    fan3=group('Fan return   ·   后排斜拉索',p=farpier)
    loc(fan3,(111,(-.024,0.,0.)),(116,(-.031,0.,0.)),(121,(-.04,0.,0.)),(126,(-.063,0.,0.)),
        (131,(.011,0.,0.)),(135,(-.016,0.,0.)),(137,(-.05,0.,0.)),(139,(-.099,0.,0.)))
    for i in range(18):
        a=(-9.519-i*.914,-.182,-.018)
        b=(.087,-.192,15.469+.011*i)
        rod('Spoke W %02d'%i,a,b,.0047,'West | diagonal',10,fan1)
        # Interrupted edge on the lit side of the last few spokes.
        if i<12:
            delta=V((.0091,-.0041,-.0091*(b[0]-a[0])/(b[2]-a[2])))
            rod('Spun edge',V(a)+delta,V(b)+delta,.0039,'West | strand return',8,fan1)
        dir=(V(b)-V(a)).normalized()
        rod('Stay socket W',a,V(a)+.186*dir,.028,EDGE,10,fan1)
        a=(13.769+i*.864,-.19,-.017)
        b=(2.17,-.197,18.151-i*.074)
        lost_focus(rod('Spoke E %02d'%i,a,b,.0365,'East | stay haze',14,fan2),.311)
        rod('Braid E %02d'%i,V(a)+V((.023,.009,0)),V(b)+V((.027,.013,0)),.0132,'East | stay flare',10,fan2)
        # Soft reflected diagonal row beyond the promenade.
        xb=-12.406+.892*(6-i)
        rod('Spoke far W %02d'%i,(xb,9.62,.011),(3.172,9.78,15.815),.0279,'West | return fan',10,fan3)
    return left,right,westback,eastback,front
