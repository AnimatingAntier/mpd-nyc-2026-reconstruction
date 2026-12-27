"""34   /   The junction box, foreshortened direction arrows and reverse rank."""
from street_forge import *
from mathutils import Euler
import street_silver as silver
def tape(m,seq):
    a=emit(m,.01,.257,.437,.617)
    if hasattr(a.cycles,'emission_sampling'):a.cycles.emission_sampling='NONE'
    power(a,*seq)
    return a
def far_side(lens,g):
    section('33    ·    退入暗处的反向灯阵')
    r=group('逆向小环',p=g)
    bright=tape('远处短闪',[(1128,9.173),(1133,7.73),(1136,5.823),(1143,7.916)])
    low=tape('远处光返',[(1128,.093),(1133,.116),(1139,.144),(1143,.152)])
    tube=tape('远处玻璃鳞片',[(1128,2.114),(1133,1.673),(1139,.273),(1143,.177)])
    for i in range(16):
        side=group('对街旋转片   %02d'%(i+1),p=r,sz=.104)
        polebase=group('远杆基部 %02d'%i,p=side,sz=.036)
        pole=rod('远杆',(0.,0.,0.),(4.67 if i<4 else 1.097,.071,0.),.057 if i<4 else .043,'灯阵暗部',12,polebase)
        if i>=4:
            silver.assign(pole,'亮镍  /  抱箍')
            silver.response(pole,[(1128,.029),(1133,.027),(1138,.036),(1143,.062)])
        box('臂架',(-.131,.124,-.064),(.364,.183,.318),CASE,.033,side,seg=3)
        cyl('回旋轴',(0,0,0),.097,.593,LUG,12,side,(90.,0.,0.))
        j=max(0,i-4)
        if i<4:
            case=group('背面交通信号',(-.013,.031,.224),p=side,sz=.089)
            box('端子',(0.,-.033,.038),(.237,.198,.684),CASE,.04,case)
            for a in range(3):
                z=.214*(a-1)
                cyl('泛光基座',(0.,-.175,z),.099,.149,LUG,16,case,(90.,0.,0.))
                slot=cyl('反光口',(0.,-.257,z),.079,.018,low,18,case,(90.,0.,0.))
                if i in (0,1):rod('信号灯压盖',(.057,-.281,z-.064),(.057,-.281,z+.083),.015 if i==0 else .006,bright,9,case)
            rod('反光线',(-.113,-.07,.111),(-.113,-.07,.367),.009,bright,9,case)
            if i<2:rod('长挡板',(.081,-.297,-.196),(.051,-.297,.266),.016,bright,8,case)
            rotate(case,(1128,(21.,-27.,62.)),(1136,(19.,-7.,61.)),(1143,(14.,26.,56.)))
        else:
            q=group('逐级镍圈',(-.1,0.,.031),p=side)
            curve('立边',[(0.,0.,0.),(-.19,.0,.039),(-.531,.016,.113),(-.653,.083,.216),(-.733,.193,.341)],.017,LUG,q,soft=True)
            lip=rod('端面反光',(-.583,.074,.209),(-.239,.0,.079),.0111,'亮镍  /  抱箍',8,q)
            spec=[]
            rod('包边线',(-.359,0,.077),(.0,0.,0.),.009,tube,8,q)
            z=head('覆光铝罩',(-.731,.167,.316),q,tube,(17.,28.,166.),False)
            z.scale=(.319,.161,.198)
        frames=[1127,1130,1133,1136,1139,1141,1144]
        for f in frames:
            phase=(f-1128)/15.
            if i<4:
                x=1417.-i*18.-phase*(16.+4.*i)
                y=763.-5.*i-phase*(94.-7.*i)
                angle=13.-phase*8.-i*1.06
                depth=5.2+i*.241
                at=lens.ray(f,x,y,depth)
                rot=(2.4+i,angle,6.-1.97*i)
                scale(side,(f,(1.,1.,1.+.36*(1.-phase))))
            else:
                # Progressive curl of the short glints in the far bank.
                u=j/11.
                x=1332.-197.*u-126.*phase+19.*sin(1.13*j+.61*phase)
                y=719.+12.63*j-49.*phase+9.*sin(.717*j-2.3*phase)
                tilt=-33.3+43.*u+phase*(29.-6.*u)
                depth=5.51+.139*j
                middle=V((-.511,.037,.144))
                rot=(3.17+j,tilt,6.31+41.*phase+1.17*j)
                width=(1.361-.61*u)*(1.-.547*phase)
                rotate(polebase,(f,(0.,7.-tilt+11.*u,.0)))
                scale(side,(f,(width,1.,1.)))
                off=Euler(angles(rot),'XYZ').to_matrix()@V((middle.x*width,middle.y,middle.z))
                at=lens.ray(f,x,y,depth)-off
                level=(.093+1.293*math.exp(-((j-6.7*phase)/4.7)**2))
                hot=.443+.557*math.cos(.879*j-1.67*phase)**2
                spec.append((f,4.771*hot*level))
            loc(side,(f,at))
            rotate(side,(f,rot))
        if i>=4:silver.response(lip,spec)
    section('34    ·    远端单行道牌')
    for i in range(4):
        card=group('远景第 %d 牌'%i,p=r)
        q=sign('背向单行牌',(0,0,0),1.073,.24,'ONE WAY',card,mode='oneway',tag=False)
        silver.accent(q,'Direction','亮镍  /  抱箍',[(1128,.067),(1136,.131),(1143,.38)])
        rod('回线杆',(.127,.113,.0),(.143,.547,.0),.047,LUG,12,card)
        rod('底管',(.0,.247,.0),(-.216,.813,-.211),.051,CASE,12,card)
        for f in [1128,1133,1136,1139,1143]:
            phase=(f-1128)/15.
            pos=lens.ray(f,1581.-phase*149.+i*22.,836.-phase*158.+i*12.,4.71+i*.47)
            loc(card,(f,pos));rotate(card,(f,(5.,val([(1128,76.),(1136,92.),(1143,123.)],f),54.+i*10.31-29.*phase)))
