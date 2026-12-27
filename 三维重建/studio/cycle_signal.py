"""Modular steel gantry, axial main lamps, dot-matrix arrows and ghost packets.
Geometry is specified in machining units local to each housing. Each LED bank
has its own constant keys. Changing the azimuth of the camera moves the lights
according to the physical offsets of the masts.
"""
from rig import *
import numpy as np
import cycle_signal_pose as M
from cycle_lens import interpolation
from cycle_iron import gleam
from cycle_passes import pair

HOOD='Hood • powder coat'
POLE='Signal mast'
TRIM='Distant edge'
WIRE='Shielded lead'
POD='Lamp seals'
BACK='Back of case'

def palette():
    mat(HOOD,.012,.06,.581,.019,45.,spec=.013)
    mat(POD,.004,.061,.538,.013,56.,spec=.11)
    mat(WIRE,.008,.073,.421,.017,54.,spec=.122)
    mat(POLE,.027,.763,.221,.063,46.,grain=.21)
    mat(BACK,.02,.32,.391,.078,71.,grain=.31)
    gleam(TRIM,.067,.26,.387,.44)
    gleam('Cable return',.081,.163,.374,.47)
    gleam('Solder',.721,.29,.251,.61)
    gleam('Flash on ferrule',2.333,.374,.217,.715)
    gleam('Lamp body edge',.0091,.028,.66,.092)
    gleam('Lamp rim',.023,.042,.74,.044)

def ignite(name,keys):
    """Use constant subframe cues to allow a real shutter on the camera."""
    a=gleam(name,[(k-.34,p) for k,p in keys],.013,.481,.032)
    interpolation(a.node_tree,'CONSTANT')
    return a

def timed(name,start,peak=14.32,stop=None):
    cue=[(G.lo-1,0.),(start,peak)]
    if stop:cue.append((stop,.0))
    return ignite(name,cue)

def boardmesh(name,p,dots,size,m,y=0.,sides=10):
    # Each LED is a separate flared, raised lens. No texture or lookup images.
    if not dots:return None
    pts=[];fs=[]
    for x,z in dots:
        lo=len(pts)
        for i in range(sides):
            q=TAU*i/sides
            pts.append((x+size*cos(q),.0,z+size*sin(q)))
        fs.append(tuple(range(lo,lo+sides)))
        tip=len(pts);pts.append((x,size*.71,z))
        for i in range(sides):fs.append((lo+(i+1)%sides+0,lo+i,tip))
    ob=mesh(name,pts,fs,m,p,(0,y,0))
    ob['diodes']=len(dots);ob['pitch_radius']=float(size)
    ob.visible_shadow=False;ob.visible_diffuse=False;ob.visible_glossy=False
    return ob

def halo(n,parent,m,radius,wide,span=124.,start=79.,y=-5.):
    # A half moon inside each visor. Surface tapers to zero at both ends.
    pts=[];fs=[]
    for j,t in enumerate(np.linspace(0.,1.,52)):
        a=rad(start+float(t)*span)
        for rr in (radius,radius-wide*(.019+.981*sin(t*pi)**.843)):
            pts.append((cos(a)*rr,-.87*cos(t*pi),sin(a)*rr))
        if j:fs.append((2*j-2,2*j,2*j+1,2*j-1))
    ob=mesh(n,pts,fs,m,parent,(0.,y,.0))
    ob.visible_shadow=False
    return ob

