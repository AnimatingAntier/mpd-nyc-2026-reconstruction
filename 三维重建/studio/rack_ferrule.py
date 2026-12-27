"""Return catch, servo contacts, grease cuts and split nickel ferrules.
Keys are attached to each travelling piece before shutter sampling.
"""
from rig import *
from scribe import pen
from rack_drive import part,mech

def add():
    section('55    ·    回转滑套与接头   /   Split collars')
    for lr in 'WE':
        for i in range(11):
            joint(i,lr)
        for i in range(6):
            spindle(i,lr)
        shoulder(15,lr)
def joint(i,lr):
    side=-1 if lr=='W' else 1
    left=side<0
    rail=part(i,lr)
    nm=lr+'%02d'%i
    g=group('双齿 · '+nm,p=rail,sz=.037)
    def v(x,y,z=.32):
        return (side*x,y+.039*x-.013,z-.024*x)
    for x,r,w in ((.323,.021,.014),(.53,.019,.021),(.865,.027,.016),(.99,.017,.021)):
        rod('钢箍铆钉',v(x,-.223,.206),v(x,-.224,.343),r,STEEL if x<.51 else ALLOY,10,g,.002)
        rod('沉头槽',v(x,-.224,.337),v(x,-.224,.355),w*.6,BLACK,6,g)
    # A second polished rod appears underneath the working claw as it rolls.
    wedge=group('回摆 · '+nm,p=g,sz=.065)
    loc(wedge,(1583,(0.,-.136,-.153)),(1587,(0.,.016,.147)),(1592,(0.,.049,.148)),(1596,(0.,.003,.103)),(1603,(0.,-.023,.036)),(1612,(0.,-.13,-.227)))
    rotate(wedge,(1580,(58.,.0,.0)),(1587,(32.,.0,.0)),(1593,(9.,.0,.0)),(1601,(-2.,.0,.0)),(1614,(-32.,.0,.0)))
    def trail(t,r=.0):
        return (side*(.814+2.347*t),-.019-1.623*t+r,.232-.17*t)
    rod('斜杆',trail(.015),trail(1.),.0182,BLACK,12,wedge,.003)
    rod('拉杆内衬',trail(.107,.084),trail(.932,.084),.011,STEEL,9,wedge)
    for a,b in ((.044,.097),(.353,.431),(.91,.944)):
        rod('斜杆转座',trail(a),trail(b),.0346,ALLOY,12,wedge,.0046)
    def hot(f):
        # A side light walks over the teeth, travelling counter to the lift.
        if i<6:
            u=(.776,.829,1.02,1.131,.993,.845)[i]
            q=smooth(1583.73,1589.6,f)*smooth(1606.-.41*i,1601.-.074*i,f)
            q*=.379+.619*exp(-.5*((f-1593.1-.46*i)/3.216)**2)
        else:
            u=1.-(i-6)*.071;q=smooth(1587.,1594.8,f)*smooth(1605.1,1602.34,f)
            q*=.217+.587*exp(-.5*((f-1595.-.36*i)/2.906)**2)
        return u*q
    def curve(ev):return [(f,ev*hot(f)) for f in (1583,1586,1588,1590,1592,1594,1596,1598,1600,1602,1604,1606)]
    def edge(key,pts,power,width=1.,trail_len=4,fall=.322):
        pen(key+' · '+nm,wedge,pts,curve(power),width,channel='stays',memory=trail_len,
            fade=fall,loss=.643,style='glint')
    edge('闪齿',[[trail(.051),trail(.098)],[trail(.122),trail(.187)],
          [trail(.022,.087),trail(.086,.087)]],.501 if left else .612,1.684,3,.162)
    edge('轴线',[[trail(.116),trail(.396),trail(.588)], [trail(.241,.071),trail(.514,.073)]],
          .105 if left else .096,.936,3,.163)
    edge('续杆',[[trail(.513),trail(.711)],[trail(.76),trail(.88)]],.062 if left else .085,1.27,3,.251)
    if i%2 or i in (2,6):
        edge('尾销',[[trail(.92),trail(.95)],[trail(.938,.033),trail(.952,.061)]],.27,1.302)
    # The rim reflection hits a few circumferential lands, then breaks
    # at two grooves. It brightens the leading edge before the body.
    a=(.521,.786,1.043,.954,.994,1.119,1.022,.947,.879,.791,.667)[i]
    def power(ev):
        q=[(1583,.0),(1586,.007),(1588,.046),(1592,.082),(1594,.113),
             (1597,.141),(1599,.193),(1601,.175),(1602,.15),(1603,.121),(1604,.042),(1605,.005),(1606,.0)]
        return [(f,ev*g*a*(.98 if left else 1.056)*(1.-.82*smooth(1602.,1605.,f) if i<=4 else 1.)) for f,g in q]
    def ray(x,off=.0):return v(x,-.162+off-.018*(x-.4),.332)
    for j,(x0,x1,delta,e)in enumerate([(.196,.392,.0,1.27),(.473,.522,.014,.739),(.688,1.152,.015,.886)]):
        def pt(t,h=.0):return ray(mix(x0,x1,t),delta+h)
        pen('轴套反射 %d · '%j+nm,g,[pt(.0),pt(.29,.021),pt(.613,.019),pt(1.,.005),
            pt(.806,-.012),pt(.256,-.009),pt(.056,-.007)],power(e),fill=True,
            channel='polish',memory=4,fade=.412,loss=.526,style='lathe')
    pen('卡销划痕 · '+nm,g,[[ray(.298,.0),ray(.394,.012)], [ray(.468,-.013),ray(.49,.031)],
        [ray(.618,.0),ray(.782,.013)]],power(1.483),1.31,channel='polish',memory=4,fade=.349,loss=.626,style='lathe')
    if i in (1,3,5,8):
        pen('细纹 · '+nm,g,[[ray(.478,-.121),ray(.474,-.0)],[ray(.565,-.075),ray(.569,.053)]],
            power(.788),1.223,channel='polish',memory=3,fade=.422,loss=.437,style='glint')
