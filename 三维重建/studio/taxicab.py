"""Articulated New York cab. One full-size sedan stage, two camera distances.
The chassis runs along Y with the grille at -Y. All dimensions are metres.
"""
from rig import *
from city import pole,globe,fireplug
from street import building,gantry
from actuators import alloys,piston,hub,cheek,control,span,sole,stone,chips,rubble
import numpy as np
M='Fleet enamel';TRIM='Door welt';PANE='Tint';TREAD='Boot rubber'
def finishes():
    mat(TRIM,.009,.065,.253,.016,34.,grain=.47)
    mat(TREAD,.018,.03,.437,.053,46.)
    m=mat(PANE,.009,.676,.079,.004,24.,spec=.488)
    b=bsdf(m);b.inputs['Coat Weight'].default_value=.644;b.inputs['Coat Roughness'].default_value=.109
    m=mat(M,.331,.41,.247,.016,51.,grain=.168)
    b=bsdf(m);b.inputs['Coat Weight'].default_value=.52;b.inputs['Coat Roughness'].default_value=.111
    nt=m.node_tree;L=nt.links.new;N=nt.nodes.new
    # Two scales of oxidation on the painted steel and a separate varnish.
    n=N('ShaderNodeTexNoise');n.location=(-824,593);n.inputs['Scale'].default_value=4.44
    n.inputs['Roughness'].default_value=.631;n.inputs['Detail'].default_value=6.33
    L(next(a for a in nt.nodes if a.type=='TEX_COORD').outputs['Object'],n.inputs[0])
    ramps=N('ShaderNodeValToRGB');ramps.location=(-436,635)
    cr=ramps.color_ramp
    cr.elements[0].position=.251;cr.elements[0].color=rgb(.023)
    cr.elements[1].position=.821;cr.elements[1].color=rgb(.287)
    for pos,x in [(.342,.036),(.372,.238),(.462,.306),(.582,.337),(.631,.312),(.648,.221),(.683,.017),(.734,.064)]:
        cr.elements.new(pos).color=rgb(x)
    L(n.outputs['Fac'],ramps.inputs[0]);L(ramps.outputs[0],b.inputs['Base Color'])
    mat('Gasket',.014,.094,.49,.087,65.)
    mat('Cab vinyl',.028,.051,.42,.091,124.,grain=.47)
    mat('Cast trim',.232,.821,.277,.039,64.,grain=.366)
    mat('Recess black',.007,.37,.214,.014,45.,grain=.137)
    mat('Opaline',.455,.12,.391,.093,129.,grain=.441)
    mat('TLC ink',.011,.111,.332,.077,34.,grain=.619)
    mat('Taxi grey',.177,.443,.329,.071,73.,grain=.449)
    mat('Checker alternate',.191,.215,.459,.083,43.,grain=.759)
def facegrid(n,coord,ni,nj,mat,p,smooth=True,flip=False,thickness=0.,bevel=0):
    pts=[];faces=[]
    for j in range(nj+1):
        for i in range(ni+1):
            pts.append(coord(i/ni,j/nj))
            if i*j==0:continue
            f=len(pts)-1;q=(f-ni-2,f-ni-1,f,f-1)
            faces.append(q[::-1] if flip else q)
    o=mesh(n,pts,faces,mat,p,smooth=smooth)
    if thickness:
        t=o.modifiers.new('Seam depth','SOLIDIFY');t.thickness=thickness;t.offset=-1.
    if bevel:
        t=o.modifiers.new('Edge fillet','BEVEL');t.width=bevel;t.segments=2
    return o
def car_trim(n,pts,t,m,p,closed=False):
    return curve(n,pts,t,m,p,cyclic=closed,res=1)
def cab(p):
    section('02    ·    驾驶室／车顶／车窗')
    a=group('Canopy   /   车顶总成',p=p)
    # Crown and shoulders
    def crown(s,t):
        u=s*2.-1;v=t*2.-1
        width=.712-.028*v*v
        y=mix(-.462,1.033,t)-.06*u*u*v
        z=1.453-.042*v*v-.052*u*u-.036*u**8
        return (u*width,y,z)
    facegrid('Crowned roof',crown,66,71,M,a,thickness=.021,bevel=.004)
    for i in (-1,1):
        u=(i+1)*.5
        car_trim('Rain gutter',[crown(u,j/31) for j in range(32)],.0181,M,a)
        car_trim('Piping',[(x+.0144*i,y,z-.004) for x,y,z in (crown(u,j/31) for j in range(32))],.0058,STEEL,a)
    for end in [0,1]:
        sign=2*end-1
        def glass(s,t):
            u=2*s-1
            v=crown(s,end)
            x=mix(u*.862,v[0],t)
            y=mix((-1.113+.116*u*u) if not end else (1.71-.081*u*u),v[1],t)
            z=mix(.911+.022*u*u if not end else .963-.008*u*u,v[2],t)
            r=4*t*(1-t)
            return (x,y+.041*r*sign,z+.047*r)
        facegrid('Laminated windshield' if not end else 'Backlight',glass,58,24,PANE,a,flip=bool(end),thickness=.009)
        for i in (0,1):
            pts=[glass(i,j/23) for j in range(24)]
            car_trim('Windscreen surround',pts,.036,M,a)
            car_trim('Rubber',[(x-.023*(i*2-1),y+sign*.024,z+.009) for x,y,z in pts],.012,TRIM,a)
            car_trim('Belt',[glass(j/63,i) for j in range(64)],.0143,TRIM,a)
        if not end:
            for j in (0,1):
                s=j*.433+.075
                x=glass(s,.012)
                tip=glass(s+.207,.103)
                rod('Wiper stem',x,tip,.0087,BLACK,12,a)
                car_trim('Wiper blade',[glass(s+.05+.315*i/10,.086+.023*sin(i*pi/10)) for i in range(11)],.0096,TRIM,a)
                cyl('Fluid nozzle',(-.646+j*.694,-1.136,.935),.017,.011,BLACK,16,a)
        else:
            for j in range(12):
                car_trim('Demister',[glass(i/25,j*.066+.07) for i in range(26)],.0016,STEEL,a)
    # Side windows with their own frames, quarter lights, cap and B pillar
    for sg in (-1,1):
        l=group('Driver side' if sg<0 else 'Passenger side',p=a)
        def side(y,z):
            t=bound((z-.886)/.481)
            x=.878-.148*t-.034*t*t-.011*y*y+.022*(1.-(2*t-1)**2)
            return (sg*x,y,z)
        def sideglass(s,t,bot,top):
            ya,za=bot[0];yb,zb=bot[1];yc,zc=top[0];yd,zd=top[1]
            return side(mix(mix(ya,yb,s),mix(yc,yd,s),t),mix(mix(za,zb,s),mix(zc,zd,s),t)+.011*t*4*s*(1-s))
        for j,(low,high) in enumerate([(((-1.026,.902),(.244,.896)),((-.403,1.349),(.244,1.37))),(((.302,.899),(1.046,.924)),((.302,1.371),(.931,1.344))),(((1.074,.933),(1.554,.956)),((.961,1.332),(1.036,1.298)))]):
            fn=lambda s,t:sideglass(s,t,low,high)
            facegrid(('Front window','Rear window','Quarter light')[j],fn,24,17,PANE,l,flip=sg<0,thickness=.009)
            pts=[fn(i/19,0) for i in range(20)]+[fn(1,i/16) for i in range(1,17)]+[fn(1-i/19,1) for i in range(1,20)]+[fn(0,1-i/16) for i in range(1,16)]
            car_trim('Seal',pts,.0161,TRIM,l,True)
            car_trim('Brightwork',[(x+sg*.008,y,z-.006) for x,y,z in pts],.009,ALU,l,True)
        for j,(b,t,ma) in enumerate([(((-1.081,.897),(-1.011,.9)),((-.464,1.356),(-.383,1.35)),M),(((.226,.892),(.319,.891)),((.197,1.379),(.31,1.377)),BLACK),(((1.53,.941),(1.737,.924)),((.983,1.34),(1.047,1.356)),M)]):
            facegrid('Pillar '+str(j+1),lambda s,v:sideglass(s,v,b,t),4,14,ma,l,flip=sg<0,thickness=.035,bevel=.004)
        car_trim('Lower gasket',[side(-1.093+j*.086,.899+.027*max(0.,j-15)/15) for j in range(33)],.019,TRIM,l)
        car_trim('Roof edge',[side(-.449+j*.047,1.351+.021*sin(j*pi/31)) for j in range(32)],.024,M,l)
        g=group('Wing mirror',(.873*sg,-.819,.945),p=l)
        beam('Strap',(0,0,-.021),(.116*sg,0,.004),.056,.061,BLACK,.012,g)
        ball('Cover',(.169*sg,-.017,.054),(.129,.067,.068),M,28,g,(0,0,sg*16))
        ball('Edge',(.167*sg,.008,.056),(.117,.049,.064),TRIM,28,g,(0,0,sg*16))
        ball('Mirror',(.167*sg,.036,.057),(.104,.023,.059),CHROME,28,g,(0,0,sg*16))
    # Cabin interior
    for j in [-1,1]:
        box('Headrest',(.41*j,-.166,1.141),(.253,.14,.217),'Cab vinyl',.064,a,(9,0,0),3)
        box('Front seat',(.402*j,-.144,.772),(.552,.202,.578),'Cab vinyl',.082,a,(-7,0,0),3)
        rod('Spindle',(.41*j,-.171,1.026),(.41*j,-.166,1.139),.016,STEEL,12,a)
    torus('Steering wheel',(-.398,-.621,.915),.166,.019,TRIM,44,a,(58,0,0))
    box('Dashboard',(0,-.94,.85),(1.655,.289,.16),'Cab vinyl',.052,a)
    box('Partition',(0,.247,.86),(1.588,.033,.529),BLACK,.011,a)
    box('Rear seats',(0,1.241,.832),(1.53,.349,.504),'Cab vinyl',.078,a)
    cyl('Roof mount',(.528,-.238,1.397),.042,.023,TRIM,32,a,(3.7,7.,0),.007)
    torus('Grommet',(.528,-.238,1.409),.037,.0062,BLACK,28,a,(3.7,7.,0))
    r=random.Random(59)
    for j in range(55):
        x=r.uniform(-.653,.655);y=r.uniform(-.438,.551)
        u=x/.71;v=2.*(y+.462)/1.495-1.;z=1.453-.042*v*v-.052*u*u-.036*u**8
        size=r.uniform(.0012,.0058)
        ball('Rain bead',(x,y,z),(size,size*1.503,size*.533),GLASS,9,a)
    return a

