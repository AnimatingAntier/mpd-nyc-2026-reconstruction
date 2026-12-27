"""Editable, object-locked light writing for 05 and 46–48. No image inputs.

Each pass is a regular 3D poly curve with zero render radius. Its points,
keyed exposure and relative time samples are read from the evaluated scene.
Changing the geometry, moving its parent or animating the lens affects the
whole exposure including earlier, already extinguished, glints. A non-zero
register property locks the geometry to the lens at that exposure.
"""
from math import cos,sin,pi,floor
from mathutils import Vector,Matrix

def pen(name,parent,paths,keys=1.,weight=1.,*,closed=False,fill=False,
        memory=0,fade=.27,loss=.69,style='line',pos=(0,0,0),layer=None,
        **attrs):
    from rig import G,create,custom,prop,bpy
    if not paths:raise ValueError('A trace needs at least two points')
    if isinstance(paths[0][0],(float,int)):paths=[paths]
    curve=bpy.data.curves.new(name,'CURVE')
    curve.dimensions='3D';curve.resolution_u=1
    for path in paths:
        s=curve.splines.new('POLY')
        s.points.add(len(path)-1);s.use_cyclic_u=bool(closed or fill)
        for pt,q in zip(s.points,path):pt.co=(*q,1.)
    o=create(name,curve,pos,p=parent,c=layer or G.fx)
    o.show_in_front=False;o.display_type='WIRE'
    o.visible_camera=False;o.visible_shadow=False;o.visible_diffuse=False
    o.visible_glossy=False;o.visible_volume_scatter=False;o.visible_transmission=False
    o['fx_type']='pen_trace';o['style']=style
    prop(o,'line_weight',float(weight),.01,128.,'Stroke width in 1920 gate units, before the optical diffusion')
    prop(o,'filled',int(fill),0,1)
    prop(o,'memory',int(memory),0,8,'Number of trailing exposures in the film gate')
    prop(o,'fade',float(fade),0.,1.,'Energy at the first delayed exposure')
    prop(o,'loss',float(loss),0.,1.,'Factor applied at each subsequent exposure')
    for k,v in dict(amount=keys,**attrs).items():
        if isinstance(v,list):custom(o,k,*v)
        else:prop(o,k,float(v) if k=='amount' else v)
    return o

def pin(parent,frame,at=None):
    """Map layout measurements onto a construction plane affixed to a 3D part.
    Only used at build time. The resulting splines have local XYZ vertices.
    'at' selects the pivot of the plane, or another local XYZ point.
    Optional z on each layout vertex is its depth relative to that plane.
    """
    from rig import atframe,G
    atframe(frame);cam=G.cam
    cm=cam.matrix_world.copy()
    part=parent.matrix_world.copy() if parent is not None else Matrix.Identity(4)
    origin=part@Vector(at or (0.,0.,0.))
    dist=-(cm.inverted()@origin).z
    inv=part.inverted()@cm
    ortho=cam.data.type=='ORTHO'
    scale=cam.data.ortho_scale if ortho else cam.data.sensor_width/cam.data.lens
    def lift(x,y,z=0.):
        d=dist+z;unit=scale*(1. if ortho else d)/1920.
        return tuple(inv@Vector(((x-960)*unit,(433.5-y)*unit,-d)))
    return lambda paths:[[lift(*q) for q in p] for p in paths]

def expose(scene,fx):
    """Serialize curve samples to the shot's existing optical sidecar.
    Per-frame renders, batches and resumptions take the same path. No
    dependency on a previous EXR or a particular playback direction.
    """
    pens={d['name']:d for d in fx if d['fx_type']=='pen_trace'}
    if not pens:return
    f0=scene.frame_current;sub=scene.frame_subframe
    n=min(f0-scene.frame_start+int(scene.get('lead_exposures',0)),max(int(d.get('memory',0)) for d in pens.values()))
    for d in pens.values():d['exposures']=[]
    try:
        # A step print reuses a pen position while its brightness changes.
        # Evaluate the drawing and the lens together at the registration time.
        # A dark pen is recorded once too. The optical editor can thus
        # strike it on another frame without changing the original key.
        jobs=[(lag,0,f0-lag) for lag in range(n+1)]
        regs={int(d.get('register',0)) for d in pens.values()}
        jobs.extend((0,r,max(1,r-scene['source_first']+1)) for r in sorted(regs) if r)
        for lag,r,frame in jobs:
            if frame!=scene.frame_current:scene.frame_set(frame,subframe=sub)
            deps=__import__('bpy').context.evaluated_depsgraph_get()
            cam=scene.camera.evaluated_get(deps);eye=cam.matrix_world.normalized().inverted()
            ortho=cam.data.type=='ORTHO'
            ax=1920./(cam.data.ortho_scale if ortho else cam.data.sensor_width/cam.data.lens)
            def project(q):
                if q.z>=-cam.data.clip_start:return None
                k=ax if ortho else -ax/q.z
                return [round(960.+k*q.x,4),round(433.5-k*q.y,4)]
            for name,d in pens.items():
                if lag>d['memory'] or int(d.get('register',0))!=r:continue
                o=scene.objects[name].evaluated_get(deps)
                a=d['amount'] if r else float(o.get('amount',1.))
                if (lag and a<=.00005) or o.hide_render:continue
                view=eye@o.matrix_world
                paths=[]
                for spline in o.data.splines:
                    if spline.type=='BEZIER':
                        from mathutils.geometry import interpolate_bezier
                        points=[];bb=list(spline.bezier_points)
                        if spline.use_cyclic_u:bb.append(bb[0])
                        for p,q in zip(bb,bb[1:]):
                            points.extend(interpolate_bezier(p.co,p.handle_right,q.handle_left,q.co,16)[:-1])
                        points.append(bb[-1].co)
                    else:points=[p.co.xyz for p in spline.points]
                    coords=[project(view@p) for p in points]
                    if len(coords)<2 or None in coords:continue
                    if spline.use_cyclic_u:coords.append(coords[0])
                    paths.append(coords)
                if paths:d['exposures'].append([lag,round(a,6),round(float(o['line_weight']),4),paths])
    finally:
        if scene.frame_current!=f0:scene.frame_set(f0,subframe=sub)
