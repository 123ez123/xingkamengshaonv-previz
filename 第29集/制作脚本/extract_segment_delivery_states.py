import bpy,json,math
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
EP=Path(__file__).resolve().parents[1];OUT=EP/'04_新版预演'
file=OUT/'第29集_电影白模预演_最终版.blend'
bpy.ops.wm.open_mainfile(filepath=str(file));s=bpy.data.scenes['第29集_连续预演'];bpy.context.window.scene=s
rows=json.loads((OUT/'镜头表_v16.json').read_text(encoding='utf-8'))
segments=json.loads((EP/'06_输出/最终版_30秒内分段/分段核验.json').read_text(encoding='utf-8'))['segments']
params=json.loads((EP/'02_资产/角色参数.json').read_text(encoding='utf-8'))
def scene_groups(r):
    q=r['source_shot']
    if q in [45,54,60]:return {'05','07'}
    if q in [59,61,62,63]:return {'06','07'}
    if q==9 or 41<=q<=50 or q==58:return {'04','05','07'}
    if q==26:return {'07'}
    return {'01','02','03','07'}
def position(o):return [round(v,4) for v in o.matrix_world.translation]
def state(r,f):
    s.frame_set(f);bpy.context.view_layer.update();cam=bpy.data.objects[r['camera']]
    data={}
    for who,a in params.items():
        root=bpy.data.objects[who+'_整体移动'];head=bpy.data.objects[who+'_头部朝向']
        face=head.matrix_world.to_quaternion()@Vector((0,-1,0));q=world_to_camera_view(s,cam,head.matrix_world.translation)
        data[who]={'root_xyz_m':position(root),'face_forward_xyz':[round(x,4) for x in face],
          'head_screen_xy':[round(q.x,4),round(q.y,4)],'head_in_frame':bool(q.z>0 and 0<=q.x<=1 and 0<=q.y<=1)}
    props={}
    for name in ['桃子_右手话筒','君子兰_剑柄','冰箭_弓','幽冥_中式黑缨枪','AI精灵_手机握持','热搜精灵_手机握持','信号_设备握持','苍冥夜_云团根','被踢翻的垃圾桶','被推倒的单车']:
        o=bpy.data.objects.get(name)
        if o:props[name]={'xyz_m':position(o),'world_scale':[round(x,4) for x in o.matrix_world.to_scale()]}
    for o in s.objects:
        if o.name.endswith('_整体移动') and ('路人' in o.name):
            props[o.name]={'xyz_m':position(o),'world_scale':[round(x,4) for x in o.matrix_world.to_scale()]}
    return {'frame':f,'shot':r['id'],'source_shot':r['source_shot'],'camera':r['camera'],
      'camera_xyz':position(cam),'actors':data,'props':props,'active_collection_prefixes':sorted(scene_groups(r))}
records=[]
for seg in segments:
    part=[r for r in rows if seg['start_frame']<=r['start']<=seg['end_frame']]
    shotstates=[]
    for r in part:
        shotstates.append(state(r,(r['start']+r['end'])//2))
    records.append({'segment':seg['segment'],'start':state(part[0],seg['start_frame']),
      'end':state(part[-1],seg['end_frame']),'shot_mid_states':shotstates})
result={'source':file.name,'coordinate_system':'Blender世界坐标，米；不是画面左右。face_forward_xyz为头部局部-Y转换到世界的朝向。投影只说明头部中心位置，不等于无遮挡证明。',
 'collection_names':[c.name for c in s.collection.children],
 'objects':[o.name for o in s.objects if o.type in ['EMPTY','FONT']], 'segments':records}
(OUT/'逐段资产与连戏提取.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print('SEGMENT_STATES_EXTRACTED',len(records),flush=True)