# Sign typography is a disconnected lattice of actual diodes.
DIGITS={
 '2':['0111110','1111111','0001111','0011110','0111100','1111111','1111111'],
 'Z':['1111111','0000111','0001110','0011100','0111000','1110000','1111111'],
 '6':['0011111','0110000','1100000','1111110','1100011','1100011','0111110'],
 '0':['0111110','1100011','1101011','1110111','1101011','1100011','0111110'],
 '9':['0111110','1100011','1100011','0111111','0000011','0000110','1111100'],
 '/':['0000011','0000110','0000110','0001100','0011000','0011000','0110000']}
def number(n,code,x,m,g):
    cell=.00727;vertices=[];faces=[]
    stencil=DIGITS[code]
    if G.lo==694:
        # Discrete 14x14 display cells. Keep a round edge on the upper right of 2.
        stencil={
            '2':['01111111111100','11111111111110','11111111111111','11111111111111','00000000011111','00000001111110','00000011111100','00000111111000','00001111110000','00111111100000','01111111000000','11111111111111','11111111111111','01111111111111'],
            '6':['00011111111110','00111111111111','01111111111111','01111000000000','11110000000000','11111111111100','11111111111110','11111111111111','11111000011111','11111000011111','01111000011111','01111111111110','00111111111110','00011111111100'],
            '0':['00011111111000','00111111111100','01111111111110','11110011111111','11110001111111','11111000111111','11111100011111','11111110011111','11111111001111','11111111100111','11111000001111','01111111111110','00111111111100','00011111111000'],
            '9':['00111111111000','01111111111100','01111111111110','11111000011111','11111000011111','11111000011111','11111111111111','01111111111111','00111111111111','00000000001111','00000000011110','11111111111110','11111111111100','01111111111000']}[code]
    for j,row in enumerate(stencil):
        for i,bit in enumerate(row):
            if bit!='1':continue
            for it,jt in ((-.25,-.25),(-.25,.25),(.25,-.25),(.25,.25)):
                if G.lo==694:
                    if it>0 or jt>0:continue
                    px=(i-6.5)*cell*.5;pz=(6.5-j)*cell*.5;r=.00193
                else:
                    px=(it+i-3)*cell;pz=(3-j+jt)*cell;r=.001869
                k=len(vertices)
                for ii in range(8):
                    a=TAU*ii/8
                    vertices.append((px+r*cos(a),0,pz+r*sin(a)))
                faces.append(tuple(range(k,k+8)))
    return mesh(n,vertices,faces,m,g,(x,-.074,.086))
def roofsign(p):
    section('03    ·    顶灯／点阵时码与值班灯')
    a=group('TAXI   /   顶灯',(0,.17,1.452),p=p)
    a.scale.z=1.018
    a['lamp_code']='26 / 09' if G.lo==694 else 'Z6 / 09'
    for i in [-1,1]:
        box('Roof foot',(i*.259,0,.001),(.151,.159,.028),TRIM,.012,a)
        box('Base pad',(i*.243,0,.011),(.188,.155,.026),BLACK,.004,a)
    box('Plinth',(0,0,.02),(.698,.182,.031),BLACK,.007,a)
    xz=[(-.341,.034),(-.315,.131),(-.285,.163),(.278,.163),(.302,.149),(.34,.034)]
    plate('Translucent meter',xz,.139,BLACK,a,b=.008)
    box('Lens face',(0,-.069,.093),(.524,.007,.113),'Recess black',.002,a)
    for sg in [-1,1]:
        g=group('End housing',(sg*.291,.001,.017),p=a)
        plate('Phenolic cover',[(sg*x,z) for x,z in [(-.028,.022),(-.026,.141),(.002,.141),(.025,.123),(.049,.022)]],.144,'Cast trim',g,b=.007)
        for x in [.266,.153]:
            box('Divider',(sg*x,-.075,.087),(.008,.01,.103),BLACK,.002,a)
        for j in [-1,1]:
            cyl('Thumb screw',(sg*.259,j*.061,.163),.007,.004,ALLOY,8,a)
        mm=emit('Duty '+str(sg),1.769,.139,.411)
        if sg<0:power(mm,(696,2.66),(702,1.74),(704,.073),(708,.037),(711,.052),(713,1.841),(734,1.932))
        for j,t in enumerate(['OFF','DUTY']):
            type3(t,t,(sg*.212,-.075,.103-j*.027),.038,mm,'FiraSans-Medium',a,stretch=.967,depth=.0003,tracking=1.01)
        for k in range(3):box('Understroke',(sg*.212,-.076,.039+.0037*k),(.095,.001,.0024),mm,.0002,a)
        box('Signal noise / bar',(sg*.207,-.076,.068),(.096,.001,.00143),mm,.00012,a)
        box('Extra septum',(sg*.148,-.077,.091),(.012,.014,.108),'Recess black',.002,a)
    mm=emit('Dispatch matrix',3.,.24,.681)
    power(mm,(694,0.),(695,.041),(697,4.19),(701,2.2),(719,2.41),(738,3.836),(767,4.),(781,6.31),(792,2.23),(803,.281))
    for x,t in [(-.11,'2' if G.lo==694 else 'Z'),(-.063,'6'),(.063,'0'),(.109,'9')]:
        letter=number('Matrix  '+t,t,x,mm,a);letter.scale=(.834,1.,.979)
    if G.lo==694:
        # Independent scan streak and its reflection in the cover glass.
        contact=emit('Row contact',.6,.13,.47)
        power(contact,(694,.0),(697,1.261),(704,.73),(709,1.217),(720,.974),(727,.673),(735,.773))
        for j,z in enumerate([.052,.073]):
            seg=box('Moving scan trace',(0,-.078,z),(.292,.0004,.00071 if j else .00116),contact,.00006,a)
            loc(seg,(694,(0,-.078,z)),(707,(0,-.078,z+.0031)),(722,(0,-.078,z-.0037)),(735,(0,-.078,z+.0017)))
        power(mm,(694,.0),(695,.009),(697,3.771),(702,2.799),(715,3.189),(734,4.117))
    o=box('Matrix  /',(.0007,-.074,.085),(.0081,.0012,.056),mm,.0004,a)
    rotate(o,(694,(0,0,0)),(709,(0,0,0)),(711,(0,7,0)),(713,(0,32,0)),(716,(0,31,0)))
    scale(o,(696,(1,1,.01)),(697,(1,1,.104)),(700,(1,1,.663)),(708,(1,1,.812)),(713,(1,1,1.)))
    loc(o,(697,(.0,-.074,.067)),(699,(.0,-.074,.086)),(713,(.0,-.074,.086)))
    for j in range(3):
        box('Understroke',(0,-.074,.04+j*.0034),(.285,.001,.00236),mm,.0001,a)
    for sg in [-1,1]:
        q=emit('Shutter  '+str(sg),4.18,.461)
        power(q,(694,6.85),(696,4.42),(698,1.475))
        chip=box('Start-up scan',(sg*.089,-.075,.092),(.092,.002,.103),q,.001,a)
        loc(chip,(694,(sg*.088,-.075,.093)),(697,(sg*.131,-.075,.093)),(699,(sg*.136,-.075,.093)))
        scale(chip,(694,1.),(696,(.918,1.,.99)),(697,(.337,1.,.964)),(699,.00001))
    for j in [-1,1]:
        box('Acrylic trim',(0,j*.074,.147),(.571,.009,.014),'Black oxidation',.002,a)
    type3('Rear plate','N Y C   ‧   T A X I',(0,.076,.091),.058,mm,'FiraSans-Heavy',a,(90,0,180),.964)
    return a

def profile(y):
    knots=[(-2.56,.698,.727),(-2.497,.831,.782),(-2.316,.898,.821),(-1.977,.93,.865),(-1.53,.952,.912),(-1.06,.932,.934),(-.906,.926,.936),(-.12,.932,.927),(.836,.926,.943),(1.397,.941,.967),(1.842,.923,.968),(2.243,.878,.937),(2.493,.846,.918),(2.561,.788,.884)]
    for i in range(1,len(knots)):
        ya,a,b=knots[i-1];yb,c,d=knots[i]
        if y<=yb:return mix(a,c,bound((y-ya)/(yb-ya))),mix(b,d,bound((y-ya)/(yb-ya)))
    return knots[-1][1:]
def outline(y):
    h=.229+.071*bound((abs(y)-2.237)/.33)
    for a in (-1.579,1.442):
        d=abs(y-a)
        if d<.431:h=.373+.436*sqrt(1.-(d/.431)**2)
    return h
def flank(sg,y,z):
    x,top=profile(y);q=(z-.23)/.682
    bulge=.04*sin(q*pi)-.04*q**6
    return sg*(x+bulge),y,z
