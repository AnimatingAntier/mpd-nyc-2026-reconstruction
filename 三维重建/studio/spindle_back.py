"""35 – 36. Counter-rotating unlit lamp bank and receding sign standards.
The two tracks pass behind the bright helix and into the flash cut.
"""
from street_forge import *
import street_silver as silver
import spindle_metal as metalwork
import spindle_path as path
import street_glass
from spindle_metal import frames,EDGE0,PAPER,SHADE,GRIP,CAST,BAR,VANE,TIP
# Separate orbital measurements from the power-off side.
RAIL=[
[(1144,1324,-6,-3),(1149,1402,-87,-24),(1155,1459,-132,-42),(1165,1494,-194,-54),(1181,1469,-241,-74)],
[(1144,1407,34,-2),(1149,1481,4,-11),(1155,1512,-22,-32),(1162,1549,-61,-46),(1171,1584,-113,-52),(1181,1570,-183,-67)],
[(1144,1416,279,7),(1146,1476,253,8),(1149,1513,218,-1),(1152,1527,195,-12),(1155,1543,162,-18),(1158,1546,137,-23),(1166,1545,86,-33),(1173,1541,50,-47),(1181,1526,9,-56)],
[(1144,1494,257,2),(1146,1542,246,1),(1149,1585,235,-3),(1152,1600,223,-14),(1155,1613,202,-23),(1158,1621,176,-28),(1166,1615,147,-39),(1173,1613,116,-49),(1181,1598,81,-62)],
[(1144,1467,404,15),(1149,1531,381,9),(1152,1561,379,5),(1155,1587,362,2),(1158,1607,337,-3),(1166,1621,308,-10),(1173,1629,274,-22),(1181,1627,230,-34)],
[(1144,1530,497,9),(1149,1617,422,5),(1152,1629,424,.0),(1155,1642,420,-4),(1158,1657,410,-9),(1166,1661,399,-19),(1173,1667,370,-27),(1181,1669,327,-38)],
[(1144,1484,552,31),(1149,1529,544,27),(1152,1558,546,23),(1155,1574,554,19),(1158,1594,556,11),(1166,1617,533,2),(1173,1630,510,-7),(1181,1644,474,-18)],
[(1144,1467,673,21),(1149,1567,593,15),(1152,1591,616,12),(1155,1608,631,9),(1158,1611,631,6),(1166,1622,623,-3),(1173,1644,608,-11),(1181,1653,579,-24)],
[(1144,1469,746,46),(1150,1478,732,39),(1155,1511,747,33),(1166,1541,791,21),(1181,1565,804,3)],
[(1144,1398,853,31),(1150,1457,812,22),(1155,1462,851,20),(1166,1486,866,6),(1181,1515,938,-6)]]
FAR=[
[(1144,1511,218,65.),(1149,1443,279,68.),(1155,1399,397,72.5),(1162,1413,402,72.1),(1172,1431,401,71.2),(1181,1448,394,70.6)],
[(1144,1538,375,83.),(1149,1448,467,88.),(1155,1393,524,89.),(1162,1399,536,89.4),(1172,1407,551,90.),(1181,1419,572,90.8)],
[(1144,1443,419,94.),(1149,1334,441,95.),(1155,1281,458,93.),(1162,1285,475,92.),(1172,1291,494,92.),(1181,1296,527,91.4)]]
def planar(f,x,y,d):
    x0,y0,s,a=path.camera_pose(min(f,1181))
    z=complex(x-x0,y-y0)/s*path.station(-a,1.,0.)
    k=(1.+d/path.DISTANCE)/path.UNITS
    return V((z.real*k,d,-z.imag*k))
