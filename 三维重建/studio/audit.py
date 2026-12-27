"""Blender background project check. No rendering, playback, saving, or scene changes.
blender -b --factory-startup -P audit.py -- <manifest folder> [00 01 ... 48]
"""
from pathlib import Path
from collections import Counter
import sys,bpy,json,csv,time,os
ART=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ART/'studio'));sys.dont_write_bytecode=True
import inventory
def path_of(n):
    if n=='00B':return ART/'opening/02_Letterpress.blend'
    return ART/'opening/01_Bell_Array.blend' if n=='00' else ART/'scenes'/(n+'.blend')
def external(ref,kind):
    if not ref.filepath or ref.filepath=='<builtin>':return None
    path=Path(bpy.path.abspath(ref.filepath))
    packed=bool(getattr(ref,'packed_file',None) or getattr(ref,'packed_files',[]))
    return dict(name=ref.name,kind=kind,file=path.name,packed=packed,ok=packed or path.is_file())
def actions():
    curves=points=0
    for a in bpy.data.actions:
        for layer in a.layers:
            for strip in layer.strips:
                for slot in a.slots:
                    bag=strip.channelbag(slot)
                    if bag:
                        curves+=len(bag.fcurves)
                        points+=sum(len(fc.keyframe_points) for fc in bag.fcurves)
    return curves,points
def overview(n):
    path=path_of(n)
    if not path.is_file():raise FileNotFoundError(path)
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    s=bpy.context.scene;r=s.render;objs=s.objects
    if len(bpy.data.sounds) or len(bpy.data.movieclips) or any(im.source=='MOVIE' for im in bpy.data.images):
        raise ValueError('Unexpected media in '+n)
    if any(text.use_module for text in bpy.data.texts):raise ValueError('Embedded module in '+n)
    print('MEDIA',n,'text blocks',len(bpy.data.texts),'libraries',len(bpy.data.libraries),flush=True)
    used=[im for im in bpy.data.images if im.source=='FILE' and im.users]
    links=[(x,'font') for x in bpy.data.fonts if x.users]+[(x,'image') for x in used]+[(x,'library') for x in bpy.data.libraries]
    assets=[q for q in (external(o,k) for o,k in links) if q]
    settings={k:s[k] for k in s.keys() if type(s[k]) in [int,float,str,bool]}
    anchors=[]
    fx=[]
    for o in objs:
        if o.get('fx_type'):
            a={k:o[k] for k in o.keys() if type(o[k]) in [int,float,str,bool]}
            fx.append(dict(name=o.name,parent=o.parent.name if o.parent else None,settings=a))
        elif o.type=='EMPTY' and (not o.parent or ' / ' in o.name or '·' in o.name or o.animation_data):
            anchors.append(o.name)
    meshes=[m for m in bpy.data.meshes if m.users]
    fc,kp=actions()
    return dict(shot=n,file=path.relative_to(ART).as_posix(),size=path.stat().st_size,scene=s.name,
            timeline=[s.frame_start,s.frame_end],fps=r.fps/r.fps_base,engine=r.engine,
            width=r.resolution_x,height=r.resolution_y,percent=r.resolution_percentage,
            samples=s.cycles.samples,camera=s.camera.name if s.camera else '',
            objects=len(objs),by_type=dict(Counter(o.type for o in objs)),
            parented=sum(o.parent is not None for o in objs),actions=len(bpy.data.actions),curves=fc,keyframes=kp,
            mesh_data=len(meshes),shape_keys=sum(len(m.shape_keys.key_blocks) for m in meshes if m.shape_keys),
            vertices=sum(len(m.vertices) for m in meshes),polygons=sum(len(m.polygons) for m in meshes),
            placed_polygons=sum(len(o.data.polygons) for o in objs if o.type=='MESH'),
            materials=[m.name for m in bpy.data.materials if m.users],assets=assets,
            collections=[dict(name=q.name,count=len(q.all_objects)) for q in s.collection.children],
            anchors=anchors,fx=fx,settings=settings,view_frame=s.frame_current,
            markers=[dict(f=m.frame,name=m.name) for m in sorted(s.timeline_markers,key=lambda k:k.frame)])
def run(args):
    selected=args[1:] or ['00']+['%02d'%j for j in range(1,49)]
    errors=[]
    out=Path(args[0]);out.mkdir(exist_ok=True,parents=True)
    ranges={'00':96,'00B':96}
    if '00' in selected and '00B' not in selected:selected.insert(selected.index('00')+1,'00B')
    with open(ART/'studio/shots.csv',encoding='utf-8-sig') as f:
        for shot in csv.DictReader(f):
            ranges[shot['number']]=int(shot['edit_out'])-int(shot['edit_in'])+1
    for n in selected:
        record=overview(n)
        dest=out/'letterpress' if n=='00B' else out
        dest.mkdir(exist_ok=True,parents=True)
        if n=='00B':
            casts=[o for o in bpy.context.scene.objects if 'index' in o]
            text=''.join(q['character'] for q in sorted(casts,key=lambda x:x['index']))
            if text!=bpy.context.scene.get('layout') or len(casts)!=16:errors.append([n,'glyphs',text])
        count=inventory.store(bpy.context.scene,n,path_of(n),dest)
        if count!=record['objects']:errors.append([n,'inventory count'])
        if record['timeline']!=[1,ranges[n]] or record['fps']!=24 or not record['camera']:errors.append([n,record['timeline'],record['fps'],record['camera']])
        if (record['width'],record['height'],record['percent'])!=(3840,1734,100):errors.append([n,'resolution',record['width'],record['height'],record['percent']])
        if record['objects']<1 or record['polygons']<1:errors.append([n,'empty'])
        for x in record['assets']:
            if not x['ok']:errors.append([n,'missing',x])
        print('CHECK',n,record['objects'],'objects',record['polygons'],'polygons',record['keyframes'],'keyframes',len(record['fx']),'compositing controls',flush=True)
        (dest/(n+'.json')).write_text(json.dumps(record,indent=1,ensure_ascii=False),encoding='utf8')
    print('CHECKED',len(selected),'STAGES',flush=True)
    if errors:raise RuntimeError(json.dumps(errors,ensure_ascii=False))
if __name__=='__main__':run(sys.argv[sys.argv.index('--')+1:])