def body(p):
    section('01    ·    车身钣金与轮拱')
    a=group('Sedan  /  承载式车身',p=p)
    facegrid('Formed panels',lambda s,t:roofline(s,-2.561+5.12*t),69,137,M,a,thickness=.014)
    for sg in [-1,1]:
        layer=group('LH panels' if sg<0 else 'RH panels',p=a)
        def contour(s,t):
            y=mix(-2.56,2.56,s);top=profile(y)[1]
            return flank(sg,y,mix(outline(y),top-.057,t))
        facegrid('Fender skins',contour,366,28,M,layer,flip=sg<0,thickness=.023)
        for axle in (-1.579,1.442):
            g=group('Wheel well',(0,axle,.371),p=layer)
            def well(s,t):
                ang=mix(-.307,pi+.31,s);x=mix(.47,.966,t)
                return sg*x,.427*cos(ang),.434*sin(ang)
            facegrid('Liner',well,52,8,TRIM,g,flip=sg>0,thickness=.009)
            cyl('Recessed wall',(sg*.516,0,-.014),.426,.091,'Gasket',50,g,(0,90,0))
            lip=[]
            for j in range(49):
                t=mix(-.241,pi+.24,j/48);y=axle+.431*cos(t);z=.373+.433*sin(t)
                x=flank(sg,y,z)[0];lip.append((x,y,z))
            car_trim('Lip',lip,.011,M,layer)
            car_trim('Wheel arch inner',[(x-sg*.043,y,z-.009) for x,y,z in lip],.018,BLACK,layer)
        for k in range(3):
            path=[]
            for j in range(22):
                z=.239+j*.032
                y=(-1.069+.106*cos(j*.15) if k==0 else .217+.027*cos(j*.124) if k==1 else 1.016-.024*cos(j*.139)+.079*smooth(.768,.897,z))
                x,_,_=flank(sg,y,z)
                path.append((x+sg*.004,y,z))
            car_trim('Door gap',path,.0057,TRIM,layer)
        for y in [-.044,.902]:
            x=flank(sg,y,.824)[0]
            box('Recess',(x+sg*.007,y,.824),(.026,.184,.061),TRIM,.011,layer)
            box('Pull handle',(x+sg*.022,y,.834),(.041,.151,.023),STEEL,.007,layer)
            cyl('Lock',(x+sg*.022,y+.067,.791),.016,.012,CHROME,20,layer,(0,90,0))
        for ya,yb in [(-2.496,-2.036),(-1.119,1.004),(1.916,2.461)]:
            for z,st,mt in [(.432,.016,TRIM),(.449,.009,ALU),(.463,.005,BLACK)]:
                car_trim('Buffer trim',[flank(sg,mix(ya,yb,j/29),z) for j in range(30)],st,mt,layer)
        box('Sill plate',(sg*.891,-.031,.243),(.113,2.206,.118),BLACK,.019,layer)
        car_trim('Sill accent',[(sg*.957,-1.061,.283),(sg*.948,1.001,.283)],.011,ALLOY,layer)
        car_trim('Hood seam',[roofline(.5+sg*.344,-2.427+.047*j) for j in range(31)],.004,TRIM,layer)
        car_trim('Hood crown',[roofline(.5+sg*.319,-2.467+.046*j) for j in range(31)],.0087,M,layer)
        car_trim('Trunk',[roofline(.5+sg*.326,1.634+.039*j) for j in range(23)],.004,TRIM,layer)
        # Passenger markings and license block.
        l=group('Hack license / 贴字',(.973*sg,.0,.621),(0,0,sg*90),layer)
        type3('Wordmark','NYC',(-sg*.473,-.007,.032),.188,'TLC ink','Montserrat-Black',l,stretch=1.,tracking=.911)
        type3('Sub-mark','TAXI',(-sg*.482,-.008,-.094),.062,'TLC ink','Montserrat-Bold',l,tracking=1.232)
        rim('Rate card',(sg*.592,-.007,.019),.574,.198,.019,.008,'TLC ink',l)
        for i,text in enumerate(['C I T Y   /   F A R E   0 9','TLC   5 8 4 3 1   •   NYC','METERED   24   HOURS']):
            type3('Rates',text,(sg*.593,-.009,.079-i*.058),.042,'TLC ink','FiraSans-Heavy',l,tracking=1.11)
        type3('Fleet no.','Z609',(-sg*1.126,-.011,.137),.081,'TLC ink','Montserrat-Black',l,tracking=1.02)
        for i in range(42):
            y=-1.124+i*.054
            for j in range(2):
                if (i+j)%2:continue
                z=.858+j*.031;x=flank(sg,y,z)[0]+sg*.008
                box('Chequer',(x,y,z),(.009,.052,.031),'TLC ink',.0006,layer)
    box('Underbody',(0,0,.372),(1.064,4.484,.361),'Chipped black',.073,a,seg=3)
    box('Door backing',(0,-.031,.533),(1.833,2.098,.493),TRIM,.054,a)
    box('Cab floor',(0,0,.811),(1.681,3.361,.086),'Cab vinyl',.018,a)
    box('Oil sump',(0,-1.431,.19),(.57,.697,.144),BLACK,.026,a)
    for i in range(7):box('Fin',(i*.062-.189,-1.451,.116),(.012,.658,.027),IRON,.002,a)
    rod('Tailpipe',(-.473,.23,.203),(-.432,2.553,.23),.043,ALLOY,24,a)
    cyl('Muffler',(-.42,2.053,.217),.109,.609,ALLOY,28,a,(90,0,0),.019)
    return a
def roofline(s,y):
    s=s*2-1
    w,top=profile(y)
    xx=abs(flank(1,y,top-.057)[0])
    return s*xx,y,top-.017*s*s-.04*s**12

def nose(p,lit):
    section('04    ·    格栅／保险杠／灯组与独立光束')
    a=group('Front fascia',p=p)
    # Curved and stacked bumper, complete grille including chrome separators
    box('Fascia infill',(0,-2.287,.546),(1.682,.519,.426),M,.071,a,seg=5)
    box('Return',(0,-2.463,.381),(1.644,.276,.212),M,.072,a,seg=4)
    for j in (-1,1):
        box('Wrap trim',(j*.807,-2.309,.411),(.134,.443,.235),M,.054,a,(0,0,-j*8),3)
        box('Rubber bumper',(j*.818,-2.335,.421),(.124,.42,.054),TRIM,.022,a,(0,0,-j*8))
    for z,r,m in [(.299,.024,TRIM),(.293,.007,ALLOY),(.423,.019,TRIM),(.447,.009,ALLOY)]:
        car_trim('Lip',[(x,-2.602+.088*(x/.821)**4,z) for x in np.linspace(-.817,.817,32)],r,m,a)
    box('Recess',(0,-2.541,.64),(.874,.061,.264),'Recess black',.043,a,seg=4)
    rim('Grille',(0,-2.574,.645),.851,.237,.044,.011,'Cast trim',a)
    for i in range(37):
        x=-.391+i*.02173
        box('Grille slat',(x,-2.586+.016*(x/.42)**2,.64),(.005,.019,.207),ALLOY,.001,a)
    for j in range(6):
        z=.531+j*.043
        car_trim('Mesh',[(x,-2.591+.017*(x/.41)**2,z) for x in np.linspace(-.39,.39,12)],.0034,STEEL,a)
    ball('Medallion',(0,-2.608,.647),(.076,.013,.032),CHROME,24,a)
    ball('Badge',(0,-2.615,.647),(.063,.016,.025),BLACK,24,a)
    box('License surround',(0,-2.608,.365),(.351,.041,.179),TRIM,.014,a)
    box('License card',(0,-2.631,.365),(.314,.015,.15),'Opaline',.007,a)
    type3('License','Z6 - 09',(0,-2.642,.365),.094,'Ink','FiraSans-Heavy',a,stretch=.946)
    type3('City','NEW YORK',(0,-2.641,.423),.021,'Ink','Montserrat-Bold',a,tracking=1.32)
    type3('Fleet','TAXICAB',(0,-2.641,.309),.019,'Ink','Montserrat-Bold',a,tracking=1.45)
    for j in (-1,1):
        n='Left' if j<0 else 'Right'
        g=group(n+' headlight   /    独立大灯',(j*.629,-2.504,.632),rot=(0,0,j*11.374),p=a)
        box('Lens bezel',(0,0,0),(.404,.124,.218),TRIM,.052,g,seg=4)
        box('Reflector',(0,-.057,0),(.378,.051,.177),ALU,.024,g,seg=4)
        mm=emit(n+'  •  远光灯',16.4 if lit else .017,.438,.247)
        if lit:
            power(mm,(736,7.93),(747,11.3),(762,16.8),(774,14.1),(783,23.8),(796,12.),(813,5.9))
        for x,r in [(-.071*j,.076),(.071*j,.062)]:
            cyl('Reflector well',(x,-.078,.003),r,.027,CHROME,36,g,(90,0,0),.007)
            torus('Lens rim',(x,-.093,.003),r*.901,.006,ALU,34,g,(90,0,0))
            ball('Lamp',(x,-.097,.003),(r*.86,r*.211,r*.886),mm,24,g)
        box('Corner marker',(j*.166,-.082,0),(.033,.012,.134),'Opaline',.006,g)
        for k in range(18):
            x=-.156+k*.0183
            box('Lens rib',(x,-.114,0),(.002,.003,.131),ALU,.0008,g)
        if not lit:continue
        q=group('Aim / 光轴',(0,-.142,0),rot=(0,0,-j*10.6),p=g,c=G.fx)
        rotate(q,*[(f,(pitch,0,-j*10.6)) for f,pitch in [(736,-2.41),(751,-1.66),(758,-3.4),(769,-1.75),(777,-7.213),(782,-6.697),(791,-2.997),(813,-.413)]])
        sp=spot(n+'  •  基础光',(0,0,0),(0,-6.32,-1.17),512,31,.071,.636,q)
        power(sp,(736,216),(752,221),(769,396),(781,506),(795,271),(812,174))
        point(n+'  •  Lens',(0,-.023,0),3.752,.077,q)
        target=group('Falloff',(0,-7.68,-1.553),p=q,c=G.fx)
        for idx in range(2):
            o=fx(n+' light shaft','shaft',(0,0,0),q,b_x=0.,b_y=0.,b_z=0.,reach=5.679-idx*1.34,slope=.093+idx*.095,soft=.896,radius=.062+idx*.016,amount=[(736,.386/(idx+1)),(751,.29/(idx+1)),(757,.177/(idx+1)),(766,.226/(idx+1)),(775,.189/(idx+1)),(785,.25/(idx+1)),(791,.414/(idx+1)),(806,.353/(idx+1))])
            o['link_to']=target
        for k in range(4):
            eye=group('Filtered rays',(.34*cos(k*4.266),-5.68,-.921-k*.204),p=q,c=G.fx)
            o=fx(n+' split beams','shaft',(.023*sin(k*5.239),0,.022*cos(k*5.311)),q,b_x=0.,b_y=0.,b_z=0.,reach=4.345-.293*k,slope=.0285+.0275*sin(5.41*k),soft=.467,radius=.023,amount=[(736,.196),(756,.1),(766,.037),(777,.031),(788,.209),(806,.237)])
            o['link_to']=eye
        fx('Lamp haze','vapor',(0,-.024,.016),p=q,w=.736,h=.458,spread=.078,speed=.087,seed=106+j,amount=[(737,.073),(749,.093),(757,.317),(768,.339),(774,.348),(778,.384),(790,.191),(804,.159)])
    box('Rear end',(0,2.289,.582),(1.666,.603,.576),M,.048,a)
    box('Bumper',(0,2.468,.396),(1.731,.347,.22),M,.079,a)
    box('Rubber',(0,2.608,.431),(1.721,.087,.078),TRIM,.043,a)
    for j in (-1,1):
        box('Tail light',(j*.59,2.559,.706),(.44,.099,.18),'Rotary disk',.021,a,(0,0,-j*9))
    return a
def sedan(lit=True):
    alloys();finishes()
    p=group('00   •   Chassis / 整车',(0,0,0),c=G.ctrl)
    body(p);cab(p);sign=roofsign(p);nose(p,lit)
    return p,sign
