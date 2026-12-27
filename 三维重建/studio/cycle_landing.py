"""Steel landing, scuffed granite flights, independent handrails, subway entrance.
All dimensions and lighting use scene units. The two flights ride independently
so that the staged reveal can be re-timed without disturbing the centre stand.
"""
from rig import *
import numpy as np
import cycle_iron as iron
import cycle_passes as passes
import cycle_landing_pose as A
from cycle_lens import interpolation
from pedal import wires

GRIT='人行道  /  Granite'
ASH='立面  /  Reclaimed brick'
JOINT='缝  /  Pitch'
GUM='旧橡胶  /  Tread'
PITCH='扶手  /  Black steel'
EDGE='暗钢  /  Magnetite'
STEEL0='拉丝钢  /  Pickled steel'
TUBE='罩面  /  Zinc'
SLATE='网格  /  Perforated metal'
TARP='篷布  /  Drapery'
GLINT='抛光棱  /  Abrasion'
DULL='磨边  /  Rolled flange'
BRITE='白边  /  Brake cut'
MILK='标字  /  Reflex'
COLD='进站灯  /  Glass'
MATTE='炭  /  Diffuse'
def palette():
    mat(GRIT,.189,.314,.462,.612,78.,.46,.916)
    mat(ASH,.211,.217,.453,.746,44.,.62,.957)
    mat(JOINT,.009,.065,.719,.34,53.,.25,.5)
    mat(GUM,.0048,.014,.749,.182,102.,.119,.482)
    mat(PITCH,.0163,.838,.247,.021,112.,.511,.174)
    mat(EDGE,.086,.821,.361,.224,101.,.417,.593)
    mat(STEEL0,.193,.883,.224,.232,80.,.53,.517)
    mat(TUBE,.297,.871,.241,.058,132.,.532,.43)
    mat(SLATE,.108,.419,.464,.296,63.,.52,.73)
    mat(TARP,.038,.16,.399,.101,106.,.474,.548)
    mat(MATTE,.026,.024,.771,.183,68.,.132,.929)
    for n,v,r,m,k in [(GLINT,.378,.267,.89,.74),(DULL,.134,.276,.811,.057),(BRITE,.451,.196,.743,2.917),
                     (MILK,.45,.363,.16,.896),(COLD,.82,.211,.119,3.327)]:
        iron.gleam(n,k,v,r,m)
    # Two frequencies of aggregate. The broad pattern changes the base colour
    # independently of the sharply lit fine grains of quartz in the normal.
    for mn in (GRIT,ASH):
        m=material(mn);nt=m.node_tree;bs=bsdf(m);link=nt.links.new
        coord=next(o for o in nt.nodes if o.type=='TEX_COORD')
        micro=next(o for o in nt.nodes if o.type=='VALTORGB')
        micro.color_ramp.elements[0].position=.391;micro.color_ramp.elements[1].position=.647
        a=nt.nodes.new('ShaderNodeTexNoise');a.location=(-801,729)
        a.inputs['Scale'].default_value=3.52 if mn==GRIT else 8.11;a.inputs['Detail'].default_value=6.8
        link(coord.outputs['Object'],a.inputs[0])
        b=nt.nodes.new('ShaderNodeMapRange');b.location=(-494,785)
        b.inputs['From Min'].default_value=.321;b.inputs['From Max'].default_value=.673
        b.inputs['To Min'].default_value=.137;b.inputs['To Max'].default_value=1.613
        b.clamp=True;link(a.outputs[0],b.inputs[0])
        c=nt.nodes.new('ShaderNodeMath');c.operation='MULTIPLY';c.location=(-184,631)
        link(micro.outputs[0],c.inputs[0]);link(b.outputs[0],c.inputs[1]);link(c.outputs[0],bs.inputs['Base Color'])

def move(id0,title,parent):
    """Local coordinates in these groups coincide with the survey at 942."""
    g=group(title,p=parent,sz=.316)
    for k,d in A.MOTION[id0].items():loc(g,(k,d))
    interpolation(g,'LINEAR')
    g['edit']='布景局部偏移量，可单独改时序和位置。'
    return g

