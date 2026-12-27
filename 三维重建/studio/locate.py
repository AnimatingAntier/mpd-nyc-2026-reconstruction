"""Jump to the matching shot and, if available, the corresponding FX anchor.
Run by the inspector when the artist asks to open a scene. Does not write a file.
"""
import bpy,sys
args=sys.argv[sys.argv.index('--')+1:]
s=bpy.context.scene
s.frame_set(max(s.frame_start,min(s.frame_end,int(args[0]))))
name=args[1] if len(args)>1 else ''
target=s.objects.get(name) if name else None
if not target and name and 'engraved' in s:
    slot=name.split(' ')[0]
    if slot.isdigit():target=next((q for q in s.objects if q.get('index',-1)==int(slot)-1),None)
if target:
    layer=bpy.context.view_layer
    for obj in bpy.context.selected_objects:obj.select_set(False)
    if target.name in layer.objects:
        try:
            target.select_set(True);layer.objects.active=target
            for a in bpy.context.screen.areas if bpy.context.screen else []:
                if a.type=='PROPERTIES':
                    try:a.spaces.active.context='OBJECT'
                    except (TypeError,ValueError):pass
                elif a.type=='OUTLINER':
                    region=next((r for r in a.regions if r.type=='WINDOW'),None)
                    if region is None:continue
                    try:
                        with bpy.context.temp_override(area=a,region=region):
                            if bpy.ops.outliner.show_active.poll():bpy.ops.outliner.show_active()
                    except (RuntimeError,AttributeError,TypeError):pass
        except RuntimeError:pass
print('Located',s.name,s.frame_current,'->',target.name if target else 'timeline')