def taxi_beacon():
    s=rig('20  •  出租车顶灯',694,735,64,.0021)
    s['grain']=.582;s['exposure']=-.402;s['contrast']=1.053;s['glare']=1.143;s['vignette']=.293
    s.cycles.adaptive_threshold=.048;s.cycles.adaptive_min_samples=8
    p,meter=sedan(False)
    meter.location.y=.384
    coat=bsdf(M);coat.inputs['Coat Roughness'].default_value=.194;coat.inputs['Coat Weight'].default_value=.149
    t=material(M).node_tree
    bump0=next(a for a in t.nodes if a.type=='BUMP')
    bump0.inputs['Distance'].default_value=.00171
    bump0.inputs['Strength'].default_value=.812
    t.links.new(bump0.outputs[0],coat.inputs['Coat Normal'])
    roll=next(a for a in t.nodes if a.type=='MAP_RANGE')
    roll.inputs['To Min'].default_value=.179
    roll.inputs['To Max'].default_value=.391
    for m in ['Dispatch matrix','Duty 1','Duty -1','Row contact']:
        if hasattr(material(m).cycles,'emission_sampling'):material(m).cycles.emission_sampling='NONE'
    a=next(a for a in t.nodes if a.type=='TEX_NOISE' and a.location[1]>500);a.inputs['Scale'].default_value=5.188
    # Regions of exposed steel discarding part of the reflected topcoat.
    rng=random.Random(2609)
    for j in range(36):
        th=rng.uniform(-.165,.116);x=.36+th*.628+rng.gauss(0,.019);y=-.231-th
        v=(y+.462)*2/1.495-1;u=x/(.712-.028*v*v)
        z=1.453-.042*v*v-.052*u*u-.036*u**8+.00086
        r=rng.uniform(.002,.016)
        ball('Flaked edge',(x,y,z),(r,r*rng.uniform(.47,1.4),r*.107),'Chipped black',11,p,(4.1,4.6,rng.uniform(-62,36)))
    section('05    ·    远处街道与扫过的灯影')
    mat('Back alley',.024,.14,.481,.18,8.,grain=.73)
    for j in range(5):
        x=-6+j*3.072
        box('Tower',(x,8.936,-1.191),(3.01,1.131,10.64),'Back alley')
        for h in [1.63,2.152]:
            box('Ledge',(x,8.356,h),(3.06,.299,.289),BLACK)
        for k in range(4):
            xx=x-1.106+k*.687
            box('Window frame',(xx,8.284,.303),(.547,.277,1.878),IRON)
            box('Window',(xx,8.129,.302),(.471,.039,1.543),'White' if (7*j+k)%6==1 else GLASS)
    for k in range(7):
        x=-4.66+1.626*k
        pole('Lamp',(x,4.886,-2.407),2.812,.062)
        lantern=ball('Far lamp',(x,4.886,.573),(.096,.099,.264),'Arc' if k%3==2 else WHITE,24)
        if k%2==0:point('Distant light',(x,4.451,.596),7.1,.062)
    box('Overpass pavement',(0,3.539,-.22),(28.27,14.14,.414),'Damp')
    for i in range(2):cord('Overhead wire',(-9.,4.511+i*.037,1.164-i*.31),(7.46,1.361+i*.077,3.742+i*.329),.673,.009,BLACK)
    for f,yaw,elev,w,u,v,d,rol in [(694,26.2,13.16,1.527,.573,.294,2.269,.56),(698,21.831,11.465,1.557,.509,.298,2.319,.19),(707,15.6,15.36,1.671,.387,.347,2.52,-3.2),(715,9.624,13.081,1.782,.421,.384,2.676,-4.81),(723,16.441,13.53,1.861,.437,.381,2.737,-3.327),(735,23.296,14.27,1.91,.502,.34,2.806,-4.58)]:
        camera(yaw-1.7,elev+2.384,w*.999,u+.012,v-.013,(0,.397,1.541),dist=d,roll=rol-1.57,frame=f,aperture=.686)
    for f,di in [(694,2.207),(698,2.261),(707,2.412),(715,2.581),(723,2.657),(735,2.726)]:
        G.cam.data.dof.focus_distance=di;G.cam.data.dof.keyframe_insert(data_path='focus_distance',frame=local(f))
    s.render.motion_blur_shutter=.188
    custom(s,'exposure',(694,-.493),(697,-.581),(702,-.451),(710,-.379),(720,-.436),(735,-.512))
    for i in range(4):
        x=.813+1.047*i
        cyl('Column',(x,3.336,.218),.051,3.846,BLACK,16)
        cyl('Lamp',(x,3.337,.372),.068,.311,'White' if i%2 else 'Dull',24)
    board('Depth haze','sky',.347,.223,near=3.916,fall=3.137,w=.449,h=.594,hot=.571,cold=.057,bokeh=.0193,height=.503,spread=1.107,amount=.97,speed=.389)
    board('Backlit smoke','vapor',.277,.091,w=.417,h=.221,amount=.067,seed=78,speed=.23)
    area('Long softbox',(.149,-.719,2.783),(.247,.191,1.401),1.07,1.133,.193)
    area('Roof edge',(-1.096,1.822,1.745),(0,.37,1.419),.231,.119,.067)
    area('Right streak',(.489,1.957,1.883),(.291,.561,1.429),.171,.429,.071)
    area('Reverse window',(-1.766,-1.612,1.829),(-.45,.138,1.511),.717,.76,.49)
    a=area('Glancing reflections',(.19,1.214,1.783),(0,.0,1.43),4.163,.104,.157)
    tracking(a,[(694,((1.339,.691,1.818),(.302,-.212,1.383))),(700,((.461,.926,1.82),(.003,.034,1.401))),(706,((.139,1.441,1.698),(-.168,.124,1.411))),(711,((-.611,2.043,1.853),(-.431,.493,1.414)))])
    power(a,(694,1.391),(703,1.831),(712,.107),(725,.082))
    for j in [-1,1]:
        q=area('Window '+str(j),(.811+j*.161,.549,1.891),(0,-.132,1.431),4.1,.081,.101)
        tracking(q,[(694,((1.11+j*.197,.463,1.894),(.259,-.226,1.389))),(701,((.393+j*.093,.786,1.878),(.041,-.191,1.434))),(709,((-.329+j*.21,1.137,1.844),(-.197,.031,1.41))),(718,((-.837+j*.132,1.522,1.894),(-.516,.12,1.374)))])
        power(q,(694,.461),(704,.862),(712,.14),(717,.016))
    area('Glass reflection',(.584,-1.074,3.311),(0,-.641,1.311),1.23,.73,.993)
    area('Windshield edge',(-.867,-2.228,2.517),(-.15,-.793,1.091),4.31,.427,1.88)
    # Spill from three animated rectangular windows travelling over the curved roof.
    for j in range(3):
        lamp=spot('Crosswalk • window '+str(j),(.318,-.133,2.171),(.312,-.164,1.43),4.3,12.,.011,.593)
        tracking(lamp,[(f,((x-.131,-.617,1.97),(x,y,1.439))) for f,x,y in [(694,.242+.251*j,-.181+.071*j),(698,.011+.223*j,-.174+.056*j),(702,-.362+.25*j,-.091+.044*j),(706,-.592+.281*j,-.177-.041*j),(710,-.819+.254*j,-.121-.016*j)]])
        power(lamp,(694,87.9),(698,106.41),(702,89.23),(707,23.64),(712,.19),(715,.013))
    for i in range(3):
        lamp=spot('Reflected stripes  '+str(i),(.19,-.55,2.211),(.185,-.19,1.438),6.,16.4,.013,.611)
        tracking(lamp,[(f,((x+.251,-.916,1.937),(x,y-.088*i,1.421))) for f,x,y in [(698,.37+.221*i,.021),(703,.097+.157*i,.104),(709,-.274+.114*i,.137),(715,-.731+.164*i,.231)]])
        power(lamp,(698,.01),(701,26.5),(704,167.36),(708,122.71),(711,30.71),(715,.011))
    rim=area('Back roof rim',(-.101,1.091,1.659),(-.107,.447,1.437),2.91,1.097,.044)
    power(rim,(694,1.54),(706,1.37),(712,1.16),(718,.86),(735,1.48))
    area('L edge • still',(-.691,.56,1.779),(-.52,.354,1.437),.071,.51,.113)
    area('R edge • still',(.55,.61,1.761),(.45,.246,1.439),.093,.51,.113)
    # A travelling white strip in the upper corner of the roof follows the camera.
    for j in [-1,1]:
        blade=area('Canopy • corner',(.58*j,1.786,1.774),(.377*j,.431,1.421),2.11,.535,.017)
        power(blade,(694,.127),(702,.116),(708,.036),(713,.036),(719,.037),(726,.04),(735,.027))
    for j in range(3):
        catch=area('Trace • curb',(-.773+.211*j,.991,1.618),(-.381,.413,1.468),2.371,.041,.114)
        power(catch,(694,.018),(699,.037),(708,.001),(715,.001),(721,.002),(735,.001))
    # Narrow strips visible only in the clear coat. A second light picks up the gutter.
    from pedal import catchlight
    for j in [-1,1]:
        x=j*.422
        curve0=catchlight('Canopy lip '+str(j),(x+.243,1.899,1.647),(x,.736,1.433),.742,.118,3.15)
        power('Reflection  Canopy lip '+str(j),(694,.621),(701,.419),(709,.617),(715,.317),(721,.277),(727,.387),(735,.219))
    catchlight('Corner lamp',(.911,1.886,1.836),(.416,.417,1.473),.327,.039,2.841)
    catchlight('Gutter',(-.694,1.233,1.786),(-.486,.713,1.421),.097,.163,.781)
    # The rear rail of the taxi catches the overhead canopy as a thin, interrupted ribbon.
    for i in range(10):
        side=-1. if i<5 else 1.
        x=(.264+.079*(i%5))*side
        strip=spot('Rear rail • '+str(i),(x+.027,1.119,1.853),(x,.758-.052*(i%5),1.423),1.36,19.31,.051,.661)
        w=9.37+3.041*sin(i*1.879)
        power(strip,(694,w*2.47),(702,w*2.217),(709,w*2.327),(712,w*1.171),(722,w*.76),(728,w*.93),(735,w*.873))
    for o in G.lights.objects:
        if o.name.startswith(('Window ','Reverse window','Glancing reflections','R edge •','L edge •','Glass reflection','Windshield edge','Long softbox')):
            o.data.energy*=.53
    fx('Taxi lamp glass','halation',(0,-.086,.087),meter,width=.057,amount=[(694,.041),(697,.024),(707,.037),(717,.046),(735,.051)])
    board('Ground glass','diffusion',.5,.5,radius=.00228,soft=.29,threshold=.372,flare=.177,halo=.226)
    mark(694,'灯箱亮起');mark(699,'26 • 09');mark(711,'斜线落定');finish(frame=705)

# animation input columns • film frame, translation (m), pitch, bank and heading (deg)
POSES=[[730,-0.2,0.13,0.784,-1,0,61],[736,-.188,0,0.788,-1,2,62],[744,.103,-.067,.613,1.6,-2.3,55],[750,.566,-.082,.737,-2.36,.4,44],[755,1.119,-.19,1.057,-9.87,2.76,24],[763,1.801,-.376,1.128,-10.221,-3.911,14],[769,2.014,-.562,1.178,-9.976,-6.45,7.37],[776,2.023,-.77,.808,-3.751,1.71,2.11],[782,1.937,-1.027,.917,-1.813,4.58,-9.763],[787,1.918,-1.317,1.019,2.41,3.56,-21.16],[793,1.811,-1.581,.964,6.19,3.173,-29.82],[800,1.724,-1.77,.718,10.71,1.47,-32.86],[807,1.711,-1.916,.771,10.177,1.13,-33.15],[814,1.734,-1.99,.776,10.261,.81,-33.97]]

