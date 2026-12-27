"""Run inside background Blender. Collection switches are in memory only."""
import bpy,sys,math,json,time
from pathlib import Path
from mathutils import Vector
base=Path(__file__).resolve().parents[1]
cg=base.parent/'三维重建'
# Hero source frames, local camera frames and successive visible groups.
LAYOUT={
 '03':(126,16,[[3],[2],[1],[6],[5],[7],[8],[9],[10]]),
 '28':(947,29,[[21,25],[22,23,24],['return'],[1,2],[3,4,5],[6,7,8],[9,10,11],[12,13,14,15],[26,27]]),
 '37':(1212,27,[[10],[11],[12],[14,15],[13],[16],[17],[18],[19]]),
 '45':(1541,31,[[22,23,24,25,28],[26,27],[33,34],[31,32],[41,42,43,61],[44,45,46,62],[51],[52,53],[54,56,57,59,63]])
}
def setup(s):
 s.render.engine='BLENDER_WORKBENCH'; s.render.resolution_x=3840;s.render.resolution_y=1734;s.render.resolution_percentage=100
 s.render.image_settings.media_type='IMAGE';s.render.image_settings.file_format='PNG'
 s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='8'
 s.render.image_settings.compression=14;s.render.film_transparent=False
 s.render.use_motion_blur=False;s.render.use_compositing=False;s.render.use_sequencer=False
 s.camera.data.dof.use_dof=False;s.world.color=(.005,.006,.009)
 s.view_settings.view_transform='Standard';s.view_settings.look='None'
 s.view_settings.exposure=-.16;s.view_settings.gamma=1.
 sh=s.display.shading
 s.display.render_aa='16'
 sh.light='STUDIO';sh.studio_light='paint.sl'
 sh.color_type='SINGLE';sh.single_color=(.46,.565,.621)
 sh.show_specular_highlight=True;sh.show_shadows=True;sh.show_cavity=True
 sh.cavity_type='BOTH';sh.cavity_ridge_factor=1.21;sh.cavity_valley_factor=1.69
 sh.curvature_ridge_factor=1.34;sh.curvature_valley_factor=1.11
 sh.show_object_outline=True;sh.object_outline_color=(.013,.039,.043)
 s.display.matcap_ssao_distance=.327;s.display.matcap_ssao_samples=18;s.display.shadow_shift=.347
 s.display.light_direction=Vector((-.317,-.711,.578)).normalized()
def run(n):
 f,k,order=LAYOUT[n];start=time.time()
 folder=base/'layers'/n;folder.mkdir(exist_ok=True,parents=True)
 bpy.ops.wm.open_mainfile(filepath=str(cg/'scenes'/f'{n}.blend'),load_ui=False,use_scripts=False)
 s=bpy.context.scene;s.frame_set(k)
 setup(s)
 batches=[[] for group in order];mapping={z:i for i,group in enumerate(order) for z in group}
 for o in s.objects:
  if o.type not in ('MESH','CURVE','FONT','SURFACE','META','VOLUME') or o.hide_render:continue
  o.hide_render=True
  if not o.visible_camera:continue
  tags=[q.name for q in o.users_collection if q.name[:2].isdigit()]
  tag=tags[0] if tags else '99'
  idx='return' if n=='28' and '·' in tag and tag[:2] in ('12','13') else int(tag[:2])
  batches[mapping.get(idx,8)].append(o)
 log=[]
 for j,batch in enumerate(batches):
  for ob in batch:ob.hide_render=False
  file=folder/f'geometry_{j:02d}.png';s.render.filepath=str(file)
  if '--reuse' not in sys.argv or not file.exists():bpy.ops.render.render(write_still=True)
  log.append({'group':order[j],'added':len(batch),'visible':sum(map(len,batches[:j+1])),'file':file.name})
  print('LAYER',n,j,log[-1]['visible'],round(time.time()-start,2),flush=True)
 (folder/'objects.json').write_text(json.dumps(dict(scene=n,frame=f,camera_frame=k,steps=log),indent=1),encoding='utf8')
args=sys.argv[sys.argv.index('--')+1:]
for n in [a for a in args if a in LAYOUT] or LAYOUT:run(n)
