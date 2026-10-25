import bpy,json,math
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
R=Path(__file__).resolve().parents[1]
shots=json.loads((R/'00_项目交接/镜头清单.json').read_text(encoding='utf-8'))
report={'file':bpy.data.filepath,'scenes':[],'libraries':[l.filepath for l in bpy.data.libraries],'images':len(bpy.data.images),'unpacked':[im.name for im in bpy.data.images if not im.packed_file and im.source=='FILE'],'closeup_checks':[]}
subjects={'01_02':'精灵A','01_03':'精灵A','01_04':'精灵B','01_05':'精灵C','01_06':'精灵A','01_07':'精灵B','02_02':'苍冥夜','02_07':'桃子','02_11':'桃子','02_15':'桃子','02_16':'严诺一','02_17':'欧阳雪','02_19':'森木宇','02_21':'苍冥夜','02_22':'冰麒麟','02_23':'冰箭精灵','02_24':'君子兰精灵','02_25':'炮仗花精灵','02_27':'桃子','02_29':'桃子','02_31':'桃子','02_33':'森木宇','02_34':'欧阳雪','02_35':'严诺一','02_36':'森木宇'}
for s in bpy.data.scenes:
 report['scenes'].append({'name':s.name,'fps':s.render.fps,'frames':[s.frame_start,s.frame_end],'cameras':len([m for m in s.timeline_markers if m.camera]),'objects':len(s.objects)})
for sh in shots:
 n=subjects.get(sh['镜号'])
 if not n:continue
 s=bpy.data.scenes[sh['场']];bpy.context.window.scene=s;h=next(o for o in s.objects if o.name.split('.')[0]==n+'_目光');c=s.objects[sh['相机']]
 fails=[];count=0
 for f in range(sh['起帧']+1,sh['止帧'],4):
  s.frame_set(f);bpy.context.view_layer.update();q=h.matrix_world.translation;p=world_to_camera_view(s,c,q);front=h.matrix_world.to_3x3()@Vector((0,-1,0));cos=front.normalized().dot((c.matrix_world.translation-q).normalized());count+=1
  if not (.08<p.x<.92 and .12<p.y<.88 and p.z>0) or cos<.35:fails.append({'frame':f,'head_uv':[round(p.x,3),round(p.y,3)],'front_cos':round(cos,3)})
 report['closeup_checks'].append({'shot':sh['镜号'],'subject':n,'sample_count':count,'flagged':fails})
(R/'05_内部审核/v009_工程技术检查.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print('REOPEN_OK','libraries',len(report['libraries']),'unpacked',len(report['unpacked']),'framing_flags',[(x['shot'],len(x['flagged'])) for x in report['closeup_checks'] if x['flagged']])





