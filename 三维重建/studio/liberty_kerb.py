"""Wiring cabinet, lower steps and external power guides."""
from rig import *
from math import cos,sin
from corona import LUG,CASE
from liberty_block import practical

def set_dress(street,west,east,scaffold,props):
    p=group('Street service   /   配电与路沿',p=street)
    luminous=practical('Enamel • fascia',.747,[(1511,1.),(1558,1.),(1566,.671),(1570,.327),(1575,.0)])
    flash=practical('Street rebate',2.13,[(1511,.877),(1541,.764),(1564,.893),(1569,.516),(1573,.091),(1575,.0)])
    cool=practical('Sidelit metal',.047,[(1511,.773),(1559,.701),(1566,.471),(1574,.039)])
    # Terminate conductors on the bracket. The back stays are in a second
    # plane, separated from the mast by three porcelain discs.
    u=group('Service spine',(3.726,-2.443,.0),p=p)
    rod('Vertical pole',(0,0,.081),(0.,0.,4.371),.025,BLACK,16,u)
    for i in range(3):
        z=4.24-i*.267
        rod('Boss',(0.,0.,z),(-.351,.031,z),.021,CASE,12,u)
        cyl('Cable isolator',(-.04-.09*i,0.,z+.031),.041,.079,LUG,14,u,b=.004)
        cord('Loop insulator',(-.077-i*.079,0.,z),(-.439+.011*i,.059,z+.231),.061,.013,BLACK,u,N=15)
        cord('Bridge wire',(-.338+.182*i,.021,z),(-1.157-.088*i,1.577,5.117-i*.037),.249+i*.067,.013,BLACK,u,N=21)
    cord('Street feeder',(3.063,-2.637,2.619),(6.416,-1.443,.47),.617,.019,BLACK,p,N=56)
    for j in (0,1):
        a=group('Road return',(.367+j*.844,.0,.276),p=east)
        box('Breaker',(.0,.037,.071),(.887,.384,.46),BLACK,.047,a)
        for k in [-1,1]:
            rod('Bus bar',(.317*k,.0,.0),(.317*k,.031,.631),.034,LUG,12,a)
    for j in range(3):
        z=.934+.236*j
        box('Panel card',(-.209,-.307,z),(.187,.037,.177),luminous if j==1 else flash,.01,east)
        box('Card ink',(-.209,-.331,z+.013),(.087,.013,.027),BLACK,.003,east)
    # Cast stone and short baked enamel reflectors behind the first curb.
    for j in range(6):
        g=group('Kerb cut %02d'%j,(-3.116+.608*j,-2.344+.071*cos(j*2.19),.016),p=p)
        box('Broken stone',(0,0,.04),(.629,.691,.077),CASE,.014,g)
        box('Glint on stone',(0,-.367,.067),(.627,.036,.026),luminous if j<4 else cool,.005,g)
        box('Heel',(.137,-.23,.11),(.24,.317,.083),BLACK,.009,g)
    for j in range(5):
        a=group('Step %02d'%j,(4.953+j*.294,-4.974,.027),p=p)
        box('Step',(0.,.0,.067+.041*j),(.333,.743,.117+.082*j),CASE,.017,a)
        box('Leading edge',(.0,-.391,.106+.081*j),(.324,.061,.033),cool,.009,a)
        box('Kick',(.0,-.071,.117+.084*j),(.347,.721,.031),LUG,.007,a)
    # Raised safety reflectors on the service crossing.
    for i in range(4):
        u=group('Stud %02d'%i,(-12.603+.443*i,-10.689,.026),p=p)
        box('Block',(.0,.0,.0),(.123,.14,.031),BLACK,.013,u)
        box('Stud',(.0,-.084,.017),(.053,.009,.017),luminous if i==2 else cool,.004,u)
    for i in range(3):
        u=group('Foot post',(-.931+i*.311,-4.367,.027),p=p)
        cyl('Safety pin',(.0,0,.139),.031,.274,IRON,12,u)
        cyl('Strip',(.0,0,.197),.036,.041,cool,12,u)
    for i in range(14):
        u=group('Drain %02d'%i,(-9.877+i*.143,-6.744,.048),p=p)
        box('Coaming',(0,0,.028),(.143,.103,.094),BLACK,.007,u)
        box('Bead',(0,-.066,.086),(.141,.021,.013),cool,.003,u)
    # Secondary reflection, clipped by the visor.
    beam=props[2]
    for q in [(-.239,-.181,-.213),(-.189,-.185,-.191)]:
        box('Light well return',q,(.041,.013,.07),flash,.006,beam)
    rod('Underpass',(-.31,-.207,-.211),(-.31,-.207,.257),.0071,luminous,10,beam)
    # Additional cards on the opening pole remain attached to that pole
    # for the entire move.
    for j in range(4):
        dx=-1.157+.224*j
        box('Ticket box',(dx,-.797,1.46),(.201,.057,.231),BLACK,.006,west)
        box('Reflector',(dx,-.831,1.46),(.151,.013,.094+.031*sin(j)),cool if j!=2 else luminous,.002,west)
