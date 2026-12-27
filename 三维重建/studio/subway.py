"""THE NEXT STOP • 29–32.
Compact elevated cars in a maintenance yard. Local X follows the rails,
Y is cross-track and Z=0 marks the threshold. The complete carriage incl.
the antennas, moving CCTV and plenum tilts as a unit. Units are metres.
"""
from rig import *
from actuators import alloys,axis,span,control,hub
from street import pavement,asphalt,barrier,cone,roadblock,wallgraph
from city import fireplug,poster,pole,grate,garbage,bin_
from pedal import catchlight,wires
from signals import leds
import numpy as np
import math
SHELL='车厢 · 烤漆';FRAME='钢窗框';TIN='纵肋压花板';RUB='密封条'
FOG='雾面乳玻璃';VFD='荧光面板';VINT='暗条';NIGHT='车厢灯';STAIN='氧化水印'
def metalwork():
    alloys()
    mat(SHELL,.107,.755,.329,.052,8.,grain=.401)
    mat(TIN,.384,.93,.238,.127,51.,grain=.29)
    mat(FRAME,.146,.774,.321,.093,35.,grain=.213)
    mat(RUB,.016,.094,.433,.019,94.)
    mat('Base silver',.311,.861,.231,.106,63.,grain=.317)
    mat('Anodised',.102,.897,.228,.071,26.,grain=.694)
    mat('Moulding',.122,.961,.184,.036,72.,grain=.361)
    mat('Tar',.018,.331,.473,.056,69.,grain=.411)
    mat('Stencil paint',.34,.419,.537,.082,14.,grain=.841)
    mat('Varnish',.017,.27,.446,.038,37.,grain=.393)
    mat('Lens elec',.043,.766,.197,.011,128.)
    mat('Optical coating',.029,.844,.071,.019,102.)
    mat('Tube socket',.309,.801,.294,.057,29.)
    mat(STAIN,.026,.411,.393,.213,17.,grain=.917)
    emit(VFD,1.377,.177);emit(VINT,.038,.218)
    emit('Tube white',8.784,.281)
    emit('Running plate',2.381,.616)
    emit('Train indicators',1.384,.477)
    emit('Star',6.142,.439)
    for n in [VFD,VINT,'Tube white','Running plate','Train indicators','Star']:
        skip_sampling(n)
    window_material(NIGHT,1.819)
    window_material(FOG,.821)
    mat('Roof wire',.146,.872,.237,.074,42.)
def skip_sampling(m):
    mat0=material(m)
    if hasattr(mat0.cycles,'emission_sampling'):mat0.cycles.emission_sampling='NONE'
def window_material(n,val):
    m=emit(n,val,.306,.326,.241);skip_sampling(n)
    tree=m.node_tree;N=tree.nodes.new;L=tree.links.new
    g=N('ShaderNodeTexCoord');g.location=(-1210,181)
    noise=N('ShaderNodeTexNoise');noise.location=(-921,234)
    L(g.outputs['Object'],noise.inputs['Vector'])
    noise.inputs['Scale'].default_value=1.371;noise.inputs['Detail'].default_value=2.591
    greys=N('ShaderNodeValToRGB');greys.location=(-687,391);r=greys.color_ramp
    r.elements[0].position=.23;r.elements[0].color=rgb(.019)
    r.elements[1].position=.73;r.elements[1].color=rgb(1.)
    r.elements.new(.391).color=rgb(.113);r.elements.new(.473).color=rgb(.76)
    L(noise.outputs['Fac'],greys.inputs['Fac'])
    board0=N('ShaderNodeTexChecker');board0.location=(-785,-167)
    L(g.outputs['Object'],board0.inputs['Vector'])
    board0.inputs['Scale'].default_value=27.333
    board0.inputs[1].default_value=rgb(.274);board0.inputs[2].default_value=rgb(1.)
    swap=N('ShaderNodeMixRGB');swap.label='失去信号  /  signal loss';swap.location=(-361,183)
    L(greys.outputs[0],swap.inputs[1]);L(board0.outputs[0],swap.inputs[2])
    L(swap.outputs[0],bsdf(m).inputs['Emission Color'])
    swap.inputs[0].default_value=0.
    if n==NIGHT:
        key(swap.inputs[0],'default_value',[(993,0.),(994,.63),(995,1.),(996,.812),(998,.928),(999,1.),(1005,1.),(1006,.0)])
        power(m,(987,2.311),(992,2.717),(994,3.116),(995,8.94),(996,3.271),(997,9.517),(1001,4.412),(1005,5.131),(1006,1.86))
    return m
def rounded_plate(n,pos,w,h,d,r,m,p,rot=(0,0,0)):
    return plate(n,rounded(w,h,r,7),d,m,p,pos,rot,b=.0015)
def port(n,p,x,z,w,h,oval=False,split=False,m=NIGHT,sill=.031,src=0):
    q=group(n,(x,0,z),p=p,sz=.091)
    r=w*.486 if oval else min(.047,w*.117)
    # A nested gasket follows the window. The surround extends outside the light.
    rounded_plate('Window plate',(0,-.018,0),w+.084,h+.084,.036,r+.042,FRAME,q)
    rim('Outer seal',(0,-.038,0),w+.037,h+.039,r+.019,.0162,RUB,q,N=8)
    rounded_plate('Diffuser',(0,-.039,0),w,h,.009,r,m,q)
    rim('Inner rim',(0,-.051,.0),w+.004,h+.004,r,.0078,'Moulding',q,N=8)
    if split:
        zz=.033*h
        box('Drop sash',(0,-.059,zz),(w+.069,.031,sill),BLACK,.006,q)
        box('Lip',(0,-.075,zz+.012),(w+.066,.007,.013),STEEL,.002,q)
        box('Safety strip',(0,-.069,-h*.49),(w+.057,.022,.027),SHELL,.003,q)
        if src:
            prism=group('Handrail reflection',(0,-.05,.282*h),p=q)
            rod('Edge',(-w*.5,0,-.113),(w*.5,0,.113),.00814,IRON,10,prism)
            scale(prism,(991,1.),(994,1.),(995,.0001),(1005,.0001),(1006,1.))
    return q
def handrail(n,pos,p,h=.613,d=.119,r=.019,turn=0,mat0=ALLOY):
    root=group(n,pos,(0,0,turn),p,sz=.068)
    points=[(0,.011,h*.5),(0,-d*.72,h*.5),(0,-d*.941,h*.482),(0,-d,h*.437),(0,-d,-h*.437),(0,-d*.941,-h*.482),(0,-d*.72,-h*.5),(0,.011,-h*.5)]
    curve('Grip',points,r,mat0,root,soft=True,res=3)
    for s in [-1,1]:
        cyl('Wall seat',(0,-.009,h*.5*s),r*1.917,.023,IRON,22,root,(90,0,0),b=.002)
    return root
def double(p,x):
    t=group('Sliding double doors   /   对开门',(x,0,0),p=p)
    box('Recess',(0,-.011,1.211),(1.343,.052,2.416),RUB,.014,t)
    rim('Threshold',(0,-.042,1.217),1.328,2.391,.042,.016,FRAME,t)
    for sign in [-1,1]:
        k=group('Door  '+str(sign),(.317*sign,-.033,0),p=t)
        box('Panel',(0,0,1.19),(.616,.043,2.331),SHELL,.014,k)
        box('Touch rail',(-sign*.311,-.024,1.214),(.019,.019,2.313),FRAME,.003,k)
        box('Kick strip',(0,-.024,.192),(.611,.007,.224),FRAME,.003,k)
        port('Door light',k,-sign*.028,1.692,.23,.519,True)
        cyl('Sensor',(.197*sign,-.026,1.081),.014,.008,IRON,16,k,(90,0,0))
        for j in range(2):
            cyl('Countersink',(.23*sign,-.026,.087+2.2*j),.0061,.008,STEEL,12,k,(90,0,0))
    return t
def brushmark(p,x,z,k=1.,rot=0,mode=0):
    # Hand-shaped paint, each stroke a Bezier spline with an individual editable width.
    layer=group('Trackside tag',(x,-.016,z),(0,rot,0),p)
    layer.scale=(k,1.,k)
    paths=[
        [(-.805,-.402),(-.566,.274),(-.413,.386),(-.366,.026),(-.534,-.142),(-.696,-.033),(-.529,.162),(-.429,.059),(-.42,-.392)],
        [(-.349,-.275),(-.15,.363),(-.234,.441),(-.338,.102),(-.015,-.32),(.066,.167),(.154,.337)],
        [(.064,-.313),(.38,.306),(.387,.113),(.262,-.091),(.211,.113),(.326,.338),(.489,.481)],
        [(.311,-.227),(.664,.303),(.564,.387),(.436,.051),(.677,-.234),(.539,-.282),(.384,-.132)],
        [(-.913,.013),(-.413,.149),(.022,.117),(.637,.018),(.842,.036)],
        [(-.52,-.476),(-.424,-.381),(-.015,-.372),(.648,-.396),(.731,-.322),(.511,-.247)]
    ]
    for i,pts in enumerate(paths):
        v=[(u+.093*h,0,h) for u,h in pts]
        if not mode:curve('Dry brush outline',v,.067 if i<4 else .023,'Stencil paint',layer,soft=True)
        curve('Tag',[(u,-.027,h) for u,_,h in v],.047 if i<4 else .013,'Varnish',layer,soft=True)
    for i in [0,2,3]:
        x,z=paths[i][0]
        rod('Paint drip',(x,-.014,z),(x,-.014,z-.036-i*.021),.004,'Stencil paint',6,layer)
    return layer
