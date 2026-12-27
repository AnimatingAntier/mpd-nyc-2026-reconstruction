"""The closing four-way yoke. Everything here is mesh, curve or rigging.
The front dish, rear lattice and two oblique links of each bay are separate
objects. The cage fans overlap for only part of the return stroke.
"""
from rig import *
from rack_drive import part,pipe,mech,spline,keypose
from rack_fold import refs
from scribe import pen
import rack_mount

# Each row controls the physical centre and apparent radius of the flared
# housings. The small displacement in X is the eccentricity of the mount.
#          NW shell           SW shell             E plane    centre Y
CAGES=[
(1573,-845,-689,762, -768,1647,810, 2484,815),
(1580,-511,-574,817, -471,1453,813, 2134,777),
(1585,-204,-410,757, -187,1310,741, 1931,758),
(1588, -87,-309,689,  -66,1235,678, 1868,754),
(1591, -16,-220,635,   24,1174,610, 1881,714),
(1594,  28,-142,586,   78,1099,558, 1886,657),
(1597,  57, -61,550,  100,1051,505, 1874,601),
(1600,  88, -27,513,  119,1010,471, 1849,571),
(1603, 108,  -5,476,  137, 993,448, 1834,536),
(1605, 103,  -5,466,  142, 982,446, 1827,507),
(1607,  98, -24,458,  144, 968,448, 1818,474),
(1609,  96, -35,455,  134, 945,455, 1814,454),
(1612,  88, -48,449,  122, 918,454, 1802,438),
(1616,  82, -87,456,  106, 913,457, 1805,423),
(1620,  70,-105,474,   92, 924,465, 1810,423),
(1626,  62,-110,493,   84, 931,472, 1817,430),
(1633,  60,-109,494,   83, 929,473, 1813,431),
(1648,  62,-110,491,   80, 929,472, 1815,432),
(1662,  64,-110,491,   84, 928,471, 1814,432),
(1678,  67,-110,490,   86, 927,470, 1811,432)]
HUBS=[
 (1573, 9,920,4.6),(1582,148,908,2.8),(1588,295,820,1.85),
 (1592,372,727,1.55),(1596,449,657,1.42),(1600,488,593,1.25),
 (1603,504,535,1.176),(1605,507,503,1.138),(1607,503,476,1.125),
 (1609,500,456,1.092),(1612,496,440,1.032),(1614,492,434,1.029),
 (1617,490,434,1.011),(1621,498,436,1.022),(1625,504,435,1.017),
 (1632,510,434,1.005),(1645,516,434,.985),(1678,522,434,.962)]
def project(c,d,x,y):
    return c@V(((x-960.)*d/2400.,(433.5-y)*d/2400.,-d))
def optical(o,cases,pose,step=1):
    keys=[]
    for t,(cm,dist) in cases.items():
        if t%step and t not in (1573,1678):continue
        u,v,d,r,sc=pose(t,dist)
        wc=project(cm,d,u,v)
        rot=cm.to_quaternion()@Euler(angles(r)).to_quaternion()
        wp=o.parent.matrix_world if o.parent else Matrix.Identity(4)
        scale=V(v3(sc))
        if o.parent:
            wp=o._rest if hasattr(o,'_rest') else wp
            # Parent carriages translate along the old cam way. Record the
            # final pose relative to the synchronised parent at each sample.
            if o.parent.name.startswith('Axial press'):
                atframe(t);wp=o.parent.matrix_world.copy()
        keys.append((t,wp.inverted()@wc,wp.to_quaternion().inverted()@rot,scale))
    keypose(o,keys)
def dish_pos(t,d,sx,sy):
    x,y,r,x2,y2,r2,ex,ey=spline(CAGES,t)
    if sy<0:x,y,r=x2,y2,r2
    if sx>0:
        y=ey-sy*(r+18.+10.*smooth(1606.,1630.,t))
        x=ex+.93*(r-492.)
        if sy<0:x-=11.
        r*=1.031
    else:
        # On the west the rim clears the edge of the inspection lamps.
        x-=36.*smooth(1585.,1590.,t)*(1.-smooth(1603.,1616.,t))
        if sy>0:y+=50.*smooth(1596.,1604.,t)*(1.-smooth(1606.,1613.,t))
        if sy<0:y+=14.*smooth(1597.,1603.,t)*(1.-smooth(1612.,1616.,t))
    depth=d-(1.07+1.25*(1.-smooth(1599.,1615.,t)))
    spin=sy*sx*spline([(1573,-34.),(1587,-13.5),(1596,-3.2),(1607,3.6),(1618,7.),(1637,11.2),(1678,15.4)],t)[0]
    scale=r*depth/(2400.*4.713)
    return x,y,depth,(sy*2.17,sx*-2.3,spin),scale
