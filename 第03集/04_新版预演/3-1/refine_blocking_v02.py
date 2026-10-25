import bpy,json,math
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent
out=P/'第03集_3-1_极简站位走位_v02.blend'
if out.exists():raise RuntimeError('Preserve existing output')
bpy.ops.wm.open_mainfile(filepath=str(P/'第03集_3-1_极简站位走位_v01.blend'))
s=bpy.context.scene
def curves(o):
    a=o.animation_data.action
    for layer in a.layers:
        for strip in layer.strips:
            bag=strip.channelbag(o.animation_data.action_slot)
            if bag:
                for fc in bag.fcurves:yield fc
maps={'粉桃':{625:613,643:621,655:625,673:631},'男生A':{1165:1151,1195:1163},'男生B':{1165:1151,1195:1163,1375:1345},'男生C':{1165:1147,1195:1153,1573:1549}}
for name,mapping in maps.items():
    for fc in curves(bpy.data.objects[name+'_整体移动']):
        for k in fc.keyframe_points:
            old=round(k.co.x)
            if old in mapping:
                delta=mapping[old]-old;k.co.x+=delta;k.handle_left.x+=delta;k.handle_right.x+=delta
        fc.update()
# Preserve body toward the conflict, with separate head attention for reaction shots.
for name in ['水仙花精灵','风铃草精灵']:
    r=bpy.data.objects[name+'_整体移动'];hd=bpy.data.objects[name+'_头部朝向'];p=r.location
    body=-math.atan2(7-p.x,6.3-p.y);head=-math.atan2(4.45-p.x,3.5-p.y)
    for fc in list(curves(r)):
        if fc.data_path=='rotation_euler' and fc.array_index==2:
            for k in fc.keyframe_points:k.co.y=body
    for f,a in [(1,head-body),(1081,head-body),(1105,0),(1680,0)]:
        hd.rotation_euler.z=a;hd.keyframe_insert(data_path='rotation_euler',frame=f)
    for fc in curves(hd):
        for k in fc.keyframe_points:k.interpolation='LINEAR'
readme=bpy.data.texts['阅读我_新版3-1']
readme.from_string(readme.as_string().replace('当前17桌17椅','当前16个课桌实例、17个椅子实例')+'\nv02自检修正：粉桃求援约1.25秒，男生快速撤步，男C约0.5秒到门前。反应和对白仍留原暂排时间。\n')
s.frame_set(1);s.camera=bpy.data.objects['审核_空间关系_非剧情相机']
s.render.resolution_x=1600;s.render.resolution_y=900
s['自检修正']='v02加快求援与避险；精灵身体面向男生，头朝桃子读反应'
bpy.ops.wm.save_as_mainfile(filepath=str(out))
data=json.loads((P/'站位走位_v01_状态.json').read_text(encoding='utf-8'))
data['output']=out.name;data['version']='v02';data['furniture_count']={'desk_instances':16,'chair_instances':17};data['revision']='求援/避险路径加快；精灵头身朝向分离；70秒仅暂排'
(P/'站位走位_v02_状态.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
for name,cam,f in [('v02_初始人物关系','审核_桃子与双精灵_非剧情相机',1),('v02_求援出口','审核_俯视_非剧情相机',621)]:
    s.camera=bpy.data.objects[cam];s.frame_set(f)
    if f==621:s.render.resolution_x=1280;s.render.resolution_y=1000
    s.render.filepath=str(P/(name+'.png'));bpy.ops.render.render(write_still=True)
print('REFINE_DONE')