def neon404(p):
    n=group('404   /   拆分霓虹字',(3.812,-.046,.547),p=p)
    box('Transformer',(0,0,0),(1.173,.083,.815),RUB,.019,n)
    back=type3('Tube holder','ERROR',(0,-.061,.217),.331,'Moulding','FiraSans-Heavy',n,stretch=1.091,depth=.009,tracking=.956)
    type3('ERROR','ERROR',(0,-.073,.221),.321,'Tube white','FiraSans-Heavy',n,stretch=1.111,depth=.004,tracking=.956)
    for i in (-1,1):
        a=group('4',(.368*i,-.089,-.149),p=n)
        for k,points in enumerate([[(.031,.24),(-.13,-.063),(-.13,-.087),(.144,-.087)],[(.073,.04),(.073,-.213)]]):
            curve('Luminous tube',[(x,0,z) for x,z in points],.023,'Tube white',a,soft=False)
    rim('0',(0,-.089,-.149),.252,.421,.116,.023,'Tube white',n,N=9)
    for z in [-.348,.031,.346]:
        box('Mount',(0,-.051,z),(1.181,.027,.023),IRON,.003,n)
    for x in [-.492,.096,.469]:
        cord('Feed',(x,-.063,.31),(x+.072,.061,-.561),.117,.005,CABLE,n)
    return n
def side_wall(root,side=-1,hero=True):
    o=group('Platform side   /   车侧' if side<0 else 'Other side',(0,side*1.436,0),(0,0,0 if side<0 else 180),root)
    box('Jacket',(0,.058,1.257),(9.306,.114,2.547),SHELL,.023,o)
    box('Sill',(0,-.016,.018),(9.278,.057,.046),'Moulding',.008,o)
    box('Eave',(0,-.016,2.501),(9.374,.093,.091),'Moulding',.013,o)
    box('Lower moulding',(0,-.018,.208),(9.281,.019,.081),FRAME,.007,o)
    for x in [-2.032,1.877]:
        double(o,x)
    door=group('Cab door',(-3.857,-.013,0),p=o)
    box('Sliding leaf',(0,-.002,1.197),(1.398,.023,2.341),SHELL,.018,door)
    rim('Door rebate',(0,-.021,1.193),1.404,2.365,.025,.01,IRON,door)
    win=port('Lost signal  /  信号失效',door,-.049,1.719,.499,.811,False,True,NIGHT,.039,src=1)
    for x,z,h in [(-3.473,.99,.635),(-3.482,1.912,1.143),(-3.268,.877,.841)]:
        handrail('Upright',(x,-.016,z),o,h,d=.129,r=.037)
    curve('Valve pipe',[(-3.472,-.141,1.738),(-3.47,-.139,1.363),(-3.421,-.137,1.322),(-3.298,-.137,1.322),(-3.265,-.134,1.289),(-3.265,-.134,.827)],.036,'Base silver',o,soft=True)
    cyl('Pipe stub',(-2.969,-.077,.611),.074,.983,FRAME,18,o,b=.007)
    for z in [.297,.631,.887,1.097]:torus('Ring',(-2.969,-.077,z),.078,.013,IRON,18,o)
    # Air grilles and fixed windows.
    for x in [.242]:
        port('Middle window',o,x,1.661,.502,.974,False,False,NIGHT)
    for z in [1.434,1.97]:
        port('End window',o,4.158,z,.447,.452,False,False,FOG)
    for i in range(3):
        z=1.316+i*.372
        box('Louvre',(-.477,-.023,z),(.514,.041,.281),IRON,.012,o)
        rim('Vent bead',(-.477,-.044,z),.497,.263,.031,.009,FRAME,o)
        for j in range(7):
            box('Shed',(-.477,-.048,z-.094+j*.0313),(.458,.027,.018),TIN,.003,o,rot=(-28,0,0))
    for x in [-4.609,-3.137,-1.053,.969,2.714,4.57]:
        box('Tack seam',(x,-.006,1.265),(.012,.009,2.301),FRAME,.002,o)
        for j in range(10 if hero else 2):
            cyl('Rivet',(x,-.011,.211+j*.231),.008,.007,STEEL,10,o,(90,0,0))
    if hero:
        brushmark(o,-.21,.571,1.121,-13)
        brushmark(door,.281,.773,.621,1)
        brushmark(o,2.971,2.069,.332,7,1)
        type3('Scratched digits','0427',(-3.741,-.035,.676),.316,'Stencil paint','FiraSans-Heavy',o,rot=(90,8,0),stretch=1.37)
        for k in range(7):
            box('Scrape',(-3.581-k*.095,-.043,.731+k*.017),(.028,.004,.126),FRAME,.001,o,(0,28,0))
    return o,win

def endcap(root,sign=-1,hero=True):
    end=group('Cab end  '+str(sign),(sign*4.674,0,0),(0,0,sign*90),root)
    box('End bulkhead',(0,.077,1.263),(2.871,.151,2.514),SHELL,.047,end)
    box('Inter-car hatch',(0,-.063,1.171),(.993,.118,2.344),FRAME,.027,end)
    rim('Rubber seals',(0,-.129,1.173),.949,2.291,.073,.023,RUB,end)
    for i in (-1,1):
        port('End cab light',end,i*.933,1.639,.643,1.016,False,False,FOG)
        box('Jamb',(i*1.377,-.016,1.201),(.057,.061,2.377),FRAME,.009,end)
        handrail('Cab grip',(i*.443,-.121,2.033),end,h=.549,d=.071,r=.0131)
        handrail('Cab grip',(i*.371,-.117,.731),end,h=.367,d=.082,r=.0164)
        rounded_plate('Reflector case',(i*.759,-.037,.341),.391,.58,.117,.11,BLACK,end)
        for z in [.214,.471]:
            cyl('End light',(i*.759,-.118,z),.102,.077,GLASS,22,end,(90,0,0),.006)
            torus('Lamp surround',(i*.759,-.154,z),.089,.007,STEEL,22,end,(90,0,0))
        # Coupler barrier
        post=group('Safety gate',(i*1.196,-.123,.081),p=end)
        rod('Pin',(0,0,0),(0,0,1.234),.036,FRAME,18,post)
        for h in [.062,.849]:
            box('Grip channel',(-i*.164,0,h),(.337,.073,.083),IRON,.008,post)
        curve('Gate',[(-i*.042,0,.921),(-i*.267,0,.921),(-i*.291,0,.878),(-i*.291,0,.034),(-i*.177,0,.034)],.023,FRAME,post)
        rod('Gate rail',(-i*.217,0,.073),(-i*.217,0,.847),.012,STEEL,12,post)
        handrail('Grab',(-i*.177,0,.823),post,h=.196,d=.082,r=.008,mat0=STEEL)
        if hero:
            for j in range(3):
                z=.149+j*.318
                rod('Cross bars',(-.28,0,z),(.157,.069,z+.322),.023,FRAME,12,post)
                rod('Cross bars',(.157,.069,z),(-.28,0,z+.322),.023,FRAME,12,post)
    p=group('Door mount',(0,-.123,0),p=end)
    port('Gangway',p,0,1.692,.667,1.044,False,False,NIGHT)
    for j in range(3):
        z=.718+j*.421
        for i in [-1,1]:torus('Eye',(i*.351,-.081,z),.022,.006,STEEL,18,p,(90,0,0))
        cord('Safety chain',(-.352,-.091,z),(.352,-.091,z+.137),.138,.009,IRON,p,off=-.072)
    cyl('Port coupler',(0,-.193,.161),.211,.174,FRAME,27,end,(90,0,0),.015)
    torus('Bumper',(0,-.287,.161),.18,.033,RUB,32,end,(90,0,0))
    box('Top plate',(0,-.043,2.692),(.907,.078,.257),BLACK,.052,end)
    for i in [-1,1]:
        cyl('Indicator',(i*.591,-.033,2.683),.126,.113,IRON,22,end,(90,0,0),.0071)
        torus('Indicator rim',(i*.591,-.094,2.683),.109,.012,ALLOY,23,end,(90,0,0))
    type3('Line','A',(0,-.081,2.69),.273,'Dull','FiraSans-Bold',end)
    if hero:
        brushmark(end,.93,2.154,.441,-16,1)
        type3('Fleet','NYCT   8634',(.922,-.009,1.106),.039,ALLOY,'FiraMono-Bold',end)
    return end
def roof(root,hero=True):
    p=group('Barrel vault · 拱顶',(0,0,2.48),p=root)
    arch=[(-1.469,0),(-1.46,.051),(-1.441,.109),(-1.377,.177),(-1.198,.262),(-.948,.335),(-.773,.363),(-.437,.389),(0,.404)]
    arch=arch+[(-x,z) for x,z in arch[-2::-1]]
    vs=[(x,y,z) for x in (-4.722,4.722) for y,z in arch]
    k=len(arch)
    fs=[(j,j+1,j+1+k,j+k) for j in range(k-1)]
    q=mesh('Rolled roof',vs,fs,TIN,p,smooth=True)
    for side in [-1,1]:
        plate('Brow',arch,.048,FRAME,p,(4.704*side,0,0),(0,0,90))
        curve('Eave',[(4.731*side,y,z+.002) for y,z in arch],.016,ALLOY,p,res=2)
        for i in [0,1,2,3,4,5]:
            y=(.514+i*.049)*side
            z=.389-abs(y-.437*side)*.084
            rod('Longitudinal rib',(-3.627,y,z),(3.711,y,z),.0152,FRAME,14,p)
        for j in [-1,1]:
            for k in [0,1]:
                y=side*(.651+k*.42)
                box('Hatch catch',(j*3.171,y,.321),(.071,.039,.071),STEEL,.008,p)
        if hero:
            for j in range(23):
                cyl('Rivet',(4.717*side,-1.37+.1246*j,.045),.0093,.038,STEEL,12,p,(0,90,0))
    for x in [-3.771,-1.326,.963,3.653]:
        curve('Fold',[(x,y,z+.002) for y,z in arch],.0084,FRAME,p,res=2)
    if hero:
        for y in [-1.431]:
            grip=group('Ladder rail',(-3.624,y,-.283),p=p)
            curve('L-shaped rail',[(0,0,0),(0,-.1,.031),(.0,-.119,.071),(0,-.119,.767),(.0,-.09,.847),(.0,-.016,.88),(0,.391,.88),(0,.447,.821)],.033,'Base silver',grip,soft=True)
            ball('Knuckle',(0,-.119,.784),.0397,'Base silver',20,grip)
            cyl('Seat',(0,-.119,.732),.044,.026,FRAME,20,grip)
    return p
