"""Specular pick-up along each clevis of the withdrawing press (46).
Each cap rides a different axle. Its old projections briefly remain on
the film, including the oblique glimpses of the rear jaw and upper stop.
"""
from rig import *
from rack_drive import part,mech
from scribe import pen

def east(j):
    body=part(j,'E')
    name=' · E%02d'%j
    hinge=group('退片座'+name,p=body)
    x=3.196+.067*max(0,j-1)+.196*(j>=2)
    advance=.43 if j else .274
    height=advance+.048*min(1,j)-.022*max(0,j-2)
    loc(hinge,(1573,(x-.429,height,.34)),(1582,(x-.369,height-.087,.345)),
        (1585,(x-.129,height,.34)),(1589,(x,height,.37)),
        (1592,(x+.057,height+.173,.338)),(1594,(x+.086,height+.18,.231)),
        (1597,(x+.212,height+.419,-.341)))
    scale(hinge,(1573,1.),(1594,1.),(1597,.005))
    rotate(hinge,(1573,(11.,-27.,-8.)),(1582,(14.,17.,9.)),
        (1585,(4.,21.,4.)),(1589,(-5.,11.,-.133)),(1593,(-18.,4.,-14.)))
    cap=group('镍层斜肩'+name,p=hinge)
    plate('凸轮头'+name,[(-.077,.081),(-.022,.124),(.043,.077),(.337,-.22),
        (.331,-.316),(.154,-.281),(-.062,-.025)],.082,IRON,cap,(0.,0.,0.),(-90.,0.,0.),.011)
    rod('连轴梁'+name,(-.61,.309,-.026),(-.056,.036,-.021),.028,BLACK,12,cap)
    rod('折耳后筋'+name,(-.01,.031,-.012),(.449,-.51,-.041),.019,STEEL,12,cap)
    cyl('凸轮轴'+name,(.01,.02,.041),.048,.073,BLACK,12,cap,b=.004)
    cyl('凸轮销'+name,(.01,.02,.079),.026,.031,STEEL,6,cap,b=.003)
    # Rotating face and three independently reflecting edge cuts.
    def v(u,d=.0):return (.011+.685*u+d,.079-u-.426*d,.091-u*.118)
    lead=.234*j
    def power(k):
        if not j:return [(1578,.0),(1580,.054*k),(1582,.066*k),(1584,.519*k),
           (1586,.81*k),(1588,.916*k),(1589,.781*k),(1591,.983*k),(1593,.743*k),(1595,.0)]
        return [(t+lead,m*k*(.982-j*.084)) for t,m in
           [(1579,.0),(1582,.041),(1584,.436),(1586,.281),(1587,.57),
            (1588,.926),(1589,.897),(1590,.531),(1591,.214),(1593,.033),(1594,.0)]]
    face=[v(-.01,-.032),v(.021,.042),v(.177,.024),
          v(.245,-.014),v(.231,-.033),v(.116,-.048)]
    pen('凸轮背光'+name,cap,face,power(1.111),fill=True,style='lathe',memory=2,
         channel='jaw',fade=.211,loss=.493,falloff=.917)
    pen('凸轮背光 · 外'+name,cap,[v(.144),v(.136,.037),v(.398,.071),v(.369,.044)],
        power(.337),fill=True,style='glint',memory=3,channel='jaw',fade=.248,loss=.625,falloff=.717)
    pen('亮销间断'+name,cap,[[v(-.019,.053),v(.135,.087)],[v(.168,.129),v(.363,.134)],
         [v(.246,.041),v(.276,.035)],[v(.212,-.056),v(.251,-.052)]],power(.687),1.631,
         channel='jaw',memory=2,fade=.177,loss=.517,style='glint')
    pen('折楔前沿'+name,cap,[[v(.01,-.055),v(-.04,-.052),v(-.367,.037)],
        [v(-.053,-.029),v(-.237,.046)],[v(-.174,.065),v(-.386,.118)]],
        power(.576 if not j else .292),1.943,channel='jaw',memory=3,fade=.236,loss=.597,style='lathe')
    if j>0:
        arm=mech('传动销 · E %02d'%j)
        def h(x,b=.0):return (x,-.108-(x-.569)*.392+b,.377-x*.032)
        def beam_power(k):
            q=min(1.,.607+.13*j)*k
            return [(1580,0.),(1582,.031*q),(1586,.062*q),(1589,.149*q),(1591,.183*q),
                 (1593,.143*q),(1595,.0)]
        pen('斜拉筋 · 轴光'+name,arm,[[h(.54,.023),h(.755,.033)],[h(.897,.024),h(1.584,.036)],
             [h(1.817),h(2.573)],[h(.581,-.034),h(2.743,-.01)]],beam_power(.551),1.451,
             channel='jaw',memory=3,fade=.352,loss=.496,style='lathe')
        pen('回锁销 · 边'+name,arm,[h(1.092,.051),h(1.138,.057),h(1.862,.059),h(1.153,.072)],
             beam_power(1.684),fill=True,channel='jaw',memory=3,fade=.327,loss=.638,style='glint')