def stoplights(parent,i):
    name=['左','中','右'][i]
    a=group('圆灯   /   '+name,((i-1)*71.67,0.,0.),p=parent,sz=14.)
    cyl('Aluminium cup',(0.,17.,.0),35.91,24.,HOOD,72,a,(90.,0.,0.),1.21)
    cyl('Smoked glass',(0.,5.1,.0),31.87,7.,POD,84,a,(90,0,0),1.14)
    torus('Visor',(0.,3.,0.),32.61,1.81,HOOD,92,a,(90,0,0),s=10)
    bands=[7,9,9][i]
    onset=[874,878,888][i]
    bank={}
    for row in range(bands+1):
        n=6*row or 1
        for k in range(n):
            a0=TAU*k/n+.019*row
            x=2.941*row*cos(a0);z=2.941*row*sin(a0)
            if i==0:go=873 if (row==1 and k in (0,3)) else 874 if row<3 else 875 if row<=5 else 876
            elif i==1:go=878 if row<=3 and x<.9*z else 879 if row<5 and (x<8 or z<5) else 880 if row<=6 else 881 if row<9 or z< -9. else 882
            else:go=888 if row<=6 else 889
            bank.setdefault(go,[]).append((x,z))
    for k,dots in sorted(bank.items()):
        matname='径向  /  '+name+'  %04d'%k
        p=[23.81,25.36,25.98][i]
        lit=timed(matname,k,p) if k!=873 else ignite(matname,[(864,.0),(873,.39),(874,p)])
        boardmesh('Radial lens %d'%k,a,dots,.947,lit)
    edge=ignite('灯罩弧光  /  '+name,[(864,.0),(onset+1 if i==0 else onset if i==2 else onset+1,2.98),
        ([876,880,889][i],7.614)])
    cres=halo('上沿反射    /   Visor crescent',a,edge,34.84,8.369,127.,54.,-3.4)
    cres.location.x+=3.93;cres.location.z-=4.
    # Black eclipse offset from the rim
    torus('Grip ring',(0.,1.,0.),30.79,1.23,POD,72,a,(90,0,0),s=9)
    for side in (-1.,1.):
        cyl('Screw',(32.2*side,4.,-.7),1.21,1.67,POLE,8,a,(90,0,0))
    return a

def arrowshape(quarter=False):
    # Three-wide stems, chevrons on a staggered diagonal grid
    stem=[(x*2.308,8.233-r*2.31) for x in (-1,0,1) for r in range(15)]
    head=[]
    for i in range(-12,13):
        for j in range(3):
            x=i*1.956+(1.009 if j%2 else .0)
            head.append((x,26.15-abs(x)-2.62*j))
    def turn(pts):return [(-z,x) for x,z in pts] if quarter else pts
    return turn(stem),turn(head)

def downsign(parent,index,far=False):
    x=(index-1)*71.67
    a=group(('远  /  ' if far else '近  /  ')+['左转','直行一','直行二'][index],(x,.0,-88.16),p=parent,sz=11.1)
    plate('Square mounting',rounded(70.4,70.8,6.6,1),37.,HOOD,a,(0.,21.,0.),b=.611)
    rim('Seal surround',(.0,2.8,.0),68.,67.9,6.,.793,POD,a,N=3)
    cyl('Filter',(.0,2.721,.0),31.91,2.63,POD,84,a,(90.,0.,.0),.43)
    rod('Hinge',(0.,25.,32.),(.0,25.,71.),1.23,BACK,16,a)
    for k in [-1.,1.]:
        cyl('Bolt',(30.*k,.843,-29.),1.16,1.4,BACK,10,a,(90.,0.,.0))
    if far and index!=0:return a
    stem,head=arrowshape(index==0)
    onset=(866 if far else (884,869,867)[index])
    peak=9.77 if far else 14.32
    kind='远端 ' if far else '近端 '
    name=kind+str(index+1)
    tab=timed(name+' 脉冲',onset,peak)
    whole=onset+(1 if (far or index!=1) else 0)
    main=timed(name+' 箭头',whole,peak)
    select=[d for d in stem if abs(d[0] if not index else d[1])<8.]
    rest=[d for d in stem if d not in select]
    boardmesh('短脉冲    /  Pilot',a,select,.876,tab,.0)
    boardmesh('灯杆    /  Stem',a,rest,.876,main,.0)
    if index==0 and not far:
        tail=[d for d in head if abs(d[1])>14.371]
        middle=[d for d in head if d not in tail]
        boardmesh('Left chevron tail',a,tail,.916,timed('左转完成',886,peak),.0)
        boardmesh('Left chevron',a,middle,.916,main,.0)
    else:boardmesh('折角   /  Chevron',a,head,.916,main,.0)
    halo('Lens hood',a,timed(name+' 罩缘',whole,[2.33,4.24,1.54][index] if not far else .617),32.2,
         [2.87,1.89,1.13][index],118.,69.23,-2.11)
    return a