def camera_head(p,pos,yaw=0,hero=True):
    mount=group('CCTV  /  云台',pos,p=p)
    cyl('Turret',(0,0,.103),.099,.206,BLACK,28,mount,b=.003)
    cyl('Pivot',(0,0,.242),.113,.059,FRAME,24,mount,b=.007)
    bar=group('Pan axis',(0,0,.23),(0,0,yaw),mount)
    box('Cantilever',(0,-.144,0),(.081,.416,.062),'Moulding',.009,bar)
    for i in [-1,1]:
        box('Cheek',(.108*i,-.337,.044),(.023,.067,.183),ALLOY,.009,bar)
        cyl('Fastener',(i*.126,-.336,.097),.024,.017,IRON,8,bar,(0,90,0),.003)
    head=group('Tilt axis',(0,-.334,.137),p=bar)
    box('Housing',(0,.037,0),(.193,.437,.181),FRAME,.031,head)
    box('Glass bezel',(0,-.181,-.016),(.174,.036,.149),IRON,.024,head)
    cyl('Focus barrel',(0,-.207,-.011),.076,.054,'Lens elec',36,head,(90,0,0),.008)
    cyl('Glass',(0,-.233,-.011),.068,.008,'Optical coating',39,head,(90,0,0))
    ball('Convex element',(0,-.228,-.011),(.054,.027,.054),GLASS,29,head)
    torus('Iris',(0,-.253,-.011),.021,.002,'Lens elec',27,head,(90,0,0))
    ball('Glass glint',(-.021,-.254,.006),(.011,.003,.006),VINT,15,head,rot=(0,-36,0))
    torus('Light ring',(0,-.238,-.011),.0739,.0037,'Train indicators',41,head,(90,0,0))
    # Smooth, folded rain hood
    path=[(-.124,-.017),(-.121,.076),(-.118,.098),(-.106,.108),(-.091,.113),(0,.117),(.091,.113),(.106,.108),(.118,.098),(.121,.076),(.124,-.017)]
    pts=[(x,y+abs(x)*.107,z) for y in [-.281,.278] for x,z in path];k=len(path)
    o=mesh('Rainshield',pts,[(j,j+k,j+k+1,j+1) for j in range(k-1)],'Base silver',head,smooth=True)
    mod=o.modifiers.new('Folded edge','SOLIDIFY');mod.thickness=.0048
    mod=o.modifiers.new('Deburr','BEVEL');mod.width=.002;mod.segments=3
    for x in [-.041,-.021,0,.021,.041]:
        for y in [-.233,-.216,-.199]:
            cyl('Vent',(x,y,.1163-.041*abs(x)),.004,.004,BLACK,10,head)
    for j in range(5):
        box('Heat sink',(0,.17+j*.016,-.086),(.128,.009,.032),IRON,.002,head)
    cord('Coiled cable',(0,.229,-.024),(.021,.364,-.316),.14,.012,RUB,head)
    return mount,bar,head
def bulbs(n,pts,r,m,p,pos=(0,0,0),count=9):
    vs=[];fs=[]
    for x,z in pts:
        i=len(vs)
        vs.extend((x+r*cos(k*TAU/count),0,z+r*sin(k*TAU/count)) for k in range(count))
        fs.append(tuple(range(i,i+count)))
    return mesh(n,vs,fs,m,p,pos)
def roundel(root,hero=True):
    p=group('Station roundel   /   点阵牌',(-4.879,-1.367,1.677),p=root)
    p.scale=(.887,1.,.924)
    box('Square bracket',(0,.044,0),(.781,.148,.819),BLACK,.039,p)
    box('Fascia',(0,-.042,0),(.743,.039,.784),IRON,.026,p)
    box('Dot bed',(0,-.069,0),(.658,.028,.711),DARK,.014,p)
    rim('Rubber bead',(0,-.081,0),.691,.735,.037,.017,FRAME,p)
    off=[];on=[];mid=[]
    for j in range(-18,19):
        for i in range(-16,17):
            x=i*.0183;z=j*.0183
            rad0=math.hypot(i,j)
            lamp=7.431<rad0<11.371
            if abs(i)>=11 and abs(j)>=12:
                dx=abs(i)-13;dz=abs(j)-14
                lamp=1.461<=math.hypot(dx,dz)<=2.39 if i*j>0 else (abs(dx)==abs(dz) and abs(dx)<=2)
            if abs(z)<.041 and abs(x)<.269:lamp=False
            (on if lamp else (mid if rad0<7.6 else off)).append((x,z))
    bulbs('Dark lenses',off,.0083,'Lens elec',p,(0,-.084,0))
    bulbs('Unlit center',mid,.008,'Dim dot',p,(0,-.084,0))
    bulbs('Route LEDs',on,.0091,VFD,p,(0,-.084,0))
    box('Station stripe',(0,-.086,0),(.529,.008,.076),'Warm white',.002,p)
    type3('Destination','NOT FOUND',(0,-.092,0),.078,'Running plate','FiraMono-Bold',p,stretch=1.248,tracking=1.011)
    if hero:
        for j in range(3):
            x=-.163+j*.138
            z=.013*(1-j)
            glitch=box('Offset rows',(x,-.098,z),(.181,.006,.009),VFD,.002,p)
            loc(glitch,(989,(x,-.098,z)),(996,(x+.041,-.098,z-.013)),(1002,(x-.042,-.098,z+.011)),(1007,(x,-.098,z)))
    for z in [-.29,.291]:
        rod('Rail',(.314,.001,z),(.526,.001,z),.022,STEEL,17,p)
    return p
def rooftop(root,hero):
    # Cable anchors are editable under the same local axis as the moving car.
    p=group('Roof equipment',(0,0,2.884),p=root)
    mat('Dim dot',.274,.714,.411);emit('Warm white',.373,.341);skip_sampling('Warm white')
    antenna=group('Whip mast',(.407,.011,0),p=p)
    for z,h,r,m in [(.043,.086,.169,IRON),(.146,.149,.093,ALLOY),(.792,1.336,.052,BLACK),(1.674,.664,.033,FRAME),(2.081,.181,.018,STEEL)]:
        cyl('Whip socket',(0,0,z),r,h,m,18,antenna,b=.0061)
    for z in [.161,.21,.744,.986,1.349]:torus('Collar',(0,0,z),.064,.009,ALLOY,24,antenna)
    for i in [-1,1]:
        rod('Aerial',(i*.051,.063,.961),(i*.051,.063,2.271),.012,STEEL,11,antenna)
        for w in [.97,1.491]:
            rod('Spread',(-.137,0,w),(.137,0,w),.008,IRON,10,antenna)
        for j in [-1,1]:
            x=i*4.477;y=j*1.164
            box('Clevis',(x,y,-.137),(.164,.081,.086),FRAME,.013,p,rot=(0,0,i*12))
            cord('Guy wire',(x,y,-.121),(.407,.021,1.527),.083,.0071,'Roof wire',p)
            cord('Guy wire',(i*4.691,y*.41,-.024),(.407,-.012,1.491),.131,.0043,'Roof wire',p)
    rod('Wand',(.431,.014,1.417),(3.621,.941,2.594),.008,STEEL,10,p)
    cyl('Dish stand',(-.741,-.191,.244),.036,.518,FRAME,18,p)
    dish=group('Antenna reflector',(-.741,-.191,.558),(0,-49,31),p)
    lathe('Dish bowl',(0,0,0),[(0,0),(.044,0),(.127,.009),(.211,.043),(.271,.086),(.291,.106),(.291,.12),(.281,.117),(.211,.061),(.127,.026),(0,.011)],TIN,42,dish)
    torus('Turned lip',(0,0,.111),.29,.008,STEEL,32,dish)
    rod('Feed horn',(0,0,.021),(0,0,.298),.019,STEEL,12,dish)
    cyl('LNB',(0,0,.31),.053,.119,FRAME,16,dish)
    m,pan,tilt=camera_head(p,(-5.036,-1.112,-.116),-51,hero)
    m.scale=(1.16,1.16,1.16)
    beam('Anchor bracket',(-4.684,-1.14,-.198),(-5.036,-1.112,-.075),.106,.053,IRON,.007,p)
    rotate(pan,(975,(0,0,1)),(981,(0,0,8)),(987,(0,0,17)),(992,(0,0,21)),(1002,(0,0,31)),(1031,(0,0,-81)),(1059,(0,0,-68)),(1081,(0,0,-52)),(1109,(0,0,-74)))
    rotate(tilt,(975,(24,0,0)),(981,(27,0,0)),(988,(26,0,0)),(991,(21,0,0)),(1011,(-11,0,0)),(1062,(-17,0,0)),(1096,(-11,0,0)),(1109,(-21,0,0)))
    k,h,t=camera_head(p,(3.207,-1.174,-.114),57,hero)
    k.scale=(1.28,1.28,1.28)
    rotate(h,(975,(0,0,46)),(1027,(0,0,34)),(1046,(0,0,-12)),(1057,(0,0,23)),(1093,(0,0,43)))
    rotate(t,(1017,(18,0,0)),(1048,(17,0,0)),(1091,(24,0,0)))
    return tilt,antenna,t