# One toe stays planted until that leg leaves its contact interval.
# f, x, y, z, tilt, turn
STEPS={
'LF':[(735,-.658,-3.021,0,0,65),(743,-.658,-3.021,0,0,65),(746,-.539,-3.1,.212,-18,55),(750,.116,-3.35,.39,-27,34),(754,.528,-3.239,.171,12,27),(756,.572,-3.221,0,0,26),(770,.572,-3.221,0,0,26),(774,.326,-3.209,.287,-17,15),(778,-.513,-3.32,.418,-14,0),(782,-1.336,-2.948,.195,17,-21),(784,-1.481,-2.793,0,0,-28),(814,-1.481,-2.793,0,0,-28)],
'RF':[(735,2.937,.699,.03,0,43),(738,3.316,.61,.381,-28,36),(743,3.957,-.683,.256,19,26),(746,4.124,-1.193,0,0,21),(758,4.124,-1.193,0,0,21),(762,4.28,-1.667,.316,-21,13),(765,4.431,-2.456,.467,-29,10),(769,4.336,-3.017,0,0,6),(782,4.336,-3.017,0,0,6),(786,4.03,-3.418,.43,-26,-3),(789,3.144,-4.13,.55,-12,-9),(793,2.321,-4.668,.189,21,-18),(795,2.174,-4.74,0,0,-19),(814,2.174,-4.74,0,0,-19)],
'LR':[(735,-2.756,-1.453,.02,0,44),(742,-2.756,-1.453,.02,0,44),(746,-2.228,-1.187,.456,-24,28),(750,-1.656,-.051,.267,17,12),(753,-1.349,.281,0,0,6),(768,-1.349,.281,0,0,6),(772,-1.209,.396,.187,-21,4),(776,-.632,.949,.458,-24,-14),(780,.09,1.153,.227,11,-31),(783,.276,1.117,0,0,-37),(815,.276,1.117,0,0,-37)],
'RR':[(735,-.289,2.862,0,0,33),(745,-.289,2.862,0,0,33),(751,1.21,2.685,.386,-26,15),(755,2.658,2.159,.196,11,-1),(758,2.844,2.118,0,0,-6),(763,2.844,2.118,0,0,-6),(768,3.642,1.518,.411,-22,-18),(773,4.155,.74,0,0,-22),(783,4.155,.74,0,0,-22),(787,4.359,.146,.297,-18,-34),(792,4.87,-.807,.343,14,-41),(795,4.836,-1.451,0,0,-39),(814,4.836,-1.451,0,0,-39)]}
def blended(n,a,b,t,off):
    base=group(n+' / dual constrained base')
    for i,target in enumerate([a,b]):
        c=base.constraints.new('COPY_LOCATION');c.target=target;c.influence=t if i else 1.
    return control(n,off,base)
def truss(n,a,b,width,finish='Pitted steel',style=0):
    """The load-bearing channel shares both attachment references with the ram."""
    g=span(n,a,b,1.)
    w=width
    for sign in [-1,1]:
        d=sign*w*.692
        box('Bearing pinch',(d,0,.197),(w*.164,w*.877,.244),finish,w*.041,g)
        for j in [.119,.19,.258]:
            cyl('Bolt',(d*1.136,0,j),w*.074,w*.148,ALLOY,6,g,(0,90,0),.004)
        plate('Splint',[(-w*.542,.126),(-w*.591,.267),(-w*.434,.666),(-w*.265,.817),(-w*.162,.834),(w*.316,.79),(w*.442,.349),(w*.525,.16)],.041,finish,g,(d,0,0),(0,0,90),.007)
        cyl('Clevis',(d,0,.578),w*.094,.347,STEEL,12,g)
        for k in range(4):
            box('Slotted grip',(d*1.157,.01,.323+k*.047),(.019,.144,.017),BLACK,.003,g,(11,0,0))
    box('Core',(0,0,.454),(w*.899,w*.41,.516),BLACK,.012,g)
    box('Keeper',(0,w*.47,.173),(w*1.206,w*.31,.105),ALLOY,.008,g)
    if style:
        for d in [-1,1]:
            x=w*d*.376
            cyl('Secondary piston',(x,-.024,.58),w*.162,.69,BLACK,20,g,b=.004)
            cyl('Collar',(x,-.024,.345),w*.199,.054,STEEL,20,g)
    return g
def leg(chassis,name,side,front):
    s=side;j=front
    section(('05','06','07','08')[['LF','RF','LR','RR'].index(name)]+'    ·    '+name+' / 独立液压支腿')
    y=-1.58 if front else 1.442
    a=control(name+'  01 • Hip',(s*.763,y,.389),chassis)
    b=control(name+'  02 • Knuckle',(s*1.153,y,.186),chassis)
    c=control(name+'  03 • Shoulder',(s*1.721,y,.84),chassis)
    d=control(name+'   04 • Toe',(0,0,0),None,.221)
    e=control(name+'   05 • Brace',(s*.909,y-.228,.619),chassis)
    for f,x,yp,z,tilt,head in STEPS[name]:
        loc(d,(f,(x,yp,z+.013)))
        rotate(d,(f,(tilt,0,head)))
    mat('Struck edge',.337,.59,.364,.073,56.,grain=.439)
    g=sole(d,'Struck edge',True)
    for f,x,yp,z,tx,ty,yaw in POSES:
        lift=bound((z-.701)*2.04)+.376*smooth(757,774,f)*(1.-smooth(780,792,f))
        w=.713+.101*sin(f*.237+s)+.046*lift
        loc(c,(f,(s*(1.734+.294*lift-.047*cos(f*.21+s)),y+(.164 if not j else -.151)-.128*sin(.279*f),w)))
        loc(b,(f,(s*(1.091+.166*lift),y+sin(.128*f-s)*.08,.023+.096*cos(.186*f+s))))
        rotate(c,(f,(13*cos(f*.11+s),s*(21+9*sin(f*.27)),6+sin(f*.15)*14)))
        rotate(b,(f,(4,s*(64*sin(f*.083)),s*44)))
        rotate(g,(f,(3,-s*(15.+18*sin(f*.094+s)),0)))
    hub(a,.191,.451,False,5)
    piston(name+' / A',a,b,.483,.103,'Black oxidation')
    piston(name+' / B',e,b,.662,.042,'Chipped black')
    hub(b,.118,.419)
    piston(name+' / C',b,c,.837,.112,'Black oxidation','Plated rods',clamp=True)
    near=control('Toward linkage',(s*.061,.143,.056),a)
    far=control('Control arm end',(-s*.094,.16,0),c)
    piston('Top wishbone',near,far,1.116,.046,'Chipped black')
    hub(c,.183,.316,False,4)
    for k in [-1,1]:cheek(c,k,.213,17*s,'Paint flake' if k==-1 else 'Pitted steel')
    socket=control('Hinge socket',(0,0,.319),g)
    q=blended(name+'   06 • Knee',c,socket,.473,(s*.317,-.176,.02))
    # A curved knee in world space; the pole vector follows chassis heading.
    for f,x,yp,z,tx,ty,yaw in POSES:
        an=rad(yaw)
        loc(q,(f,(s*.297*cos(an)+.118*sin(an),s*.297*sin(an)-.118*cos(an),.013+.054*sin(.12*f))))
        rotate(q,(f,(4+11*cos(.276*f),17*s,yaw)))
    hub(q,.144,.348,True,4)
    piston('Upper strut',c,q,.792,.102,'Black oxidation')
    truss('Upper channel',c,q,.281,'Paint flake' if front else 'Pitted steel')
    piston('Shin',socket,q,.818,.104,'Black oxidation')
    truss('Lower channel',q,socket,.246,'Pitted steel',1)
    for sign in [-1,1]:
        # Braided line, cinched to the main channel, moving with its endpoints.
        comp=span('Hose bed',c,q,1)
        curve('Braided hydraulic line',[(sign*.076,.061,.047),(sign*.104,.184,.156),(sign*.127,.173,.44),(sign*.097,.116,.69),(sign*.118,.049,.916)],.014,'Oil hose',comp,soft=True)
        for j in [.329,.467]:
            box('Clamp',(sign*.109,.141,j),(.062,.084,.022),STEEL,.002,comp)
    return c,d,q