def only(o):
    o.visible_shadow=False;o.visible_glossy=False;o.visible_diffuse=False
    return o
def rolled(o,title,r,h,w,m,steps=160):
    return torus(title,(0,0,h),r,w,m,steps,o,s=8)
def shell(cases,lr,ud):
    sx=-1 if lr=='W' else 1;sy=1 if ud=='N' else -1
    name=ud+lr
    section('30    ·    卷边与笼架    /    '+name)
    swivel=mech('Outrigger   /   '+name)
    optical(swivel,cases,lambda t,d:dish_pos(t,d,sx,sy))
    cap=group('碟面 · '+name,p=swivel)
    frame=group('镂空圈架 · '+name,p=swivel)
    # A rolled lip with a small setback. The back truss becomes visible when
    # the collar withdraws. Three independently tunable bands in each shell.
    skin=mat('Ebonised bell '+name,.018,.876,.28,.027,27.,grain=.39)
    path=[(.006,1.072),(.95,1.046),(2.5,.878),(3.42,.623),(3.96,.443),
        (4.181,.297),(4.246,.243),(4.274,.186),(4.321,.109),(4.347,.063),
        (4.351,.016),(4.337,-.053),(4.281,-.1),(4.248,-.12)]
    lathe('Loudspeaker    /    '+name,(0,0,0),path[::-1],skin,208,cap)
    for j,(r,z,w,m) in enumerate([(4.321,.081,.018,IRON),(4.358,.04,.028,BLACK),
                                          (4.367,-.053,.02,BLACK),(4.391,-.095,.018,IRON)]):
        rolled(cap,'包线 %s %02d'%(name,j),r,z,w,m)
    for t in (1574,1584,1595,1605,1612,1615,1618,1622,1626,1639,1677):
        extend=spline([(1573,.32),(1584,.64),(1596,.93),(1605,1.),(1613,.939),(1616,.914),
                   (1619,.56),(1623,.15),(1628,.04),(1678,.0)],t)[0]
        if lr=='E':extend*=.542
        else:extend*=spline([(1573,1.),(1597,.934),(1602,.213),(1605,.149),(1612,.369),(1616,.268),(1622,.061),(1678,.0)],t)[0]
        cap.scale=(1.+.094*extend,1.+.094*extend,1.)
        cap.keyframe_insert(data_path='scale',frame=local(t))
    for k,(r,z,w,m) in enumerate([(4.336,-.16,.022,IRON),(4.419,-.24,.015,BLACK),
                        (4.619,-.411,.019,STEEL),(4.687,-.556,.031,BLACK),(4.707,-.599,.014,IRON)]):
        rolled(frame,'桁圈 %s %02d'%(name,k),r,z,w,m)
    # Work on the relevant half of each annulus, with generous preroll.
    phase=atan2(-sy,-sx)
    def pt(a,r,z):return (r*cos(a),r*sin(a),z)
    for j in range(-24,25):
        a=phase+j*pi/48.;b=a+pi/48.
        rod('斜撑 %s %02d'%(name,j+24),pt(a,4.347,-.168),pt(b,4.697,-.528),.016 if j%4 else .028,BLACK,9,frame)
        rod('支柱 · '+name,pt(a,4.33,-.204),pt(a,4.689,-.543),.015 if j%2 else .025,IRON,9,frame)
        if not j%3:
            rod('反排拉筋',pt(b,4.39,-.2),pt(a,4.626,-.483),.012,STEEL,8,frame)
        if j%6==2:
            rod('六角固定销',pt(a,4.624,-.514),pt(a,4.624,-.347),.041,STEEL,6,frame)
    if lr=='E':
        # Narrow silver wedge, interrupted at its foot by the belt.
        vane=group('楔形镜面 · '+name,p=swivel)
        m=emit('镀镍舌片 · '+name,.0,.224,.219,.94)
        power(m,*[(f,v*(.073 if sy==1 else .037))for f,v in [(1574,0.),(1592,.013),(1598,.163),
                (1603,.416),(1608,1.4),(1619,1.21),(1637,1.5),(1657,1.04),(1667,.17),(1676,.03)]])
        for idx in (0,1,2):
            strip=[];faces=[]
            for i in range(51):
                t=i/50.;w=(sin(pi*t)**1.39)*(.211 if idx==0 else .021)
                ang=pi+sy*(.062+.393*t)
                for sign in (-1,1):strip.append(pt(ang,4.42-.099*idx+sign*w,.395+sign*w*.45))
                k=2*i
                if i:faces.append((k-2,k-1,k+1,k))
            only(mesh('银楔 · '+name,strip,faces,m,p=vane,smooth=True))
        rotate(vane,*[(f,(0.,0.,sy*u))for f,u in [(1575,4.),(1596,-2.),(1607,-.1),(1622,-4.),(1657,-8.1),(1676,-9.3)]])
    fx('遮光碟 · '+name,'iris_hub',p=swivel,bay=name,gauge=4.69,iris_gain=1.)
    return swivel