def rear_arm(j,keys,p):
    name='回廊 %02d'%(j+1)
    h=Bracket(name,p,r=.0133,detail=True,squeeze=.971)
    h.host['bank']=j//2+1
    pedestal=alloy_beam('暗面支柱',h.host,BAR,N=10)
    q=group('固定盖',p=h.base,sz=.083)
    box('绝缘头',(0.,.0,.0),(.14,.136,.251),LUG,.026,q)
    shell=[];glass=[];energy=[];arm=[];bodies=[]
    for f in frames():
        t=min(1181,path.clock(f))
        x,y,angle=(val(keys,t,i)for i in [1,2,3])
        _,_,zoom,roll=path.camera_pose(t)
        d=3.769+.143*j
        size=(39.+3.7*cos(j*.719))*((1.+d/path.DISTANCE)/path.UNITS)/zoom/.421
        tip=planar(t,x,y,d)
        # Tips leave the rotating upright in pairs on different depth planes.
        flank=.0 if j%2==0 else 22.
        sx=x-val([(1144,277.),(1157,293.),(1181,287.)],t)+flank
        sy=y-206.*sin(rad(angle))+31.*sin(rad(angle+44.))+4.
        base=planar(t,sx,sy,d+1.957)
        root=planar(t,963.,427.,d+3.163)
        # While the rack is being fed out, the chrome neck takes on
        # the local pitch of its lamp. Only the buried end turns back.
        co=1.-smooth(1181.,1185.,f)
        bend=29.+43.*sin(rad(angle+44.))
        stem=mix(bend,53.*sin(rad(angle))+12.*sin(rad(angle+44.)),co)
        ctrl=planar(t,sx+89.+co*10.,sy+stem,d+1.449)
        sweep=.342*(tip-base).length
        h.pose(f,base,ctrl,tip,basis_x(angle-roll,24.+16.*sin(.871*j),-15.),size,sweep,width=1.087/zoom)
        curve_pose(pedestal,root,base,f,.0661)
        rise=val([(1144,.29),(1148,.847),(1152,1.),(1168,1.),(1181,1.)],t)
        y0=smooth(679.,196.,y)
        fall=smooth(1147.,1152.,t) if j>=4 else .97
        power=(.011+y0*.871)*rise*fall
        # Broad strip bank on the outside catches the bowls first. The
        # moving gap near the end shields the last two housings.
        drift=(1.-smooth(1181.,1185.,f))*smooth(1145.,1152.,t)
        wing=smooth(8.,5.,j)
        bank=drift*(.137+.863*wing)
        crest=math.exp(-((t-1150.6)/2.31)**2)
        fade=1.-.743*smooth(6.9,8.1,j)
        q=(power+.031*bank+(.317*crest if 2<=j<=5 else .0))*fade
        q*=1.-.143*math.exp(-((t-1155.)/4.216)**2)
        if j==4:q*=.87+.287*math.exp(-((t-1155.)/4.)**2)
        if j==5:q*=1.+.39*math.exp(-((t-1155.)/3.)**2)
        if j==6:q*=.43+.66*smooth(1152.,1173.,t)
        if j==7:q*=1.291
        edge=1.413*q+.191*smooth(711.,92.,y)
        shell.append((f,.009+edge*(1.+bank*1.062)))
        energy.append((f,.026+q*(.631+bank*.621)))
        glass.append((f,.083+(1.711+bank*1.379)*q))
        arm.append((f,.005+q*(1.063+4.31*bank)))
        bodies.append((f,.003+power*.0131))
    street_glass.shape(h)
    window=ball('反射点',(.126,.013,-.153),.0259,EDGE0,14,h.shade)
    silver.response(window,[(f,.001+(1.-smooth(7.,8.,j))*4.791*smooth(1148.,1152.,path.clock(f)))for f,_ in energy])
    h.lamp(energy)
    silver.accent(h.shade,'Rib',GRIP,[(f,.067+g*.706)for f,g in glass])
    silver.response(pedestal,bodies)
    silver.accent(h.shade,'Shell',SHADE,shell)
    for part in ('Drain','Latch','Shoulder','Fastener','Neck'):
        silver.accent(h.shade,part,SHADE,[(f,g*.911) for f,g in shell])
    silver.accent(h.shade,'Retaining lip',GRIP,[(f,.467*g)for f,g in glass])
    silver.response(silver.assign(h.coupling,GRIP),glass)
    silver.response(silver.assign(h.tube,metalwork.RETURN),arm)