def spindle(i,lr):
    s=-1 if lr=='W' else 1
    left=s<0
    p=part(i,lr);nm=lr+'%02d'%i
    power=(.965,1.,.919,.87,.811,.631)[i]*(1. if left else .93)
    def stamp(note,shape,xs,w=.96,filled=False,fade=.329):
        pen(note+' · '+nm,p,shape,[(t+.137*max(0,i-1),ev*power)for t,ev in xs],w,
            fill=filled,channel='lathe',style='lathe',memory=5,fade=fade,loss=.621)
    def at(x,v=.0,z=.32):
        return (s*x,.028*x+v,z-.021*x)
    if left:
        # Leading and trailing returns from one thin section.
        a=[(1575,.0),(1577,.095),(1579,.271),(1582,.224),(1584,.128),(1586,.147),
            (1589,.256),(1592,.224),(1593,.154),(1595,.0)]
        stamp('背槽',[[at(.429,.152),at(.818,.16),at(1.16,.165),at(2.272,.104)],
             [at(.593,.137),at(1.124,.138)],[at(1.367,.119),at(1.69,.108)]],a,2.67,fade=.163)
        stamp('导槽',[at(.504,.146),at(1.72,.139),at(1.98,.114),at(1.148,.084),at(.536,.097)],[(f,e*.711)for f,e in a],1.,True,.169)
        stamp('底唇',[[at(.047,-.219),at(.254,-.203)],[at(.296,-.208),at(.436,-.216)], [at(.477,-.219),at(.79,-.204)]],[(f,e*.873)for f,e in a],4.038,fade=.109)
        if i<4:
            stamp('侧扣',[[at(1.317,.112),at(1.309,.283),at(1.489,.146)], [at(1.295,.111),at(1.347,.173),at(1.545,.141)]],
                [(1577,.0),(1579,.18),(1582,.116),(1584,.072),(1586,.021),(1588,.0)],1.,True)
    else:
        a=[(1576,.02),(1579,.179),(1582,.241),(1585,.271),(1588,.28),(1591,.228),(1593,.132),(1595,.018),(1598,.0)]
        stamp('右侧卡口',[[at(.043,-.13),at(.329,-.111)], [at(.354,-.107),at(.41,-.114)], [at(.478,-.129),at(.89,-.122),at(1.456,-.131)]],a,3.69,fade=.113)
        stamp('右侧壳边',[[at(.053,-.106),at(.294,-.082)],[at(.569,-.147),at(.946,-.132),at(2.878,-.193)]],[(k,g*.63)for k,g in a],1.21,fade=.191)
    b=[(1577,.0),(1581,.049),(1585,.11),(1588,.38),(1591,.672),(1594,.832),(1596,.414),(1599,.073),(1604,.0)]
    for j in range(4):
        x=.271+j*.086
        stamp('切痕%d'%j,[[at(x,.127-.236*left),at(x+.015,.174-.241*left)]],[(f,h*(1.-j*.13))for f,h in b],1.349,fade=.476)
    stamp('锁定光',[[at(.025,-.11),at(.041,-.247)], [at(.022,-.294),at(.043,-.332)]],[(f,h*(.541 if i>0 else .791))for f,h in b],1.713,fade=.303)
def shoulder(i,lr):
    p=part(i,lr);s=-1 if lr=='W' else 1
    k=[(1598,.0),(1602,.217),(1604,.492),(1609,.443),(1611,.369),(1614,.43),(1616,.27),(1620,.14),(1627,.086),(1656,.126)]
    def g(x,y=.0):
        return (x*s,.168-.032*x+y,.293-.01*x)
    pen('青钢提边 · '+lr,p,[[g(.213),g(.362,.011),g(.447,.012)],[g(.55,.023),g(1.232,.039)],
        [g(2.44,.032),g(3.09,.009),g(3.431,-.026)]],k,1.56,
        channel='polish',style='glint',memory=6,fade=.359,loss=.549)
