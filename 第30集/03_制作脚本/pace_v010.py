import bpy,json,math
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parents[1]
src=json.loads((R/'00_项目交接/镜头清单.json').read_text(encoding='utf-8'))
dur1=[60,36,168,144,144,64,28,48,120]
dur2=[48,24,18,30,24,24,20,18,30,26,20,36,24,60,72,28,56,24,156,24,108,22,18,22,24,30,120,48,40,96,348,60,96,144,204,300,144,120,40,108]
subjects={}
def curves(id):
 if not id.animation_data or not id.animation_data.action:return []
 return [f for l in id.animation_data.action.layers for st in l.strips for bag in st.channelbags for f in bag.fcurves]
def key(o,t,a,v):setattr(o,a,v);o.keyframe_insert(data_path=a,frame=round(t*24)+1)
def cam(s,code):return next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('CAM_'+code+'_'))
def aim(o,t,p,q):key(o,t,'location',p);key(o,t,'rotation_euler',(Vector(q)-Vector(p)).to_track_quat('-Z','Y').to_euler())
def head(s,n):return next(o for o in s.objects if o.name.split('.')[0]==n+'_目光')
def root(s,n):return next(o for o in s.objects if o.name.split('.')[0]==n+'_ROOT')
def newcam(s,code,base,lens):
 c=base.copy();c.data=base.data.copy();c.animation_data_clear();c.name='CAM_'+code;c.data.lens=lens;c.data.dof.use_dof=False;base.users_collection[0].objects.link(c);return c
inserts={}
# Patch actual creative motion in the current file before retiming; no rebuilding assets.
s=bpy.data.scenes['30-1_精灵世界'];bpy.context.window.scene=s
c=cam(s,'01_09');c.animation_data_clear();s.frame_set(36*24+1);bpy.context.view_layer.update();q=head(s,'森木宇').matrix_world.translation.copy();aim(c,36,(-2,-.4,2),q);aim(c,39.5,(-2,-.4,2),q)
wide=newcam(s,'01_09B_绿光向右落下',c,28)
aim(wide,39.5,(5,-24,8),(6,3,5));aim(wide,41.96,(6,-24,8),(8,3,5))
inserts[s.name]=[{'a':39.5,'b':42,'code':'01_09B','camera':wide,'内容':'绿光引领祝福向右落下','视角':'森木宇引导的视线','动机':'切到能同时读出上升、右行和落点的空间，不在空中慢摇'}]
# Reveal the guide in travel direction rather than leaving a full static curve.
guide=next(o for o in s.objects if o.name.startswith('森木宇绿光引向右方'))
for t,v in [(38,0),(39.5,.4),(40.2,.65),(41.4,1),(42,1)]:key(guide.data,t,'bevel_factor_end',v)
s=bpy.data.scenes['30-2_操场夜'];bpy.context.window.scene=s
for code,a,b,p,q in [('02_03',6,7.5,(2.4,-.55,1.25),(0,4.6,2.35)),('02_08',16,17.5,(2.4,-.55,1.18),(0,3.3,2.35))]:
 c=cam(s,code);c.animation_data_clear();aim(c,a,p,q);aim(c,b-.04,p,q)
c=cam(s,'02_06');c.animation_data_clear()
for t,q in [(12,(0,4.2,2.35)),(12.25,(0,4.2,2.35)),(13.25,(4.8,-.8,1.9)),(13.96,(4.8,-.8,1.9))]:aim(c,t,(5.8,-2,2),q)
# Let the camera settle early during the shoulder-to-threat discovery.
c=cam(s,'02_10');c.animation_data_clear()
for t,q in [(20,(0,3.8,2.2)),(20.25,(0,3.8,2.2)),(21.25,(0,-2,1.5)),(21.96,(0,-2,1.5))]:aim(c,t,(5,-5,3.1),q)
# Long dialogue: one motivated detail and one response; text continues across coverage.
s.frame_set(98*24+1);bpy.context.view_layer.update();r=root(s,'桃子');p=r.matrix_world@Vector((0,-.44,1.04));a=r.rotation_euler.z;fw=Vector((math.sin(a),-math.cos(a),0));rt=Vector((math.cos(a),math.sin(a),0))
detail=newcam(s,'02_31B_没收手链的代价',cam(s,'02_31'),75)
for t in [98,99.4]:aim(detail,t,p+fw*1.15+rt*.2+Vector((0,0,.35)),p)
reaction=newcam(s,'02_36B_听见不没收后的桃子',cam(s,'02_31'),75)
for t in [133.2,134,135,136.2]:
 s.frame_set(round(t*24)+1);bpy.context.view_layer.update();q=head(s,'桃子').matrix_world.translation.copy();a=root(s,'桃子').rotation_euler.z;fw=Vector((math.sin(a),-math.cos(a),0));rt=Vector((math.cos(a),math.sin(a),0));aim(reaction,t,q+fw*2.9+rt*.12,q)
inserts[s.name]=[{'a':98,'b':99.4,'code':'02_31B','camera':detail,'内容':'桃子台词继续：再犯一次，星手链没收；看掌心的手链','视角':'桃子','动机':'具体看见即将失去之物，不用空等近景'}, {'a':133.2,'b':136.2,'code':'02_36B','camera':reaction,'内容':'师父台词继续：已经用行动证明；桃子听见不没收后的反应','视角':'桃子','动机':'认可先落到被认可者身上，再回师父'}]

