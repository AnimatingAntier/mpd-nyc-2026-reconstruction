"""Turned spindle and staggered catch plate for the first withdrawal.
The axial highlight is broken by the thrust washers and by the grooves
of the rotating bearing. The crank encodes the short engagement interval.
"""
from rig import *
from rack_drive import part
from scribe import pen

def spindle(j,side):
    sx=-1. if side=='W' else 1.
    left=sx<0
    front=j<2
    name=' · %s%02d'%(side,j)
    axle=part(j,side)
    seat=group('导向轴承'+name,p=axle)
    seat.scale=(sx,1.,1.)
    spring=group('回位片'+name,p=seat)
    delay=.173*max(0,j-2)+(.0 if left else .091)
    x0=(.017 if j%2==0 else -.022)
    # Clearance is signed: each shoe advances through the medial plane of
    # its own shaft without crossing the shoe on the opposite rack.
    loc(spring,*[(f+delay,(x,y,z)) for f,x,y,z in [
        (1573,.007,-.01,-.024),(1581,.026,.096,.086),(1584,-.061,.073,.187),
        (1587,-.091+x0,.019,.22),(1588,-.121+x0,-.03,.274),(1590,-.087+x0,-.014,.27),
        (1592,.011,.0,.18),(1594,.214,.136,.091),(1596,.527,.187,-.434)]])
    rotate(spring,*[(f+delay,(theta,theta*.23,theta*.073))for f,theta in [
        (1578,-8.),(1583,-3.),(1586,3.),(1589,8.),(1592,16.),(1594,39.)]])
    scale(spring,(1573,.018),(1580,.164),(1583,.484),(1587,1.),(1592,1.),(1595,.023),(1597,.001))
    if j>=1:
        face=[(-.022,-.284),(.024,-.331),(.081,-.296),(.078,.098),
             (.096,.381),(.062,.619),(.031,.719),(-.008,.668),(-.021,.006)]
        plate('回位挡片'+name,face,.178,IRON,spring,(.0,0.,.024),(-90.,.0,.0),.007)
        rod('挡片套'+name,(.0,.039,.005),(.39,.057,.0),.117,IRON,14,spring)
        for y in [.11,-.155]:
            cyl('外挡片 · 螺钉',(.039,y,.136),.028,.028,STEEL,8,spring,b=.002)
        n=.413 if front else 1.
        k=[(t+delay,v*n)for t,v in [(1581,.0),(1585,.054),(1587,.418),
            (1589,.881),(1591,.836),(1593,.453),(1595,.0)]]
        pen('轴向消光片'+name,spring,[(x,y,.163)for x,y in face],k,fill=True,channel='dampen',
            memory=1,fade=.124,style='lathe')
        pen('照明截面'+name,spring,[[(.007,.061,.171),(.017,.141,.171),(.016,.308,.169)],
           [(.028,.416,.143),(.031,.559,.133)],[(.026,-.18,.121),(.046,-.172,.129)]],
            [(t,v*.318)for t,v in k],1.551,channel='burnish',memory=2,fade=.382,loss=.466,style='lathe')
        pen('回位挡片 · 侧缘'+name,spring,[(.087,.087,.126),(.067,.124,.124),(.065,-.242,.122),(.082,-.263,.123)],
           [(t,v*.231)for t,v in k],fill=True,channel='burnish',memory=1,fade=.213,style='glint',falloff=.62)
    body=group('活塞杆 · 亮面'+name,p=seat)
    scale(body,(1573,.94),(1587,1.),(1593,1.),(1596,.008))
    loc(body,(1573,(.0,.064,.041)),(1582,(.0,.053,.133)),(1587,(.0,.071,.098)),
        (1592,(.0,.06,.026)),(1596,(.3,.21,-.41)))
    for i,a in enumerate([.103,.282,.409,.447]):
        cyl('止推轴套'+name,(a,.0,.0),.143 if i!=1 else .188,.019 if i else .039,
            STEEL if i else BLACK,20,body,(.0,90.,.0),.003)
    rod('芯棒'+name,(.063,.0,.0),(.771,.0,.0),.104,IRON,16,body)
    # A faint shoulder can be seen even in front of other unlit metal.
    strength=(.794 if left else 1.036)*(.967 if front else 1.)
    env=[(f+delay,v*strength)for f,v in [(1574,.103),(1576,.147),(1579,.251),
        (1582,.223),(1584,.173),(1586,.191),(1587,.286),(1589,.336),(1591,.37),(1593,.283),(1595,.0)]]
    def v(x,h=0.,z=.193):return(x,.037*x+h,z-.013*x)
    strips=[]
    for a,b in [(.13,.22),(.239,.318),(.332,.379),(.406,.457),(.473,.654)]:
        strips.append([v(a,.0),v(a-.019,.019),v(b,.008),v(b+.0,-.018),v(a+.013,-.021)])
    pen('车削圆光'+name,body,strips,env,fill=True,channel='burnish',
        memory=2,fade=.211,loss=.383,style='lathe')
    pen('切面光带'+name,body,[[v(.187,.012),v(.285,.023),v(.314,.017)],
       [v(.393,.026),v(.571,.011)],[v(.803,.033),v(1.23,.031),v(2.461,.021)]],
        [(t,f*.293)for t,f in env],3.17,channel='burnish',style='lathe',memory=1,fade=.134)
    pat=[]
    for x in [.253,.297,.364,.415,.477]:
        pat.append([v(x,-.049),v(x,.068)])
    pen('隔套铣口'+name,body,pat,[(t,f*.553)for t,f in env],1.447,
        channel='burnish',style='lathe',memory=2,fade=.298,loss=.51)
    pen('曲面漫反射'+name,body,[v(.366,.044),v(.76,.146),v(1.411,.137),
        v(2.237,.028),v(1.621,-.036),v(.831,-.068)],
        [(t,f*(.271 if front else .146))for t,f in env],fill=True,
        channel='cylindrical',style='lathe',memory=2,fade=.327,loss=.711,falloff=.549)

def build():
    section('63    ·    轴承与回位片    /    Bearings')
    for side in 'WE':
        for j in range(8):spindle(j,side)
