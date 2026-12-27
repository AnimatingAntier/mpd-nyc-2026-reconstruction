"""46 • Glints and the two-stage mechanical survey exposure.
Names in the outliner correspond to individual strokes or ruled families.
"""
from rig import *
from rack_drive import part,mech,spline,keypose
from scribe import pen,pin

def pulse(f,a=1.):return [(f-1,0.),(f,a),(f+1,0.)]
def lip(j):
    # A reflection enters at the apex of each rolled lip. The triangular
    # beam shortens as the pole clears the return slot. The axle keeps moving.
    p=part(j,'W')
    tilt=group('镀层 · 入射角 %02d'%j,p=p)
    rotate(tilt,(1576,(25.,0.,0.)),(1593,(14.,0.,0.)))
    pivot=group('镀层 · 光带 %02d'%j,pos=(-.037,.585,0.),p=tilt)
    phase=(0.,0.,.15,.37,.76)[j]
    gain=(.934,.993,.813,.482,.25)[j]
    keys=[(t+phase,a*gain) for t,a in [(1575,.0),(1576,.205),(1577,.654),(1578,.976),(1579,1.03),(1582,1.04),(1583,1.01),(1584,.029),(1585,0.)]]
    label='W%02d · '%j
    pen(label+'亮帽',pivot,[(-.043,.002,0),(.043,.002,0),(.042,-.032,0),(-.042,-.034,0)],
        keys,fill=True,style='glint',memory=4,fade=.219,loss=.742)
    slash=group(label+'扫过镜面',p=pivot,pos=(0,-.047,0))
    scale(slash,*[(f+phase,(w,h,1.)) for f,w,h in
          [(1576,.62,.004),(1577,.967,.012),(1578,1.03,.159),(1579,1.,.411),(1580,1.,.725),
           (1581,1.,.892),(1582,1.,.95),(1583,1.,1.01),(1584,.322,.83),(1586,.104,.51)]])
    pen(label+'三角镜光',slash,[(-.044,0.,0.),(.043,0.,0.),(.052,-.397,.005),(-.029,-.074,.006)],
        [(t,a*(.221+.831*smooth(1577,1580,t))) for t,a in keys],fill=True,style='glint',
        memory=3,fade=.191,loss=.641,falloff=.397)
    pen(label+'镀层余光',pivot,[(.038,-.124,0.),(.055,-.342,0.),(.077,-.443,.01),(.074,-.273,0.)],
        [(1582,.0),(1583,.413),(1584,1.),(1585,.933),(1586,.629),(1587,.085),(1588,.018),(1589,.0)],
        fill=True,style='lathe',memory=2,fade=.195,loss=.64,falloff=.164)
    pen(label+'套颈',pivot,[[(-.089,-.248,.0),(-.412,-.29,.023)],[(-.452,-.283,.021),(-.448,-.32,.03)]],
        [(1577,.03),(1578,.265),(1580,.783),(1582,.522),(1585,.323),(1586,.08),(1588,.0)],
        1.48,memory=2,fade=.162,loss=.67)
    # The long reflection of the rail is broken by the catch.
    pen(label+'上沿',p,[[(-.438,.215,.149),(-1.667,.167 if j else .336,.107),(-2.31,.146 if j else .36,.111)]],
        [(1576,.035),(1578,.119),(1580,.162),(1581,.137),(1582,.146),(1585,.115),(1589,.07),(1593,.0)],.861,style='glint')