def gusset(lens,hub):
    """The middle rack has a stack of folded spring guards under the lamp pivots.
    An exposed lip on each one catches a slit of light as the assembly turns."""
    section('30    ·    中段滑座与弧形弹片')
    bank=group('弧形抱箍  /  根座',p=hub,sz=.151)
    spring=tape('短卡  /  蓝钢',[(1128,.021),(1134,.013),(1143,.009)])
    for j in range(5):
        foot=group('挡片  /  %02d'%(j+1),p=bank,sz=.067)
        box('锁扣主体',(0,-.033,-.01),(.11,.099,.184),'灯阵暗部',.013,foot,seg=3)
        cyl('合页芯',(0,-.033,.079),.048,.131,'灯阵暗部',12,foot,(90.,0.,0.),.002)
        rod('拉索',(-.177,.068,-.261),(0.,.037,.035),.019,'灯阵暗部',12,foot)
        def path(phi,y):
            return [(.409*(cos(a)-.983),y+.022*sin(a),.431*sin(a)+.194) for a in (rad(phi+i*2.56)for i in range(21))]
        plate=path(-21.,-.03)
        curve('压簧',plate,.0221,spring,foot,soft=True)
        lip=curve('铬面短边',path(-20.6,-.055),.0104,'亮镍  /  抱箍',foot,soft=True)
        vals=[]
        for f in range(1127,1145):
            t=(f-1128)/15.
            a=1.938+.104*t+.144*sin(3.12*t)
            z=math.exp(-((j-a)/.441)**2)
            vals.append((f,.006+1.813*z+.007*math.cos(j*2.51+.15*f)**2))
            pos=lens.ray(f,800.+25.11*j+51.*t,424.-18.31*j+31.*t,.217-.073*j)
            loc(foot,(f,pos));rotate(foot,(f,(11.-7.*t,-1.+6.62*t-1.4*j,-13.+21.*t+j*3.476)))
        silver.response(lip,vals)
