import bpy,json,math
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
R=Path(__file__).resolve().parents[1];shots=json.loads((R/'00_项目交接/镜头清单_v014.json').read_text(encoding='utf-8'))
names={'01_02':'精灵A','01_03':'精灵A','01_04':'精灵B','01_05':'精灵C','01_06':'精灵A','01_07':'精灵B','02_02':'苍冥夜','02_07':'桃子','02_11':'桃子','02_15':'桃子','02_16':'严诺一','02_17':'欧阳雪','02_19':'森木宇','02_21':'苍冥夜','02_22':'冰麒麟','02_23':'冰箭精灵','02_24':'君子兰精灵','02_25':'炮仗花精灵','02_27':'桃子','02_29':'桃子','02_31':'桃子','02_31C':'桃子','02_33':'森木宇','02_34':'欧阳雪','02_35':'严诺一','02_36':'森木宇','02_36B':'桃子','02_36C':'森木宇'}
petowner={'桃子':'粉桃','欧阳雪':'冰果','严诺一':'紫珞'};groups=['02_14','02_18','02_20','02_32','02_39','02_40'];out={'file':bpy.data.filepath,'images':len(bpy.data.images),'unpacked_images':[i.name for i in bpy.data.images if i.source=='FILE' and not i.packed_file],'libraries':len(bpy.data.libraries),'sounds':[],'strips':[],'checks':[],'float_ranges':[]}
for sound in bpy.data.sounds:out['sounds'].append({'name':sound.name,'packed':bool(sound.packed_file),'filepath':sound.filepath})
for s in bpy.data.scenes:
 bpy.context.window.scene=s
 for st in s.sequence_editor.strips:out['strips'].append({'scene':s.name,'name':st.name,'start':st.frame_final_start,'end':st.frame_final_end,'mute':st.mute,'volume':st.volume})
 for c in [o for o in s.objects if o.type=='EMPTY' and ('悬浮层' in o.name or '位移表演层' in o.name)]:
  zs=[]
  for f in range(1,s.frame_end+1,3):s.frame_set(f);zs.append(c.location.z)
  out['float_ranges'].append({'scene':s.name,'layer':c.name,'z_min':min(zs),'z_max':max(zs)})
for sh in shots:
 name=names.get(sh['镜号']);pets=list(petowner.values()) if sh['镜号'] in groups else ([petowner[name]] if name in petowner else [])
 if not name and not pets:continue
 s=bpy.data.scenes[sh['场']];bpy.context.window.scene=s;c=s.objects[sh['相机']];flags=[];petflags=[];occlusions=[];count=0
 h=next((o for o in s.objects if name and o.name.split('.')[0]==name+'_目光'),None)
 root=next((o for o in s.objects if name and o.name.split('.')[0]==name+'_ROOT'),None)
 eyes=[o for o in s.objects if h and o.parent==h and '_眼' in o.name]
 for f in range(sh['起帧']+1,sh['止帧'],3):
  s.frame_set(f);bpy.context.view_layer.update();count+=1
  if h:
   q=h.matrix_world.translation;uv=world_to_camera_view(s,c,q);front=(h.matrix_world.to_3x3()@Vector((0,-1,0))).normalized();cos=front.dot((c.matrix_world.translation-q).normalized())
   if not (.08<uv.x<.92 and .12<uv.y<.88 and uv.z>0) or cos<.35:flags.append(f)
   dg=bpy.context.evaluated_depsgraph_get()
   for eye in eyes:
    q=eye.matrix_world.translation;orig=c.matrix_world.translation;v=q-orig;hit=s.ray_cast(dg,orig,v.normalized(),distance=v.length-.025)
    if hit[0]:
     ob=hit[4];ancestor=ob
     while ancestor and ancestor!=root:ancestor=ancestor.parent
     if ancestor!=root:occlusions.append({'frame':f,'eye':eye.name,'by':ob.name})
  for pn in pets:
   pr=s.objects[pn+'_ROOT'];meshes=[o for o in s.objects if o.parent==pr and o.type=='MESH'];uvs=[world_to_camera_view(s,c,o.matrix_world@Vector(p)) for o in meshes for p in o.bound_box]
   # Flag clipped or offscreen pet geometry only where that pet is the intended subject.
   if any(p.z>0 and (p.x<.005 or p.x>.995 or p.y<.005 or p.y>.995) for p in uvs):petflags.append({'frame':f,'pet':pn,'x':[round(min(p.x for p in uvs),3),round(max(p.x for p in uvs),3)],'y':[round(min(p.y for p in uvs),3),round(max(p.y for p in uvs),3)]})
 out['checks'].append({'shot':sh['镜号'],'samples':count,'head_flags':flags,'possible_eye_occlusions':occlusions,'pet_clipping':petflags})
(R/'05_内部审核/v014_技术检查.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8');print('PACKED_SOUND',sum(x['packed'] for x in out['sounds']),len(out['sounds']),'ACTIVE',len(out['strips']));print('FLAGS',[(x['shot'],len(x['head_flags']),len(x['possible_eye_occlusions']),len(x['pet_clipping'])) for x in out['checks'] if x['head_flags'] or x['possible_eye_occlusions'] or x['pet_clipping']])