def second_street(j,keys,p):
    name='外街 %02d'%(j+1)
    root=group(name,p=p,sz=.156)
    # Behind this axis the columns are seen from the back.
    post(root,True)
    q=group('路口标牌',(.0,-.092,2.871),p=root,sz=.111)
    sg=sign('单行标',(-.14,.0,.0),.891,.214,'ONE WAY',q,0.,mode='oneway',tag=False)
    sg2=sign('街牌',(.316,-.013,.32),1.172,.23,'GREENE ST',q,4.,tag=False)
    if j!=1:
        br=group('行人信号牌',(.0,-.091,4.01),p=root,sz=.117)
        box('方板',(0,0,0),(.51,.037,.713),MASK,.019,br)
        rim('压边',(0,-.027,0),.467,.667,.019,.009,EDGE0,br,N=4)
        type3('告示','WALK\nWITH\nSIGNAL',(0,-.033,.0),.143,PAPER,'FiraSans-Bold',br,stretch=.886,depth=.001)
        for ob in br.children:
            if ob.name.startswith(('压边','告示')):silver.response(ob,.231)
    for o in (sg,sg2):
        for txt in ('Lip','Street name','Direction'):silver.accent(o,txt,PAPER,[(1144,.031),(1151,.089),(1156,.411),(1177,.446),(1185,.251)])
    for txt,v in [('Foot',.168),('Tapered pole',.194),('Lid',.221),('Collar',.143)]:
        silver.accent(root,txt,GRIP,[(1144,.041),(1153,.073),(1166,v*1.49),(1179,v*1.44),(1185,v*.81)])
    for f in frames():
        t=min(1181,path.clock(f))
        x,y,a=(val(keys,t,i)for i in (1,2,3))
        d=6.681+2.49*j
        base=planar(t,x,y,d)
        length=383.+49.*cos(j*.419)+73.*(1.-path.travel(j,t))
        tip=planar(t,x+cos(rad(a))*length,y+sin(rad(a))*length,d+.651)
        scale0=(tip-base).length/4.77
        mount(root,base,tip,unit(a-path.camera_pose(t)[3]+90.),f,(scale0*.784,scale0*.778,scale0))
        rotate(q,(f,(.0,-4.6,12.+j*36.7)))