def carriage(p=None,name='MTA 0427   /   升降车厢',hero=True,plenum=True):
    shell=group(name,p=p,c=G.ctrl,sz=.447)
    section('11    ·    车身与滑动门   '+name)
    o,win=side_wall(shell,-1,hero)
    if hero:
        far,other=side_wall(shell,1,False)
    else:
        box('Far side',(0,1.397,1.267),(9.25,.073,2.489),FRAME,.021,shell)
    a=endcap(shell,-1,hero)
    b=endcap(shell,1,False)
    box('Threshold plate',(0,0,-.011),(9.418,2.891,.143),FRAME,.033,shell)
    if hero:err=neon404(o)
    else:err=None
    section('12    ·    顶棚与天线   '+name)
    arch=roof(shell,hero)
    if hero:
        cctv,mast,other=rooftop(shell,hero)
        rd=roundel(shell,hero)
    else:
        cctv=mast=rd=other=None
    if plenum:
        section('13    ·    承重梁与管线   '+name)
        underframe(shell,hero)
    return SimpleNamespace(body=shell,door=o,glass=win,front=a,back=b,arch=arch,antenna=mast,head=cctv,head2=other,roundel=rd,err=err)
def windows():
    s=rig('29  •  屋顶探头与车窗',975,1005,52,.0021)
    s['glare']=1.113;s['grain']=.873;s['vignette']=.217;s['contrast']=1.327;s['exposure']=-1.024
    s.render.motion_blur_shutter=.039;s.cycles.blur_glossy=.096;s.cycles.adaptive_threshold=.036
    metalwork()
    tr=carriage(plenum=False)
    from transit import reframe
    reframe(tr)
    for f,u,v,w,e,rz in [(975,.323,.856,3.227,3.66,.2),(981,.321,.846,3.192,3.577,.04),(984,.324,.785,3.191,3.17,.04),(987,.337,.658,3.218,2.746,-.7),(989,.344,.441,3.266,2.251,-1.269),(991,.349,.226,3.32,1.511,-2.34),(993,.346,-.049,3.437,1.183,-3.36),(995,.356,-.318,3.451,.81,-3.77),(997,.342,-.386,3.448,.46,-2.611),(1001,.312,-.364,3.427,.273,-.892),(1005,.292,-.385,3.431,.117,.06)]:
        camera(6.14-3.994*smooth(979,996,f),e,w,u+.011*(1-smooth(988,991,f)),v+.023-.081*smooth(990,995,f),(-4.661,-1.011,2.833),roll=-rz,dist=7.917,frame=f,aperture=12.72)
        G.cam.data.dof.focus_distance=7.391;G.cam.data.dof.keyframe_insert(data_path='focus_distance',frame=local(f))
    custom(s,'exposure',(975,-1.391),(984,-1.337),(989,-1.017),(993,-.961),(1001,-1.026),(1005,-1.137))
    # The roof is polished, with the main strip reflected in the curved portion.
    area('Barrel key',(-4.441,2.614,5.243),(-4.041,-.873,2.811),309,3.912,1.417)
    area('Upper softbox',(-3.751,-.91,4.664),(-3.724,-1.101,2.417),75,2.871,.479)
    area('Handrail',( -3.458,-1.755,2.633),(-3.411,-1.565,1.281),12,.053,.029)
    area('Iris reflection',(-4.942,-2.831,2.846),(-4.793,-1.842,2.887),.739,.111,.067)
    area('Porcelain',(-3.561,-4.469,4.216),(-4.846,-1.445,2.952),33,.337,.47)
    area('End light',(-6.497,-1.96,3.916),(-4.698,-1.01,1.514),26,.114,1.818)
    area('Face',(-2.864,-3.263,2.11),(-4.157,-1.353,1.279),11,.496,.39)
    spot('Knuckles',(-3.26,-2.317,3.131),(-3.53,-1.58,1.31),13,27,.136,.91)
    catchlight('Cloud strip',(-4.336,3.664,4.722),(-4.114,-.611,2.791),5.516,1.111,5.4)
    catchlight('Along the roof',(-4.074,1.33,6.639),(-4.161,-.911,2.921),5.916,1.447,5.371)
    catchlight('Roof bevel',(-4.673,-2.613,4.938),(-4.47,-1.451,2.857),.706,.398,1.543)
    board('Cinders','sky',.277,.603,w=.486,h=1.211,near=9.818,fall=11.14,cold=.014,hot=.168,height=.157,spread=.271,amount=.972,speed=.39,bokeh=.0056)
    fx('Cut feed','shred',(0,0,.031),tr.head,w=.317,h=.61,amount=[(975,.196),(978,.144),(982,.124),(985,.067),(987,.0)],seed=719)
    fx('Check','shred',(0,0,.01),tr.glass,w=.676,h=1.081,amount=[(995,.0),(996,.114),(997,.098),(998,.047),(999,.0),(1003,.0)],seed=61)
    fx('Signal loss','shred',(0,0,.0),tr.roundel,w=.568,h=.124,amount=[(992,.07),(996,.1),(1001,.087),(1005,.061)],seed=322)
    toggle=[(975,.041),(979,.333),(983,.881),(992,.9),(994,.061)]
    aim0=fx('Camera housing','micro',(-.029,.241,.119),tr.head,ink=0,amount=.859)
    fx('Luma','monitor',(-.029,.241,.119),tr.head,ink=0,width=.014,seed=71,alert=0,amount=.991,fill_state=.518)
    wire0=fx('Scan diagonal','route',(-.029,.241,.119),tr.head,amount=.947,gain=1.393,arrow=0,b_x=-6.731,b_y=-1.716,b_z=4.713)
    fx('Fox','monitor',(.128,-.243,-.021),tr.head,ink=2,width=.039,seed=61,amount=toggle,alert=0,fill_state=[(976,.012),(981,.311),(983,.611),(994,.713)])
    fx('Device code','readout',(.132,-.243,-.095),tr.head,ink=0,label='INSTANCE.02',size=9.541,amount=toggle)
    fx('Square','monitor',(-.347,-.1,.419),tr.roundel,width=.053,seed=316,ink=0,amount=.827,alert=0,fill_state=.997)
    fx('TRFC','readout',(-.347,-.1,.317),tr.roundel,ink=0,label='TRFC_LIGHTS.02',size=11.937,amount=.967)
    mark(975,'探头');mark(986,'下摇');mark(995,'信号丢失');finish(frame=987)

def underframe(root,hero=True):
    p=group('Plenum   /   底架',(0,0,-.082),p=root)
    box('Apron',(0,0,-.146),(9.568,2.993,.299),BLACK,.085,p,seg=5)
    for i,(w,h,z,t,m) in enumerate([(9.623,3.038,-.071,.041,'Moulding'),(9.591,3.019,-.134,.011,ALLOY),(9.437,2.979,-.292,.061,FRAME),(9.311,2.791,-.417,.033,'Moulding'),(9.316,2.563,-.527,.03,STEEL)]):
        rim('Crash ring '+str(i),(0,0,z),w,h,.221,t,m,p,rot=(90,0,0),N=9)
    box('Bearer',(0,0,-.367),(9.224,2.724,.143),FRAME,.038,p)
    box('Slip plate',(0,0,-.494),(9.122,2.44,.119),IRON,.022,p)
    box('Return chamber',(0,0,-.591),(7.797,1.721,.208),BLACK,.044,p)
    for sy in [-1,1]:
        g=group('Long beam',(0,sy*.754,-.667),p=p)
        for z in [-.09,.084]:
            box('Lip',(0,0,z),(7.257,.191,.039),STEEL,.009,g)
            if hero:
                rod('Trim',(-3.474,-.097,z-.017),(3.474,-.097,z-.017),.009,ALLOY,10,g)
        box('Web',(0,.033,0),(7.169,.059,.174),'Anodised',.008,g)
        for x in [-2.93,2.93]:
            box('Load saddle',(x,.036,-.102),(.868,.38,.166),FRAME,.029,g)
            if hero:
                for j in range(4):cyl('Load bolt',(x-.284+.176*j,-.16,-.139),.025,.021,ALLOY,6,g,(90,0,0),b=.003)
        for x in [-1.431,1.431]:
            box('Service light',(x,-.123,.081),(.407,.291,.118),IRON,.024,g)
            box('Strip',(x,-.123,.014),(.341,.211,.016),'Running plate',.002,g)
    for sign in [-1,1]:
        box('Load block',(3.989*sign,0,-.523),(.871,1.996,.196),SHELL,.045,p)
        for i in [0,1]:
            x=(2.979+.742*i)*sign
            cyl('Tank',(x,.041,-.691),.129,1.427,'Anodised',21,p,(90,0,0),.031)
            for y in [-.567,.567]:torus('Retention strap',(x,y,-.691),.135,.011,ALLOY,22,p,(90,0,0))
        for y in [-1.377,1.377]:
            cyl('Catch',(sign*4.422,y,-.217),.04,.469,'Pitted steel',18,p,b=.003)
    for i in [-1,0,1]:
        box('Longeron',(0,i*.387,-.776),(6.461,.104,.128),FRAME,.019,p)
    if hero:
        for j in range(14):
            x=-3.59+j*.546
            box('Slot',(x,-1.21,-.459),(.427,.054,.051),RUB,.011,p)
            box('Channel notch',(x,-1.246,-.458),(.337,.019,.017),'Moulding',.003,p)
        for j in range(5):
            rod('Service pipe',(-3.761,-.191+.071*j,-.842),(3.761,-.191+.071*j,-.842),.023,FRAME,12,p)
        for i in range(11):
            x=-3.444+i*.691
            for y in [-.991,.991]:
                box('Cradle',(x,y,-.586),(.033,.372,.277),BLACK,.004,p)
                rod('Diagonal',(x,y,-.481),(x+.427,y,-.759),.017,ALLOY,9,p)
    spanlist=[(-3.867,-1.807,.862),(-3.777,-3.136,.411),(-2.629,-1.397,.61),(-1.941,-1.779,1.11),(-1.714,-1.149,1.361),(-2.048,-.041,.72),(-2.041,.617,.934),(-1.437,.394,1.027),(-.85,-.441,1.07),(.491,1.021,1.041),(1.199,1.958,1.292),(1.849,3.318,.652),(2.078,3.784,.951),(2.186,3.529,1.072),(3.569,4.231,.912),(2.379,4.341,.966)]
    for j,(x1,x2,droop) in enumerate(spanlist):
        y=-1.197+.11*((j*3)%7)
        t=.0144 if j in (4,7,10,14) else .0117
        cable=cord('Slack  %02d'%j,(x1,y,-.486),(x2,y+.13*((j%3)-1),-.452),droop,t,BLACK if j%2 else CABLE,p,off=.075*sin(j))
        rotate(cable,(1006,(0.,0.,0.)),(1021,(1.11*(j%3-1),0.,0.)),(1031,(.071,0.,0.)))
    return p
