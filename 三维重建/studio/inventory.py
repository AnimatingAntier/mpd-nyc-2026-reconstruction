"""Write a compact, local search index of the actual Blender objects in a shot.
Used on export or on demand by the desktop outliner. Files contain no scripts.
"""
from pathlib import Path
from collections import Counter
import gzip,json,os,sys
def scan(scene):
    objects=list(scene.objects)
    refs={o:j for j,o in enumerate(objects)}
    users=Counter((o.type,o.data.name) for o in objects if o.data)
    groups={o:[] for o in objects}
    for c in [scene.collection,*scene.collection.children_recursive]:
        for o in c.objects:
            if o in groups:groups[o].append(c.name)
    def animated(x):return bool(getattr(getattr(x,'animation_data',None),'action',None))
    rows=[]
    for o in objects:
        data=o.data
        mats=[m.material.name for m in o.material_slots if m.material]
        keys=getattr(data,'shape_keys',None)
        anim=animated(o) or animated(data) or animated(keys)
        text=data.body[:256] if o.type=='FONT' else ''
        desc=[o.name,o.type,refs.get(o.parent,-1),groups[o],data.name if data else '',
              users[(o.type,data.name)] if data else 0,mats,o.get('fx_type',''),int(anim),
              len(data.polygons) if o.type=='MESH' else 0,text]
        rows.append(desc)
    return rows
def store(scene,n,project,dest):
    dst=Path(dest)/'objects'/(n+'.json.gz')
    dst.parent.mkdir(parents=True,exist_ok=True)
    st=Path(project).stat()
    records=scan(scene)
    assert len(records)==len(set(r[0] for r in records))
    doc=dict(version=1,shot=n,size=st.st_size,saved=st.st_mtime_ns,
             schema=['name','type','parent','collections','data','users','materials','fx','animated','polygons','body'],objects=records)
    import hashlib
    with Path(project).open("rb") as fh:doc["sha256"]=hashlib.file_digest(fh,"sha256").hexdigest()
    doc["saved"]=0
    blob=json.dumps(doc,ensure_ascii=False,separators=(',',':')).encode('utf8')
    temp=dst.with_suffix('.writing')
    temp.write_bytes(gzip.compress(blob,compresslevel=4,mtime=0))
    os.replace(temp,dst)
    return len(records)
if __name__=='__main__':
    import bpy
    args=sys.argv[sys.argv.index('--')+1:]
    n,dest=args[:2]
    print('Indexed',store(bpy.context.scene,n,bpy.data.filepath,dest),'objects')