# Position of the backs of two rings of recessed reflectors. The inner row
# describes a ~20-degree interval and trails the movement of the near row.
REFLECTIONS=[
(1144,938.,429.,383.,176.9),(1151,935.,418.,408.,187.2),
(1156,932.,409.,417.,198.6),(1163,944.,406.,438.,205.6),
(1168,958.,400.,468.,207.6),(1172,956.,400.,476.,209.1),
(1176,956.,399.,485.,210.),(1181,959.5,398.3,503.8,210.44)]
SPARK=[
(1144,.0001),(1153,.0021),(1158,.031),(1162,.092),(1165,.185),
(1167,.551),(1169,2.91),(1171,5.31),(1175,9.11),(1181,13.61)]
def reflector(row,j,p):
    anchor=group('反光座  %s %02d'%('外' if row else '内',j),p=p,sz=.081)
    rail=alloy_beam('反射支臂',p,BAR,N=7);silver.response(rail,.0027)
    body=lathe('细纹反射杯',(.0,.001,.0),[(.063,-.096),(.107,-.073),(.144,-.027),(.143,.077),(.113,.111),(.081,.113)],CAST,14,anchor,(90,0,0))
    silver.response(body,.0061)
    glint=torus('切角镍边',(.0,-.079,.0),.117,.0137,GRIP,19,anchor,(90,0,0),s=4)
    fold=plate('侧反射片',[(-.301,.042),(-.159,.061),(.021,.048),(-.171,-.013)],.017,GRIP,anchor,pos=(.0,.031,.0),b=.003)
    bulb=ball('钨丝反射',(.0,-.101,.0),.095,EDGE0,17,anchor)
    bulb.scale=(.89,.71,1.31)
    ring=[];lens=[];rim0=[]
    for f in frames():
        t=min(1181,path.clock(f))
        x,y,r,phase=(val(REFLECTIONS,t,k)for k in (1,2,3,4))
        angle=phase-20.18*j-(2.71 if row else 0.)
        d=7.238+row*1.49+.33*sin(j*.763)
        r+=153.31*row
        dot=path.station(angle,r,0.)
        base=planar(t,x+.649*dot.real,y+.649*dot.imag,d+1.038)
        pivot=planar(t,x+dot.real,y+dot.imag,d)
        curve_pose(rail,base,pivot,f,.0111)
        loc(anchor,(f,pivot))
        world=path.camera_pose(t)[3]
        rotate(anchor,(f,(13.+11.*sin(2.17*j),angle-world-183.,16.*cos(1.16*j))))
        scale(anchor,(f,(.85+.097*sin(.84*j))/path.camera_pose(t)[2]))
        # Opal window grows bright after the small catch on its rim.
        kick=val(SPARK,t-.517*cos(j*.73))
        if row and j>=3:kick*=.029
        if not row and j>5:kick*=.257 if j<7 else .0069
        ring.append((f,.014+.087*smooth(1160.,1167.,t)+.041*cos(j*1.61)**2))
        lens.append((f,.0013+kick*(.781+.23*sin(j*.411))))
        rim0.append((f,.029+.241*smooth(1161.,1179.,t)))
    silver.response(glint,ring);silver.response(bulb,lens);silver.response(fold,rim0)
def sparks(p):
    section('33    ·    双层反光杯')
    for row in range(2):
        shelf=group('反射环  /  %02d'%(row+1),p=p,sz=.143)
        for j in range(-2,14 if not row else 5):reflector(row,j,shelf)
def build(p):
    sparks(p)
    section('31    ·    暗侧的回旋灯')
    bank=group('反转机构  /  玻璃余辉',p=p)
    for j,keys in enumerate(RAIL):rear_arm(j,keys,bank)
    section('32    ·    后排指示牌')
    posts=group('暗侧路标',p=p)
    for j,seq in enumerate(FAR):second_street(j,seq,posts)
    section('34    ·    金属反光点')
    # Shallow bent tabs catch the two strip sources independently of the bulbs.
    platewheel=group('金属簧片',p=p,sz=.091)
    for j in range(54):
        a=rad(20.17*j+3.91)
        r= (258.5 if j<18 else 325.13 if j<36 else 196.71)+24.*sin(.84*j)
        y=(.051 if j>=36 else 1.817)+.41*cos(j*3.73)
        k=(1.+y/path.DISTANCE)/path.UNITS
        foot=group('簧片座  %02d'%j,(r*k*cos(a),y,-r*k*sin(a)),(7.41,j*20.17+3.91,3.4*j),p=platewheel,sz=.021)
        face=plate('亮片',[(-.21,-.067),(.073,-.077),(.24,.043),(-.096,.091)],.017,CAST,foot,b=.005)
        silver.response(face,.043+.121*cos(.731*j)**2)
        lip=rod('折边',(-.137,-.017,.073),(.21,-.017,.031),.014,EDGE0,8,foot)
        glint=box('快拆销',(-.074,-.013,-.036),(.078,.044,.059),EDGE0,.003,foot)
        spec=[(f,.017+9.831*max(0.,cos(7.318*j+.206*(path.clock(f)-1144.)))**3)for f in frames()]
        silver.response(lip,[(f,g*.777)for f,g in spec]);silver.response(glint,spec)