def relay(lens,rigid):
    section('29    ·    滑动的灯箱与箭头')
    p=group('交通配线箱',p=rigid)
    shoulder=tape('肋条高光',[(1128,.006),(1132,.021),(1137,.091),(1143,.858)])
    for j in range(14):
        boxy=group('交叉口 / %02d'%j,p=p)
        box('金属接线盒',(0,0,0),(.194,.313,.366),LUG,.027,boxy,seg=4)
        box('端盖',(.017,-.178,.144),(.183,.214,.134),shoulder if j<5 else CASE,.034,boxy,seg=4)
        for k in [-1,1]:
            cyl('导电套',(.041,.041,k*.209),.061,.107,CASE,12,boxy)
            box('扣片',(.103,0.,k*.076),(.039,.169,.037),EDGE,.007,boxy)
        for f in (1127,1130,1134,1138,1141,1144):
            t=(f-1128)/15.
            pos=lens.ray(f,1105.-103.*t-j*32.,352.+38.*t+j*23.73,-1.301+j*.127)
            loc(boxy,(f,pos));rotate(boxy,(f,(31.-4.*t,47.-5.*t,14.+7.*j)))
    q=group('电镀拖板',p=p)
    box('镀铝面板',(0.,0.,.0),(.69,.227,.172),ZINC,.043,q,seg=3)
    silver.accent(q,'镀铝面板','亮镍  /  抱箍',[(1128,.034),(1133,.164),(1136,.697),(1143,1.507)])
    for side in [-1,1]:
        box('面板耳朵',(.343*side,0.,-.117),(.026,.187,.381),LUG,.003,q)
        cyl('铰轴',(.341*side,-.113,-.068),.026,.041,EDGE,7,q,(90.,0.,0.))
    for f in (1128,1132,1136,1140,1143):
        t=(f-1128)/15.
        pos=lens.ray(f,1093.-105.*t,394.+37.*t,-1.443)
        loc(q,(f,pos));rotate(q,(f,(9.+11.*t,-43.+6.*t,18.-13.*t)))
    for j in range(2):
        c=group('一号指示牌' if not j else '二号指示牌',p=p)
        sign('行进方向',(0,0,0),.438,.379,'',c,mode='turn',tag=False)
        rod('支撑杆',(-.214,.068,0.),(-.093,.391,.142),.019,CASE,11,c)
        rod('支撑耳',(.211,.068,0.),(.037,.227,-.138),.017,ALLOY,10,c)
        for f in (1128,1132,1136,1140,1143):
            t=(f-1128)/15.
            if not j:
                x,y,d=939.-102.*t,593.-27.*sin(3.71*t),-1.727
                ang=(24.,-53.+7.*t,37.+13.*t)
            else:
                x,y,d=958.-124.*t,680.-24.*t,.237
                ang=(-17.,39.,14.+23.*t)
            if not j:y-=18.+5.*t;x-=9.-18.*t
            pos=lens.ray(f,x,y,d)
            loc(c,(f,pos));rotate(c,(f,ang))
        if j:
            rod('指示牌连杆',(.039,.003,.073),(-.423,.11,.39),.027,CASE,12,c)
        else:
            rod('指示牌连杆',(.071,.034,-.04),(-.241,.21,.45),.017,ZINC,14,c)
        for v in c.children:
            if not v.name.startswith('行进方向'):continue
            for el in v.children:
                if el.name.startswith(('Lip','Arrow')):
                    silver.response(silver.assign(el,'亮镍  /  抱箍'),[(1128,.519 if not j else .044),(1135,1.087 if not j else .061),(1140,.116),(1143,.0)])
