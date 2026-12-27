"""Set pieces along both sight lines in 45.
Street lamps, window transoms, parking meter, cable conduit, curb rails
and hinged flashings are real objects. Practical sources are keyed by bank.
"""
from rig import *
from city import bin_
from corona import CASE,LUG
import numpy as np
# A stone pilaster, the return of a brick tower, the light well behind
# the wire bundle, and the corner of the eastern apartment block.
ROWS=[
 ('West parapet',(-25.017,5.076,13.524),-21,.409,.429,[
    [1,3,4,6],[0,1,3,4,5],[1,2,5],[2,3],[1,3,4],[1,2,4],[1,3,5],[2,3],[1],[1,4],[2]]),
 ('North return',(-23.303,5.321,13.037),17,.521,.458,[
    [],[0,1],[],[2],[1,2],[2],[2],[1,2],[1],[],[1],[2]]),
 ('Light well',(-21.47,8.284,6.963),-3,.771,.41,[
    [0,1],[1],[3,4],[0,2],[1,2],[0,3],[1,2,5],[0,2],[4,6],[4,5],[1,3,5],[2,6],[4,5],[4],[2,4]]),
 ('East tenements',(7.628,5.569,10.421),-24,.553,.421,[
    [0,1,2,5,6,8],[0,1,4,6,7],[0,3,5,8],[6],[3,5,8],[1,3,5],[4,7],[2],[3,4,6],[0,2,6,7],[3,4],[2,5,6],[4,5,7,8],[1,2,4],[3],[2,4,7],[3,5],[4,5]]),
 ('East reveal',(7.84,8.138,10.236),-74,.407,.53,[
    [0,2,4],[0,1,3,4],[2,3],[1,4],[1,2],[0,1,3],[2,3],[3],[0,4],[1,2],[0,2],[3],[3],[2]])]
def practical(label,strength,keys=None):
    m=emit(label,strength,.023,.297,.34)
    if hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'
    if keys:power(m,*[(t,v*strength)for t,v in keys])
    return label
def windows(street):
    rng=random.Random(3048)
    tones=[practical('Office window %02d'%(j+1),v,[(1511,1.),(1565,1.),(1571,2.711),(1575,11.8)])for j,v in enumerate([.069,.281,.717,1.847,5.41,12.87])]
    dark=mat('Deep lintel',.022,.253,.691,.212,8.72,grain=.397)
    sheet=mat('Sill edge',.14,.67,.194,.157,28.27)
    for j,(name,where,rot,X,Z,rows) in enumerate(ROWS):
        node=group(name,where,(.0,0,rot),street)
        width=max(max(a,default=0) for a in rows)*X+X
        ht=Z*(len(rows)+.137)
        # Leave the stepped silhouette of the main block behind these galleries.
        if j!=2:
            box('Return wall',(.5*(width-X),.128,-ht*.468),(width,.226,ht+.13),dark,.013,node)
            box('Eave',(.5*(width-X),.018,.213),(width+.163,.189,.113),BLACK,.014,node)
        for r,row in enumerate(rows):
            sash=group('Floor %02d'%(len(rows)-r),(.0,.0,-r*Z),p=node,sz=.047)
            if j in (0,1):
                box('Cornice ledge',(.5*(width-X),.008,-.213),(width,.033,.042),BLACK,.003,sash)
            for col in row:
                w=rng.uniform(.123,.219);h=rng.uniform(.109,.211)
                x=col*X;y=-.036;z=rng.uniform(-.016,.017)
                if j==3:z+=.094*col+.149*sin(col*2.13+r*.917);x+=.019*r+.049*cos(3.114*r);w*=.823;h*=.749
                k=rng.choices([1,2,3,4,5],[1,2,4,4,4] if j==0 else [4,5,4,4,2])[0]
                if j==0:w*=1.04;h*=.643;z-=.062*col+.066*cos(r+.431*col)
                if j==2:w*=.472;h*=.54;k=max(1,k-1)
                if j==4:w*=.791
                if j==3 and col<2 and r<2:k=5
                pane=group('Transom %02d'%col,(x,y,z),p=sash,sz=.043)
                if j in (0,1,3):sash.rotation_euler.x=rad(.46*r);pane.rotation_euler.y=rad((9 if j==0 else -11)+4.79*cos(1.73*r+.97*col))
                if j!=2:
                    box('Reveal',(0,.031,.0),(w+.038,.061,h+.041),BLACK,.009,pane)
                    rod('Sill',(-.562*w,-.019,-.577*h),(.562*w,-.019,-.577*h),.01,sheet,7,pane)
                if (col+r*2+j)%4!=2:
                    for i in range(2):
                        mat0=tones[k if i==0 or rng.random()<.737 else max(1,k-2)]
                        box('Casement',((i-.5)*.493*w,-.009,.0),(.449*w,.019,h),mat0,.007,pane)
                else:box('Horizontal pane',(0,-.009,0),(w,.018,.766*h),tones[k],.006,pane)
                if j==0 or j==3 and k>=4:
                    rod('Muntin',(-w*.49,-.02,.013),(w*.49,-.02,.013),.006,CASE,6,pane)