def grit(name,p,count,rect,z0,metal,seed=2743,size=.014,frag=.12):
    """Low poly pebbles in one editable mesh per material."""
    g=random.Random(seed);pts=[];faces=[];j=0
    for i in range(count):
        x=g.uniform(rect[0],rect[2]);y=g.uniform(rect[1],rect[3])
        rr=size*(.137+.852*g.random()**2.7)
        aspect=g.uniform(.316,1.075);z=z0-g.uniform(.0,.219)*rr
        rot=g.random()*pi
        for a in range(5):
            t=rot+TAU*(a+g.uniform(-frag,frag))/5.
            pts.append((x+rr*cos(t),y+rr*aspect*sin(t),z))
        pts.append((x+g.uniform(-.619,.619)*rr,y+.236*rr,z+rr*g.uniform(.353,.84)))
        for a in range(5):faces.append((j+a,j+(a+1)%5,j+5))
        j+=6
    return mesh(name,pts,faces,metal,p=p)

def platform(street):
    section('21    ·    站台   /   Granular paving')
    g=group('承重地面   /   Landing',(0.,0.,0.),p=street)
    box('钢底座  /  Slab',(.0,.417,-.244),(15.1,2.43,.328),MATTE,.012,g)
    box('Waterproofing',(.0,.417,-.051),(14.9,2.423,.091),JOINT,.007,g)
    box('Leading steel edge',(.0,-.754,-.048),(14.714,.031,.081),EDGE,.006,g)
    for i in range(-6,6):
        for j in range(3):
            w=1.117;d=.859
            x=.14+(i+.5)*w;y=-.769+d*(j+.5)
            height=.084+random.uniform(-.0018,.0008)
            box('独立石板   /   Tile %02d · %d'%(i+7,j+1),(x,y,.5*height-.085),(w-.009,d-.007,height),GRIT,.006,g,seg=3)
            if i in [-2,-1,0] or j==0:
                rod('Crimped joint',(x-.558,y-.381,-.006),(x-.558,y+.391,-.006),.0022,STEEL0,9,g)
    box('Lip',(.0,-.789,-.008),(14.9,.016,.015),STEEL0,.0031,g)
    for i in range(-11,12):
        cyl('Rivet',(i*.549,-.914,-.045),.009,.015,EDGE,9,g,(90,0,0))
    for i in range(33):
        x=random.uniform(-4.417,4.47);y=random.uniform(-.717,1.63)
        if abs(x)<.31 and abs(y)<.31:continue
        pts=[(x,y,-.001)]
        for j in range(random.randint(3,8)):
            x+=random.uniform(-.031,.087);y+=random.uniform(.023,.062)
            if y>1.68:break
            pts.append((x,y,.0011))
        if len(pts)>1:curve('Hairline fracture',pts,.0027,JOINT,g,res=0)
    for j,m in enumerate((MATTE,JOINT,EDGE)):
        grit('Gravel · %d'%(j+1),g,728,(-4.94,-.737,4.94,1.671),.0004,m,2743+j,.0147)
    grit('Quartz',g,367,(-3.621,-.737,3.943,1.671),-.0013,TUBE,243,.0087)
    # Narrow bank behind the landing makes a long reflection. The asymmetric
    # bounce from the left separates the tyre from the darker back wall.
    area('细条反射  /  Edge of platform',(-1.114,1.881,.574),(-1.113,-.212,-.037),17.1,6.671,.117)
    area('入口左光   /   Landing key',(-2.217,.318,.974),(-2.113,.111,.0),21.3,1.329,.152)
    spot('路面   /   Oval pool',(.372,1.641,1.883),(.114,.003,.0),9.,71.,.163,.973)
    area('右地砖集光   /   Right paving',(2.488,1.309,.918),(2.01,.0,-.023),7.62,1.431,.091)
    passes.pair(g,.0,1.);passes.slash(g,.42)
    return g

