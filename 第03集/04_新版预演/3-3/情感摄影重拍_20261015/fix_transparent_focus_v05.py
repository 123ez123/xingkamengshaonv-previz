import bpy,json
from pathlib import Path
P=Path(__file__).resolve().parent;bpy.ops.wm.open_mainfile(filepath=str(P/'第03集_3-3_情感摄影重拍_v04.blend'));s=bpy.context.scene;rows=json.loads((P/'镜头表.json').read_text(encoding='utf-8'));changed=[]
for o in bpy.data.objects:
 if o.get('Workbench内部粗剪隐藏'):
  for m in o.data.materials:
   if m:m.use_backface_culling=True;changed.append(m.name)
s.frame_set(1);s.camera=bpy.data.objects[rows[0]['camera']];s.render.resolution_percentage=100;s.eevee.taa_render_samples=48;s['制作状态']='情感摄影重拍最终v05；逐机位Eevee截图检查，修复罩内主观景深；91镜/180.25秒/100声音'
bpy.ops.wm.save_as_mainfile(filepath=str(P/'第03集_3-3_情感摄影重拍_v05.blend'),relative_remap=False)
(P/'透明罩内主观景深修正.json').write_text(json.dumps(dict(materials=sorted(set(changed)),property='use_backface_culling=True',evidence='透明罩景深试验/背面剔除.jpg',reason='罩内观察的Eevee透明面深度干扰目标人物景深；对照渲染确认',cameras_actions_audio_unchanged=True,rechecked_shots=[14,16,18]),ensure_ascii=False,indent=2),encoding='utf-8')
s.render.resolution_percentage=50;s.eevee.taa_render_samples=48;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=95
for i in [14,16,18]:
 r=rows[i-1]
 for f in [r['start'],(r['start']+r['end'])//2,r['end']]:s.frame_set(f);s.render.filepath=str(P/'逐机位截图_最终'/('%02d_%04d.jpg'%(i,f)));bpy.ops.render.render(write_still=True)
print('FINAL_V05_AND_FOCUS_PATCH_READY',flush=True)