def telescopic(a,b,k,hero):
    sleeve=axis('Black sleeve '+str(k),a,b);actuator=axis('Rod end '+str(k),b,a)
    length=2.772
    lathe('Leg housing',(0,0,0),[(x,z*length) for x,z in [(.098,.026),(.123,.051),(.133,.081),(.136,.096),(.131,.107),(.124,.112),(.124,.937),(.137,.946),(.137,.974),(.126,.994),(.082,1.)]],'Black oxidation',34,sleeve)
    for z in [.206,2.617,2.719]:
        torus('Seam',(0,0,z),.131,.0071,ALLOY,24,sleeve)
    for z,r,h,m in [(2.771,.091,.061,'Anodised'),(2.802,.079,.016,RUB),(2.817,.077,.011,STEEL)]:
        cyl('Collar',(0,0,z),r,h,m,24,sleeve,b=.003)
    stroke=span('Working span · 长度',a,b,1.)
    cyl('Polished piston',(0,0,.627),.063,.681,'Plated rods',32,stroke,b=.002)
    cyl('Joint',(0,0,.157),.084,.206,'Anodised',22,actuator,b=.011)
    for z in [.114,.166,.243]:torus('Cap',(0,0,z),.089,.008,ALLOY,26,actuator)
    if hero:
        box('Oil manifold',(0,-.129,1.367),(.073,.037,.281),FRAME,.009,sleeve)
        for i in [-1,1]:
            rod('Tie rod',(i*.07,-.104,.316),(i*.07,-.104,2.614),.007,ALLOY,10,sleeve)
        for j in range(3):torus('Guide',(0,0,.374+.056*j),.126,.005,STEEL,28,sleeve)
        cyl('Plug',(0,-.162,1.476),.029,.044,STEEL,8,sleeve,(90,0,0))
    # The two indicator saddles are physically attached to opposite sliding rods.
    marker=group('Pick-up',(0,-.006,.642),p=stroke,sz=.071)
    marker['top_hinge']=b
    return marker
def jack(tr,parent,hero=True):
    p=group('Rail bed    /    底轨',p=parent,sz=.211)
    box('Sleepers',(0,0,.041),(9.373,1.931,.082),'Anodised',.023,p)
    for y in [-.841,.832]:
        box('Flange',(0,y,.096),(9.337,.194,.067),STEEL,.017,p)
        rod('Bottom rail',(-4.612,y,.148),(4.612,y,.148),.034,'Moulding',17,p)
        for j in [-1,1]:box('Stop block',(j*3.037,y,.139),(.451,.187,.127),FRAME,.019,p)
    samples=[]
    for k in [-1,1]:
        y=-.428+.164*k
        a=control('A • 轨道轴 '+str(k),(k*2.622,y,.211),p)
        b=control('B • 底架轴 '+str(k),(-k*2.466,y,-1.076),tr.body)
        box('Mount',(0,0,.119),(.456,.376,.217),'Pitted steel',.036,b)
        box('Brace',(0,0,-.037),(.631,.372,.181),FRAME,.041,a)
        hub(a,.151,.407,stud=6);hub(b,.137,.416,stud=5)
        samples.append(telescopic(a,b,k,hero))
        if hero:
            for i in [1,-1]:
                x=.269*i
                cyl('Nut',(x,0,.093),.038,.056,STEEL,6,a,b=.004)
    return samples

def scissor():
    s=rig('30  •  交叉升降杆',1006,1031,45,.00281)
    s['glare']=1.176;s['vignette']=.214;s['grain']=.634;s['contrast']=1.153;s['exposure']=-.961
    s.render.motion_blur_shutter=.21;s.cycles.adaptive_threshold=.041
    metalwork()
    tr=carriage()
    loc(tr.body,(1006,(0,0,3.412)),(1014,(0,0,3.243)),(1025,(0,0,3.436)),(1031,(0,0,3.562)))
    rotate(tr.body,(1006,(.23,1.84,.5)),(1019,(-.64,.17,-.673)),(1031,(-.34,2.37,.691)))
    section('15    ·    交叉连杆、油缸与轨道')
    j=jack(tr,None)
    from transit import cable_bay
    cable_bay(tr,j)
    for f,span0,z,r,yaw in [(1006,6.051,2.086,-1.92,-3.371),(1014,5.948,1.957,-3.647,-1.697),(1023,5.761,2.09,-2.671,1.341),(1031,5.882,2.171,-2.063,4.732)]:
        camera(yaw,-13.011,span0*.814,.546,.479,(0,-.549,z-.043+.149*smooth(1023,1031,f)),roll=-r*.964,dist=11.834,frame=f,aperture=9.3)
    area('Grazing boom',(1.376,-2.77,.036),(1.173,-.479,1.714),41,.427,.109)
    area('Upper edge',(-1.941,1.411,2.79),(-.471,-.531,1.256),93,.741,.854)
    area('Cool edge left',(-3.147,-1.471,.114),(-1.419,-.549,1.624),47,.083,1.641)
    area('Right corner',(3.137,-2.293,2.653),(2.427,-1.147,2.711),149,.247,.161)
    area('Back of rail',(.371,-.961,.321),(.419,.441,2.581),11,.139,.836)
    catchlight('Negative fill',(-3.051,-.371,.173),(-.219,-.471,1.363),1.831,.198,3.911)
    catchlight('Silver line',(-1.164,-1.711,.369),(-.27,-.586,1.774),.711,1.232,5.614)
    catchlight('White strip',(1.167,.143,.171),(.17,-.373,1.341),.121,1.917,5.311)
    catchlight('Rail',(.211,2.14,1.116),(.06,-.446,2.251),4.371,.174,4.151)
    board('Side light','sky',.491,.791,w=.541,h=.811,near=13.411,fall=5.738,cold=.104,hot=.332,spread=.561,height=.041,amount=.924,speed=.47,bokeh=.0067)
    fx('Dust','vapor',(-1.472,2.758,1.583),w=2.173,h=1.974,amount=.077,seed=419,spread=.273)
    for i,o in enumerate(j[::-1]):
        p=fx('Angle '+str(i),'caliper' if i==0 else 'caliper_end',p=o,b_x=.0,b_y=.0,b_z=.0,amount=.872,progress=[(1006,.041),(1013,.219),(1019,.379),(1023,.598),(1031,.906)],rise=[(1006,0.),(1007,.0),(1009,.81),(1012,1.)],lift_arc=.257)
        p['link_to']=o['top_hinge']
        fx('Reference','monitor',p=o,width=.0341,ink=2 if not i else 0,amount=[(1006,.0),(1009,.82),(1031,.87)],seed=52+i,fill_state=.417 if not i else .241)
        fx('Module','readout',(0,.0,-.051),o,label='INSTANCE.0'+str(2-i),size=8.961,ink=0,amount=.833)
    mark(1006,'读数');mark(1014,'回缩');mark(1026,'顶起');finish(frame=1018)

