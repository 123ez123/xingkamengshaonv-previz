import bpy,json,math
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
R=Path(__file__).resolve().parents[1];shots=json.loads((R/'00_项目交接/镜头清单_v011.json').read_text(encoding='utf-8'));maps=json.loads((R/'05_内部审核/v010_时间重排.json').read_text(encoding='utf-8'))['maps']
subjects={'01_02':'精灵A','01_03':'精灵A','01_04':'精灵B','01_05':'精灵C','01_06':'精灵A','01_07':'精灵B','02_02':'苍冥夜','02_07':'桃子','02_11':'桃子','02_15':'桃子','02_16':'严诺一','02_17':'欧阳雪','02_19':'森木宇','02_21':'苍冥夜','02_22':'冰麒麟','02_23':'冰箭精灵','02_24':'君子兰精灵','02_25':'炮仗花精灵','02_27':'桃子','02_29':'桃子','02_31':'桃子','02_31C':'桃子','02_33':'森木宇','02_34':'欧阳雪','02_35':'严诺一','02_36':'森木宇','02_36B':'桃子','02_36C':'森木宇'}
def mapped(n,t):
 k=maps[n];x=t*24+1
 for (a,b),(aa,bb) in zip(k,k[1:]):
  if x<=aa:return b+(x-a)*(bb-b)/(aa-a)
 return k[-1][1]
report={'file':bpy.data.filepath,'libraries':[l.filepath for l in bpy.data.libraries],'images':len(bpy.data.images),'unpacked':[i.name for i in bpy.data.images if i.source=='FILE' and not i.packed_file],'scenes':[],'closeups':[],'bursts':[]}
for s in bpy.data.scenes:
 report['scenes'].append({'name':s.name,'frames':s.frame_end,'seconds':s.frame_end/24,'fps':s.render.fps,'cameras':len([o for o in s.objects if o.type=='CAMERA']),'cuts':len([m for m in s.timeline_markers if m.camera])})
for sh in shots:
 n=subjects.get(sh['镜号'])
 if not n:continue
 s=bpy.data.scenes[sh['场']];bpy.context.window.scene=s;c=s.objects[sh['相机']];h=next(o for o in s.objects if o.name.split('.')[0]==n+'_目光');fails=[];count=0
 for f in range(sh['起帧']+1,sh['止帧'],3):
  s.frame_set(f);bpy.context.view_layer.update();q=h.matrix_world.translation;uv=world_to_camera_view(s,c,q);front=(h.matrix_world.to_3x3()@Vector((0,-1,0))).normalized();cos=front.dot((c.matrix_world.translation-q).normalized());count+=1
  if not (.08<uv.x<.92 and .12<uv.y<.88 and uv.z>0) or cos<.35:fails.append({'frame':f,'uv':[round(uv.x,3),round(uv.y,3)],'front_cos':round(cos,3)})
 report['closeups'].append({'shot':sh['镜号'],'samples':count,'flagged':fails})
s=bpy.data.scenes['30-2_操场夜'];bpy.context.window.scene=s;e=s.objects['苍冥夜_ROOT']
for a,b in [(6.7,7.25),(16.6,17.1)]:
 f=mapped(s.name,a);ff=mapped(s.name,b);s.frame_set(math.floor(f),subframe=f%1);p=e.location.copy();s.frame_set(math.floor(ff),subframe=ff%1);q=e.location.copy()
 report['bursts'].append({'old_seconds':[a,b],'new_frames':[round(f,2),round(ff,2)],'new_seconds':(ff-f)/24,'distance_m':(q-p).length,'speed_m_s':(q-p).length/((ff-f)/24)})
(R/'05_内部审核/v011_技术检查.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print('REOPEN',len(report['libraries']),'libraries;',report['images'],'images;',len(report['unpacked']),'unpacked; samples',sum(x['samples'] for x in report['closeups']),'flags',[(x['shot'],len(x['flagged'])) for x in report['closeups'] if x['flagged']]);print('BURSTS',report['bursts'])