def struts():
    for j in range(8):
        p=part(j,'E')
        if j<=3:
            n=j%2
            pen('E%02d · 法兰反光'%j,p,[(.006,-.049,.08),(.012,-.297,.021),(.028,-.408,.02),(.025,-.184,.085)],
                [(1575,.217),(1576,.352 if j==1 else .098),(1579,.288 if n else .113),(1582,.427 if n else .182),
                 (1584,.469 if n else .216),(1586,.217),(1587,.109),(1589,.0)],
                fill=True,style='glint',memory=1,fade=.126)
        pen('E%02d · 流线'%j,p,[[(.617,-.201,.208),(2.36,-.208,.213),(3.02,-.227,.189)]],
            [(1576,.01),(1579,.022),(1582,.171),(1584,.316),(1586,.251),(1588,.183),(1591,.095),(1593,.0)],1.18)
        if j<1:continue
        lag=max(0,j-2)*.315
        p=mech('传动销 · W %02d'%j)
        amp=1.-.043*j
        pt=[(t+lag,a*amp) for t,a in [(1581,.0),(1582,.041),(1583,.51),(1585,.753),(1587,.923),(1590,.907),(1592,.731),(1593,.546),(1594,.0)]]
        def ray(x,g=0):return (-x,-.11-(x-.565)*.396+g,.345-.035*x)
        pen('W%02d · 轴销跃点'%j,p,[[ray(.558),ray(.692)],[ray(.699,.053),ray(1.235,.053)]],pt,1.86,memory=2,fade=.126)
        pen('W%02d · 斜向细痕'%j,p,[[ray(.624,.087),ray(1.781,.087)],[ray(.898,-.058),ray(2.182,-.058)]],
            [(t,a*.474) for t,a in pt],.74,memory=1,fade=.185)
        pen('E%02d · 回程销'%j,mech('传动销 · E %02d'%j),[[(.524,-.029,.33),(.508,-.082,.347),(.673,-.144,.328)]],
            [(t,min(1.02,a*1.07)) for t,a in pt],1.78,memory=2,fade=.12)
    # As the damper winds, three identical narrow spring glints rotate
    # through the specular angle. Key the mechanical rocker, not the endpoints.
    for j in range(3):
        p=part(j,'W')
        spring=group('弹簧支点 · %d'%j,p=p)
        poses=[]
        for t in range(1574,1585):
            atframe(t);cm=G.cam.matrix_world.copy()
            x,y,dx,dy,angle=spline([
              (1574,-102,192,115.,578.,-14.),(1576,237,393,94.,466.,-5.),
              (1577,369,487,85.,403.,-.9),(1578,474,524,79.,354.,4.9),
              (1579,548,551,69.,330.,7.),(1580,601,570,57.,302.,10.1),
              (1581,653,590,47.,284.,14.),(1584,753,642,34.,217.,16.)],t)
            x+=dx*(j-1);y+=dy*(j-1)
            d=-(cm.inverted()@p.matrix_world.translation).z-.36
            v=p.matrix_world.inverted()@(cm@V(((x-960.)*d/2400.,(433.5-y)*d/2400.,-d)))
            r=p.matrix_world.to_quaternion().inverted()@cm.to_quaternion()@Euler((0.,0.,rad(-angle))).to_quaternion()
            poses.append((t,v,r,(1.,1.,1.)))
        keypose(spring,poses)
        pen('掠光 · 开场拉杆 %d'%j,spring,[(-1.826,0.,-.031),(-.098,0.,0.)],
            [(1575,.12),(1576,.333),(1577,.574),(1578,.57),(1579,.372),(1580,.157),(1581,.09),(1582,.01),(1583,.0)],2.614,
            memory=1,fade=.077)
        pen('掠光 · 接头 %d'%j,spring,[(-.058,0.,0.),(.066,0.,0.)],
            [(1575,.233),(1576,.771),(1579,.87),(1580,.78),(1581,.431),(1582,.0)],2.013,memory=1,fade=.099)

def drafting():
    # The survey line jumps the gap three times before the right coupling
    # is fully struck. Frozen afterimages are in film space, never dragged
    # along with the new position of the carriage.
    p=part(1,'E')
    for f,x0,y0,x1,y1,a in [(1582,802,485,1144,395,.901),(1583,802,485,1111,398,.965),(1584,802,485,1087,400,.908)]:
        pen('对准线 · %d'%f,p,pin(p,f)([[(x0,y0,-.17),(x1,y1,.03)]]),pulse(f,a),1.741,
            memory=4,fade=.259,loss=.731)
    section('62    ·    右舷轮廓测绘    /    Registration')
    q=part(0,'E');w=pin(q,1585)
    def contour(key,paths,k=1.636,a=1.003):
        return pen('E00 · '+key,q,w(paths),pulse(1585,a),k,memory=4,style='plot',fade=.29,loss=.725)
    contour('双法兰',[[(1034,55),(1035,285)],[(1048,55),(1049,150)],[(1049,189),(1049,284)]])
    contour('装配锥口',[[(1055,103),(1055,113),(1101,126)],[(1050,122),(1104,120),(1111,141)],
                      [(1056,142),(1056,221),(1059,232),(1102,217)],[(1061,156),(1061,179)],[(1061,189),(1061,208)]],1.76)
    contour('套颈刻度',[[(1102+d,115),(1103+d,221)] for d in [0,5,12]],2.316)
    contour('横梁上边',[[(1102,121),(1451,124,.024),(1492,124)],[(1116,127),(1146,129)],
                    [(1281,119),(1295,83)],[(1326,73),(1327,119)],[(1332,73),(1333,118)],
                    [(1333,84),(1386,118)],[(1352,101),(1494,89,.03)]],1.904)
    contour('横梁下缘',[[(1116,217),(1392,215)],[(1120,197),(1396,198)],[(1130,412),(1432,412)]],1.21,.47)
    contour('叉臂',[[(1368,201),(1412,272),(1431,264),(1404,186)],[(1403,198),(1415,266),(1425,271)],
                 [(1410,245),(1450,245)],[(1452,184),(1457,291)],[(1461,246),(1462,289)],
                 [(1469,206),(1502,192)],[(1464,263),(1503,196)],[(1480,185),(1489,218),(1495,251)]],1.89)
    contour('耳轴',[[(1459,247),(1467,243),(1476,248)],[(1465,258),(1471,257),(1475,264),(1476,285),(1470,291),(1464,291)],
                 [(1465,284),(1471,281),(1472,272)],[(1414,252),(1425,258),(1429,265)]],1.61)
    contour('斜拉杆',[[(1109,218),(1131,418),(1156,428)],[(1139,410),(1148,405),(1158,409),(1151,415),(1158,419)],
                  [(1149,397),(1153,393),(1163,402)],[(1164,409),(1497,252,.12)]],2.026)
    # Expose the ribs only after the surface contour has fired.
    v=pin(q,1586)
    pen('E00 · 锥肋',q,v([[(1037,y),(1082+o,y+delta)] for y,o,delta in
         [(119,1,11),(123,-4,10),(139,2,9),(143,-1,10),(162,-2,2),(169,-6,1),(191,2,-4),(218,2,-8),(236,2,-12)]]),
         pulse(1586,1.182),1.84,memory=4,fade=.302,loss=.72)
    pen('E00 · 卡环',q,v([[(1442+4*cos(i*pi/6),265+3*sin(i*pi/6)) for i in range(13)],
        [(1411,262),(1416,265)],[(1475,244),(1486,226)],[(1496,214),(1505,203)]]),pulse(1586,1.04),2.15,memory=3)
    pen('E00 · 回扫',q,v([[(849,210,-.12),(1019,214)]]),pulse(1586,1.193),1.9,memory=4,fade=.322,loss=.703)