def nose():
    s=rig('31  •  近侧车头',1032,1049,52,.0024)
    s['glare']=1.427;s['exposure']=-.947;s['vignette']=.212;s['contrast']=1.147;s['grain']=.811
    s.render.motion_blur_shutter=.067;s.cycles.adaptive_threshold=.041;s.cycles.blur_glossy=.173
    metalwork();tr=carriage()
    # The side board is stowed against the rear face in this angle.
    tr.roundel.location=(-4.763,1.371,1.784)
    tr.roundel.rotation_euler=angles((0,0,180))
    blank=box('Blank over third window',(.934,-.087,1.627),(.929,.068,1.567),SHELL,.011,tr.front)
    tag=brushmark(tr.front,.963,1.636,.529,-21,1)
    tag.location.y=-.131
    section('15    ·    交叉连杆')
    jack(tr,None)
    for f,x,z,k in [(1032,.04,3.151,.214),(1035,.014,3.091,-.416),(1040,.0,3.019,.271),(1043,-.01,3.021,.972),(1045,-.033,3.621,2.079),(1047,-.051,4.338,3.298),(1049,-.113,4.934,4.076)]:
        loc(tr.body,(f,(x,0,z)));rotate(tr.body,(f,(-.3,k,.537)))
    for f,yaw,elev,w,u,v,d in [(1032,58.931,-6.46,6.213,.377,.463,18.191),(1036,59.221,-6.371,6.371,.396,.481,18.47),(1042,59.5,-5.91,6.613,.411,.503,19.371),(1049,59.57,-6.747,6.927,.42,.548,20.761)]:
        camera(yaw-1.61,elev-.91,w*.931,u+.004,v+.016,(-4.7,-1.441,4.277),roll=.291,dist=d*1.114,frame=f,aperture=2.93)
    section('16    ·    近处遮挡')
    near=group('Stop marker',in_view(.047,.343,14.61),(0,0,-37.5))
    box('Mast',(0,.121,-1.371),(.086,.083,5.117),IRON,.007,near)
    for j in range(3):
        z=.431-.338*j
        box('Hood',(0,0,z),(.563,.186,.349),FRAME,.027,near)
        box('Screen',(0,-.096,z),(.492,.023,.312),GLASS,.013,near)
        k=leds('Arrow','arrow',.277,FOG,near,(0,-.118,z),resolution=13)
        k.rotation_euler.y=rad(j*90)
    block=group('Footpath grille',in_view(.237,.917,13.917),(0,0,-57.79))
    box('Sign',(0,0,-.093),(.739,.097,.446),'Stencil paint',.019,block)
    for sign in [-1,1]:
        x=.339*sign
        beam('Leg',(x,-.32,-.937),(x,0,.201),.039,.031,FRAME,.001,block)
    box('Slot',(0,-.056,.123),(.261,.007,.031),RUB,.001,block)
    rail=group('Fence',in_view(.147,.974,15.384),(0,0,-44.17))
    rim('Frame',(0,0,-.421),2.131,.906,.073,.023,FRAME,rail)
    for j in range(23):rod('Baluster',(-.99+j*.09,0,-.836),(-.99+j*.09,0,.03),.027,ALLOY,13,rail)
    other=group('Neighbouring train',in_view(.287,1.381,28.57),(0,0,-53.57))
    box('Cab',(0,.88,-.29),(8.57,1.738,2.118),SHELL,.096,other)
    for j in range(-4,6):
        port('Distant windows',other,j*.728,-.381,.339,.673,True,False,FOG)
    other.location.z+=.741
    loc(other,(1032,tuple(other.location)),(1044,tuple(other.location)),(1049,tuple(other.location+V((0,0,1.143)))))
    area('Landing light',(.063,-2.186,2.683),(-3.947,-1.382,2.12),28,.317,.161,p=tr.body)
    area('Salt',(-5.133,-2.461,3.389),(-3.317,-1.321,1.871),14.133,.147,.391,p=tr.body)
    area('Front glimmer',(-6.861,1.717,2.419),(-4.807,.871,1.372),9,.347,.611,p=tr.body)
    area('Roof light',(-.886,1.316,5.611),(-1.288,0,2.231),587,4.017,1.86,p=tr.body)
    area('End right',(4.581,-3.77,3.817),(3.71,-1.413,1.378),46,.619,.536,p=tr.body)
    area('Kiosk',(-11.01,-5.361,3.166),tuple(block.location),41,.278,.121)
    area('Counter',(-4.471,-2.981,1.173),(-1.871,-1.071,1.491),34,.194,.681)
    catchlight('Long stripe',(-1.231,-6.241,4.93),(-1.467,-1.221,3.941),3.47,.083,1.683)
    catchlight('Lower stripe',(1.716,-2.017,1.653),(-3.57,-1.947,2.738),.076,1.731,3.143)
    shine=emit('Sea glint',76.,1.)
    glint=ball('Specular peak',(-.237,-.073,.342),(.041,.017,.077),shine,23,tr.glass)
    power(shine,(1032,27.),(1038,154.),(1042,41.),(1045,2.71),(1048,.107))
    power(material(NIGHT),(1032,2.713),(1041,3.471),(1049,4.173))
    fx('Haze','vapor',(-.831,3.341,5.717),w=3.347,h=2.171,amount=.143,seed=87)
    board('Fogbank','sky',.213,.789,w=1.183,h=1.237,near=25.62,fall=6.017,hot=.141,cold=.015,spread=.381,amount=.814)
    fx('Hot corner','halation',(-.221,-.14,.361),tr.glass,width=.041,amount=[(1032,.666),(1037,.971),(1042,.826),(1045,.063),(1047,.017)])
    area('Under carriage',(-3.131,-1.413,.484),(-3.524,-1.104,3.811),197,.143,.611)
    area('Moving rim',(2.361,-2.13,-1.081),(2.347,-1.431,-.548),134,.106,.241,p=tr.body)
    power(material('Tube white'),(1032,9.124),(1046,16.391))
    from transit import nose_pass
    nose_pass(tr,near,block,rail,other)
    mark(1032,'逆光车窗');mark(1043,'车身抬起');finish(frame=1040)

def railings(n,loc,w,h,p=None,turn=0):
    q=group(n,loc,(0,0,turn),p)
    rim('Steel frame',(0,0,h*.5),w,h-.04,.081,.023,FRAME,q)
    for i in range(1,max(3,int(w/.114))):
        x=(i/int(w/.114)-.5)*w
        rod('Bar',(x,0,.03),(x,0,h-.04),.0144,'Anodised',8,q)
    for x in [-w*.42,w*.42]:
        rod('Foot',(x,-.27,.043),(x,.27,.043),.031,FRAME,12,q)
        box('Flat bar',(x,.0,.022),(.082,.41,.017),RUB,.007,q)
    return q
def cart(pos):
    section('23    ·    四轮购物车')
    g=group('Swing   /   购物车',pos,(0,0,0),sz=.31)
    # The rear wheels spin around the axle, the fork supports and sloping basket remain rigid.
    for j,x in enumerate([-.461,.431]):
        for side in [-1,1]:
            k=group('Fork',(x,side*.242,.093),rot=(0,0,(0 if j else 9*side)),p=g,sz=.043)
            cyl('Kingpin',(0,0,.071),.023,.099,STEEL,18,k)
            box('Connector',(0,0,.06),(.067,.077,.023),IRON,.007,k)
            for s in [-1,1]:rod('Caster',(0,.033*s,.051),(.033,.033*s,0),.0084,ALLOY,8,k)
            h=group('Axle',(.032,0,-.014),p=k,sz=.034)
            torus('Roller',(0,0,0),.056,.022,RUB,24,h,(90,0,0))
            cyl('Hub',(0,0,0),.043,.044,STEEL,24,h,(90,0,0),b=.003)
            cyl('Pin',(0,0,0),.009,.092,IRON,12,h,(90,0,0))
            rotate(h,(1050,(0,0,0)),(1078,(0,-1683,0)),(1109,(0,-2314,0)))
    rim('Tray',(-.006,0,.204),1.038,.553,.063,.021,ALLOY,g,(90,0,0))
    for k in range(6):
        y=-.252+.1*k
        rod('Wire rack',(-.412,y,.21),(.437,y,.21),.0077,STEEL,8,g)
    for sign in [-1,1]:
        y=sign*.279
        curve('Handle frame',[(.472,y,.216),(.412,y,.394),(.381,y,.866),(.474,y,1.04),(.591,y,1.081)],.018,ALLOY,g,soft=True)
        curve('V-frame',[(-.401,y,.191),(-.279,y,.228),(.384,y,.569),(.399,y,.737)],.015,STEEL,g)
        rod('Base',(-.437,y,.51),(.427,y,.471),.018,'Moulding',14,g)
    rod('Handle',(.591,-.301,1.081),(.591,.301,1.081),.031,BLACK,18,g)
    rods=[]
    for i in range(8):
        z=.51+.058*i;w=.858+.034*i
        rim('Edge',(-.033,0,z),w,.527+i*.016,.023,.012 if i in (0,7) else .0057,STEEL,g,(90,0,0))
    for j in [-1,1]:
        for i in range(18):
            t=i/17-.5
            rods.append([(-.033+.861*t,j*.266,.51),(-.033+1.096*t,j*.32,.919)])
        for i in range(9):
            t=i/8-.5
            rods.append([(-.033+.432*j,t*.527,.51),(-.033+.546*j,t*.639,.919)])
    wires('Basket weave','trolley',rods,.0049,'Base silver',g)
    box('Store plate',(.218,-.307,.776),(.316,.021,.137),BLACK,.009,g)
    type3('Label','NYC',(.218,-.326,.781),.106,'Bone','FiraSans-Heavy',g)
    return g
def repeaters():
    a=pole('Communications',(-7.124,-2.187,.0),8.091,.128)
    for i in range(4):
        z=1.064+i*1.411;h=.294 if i%2 else .677
        box('Network box',(.117,-.041,z),(.386,.327,h),'Pitted steel',.026,a)
        box('Face',(.116,-.216,z),(.347,.037,h*.91),BLACK,.004,a)
        for j in [0,1,2]:
            box('Band',(.117,-.246,z+h*(j*.092+.041)),(.316,.024,.017),ALLOY,.003,a)
    for i in [-1,1]:
        x=i*.434
        for z in [5.441,6.161,7.674]:
            rod('Mount',(0,0,z),(x,0,z),.034,STEEL,12,a)
            rod('Stay',(0,0,z-.241),(x,0,z),.027,FRAME,12,a)
        box('Panel antenna',(x,-.058,7.261),(.189,.339,2.161),FRAME,.044,a,(0,0,25*i))
        box('Radome',(x,-.228,7.282),(.146,.094,2.13),'Base silver',.018,a,(0,0,25*i))
        cyl('Feeder',(x*.711,-.151,6.163),.051,3.177,IRON,16,a)
        cord('Coaxial',(x,-.066,6.159),(0,-.196,5.864),.518,.021,RUB,a,off=-.138*i)
    cyl('Whip',(-.121,.127,7.071),.031,3.461,ALLOY,12,a)
    a.scale.z=.887
    for j in range(3):
        z=3.171+.244*j
        box('Monitoring plate',(.243,-.041,z),(.217,.14,.203),FRAME,.013,a)
        box('Label',(.243,-.117,z),(.194,.022,.137),'Dull',.004,a)
        type3('Number',str(8*j**2+24),(.243,-.133,z),.104,'Ink','FiraMono-Bold',a)
    return a
