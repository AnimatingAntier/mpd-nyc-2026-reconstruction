"""Render a temporary variant from the saved geometry. Never save over the production scene."""
import bpy,sys,os,math
from pathlib import Path
args=[str(Path(__file__).resolve().parents[1]), str(Path(__file__).resolve().parents[2]/"delivery"/"test_hydrant")]
scene=bpy.context.scene
assert scene.name.startswith('01'), 'Please open scenes/01.blend in Blender first.'
scene.frame_set(65)
file=Path(args[0])/'render.py'
def match(prefix):
    return next(o for o in scene.objects if o.name.startswith(prefix))
a=match('Hydrant  /');m=match('Hydrant scan')
assert m.parent==a
print('ANCHOR BEFORE',m.matrix_world.translation[:])
a.location.x+=1.18;a.location.y-=.46
a.rotation_euler.z=math.radians(45)
a.scale=(1.35,1.35,1.35)
# Disable only the north globe. Leave wires, fog, uplight and camera unchanged.
b=bpy.data.materials.get('Opal • north')
b.node_tree.animation_data_clear()
next(n for n in b.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Emission Strength'].default_value=0.
match('Marker • EAST 0').hide_render=True
bpy.context.view_layer.update()
print('ANCHOR AFTER',m.matrix_world.translation[:])
sys.argv=[sys.argv[0],'--',args[1],'32','12','64']
exec(compile(file.read_text(encoding='utf8'),str(file),'exec'))
