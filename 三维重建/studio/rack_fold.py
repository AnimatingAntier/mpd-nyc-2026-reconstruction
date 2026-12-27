"""46–48 • The paired carriages, telescoping rack and lens move.
All dates are design frames, prior to the credit at the head of the master.
The elevation curves are projected mechanical datums in the 1920 gate.
No plate geometry or picture textures. Units inside the scene are metres.
"""
from rig import *
from rack_drive import part,mech,pipe,spline,keypose,head,TRAVEL

#       frame, rear edge, working lip, rising lower lip, hub, half-span
# The inner lip reverses around 1622. Its outside struts settle later.
STOPS=[
 (1584,153,1509,3600,952,695),
 (1588,215,988,2490,953,578),
 (1590,240,837,1906,947,539),
 (1592,251,762,1707,945,519),
 (1594,251,786,1530,943,506),
 (1596,261,709,1279,939,494),
 (1597,264,676,1196,939,487),
 (1598,269,649,1093,938,482),
 (1599,272,625,1022,937,478),
 (1600,275,602,969,937,472),
 (1601,278,577,920,936,466),
 (1602,281,548,876,936,460),
 (1603,284,530,840,936,456),
 (1604,286,510,812,935,452),
 (1605,287,490,787,935,450),
 (1606,290,471,762,934,447),
 (1607,293,453,739,934,445),
 (1608,296,437,718,934,443),
 (1609,299,422,698,933,440),
 (1610,302,408,679,933,438),
 (1612,308,383,646,933,433),
 (1614,312,363,617,933,429),
 (1617,319,343,583,932,424),
 (1620,326,331,558,932,419),
 (1622,330,330,548,932,417),
 (1624,333,333,542,932,414),
 (1627,337,337,536,932,411),
 (1632,344,344,529,932,407),
 (1640,352,352,520,932,402),
 (1650,355,355,516,932,399),
 (1661,355,355,513,932,397),
 (1677,356,356,512,932,395)]
# Intermediate pitch. The first seven reflections wind into the northern
# bearing. The reflected train at the other end travels back up from below.
PITCH=[
 (1589,142),(1591,129),(1593,116),(1594,109),(1595,100),(1596,90),(1597,84),
 (1598,77.7),(1599,71.7),(1600,65.7),(1601,59.6),(1602,54.1),(1603,49.1),
 (1604,44.1),(1605,40.0),(1606,35.8),(1607,32.),(1608,28.2),(1609,24.4),
 (1610,21.1),(1612,14.9),(1614,10.4),(1617,4.83),(1620,1.38),(1622,0.)]
def refs(f):
    return spline(STOPS,f)
def aperture(f):
    # Travel of the two optical groups. Not a change of focal length.
    return spline([(1574,.32),(1576,.34),(1579,.435),(1584,.67),
      (1588,.685),(1591,.565),(1594,.548),(1602,.618),(1608,.669),(1614,.76),
      (1624,.88),(1650,.94),(1678,.87)],f)[0]
def frameset(master):
    import finale
    blank,_=finale.model()
    # Separate the turned section of the shared prologue crank. The original
    # triangulated spider is replaced by the movable, jointed return arms.
    bm=bmesh.new();bm.from_mesh(blank)
    loose=set(bm.verts);remove=[]
    while loose:
        seed=loose.pop();todo=[seed];piece=[seed]
        while todo:
            v=todo.pop()
            for e in v.link_edges:
                b=e.other_vert(v)
                if b in loose:loose.remove(b);todo.append(b);piece.append(b)
        if max(q.co.x for q in piece)>4.72 or max(abs(q.co.y) for q in piece)>.69:remove.extend(piece)
    bmesh.ops.delete(bm,geom=remove,context='VERTS')
    tube=blank.copy();tube.name='Inverted spindle · cast';bm.to_mesh(tube);bm.free()
    for lr,sx in [('W',-1),('E',1)]:
        section('11    ·    轴组    /    '+lr)
        ram=group('Axial press    /    '+lr,p=master)
        loc(ram,*[(f,(sx*gap,offset*sx,0)) for f,gap,offset in [
            (1574,3.43,.187),(1577,3.17,.145),(1580,2.31,.16),(1584,.96,.171),
            (1588,.489,.094),(1591,.159,.054),(1594,.062,.007),(1596,.013,0),
            (1597,.046,-.018),(1601,.018,.007),(1609,.026,.001),(1622,.018,0),(1676,.017,0)]])
        for sy,ud in ((1,'N'),(-1,'S')):
            section('20    ·    联轴机构    /    '+ud+lr)
            n=ud+lr
            center=group('Split head    /    '+n,p=ram)
            spindle=create('Main shaft    /    '+n,tube,p=center);spindle.scale=(sx,sy,1.)
            group('Outrigger   /   '+n,p=ram)
        section('40    ·    多重回程    /    '+lr)
        for i in range(2,23):
            n='%02d'%(i-1)
            rail=group('Transfer '+n+'  |  '+lr,p=ram)
            rail['row']=i
            rail['duty']='上横梁' if i==5 else '下横梁' if i==15 else '折返轴'
            o=create('Valve '+n+'    /    '+lr,tube,p=rail)
            o.scale=(sx,-1.,1.)
            if i not in (5,15):
                for t in range(2):
                    rod('Fork · pushrod',(sx*.67,-.23,.23+t*.09),(sx*3.213,-1.94,.078+t*.13),.028 if t==0 else .014,STEEL,12,rail)
                rod('Working sleeve',(sx*.646,-.215,.237),(sx*1.12,-.54,.23),.045,ALLOY,16,rail)
        for i in (1,2,3):
            create('Head return %02d    /    '%i+lr,tube,p=ram)