def marquee():
    # An LED strip and seven hanging handles translate into the picture independently.
    p=group('下一站滚动导向牌',(-10.707,-.52,5.789),sz=.346)
    box('Sign',(0,0,0),(4.316,.251,.467),BLACK,.036,p)
    rim('Lining',(0,-.131,0),4.226,.401,.021,.013,'Base silver',p)
    box('Grip bar',(0,0,-.281),(4.417,.179,.073),ALLOY,.012,p)
    strap=emit('Bakelite',.881,.613);skip_sampling(strap)
    for i in range(8):
        x=-1.911+.541*i
        grip=group('Strap %d'%(i+1),(x,0,-.271),p=p,sz=.036)
        rod('Ribbon',(0,0,-.014),(0,0,-.206),.014,strap,9,grip)
        curve('Grip',[(-.021,0,-.201),(-.113,0,-.283),(-.118,0,-.381),(-.036,0,-.391),(.086,0,-.391),(.123,0,-.366),(.118,0,-.303),(.016,0,-.201)],.013,strap,grip,True,soft=True)
        for f in range(1045,1116,7):
            rotate(grip,(f,(4*sin(f*.311+i),7*sin(f*.214+i*.319),0)))
    lamp=emit('Station pixels',3.917,.461);skip_sampling(lamp)
    t=group('Next stop  /  文字',(-2.04,-.131,0),p=p)
    type3('Marquee','NEXT STOP IS MPD',(.0,-.009,.0),.328,lamp,'FiraMono-Bold',t,stretch=1.301,align='LEFT',tracking=1.071)
    for i in range(10):
        box('Scan line',(0,-.146,-.113+i*.025),(4.091,.004,.004),RUB,0,p)
    for i in range(127):
        box('Diode gap',(-2.056+.0326*i,-.147,0),(.003,.004,.277),RUB,0,p)
    loc(t,(1067,(-1.401,-.135,0)),(1087,(-1.753,-.135,0)),(1109,(-2.025,-.135,0)))
    loc(p,(1050,(-16.971,-.52,5.753)),(1064,(-16.82,-.52,5.731)),(1071,(-11.457,-.52,5.714)),(1077,(-10.243,-.52,5.941)),(1109,(-9.27,-.52,6.341)))
    fx('Signal flutter','shred',p=p,w=4.631,h=.717,amount=[(1064,.0),(1067,.819),(1071,.566),(1079,.296),(1084,.097),(1091,.0)],seed=237)
    return p
def environment_yard():
    section('20    ·    月台与水迹')
    pavement('Service apron',-16.,16.,-4.623,2.437,1.073)
    asphalt(y=-4.663,depth=8.467,cross=None)
    for j in range(5):
        railings('Site fence',(-9.748+4.619*j,2.091,.0),4.58,1.387 if j%2 else 1.16)
    railings('Track access',(-6.534,-1.473,0),2.617,1.306)
    railings('Rear fence',(7.392,5.187,0),4.619,1.417)
    for k in [0,1,2]:
        for x in [-2.61,2.77]:
            box('Rail',(x,6.214+.373*k,.123),(.124,8.347,.191),FRAME,.022)
    box('Yard floor',(0,8.433,-.211),(44.11,17.41,.316),IRON,.019)
    section('21    ·    天线与脚手架')
    m=repeaters()
    for i in range(16):
        x=-8.463-i*.377;z=1.637+i*.238
        box('Iron tread',(x,.415,z),(.382,2.061,.063),IRON,.021)
        for y in [-.577,1.411]:
            if i%3==0:cyl('Upright',(x,y,z+.561),.019,1.131,'Pitted steel',14)
    for y in [-.584,1.419]:
        a=(-8.377,y,1.543);b=(-14.27,y,5.231)
        beam('Stringer',a,b,.136,.278,IRON,.011)
        for z in [.523,1.081]:
            rod('Stair rail',(-8.396,y,1.693+z),(-14.269,y,5.391+z),.029,ALLOY,12)
        for k in range(4):
            x=-8.451-k*1.354
            box('I-section',(x,y,.781+.248*k),(.117,.123,1.617+.528*k),IRON,.006)
    g=group('Ticket kiosk',(-11.991,-1.611,0))
    box('Door',(0,0,1.051),(3.473,1.971,2.083),BLACK,.058,g)
    box('Trim',(0,-.094,2.124),(3.681,2.101,.103),FRAME,.031,g)
    for i,x in enumerate([-1.128,0,1.127]):
        billboard0=poster('Pasted bill',(x,-.993,.913),1.063,1.681,[('Yeti' if i==2 else 'MPD',.253,-.191,True),('NEW YORK',.143,.244,True),('ONE NIGHT',.093,-.363,False)],g,seed=72+i,wear=.797)
        brushmark(billboard0,.146,.113,.567,-13,1)
    for j in range(9):
        x=-10.317+.183*j
        box('Roll door',(x,-2.563,1.044),(.151,.046,1.972),FRAME,.001)
    for j in range(4):
        box('Step',(-5.316+j*.41,.331,.407-.11*j),(.407,2.461,.831-.216*j),IRON,.008)
    bin_((-6.691,-1.974,.0))
    for i in range(3):garbage((-7.024-i*.341,-2.13,0),.56+.13*i,seed=189+i)
    cone((-5.391,-2.314,.0),1.113)
    box('Bollard',(-4.861,-2.173,.389),(.136,.13,.771),IRON,.019)
    for j in range(5):box('Stripe',(-4.861,-2.244,.119+.132*j),(.163,.008,.041),'Bone',0,rot=(0,-34,0))
    section('22    ·    路边区域')
    hydrant=fireplug((5.647,-2.62,0),turn=17)
    hydrant.scale=(1.151,1.151,1.151)
    cone((6.132,-2.718,0),.682)
    for x in [-1.11,9.61,10.81]:
        box('Parking stop',(x,-2.96,.056),(1.29,.196,.109),FRAME,.039)
    for k in range(16):
        x=8.99+1.293*sin(k*1.781)
        box('Debris',(x,-2.123+.474*cos(k),.031),(.117+.046*(k%4),.133,.057),IRON,.004,rot=(11,12,k*33))
    t=cart((10.691,-2.893,.003));t.scale=(1.132,1.071,1.114)
    loc(t,(1050,(10.034,-3.031,.004)),(1062,(8.473,-3.171,.004)),(1081,(6.967,-3.217,.004)),(1109,(6.448,-3.141,.004)))
    rotate(t,(1050,(0,0,9)),(1067,(-1.477,1.81,18)),(1078,(.7,-.33,12)),(1097,(.08,.0,4)),(1109,(0,0,2)))
    section('24    ·    下一站')
    sign=marquee()
    return m,hydrant,t,sign

def yard_controls(tr,lifts,hydrant,cart0,mast):
    title=fx('Brian Yoo','credit',(7.651,-1.171,7.771),name_a='BRIAN',name_b='YOO',font_h=.0193,aspect=.66,tracking=.176,
        amount=[(1054,.0),(1056,.883),(1066,.951),(1073,.924),(1109,.966)],glitch=[(1054,.211),(1057,.952),(1060,.671),(1063,.415),(1065,.147),(1068,.017),(1070,.0)],register=.312)
    fx('Surname','route',(8.073,-1.172,7.271),b_x=8.866,b_y=-1.172,b_z=7.271,arrow=0,amount=[(1066,.012),(1078,.551)])
    p=fx('Aerial','monitor',(0,0,1.541),tr.antenna,ink=1,seed=47,alert=0,width=.022,fill_state=.071,amount=[(1056,.013),(1059,.346),(1064,.441),(1097,.471)])
    fx('Target ring','register',(0,0,1.541),tr.antenna,ink=1,width=.0431,close=.141,amount=[(1056,.0),(1062,.341),(1073,.184),(1086,.461),(1094,.271),(1109,.231)])
    links=[]
    for j,(p0,xyz,k,size) in enumerate([(mast,(.26,-.081,.19),2,.03),(tr.body,(4.393,-1.174,-.727),1,.021),(tr.body,(-.124,-1.416,.081),2,.027),(hydrant,(.12,-.05,.671),2,.018),(lifts[1],(0,0,.257),2,.023),(tr.body,(3.967,-1.261,-.181),0,.022)]):
        q=fx('Node %d'%(j+1),'monitor',xyz,p0,ink=k,width=size,amount=[(1055+j,.0),(1061+j*2,.47),(1084,.716),(1095,.417),(1109,.769)],alert=int(j==3),seed=153+j)
        links.append(q)
        if j in [0,1,2]:
            e=fx('Projection '+str(j),'route',(0,0,1.544),tr.antenna,ink=2,b_x=0.,b_y=0.,b_z=1.,amount=[(1054+j,.0),(1059+j,.681),(1071,.797),(1087,.717),(1109,.761)],travel=[(1057+j,.004),(1064+j*2,1.)])
            e['link_to']=q
    for i in [1,4,5]:
        line=fx('Telemetry '+str(i),'route',(0,0,0),links[i],b_x=0.,b_y=0.,b_z=.0,arrow=int(i==5),ink=1,amount=[(1058,.0),(1063+i,.81),(1078,.791),(1084,.713),(1091,.536),(1109,.779)])
        line['link_to']=links[3]
    fx('ID','readout',(.229,-.013,-.201),links[0],label='ANTENNA.EXE',size=9.996,amount=.796,ink=0)
    fx('ID','readout',(.128,-.14,.281),cart0,label='SHOP.CART',size=9.641,amount=.571,ink=0)
    fx('ID','readout',(.361,-.14,.079),links[1],label='INSTANCE.01',size=8.719,amount=.69,ink=0)
    fx('Position','ticks',(4.389,-1.57,-.756),tr.body,count=29,length=.218,ink=0,amount=[(1054,.013),(1061,.371),(1073,.359),(1109,.351)])
    fx('Resync','shred',(3.709,-1.583,.599),tr.body,w=2.843,h=2.451,seed=367,amount=[(1055,.0),(1063,.372),(1067,.414),(1077,.417),(1081,.194),(1089,.036),(1109,.0)])
    fx('Shiver','shred',(-3.981,-1.444,2.147),tr.body,w=2.387,h=3.123,seed=371,amount=[(1059,.047),(1064,.131),(1071,.211),(1078,.184),(1084,.071),(1092,.047)])
    fx('Track breakup','shred',(0,0,.411),cart0,w=2.251,h=1.772,seed=116,amount=[(1050,.0),(1068,.097),(1077,.633),(1084,.178),(1092,.02)])
    # Four empty objects define a rotating targeting square in actual 3D space.
    g=group('偏航角    /    pitch readout',(-10.58,.067,8.669),p=None,c=G.fx)
    rotate(g,(1061,(0,-39,0)),(1079,(0,18,0)),(1099,(0,90,0)),(1109,(0,90,0)))
    pts=[fx('Corner','micro',(x,0,z),g,ink=0,amount=[(1061,.0),(1068,.411),(1099,.747)]) for x,z in [(-.736,.736),(.736,.736),(.736,-.736),(-.736,-.736)]]
    for ia,ib in [(0,1),(1,2),(2,3),(3,0),(1,3)]:
        e=fx('Boundary','route',p=pts[ia],b_x=0.,b_y=.0,b_z=.0,arrow=0,amount=[(1061,.0),(1072,.378),(1091,.437)])
        e['link_to']=pts[ib]
    fx('Centre','monitor',p=g,width=.011,fill_state=.647,alert=0,ink=0,amount=[(1061,.0),(1071,.577),(1101,.317)])
