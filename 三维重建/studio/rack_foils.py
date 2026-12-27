"""Two return mirrors, tension wires and laminated racking on the east rim.

The mirrors rotate in opposite directions. Their relative travel can be
changed in the channels on the individual leafs or on the common mechanism.
"""
from rig import *
from rack_drive import mech,spline,part
from scribe import pen
NORTH=[
 (1573,2210,575,1.33,1.21,7.),(1590,1532,75,1.03,1.2,8.),
 (1593,1342,-85,.683,1.06,7.),(1598,1302,-13,.44,1.14,1.),
 (1601,1302,76,.579,1.09,-5.),(1604,1311,107,.851,.621,-2.),
 (1607,1304,49,.973,.823,-4.),(1612,1296,-4,1.13,.911,2.1),
 (1615,1306,-27,1.061,1.073,-1.),(1619,1311,-27,1.06,1.09,1.1),
 (1625,1327,-13,.951,1.09,-2.),(1631,1324,-14,.937,1.163,2.57),
 (1645,1322,-3,.727,1.326,.881),(1653,1324,8,.597,1.19,.93),
 (1662,1331,19,.473,.98,1.1),(1668,1336,43,.462,.852,-2.6),(1678,1339,53,.412,.805,-5.)]
SOUTH=[
 (1573,2202,1163,1.416,1.29,11.),(1598,1324,1214,1.08,1.34,2.312),
 (1605,1296,995,1.131,1.02,3.14),(1607,1291,881,1.123,.971,1.03),
 (1612,1278,881,1.012,.997,-.67),(1615,1282,881,1.01,1.137,-1.),
 (1619,1284,882,1.069,1.271,1.94),(1625,1323,862,.826,1.31,1.2),
 (1631,1321,846,.942,1.327,-2.12),(1645,1326,830,.868,1.203,-4.),
 (1653,1318,826,.714,1.131,-1.41),(1662,1327,817,.637,.993,-2.6),
 (1669,1321,815,.509,.689,-3.84),(1678,1324,815,.463,.52,-4.)]

def leaf(cases,sy):
    from rack_carriage import optical
    top=sy==1
    joint=group('叶镜 · '+('东北' if top else '东南'),p=mech('MOTION     /     machine'))
    def track(f,d):
        x,y,m,k,a=spline(NORTH if top else SOUTH,f)
        z=d-2.381
        return x,y,z,(sy*.371,1.71,sy*a),z*k/24.
    optical(joint,cases,track)
    reflect=group('扭簧镍片',p=joint)
    move=[(f,(1.,sy,1.))for f,*_ in (NORTH if top else SOUTH)]
    scale(reflect,*move)
    roll=group('筒缘',p=reflect)
    swivel=group('反射瓣',p=reflect)
    rotate(swivel,*[(f,(0.,(36. if top else 43.)*(1.-min(1.,m)),.0))for f,x,y,m,k,a in (NORTH if top else SOUTH)])
    def point(t,w=0.,z=0.):
        mid=(.596*t+.194*t*t)*1.43
        width=(.346 if top else .356)*sin(pi*(.006+.574*t))**.891
        return mid+w*width,-1.376*t+w*.201*t*t,.018-.405*t*t+z+w*.055
    cuts=(0.,.164,.304,.361,.511,.879,1.)
    a0=[(1590,.0),(1593,.046),(1598,.27),(1601,.389),(1604,.752),(1608,.901),
        (1615,.904),(1627,.895),(1644,.926),(1653,.913),(1666,.997),(1671,.432),(1676,.0)]
    if not top:
        a0=[(1597,.0),(1605,.0),(1607,.521),(1611,.368),(1615,.329),
            (1619,.484),(1625,.584),(1630,.512),(1645,.394),(1656,.257),(1664,.187),(1668,.108),(1676,.0)]
    def edge(j):return (j-.326)
    for i,(lo,hi)in enumerate(zip(cuts,cuts[1:])):
        m=[point(k/40.,edge(b))for k in range(41)for b in (lo,hi)]
        faces=[(j,j+1,j+3,j+2)for j in range(0,80,2)]
        metal=mesh('叶片分带 %02d'%i,m,faces,STEEL if i>1 else BLACK,p=swivel,smooth=True)
        metal.visible_shadow=False
        if i==0:continue
        # Light travels along the blade and is extinguished at its trailing edge.
        q=[point(j/40.,edge(lo-.014),.009)for j in range(41)] + [point(j/40.,edge(hi),.008)for j in reversed(range(41))]
        factor=(.0,.502,.061,.961,1.14,.978)[i] if top else (.0,.241,.109,.473,.806,1.29)[i]
        pen('镀银渐层 · %s %02d'%('NE'if top else'SE',i),swivel,q,
            [(f,v*factor)for f,v in a0],fill=True,channel='leaf',memory=2,fade=.084,loss=.281,
            style='foil',falloff=(.791 if top else -.919))
    keys=[(1602,0.),(1608,.063),(1613,.238),(1618,.863),(1624,1.),
          (1634,.886),(1647,.901),(1654,.864),(1663,.296),(1670,.147),(1676,.0)]
    def rail(x,y,z=.036):return (x,-y,z)
    path0=[rail(-.017,.0),rail(-.071,.242),rail(-.021,.519),rail(.074,.779),rail(.271,1.028),rail(.476,1.18)]
    path1=[rail(.076,.036),rail(.069,.497),rail(.224,.916),rail(.547,1.298)]
    for pts in (path0,path1):
        for i,(a,b)in enumerate(zip(pts,pts[1:])):
            rod('折边钢丝',a,b,.014,IRON,9,roll)
    for t in (.171,.38,.71,.986):
        rod('百叶扣',rail(-.037+t*.19,t),rail(.041+.53*t,t+.137),.022,BLACK,9,roll)
    # The pin on the lower half stays in full light longer than the vane.
    if top:
        wires=[path0[:4],path1[:2],[rail(.092,.052),rail(.099,.338)]]
        gain=.644
    else:
        wires=[path0[:4],[rail(.016,.066),rail(.042,.319)],[rail(.068,.363),rail(.081,.664)]]
        gain=1.034
    pen('收边 · '+('N' if top else 'S'),roll,wires,[(f,gain*v)for f,v in keys],1.823,channel='brightwire',
        memory=2,fade=.164,loss=.377,style='glint')
    tang=group('亮销 · '+('NE' if top else 'SE'),p=roll)
    loc(tang,*[(f,(k,.0,.048))for f,k in [(1573,.74),(1611,.736),(1619,.527),(1625,.503),
         (1631,.519),(1645,.519),(1653,.486),(1662,.353),(1669,.237)]])
    rod('止推销',rail(.0,.786),rail(.019,1.317),.021,BLACK,9,tang)
    pen('止推销 · 铬亮截面',tang,[[rail(.0,.849),rail(.013,1.01)],
        [rail(.014,1.037),rail(.018,1.216)]],
        [(f,v*(.647 if top else 1.023))for f,v in keys],2.437,channel='brightwire',
        memory=1,fade=.094,style='glint')
def build(cases):
    section('36    ·    开合反射叶片')
    for sy in (1,-1):leaf(cases,sy)