def valvetarget(t,j,lr,cm,d):
    back,north,south,mid,span=refs(t)
    pitch=spline(PITCH,t)[0]
    sx=1. if lr=='E' else -1.
    edge=j in (5,15)
    open_=1.-smooth(1598.,1615.,t)
    tilt=rad(mix(13.,.47,smooth(1593.,1618.,t)))
    # Depth and height are separate. In particular, the nearest five slots
    # keep moving after the aperture behind them opens up.
    seat=0.
    if j<0:
        y=back+j*(148.+149.*smooth(1587.,1599.,t))-117.
        seat=1.93+abs(j)*.74
    elif j<=5:
        if j==5:y=north
        else:y=back+(north-back)*j*.2
        seat=.51*(5-j)*smooth(1593.,1602.,t)+j*.772*(1.-smooth(1593.,1602.,t))
    elif j<15:
        u=(j-5.)*.1
        compact=smooth(1604.41+.19*(j-6),1608.2+.17*(j-6),t)
        return_head=spline([(1592,786.),(1594,730.),(1596,709.),(1597,698.),(1598,687.),
           (1599,677.),(1600,668.),(1601,658.),(1602,649.),(1603,639.),(1604,629.),(1605,620.),(1607,606.),(1612,563.)],t)[0]
        y=return_head+(j-6.)*pitch
        if j>10:y=mix(y,south+(j-10.)*pitch,smooth(1595.,1603.,t))
        y=mix(y, north-17. if j<=10 else south+17.,compact)
        seat=.65+(6.-abs(10-j))*.3+(j-5.)*.833*(1.-smooth(1591.,1605.,t))
    else:
        y=south+(j-15.)*pitch
        seat=1.03*(j-15.)+max(0.,1602.-t)*1.36
    depth=d+seat
    if j in (5,15):
        depth=d-.159+(.08 if j==5 else .0)
    h=2400./depth
    # The closing impression shifts inwards by a few pixels with each lap.
    dy=(.137*h+3.6) * (-1 if j<11 else 1)
    if j<11:dy+=mix(12.,5.25,smooth(1596.,1610.,t))+min(5.,(j-6.)*.62)*(-1.)*smooth(1597.,1604.,t)
    else:dy-=mix(1.46,4.62,smooth(1603.,1611.,t))
    if 6<=j<=10:
        dy-=(3.76+(j-6)*2.26)*(1.-smooth(1600.,1604.,t))
        dy-=2.48*smooth(1599.,1601.,t)*(1.-smooth(1602.,1604.,t))
    elif j==5:dy-=2.34*(1.-smooth(1600.,1604.,t))
    x=mid+sx*(.5+8.53*(1.-smooth(1590.,1596.,t)))+open_*min(25.,max(0.,j-.5)*3.11)
    # Offset the exposed edge, not the camera. The two banks close
    # progressively from the top, the bottom bearing returns on its own.
    if 0<=j<=10:
        gap=spline([(1588.,14.),(1591.,23.),(1594.,33.),(1596.,19.),(1599.,8.),(1602.,2.),(1604.,0.)],t)[0]
        retreat=min(1.,.358+.194*j)
        x+=sx*gap*retreat
        if j<=5:
            dy+=spline([(1588.,.0),(1592.,-13.),(1594.,-11.),(1596.,-4.36),
                (1598.,-4.84),(1601.,-7.57),(1602.,-4.),(1605.,-1.83),(1608.,.0)],t)[0]*min(1.,.421+.191*j)
            # Short cam lets go just before the return of the lower train.
            dy-=8.41*smooth(1599.,1601.,t)*(1.-smooth(1601.,1602.,t))*(j==5)
        if j>=6:
            dy+=mix(-4.2,2.,smooth(1596.,1602.,t))
    if j>=15:x-=2.71*open_
    if j<0:x=mid+sx*2.
    tx=(x-960.)/2400.;ty=(433.5-y-dy)/2400.
    # Revolve around the normal of the camera. The throw of the rod is
    # foreshortened independently so the centre bearing stays circular.
    sgn=1. if j<11 else -1.
    cant=(-.024 if lr=='W' else .017)*open_ + .001*sx
    yaw=.014*sx+.016*open_
    rot=Euler((-tilt,yaw,cant),'XYZ').to_quaternion()
    ax=1.008*span/(4.21*h)
    ay=min(1.19,(.942+.039*open_)*(depth/d))
    # The far rows retract through the back of the two end sleeves.
    if j<0:away=smooth(1591.,1598.,t)
    elif j<=4:away=smooth(1601.+j*.74,1613.+j*1.41,t)
    elif 6<=j<=14:away=smooth(1603.4+j*.109,1608.2+.31*(j-6),t)
    elif j>15:away=smooth(1602.+(22-j)*.416,1611.+(22-j)*.811,t)
    else:away=0.
    az=ay
    if not edge:
        ay*=1.-away*.968
        az*=1.-away*.943
        ax*=1.-smooth(.44,1.,away)*.985
        if away>.83:tx+=sx*.00195
    if j<0:ax*=sx
    return cm@V((tx*depth,ty*depth,-depth)),cm.to_quaternion()@rot,V((ax,ay,az))