def riser(parent,sign,i):
    # A stringer along each end of the tread. Riser blocks are jointed along
    # their width. The taper belongs to the entrance, independent of lens FOV.
    n=i+1;z=.1806*n
    block=group('步级   /   Step %d'%n,(sign*(.041+i*.3762),.0,.0),p=parent,sz=.067)
    w=2.898
    grad=.0627+.0026*i
    for j in range(4):
        dy=w/4.;offset=(j+.5)*dy
        side=ASH if sign>0 else GUM
        box('Stone riser',(.184*sign,offset,z-.093-grad*offset),(.379,dy-.006,.182),side,.006,block,(-math.degrees(grad),0,0),seg=3)
        box('Bolt',(-.005*sign,dy*(j+.031),z-.091-grad*dy*j),(.014,.008,.18),EDGE if sign>0 else MATTE,.002,block,(-math.degrees(grad),0,0))
    box('Step backing',(.186*sign,-.045,z-.091),(.387,.14,.185),MATTE,.004,block)
    box('Steel tread',(.166*sign,w*.5,z-.004-grad*w*.5),(.418,w+.073,.019),EDGE if sign>0 else PITCH,.005,block,(-math.degrees(grad),0,0))
    for j in range(6):
        a=.012+j*.061
        rod('Nonslip',(a*sign,.012,z+.007),(a*sign,w-.006,z+.007-grad*w),.0046,GUM,8,block)
    rr=EDGE if sign<0 and i>0 else GLINT
    rod('Stair nosing',(-.043*sign,-.104,z+.007),(-.043*sign,w+.023,z+.007-grad*w),.0047,rr,12,block)
    # Narrow return around the corner of the nosing.
    rod('End cap',(-.043*sign,-.101,z+.007),(.317*sign,-.101,z+.007),.0053,EDGE,11,block)
    if sign<0 and i==0:
        rod('Wear',(.041,.254,z+.013),(.041,w,z+.013-grad*w),.0041,BRITE,12,block)
    return block

def curl(parent,sign,far=False):
    x,y,z=A.PIVOTS['hookR' if sign>0 else 'hookL']
    if far:x-=sign*.276;y+=1.519;z-=.071
    if sign>0 and not far:x+=.037
    g=group('远侧弯管' if far else '近侧弯管',(x,y,z),p=parent,sz=.082)
    r=.093 if far else .102
    run=.466 if sign<0 else .512
    stop=2.12 if sign<0 else 2.319
    # semicircular open end, tangent to the straight section.
    path=[]
    for t in np.linspace(-.45*pi,.5*pi,27):
        path.append(((r-r*cos(t))*sign,.0,r*sin(t)))
    def extend(a,h):path.append((a*sign,.0,h))
    extend(run,r)
    for k in range(1,9):
        t=k/8.;extend(run+.21*t,r+.057*t*t)
    end=r+.057+(stop-run-.21)*.529
    extend(stop,end)
    extend(stop+.094,end+.028);extend(stop+.193,end+.038);extend(stop+.413,end+.038)
    curl=curve('弯头  /  Steel handrail',path,.0224 if far else .0289,PITCH,g,res=5)
    curl['bend_radius']=r
    # Worn highlights are pieces of the actual tubing in 3D.
    if sign<0:
        for i in [-1.,1.]:
            curve('Slip edge',[(a,-.011,c+i*(.021 if far else .0251))for a,b,c in path[27:]],
                  .0038 if far else .0036,BRITE if i>0 else MILK,g,res=2)
    if sign>0:
        segment=[((r-r*cos(t))*sign,.0,r*sin(t)) for t in np.linspace(-.116*pi,.248*pi,15)]
    else:
        segment=[((r-r*cos(t))*sign,.0,r*sin(t)) for t in np.linspace(-.438*pi,-.052*pi,15)]
    curve('Return',[(a-.012*sign,-.024,c-.008) for a,b,c in segment],.0043,BRITE if sign<0 or far else GLINT,g,res=2)
    for j,(u,h,foot) in enumerate([(.331,r,-z),(stop+.141,end+.038,1.058-z)]):
        xx=u*sign
        if j==1 and (far or sign>0):continue
        rod('Post',(xx,.0,foot),(xx,.0,h),.0231,PITCH,22,g)
        cyl('Foot plate',(xx,.0,foot+.012),.076,.024,EDGE,24,g,b=.004)
        cyl('Sleeve',(xx,.0,foot+.041),.031,.054,STEEL0,18,g,b=.0046)
        for a in range(4):
            f=TAU*a/4
            cyl('Nut',(xx+.053*cos(f),.053*sin(f),foot+.026),.0094,.008,STEEL0,6,g)
        if j==0:
            rod('Sleeve edge',(xx-.0218,-.009,foot+.047),(xx-.0218,-.009,h),.003,GLINT if sign>0 else DULL,10,g)
    return g