def yard():
    s=rig('32  •  下一站 MPD',1050,1109,45,.0031)
    s['glare']=1.171;s['exposure']=-.831;s['contrast']=1.27;s['grain']=.868;s['vignette']=.324
    s.render.motion_blur_shutter=.113;s.cycles.blur_glossy=.114;s.cycles.sample_clamp_indirect=9.;s.cycles.adaptive_threshold=.047
    metalwork()
    tr=carriage()
    tr.roundel.scale=(1.161,1.,1.144)
    tr.roundel.location.x=-5.089
    tr.head.parent.rotation_euler.y=rad(-14.)
    tr.head.parent.parent.location.x=-4.683
    tr.head.parent.parent.scale=(1.334,1.334,1.334)
    tr.antenna.scale.z=.942
    power(material('Tube white'),(1050,8.1),(1058,17.6),(1081,13.7),(1107,15.87))
    section('15    ·    主升降机')
    lifts=jack(tr,None)
    # The carriage rolls about its local Y, so X motion and lift are independent of bank angle.
    for f,x,z,rz,bank in [(1049,.319,1.473,-1.61,.377),(1051,.301,1.628,-1.431,1.136),(1053,.276,2.739,-1.211,3.141),(1055,.214,3.793,-.854,6.294),(1057,.114,4.377,-.197,7.482),(1060,.067,4.597,-.431,5.747),(1065,.023,4.673,.274,-.461),(1072,.014,4.526,.671,-1.144),(1081,.052,4.341,-.117,.673),(1088,.047,4.226,-.31,.481),(1095,-.252,3.873,.019,-.714),(1098,-.637,3.826,-.127,.271),(1102,-1.149,4.193,-.641,3.131),(1105,-1.18,4.469,-1.244,5.833),(1109,-.819,4.336,-1.631,2.647)]:
        loc(tr.body,(f,(x,0,z)))
        rotate(tr.body,(f,(.247*sin(.37*f),bank,rz)))
    # Timing offsets prevent the two rear elevators from repeating the hero move.
    for j,(x,y,rot_z,w) in enumerate([(-11.613,7.414,4.713,.823),(8.621,7.131,-5.948,.747)]):
        bg=group('远景站场 '+str(j+1),(x,y,.0),(0,0,rot_z),c=G.ctrl)
        bg.scale=(w,w,.937)
        other=carriage(bg,'后排 '+str(j+1),False)
        if j:
            p=group('Roof antenna',(0,0,2.771),p=other.body)
            cyl('Whip',(0,0,2.04),.066,4.122,IRON,14,p)
            rod('Second whip',(-.73,0,2.315),(-.73,0,4.171),.043,FRAME,10,p)
            for z in [.337,1.137,2.444]:cyl('Ferrule',(0,0,z),.094,.129,ALLOY,14,p)
            brushmark(other.door,-.067,.53,.907,-17)
        section('16    ·    远景液压支架 '+str(j+1))
        jack(other,bg,False)
        moves=[(1050,1.744,1.18),(1062,1.657,.614),(1074,1.796,-.174),(1089,1.719,-.146),(1109,1.441,.766)] if not j else [(1050,2.854,-1.371),(1057,2.913,-.847),(1065,2.881,-.713),(1083,2.811,-1.471),(1097,2.718,-1.617),(1109,2.697,-.873)]
        for f,z,k in moves:
            loc(other.body,(f,(0,0,z)));rotate(other.body,(f,(0,k,0)))
    mast,hydrant,cart0,sign=environment_yard()
    for f,yaw,el,w,u,v in [(1050,-1.717,1.617,28.453,.498,.858),(1059,-1.539,1.536,27.913,.493,.884),(1078,-1.147,1.513,27.084,.502,.878),(1092,-.371,1.511,26.337,.504,.881),(1109,.884,1.571,25.037,.499,.886)]:
        camera(yaw,el+3.551,w*.963,u,v-.014,(0,0,0),roll=.07,dist=63.717,frame=f,aperture=5.6)
    area('Roof',(-.638,.617,6.617),(.083,-.313,2.374),1187,6.131,1.541,p=tr.body)
    area('Front left',(-5.663,-3.117,3.274),(-4.167,-1.213,1.614),148,.391,1.991,p=tr.body)
    area('Tail',(5.141,-1.871,3.571),(4.219,-1.31,1.584),107,.317,1.116,p=tr.body)
    area('Undertray',(3.611,-2.161,-1.316),(2.964,-1.413,-.373),93,.213,.411,p=tr.body)
    area('Overhead',(-.834,-3.131,10.673),(0,.25,1.451),287,2.441,.441)
    area('Left flank',(-8.831,-1.374,9.911),(-7.417,-1.412,4.172),477,.611,2.071)
    area('Right flank',(4.174,1.379,1.452),(6.334,-2.249,.396),371,.347,.674)
    area('Cart rim',(6.938,-4.182,2.412),(7.417,-2.84,.714),77,.083,.711)
    area('Posters',(-11.376,-4.514,2.11),(-11.217,-2.071,1.297),137,.446,.137)
    area('Stair strip',(-6.37,-.486,5.017),(-6.51,-1.617,.211),211,.237,.744)
    area('Left kerb',(-7.346,-5.471,1.39),(-6.319,-3.614,-.014),133,3.173,.077)
    area('Pipes',(-6.924,-3.811,1.117),(-6.859,-2.771,.716),61,.331,.218)
    area('Street light',(-.177,-5.497,.721),(.004,-3.674,-.023),123,6.13,.131)
    area('Hydrant lens',(5.871,-1.431,1.871),(5.747,-2.341,.129),141,.194,.344)
    area('Right kerb',(6.911,-5.161,1.614),(6.349,-3.624,-.061),76,4.117,.112)
    area('Telecom edge',(-7.886,-2.274,5.166),(-7.074,-2.36,4.497),59,.097,2.867)
    area('Cart edge',(6.961,-2.171,1.971),(6.576,-3.113,.679),113,.151,.061)
    area('Return',(4.217,-3.024,.937),(4.417,-1.323,.74),38,.231,.471,p=tr.body)
    area('Left rod',(-3.337,-2.571,1.871),(-1.331,-.571,2.19),31,.217,.067)
    area('Metal edge',(2.117,1.617,2.371),(.47,-.317,2.351),31,1.641,.197)
    area('Right rear',(12.721,9.117,6.031),(11.714,8.351,4.777),47,.271,1.46)
    area('Contact light',(-2.418,3.111,2.467),(.0,-.111,.391),113,5.637,.134)
    area('Behind the rails',(1.313,6.141,2.13),(-1.143,.736,.0),276,6.617,.677)
    area('Rear cabin',(7.681,6.319,9.417),(10.361,10.346,4.621),219,.846,.341)
    area('Left cabin',(-9.461,4.266,7.691),(-8.126,10.061,4.941),313,.784,.448)
    catchlight('Silver bar',(1.21,6.184,8.471),(0,0,6.37),7.117,.664,6.117)
    catchlight('Underside',(-3.741,-4.336,1.136),(.037,-.171,2.841),2.831,.074,4.657)
    board('Skyline','sky',.417,.756,w=.581,h=.677,near=67.711,fall=13.331,height=.073,hot=.239,cold=.016,spread=.291,speed=.493,amount=.873,bokeh=.0006)
    for i,(x,y,z,w,h,den) in enumerate([(-2.016,4.671,1.639,6.977,3.613,.328),(2.082,3.217,1.347,6.791,3.143,.316),(-5.417,3.977,2.681,4.137,3.371,.211),(6.431,6.14,1.561,3.247,2.184,.211),(-.431,1.745,.412,6.339,1.147,.144),(.173,2.716,7.641,4.116,3.173,.114),(-7.445,4.917,3.34,2.174,2.417,.133)]):
        fx('Billow %02d'%i,'vapor',(x,y,z),w=w,h=h,amount=[(1050,den*.653),(1063,den*.883),(1074,den*.76),(1104,den*.64)],spread=.223,speed=.637,seed=567+i*487)
    fx('Neon glow','halation',(0.,-.011,.176),tr.err,width=.023,amount=.614)
    yard_controls(tr,lifts,hydrant,cart0,mast)
    from transit import on_the_platform
    on_the_platform(tr,lifts,mast,hydrant,cart0,sign)
    mark(1051,'Start');mark(1057,'起升');mark(1064,'复位');mark(1076,'到站');mark(1096,'回落');mark(1105,'反弹')
    finish(frame=1081)