def bridgehead(road,far):
    co=M.REAR_POS if far else M.CENTER
    a=group('远侧灯组' if far else '主灯组',co,p=road,sz=48.)
    a.scale=(M.REAR_UNIT*.692 if far else M.UNIT,)*3
    a['edit']='轮廓在灯壳内，圆灯和箭头的发光强度各自设恒定关键帧。'
    plate('Steel shroud',rounded(248.91,84.13,41.45,25),38.,'Lamp rim' if far else HOOD,a,(.0,32.3,.0),b=1.71)
    rim('Rim',(.0,14.5,.0),246.8,82.,40.65,2.33,'Cable return' if far else 'Lamp body edge',a,N=19)
    for i in range(3):
        if not far:stoplights(a,i)
        else:
            cyl('Round backplate',((i-1)*71.67,7.,0.),34.24,19.,POD,60,a,(90,0,0),1.14)
            torus('Backplate rim',((i-1)*71.67,-.7,0.),34.2,1.,BACK,63,a,(90,0,0))
        downsign(a,i,far)
    for k in [-1,1]:
        rod('Loop',(k*99,24.,-32.),(k*105.,21.,-58.),2.33,POLE,12,a)
        curve('Clip',[(121.84*k,26.,.0),(121.*k,19.,-12.),(115.*k,17.,-28.),
            (108.*k,17.,-42.),(104.*k,14.,-51.),(104.*k,13.,-72.)],.741,WIRE,a,soft=True)
    if not far:
        box('End lug',(118.,44.,-18.),(13.2,13.3,59.8),BACK,1.,a)
        box('Left lug',(-98.,44.,-31.),(11.,12.,57.1),BACK,1.,a)
    return a