def flight(street,sign):
    section('22    ·    西阶   /   Left stairs' if sign<0 else '23    ·    东阶   /   Right stairs')
    key='hookL' if sign<0 else 'hookR'
    g=move(key,'可调阶梯    /    Flight',street)
    # The treads, the two handrails and the side sign have separate channels.
    t=group('侧阶旋转基座    /   Stairs pivot',p=g,sz=.173)
    piv=V(A.PIVOTS[key])
    if sign>0:
        keys=[(891,19.233,1.293,-1.379,.112),(895,16.417,1.269,-1.147,.082),
           (900,13.036,1.241,-.878,.056),(904,9.941,1.139,-.467,.038),
           (914,4.865,.93,.142,.014),(919,2.913,.856,.213,.021),
           (923,2.386,.8175,.251,.023),(933,4.433,.815,.119,.042),
           (942,5.594,.8087,.024,.052),(957,6.213,.803,-.033,.057),
           (974,6.827,.801,-.058,.063)]
    else:
        keys=[(891,-14.73,-.957,-.947,.107),(900,-9.23,-.903,-.673,.076),
              (914,-5.13,-.746,-.512,.058),(923,-4.23,-.703,-.484,.048),
              (942,-4.13,-.679,-.468,.041),(974,-4.33,-.637,-.417,.027)]
    for k,tilt,x,y,z in keys:
        loc(t,(k,(piv.x+x,piv.y+y,z)));rotate(t,(k,(0.,0.,tilt)))
    interpolation(t,'LINEAR')
    for j in range(6):riser(t,sign,j)
    profile=[(.023*sign,-.314),(3.126*sign,-.314),(3.126*sign,1.081)]
    for i in reversed(range(6)):
        profile.append(((.023+i*.3762)*sign,.1806*(i+1)-.007))
        profile.append(((.023+i*.3762)*sign,.1806*i-.007))
    plate('Stringer',profile,.133,JOINT,t,(0.,-.098,.0),b=.005)
    box('Stair backing',(2.52*sign,1.412,.328),(1.09,3.132,1.224),MATTE,.011,t)
    for h in range(6):
        box('Vertical ribs',(sign*(h*.3762+.23),-.171,-.031),(.039,.047,.317+.133*h),EDGE,.005,t)
    curl(g,sign,False);curl(g,sign,True)
    if sign<0:
        # Backlit hairlines above the west entrance.
        area('西侧扶手掠光  /  West rail',(-3.873,1.414,1.527),(-3.129,-.376,.75),8.911,.164,.04,g)
        # Worn chevrons with a break at the lower edge.
        panel=group('反光指向   /   Chevron panel',(-4.531,-1.121,.173),p=g,sz=.117)
        box('Back plate',(0.,.002,.0),(.856,.034,.337),MATTE,.014,panel)
        flake=mat('缺损反光膜   /   Eroded foil',.169,.172,.146,.672,38.,.68,.982)
        wear=next(q for q in flake.node_tree.nodes if q.type=='VALTORGB')
        wear.color_ramp.elements[0].position=.469;wear.color_ramp.elements[1].position=.569
        for i in range(3):
            shape=[(-.112,-.147),(.006,-.147),(.111,.0),(.005,.149),(-.108,.149),(-.021,.0)]
            plate('Paint strip',shape,.007,flake,panel,(-.243+.283*i,-.019,.0),b=.003)
        spot('Entrance decal',(-4.731,-1.954,.432),(-4.472,-1.148,.207),23.67,53.,.121,.719,g)
    else:
        poster=group('标志   /   Motion',(5.576,-1.136,.472),(1.4,2.13,-3.5),g,sz=.121)
        box('Back plate',(0.,.002,.0),(.347,.02,.151),PITCH,.011,poster)
        rim('Badge',(.0,-.011,.0),.322,.125,.006,.0035,MILK,poster)
        type3('Wordmark','Motion',(.0,-.014,.017),.074,MILK,'Montserrat-ExtraBold',poster,stretch=.978)
        type3('Tag','PLUS DESIGN  /  NEW YORK',(.0,-.014,-.037),.019,MILK,'FiraSans-Bold',poster,stretch=1.21,tracking=1.12)
        spot('Side of lit steps',(2.713,.54,1.506),(4.191,.636,.471),281.,64.,.278,.634,g)
        area('Zinc on steps',(4.012,1.781,1.679),(5.382,.043,.717),57.9,1.64,.113,g)
    passes.pair(g,.0,.977);passes.slash(g,.663)
    return g