def animate():
    s=G.scene
    parts=[(j,lr,part(j,lr)) for lr in 'WE' for j in range(-3,23)]
    poses={o:[] for _,_,o in parts};camkeys=[];cases={}
    for t in range(1573,1679):
        atframe(t);cm=G.cam.matrix_world.copy()
        target=mech('Focus target    /    AXIS').matrix_world.translation
        z=cm.to_3x3().col[2].normalized()
        base=(cm.translation-target).dot(z)
        d=mix(9.45+.503*(t-1576),base,smooth(1589.2,1594,t))
        cm.translation+=z*(d-base)
        camkeys.append((t,cm.translation.copy(),cm.to_quaternion(),(1.,1.,1.)))
        travel=spline(TRAVEL,t)
        cases[t]=(cm,d)
        for i,lr,o in parts:
            if t>1625 and i not in (5,15):continue
            a,b,c=head(t,i,lr,cm,d,travel)
            if i<0:end=1594.
            elif i<=1:end=1594.8
            elif i<=5:end=1594.45
            elif i<15:end=1595.2
            else:end=1602.
            w=smooth(1589.4,end,t)
            if w>0:
                p,q,g=valvetarget(t,i,lr,cm,d)
                a=a.lerp(p,w);b=b.slerp(q,w);c=c.lerp(g,w)
            pr=o.parent.matrix_world
            poses[o].append((t,pr.inverted()@a,pr.to_quaternion().inverted()@b,c))
    keypose(G.cam,camkeys)
    for o,keys in poses.items():keypose(o,keys)
    # Bottom-facing bell cranks stay inverted through the entire return.
    for i,lr,o in parts:
        if i<2:continue
        sx=1 if lr=='E' else -1
        o=pipe(i,lr)
        if i<11:
            o.rotation_mode='XYZ'
            rotate(o,(1575,(0.,0.,0.)),(1589,(0.,0.,0.)),(1594,(0.,0.,sx*4.69)),(1605,(0.,0.,sx*5.15)),(1620,(0.,0.,sx*5.20)))
        scale(o,(1574,(sx,-1.,1.)),(1590,(sx,-1.,1.)),(1602,(sx,-.922,.955)),(1612,(sx,-1.,1.)))
    G.cam.data.animation_data_clear()
    key(G.cam.data.dof,'aperture_fstop',[(f,aperture(f)) for f in range(1573,1679)])
    s.render.motion_blur_shutter=.186
    atframe(1585)
    return cases