def mast(road):
    g=group('近侧灯杆    /    Street standard',M.BASE,p=road,sz=81.)
    g.scale=(M.MAST_UNIT,)*3
    cyl('Pole',(0.,12.,-343.),12.913,863.,POLE,42,g,b=.746)
    cyl('Spigot',(0.,12.,-643.),16.341,389.,POLE,42,g,b=.983)
    cyl('Foot',(0.,12.,-751.),17.459,166.,BACK,42,g,b=.821)
    for i,z in enumerate((88.,9.,.0,-6.,-112.,-149.,-256.,-313.,-421.,-446.,-509.,-716.,-734.)):
        r=14.311 if z>-444 else 18.78
        cyl('Clamp %02d'%i,(0.,12.,z),r,8.37 if i%3 else 12.56,POLE,36,g,b=1.127)
        torus('Binding',(0.,12.,z+.911),r+.63,1.79,BACK,36,g,s=8)
        for k in (-1.,1.):
            cyl('Hex bolt',(k*(r+.45),10.,z),2.92,4.24,POLE,6,g,(0,90,0))
        if i in [1,2,6,7,8,9,10]:
            curve('Small return',[(r*cos(rad(t)),12.+r*sin(rad(t)),z+5.1)for t in np.linspace(251.,279.,8)],
                 .713,'Solder' if i%2 else TRIM,g)
    for a,b in [(83,19),(-9,-124),(-139,-244),(-256,-342),(-369,-415),(-462,-481),(-518,-622)]:
        rod('Raking highlight',(-.673,-1.3,a),(-.673,-1.3,b),1.287,TRIM,10,g)
    box('Wiring head',(12.,9.,56.),(47.,47.,68.),BACK,3.14,g)
    box('Cap',(14.,8.,89.),(59.,55.,4.9),BACK,1.,g)
    plate('Pump box',[(-26,-9),(-26,32),(3,26),(3,-9)],51.,POLE,g,(-12,14,2),b=2.11)
    rod('Lip',(-38.,-11.741,34.),(-11.,-11.741,28.),.91,'Solder',12,g)
    rod('Cap edge',(-13.,-17.,91.),(42.,-17.,91.),.578,TRIM,10,g)
    for j,(x,z,s) in enumerate(((34.,6.,1.),(37.,-145.,1.),(-63.,-396.,-1.),(4.,-424.,1.))):
        h=group('布线卡扣  /  Coupler %02d'%j,(x,-2.,z),p=g,sz=9.8)
        box('Housing',(.0,5.,.0),(19.,24.,31.),POLE,3.1,h)
        rod('Axle',(-9.,-5.,5.),(10.,-5.,5.),5.78,POLE,16,h)
        for sign in (-1.,1.):
            cyl('Pivot',(sign*11.,-3.,5.),7.,6.92,BACK,16,h,(0.,90.,0.),.68)
            cyl('Nut',(sign*15.,-3.,5.),4.,3.5,POLE,6,h,(0.,90.,0.))
            rod('Stud',(sign*14.,-8.,8.),(sign*16.,-8.,4.),.92,'Solder',9,h)
        rod('Eyelet',(0.,-2.,-8.),(1.4,-2.,27.),3.15,POLE,12,h)
        curve('Hot return',[(2.,-6.,18.),(.0,-6.,26.),(-2.,-5.,26.4)],.84,'Solder',h)
        curve('Socket',[(17*s,-1.,11.),(21*s,-1.,5.),(18*s,-1.,1.)],.67,'Flash on ferrule',h)
    # Bent arm and two welded stays with joints at each end.
    curve('Upper beam',[(9.,11.,-22.),(61.,11.,-21.),(161.,11.,-16.),(282.,11.,-8.),
            (358.,11.,-5.),(468.,11.,-5.),(771.,11.,-5.)],7.53,BACK,g,soft=True,res=4)
    curve('Lower brace',[(11.,14.,-121.),(24.,14.,-101.),(48.,14.,-91.),(251.,14.,-47.),
            (291.,14.,-37.),(334.,14.,-32.7),(771.,14.,-32.7)],5.973,BACK,g,soft=True,res=4)
    rod('Arm seam',(33.,4.,-17.),(312.,4.,-3.),.821,'Lamp rim',12,g)
    rod('Arm seam',(49.,8.,-86.),(261.,8.,-40.),.731,'Lamp rim',12,g)
    for z,r in ((-5.,7.53),(-32.7,5.973)):
        cyl('Tip',(778.,10.,z),r,11.,BACK,27,g,(0.,90.,0.),.23)
        for x in (37.,518.,764.):
            cyl('Sleeve',(x,11.,z),r*1.117,8.,POLE,27,g,(0.,90.,0.),.66)
    # Second standard, farther back than the heavy pole.
    p=group('支柱  /  Signpost',(-64.,46.,-219.),p=g,sz=31.)
    cyl('Thin post',(0.,.0,-291.),6.73,595.,POLE,24,p,b=.9)
    cyl('Sleeve',(0.,.0,-395.),7.81,331.,POLE,24,p,b=.9)
    plate('Sign edge',rounded(36.,113.,14.,9),5.3,BACK,p,(9.,31.,-38.),(2.,-11.,-67.),b=.6)
    curve('Warm lip',[(4.,-.46,14.),(9.,-1.,11.),(14.,-1.,4.),(16.,-1.,-3.)],1.474,'Solder',p,soft=True)
    box('Hanger',(12.,12.,-201.),(114.,11.,14.),POLE,1.77,p)
    for j,z in enumerate((-93.,-176.,-184.,-197.,-216.,-239.)):
        cyl('Clasp',(0.,.0,z),9.53,6.,POLE,24,p,b=.6)
        for x in [-1.,1.]:
            box('Bolts',(9.1*x,-.3,z),(5.74,6.,3.),POLE,.21,p)
            rod('Spark',(x*9.,-3.4,z+2.),(x*7.,-5.3,z-1.),.92,'Solder',8,p)
    for i,r in enumerate((16.,12.,8.)):
        curve('Electrical cable',[(-13.,.0,-219.-i*6.),(-26.,-1.,-218.-i*6.),(-27.,-3.,-201.),
              (-18.,-4.,-181.+i*4.),(9.,-4.,-186.),(26.,-2.,-197.),(44.,-2.,-198.)],.69+i*.121,TRIM if i==0 else POLE,p,soft=True)
    rod('Crossover',(-20.,8.,-207.),(37.,8.,-214.),1.381,'Cable return',10,p)
    rod('Bracket glint',(-4.,-9.,-229.),(13.,-9.,-233.),1.167,'Solder',10,p)
    return g