def wire_fence(street):
    section('24    ·    护网   /   Chain-link')
    truck=move('railing','侧栏轨道   /   Rear fence',street)
    g=group('立柱与网  /  Mesh',A.PIVOTS['railing'],p=truck,sz=.109)
    for i in range(3):
        x=i*1.117;z=.041*(i>0)+.101*i
        rod('Support',(x,0.,-1.34),(x,.0,z),.0163,STEEL0,16,g)
        rod('Edge of support',(x-.009,-.013,-1.337),(x-.009,-.013,z),.0068,GLINT if i!=1 else BRITE,10,g)
        for h in [-.568,-.491,-.114]:
            cyl('U-bolt',(x,.0,h),.024,.033,PITCH,12,g)
    for z in (-.013,-.868):
        rod('Lintel',(.0,.0,z),(2.223,.0,z),.0115,SLATE,12,g)
    # Crossed wires in two depth planes. The gaps, not a texture, transmit sky.
    for side in [-1,1]:
        spans=[]
        for i in range(-40,101):
            u=i*.056
            a,b=(max(.0,-u),min(.831,2.221-u))
            if b-a<.006:continue
            spans.append([(u+t,.004*side,-.027-(t if side>0 else .831-t))for t in [a,b]])
        wires('Interlaced wire',('access_fence',side),spans,.00382,SLATE,g,res=1)
    passes.pair(g,.0,.681)
    return truck

def build(s,street):
    palette()
    deck=platform(street)
    flights=[flight(street,j)for j in [-1.,1.]]
    fence=wire_fence(street)
    back=rear_entry(street)
    return dict(deck=deck,left=flights[0],right=flights[1],fence=fence,entry=back)

def windscreen(g):
    # Folded side of a suspended tarpaulin, with a second wind shape.
    points=[];shifted=[];faces=[]
    nx,nz=123,22
    for j in range(nz+1):
        v=j/nz;h=.251+v*1.864
        for i in range(nx+1):
            u=i/nx
            for gust,buf in [(0.,points),(1.,shifted)]:
                q=u*13.7*pi+sin(h*4.3+u*7.9)*.962+gust*sin(h*3.7+u*5.)*.811
                sag0=.05*cos(q)+.032*sin(q*2.43+h)+.01*sin(2.91*q+.15)+.012*sin(q*3.14+u)
                dx=.046*sin(3.4*h+u*2.)+.018*sin(8.*h+5.*u)+.086*gust*sin(h*3.7+u*8.)
                x=-2.719+2.883*u+dx*(1.-v)**.33
                y=4.397+.187*cos(u*10.)+sag0
                buf.append((x,y,h-.072*cos(16.*u)*v))
            if i and j:
                a=len(points)-1
                faces.append((a-nx-2,a-nx-1,a,a-1))
    ob=mesh('帆布    /    Wind screen',points,faces,TARP,p=g,smooth=True)
    ob.shape_key_add(name='Neutral');wind=ob.shape_key_add(name='风力   /   Gust')
    for v,co in zip(wind.data,shifted):v.co=co
    key(wind,'value',[(891,.217),(904,.621),(919,.377),(937,.96),(948,.493),(963,.641),(974,.127)])
    return ob