def west(j):
    slider=group('回程镍簧 · W%02d'%j,p=part(j,'W'))
    lead=j*.18
    gate=[(t+lead,v*(1.-j*.047))for t,v in [(1582,.0),(1584,.147),(1586,.17),
        (1588,.327),(1589,.171),(1590,.119),(1592,.093),(1593,.082),(1594,.0)]]
    scale(slider,(1573,.035),(1584,.65),(1586,1.),(1593,.976),(1596,.011))
    loc(slider,(1581,(-3.743,.031,.266)),(1586,(-3.528,.124,.231)),(1588,(-3.426,.142,.246)),
        (1592,(-3.021,.037,.438)),(1595,(-2.751,.112,.318)))
    rotate(slider,(1578,(.0,9.,4.)),(1586,(3.,-7.,2.)),(1593,(-17.,-3.,-1.)))
    def v(x,h=.0):return (-x,.893*(-x)+h,.009-x*.064)
    for i in [-1,1]:rod('折叠簧',v(-.332,.09*i),v(.817,.09*i),.018,IRON,9,slider)
    rod('端钮',v(.191,-.126),v(.216,.123),.026,BLACK,10,slider)
    pen('折射 · 西侧短划 %d'%j,slider,[[v(.0),v(.048,.04),v(.333,.024),v(.092,.0)],
         [v(.457),v(.501,.017),v(.772,.039),v(.526,-.007)]],gate,fill=True,
         channel='jaw',memory=2,fade=.267,loss=.628,style='lathe',falloff=.738)
    pen('折射 · 西侧外唇 %d'%j,slider,[[v(.008,.074),v(.112,.072)],
        [v(.199,.091),v(.442,.086)],[v(.277,-.047),v(.421,-.036)]],
        gate,1.57,channel='jaw',memory=1,fade=.178,style='lathe')

def build():
    section('62    ·    连轴梁与折射层    /    Return')
    for j in range(6):
        east(j)
        if j<5:west(j)
    stroke()
def stroke():
    """Solve the five diagonal links in the local coordinates of their
    own axle. The outboard joint moves toward the far side before release.
    The witness edges are children of each adjusted link, including all
    its past shutter positions. Distances in the table are lens datums.
    """
    from rack_drive import keypose,spline
    # axle X Y, vertical pitch, visible throw, inclination (dy/dx)
    dials=[
     (1574,1986.,446.,498.,529.,.362),(1578,1491.,437.,372.,484.,.371),
     (1582,1195.,395.,246.,418.,.423),(1584,1141.,397.,214.,398.,.457),
     (1585,1124.,404.,198.,393.,.496),(1586,1107.,398.,181.,382.,.526),
     (1587,1092.,381.,169.,369.,.553),(1588,1093.,364.,153.,352.,.584),
     (1589,1082.,357.,139.,348.,.598),(1590,1074.,344.,132.,341.,.612),
     (1591,1056.,331.,121.,340.,.636),(1592,1051.,320.,113.,333.,.651),
     (1593,1047.,317.,104.,328.,.665),(1594,1043.,315.,99.,317.,.686)]
    toe=V((.569,-.111,.346));tail=V((2.712,-.952,.263));vec=tail-toe
    parts={j:mech('传动销 · E %02d'%j)for j in range(1,6)}
    poses={j:[]for j in parts}
    for t in [*range(1574,1599),1600,1605,1607,1608,1612,1613]:
        atframe(t);cm=G.cam.matrix_world.copy()
        x,y,gap,run,slope=spline(dials,t)
        release=smooth(1593.,1598.,t)
        for j,arm in parts.items():
            shift=j-1
            anchor=arm.parent.matrix_world.copy()
            depth=-(cm.inverted()@anchor.translation).z-.347
            m=anchor.inverted()@cm
            u=x+max(0,shift-1)*2.81+3.18*(j%2==0)
            v=y+shift*gap-1.81*shift*shift
            def joint(px,py,z):
                return m@V(((px-960.)*z/2400.,(433.5-py)*z/2400.,-z))
            a=joint(u,v,depth)
            b=joint(u+run,v+run*slope,depth+.134)
            axis=b-a
            r=vec.rotation_difference(axis)
            k=axis.length/vec.length
            pos=a-r@(toe*k)
            if release>0.:
                pos=pos.lerp(arm.location.copy(),release)
                r=r.slerp(arm.rotation_euler.to_quaternion(),release)
                scale=V((k,k,k)).lerp(arm.scale.copy(),release)
            else:scale=V((k,k,k))
            poses[j].append((t,pos,r,scale))
    for j,arm in parts.items():
        keypose(arm,poses[j])
        holder=group('浮动销衬 · E%02d'%j,p=arm)
        loc(holder,(1576,(.0,.0,.0)),(1593,(.0,.0,.0)),(1596,(.0,.0,-.46)))
        # Taper along the bar rather than contracting the entire plate.
        def v(t,h=.0,z=.0):
            return tuple(toe+vec*t+V((.384*h,h,z)))
        rod('外舌板',v(.0),v(.947),.034,BLACK,14,holder)
        rod('四方头',v(.003),v(.109),.057,IRON,8,holder)
        rod('横销',v(.015,.0,-.114),v(.015,.0,.137),.043,BLACK,12,holder)
        cyl('开口销头',v(.015,.0,.141),.038,.02,STEEL,8,holder,b=.004)
        z=1. if j<4 else .743
        t=[(1578,.0),(1581,.059),(1583,.124),(1584,.451),(1586,.991),
           (1589,.934),(1592,1.),(1593,.824),(1595,.013),(1597,.0)]
        pen('斜拉筋 · 宽肩',holder,[v(-.017,.033),v(.08,.029),v(.088,.012),v(-.004,.013)],
           [(f,a*z*.547)for f,a in t],fill=True,style='lathe',channel='jaw',memory=2,fade=.119,loss=.479)
        pen('斜拉筋 · 动侧',holder,[[v(.042,.049),v(.241,.049),v(.669,.041)],
             [v(.71,.041),v(.916,.041)],[v(.241,-.025),v(.597,-.023)]],
           [(f,a*.137*z)for f,a in t],1.971,style='lathe',channel='jaw',memory=2,fade=.182,loss=.477)
        pen('黑铬 · 吸光槽',holder,[v(.021,-.016),v(.93,-.012),v(.934,.024),v(.041,.028)],
           t,fill=True,channel='dampen',style='glint',memory=1,fade=.123)