def build_cases(cases):
    for lr in 'WE':
        for ud in 'NS':shell(cases,lr,ud)

def advance(group,path):
    loc(group,*path)
    from rack_drive import smooth_keys
    smooth_keys(group)
def yoke(cases,lr):
    """Scissor spider. A shorter cam releases these before the two outside webs."""
    sx=-1 if lr=='W' else 1
    section('32    ·    剪叉与导向    /    '+lr)
    center=group('剪叉 · '+lr,p=mech('MOTION     /     machine'))
    def pose(f,d):
        x,y,scale=spline(HUBS,f);mid=refs(f)[3]
        u=x if sx<0 else 2.*mid-x
        depth=d-.938
        r=scale*depth/24.
        return u,y,depth,(.6,-sx*.5,.12),r
    optical(center,cases,pose)
    fx('剪叉销 · '+lr,'yoke_hub',p=center,side=lr)
    hardware=group('导柱 · '+lr,p=center)
    rod('立柱',(-sx*.39,-1.175,.0),(-sx*.39,1.174,.009),.137,BLACK,20,hardware)
    box('滑轨座',(-sx*.22,.0,.044),(.28,1.33,.28),IRON,.042,hardware)
    # Axial sleeve and guides around the knuckle. Both block light physically.
    casting=group('导轨外盖 · '+lr,p=center)
    casting.scale=(sx,1.,1.)
    box('主滑套',(-.468,.02,-.233),(.944,1.67,.487),BLACK,.089,casting)
    for k in range(5):
        box('散热肋',(-.772,(k-2)*.288,.02),(.27,.115,.19),IRON,.018,casting)
    for sy in (1.,-1.):
        part_guide=group('半联轴座',p=casting)
        part_guide.scale=(1.,sy,1.)
        if sx<0:
            scale(part_guide,(1573,(1.,sy,1.)),(1612,(1.,sy,1.)),(1616,(.726,sy*.817,1.)),(1621,(.417,sy*.731,1.)))
        plate('肘关节',[(-.117,.094),(.121,.224),(.239,.584),(1.391,1.619),(1.213,1.932),(-.812,1.497),(-1.256,.787),(-.803,.073)],
              .337,BLACK,part_guide,(0.,0.,-.32),(-90.,0.,0.),.028)
        beam('连接柱',(.182,.582,-.144),(1.178,1.537,-.176),.153,.16,BLACK,.021,part_guide)
        rod('抛光边',(.16,.55,-.06),(1.214,1.559,-.127),.013,ALLOY,9,part_guide)
        pen('齿轮叉口边 · '+lr,part_guide,[[(.06,.042,.32),(.114,.012,.32),(.148,.082,.32)],
                [(-.024,.117,.32),(-.091,.154,.32)],[(.121,.531,.07),(.882,1.283,.06)]],
            [(1603,.0),(1608,.052),(1613,.088),(1618,.191),(1624,.364),(1634,.487),(1653,.247)],1.38,channel='diagonal',style='glint')
        arm=group('半叉 · '+('N' if sy>0 else 'S')+lr,p=center)
        arm.scale=(sx,sy,1.)
        if sx<0:
            off=[(1580,.0),(1597,.0),(1601,.091),(1604,.188),(1607,.193),(1610,.178),(1613,.083),(1615,.0),(1624,.0)]
            loc(arm,*[(f,(.0,-v*(1.31 if sy<0 else .416)+(.0 if f<1615 else (.182 if sy>0 else -.036)),.0))for f,v in off])
            rack_mount.free_shoe(arm,sy)
            rack_mount.jaw(arm,sy)
        for a,b,r,m in [((-.42,.0,-.077),(-1.43,.79,-.29),.084,BLACK),
                        ((-.27,.292,-.233),(-.694,.783,-.364),.111,BLACK),
                        ((-.02,.076,.0),(.07,.076,.0),.137,IRON)]:
            rod('内撑',a,b,r,m,14,arm)
        cyl('支轴帽',(.0,.115,.175),.132,.27,BLACK,20,arm,b=.014)
        cyl('六方销',(.0,.115,.324),.068,.07,STEEL,6,arm,b=.009)
        label=lr+('▴'if sy>0 else '▾')
        rack_mount.fingers(arm,lr,sy)
        guard=group('内侧挡片 · '+label,p=arm)
        guard.location=(0.,0.,-.117)
        scale(guard,(1573,.41),(1599,.67),(1604,1.07),(1608,1.19),(1610,1.158),(1612,1.),(1615,.611),(1619,.171))
        for j in range(2 if sx<0 else 3):
            offset=-.266*j if sy>0 else -.224*j
            rod('内侧剪叉',(.108,.136+offset,-.044),(.369+1.735,1.76+offset,-.213),.031 if not j else .026,BLACK,14,guard)
            rod('挡片铆钉',(.105,.136+offset,.031),(.105,.136+offset,-.147),.048,STEEL,10,guard)
        for k in range(6):
            # Independent shoulder pins slide in the same rail. The bars
            # have a common angle, but their throw and X offset are staggered.
            leaf=group('剪叉叠片 · %s %02d'%(label,k),p=arm)
            shift=sx*.003*k
            parallel=[
             (1573,1.),(1597,1.),(1602,.345),(1606,.142),(1610,.143),
             (1612,.148),(1613,.126 if sy<0 else .091),(1614,.07 if sy<0 else .027),
             (1615,.002),(1618,0.)]
            advance(leaf,[(t,(.017*k*ch,.071+k*ch,-.042*k+.024))for t,ch in parallel])
            scale(leaf,(1573,(1.,1.,1.)),(1606,(1.,1.,1.)),(1612,(1.,1.,1.)),
                 (1615,(1. if not k else .98,1.,1.)))
            rod('半叉闩',(.0,.011,.0),(1.791,1.326,-.147),.0236 if k>0 else .048,BLACK,12,leaf)
            rod('闩把',(-.103,-.045,.0),(.346,.26,-.044),.047 if k>0 else .065,IRON,10,leaf)
            rod('轴承',(.027,.034,-.044),(.024,.037,.037),.067,ALLOY,14,leaf)
            if k==0:
                rod('闩芯',(.631,.489,-.117),(1.573,1.19,-.239),.062,BLACK,14,leaf)
                rod('铰轴',(1.573,1.19,-.362),(1.573,1.19,.14),.194,IRON,16,leaf)
            gain=(1.15 if sx<0 else .151)*(.99 if sy>0 else .891)
            pt=[(1594,.0),(1600,.003),(1604,.026),(1607,.044),(1610,.24),
                 (1612,1.046),(1613,.674 if sy>0 else .878),(1614,.11),(1615,0.)] if k else [
                 (1594,.0),(1600,.018),(1604,.12),(1607,.09),(1611,.375),
                 (1614,1.03),(1618,1.12),(1625,1.166),(1634,1.009),(1654,1.167),(1667,1.068)]
            span=1.327 if not k else [.0,1.042,.939,.82,.664,.436][k]*(1. if sy>0 else .889)
            pen('斜撑亮边 · %s %02d'%(label,k),leaf,[[(.034,.033,.03),(.208,.169,.03),(span,.013+.719*span,-.01)],
               [(-.012,-.01,.024),(.011,.011,.038)],[(.003,-.012,.03),(.052,.055,.04)]],
               [(f,v*gain*(.091+.909*smooth(1606.,1612.,f))*(1. if k else .77+.23*(1.-smooth(1612.,1618.,f)))*(.43 if not k and sy<0 and 1614<=f<=1618 else 1.)) for f,v in pt],1.768 if k else 2.13,channel='diagonal',memory=2,
               fade=.127,loss=.54,style='glint',falloff=.158)
        # Opening in the rear slide is visible before the shafts meet.
        hinge=group('矩形撑 · '+label,p=arm)
        rotate(hinge,(1595,(0,28,0)),(1606,(0,22,0)),(1612,(0,9,0)),(1617,(0,0,0)),(1678,(0,-.6,0)))
        if sx<0:
            loc(hinge,(1573,(.0,.0,.0)),(1611,(.0,.0,.0)),(1616,(.051,.419,.0)),(1621,(.071,.804,.0)))
        post=group('支撑柱收口 · '+label,p=hinge)
        if sx<0:
            scale(post,(1573,1.),(1612,1.),(1616,(1.,.703,1.)),(1621,(1.,.354,1.)))
        rod('支撑柱',(.017,.0,.0),(.18,1.18,-.057),.042,BLACK,14,post)
        beam('扁钢系带',(-.086,.071,-.21),(.831,.951,-.138),.209,.074,BLACK,.009,hinge)
        beam('翼缘',(.928,.594,-.07),(1.74,1.58,-.19),.192,.138,BLACK,.018,hinge)
        rod('拉线',(.249,.441,-.096),(1.49,1.213,-.144),.012,STEEL,9,hinge)