def rear_entry(street):
    section('25    ·    远景   /   Subway landing')
    truck=move('back','入口位移  /  Entrance offset',street)
    g=group('地铁台阶    /    Exit steps',p=truck,sz=.164)
    # Short rear flight and the high curved parapet.
    for i in range(8):
        z=.438+i*.117
        x=-4.179+i*.179
        box('Riser',(x,5.173,z-.061),(.206,1.379,.122),ASH,.009,g)
        rod('Polished edge',(x-.084,4.468,z),(x-.084,5.872,z),.006,EDGE,10,g)
    plates=[(-4.236,.011),(-4.236,.463),(-2.864,1.197),(-1.853,1.162),(-1.765,.011)]
    plate('Entrance wall',plates,.243,SLATE,g,(.0,4.424,.0),b=.026)
    for i in range(3):
        if i==0:z=.469
        else:z=.469+.153+i*.189
        p=[(-3.827,4.294,z+.046),(-2.931,4.309,z+.791),(-2.828,4.307,z+.791),
           (-2.216,4.346,z+.783),(-2.141,4.363,z+.82),(-1.761,4.706,z+.878)]
        curve('Exit rail',p,.024 if i==0 else .0167,TUBE,g,res=3)
        curve('Top flash',[(x,y-.011,z+.011) for x,y,z in p[:4]],.0051,GLINT,g)
    for x,z in [(-3.814,1.164),(-2.143,1.938)]:
        rod('Riser post',(x,4.311,.276),(x,4.311,z),.0122,EDGE,12,g)
    sign=group('提示牌   /   Reminder',A.PIVOTS['back'],(.0,.0,1.3),truck,sz=.106)
    box('Backing',(.0,-.392,.0),(.419,.024,.241),MATTE,.007,sign)
    iron.gleam('Soft type',.174,.282,.473,.48)
    for i,word in enumerate(['DO NOT','STOP','MOVING']):
        h=.076-i*.077
        if i==1:box('Reflective strip',(.0,-.417,h),(.323,.009,.062),DULL,.004,sign)
        type3('Line  %d'%(i+1),word,(.0,-.428,h),.078,'Soft type' if i!=1 else MATTE,'FiraMono-Bold',sign,
              stretch=.88,depth=.0014,tracking=1.14)
    windscreen(truck)
    box('Rail base',(-3.546,4.371,.207),(2.683,.471,.37),SLATE,.021,truck)
    for j in range(2):
        rod('Metal trim',(-4.395,4.113,.394+.007*j),(-2.177,4.113,.394+.007*j),.0071,STEEL0,12,truck)
    for j in range(8):
        cyl('Bolts',(-3.931+.206*j,4.207,.39),.021,.017,STEEL0,9,truck)
    area('远栏投光   /   Rear return',(-3.431,2.92,2.637),(-2.091,4.36,.811),12.39,1.346,.088,truck)
    passes.pair(truck,.0,.339)
    rear=group('隔离带   /   Low divider',p=street)
    box('Dark low wall',(.0,2.932,.149),(14.145,.304,.391),MATTE,.012,rear)
    box('Stone strip',(-3.148,2.743,.214),(3.821,.26,.274),MATTE,.008,rear)
    box('Gutter',(-1.269,2.771,.376),(1.862,.231,.312),GUM,.012,rear)
    for i in range(89):
        box('Fins',(-2.193+i*.021,2.651,.383),(.007,.021,.227),EDGE,.004,rear)
    for z in [.271,.526]:
        rod('Cap',(-2.194,2.646,z),(-.348,2.646,z),.0083,DULL,11,rear)
    for u in [1.972,2.764,3.329]:
        rod('Stop',(u,2.091,-.066),(u,2.091,.271),.0112,TUBE,14,rear)
        cyl('Post cap',(u,2.091,.266),.014,.019,STEEL0,12,rear)
    box('Entrance apron',(-.121,2.036,-.016),(11.8,.854,.028),GRIT,.008,rear)
    grit('Spill',rear,871,(-3.613,1.768,1.425,2.46),.003,STEEL0,761,.018,.26)
    grit('Shingle',rear,1368,(-3.69,1.703,2.81,2.49),.002,SLATE,4766,.032,.288)
    grit('Water glints',rear,219,(-3.04,1.742,-.211,2.434),.003,GLINT,388,.0141)
    grate=group('积水斜坡  /  Runoff',(-.511,1.816,.096),(8.9,-1.4,1.3),rear)
    box('Runoff',(.0,.716,.0),(4.517,1.458,.042),MATTE,.011,grate)
    grit('Road gravel',grate,549,(-2.23,.011,2.202,1.463),.022,EDGE,733,.0264)
    grit('Mica',grate,143,(-2.148,.081,.008,1.42),.021,GLINT,768,.0177)
    passes.pair(rear,.0,.593)
    z=group('挡墙    /   Dashes',p=street)
    for j in range(4):
        x=1.063+j*1.728
        box('Distant stone',(x,6.949,.506),(1.761,.331,1.069+sin(j*2.13)*.17),MATTE,.157,z)
        for i in range(3):
            box('Dark masonry',(x,6.831,.174+i*.269),(1.723,.197,.267),SLATE,.008,z)
    rod('High mast',(5.885,7.862,-1.),(5.885,7.862,5.107),.029,SLATE,18,z)
    for j in range(4):
        rod('High mast catch',(5.848,7.842,.384+j*1.031),(5.848,7.842,1.413+j*1.031),.00367,GLINT,8,z)
    for j,u in enumerate((3.013,3.647,4.125,4.746)):
        ball('Coping',(u,6.971,.847),(.821,.297,.328+sin(j*.79)*.139),MATTE,21,z)
    passes.pair(z,.0,.214)
    return truck
