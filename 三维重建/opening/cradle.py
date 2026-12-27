"""Openwork curved tower beneath the four bells and polished return vanes.
The four rim cages rotate and rack independently of the shells.
"""
import bpy
from math import pi,cos,sin,sqrt
def install(z):
    B,ctrl,collection,obj,key,loc,material,panel,polar=[z[n]for n in ('Build','ctrl','new_collection','obj','key','keyloc','material','panel','cyl')]
    satin,rib,belt,ebony,steel,edge,cable=[z[n]for n in ('satin','rib','belt','ebony','steel','edge','rubber')]
    sheet=collection('08     /     环架与撑杆  ·  Cage')
    metal=collection('09     /     高光翼与光楔  ·  Return')
    col=collection('10     /     跟随杠杆  ·  Traction')
    polished=material('11  /  Satin return vane',.545,.962,.137,.022,35.)
    graphite=material('12  /  Blued counterweight',.088,.98,.297,.041,21.)
    # Two broad rings and a Warren lattice. Keep the outside edge open for
    # the light transmitted through the crossing of the rods.
    roll=B()
    for r,h,w,m in ((4.194,-.844,.032,rib),(4.276,-1.04,.021,belt),(4.492,-1.255,.033,satin)):
        roll.ring(r,h,w,m,256)
    frame=B()
    dz=.034
    for j in range(88):
        t=j*pi/44;step=pi/44
        a=polar(4.145,t,-.52);b=polar(4.493,t+.38*step,-1.251)
        c=polar(4.143,t+step,-.531)
        frame.rod(a,b,.0192,rib,10)
        frame.rod(b,c,.0212 if j%4 else .032,belt,10)
        if j%2:continue
        frame.rod(polar(4.18,t,-.52),polar(4.26,t,-.759),.0223,satin,9)
        frame.rod(polar(4.274,t,-.811),polar(4.5,t+.36*step,-1.243),.0149,rib,10)
        frame.rod(polar(4.192,t,-.58),polar(4.043,t,-.31),.049,rib,10)
        if not j%8:
            frame.rod(polar(4.193,t,-.47),polar(4.212,t,-.387),.034,belt,6)
            frame.rod(polar(4.441,t+.38*step,-1.297),polar(4.534,t+.38*step,-1.101),.039,belt,8)
            frame.rod(polar(4.244,t,-1.197),polar(4.538,t+.38*step,-1.159),.028,satin,10)
    # Narrow rolled leaf behind each grille, with a bevel running from
    # its leading corner to the thick shoulder by the central joint.
    def leaf(foil,length=.731):
        leaf=B();n=77
        for j in range(n):
            u=j/(n-1);a=.038+length*u
            w=.009+.257*(sin(pi*u)**1.27)*(.817+.49*u)
            for r,h in ((-.111,-.067),(-.044,.021),(-.037,.023),(-.007,.014),(.04+w*.56,-.097),(.044+w*.6,-.116),(.042+w*.61,-.166),(-.111,-.174)):
                leaf.v.append(polar(4.118+r,a,h-.432+.069*sin(2.67*u)+w*(.27-u)))
            if not j:continue
            for i in range(8):
                a=(j-1)*8+i;b=(j-1)*8+(i+1)%8
                leaf.face((a,a+8,b+8,b),[graphite,steel,rib,foil,edge,belt,rib,rib][i])
        return leaf
    # A triangular drive shoe trims the two diagonal returns. Its cable
    # keeps a slight catenary even when the inner link reaches its stop.
    beam=B()
    for i,(x,y,z2,r,m) in enumerate([(4.22,.034,.22,.019,steel),(4.04,.077,.19,.042,rib),(4.42,.168,.193,.014,polished)]):
        beam.rod((x,y,z2),(6.105,1.31+.011*i,.242-.048*i),r,m,19,.006)
    p=(4.35,.285,.219);q=(5.84,1.404,.216)
    beam.turn(p,q,[(0,.058),(.031,.078),(.044,.078),(.05,.062),(.26,.062),(.281,.043),(.792,.041),(.821,.067),(.91,.067),(.956,.059),(.99,.071),(1,.042)],graphite,28)
    for x,y,z2 in [(4.213,.052,.219),(5.877,1.224,.228)]:
        beam.rod((x,y,z2-.148),(x,y,z2+.065),.082,satin,28,.014)
        beam.rod((x,y,z2+.061),(x,y,z2+.084),.056,belt,6,.004)
        beam.rod((x,y,z2+.079),(x,y,z2+.085),.026,ebony,16)
    beam.path([(4.01+1.961*u,.079+1.37*u-.13*sin(pi*u),.117+.014*u-.041*sin(pi*u))for u in (j/28 for j in range(29))],.009,cable,9)
    for i in range(2):
        ang=pi*i
        beam.path([(5.178+u*.417-.031*cos(u*53.+ang),.757+u*.313+.043*cos(u*53.+ang),.168+.042*sin(u*53.+ang))for u in (j/191 for j in range(192))],.0091,rib,8)
    templates={}
    def part(n,geometry,q,parent,k,tag=None):
        title=n+'    /    '+q
        tag=tag or n
        if tag not in templates:
            piece=geometry.finish(title,k,parent);templates[tag]=piece.data
        else:piece=obj(title,templates[tag],k);piece.parent=parent
        return piece
    for x,side in ((-1,'W'),(1,'E')):
        for y,top in ((1,'N'),(-1,'S')):
            q=top+side
            dome=bpy.data.objects['Reflector   /   '+q]
            carrier=ctrl('内托圈   /   '+q,sheet,dome)
            carrier.scale=(-x,-y,1.)
            # Wound backwards on the east side so that the small step in
            # the seam turns into the light at the same time as the west.
            key(carrier,'rotation_euler',[(f,(.0,.0,x*y*a))for f,a in ((1,.317),(11,.169),(16,-.038),(26,.01),(73,-.016),(78,.018),(88,.227),(96,.49))])
            part('Inner shell · 内支圈',roll,q,carrier,sheet)
            rail=part('Lattice · 斜腹杆',frame,q,carrier,sheet)
            key(rail,'rotation_euler',[(f,(0.,0.,s*x*y)) for f,s in ((1,-.399),(13,.035),(18,-.011),(28,.001),(69,.04),(81,.158),(96,.79))])
            wing=part('Light catcher · 磨光叶片',leaf(polished if q=='NE' else graphite,.629 if q=='NE' else .841),q,carrier,metal,q+'Wing')
            key(wing,'rotation_euler',[(f,(.33*u,-.28*u,-.075*u))for f,u in ((1,.45),(16,.0),(18,.21),(26,.019),(55,-.163),(74,-.174),(81,.35),(94,.58))])
            import nickel
            nickel.join(z,q,carrier,metal)
            ram=bpy.data.objects['Axial drive   /   '+side]
            rod=part('Pull rod · 柔性拉杆',beam,q,ram,col)
            rod.scale=(x,y,1.)
            import burnish
            burnish.scribe(z,q,rod,col)
            key(rod,'rotation_euler',[(f,(.0,.0,x*y*t))for f,t in ((1,-.143),(6,-.107),(16,.027),(24,.0),(73,-.022),(81,.043),(90,.113),(96,.177))])
            loc(rod,[(f,(0.,y*b,-.017))for f,b in ((1,.661),(6,.529),(16,-.133),(24,-.081),(73,.013),(81,-.162),(90,-.43),(96,-.527))])
    # Flag in the south-west softbox. Its bevel splits the hot reflection
    # as the bell moves under the beam, with real depth and defocus.
    box=bpy.data.objects['Flywheel   /   SW']
    vane=B()
    flag_black=material('13  /  Matte flag',.002,.996,.776,.031,6.)
    for i in range(47):
        t=i/46
        width=.002+.246*(t**1.14)
        height=1.879-.343*t+.062*sin(pi*t)
        x=1.715+1.271*t;y=1.12+.589*t+.092*sin(pi*t)
        for dy,dz in [(0.,.016),(.17,.005),(1.,-.039),(.872,-.244),(-.151,-.105),(-.036,-.007)]:
            vane.v.append((x-dy*width*.61,y+dy*width,height+dz))
        if not i:continue
        for j in range(6):
            a=(i-1)*6+j;b=(i-1)*6+(j+1)%6
            vane.face((a,b,b+6,a+6),flag_black)
    blade=vane.finish('Spill flag · 反射切光片',metal,box)
    key(blade,'rotation_euler',[(t,(0.,.0,phi))for t,phi in ((1,-.973),(15,-.461),(19,-.108),(26,.007),(47,.063),(74,.113),(82,.277),(96,.716))])
    panel('07   /   Scrape · back over east lip',3.12,.172,[
        (1,41,(9.,-.61,-2.),(4.,1.,0.),38),(11,37,(6.17,1.87,-3.),(3.986,.985,0.),59),
        (16,177,(6.11,3.7,-1.95),(4.66,1.84,0),41),(25,247,(5.97,4.721,-1.864),(4.012,2.986,0.),63),
        (54,266,(6.65,5.1,-2.),(4.56,3.488,0.),53),(74,211,(6.19,5.7,-1.96),(4.127,2.93,0.),51),
        (81,361,(5.02,4.1,-2.),(3.83,1.13,0.),54),(90,0,(3.,1.4,-1.75),(3.15,.25,0.),-42)],86)
    panel('08   /   Tracing light · bell lever',4.77,.081,[
        (1,21,(-1.14,.37,4.17),(-4.,0.,.1),91),(9,91,(-3.51,1.,2.27),(-4.03,1.2,.07),64),
        (18,68,(-6.52,-.132,4.2),(-4.17,.01,.28),-27),(35,89,(-6.59,-.541,4.37),(-4.35,.18,.12),-42),
        (69,97,(-6.81,-.317,4.28),(-4.75,.27,.17),-41),(78,154,(-5.747,-2.3,3.16),(-4.47,-.147,.17),-61),(85,0,(-1.7,-2.7,2.9),(-4.1,-.71,.17),-71)],83)
    import scrim
    scrim.install(z)
    s=z['s']
    s.cycles.samples=88
    s.cycles.adaptive_min_samples=11
    s.cycles.adaptive_threshold=.026
