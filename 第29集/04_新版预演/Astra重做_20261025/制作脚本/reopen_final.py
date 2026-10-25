import bpy,json,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[1];E=R.parents[1];O=E/'06_输出/Astra重做_20261025';s=bpy.data.scenes['第29集_Astra_连续场面']
shots=json.loads((R/'镜头表_交付.json').read_text(encoding='utf8'));segs=json.loads((R/'分段计划.json').read_text(encoding='utf8'))
paths=[]
for sc in bpy.data.scenes:
 if not sc.sequence_editor:continue
 for st in sc.sequence_editor.strips:
  if st.type=='MOVIE':paths.append({'场景':sc.name,'type':st.type,'path':st.filepath,'exists':Path(bpy.path.abspath(st.filepath)).exists()})
  if st.type=='SOUND':paths.append({'场景':sc.name,'type':st.type,'path':st.sound.filepath,'packed':bool(st.sound.packed_file),'exists':Path(bpy.path.abspath(st.sound.filepath)).exists()})
roots=[o for o in s.objects if o.name.endswith('_连续根') or (o.type=='EMPTY' and o.parent is None and any(k in o.name for k in ['粉桃','冰果','紫珞']))]
parts=[o for o in s.objects if o.name.endswith(('_mic','_phone','_radio','_sword','_bow','_spear')) or '_手块' in o.name or o.name=='超市路人_举起待砸商品']
def state(f):
 s.frame_set(f);bpy.context.view_layer.update();sh=next(x for x in shots if x['起帧']<=f<=x['止帧']);cam=bpy.data.objects[sh['相机']]
 return {'frame':f,'seconds':(f-1)/24,'镜号':sh['镜号'],'相机':cam.name,'焦段':cam.data.lens,'物件':[{'物件':o.name,'父级':o.parent.name if o.parent else None,'世界位置米':[round(v,5) for v in o.matrix_world.translation],'世界旋转四元数':[round(v,6) for v in o.matrix_world.to_quaternion()],'缩放':[round(v,6) for v in o.scale],'隐藏':bool(o.hide_render)} for o in roots+parts]}
samples=[]
for seg in segs:
 p=O/f'{seg["编号"]}_{seg["主题"]}';rec={'编号':seg['编号'],'来源':'第29集_最终白模镜头预演.blend','首帧':state(round(seg['开始秒']*24)+1),'尾帧':state(round(seg['结束秒']*24)),'注':'实际求值；米；主场景接续；P07尾包含叠化后的幕墙画面。'};samples.append(rec);(p/'连戏采样.json').write_text(json.dumps(rec,ensure_ascii=False,indent=2),encoding='utf8')
(R/'连戏采样.json').write_text(json.dumps(samples,ensure_ascii=False,indent=2),encoding='utf8')
old=json.loads((R/'审核/旧工程保留哈希.json').read_text(encoding='utf-8-sig'));oldmatch=hashlib.sha256(Path(old['Path']).read_bytes()).hexdigest().upper()==old['Hash']
fps=[sc.render.fps for sc in bpy.data.scenes];im=[{'name':i.name,'packed':bool(i.packed_file)} for i in bpy.data.images];so=[{'name':i.name,'packed':bool(i.packed_file)} for i in bpy.data.sounds]
cams=[m for m in s.timeline_markers if m.camera]
speeds=[]
for name,a,b in [('袭击黑球_0',4.9,5.6),('袭击黑球_0',28.4,29.0),('苍冥夜_本轮黑雾根',247,249.6)]:
 o=bpy.data.objects[name];s.frame_set(round(a*24)+1);pa=o.matrix_world.translation.copy();s.frame_set(round(b*24)+1);pb=o.matrix_world.translation.copy();speeds.append({'object':name,'seconds':[a,b],'distance_m':round((pb-pa).length,3),'mean_speed_m_s':round((pb-pa).length/(b-a),3),'note':'仅爆发区间几何速度；摄影机中的速度与命中反应仍以实际回放审核'})
assert len(cams)==88 and len(im)==28 and all(x['packed'] for x in im) and all(x['packed'] for x in so) and not bpy.data.libraries and oldmatch
assert all(x['exists'] or x.get('packed') for x in paths)
report={'file':bpy.data.filepath,'sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'reopen':'passed','frames':[s.frame_start,s.frame_end],'fps':fps,'resolution':[s.render.resolution_x,s.render.resolution_y],'camera_markers':len(cams),'libraries':[],'images':im,'sounds':so,'sequence_dependencies':paths,'old_file_unchanged':oldmatch,'attack_samples':speeds,'user_approval':'not_claimed'}
(R/'审核/最终重开核验.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8');print('REOPEN_PASSED',len(im),len(so),len(paths),flush=True)