def beacons():
    section('21    ·    道口反光桩与路牌')
    def drum(n,pos):
        g=group(n,pos)
        box('Rubber base',(0,0,.069),(.581,.581,.098),TRIM,.031,g)
        lathe('Bollard foot',(0,0,0),[(.273,.076),(.241,.119),(.157,.174),(.136,.18),(.124,.243)],BLACK,32,g)
        cyl('Pillar',(0,0,.917),.109,1.43,'Black oxidation',28,g,b=.01)
        for i in range(3):
            cyl('Reflective band',(0,0,1.22+i*.087),.111,.022,STEEL,28,g)
        box('Cap',(0,0,1.655),(.293,.213,.081),ALLOY,.018,g)
        ball('Dome',(0,.002,1.789),(.124,.113,.147),BLACK,24,g)
        cyl('Lens',(0,.093,1.864),.132,.182,ALU,32,g,(90,0,0),.023)
        cyl('Filter',(0,-.013,1.864),.122,.041,GLASS,32,g,(90,0,0),.009)
        for j in range(7):
            cyl('LED',(sin(j*TAU/7)*.079,-.035,1.864+cos(j*TAU/7)*.079),.013,.014,ALLOY,12,g,(90,0,0))
        return g
    left=drum('Western pylon',(-4.695,-5.583,0))
    right=drum('Eastern pylon',(5.236,-6.028,0))
    for x in [-4.47,6.664]:
        a=group('Work lamp post',(x,-2.581,0))
        box('Ballast',(0,0,.034),(.404,.384,.07),RUBBER,.012,a)
        box('Post',(0,0,.671),(.237,.144,1.313),M,.021,a)
        for t in range(5):
            plate('Chevron',[(-.12,0),(.12,.125),(.12,.244),(-.12,.102)],.003,'Chipped black',a,(0,-.076,.071+t*.25))
        cyl('Housing',(0,.013,1.431),.138,.173,IRON,24,a,(90,0,0),.019)
        cyl('Lamp',(0,-.079,1.431),.101,.023,'Opaline',32,a,(90,0,0),.007)
        for i in range(7):
            cyl('Diode',(sin(i*TAU/7)*.06,-.094,1.431+cos(i*TAU/7)*.06),.011,.004,'Dull',12,a,(90,0,0))
    for x,y,w,turn in [(5.927,-.518,2.982,40),(7.45,.641,1.291,-5)]:
        g=group('Road barrier',(x,y,0),(0,0,turn))
        rim('Main rail',(0,0,.942),w,1.577,.096,.033,ALU,g)
        for i in range(1,19):
            a=(i/19-.5)*w
            cyl('Vertical bar',(a,0,.914),.0164,1.573,ALU,10,g)
        for j in (-1,1):
            box('Leg',(j*w*.44,0,.166),(.058,.054,.328),STEEL,.004,g)
            box('Foot',(j*w*.44,0,.033),(.082,.431,.055),BLACK,.005,g)
        box('Kick plate',(0,0,.262),(w-.09,.057,.19),'Cast trim',.014,g)
    o=pole('Curb schedule',(5.553,-1.04,0),5.913,.051)
    display=group('Schedule',(0,-.041,4.169),rot=(0,0,-19),p=o)
    box('Board',(0,0,0),(.722,.061,2.274),IRON,.016,display)
    box('Schedule',(0,-.035,0),(.689,.014,2.223),'Taxi grey',.004,display)
    for n in range(11):
        y=-.973+n*.105
        box('Printed rule',(0,-.045,y),(.655,.003,.011),BLACK,0,display)
        type3('Times',str(13+n)+'   /   '+str(54-n)+'   ·   '+str(11+n*2),(0,-.046,y+.047),.078,TRIM,'FiraMono-Bold',display)
    box('Black block',(0,-.044,.411),(.631,.01,.508),TRIM,.008,display)
    box('Badge',(0,-.054,.401),(.55,.014,.407),'Bone',.006,display)
    type3('Q2','Q2',(0,-.069,.431),.341,BLACK,'FiraSans-Heavy',display)
    type3('Route','23rd ST',(0,-.07,.846),.144,TRIM,'FiraSans-Heavy',display)
    box('Lines',(0,-.049,.731),(.602,.004,.021),BLACK,0,display)
    for n in range(3):
        box('Rim',(0,-.044,.94+n*.039),(.62,.009,.013),BLACK,0,display)
    q=pole('Traffic on right',(6.972,.264,0),6.472,.088)
    for j in range(3):
        rod('Strut',(-.461,0,4.78-j*.537),(0,0,4.78-j*.537),.027,STEEL,10,q)
        cyl('Lamp head',(-.327,-.201,4.837-j*.528),.213,.303,BLACK,32,q,(90,0,0),.021)
        cyl('Backing',(-.327,-.358,4.837-j*.528),.185,.023,GLASS,32,q,(90,0,0),.009)
    box('Bus indicator',(0,.031,2.477),(.397,.178,.493),BLACK,.034,o)
    for j in range(5):
        box('Slate',(0,-.068,2.347+.059*j),(.327,.021,.014),'Cast trim',.001,o)
    return left,right,o,q

def garage():
    section('22    ·    车库门厅与灯箱')
    g=group('Repair shop',(-6.31,-1.112,.116))
    box('Wall',(-1.07,.316,3.02),(2.687,1.164,6.312),'Chipped black',.042,g)
    box('Opening',(-.661,-.254,2.166),(1.954,.14,4.28),TRIM,.02,g)
    box('Lintel',(-.716,-.426,5.055),(3.631,.838,1.412),'Pitted steel',.027,g)
    box('Lightbox',(.549,-.797,5.269),(2.726,.059,.812),'Opaline',.012,g)
    for j in range(21):
        box('Fine lines',(-.707+j*.124,-.835,5.269),(.004,.004,.77),BLACK,0,g)
    a=group('Shop crest',(.966,-.991,4.998),p=g)
    shape=[(-1.249,.161),(-1.207,.244),(1.195,.244),(1.241,.191),(1.241,-.127),(1.131,-.193),(.631,-.196),(.547,-.286),(.43,-.307),(-.426,-.307),(-.541,-.286),(-.631,-.196),(-1.095,-.196),(-1.249,-.117)]
    plate('Signboard',shape,.312,'Chipped black',a,b=.071)
    rim('Trim',(0,-.153,.031),2.393,.392,.169,.014,STEEL,a)
    for j in range(8):box('Slat',(0,-.168,-.117+j*.043),(2.038,.021,.012),STEEL,.002,a)
    for k in range(len(shape)):
        v=V((shape[k][0]*.948,-.17,shape[k][1]*.921))
        end=V((shape[(k+1)%len(shape)][0]*.948,-.17,shape[(k+1)%len(shape)][1]*.921))
        pts=max(1,round((end-v).length/.046))
        for i in range(pts):ball('Marquee bulb',v.lerp(end,i/pts),.0136,'Dull' if i%11!=5 else IRON,8,a)
    for i,L in enumerate('PARTS CO'):
        type3('Shop letter',L,(i*.163-.598,-.181,.022),.211,'Bone','FiraSans-Heavy',a,(90,(i%3-1)*9,0))
    r=random.Random(1243)
    for k in [0,1]:
        x=.292+k*.412
        box('Checker post',(x,-.368,1.973),(.433,.327,3.941),BLACK,.009,g)
        verts=[];quads=[]
        for i in range(13):
            for j in range(64):
                if r.random()>.472:continue
                xp=x-.209+i*.0325;z=.061+j*.0599
                f=len(verts)
                verts.extend([(xp+dx,-.541,z+dz) for dx,dz in [(0,0),(.0318,0),(.0318,.0595),(0,.0595)]])
                quads.append((f,f+1,f+2,f+3))
        mesh('Checker • separate tiles',verts,quads,'Dull',g)
    for j in range(13):
        x=-2.107+j*.149
        box('Screen slat',(x,-.341,1.443),(.063,.073,2.819),IRON,.007,g)
    for i in range(2):
        z=1.33+i*2.291
        box('Canopy band',(-1.124,-.317,z),(2.001,.558,.245),BLACK,.006,g)
    box('Spine',(1.197,-.637,2.513),(.163,.08,2.559),ALLOY,.018,g)
    box('Corner post',(1.049,-.29,2.702),(.254,.496,4.649),IRON,.027,g)
    for i in range(4):
        z=1.86+.694*i
        rod('Hanger',(.431,-.618,z),(1.181,-.663,z),.024,ALU,10,g)
        box('Signal head',(1.141,-.662,z),(.497,.253,.511),BLACK,.061,g)
        rim('Case',(1.141,-.792,z),.48,.489,.082,.008,ALU,g)
        box('Screen',(1.141,-.79,z),(.396,.018,.407),GLASS,.018,g)
        if i==0:type3('G','G',(1.141,-.811,z),.342,ALLOY,'FiraSans-Bold',g)
    cord('Loose wire',(.971,-.781,5.36),(2.914,-.131,5.537),.913,.016,CABLE,g)
    for i in range(3):cyl('Conduit',(1.76+i*.067,-.247,2.643),.022,5.311,IRON,12,g)
    return g
def expressway():
    section('23    ·    高架桥和夜空')
    g=gantry((.031,4.019,0),span=9.221,h=2.314)
    for x in [-6.54,7.731]:pole('Upright',(x,.884,0),6.134,.093)
    for i in range(5):
        cord('Overhead line',(-6.143,-.609,5.331+i*.089),(7.421,.137,6.927-i*.164),1.54-i*.106,.013 if i else .021,CABLE)
    for i in range(31):
        x=-9.331+i*.73
        box('Guardrail post',(x,3.241,.573),(.078,.092,1.162),IRON,.003)
    for z in [.231,.427,.711]:
        box('Crash beam',(.814,3.241,z),(22.79,.118,.201),BLACK,.019)
        box('Corrugation',(.814,3.167,z+.059),(22.84,.032,.025),ALLOY,.005)
    for i,(x,y,h,w) in enumerate([(8.376,23.716,9.4,3.47),(10.11,20.,14.77,3.273),(11.187,32.,17.56,4.006),(14.912,27.,13.44,4.918),(17.919,26.,16.13,4.637),(6.181,32.,11.493,3.64),(8.774,41.,13.,3.76),(-13.56,32.,11.21,4.85),(-14.631,26.,14.87,3.184)]):
        building((x,y,-9.),w=w,dep=4.312,h=h,seed=336+i,angle=-13.+i*4,density=.136,unit=.168)
    skyline=building((9.593,17.41,-4.131),w=2.71,dep=3.071,h=10.017,seed=287,angle=-16,density=.227,unit=.152,tiered=False)
    box('Stepped crown',(0,0,10.431),(1.973,2.372,1.061),'Black façades',.027,skyline)
    box('Skyline motor',(0,0,11.14),(1.338,1.773,.41),'Black façades',.019,skyline)
    for j,v in enumerate([.002,.011,.091,.436,1.241]):
        bsdf('Tower lights '+str(j)).inputs['Emission Strength'].default_value=v
    board('Highways after dark','sky',.625,.203,near=22.116,fall=29.12,w=.396,h=.915,hot=.253,cold=.021,bokeh=.00039,height=.276,spread=.196,amount=.763)
def street_scatter():
    section('20    ·    裂开的路面与碎屑')
    chips()
    mat('Wet blacktop',.029,.592,.247,.561,64.1,.583,.978)
    bs=bsdf('Wet blacktop');bs.inputs['Coat Weight'].default_value=.309;bs.inputs['Coat Roughness'].default_value=.116
    box('Street',(0,-.853,-.107),(31.226,25.79,.199),'Wet blacktop',.007)
    mat('Street sheen',.029,.831,.086,.331,27.,grain=.686)
    r=random.Random(531)
    for j in range(73):
        x=r.uniform(-7.,9.1);y=r.uniform(-6.924,2.652);u=r.uniform(.106,.886);v=r.uniform(.063,.402)
        vs=[]
        for i in range(22):
            t=TAU*i/22;rr=r.uniform(.837,1.088)
            vs.append((u*rr*cos(t),v*rr*sin(t),0.))
        mesh('Oil',vs,[tuple(range(22))],'Street sheen',pos=(x,y,-.006+r.random()*.003),rot=(0,0,r.uniform(-22,16)))
    rubble('Avalanche',-.037,-2.641,9.543,5.531,1136,.098,seed=137)
    rubble('Falling scree',.201,-2.799,10.268,5.997,667,.074,seed=31)
    rubble('Chunks',-2.819,-.418,4.751,3.806,194,.337,spread=.197,seed=699)
    rubble('Stockpile',-3.657,-.814,2.137,2.137,88,.391,spread=.235,seed=848)
    rubble('Right edge',4.793,-3.623,1.621,3.173,81,.184,spread=.511,seed=614)
    # A few larger thrown stones, times tied to the support foot contacts.
    for name,places in STEPS.items():
        for f,x,y,z,tilt,yaw in places:
            if z>.019 or f not in (746,753,756,758,769,773,783,784,795):continue
            g=group(name+' touchdown '+str(f),(x,y,.0))
            for j in range(11):
                t=r.uniform(0.,TAU);v=r.uniform(.537,1.871);rise=r.uniform(.826,2.15)
                co=(.146*cos(t),.146*sin(t),.014)
                q=stone('Spray',co,(.031,.044,.017),(0,0,11),j%6,g)
                for h in range(0,19,2):
                    tm=min(h/24,2*rise/9.81);d=.146+v*tm
                    loc(q,(f+h,(d*cos(t),d*sin(t),.014+tm*rise-4.905*tm*tm)))
                    rotate(q,(f+h,(871*tm,441*tm,t*13+288*tm)))