def simplify(points,tol=1e-5):
 # Keep temporal endpoints while removing flat/linear redundant samples.
 keep={0,len(points)-1};stack=[(0,len(points)-1)]
 while stack:
  a,b=stack.pop()
  if b-a<=1:continue
  x0,y0=points[a];x1,y1=points[b];worst=-1;at=-1
  for i in range(a+1,b):
   x,y=points[i];e=abs(y-(y0+(y1-y0)*(x-x0)/(x1-x0)))
   if e>worst:worst=e;at=i
  if worst>tol:keep.add(at);stack.extend([(a,at),(at,b)])
 return [points[i] for i in sorted(keep)]

newshots=[];changes=[];processed=set();maps={}
for s,durations in [(bpy.data.scenes['30-1_精灵世界'],dur1),(bpy.data.scenes['30-2_操场夜'],dur2)]:
 bpy.context.window.scene=s;old=[sh for sh in src if sh['场']==s.name];assert len(old)==len(durations)
 knots=[(1.,1.)];cursor=1
 for sh,d in zip(old,durations):cursor+=d;knots.append((float(sh['止帧']+1),float(cursor)))
 def mapf(f):
  for i in range(len(knots)-1):
   x,y=knots[i];xx,yy=knots[i+1]
   if f<=xx or i==len(knots)-2:return y+(f-x)*(yy-y)/(xx-x)
 maps[s.name]=knots
 # Resample evaluated old curves so motion spanning cuts stays continuous under variable retiming.
 owners=list(s.objects)+[o.data for o in s.objects if o.data and hasattr(o.data,'animation_data')]
 for owner in owners:
  for f in curves(owner):
   ptr=f.as_pointer()
   if ptr in processed:continue
   processed.add(ptr)
   if not f.keyframe_points:continue
   first=min(1,math.floor(f.keyframe_points[0].co.x));last=max(s.frame_end+1,math.ceil(f.keyframe_points[-1].co.x))
   times=set(range(first,last+1));times.update(float(k.co.x) for k in f.keyframe_points)
   points=[(mapf(x),float(f.evaluate(x))) for x in sorted(times)]
   reduced=simplify(points,2e-5 if f.data_path=='rotation_euler' else 5e-5)
   f.keyframe_points.clear();f.keyframe_points.add(len(reduced))
   for k,(x,y) in zip(f.keyframe_points,reduced):k.co=(x,y);k.interpolation='LINEAR'
   f.update()
 # Rebind the actual markers; preserve ordinary user markers by mapping them too.
 ordinary=[m for m in s.timeline_markers if not m.camera]
 for m in ordinary:m.frame=round(mapf(m.frame))
 for m in list(s.timeline_markers):
  if m.camera:s.timeline_markers.remove(m)
 for sh,d in zip(old,durations):
  a=(sh['起帧']-1)/24;b=sh['止帧']/24;segments=[(a,b,sh['镜号'],s.objects[sh['相机']],sh['内容'],sh['视角'],sh['运镜动机'])]
  for ins in inserts.get(s.name,[]):
   if a<=ins['a']<b:
    segments=[(a,ins['a'],sh['镜号'],s.objects[sh['相机']],sh['内容'],sh['视角'],sh['运镜动机']), (ins['a'],ins['b'],ins['code'],ins['camera'],ins['内容'],ins['视角'],ins['动机'])]
    if ins['b']<b:segments.append((ins['b'],b,sh['镜号']+'C',s.objects[sh['相机']],sh['内容']+'（继续）',sh['视角'],'回到选择的承担者，台词不中断'))
  for aa,bb,code,c,content,pov,motive in segments:
   start=round(mapf(aa*24+1));end=round(mapf(bb*24+1))-1
   m=s.timeline_markers.new(code+' '+content[:26],frame=start);m.camera=c
   newshots.append({'场':s.name,'镜号':code,'起帧':start,'止帧':end,'秒':round((end-start+1)/24,3),'焦段':c.data.lens,'视角':pov,'内容':content,'运镜动机':motive,'相机':c.name})
  changes.append({'scene':s.name,'shot':sh['镜号'],'old_frames':[sh['起帧'],sh['止帧']],'new_frames':[round(mapf(sh['起帧'])),round(mapf(sh['止帧']+1))-1],'old_seconds':sh['秒'],'new_seconds':d/24})
 s.frame_end=cursor-1;s.frame_set(1);s['版本']='v010 节奏优化，按段变速，非整片倍速';s['配音状态']='未配音；对白保留估读区间，镜头节奏与声音同步分开审核'

# Expose timing decisions inside the editable file.
bpy.context.window.scene=bpy.data.scenes['30-2_操场夜']
t=bpy.data.texts.new('v010_节奏修改说明');t.write('从v009最新保存工程局部调整，没有重建场景或重排角色颜色。\n按镜头的动作/对白用途分别收紧时长；攻击准备与回弹不再等运镜。\n对白全文未删改，长对白用手链细节与被认可者反应覆盖。\n30-1末镜从空中慢摇改为微笑后切清楚光柱路径。\n仍无配音，不把无声节奏当作带声通过。\n')
bpy.ops.wm.save_as_mainfile(filepath=str(R/'04_新版预演/E30_30-1_30-2_v010.blend'))
(R/'00_项目交接/镜头清单_v009.json').write_text(json.dumps(src,ensure_ascii=False,indent=2),encoding='utf-8')
(R/'00_项目交接/镜头清单_v010.json').write_text(json.dumps(newshots,ensure_ascii=False,indent=2),encoding='utf-8')
(R/'05_内部审核/v010_时间重排.json').write_text(json.dumps({'changes':changes,'maps':maps},ensure_ascii=False,indent=2),encoding='utf-8')
print('DURATIONS',[(s.name,s.frame_end,s.frame_end/24) for s in bpy.data.scenes], 'COVERAGE',len(newshots),'CURVES',len(processed))
