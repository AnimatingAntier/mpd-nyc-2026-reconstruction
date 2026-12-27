"""Measured travel of the polished lips. Splines live on their own steel
parts in Blender. The delayed exposures come from historic camera samples.
Every arc, rim and pin can be moved or dimmed independently of its carrier.
"""
from rig import *
from scribe import pen
from rack_drive import part
def glints(lr,j):
    support=part(j,lr);sx=-1. if lr=='W' else 1.;sy=1. if j<11 else -1.
    main=j in (5,15)
    label='%s %02d'%(lr,j)
    left=lr=='W'
    def point(x,k=0.,z=.31):
        return (sx*x,sy*(.041*x-.181+k),z-.024*x)
    def line(a,b,delta=0.,z=.31):
        return [point(a,delta+.007,z),point((a+b)*.5,delta,z),point(b,delta+.006,z)]
    if main:
        for k,x in enumerate((.136,.202,.481,.544,2.868,3.393)):
            r=.011 if k!=1 else .016
            rod('端盖切槽 · '+label,point(x,-.061),point(x,.105),r,STEEL if k%2 else BLACK,9,support)
        beam('主轴挂脚 · '+label,point(2.43,.003,.11),point(2.55,.324,.09),.156,.156,BLACK,.022,support)
        rod('连接销 · '+label,point(2.464,.105,.08),point(2.464,.105,.239),.045,STEEL,8,support)
        fx('测光点 · '+label,'rack_stop',pos=point(.92),p=support,rank=j,bank=lr)
    if main:
        carriage=group('滚边横梁 · '+label,p=support)
        carriage.scale=(sx,sy,1.)
        plate('反卷翼缘',[(.016,-.065),(.125,.359),(.611,.379),(.663,.427),(2.317,.522),(2.762,.935),
                (3.278,.919),(4.37,.292),(4.322,-.641),(3.138,-.446),(2.937,-.362),(.581,-.467),(.561,-.461),(.061,-.429)],
                .264,BLACK,carriage,(0.,0.,-.129),(-90.,0.,0.),.019)
        rod('内弧底边',(.224,-.423,.087),(3.235,-.317,.062),.013,STEEL,9,carriage)
        rod('内托',(.224,-.371,.04),(.676,-.454,.021),.049,BLACK,14,carriage)
        for j0 in (.18,.52,.609):
            rod('端面紧固件',(j0,-.407,.049),(j0,-.407,.137),.021,STEEL,8,carriage)
        scale(carriage,(1573,(sx,.01*sy,.117)),(1597,(sx,.014*sy,.31)),(1604,(sx,.218*sy,.437)),(1610,(sx,.772*sy,1.)),(1617,(sx,.706*sy,.97)),(1627,(sx,.599*sy,.934)))
        pen('截光唇 · '+label,carriage,[[ (.193,-.417,.127),(.523,-.439,.127),(.577,-.466,.127),(.655,-.474,.124)],
             [(.702,-.46,.117),(2.942,-.332,.117),(3.573,-.884,.128)]],
             [(1596,.0),(1605,.053),(1609,.117),(1612,.143),(1617,.142),(1623,.171),(1632,.138),(1661,.132)],
             1.16,channel='clasp',memory=4,fade=.316,loss=.5,style='glint')
    if j in (0,1,15):
        lip=[[(sx*.016,-.377,.295),(sx*.019,.082,.452),(sx*.016,.431,.34)],
            [(sx*.054,.372,.335),(sx*.063,.061,.457),(sx*.056,-.298,.348)]]
        pen('轴头回光 '+label,support,lip,[(1588,.0),(1592,.156 if left else .081),(1595,.117),(1601,.115),
         (1605,.132 if j<2 else .253),(1608,.036 if j<2 else .247),(1611,.0 if j<2 else .26),
         (1614,.0 if j<2 else .273),(1625,.0 if j<2 else .118),(1656,.0)],1.968,channel='clasp',memory=4,fade=.28,loss=.59,style='glint')
    if j==5 or j==15:
        feed=group('联结排 · '+label,p=support)
        # Bright rivets and the long hinge return into the pivot hole.
        pins=[[(.0,0.,.361),(-.079,.841,.363),(-.171,1.679,.431),(-.223,2.41,.414)]]
        for t in range(6):
            b=.415*t
            pins.append([(-.014-b*.079,b,.423),(-.016-b*.079,(b+.113),.39)])
        rod('分合销',pins[0][0],pins[0][-1],.027,BLACK,10,feed)
        if j==15:scale(feed,(1574,.008),(1594,.009),(1598,.153),(1602,.479),(1605,.829),(1609,.972),(1613,.94),(1616,.265),(1620,.019))
        else:scale(feed,(1574,.006),(1591,.008),(1595,.183),(1599,.323),(1603,.32),(1607,.158),(1613,.047),(1616,.021))
        pen('螺杆散射 '+label,feed,pins,[(1594,.0),(1598,.041),(1601,.062),(1604,.081),(1608,.071),(1612,.097),(1616,.087),(1619,.018),(1621,.0)],
            1.23,channel='clasp',memory=4,fade=.369,loss=.521,style='glint')
        pen('螺杆铆点 '+label,feed,pins[1:],[(1594,.0),(1599,.083),(1603,.146),(1608,.159),(1612,.133),(1616,.141),(1619,.018),(1621,.0)],
            1.931,channel='clasp',memory=3,fade=.327,loss=.516,style='glint')
    if j<=4:
        keys=[(1586,.0),(1590,.001),(1594,.121),(1596,.201),(1600,.178),(1604,.087),(1608,.023),(1611,0.)]
    elif j==5:
        keys=[(1587,0.),(1591,.014),(1594,.184),(1597,.252),(1599,.249),(1603,.213),(1607,.163),(1611,.144),(1618,.097),(1625,.126),(1641,.132),(1655,.142)]
    elif j<15:
        t=1602.71+(j-6)*.113
        keys=[(1589,0.),(1593,.061),(1596,.157),(1599,.291),(1601,.253),(t,.128),(t+1.1,.013),(t+2.01,0.)]
        if j>9:keys=[(1590,.0),(1598,.009),(1603,.073),(1606,0.)]
    elif j==15:
        keys=[(1596,0.),(1601,.042),(1603,.244),(1605,.275),(1611,.186),(1614,.166),(1618,.134),(1625,.119),(1640,.142),(1655,.156)]
    else:
        keys=[(1597,0.),(1602,.031),(1604,.042),(1606,.018),(1609,.002),(1612,.0)]
    def expose(name,shape,m,w,trail=4,fade=.37,channel='lip'):
        pen(name+' · '+label,support,shape,[(f,q*m)for f,q in keys],w,channel=channel,memory=trail,fade=fade,loss=.503,style='glint')
    # Separate narrow, turned shoulder and the diffused, cylindrical body.
    gain=(.964 if left else .961)*(1. if main else .971)
    if not main and j>5:gain*=1.017 if left else .843
    gain*=.956 if j<6 else 1.024
    expose('外缘回光',[line(.211,.41),line(.638,.994)],gain,3.43 if main else 3.07,6,.427)
    expose('机加工缺口',[line(.137,.149),line(.543,.573),line(.599,.611,.008)],.74*gain,4.38,5,.396)
    expose('轴套漫反射',[line(.203,.427,-.008),line(.59,1.101,-.022)],.204*gain,8.86,4)
    expose('双槽',[line(.468,.495,-.036),line(.466,.494,.036),line(.518,.543),line(.091,.116,.048)],1.06*gain,2.5)
    if main:
        pen('渐亮轴 · '+label,support,[line(1.04,2.781,.038),line(2.891,3.23,.039),line(3.247,3.645,.042)],
            [(1590,.014),(1593,.058),(1596,.02),(1600,.016),(1603,.032),(1606,.097),(1612,.118),(1616,.14),(1620,.156),(1641,.152)],
             6.25,channel='lip',memory=5,fade=.331,loss=.497,style='glint')
        pen('横梁亮边 '+label,support,[line(.443,.577,-.142),line(.572,1.23,-.18),line(1.36,3.305,-.138)],
             [(1591,.024),(1597,.041),(1603,.072),(1607,.156),(1611,.241),(1613,.263),(1617,.18 if j==5 else .068),(1626,.207 if j==5 else .029),(1654,.211 if j==5 else .031)],
             1.47,channel='clasp',memory=3,fade=.279,loss=.461,style='glint')
    else:
        expose('短轴镜面',[line(1.089,2.149),line(2.46,2.819)],.082*gain,2.861)
    if j<16:
        p=[point(.902,.186,.422),point(1.075,.052,.421)]
        q=[point(1.072,.046,.42),point(1.519,-.239,.402),point(2.928,-1.185,.325)]
        if main:
            p=[point(.895,.38,.283),point(1.084,.525,.21)]
            q=[point(1.076,.524,.221),point(1.674,.934,.19)]
        if main or j<10:
            rod('小撑亮截面 · '+label,p[0],p[-1],.018,STEEL,12,support)
            rod('小撑黑钢 · '+label,q[0],q[-1],.028 if main else .017,BLACK,10,support)
        expose('斜切头',[p],(1.757 if main else 1.768)*(1.1 if left else .9),1.482,6,.375,'clasp')
        expose('纤细钢索',[q],(.207 if main else .245)*gain,1.13,4,.231,'clasp')
        if j<11:
            pwr=.871 if left else .691
            hh=[point(.899,.218,.39),point(.959,.17,.391),point(1.105,.062,.396)]
            if j in range(1,8):
                plug=[(sx*(2.726+i*.047),.284-.066*i,.231) for i in range(3)]
                pen('外齿镀层 · '+label,support,plug,[(1586,.0),(1590,.048),(1593,.316*pwr),(1598,.361*pwr),
                    (1602,.131*pwr),(1606,.061*pwr),(1610,.0)],2.406,channel='clasp',memory=4,fade=.429,loss=.57,style='glint')
                pen('沿杆滑光 · '+label,support,[[(sx*.924,.053,.319),(sx*1.147,-.093,.294),(sx*3.166,-1.496,.046)],
                    [(sx*1.771,-.433,.28),(sx*3.472,-1.578,.048)],[(sx*1.591,-.338,.081),(sx*2.981,-1.281,.137)]],
                    [(1584,.0),(1588,.041),(1591,.104),(1593,.137*pwr),(1599,.068*pwr),(1603,.07*pwr),(1606,.0)],
                    1.153,channel='clasp',memory=5,fade=.395,loss=.494,style='glint')
            pen('斜切逆光 '+label,support,[hh],[(1587,.0),(1591,.069),(1593,.675),(1597,.543),
                (1600,.412),(1605,.128),(1607,.0)],1.851,channel='clasp',memory=3,fade=.3,loss=.55,style='glint')
        if j!=0:
            w=1 if sy>0 else -1
            ps=[[point(.108,-.019),point(.106,.086)],[point(.063,.181),point(.062,.226)],
                [point(.018,.259),point(.018,.203)]]
            expose('活塞环 · 近侧',ps,1.321 if not main else .826,1.92,4,.42,'clasp')
            if not left and j<11:
                shape=[[point(.043,.215,.412),point(.036,.156,.411),point(.069,.164,.411)]]
                expose('中间栓',shape,1.56,2.36,4,.426,'clasp')
def build():
    for lr in 'WE':
        section('53    ·    螺口与感光银边   /   '+lr)
        for j in range(0,22):glints(lr,j)
