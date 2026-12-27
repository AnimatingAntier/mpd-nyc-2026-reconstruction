"""Cut highlights on the three return vanes of each horn.
The small luminous surface is part of the lathed geometry. It faces the
camera through the cage, so the truss can occlude the return at any angle.
"""
import bpy
from math import sin,cos,pi,exp
def join(z,q,parent,case):
    obj,material,polar,key=[z[i]for i in ('obj','material','cyl','key')]
    sx=1 if 'E' in q else -1
    sy=1 if 'N' in q else -1
    a,b,radius,height,sheel,ev={
      'NE':(.066,.591,4.306,-.29,.163,7.1),
      'SE':(.118,.57,4.224,-.281,.044,5.71),
      'NW':(.691,1.382,4.148,-.29,.131,9.87),
      'SW':(.432,1.047,4.213,-.252,.074,1.14)
    }[q]
    verts=[];gain=[];faces=[]
    bands=(0.,.019,.071,.318,.512,.713,.91,.957,.991,1.)
    for j in range(128):
        t=j/127.;ang=a+(b-a)*t
        w=.0051+sheel*(sin(t*pi)**.842)*(.671+.729*t)
        for i,v in enumerate(bands):
            br=[.09,.47,1.,.963,.927,.771,.383,.132,.467,.03][i]
            r=radius+(v-.52)*w+(.091 if q=='NE' else .026)*cos(4.02*t)
            h=height+.051*sin(2.39*t)-.451*(v-.73)**2*w
            verts.append(polar(r,ang,h))
            strength=(.983+.017*cos(13.1*v))*exp(-((t-.377)/(.197 if q=='NE' else .291))**2)
            gain.append(br*strength)
            if not i or not j:continue
            k=len(verts)-1
            n=len(bands)
            faces.append((k-n-1,k-1,k,k-n))
    name='Returned arc · 高光楔    /    '+q
    mat=material('Reflected arc    /    '+q,.167,.961,.135)
    tree=mat.node_tree;nodes=tree.nodes
    bs=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
    attr=nodes.new("ShaderNodeAttribute");attr.attribute_name="Incidence";attr.location=(-363,-319)
    tree.links.new(attr.outputs['Fac'],bs.inputs['Emission Color'])
    me=bpy.data.meshes.new(name)
    me.from_pydata(verts,[],faces);me.update();me.materials.append(mat)
    me.polygons.foreach_set('use_smooth',[True]*len(faces))
    p=me.attributes.new('Incidence','FLOAT','POINT')
    p.data.foreach_set('value',gain)
    o=obj(name,me,case);o.parent=parent
    # Reflected glints are visible only along the camera direction.
    o.visible_shadow=False;o.visible_diffuse=False;o.visible_glossy=False;o.visible_transmission=False;o.visible_volume_scatter=False
    if hasattr(mat,'cycles'):mat.cycles.emission_sampling='NONE'
    e=bs.inputs['Emission Strength']
    for f,u in [(1,.0),(9,.037),(15,.16),(18,.27),(25,.81),(32,.984),(55,1.049),(74,.91),(79,1.24),(84,.088),(88,.0)]:
        e.default_value=u*ev;e.keyframe_insert(data_path='default_value',frame=f)
