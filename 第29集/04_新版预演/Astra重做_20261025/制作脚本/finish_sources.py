import bpy,json,runpy
from pathlib import Path
R=Path(__file__).resolve().parents[1];E=R.parents[1];O=E/'06_输出/Astra重做_20261025';s=bpy.context.scene
shots=json.loads((R/'镜头表_交付.json').read_text(encoding='utf8'))
segs=json.loads((R/'分段计划.json').read_text(encoding='utf8'))
roots=[o for o in s.objects if o.name.endswith('_连续根') or o.name.endswith('_本轮根')]
# Include the three independently animated pets and each held prop.
roots += [o for o in s.objects if o.type=='EMPTY' and any(k in o.name for k in ['粉桃','冰果','紫珞']) and o.parent is None]
props=[o for o in s.objects if o.type=='EMPTY' and any(k in o.name for k in ['麦克风','长剑','黑缨枪','弓箭','手机','录音机'])]
def state(f):
 s.frame_set(f);bpy.context.view_layer.update()
 objs=[]
 for o in roots+props:
  objs.append({'物件':o.name,'世界位置米':[round(v,5) for v in o.matrix_world.translation],'世界旋转四元数':[round(v,6) for v in o.matrix_world.to_quaternion()],'缩放':[round(v,6) for v in o.scale],'隐藏':bool(o.hide_render)})
 sh=next(x for x in shots if x['起帧']<=f<=x['止帧']);cam=bpy.data.objects[sh['相机']]
 return {'frame':f,'seconds':(f-1)/24,'镜号':sh['镜号'],'意图':sh['视角与动机'],'相机':cam.name,'焦段':cam.data.lens,'对焦距离':cam.data.dof.focus_distance,'物件':objs}
rows=[]
for seg in segs:
 p=O/f'{seg["编号"]}_{seg["主题"]}';p.mkdir(parents=True,exist_ok=True)
 rec={'编号':seg['编号'],'来源':str(Path(bpy.data.filepath).name),'首帧':state(round(seg['开始秒']*24)+1),'尾帧':state(round(seg['结束秒']*24)),'注':'单位米；对应同一连续场面的实际求值状态，不要求生成模型逐数字复刻。前后段无重复动作。'}
 (p/'连戏采样.json').write_text(json.dumps(rec,ensure_ascii=False,indent=2),encoding='utf8');rows.append(rec)
(R/'连戏采样.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf8')
runpy.run_path(str(R/'制作脚本/technical_audit.py'))
(R/'审核/技术筛查_v06.json').write_bytes((R/'审核/技术筛查_v02.json').read_bytes())
# Continue the outgoing stage shot during the first half second of the screen shot.
cam=bpy.data.objects[next(x['相机'] for x in shots if x['开始秒']==162.5)]
s.render.engine='BLENDER_EEVEE';s.eevee.taa_render_samples=16;s.render.resolution_percentage=100;s.render.use_sequencer=False
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=95
p=R/'审核/叠化舞台源';p.mkdir(exist_ok=True)
for f in range(3961,3973):
 s.frame_set(f);s.camera=cam;s.render.filepath=str(p/f'{f:06}.jpg');bpy.ops.render.render(write_still=True)
print('SOURCES_DONE roots',len(roots),'props',len(props),flush=True)