def telemetry(p,feet,posts):
    section('31    ·    遥测控制器')
    left,right,o,q=posts
    anchor=control('Umbrella • track',(-1.877,-1.178,3.578))
    # The screen credit and its pointer share a world marker.
    loc(anchor,(736,(-1.716,-1.178,3.217)),(758,(-1.67,-1.06,3.105)),(813,(-1.642,-1.22,3.021)))
    fx('Hub','monitor',(0,0,.157),anchor,ink=2,width=.018,seed=12,amount=.864)
    fx('Telemetry credit','credit',(0,0,.539),anchor,name_a='RACHEL',name_b='BRICKEL',
       font_h=[(736,.0214),(764,.0211),(810,.0187)],tracking=.231,aspect=.719,
       amount=[(736,0.),(737,.063),(739,.872),(744,.77),(751,.936),(813,.941)],
       glitch=[(736,.961),(739,.889),(744,.866),(747,.182),(750,0.)],register=[(737,.03),(739,.662),(746,.0)])
    for i,(name,(sh,foot,kn)) in enumerate(feet.items()):
        x=1 if name[0]=='R' else -1
        text=('RIG.' if x==1 else 'LEF.')+'LG'
        tag=fx(text+'   '+name,'leg_label',(0,-.118,.241),sh,label=text,
               subtitle='FRONT' if name[1]=='F' else 'BACK',ink=2,width=.023,seed=i*13,
               amount=[(736,.21),(738+i*2,.671),(744+i*2,1.),(766,.899),(787,.912),(813,.98)])
        line=fx('Track • '+name,'route',(0,0,0),anchor,b_x=0.,b_y=0.,b_z=0.,ink=2,amount=1.,gain=1.31,arrow=0,pip=2,travel=[(730,.17),(737+i*2,1.)]);line['link_to']=tag
        if name[0]=='L':
            a=fx('Gauge','micro',(0,0,.07),kn,label='0.4',seed=i,ink=2,amount=.677)
    fx('Pointer','micro',(0,0,0),anchor,ink=2,amount=.934)
    for j,(target,xyz) in enumerate([(p,(0,-2.394,.831)),(p,(0,.132,1.683)),(left,(0,0,1.905))]):
        a=fx('Marker','micro',xyz,target,ink=2,amount=.827)
        u=fx('Line','route',(0,0,0),anchor,b_x=.1,b_y=0.,b_z=0.,ink=2,amount=.917,gain=1.219,arrow=0,pip=2,travel=[(736,.92 if j!=2 else .063),(743+j*3,1.)])
        u['link_to']=a
    for j,base in enumerate([left,right]):
        dx=(-1 if j else 1)*.196
        enter=[(744,0.),(753,.772),(759,.734),(805,.92)]
        fx('Work pillar','monitor',(0,-.148,1.85),base,ink=2 if j else 1,seed=6+j,width=.024,amount=.556)
        fx('Pillar ID','readout',(dx,-.065,1.57),base,label='STR.',size=10.,ink=0,amount=enter)
        fx('Pillar ID II','readout',(dx,-.065,1.501),base,label='PILLAR',size=10.,ink=0,amount=enter)
        fx('Pulse','meter',(dx*1.18,-.134,.621),base,ink=2 if j else 1,amount=enter,speed=.161+j*.019)
    tag=fx('Switch','monitor',(0,-.172,2.461),o,ink=1,width=.024,amount=.654,seed=99)
    hub=fx('Street light','monitor',(0,.0,5.659),q,ink=1,width=.025,amount=.78,seed=72)
    line=fx('Spine','route',(0,.0,5.651),q,b_x=0.,b_y=0.,b_z=0.,ink=1,amount=.634,arrow=0);line['link_to']=tag
    for j in range(3):fx('Hang tag','cross',(-5.537,-1.683,2.55+j*.717),width=.0041,amount=.83,ink=1)
def smoke(legs):
    # Actual 3D velocity/pressure solution. The rim light and detail can be adjusted after sim.
    fx('Dust volume','steam_settings',density=.733,detail=.846,advect=-.471,light=.561,amount=[(736,.696),(747,.687),(765,.824),(785,.901),(801,.647),(813,.558)])
    fx('Curb burst','steam',(-2.71,-1.13,.112),radius=.381,vx=.856,vy=.7,vz=.99,chaos=1.926,amount=[(736,1.86),(740,1.277),(747,.12),(757,.868),(765,1.14),(777,.168),(794,.441),(802,.016)])
    fx('Underpass','steam',(-3.971,.199,.276),radius=.46,vx=.471,vy=.823,vz=1.367,chaos=1.121,amount=[(736,1.112),(742,.231),(748,.104),(773,.04)])
    fx('Dust mat','steam',(-1.944,-1.913,.087),radius=.227,vx=-.427,vy=-.51,vz=1.526,chaos=1.536,amount=[(736,.216),(741,.656),(744,.612),(750,.0),(778,.07),(788,.043)])
    for j,(name,(sh,leg0,q)) in enumerate(legs.items()):
        ts=[]
        for f,x,y,z,r,aa in STEPS[name]:
            if f in (746,753,756,758,769,773,783,784,795):
                ts.extend([(f-1,0.),(f,1.15),(f+2,.642),(f+4,0.)])
        # duplicate contacts are merged into a unique envelope
        ts=sorted(dict(ts).items())
        if ts:
            fx('Dust '+name,'steam',(.029,.146,.083),leg0,radius=.196,vx=-.29 if j%2==0 else .46,vy=.432,vz=.637,chaos=1.383,amount=ts)
def lighting():
    section('32    ·    场景轮廓光')
    area('Back wall',(1.488,2.835,4.906),(-.343,-1.864,.214),329,1.463,.477)
    area('White stripe',(-3.615,1.783,4.951),(1.632,-1.051,.768),177,1.211,.479)
    area('Median strip',(4.697,-.147,4.136),(1.177,-1.651,1.22),71,1.426,.283)
    p=area('Windshield reflection',(-.213,-6.217,4.487),(.307,-1.731,1.345),24.,3.971,.297)
    power(p,(736,13.67),(757,22.36),(786,38.99),(813,41.72))
    area('Left edge of legs',(-4.087,-4.631,1.732),(-.161,-.861,.372),17.3,.391,1.374)
    area('Foreground highlights',(2.843,-.921,1.914),(4.151,-4.621,.176),116,.714,.103)
    area('Right fence',(6.187,.646,1.473),(4.924,-4.818,.073),181,.471,1.387)
    spot('Shop fascia',(-4.38,-2.468,5.441),(-6.06,-1.616,4.137),132,41,.154,.39)
    area('Checkerboard edge',(-5.331,-1.679,2.513),(-5.886,-1.464,2.13),.317,.416,1.758)
    spot('Highway out of range',(4.397,-1.419,4.183),(4.952,3.616,1.161),48,61,.83,.537)
    spot('Rubble key',(-1.76,-.857,1.666),(-2.266,-.828,0),41,67,.059,.71)
    area('Lamp in corner',(6.998,.041,5.84),(4.34,-2.11,.113),124,.295,.162)
    ball('Lamp halo',(6.97,-.058,5.909),.074,'Arc',18)
    fx('High right','vapor',(6.915,-.387,5.964),w=2.531,h=2.327,seed=394,spread=.247,speed=.131,amount=.209)
    fx('Left underpass','vapor',(-3.469,-.338,1.14),w=2.662,h=1.636,seed=798,speed=.641,amount=[(736,.119),(746,.093),(767,.11),(783,.084),(812,.068)])
    fx('Dust in the lights','vapor',(1.267,-.531,1.497),w=4.11,h=1.483,seed=185,speed=.13,amount=.042)
    fx('Dust on pavement','vapor',(-.361,-2.14,.041),w=3.771,h=.463,seed=253,speed=.681,amount=.053)
def four_feet():
    s=rig('21  •  四足出租车',736,813,53,.0037)
    s['glare']=1.224;s['grain']=.677;s['contrast']=1.177;s['exposure']=-.163;s['vignette']=.276
    s['streaks']=.406;s.cycles.adaptive_threshold=.049;s.cycles.adaptive_min_samples=6
    s.render.motion_blur_shutter=.328
    custom(s,'exposure',(736,-.529),(745,-.571),(753,-.333),(769,-.497),(779,-.412),(787,-.409),(796,-.437),(813,-.419))
    p,meter=sedan()
    damp_cab()
    for f,x,y,z,tx,ty,yaw in POSES:
        loc(p,(f,(x-.412*smooth(782,805,f),y,z)));rotate(p,(f,(tx*.85,ty,yaw)))
    legs={}
    for name in ['LF','RF','LR','RR']:
        legs[name]=leg(p,name,-1 if name[0]=='L' else 1,name[1]=='F')
    street_scatter();posts=beacons();garage();expressway()
    telemetry(p,legs,posts);smoke(legs);lighting();glints();reflections();weather()
    for f,e,w,u,v,d in [(736,5.418,15.828,.457,.766,20.44),(754,5.611,16.433,.458,.765,21.606),(780,4.838,17.066,.46,.763,23.16),(813,3.982,18.89,.456,.748,25.95)]:
        camera(0,e,w,u,v,dist=d,frame=f)
    mark(736,'右行');mark(752,'转向');mark(776,'抬升');mark(795,'双脚落定');finish(frame=758)