def ghosts(p,far=False):
    """Separate, displaced packages of lit cells on the arrow boards.
    Position and dimension keys are on the physical copies, not on a render.
    """
    def pack(name,cols,rows,keys,emitter,step_x=2.37,step_z=2.43):
        dots=[(i*step_x,-j*step_z) for j in range(rows)for i in range(cols)]
        ob=boardmesh(name,p,dots,.794,emitter,-6.,8)
        for f,x,z,width,height in keys:
            loc(ob,(f-.21,(x,-6.-.218*rows,z)))
            scale(ob,(f-.21,(max(.01,width)/cols/step_x,1.,max(.01,height)/rows/step_z)))
        interpolation(ob,'CONSTANT')
        return ob
    if far:
        s=timed('转向余影',867,5.6)
        # Left arrow forks into three trailing indications.
        for j in range(3):
            h=group('远侧回声 %d'%j,(-54.,-7.,-88.),p=p,sz=8.)
            for f,dx in [(867,-8.),(870,2.),(874,7.),(879,9.),(887,11.),(890,23.)]:
                loc(h,(f-.24,(-68.+dx*(1.+j*.64),-7.11-j,-88.37-j*.514)))
            interpolation(h,'CONSTANT')
            pts=[(-18.+k*1.87+q*2.21,-3.-k*1.92) for k in range(10)for q in range(3)]
            pts.extend([(i*2.195-13.,-.04-2.41*t) for i in range(13)for t in (-1,0,1)])
            ob=boardmesh('Left tail',h,pts,1.072,s)
            scale(h,(867,.017),(868,.411),(874,.69),(884,.783),(890,1.))
        return
    s=timed('箭头噪点  /  Trace',869,13.73)
    small=timed('方阵反射  /  Upper',870,12.72)
    pack('Vertical bar A',7,8,[(869,-13.,-95.,6.,19.),(870,-13.,-96.,6.,19.),(871,-15.,-95.,11.,21.),
        (872,-16.,-93.,13.,18.),(873,-24.,-95.,22.,11.),(875,-24.,-96.,21.,11.),
        (877,-25.,-95.,22.,9.),(879,-26.,-95.,24.,11.),(881,-24.,-94.,22.,10.),(883,-27.,-95.,11.,19.),
        (885,-15.,-97.,4.,19.),(886,6.,-91.,.01,.01)],s)
    pack('Uplink B',10,4,[(870,18.,-67.,9.,6.),(871,12.,-66.,22.,9.),(872,9.,-66.,29.,9.),
        (874,4.,-65.,38.,10.),(878,2.,-60.,33.,8.),(879,-5.,-72.,37.,9.),(880,-8.,-72.,36.,9.),
        (883,0.,-73.,24.,9.),(885,11.,-71.,12.,11.),(886,.0,-62.,.01,.01)],small)
    # Move an irregular train of blocks across the arrows, leaving the frame at the cut.
    for j,(dx,dz,cols,rows,start) in enumerate([(0,0,9,8,869),(21,1,8,8,874),(41,6,11,10,875),
          (44,-12,12,8,876),(67,10,10,12,878),(5,21,6,9,878),(90,26,10,4,876)]):
        keys=[]
        for f in range(start,891):
            x=float(np.interp(f,[869,870,872,877,881,885,887,888,889,890],[2.,3.,7.,3.,6.,19.,31.,47.,56.,69.7]))
            z=float(np.interp(f,[869,876,880,886,890],[-78.,-72.,-74.,-82.,-88.]))
            step=min(1.,(f-start+1)/4.)
            width=cols*2.83*step
            height=rows*2.33*(.49+.51*step)
            if j in (2,4) and f>886:height*=1.17
            if j==3 and f>=889:width*=1.097
            if j==5 and f>=884:height*=.12
            keys.append((f,x+dx,z+dz,width,height))
        pack('错排矩阵  /  Bank %02d'%j,cols,rows,keys,timed('发光矩形 %02d'%j,start,15.8))
    s=timed('第二灯辉',878,14.51,889)
    pack('Mid split A',7,6,[(878,23.,8.,3.,8.),(879,14.,16.,19.,21.),(880,18.,14.,23.,17.),
            (881,21.,14.,22.,17.),(882,31.,12.,19.,17.),(883,38.,13.,16.,16.),(885,46.,15.,9.,16.),
            (886,53.,15.,8.,19.),(887,55.,14.,5.,19.),(888,95.,20.,12.,6.)],s,2.517,2.535)
    arc=timed('分离圆弧',879,13.562,889)
    pts=[(2.78*r*cos(rad(q)),2.78*r*sin(rad(q)))for r in range(3,9) for q in range(-75,34,51//r)]
    ob=boardmesh('Radial split',p,pts,1.334,arc,-7.44)
    loc(ob,(879,(11.,-7.4,.0)),(882,(28.,-7.4,1.)),(886,(41.,-7.4,1.)),(888,(69.,-7.4,1.)))
    scale(ob,(879,1.),(883,.8),(887,.421),(888,.038))
    keeper=timed('分离弧脚',879,12.83,884)
    pack('Mid split B',7,3,[(879,-29.,-14.,21.,7.),(881,-22.,-18.,18.,6.),(882,-21.,-18.,11.,8.),(883,6.,-21.,8.,8.)],keeper)

def build(road):
    palette()
    section('20   ·   钢杆与撑架   /   Gantry')
    g=mast(road)
    section('21   ·   近端信号灯   /   Main lights')
    main=bridgehead(road,False)
    section('22   ·   远端信号灯   /   Far lights')
    far=bridgehead(road,True)
    box('Crossbar',(-283.,42.,-11.),(402.,24.,12.),'Lamp rim',.92,far)
    box('Lower rail',(-285.,42.,-39.),(402.,24.,7.2),'Lamp rim',.92,far)
    rod('Chrome',(-388.,17.,-4.74),(-107.,17.,-4.74),1.43,TRIM,14,far)
    rod('Cable',(-211.,64.,118.),(-12.,16.,39.),.896,WIRE,9,main)
    rod('Rear cable',(.216,-3.41,.527),(3.331,5.695,.567),.001617,'Cable return',9,road)
    section('23   ·   LED 残像   /   Matrix memory')
    ghosts(main);ghosts(far,True)
    for k in [-1.,1.]:
        for j in range(5):
            x=k*(.47+j)*16.-.74
            rod('Housing accent',(x,2.,27.),(x+13.4,2.,27.),.89,TRIM,7,far)
    for i in [-1.,1.]:
        rod('Back-lit screw',(108.+i*4.,-3.1,-22.),(111.+i*4.,-3.1,-21.),1.817,'Solder',8,main)
        rod('Stand glint',(114.,1.,-28.+i*4.),(121.,1.,-26.+i*4.),.716,'Solder',8,main)
    pair(g,0.,0.);pair(far,.114,.01);pair(main,.0,.0)
    fx('主灯   /  Bloom centre','cross_halo',(.0,.0,-41.),p=main,w=.151,h=.237,amount=.447)
    # Projected scan effects stay pinned to their physical supports.
    for z,w,h,j in [(-1.,.091,.115,0),(-421.,.061,.076,1)]:
        fx('脉冲分解  /  Pole '+str(j+1),'cross_delay',(.0,.0,z),p=g,band=j,w=w,h=h,
             amount=[(864,0.),(870,.02),(877,.216),(883,.511),(887,.73),(890,1.)],seed=173+j)
    fx('余影   /   Remote','cross_delay',(0.,.0,-31.),p=far,w=.121,h=.177,band=2,seed=221,
        amount=[(864,.0),(866,.011),(871,.227),(876,.536),(885,.672),(890,.921)])
    fx('挂架   /   Dropout','cross_delay',(2.207,-.369,-.711),p=road,w=.044,h=.093,band=3,seed=663,
        amount=[(864,.0),(867,.03),(880,.146),(886,.491),(890,1.)])
    return main