def district(street,west,east,scaffold,props,meter):
    # Current strips, fuses and the thin backlit edge of the post.
    keys=[(1511,1.),(1563,.97),(1568,.491),(1571,.173),(1575,.048)]
    cold=practical('Reflective enamel',.831,keys)
    hard=practical('Polished rim',5.087,keys)
    weak=practical('Bare steel',.161,keys)
    casing=practical('Appliance return',.324,[(1511,1.),(1515,1.27),(1524,.631),(1543,.819),(1564,.72),(1572,.429),(1575,.081)])
    glass=practical('Ticket grid',8.153,[(1511,1.),(1568,.887),(1572,.612),(1575,.371)])
    mat('Pale concrete',.376,.168,.397,.429,5.62,grain=.819)
    # Partly obscured service totems behind the right-hand post.
    tower,screen,lamp,stop,walk,junction,pole=props
    box('Controller at post',(.011,-.047,1.143),(.427,.446,1.13),BLACK,.021,east)
    for j in range(4):
        box('Electrical tag',(-.232,-.271,.857+.247*j),(.207,.029,.231),cold if j!=1 else weak,.006,east)
        box('Fuse',(-.286,-.292,1.021+.191*j),(.062,.016,.029),BLACK,.007,east)
    for j in range(4):
        stone=group('Low wall %02d'%j,(5.953+.897*j,-5.997,-.026),p=street)
        box('Cast base',(0.,0.,.18),(.877,.744,.291),'Pale concrete',.012,stone)
        box('Sill glint',(0.,-.369,.336),(.938,.017,.056),weak,.004,stone)
        box('Capstone',(0.,-.077,.413),(.918,.717,.066),weak,.009,stone)
    bin_((6.151,-3.56,.053),street,.73)
    for j in range(5):
        g=group('Kerb rubble',(5.047+.178*j,-5.201-.049*j,.117),rot=(0,4.4,1.12+j*9.36),p=street)
        box('Slab',(0,0,.033),(.367,.317,.113),CASE,.014,g)
        box('Broken curb',(0,0,.123),(.277,.316,.119),'Pale concrete',.011,g,(5,9,15))
    # Deep ceiling above the lower scaffold. The slats sit behind the individual standards.
    for x,w,z,height in [(.96,1.62,1.08,2.081),(2.716,2.393,1.527,2.881)]:
        box('Wind screen',(x,.169,z),(w,.056,height),BLACK,.014,scaffold)
    for x,z in [(.012,2.17),(1.552,3.107),(1.879,3.12)]:
        rod('Ladder rim',(x,-.341,.728),(x,-.341,z),.0097,weak,9,scaffold)
        rod('Top return',(x,-.341,z),(x+.273,-.341,z),.009,cold if x<1.8 else weak,8,scaffold)
    for j in range(3):
        box('Meter key line',(0.,-.237,.809+.116*j),(.258,.057,.063),BLACK,.011,meter)
        for k in range(3):
            box('Key light',((k-1)*.086,-.276,.811+.116*j),(.064,.019,.043),glass,.005,meter)
    for j in range(2):
        box('Potential LED',(.011,-.173,1.353+.076*j),(.027,.013,.031),glass,.002,meter)
    # The upright to the left of the utility crossarms catches a single bright edge.
    rod('Upright glint',(-.031,-.026,.861),(-.022,-.027,2.327),.0139,hard,8,pole)
    for x in [-.161,-.043,.081,.152]:
        box('Cradle at bottom',(x,-.116,.136),(.089,.244,.149),'Pale concrete',.011,pole)
    for i,x in enumerate([-16.921,-15.881]):
        g=group('Chain fence',(x,-4.783,.046),p=street)
        for j in range(9):
            rod('Baluster',(.134*j,0,.0),(.134*j,0,.781),.017,BLACK,8,g)
        rod('Head rail',(.0,.0,.786),(1.096,.0,.786),.031,IRON,14,g)
    # Light grazes the curb and the reflective number plates at the horizon.
    box('Junction apron',(0.,0.,.109),(1.339,1.042,.217),'Pale concrete',.043,junction)
    box('Junction corner',(-.482,-.535,.114),(.331,.013,.169),weak,.009,junction)
    for j in range(4):
        rod('Cross arm',(-.476,-.029,2.676+.337*j),(.397,-.017,2.811+.337*j),.017,IRON,8,junction)
    for j in range(3):
        prop=group('Clock bead',(-.714,-.193,1.724-.049*j),p=screen)
        box('Screw',(.0,0,0),(.053,.041,.013),IRON,.002,prop)
    # A cast glass rib and the two illuminated edges either side of the bracket.
    for side in [-1,1]:
        box('Signal return',(.0,-.182,.284*side),(.547,.019,.027),casing,.008,lamp)
        box('Side ferrule',(.289*side,-.157,.018),(.023,.039,.546),weak,.008,lamp)
    box('Hand ghost',(-.14,-.173,-.137),(.064,.018,.144),casing,.008,lamp)
    # Domed junction box and straps on the near side of the west standard.
    glassbox=group('Sealed relay',(.041,-.061,3.33),p=west)
    lathe('Bakelite casing',(0,0,0),[(.046,-.237),(.077,-.204),(.063,.073),(.036,.19),(.019,.23)],CASE,18,glassbox)
    rod('Relay light guide',(.009,-.073,-.193),(.009,-.047,.183),.016,casing,9,glassbox)
    for j in range(3):
        cyl('Band',(0,0,3.424+.479*j),.103,.034,LUG,24,west,b=.003)
    box('Front plate',(-.692,-.741,1.977),(.367,.024,.144),cold,.013,west,(0,-1,-8))
    box('Front crossbar',(-.781,-.671,2.099),(.896,.041,.033),weak,.01,west)
    rod('Handle',(-.701,-.731,.846),(-.691,-.728,1.951),.019,casing,12,west)
    for i in range(9):
        x=-1.196+i*.151
        z=.511+.129*sin(i*2.79)
        box('Raised curb',(x,-.891,z),(.241,.474,.316),CASE,.043,west,(13.*cos(i),19.*sin(i*2.09),11*i))
    for j in range(7):
        x=-14.241+.911*j
        box('Patch in pavement',(x,-3.671,.024),(.566,.053,.041),weak if j in [1,4]else CASE,.009,street)
def dress(street,scaffold,props,meter,head,lantern,sleeve):
    section('62    ·    对街窗灯与横街')
    windows(street)
    section('63    ·    路缘、接线箱与架杆')
    district(street,props[2].parent,props[4].parent,scaffold,props,meter)
    from liberty_kerb import set_dress
    set_dress(street,props[2].parent,props[4].parent,scaffold,props)