def glints():
    """Reflection card visible only to specular rays. Coverage follows the windshield."""
    section('33    ·    跟随反光板')
    m=emit('Sky reflection',.39,.091,.641)
    if hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'
    power(m,(736,.053),(752,.127),(764,.551),(778,.642),(786,.561),(794,.146),(803,.144),(813,.131))
    # Softly vignette the sky light at the sides by Fresnel and coordinates.
    nt=m.node_tree;N=nt.nodes.new;L=nt.links.new
    tc=N('ShaderNodeTexCoord');tc.location=(-1012,292)
    sub=N('ShaderNodeVectorMath');sub.operation='SUBTRACT';sub.location=(-786,291);sub.inputs[1].default_value=(.46,.51,.5);L(tc.outputs['Generated'],sub.inputs[0])
    g=N('ShaderNodeVectorMath');g.operation='LENGTH';g.location=(-538,319);L(sub.outputs[0],g.inputs[0])
    grad=N('ShaderNodeValToRGB');grad.location=(-337,411)
    grad.color_ramp.elements[0].color=rgb(1.);grad.color_ramp.elements[0].position=.236
    grad.color_ramp.elements[1].color=rgb(.057);grad.color_ramp.elements[1].position=.637
    L(g.outputs['Value'],grad.inputs[0]);L(grad.outputs[0],bsdf(m).inputs['Emission Color'])
    o=plane('Softbox • specular only',(0,0,0),5.426,3.937,m)
    o.visible_camera=False;o.visible_diffuse=False;o.visible_shadow=False;o.visible_volume_scatter=False
    prev=None
    for f,x,y,z,tx,ty,yaw in POSES:
        r=Euler(angles((tx,ty,yaw))).to_matrix()
        k=V((x,y,z))+r@V((0,-.808,1.226))
        travel=bound((f-736.)/77.)
        eye=V((.724,-20.541-4.34*travel,4.103+.24*travel))
        v=(eye-k).normalized();normal=r@V((0,-.583,.813)).normalized()
        R=2.*normal.dot(v)*normal-v
        o.location=k+R*2.914
        inclination=(-R).to_track_quat('-Z','Y').to_euler()
        if prev is not None:inclination.make_compatible(prev)
        prev=inclination.copy();o.rotation_euler=inclination
        for channel in ['location','rotation_euler']:o.keyframe_insert(data_path=channel,frame=local(f))
    p=area('Pavement streak',(-.493,1.466,1.661),(.664,-3.179,-.023),113,.516,.168)
    power(p,(736,76.1),(752,94.7),(774,146.4),(794,101.3))
    area('Specular track',(1.931,1.433,2.401),(.311,-2.162,.01),169,.864,.074)
    area('Height of feet',(-.092,-6.337,.779),(.731,-2.381,.51),15,.116,1.163)
    area('Rear leg rim',(-3.341,-1.836,2.324),(-1.164,-1.851,.758),41.7,.144,.467)
    area('Fascia fill',(6.138,-3.726,2.939),(1.311,-2.796,.981),30.46,.349,.181)
    area('Top left lightbox',(-4.347,-2.613,5.377),(-5.108,-1.813,5.138),46.17,.537,.153)
    area('Letter plate',(-4.116,-3.472,4.343),(-5.981,-1.84,4.167),12.49,.416,.192)
    spot('Rim on right curb',(6.897,-.314,4.917),(5.583,-1.,1.638),161,51,.148,.651)

def reflections():
    # The taxi is looking into a clouded skylight. A separate misted windshield
    # layer keeps the moving highlight independent of the side/rear windows.
    hood=material(M).copy();hood.name='Hood • hazed clearcoat'
    b=bsdf(hood);b.inputs['Coat Weight'].default_value=.023
    coat_ramp=next(a for a in hood.node_tree.nodes if a.type=='VALTORGB' and a.location[1]>500)
    for el in coat_ramp.color_ramp.elements:el.color=rgb(el.color[0]*.423)
    b.inputs['Coat Roughness'].default_value=.371;b.inputs['Metallic'].default_value=.176
    b.inputs['Specular IOR Level'].default_value=.036
    ramp=next(a for a in hood.node_tree.nodes if a.type=='MAP_RANGE')
    ramp.inputs['To Min'].default_value=.412;ramp.inputs['To Max'].default_value=.719
    bpy.data.objects['Formed panels'].data.materials[0]=hood
    pane=bpy.data.objects['Laminated windshield']
    m=material(PANE).copy();m.name='Condensation • front pane';pane.data.materials[0]=m
    tree=m.node_tree;L=tree.links.new;N=tree.nodes.new
    tc=N('ShaderNodeTexCoord');tc.location=(-1058,627);n=N('ShaderNodeTexNoise');n.location=(-813,596)
    n.inputs['Scale'].default_value=3.17;n.inputs['Detail'].default_value=5.84;n.inputs['Roughness'].default_value=.654
    L(tc.outputs['Object'],n.inputs[0])
    ramp=N('ShaderNodeValToRGB');ramp.location=(-502,579);cr=ramp.color_ramp
    cr.elements[0].position=.324;cr.elements[0].color=rgb(.141)
    cr.elements[1].position=.654;cr.elements[1].color=rgb(.931)
    L(n.outputs[0],ramp.inputs[0]);L(ramp.outputs[0],bsdf(m).inputs['Emission Color'])
    power(m,(736,.317),(749,.435),(755,.712),(763,.937),(771,.67),(776,.761),(782,.989),(790,1.611),(796,1.701),(807,1.749),(813,1.877))
    for a in bpy.data.objects:
        if a.name.startswith('Checker •'):
            a.data.materials[0]=emit('Marquee dots',1.411,.216)
        if a.name.startswith('Far candela'):a.visible_diffuse=False
    spot('Left shoulder',(2.787,2.083,2.257),(.57,-2.194,.031),283,53,.082,.694)
    spot('Lead shoulder',(-.278,1.486,1.366),(.631,-1.965,.014),239,48,.147,.642)
    spot('Puddle',(.237,-.411,1.947),(.274,-4.317,0),49,43,.073,.831)
    custom0=area('Bounced lamp',(-2.587,.063,.855),(-2.096,-2.337,.191),14.37,.297,.178)
    area('Rake light',(1.743,-2.04,1.09),(.21,-3.911,.009),46,.262,.062)

def weather():
    """Rough reflective glaze over the exposed paving."""
    section('24    ·    路面水膜')
    g=group('Glaze / 裂缝',(.213,-3.009,0))
    mat('Pitch water',.017,.497,.118,.121,34.,grain=.563)
    b=bsdf('Pitch water')
    b.inputs['Coat Weight'].default_value=.461;b.inputs['Coat Roughness'].default_value=.084
    rng=np.random.default_rng(2563)
    n,m=533,258
    x,y=np.meshgrid(np.linspace(-7.94,7.94,n),np.linspace(-4.711,4.78,m))
    x+=rng.uniform(-.008,.008,x.shape);y+=rng.uniform(-.011,.011,y.shape)
    grains=np.sin(x*3+y)*np.sin(y*2.38-x*.41)+.43*np.sin(x*7.14+y*6)+.25*np.sin(y*18.-x*.84)+.187*np.cos(x*24+y*19)
    z=-.0064+grains*.00639+rng.normal(size=x.shape)*.00196
    points=np.stack((x,y,z),axis=-1).reshape(-1,3).tolist()
    q=np.arange(n*m).reshape(m,n)
    a=q[:-1,:-1][grains[:-1,:-1]>-.14]
    faces=np.stack((a,a+1,a+n+1,a+n),axis=1).tolist()
    mesh('Water film / 掠射波纹',points,faces,'Pitch water',g,smooth=True)
    area('Light over road',(.417,.137,.423),(.371,-3.426,.0),27,.104,.149)
    area('Near asphalt stripe',(3.491,.836,.672),(2.511,-3.542,.037),57.123,.709,.044)
    area('Rear guardrail',(6.034,1.624,.814),(5.02,-.561,.739),13.47,.151,.331)
    spot('High lightbox',(-4.891,-2.417,4.916),(-6.138,-1.264,5.337),62,75,.349,.411)
    spot('Front grip',(2.497,-6.171,2.569),(2.238,-4.424,.569),19.62,49,.091,.747)
    # A long key moving across the broken road.
    q=area('Passing cab reflection',(.632,-2.471,.366),(.731,-4.031,.059),32,.853,.051)
    tracking(q,[(736,((4.1,-1.061,.634),(4.476,-3.961,.01))),(765,((2.316,-2.178,.648),(2.461,-5.891,.021))),(783,((1.218,-2.748,.618),(1.487,-5.786,.003))),(801,((-.312,-2.438,.671),(-.416,-4.841,.017)))])
    power(q,(736,5.21),(762,12.17),(780,47.312),(793,23.1),(807,10.77))

def damp_cab():
    """Reduce broad diffuse highlights while preserving grazing reflections."""
    m=material(M)
    t=m.node_tree
    ramp=next(a for a in t.nodes if a.type=='VALTORGB' and a.location[1]>500)
    for el in ramp.color_ramp.elements:el.color=rgb(el.color[0]*.279)
    bs=bsdf(m);bs.inputs['Coat Weight'].default_value=.286;bs.inputs['Coat Roughness'].default_value=.183
    for name in ('Paint flake','Pitted steel'):
        t=material(name).node_tree;r=next(a for a in t.nodes if a.type=='VALTORGB')
        for el in r.color_ramp.elements:el.color=rgb(el.color[0]*.59)
    board('Damp lens • soft filter','diffusion',.5,.5,radius=.00123,soft=.217,threshold=.401,flare=.291,halo=.326)
    for i,(x,w) in enumerate([(-.761,1.43),(.693,1.312),(2.26,1.946),(4.131,1.847)]):
        lamp=area('Sodium reflection '+str(i),(x,1.357,.976),(.283+x,-4.003,.008),12.,w*1.206,.081)
        power(lamp,(736,19.+14.*i),(746,22.+13.*i),(757,9.+12.*i),(772,13.+13.*i),(787,9.+9.*i),(813,3.5+5.*i))
    board('Blacktop fissures','street_reflection',.5,.5,top=.712,distance=28.32,level=-.006,pitch=181.,amount=.653,seed=190)
    board('Air across the bridge','vapor',.467,.343,seed=312,speed=.157,w=.396,h=.537,spread=.176,amount=[(736,.027),(762,.037),(781,.048),(799,.031),(813,.036)])
    board('Streetlight field','vapor',.812,.038,seed=344,speed=.116,w=.226,h=.337,spread=.244,amount=[(736,.025),(752,.046),(774,.132),(799,.116)])
    area('Lamp house / G',(-5.513,-2.95,2.763),(-5.137,-1.837,2.891),8.3,.349,2.53)
    area('Lip of awning',(-4.661,-2.914,6.331),(-5.133,-1.621,5.142),116.,.761,.107)
    area('Rear rake on rail',(5.139,-1.057,3.918),(4.19,-.08,.66),43.,.457,.163)
    board('Cloud in the headlights','vapor',.574,.651,seed=168,speed=.266,w=.217,h=.227,spread=.23,amount=[(736,.007),(758,.038),(769,.052),(777,.097),(783,.056),(792,.031),(813,.019)])
    board('Bleed off the specular track','vapor',.581,.932,seed=762,speed=.451,w=.119,h=.108,spread=.267,amount=[(736,.0),(763,.03),(774,.047),(777,.294),(782,.211),(791,.07),(804,.041)])