def lights():
    section('61    ·    轴缘反光    /    Nickel')
    for j in range(5):lip(j)
    struts()
    hardware()
    rebates()
    reflectors()
    drafting()
    import rack_clevis
    rack_clevis.build()
    import rack_train
    rack_train.build()

def rebates():
    # The moving light is reflected first in the flange, then in the
    # long turning shaft. Three narrow serrations cut across the highlight.
    for j in range(6):
        p=part(j,'E')
        scale=(.77,1.,.761,.573,.44,.26)[j];lead=.235*max(0,j-1)
        times=[(f+lead,g*scale) for f,g in [(1576,.2),(1577,.257),(1578,.348),(1580,.333),(1582,.264),(1584,.216),(1587,.108),(1592,.062),(1594,.0)]]
        def v(x,h=0.):return (x,h+.044*x,.253-.013*x)
        pen('车刀口 · E%02d'%j,p,[[v(.147,.031),v(.153,-.014),v(.166,-.086),v(.174,-.06),v(.156,.04)],
             [v(.246,.034),v(.391,.023),v(.369,.009),v(.246,.014)],
             [v(.411,.029),v(.672,.016),v(.47,-.002)],
             [v(.697,.017),v(2.393,.0),v(1.22,-.012),v(.697,.001)]],
            times,fill=True,style='glint',memory=2,fade=.158,loss=.5)
        pen('切纹 · E%02d'%j,p,[[v(x,.022),v(x,-.049)] for x in (.511,.533,.572,.629)]+
            [[v(.219,-.021),v(.376,-.024)],[v(.84,-.072),v(2.44,-.101)]],
            [(t,g*.529)for t,g in times],1.344,memory=1,fade=.1)
        # Rotating brackets flash in sequence as they catch the side light.
        profile=[(2.259,.191,.325),(2.374,.409,.317),(2.433,.394,.305),(2.36,.324,.318)]
        pen('转座闪光 · E%02d'%j,p,profile,
          [(t+lead,g*scale) for t,g in [(1579,0.),(1581,.17),(1582,.646),(1583,.386),(1584,.075),(1585,.0)]],
          fill=True,style='glint',channel='rim',memory=1,fade=.35)