def quarter(cases,lr,ud):
    sx=-1 if lr=='W' else 1
    sy=1 if ud=='N' else -1
    label=ud+lr
    section('34    ·    伸缩横撑    /    '+label)
    support=group('桁片 · '+label,p=mech('MOTION     /     machine'))
    def pose(f,d):
        mid=refs(f)[3]
        # Outboard corner of the return beam. This die keeps printing
        # after the elbow has stopped. Its upper band continues to drift.
        x,y,z,s=spline([
          (1573,-691,-910,2200,4.02),(1588,337,73,1721,1.47),
          (1595,429,110,1131,1.336),(1600,463,132,918,1.25),
          (1604,477,159,872,1.201),(1607,471,169,803,1.167),
          (1610,461,179,745,1.14),(1613,448,189,696,1.104),
          (1616,443,197,661,1.07),(1619,444,204,638,1.05),
          (1622,445,208,622,1.037),(1626,446,216,607,1.017),
          (1634,445,224,595,1.),(1645,448,232,586,.978),
          (1657,451,235,583,.969),(1678,454,239,581,.958)],f)
        u=mid+sx*(mid-x)
        z0=d-.524
        return u,(y if sy>0 else z),z0,(0.,-sx*1.6,0.),s*z0/24.
    optical(support,cases,pose)
    carriage=group('桁片滑轨 · '+label,p=support)
    carriage.scale=(-sx,sy,1.)
    rod('内筒撑',(.021,-.117,-.55),(2.426,.016,-.55),.041,BLACK,14,carriage)
    rod('外筒撑',(.011,-.042,-.052),(2.21,.152,-.05),.036,BLACK,12,carriage)
    pen('桁梁端 · '+label,carriage,[[(-.022,-.056,.09),(.059,-.009,.093),(.123,-.129,.061)],
               [(.038,-.002,.04),(2.21,.152,-.037)],[(.078,-.102,.04),(2.167,.097,-.033)]],
           [(1591,.0),(1603,.024),(1611,.078),(1619,.284),(1626,.297),(1632,.246),(1663,.168)],
           1.53,channel='flange',memory=2,fade=.161,loss=.412,style='glint')
    rod('螺钉脚',(.05,-.012,-.32),(.05,-.012,.064),.079,STEEL,10,carriage)
    if sy>0:
        rack_mount.top(carriage,lr)
    else:
        # Shape of the locking block is deliberately undercut on the inner lug.
        q=[(1.62,-.397),(2.01,.126),(2.44,.139),(2.539,-.441),(2.011,-.771)]
        v=[(x,y,z)for z in (-.42,-.15)for x,y in q]
        mesh('锻钢扣',v,[tuple(range(4,-1,-1)),tuple(range(5,10))]+[(i,(i+1)%5,(i+1)%5+5,i+5)for i in range(5)],BLACK,p=carriage,bevel=.018)
        beam('支柱',(2.401,-.019,-.284),(2.605,-.733,-.318),.103,.107,BLACK,.006,carriage)
        rod('防松螺母',(2.216,.119,-.183),(2.216,.17,-.188),.037,IRON,8,carriage)
    rod('封闭斜拉',(.11,-.06,-.057),(.71,-.834,-.043),.073,BLACK,14,carriage)
    if sy<0 or sx>0:
        rod('内斜拉',(2.818,-.589,-.261),(3.569,.054,-.343),.022,IRON,9,carriage)
    if sy<0:plate('承压挡光唇',[(.138,-.198),(1.312,-.18),(2.035,.069),(2.35,.108),(2.554,-.568),
          (3.098,-.907),(3.525,-.982),(4.914,-.976),(4.914,-1.44),(.689,-1.432)],
          .29,BLACK,carriage,(0.,0.,-.39),(-90.,0.,0.),.034)
    beam('外肘座',(.218,-.351,-.107),(.764,-1.226,-.24),.21,.284,BLACK,.019,carriage)
    for i in range(2 if sy<0 or sx>0 else 0):
        end=3.353+i*.053
        rod('逆向拉杆',(2.829+i*.043,-.644,-.281),(end,.028,-.241),.034,BLACK,10,carriage)
        rod('杆帽',(end-.107,-.133,-.241),(end,.044,-.241),.04,IRON,12,carriage)
    for i in range(5):
        bar=group('桁片副销 · %s %d'%(label,i),p=carriage)
        advance(bar,[(t,(-i*.025*v,-i*.103*v,-i*.048))for t,v in [
             (1573,2.),(1604,1.6),(1612,1.),(1615,.78),(1618,.16),(1620,.0)]])
        if sx<0 and sy>0:bar.scale=(.001,.001,.001)
        rod('限位条',(3.112,-.345,-.251),(3.46,.008,-.243),.018,IRON,10,bar)
        pen('限位反光 · '+label,bar,[[(3.254,-.206,-.207),(3.472,.026,-.211)]],
            [(1601,0.),(1610,.041),(1615,.109 if i else .246),(1618,.073 if i else .294),
             (1620,0. if i else .342),(1640,0. if i else .389)],1.45,channel='flange',memory=3,fade=.316,loss=.51,style='glint')
    gain=(.711 if sx<0 else .462)*(.78 if sy>0 else .94)
    pen('小钩 · '+label,carriage,[[(3.164,-.284,-.014),(3.681,.147,-.01)],[(3.675,.191,-.013),(3.84,.298,-.016)],
                [(3.711,.116,-.012),(3.883,.233,-.016)]],
        [(1602,.0),(1612,.051),(1617,.211),(1623,.297),(1628,.23),(1656,.168)],
        1.29,channel='diagonal',memory=3,fade=.39,loss=.54,style='glint')
    for k in range(6):
        strip=group('滑轨叠片 · %s %02d'%(label,k),p=carriage)
        # Closed pitch is zero, so the secondary catches fall behind the
        # face of the leading bar. The blades do not fall through the gate.
        width=[(1573,.49),(1595,.221),(1604,.191),(1610,.151),
           (1613,.115),(1615,.087),(1616,.076),(1617,.061),(1618,.039),(1619,.016),(1620,.0)]
        advance(strip,[(t,(k*dy*.19,-k*dy,-k*.093))for t,dy in width])
        rod('横撑',(.025,.0,.0),(2.139,.156,.0),.012 if k>0 else .027,IRON,12,strip)
        if k==0:
            rod('横撑 · 回杆',(.081,-.19,-.04),(2.141,.119,.0),.022,STEEL,12,strip)
            rod('接筒',(.0,-.14,-.102),(.186,-.117,-.025),.053,IRON,10,strip)
        cu=[(.045,.017,.03),(2.022,.165,.03)]
        shape=[cu] if k else [cu,[(.13,-.18,.04),(2.178,.126,.04)]]
        kt=[(1591,.0),(1596,.013),(1606,.039),(1610,.123),(1613,.36),(1615,.431),
                (1616,.333),(1617,.212),(1618,.097),(1619,.005),(1620,.0)] if k else [
                (1589,.0),(1596,.091),(1607,.104),(1616,.351),(1623,.436),
                (1629,.277),(1641,.272),(1666,.233)]
        pen('叠片银边 · %s %02d'%(label,k),strip,shape,[(f,a*gain) for f,a in kt],
           1.32 if k else 1.69,channel='flange',memory=3,fade=.217,loss=.43,style='glint')
def mechanism(cases):
    build_cases(cases)
    rack_mount.stud(cases)
    import rack_foils
    rack_foils.build(cases)
    for side in 'WE':
        yoke(cases,side)
        for end in 'NS':quarter(cases,side,end)
