"""Moving print gate for the editable 96-frame declaration.
The four blades, countersunk studs, drive arms and shutters are independent
objects. Centreline coordinates are exported from the actual camera for the
printing pass. All data is generated in the scene; no reference media."""
from pathlib import Path
from math import sin,cos,pi
import bpy,json,sys
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

def install(z):
    obj,ctl,coll,key,loc,Builder=[z[k] for k in ('obj','ctrl','new_collection','key','keyloc','Build')]
    black,iron,steel,chrome,cable,cast,rib=[z[k] for k in ('ebony','belt','steel','edge','rubber','satin','rib')]
    parent=z['stage'];scene=z['s']
    sheet=coll('06     /     四叶折板   ·   Pressure plates')
    joint=coll('07     /     连杆、拉簧与销钉   ·   Draw gear')
    mesh_cache={}
    def duplicate(name,fn,col,home,tag):
        if tag not in mesh_cache:
            w=Builder();fn(w)
            o=w.finish(name,col,home);mesh_cache[tag]=o.data;return o
        o=obj(name,mesh_cache[tag],col);o.parent=home;return o
    def path(o,name,vs):
        o['pickup']=name
        o['trace_xyz']=[float(x)for v in vs for x in v]
    def panel(name,outline,m,p,thick=.067,lip=.013):
        n=len(outline)
        pts=[(x,y,z+q)for q in (0.,thick)for x,y,z in outline]
        fs=[list(reversed(range(n))),list(range(n,n*2))]
        for j in range(n):fs.append([j,(j+1)%n,(j+1)%n+n,n+j])
        me=bpy.data.meshes.new(name)
        me.from_pydata(pts,[],fs);me.update();me.materials.append(m)
        ob=obj(name,me,sheet);ob.parent=p
        mod=ob.modifiers.new('折边  ·  chamfer','BEVEL')
        mod.width=lip;mod.segments=3;mod.limit_method='ANGLE';mod.harden_normals=True
        return ob
    def stud(b):
        b.turn((0,0,-.113),(0,0,.153),[(0,.071),(.12,.101),(.21,.098),(.33,.089),(.81,.091),(.82,.119),(.878,.119),(.912,.114),(.963,.086),(1,.068)],iron,28)
        b.rod((0,0,.149),(0,0,.173),.049,chrome,6,.004)
        b.rod((0,0,.172),(0,0,.177),.027,black,6)
        b.ring(.097,.136,.0067,steel,44)
    def cage(b):
        for s in [-1,1]:
            b.rod((.145,s*.081,.0),(1.752,s*.081,0.),.0191,iron,14)
            b.rod((.18,s*.051,.034),(1.73,s*.051,.034),.0063,steel,10)
            for j in range(4):
                x=.19+.392*j
                b.rod((x,s*.082,.0),(x+.391,-s*.082,.0),.0093,rib,9)
        b.turn((0,0,0),(1.82,0,0),[(0,.075),(.041,.081),(.079,.077),(.081,.059),(.59,.059),(.61,.043),(.74,.042),(.742,.061),(.82,.061),(.83,.049),(.977,.049),(1,.03)],cast,32)
        b.rod((.222,0,0),(.245,0,0),.093,chrome,28,.005)
        for x in (1.18,1.203,1.226,1.249,1.272):
            b.rod((x,0,0),(x+.016,0,0),.052,steel,22,.003)
    def edge(b):
        b.rod((.11,.0,0.),(3.573,.0,0.),.021,steel,18,.004)
        b.rod((.16,.048,-.006),(3.47,.048,-.006),.009,iron,10)
        b.rod((.117,.024,.014),(2.51,.024,.014),.0041,chrome,10)
        for i in range(37):
            x=1.97+.041*i
            b.rod((x,0.,.0),(x,.026 if i%5 else .047,.014),.0047,iron,6)
        for x in (.251,.317,1.38,1.469,3.214):
            b.rod((x,0,0),(x+.044,0,0),.047,rib,18,.005)
    def line(b):
        b.turn((0,0,0),(0.,0.,1.),[(0,.037),(.037,.047),(.061,.051),(.116,.049),(.129,.023),(.237,.014),(.29,.0091),
            (.44,.0091),(.46,.014),(.681,.014),(.691,.0078),(.943,.0078),(.944,.019),(.983,.019),(1.,.029)],steel,12)
        for k in range(2):
            b.path([(.024*cos(t*45.+pi*k),.024*sin(t*45.+pi*k),.095+t*.273) for t in (i/115 for i in range(116))],.0074,rib if k else iron,9)
        for z in (.095,.371):b.rod((0,0,z),(0,0,z+.024),.038,black,19,.003)
    def cord(b):
        for i in (0,1):
            v=.07+.08*i
            b.path([(2.73+t*1.39,-.173-v*sin(t*pi),.053+.137*t) for t in (i/36 for i in range(37))],.0073,steel if i else cable,10)
    for sx in (-1,1):
        for sy in (-1,1):
            q=('N' if sy>0 else 'S')+('W' if sx<0 else 'E')
            unit=ctl('Gate    /    '+q,sheet,parent)
            unit.scale=(sx,sy,1.)
            unit['side_x']=sx;unit['side_y']=sy
            unit['guide']='Keyed independently from the main bell drive'
            lag=(1 if sy<0 else 0)+(.375 if sx>0 else .0)
            # Two independent stops. The out stroke starts underneath the line
            # of type. At contact the flywheel is still settling in its bearing.
            keys=[(1,1.197,3.963,-.64,-.464),(5,1.07,3.211,-.48,-.337),
                (9,.761,2.724,-.129,-.227),(13,.171,1.98,.459,-.057),
                (16,-.033,1.467,.669,.057),(19,.133,1.713,.598,.006),
                (24,.097,1.631,.636,.017),(34,.096,1.607,.613,.014),
                (59,.084,1.571,.618,.009),(72,.073,1.564,.616,.011),
                (76,.037,1.487,.661,.006),(79,.317,1.904,.579,-.073),
                (82,1.163,2.891,.26,-.279),(86,1.717,3.654,-.114,-.441),
                (94,3.231,4.791,-.88,-.746)]
            loc(unit,[(f+lag,(sx*x,sy*y,h))for f,x,y,h,a in keys])
            key(unit,'rotation_euler',[(f+lag,(.076*sy,-.031*sx,sx*sy*a))for f,x,y,h,a in keys])
            blade=ctl('Knife    /    '+q,sheet,unit)
            key(blade,'rotation_euler',[(f+lag,(angle,0.,0.))for f,angle in [(1,-1.36),(9,-1.19),(16,.14),(19,-.153),(25,-.037),(74,-.076),(79,-.41),(87,-1.33)]])
            outline=[(.103,-.061,-.043),(2.511,-.104,-.043),(3.611,-.131,-.043),
                (4.181,.121,-.043),(3.091,.289,-.043),(1.187,.113,-.043),(.189,.076,-.043)]
            mask=panel('Pressure leaf    /    '+q,outline,black,blade)
            path(mask,q+' blade',[(a,b,.029) for a,b,c in outline]+[(.103,-.061,.029)])
            ridge=duplicate('Serration    /    '+q,edge,sheet,blade,'edge')
            ridge.location=(.024,-.076,.049)
            path(ridge,q+' rake',[(.09,.0,.025),(.616,0,.027),(3.587,.0,.028)])
            for i,(x,y) in enumerate([(.192,.003),(2.67,.008),(3.601,.041)]):
                bolt=duplicate('Locking pin %s.%d'%(q,i),stud,joint,blade,'stud')
                bolt.location=(x,y,.015)
                path(bolt,q+f' pin{i}',[(0,0,.187)])
            arm=duplicate('Counterlever    /    '+q,cage,joint,unit,'cage')
            arm.location=(3.592,.034,.054)
            key(arm,'rotation_euler',[(f+lag,(0.,0.,a))for f,a in [(1,2.917),(8,2.756),(13,2.27),(16,1.488),(19,1.738),(21,2.161),(25,2.85),(28,2.955),(31,2.927),(65,2.941),(73,2.96),(76,2.741),(79,2.037),(84,2.863),(89,3.093)]])
            path(arm,q+' arm',[(0.,.0,.076),(.927,.0,.071),(1.84,.0,.066)])
            cap=duplicate('Crank head    /    '+q,stud,joint,arm,'stud');cap.location=(1.836,0,.0)
            path(cap,q+' pivot',[(0,0,.177)])
            # Keep the working spring exactly between its two pivots.
            gear=duplicate('Radial spring    /    '+q,line,joint,unit,'lacing')
            gear.location=(3.86,.409,.033)
            track=gear.constraints.new('DAMPED_TRACK');track.target=cap;track.track_axis='TRACK_Z'
            d=gear.driver_add("scale",2).driver
            d.type='SCRIPTED'; v=d.variables.new();v.name='length';v.type='LOC_DIFF'
            # Measure from an independent socket, never from the spring
            # being stretched, so the evaluation graph remains acyclic.
            socket=ctl('Tensioner    /    '+q,joint,unit);socket.location=gear.location
            v.targets[0].id=socket;v.targets[1].id=cap;d.expression='length'
            duplicate('Sleeved leads    /    '+q,cord,joint,unit,'leads')
            path(gear,q+' wire',[(0.,.0,.0),(0.,.0,.37),(0.,.0,1.)])
            # A narrow second vane folds behind the leading blade.
            flap=panel('Tie    /    '+q,[(.23,.063,-.11),(3.65,.072,-.11),
              (3.98,.42,-.11),(2.21,.291,-.11),(.227,.141,-.11)],cast,unit,.048,.009)
            key(flap,'rotation_euler',[(f+lag,(a,0.,0.)) for f,a in [(1,.91),(11,.53),(16,-.87),(26,-.26),(72,-.39),(79,.67),(87,1.28)]])
    z['panel']('06   /   Moving glint',6.2,.171,[
        (1,12,(-4.08,1.17,3.1),(-3.,-.1,0),19),(10,89,(-3.8,1.83,4.2),(-2,1,0),12),
        (16,196,(.3,3.87,5.8),(.2,.51,0),3),(26,67,(3.,4.9,4.6),(-1.,.8,0),-21),
        (60,65,(4.4,2.7,4.1),(1.,0.,0),-32),(74,78,(5.,-1.3,3.5),(3.,-.91,0),-61),
        (79,227,(.93,-4.,4.3),(.76,-.31,0),-2),(86,3,(-5.,-1.8,2.4),(-1.,-.26,0),-36)])
    scene['mechanical_gate']=1
    scene['design_aperture']='1920 x 867'
    scene.cycles.adaptive_min_samples=9
    scene.cycles.adaptive_threshold=.041
    scene.cycles.samples=56
    scene.render.motion_blur_shutter=.327

def pickup(scene,exr,f):
    # Writing camera-space trajectories beside the EXRs lets the printer
    # expose the previous states without re-rendering the complete movie.
    sample={}
    for o in scene.objects:
        if 'pickup' not in o:continue
        raw=o['trace_xyz'];ps=[]
        for i in range(0,len(raw),3):
            x,y,z=world_to_camera_view(scene,scene.camera,o.matrix_world@Vector(raw[i:i+3]))
            ps.append([round(1920.*x,4),round(107.+867.*(1.-y),4),round(z,5)])
        sample[o['pickup']]=ps
    exr.with_suffix('.json').write_text(json.dumps({'frame':f,'paths':sample},indent=1),encoding='utf8')