def reflectors():
    """A pair of chromed return shoes just below each cross head. The
    leaf on the far side gets light before the one under the near valve."""
    for j in range(2,8):
        for lr in 'WE':
            sx=1 if lr=='E' else -1
            p=part(j,lr)
            pivot=group('侧返光 · %s%02d'%(lr,j),p=p)
            rotate(pivot,(1581,(64.,-4.*sx,2.)),(1587,(41.,-4.*sx,3.)),
                   (1590,(-2.,3.*sx,0.)),(1594,(-74.,6.*sx,-3.)))
            loc(pivot,(1583,(0.,.246,.0)),(1587,(0.,.168,0.)),(1589,(0.,.132,0.)),
                     (1591,(0.,.038,0.)),(1594,(0.,-.118,.0)))
            m=.945 if lr=='E' else .784
            if j==2:m*=.551
            d=(.179 if lr=='W' else 0.)+.11*(j-2)
            e=[(f+d,g*m)for f,g in [(1585,.0),(1586,.019),(1588,.163),
                (1590,.273),(1591,.174),(1592,.084),(1593,.052),(1594,.0)]]
            def r(u,y,z=0.):return (sx*u,y,z)
            plate=[r(.594,.007,.251),r(1.53,.054,.226),r(1.732,-.108,.236),
                r(1.424,-.239,.244),r(.686,-.197,.26),r(.592,-.19,.26)]
            pen('叶片光 · %s%02d'%(lr,j),pivot,plate,e,fill=True,channel='return',
                style='glint',memory=2,fade=.284,loss=.64,falloff=.507)
            pen('镀铬钢片 · %s%02d'%(lr,j),pivot,[[r(.415,0.,.26),r(.592,.008,.26),r(1.246,.041,.262)],
                [r(1.369,.053,.235),r(1.536,.051,.202),r(1.631,-.021,.229)]],[(t,x*1.22) for t,x in e],
                1.139,style='glint',memory=1,fade=.211)
            # A thin shoulder to each side of the main slot, interrupted
            # by the transverse keyway. The pitch varies with the carriage.
            for n in range(2):
                edge=[r(.058+n*.149,-.018,.384),r(.074+n*.146,-.12,.374),
                     r(.099+n*.146,-.098,.352),r(.077+n*.148,-.036,.376)]
                pen('滑销 · %s%02d/%d'%(lr,j,n),p,edge,
                    [(t,.671*x*(.95-.26*n)) for t,x in e],fill=True,style='glint',memory=2,fade=.24)
    for j in range(1,7):
        p=part(j,'W');lead=j*.31
        pen('传动筋 · W%02d'%j,p,[[(-.327,.188,.209),(-.497,.151,.254),(-.841,.165,.276)],
           [(-.087,.218,.194),(-.224,.201,.193)]],
            [(t+lead,g)for t,g in [(1578,.044),(1582,.376),(1585,.163),(1588,.227),(1590,.343),(1592,.152),(1594,.0)]],
            1.684,style='glint',memory=3,fade=.223)
def hardware():
    """The scrape on a forged bracket is seen only while the carriage turns."""
    for j in range(6):
        p=part(j,'E')
        q=part(j,'W')
        pen('外斜撑 · E%02d'%j,p,[[(3.11,.211,.24),(3.22,.03,.177),(3.251,-.047,.156)],
            [(3.114,.26,.051),(3.25,.086,.027)],[(3.087,.043,.17),(3.192,-.078,.192)]],
            [(1579,.0),(1581,.154),(1583,.274),(1584,.411),(1587,.627),(1589,.418),(1593,.032)],
            2.02,style='glint',memory=2,fade=.161,loss=.453)
        pen('侧卡 · E%02d'%j,p,[[(3.18,.019,.172),(3.19,.028,.182),(3.208,.019,.15)],
            [(3.116,.009,.107),(3.22,-.066,.167),(3.142,-.055,.104)]],
            [(1581,.0),(1583,.141),(1586,.923),(1588,.719),(1593,.01)],fill=True,style='glint')
        if j>=1:
            a=mech('传动销 · W %02d'%j)
            pen('金属槽 · W%02d'%j,a,[[(-1.16,-.352,.298),(-1.65,-.549,.243)],
                    [(-.637,-.043,.303),(-.579,-.097,.324),(-.676,-.124,.357)]],
                    [(1581,.0),(1583,.238),(1586,.306),(1589,.268),(1593,.023)],.931)
        pen('短销反光 · W%02d'%j,q,[[(-2.686,.104,.355),(-2.847,.082,.359)],
                   [(-2.663,.023,.387),(-2.69,.012,.37)], [(-2.693,-.006,.365),(-2.786,-.021,.357)]],
            [(1584,.0),(1586,.119),(1588,.582),(1590,.307),(1592,.163),(1594,.0)],1.384)
        # Upper tab on the cast shell; the raised edge catches a sliver of light.
        if j<4:
            a=[(-1.99,.274,.233),(-2.053,.398,.214),(-2.27,.379,.211),(-2.42,.242,.203)]
            pen('加强筋 · W%02d'%j,q,a,[(1577,.0),(1579,.017),(1581,.046),(1582,.023),(1583,.011),(1584,.0)],
                    fill=True,style='glint',falloff=.479)
            pen('棱线 · W%02d'%j,q,[(-2.232,.378,.21),(-2.243,.238,.236)],[(1579,0.),(1580,.204),(1582,.273),(1583,.01)],1.5)
