import bpy,json,math,shutil,time
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
P=Path(__file__).resolve().parent;SRC=P.parent/'全程制作_20261015'
bpy.ops.wm.open_mainfile(filepath=str(SRC/'第03集_3-3_Seedance参考预演_最终_v05.blend'));s=bpy.context.scene
old=json.loads((SRC/'镜头表.json').read_text(encoding='utf-8'));R={r['id']:r for r in old};N=s.frame_end
for fn in ['对白时间表.json','声音总表.json','球茎事件.json','资产与来源.json','音频核验.json','Seedance_生成表演约束.md']:
 shutil.copy2(SRC/fn,P/fn)
(P/'声音').mkdir(exist_ok=True)
for fn in (SRC/'声音').iterdir():
 if fn.is_file():shutil.copy2(fn,P/'声音'/fn.name)
heads={n:bpy.data.objects[n+'_头部朝向'] for n in ['桃子','严诺一','欧阳雪','男生A','男生B','男生C','水仙花精灵','风铃草精灵','粉桃','紫珞','冰果']}
roots={n:bpy.data.objects[n+'_整体移动'] for n in heads}
sourcecams={i:bpy.data.objects[r['camera']] for i,r in R.items()}
for i,c in sourcecams.items():c.name='SRC_CAM_%02d'%i;c.hide_viewport=True
def key(o,f,paths=('location','rotation_euler')):
 for p in paths:o.keyframe_insert(data_path=p,frame=f)
def lin(o):
 if not o.animation_data or not o.animation_data.action:return
 for l in o.animation_data.action.layers:
  for st in l.strips:
   bag=st.channelbag(o.animation_data.action_slot)
   if bag:
    for fc in bag.fcurves:
     for k in fc.keyframe_points:k.interpolation='LINEAR'
def ease(u):u=max(0,min(1,u));return u*u*(3-2*u)
def H(n):return heads[n].matrix_world.translation.copy()
def F(n):return (heads[n].matrix_world.to_quaternion()@Vector((0,1,0))).normalized()
def side(v):return Vector((v.y,-v.x,0)).normalized()
# Only the ring shot needs a clear camera corridor. Fairies retreat half a metre to either side after the final attack.
retreat={'水仙花精灵':Vector((-.47,-.90,0)),'风铃草精灵':Vector((.94,-.08,0))}
for f in range(2698,2907):
 s.frame_set(f);bpy.context.view_layer.update()
 u=ease((f-2698)/32)*(1-ease((f-2866)/40))
 for n,d in retreat.items():roots[n].location+=d*u;key(roots[n],f,('location',))
for n in retreat:lin(roots[n])
# A small visual location cue for black power in the pupils; no elaborate face rig.
fx=bpy.data.collections.new('26_主观眼部黑雾占位');s.collection.children.link(fx)
m=bpy.data.materials.new('黑灵力_淡灰雾丝');m.diffuse_color=(.035,.025,.045,.55);m.use_nodes=True
bs=next((q for q in m.node_tree.nodes if q.type=='BSDF_PRINCIPLED'),None)
if bs is None:bs=m.node_tree.nodes.new('ShaderNodeBsdfPrincipled');out=m.node_tree.nodes.new('ShaderNodeOutputMaterial');m.node_tree.links.new(bs.outputs['BSDF'],out.inputs['Surface'])
bs.inputs['Base Color'].default_value=m.diffuse_color;bs.inputs['Alpha'].default_value=.55;bs.inputs['Roughness'].default_value=1
for x in [-.034,.034]:
 for j in range(3):
  cu=bpy.data.curves.new('极细黑雾轨迹','CURVE');cu.dimensions='3D';cu.bevel_depth=.0015;cu.bevel_resolution=2
  sp=cu.splines.new('POLY');sp.points.add(8)
  for k,p in enumerate(sp.points):
   u=k/8;p.co=(x+.004*math.sin(u*5+j*2),.144+.004*u,.02+.026*u+.002*j,1)
  ob=bpy.data.objects.new('桃子_瞳孔黑雾示意_%s_%d'%(x,j),cu);fx.objects.link(ob);ob.parent=heads['桃子'];ob.data.materials.append(m)
  ob['用途']='极细眼中黑雾定位，生成自然烟丝，不生成实体眉毛/附属器物'
  for f,v in [(1,1),(2866,1),(2890,0),(N,0)]:ob.scale=(v,v,v);key(ob,f,('scale',))
  lin(ob)

# A row describes an emotional beat rather than a reused camera setup.
rows=[]
def add(origin,a,b,kind='keep',subject=None,title=None,view=None,angle=30,lens=None):
 r=R[origin].copy();r.update(origin=origin,start=a,end=b,kind=kind,subject=subject,title=title or r['title'],view=view or subject or r['view'],preferred_angle=angle)
 if lens:r['lens']=lens
 r['motive']=r['title'];r['seconds']=(b-a+1)/24;rows.append(r)
def split(i,specs):
 r=R[i];a=r['start'];total=r['end']-a+1
 for k,(fraction,kind,n,title,view,angle) in enumerate(specs):
  b=r['end'] if k==len(specs)-1 else a+round(total*fraction)-1
  add(i,a,b,kind,n,title,view,angle);a=b+1
portraits={3:'风铃草精灵',4:'桃子',8:'桃子',10:'男生C',12:'男生C',18:'严诺一',20:'欧阳雪',21:'桃子',22:'严诺一',23:'欧阳雪',26:'桃子',28:'水仙花精灵',29:'桃子',34:'严诺一',42:'桃子',48:'严诺一',52:'桃子',59:'桃子',60:'严诺一',62:'桃子',63:'严诺一',64:'桃子',66:'严诺一',68:'桃子',69:'桃子',71:'桃子',72:'男生A',73:'男生B'}
for i,r in R.items():
 if i in [55,56]:continue
 if i==13:
  split(i,[(.19,'keep',None,'脚踩铃沿，把恐惧转成报复','桃子',0),(.57,'cu','桃子','我熬夜刻苦：失控近景逐渐逼近','男生视线贴近桃子',-20),(.24,'cu','男生C','听见她说努力融入，C恐惧而无言','桃子看C',25)])
 elif i==14:
  split(i,[(.43,'ecu','桃子','而你们呢：委屈变成指责的大特写','男生眼中的桃子',-18),(.27,'reaction_ab',None,'AB看见桃子的失控，相互缩退','桃子看AB',0),(.30,'ecu','桃子','拖后腿：被偏见刺中的眼神','桃子内在感受',22)])
 elif i==19:
  split(i,[(.62,'cu','严诺一','身份禁忌：压低声音仍急切的近景','桃子听诺一',28),(.18,'cu','桃子','听见禁忌却误读关心的反应','诺一看桃子',-28),(.20,'cu','严诺一','被人知道怎么办：忧虑落到桃子身上','桃子听诺一',28)])
 elif i==24:
  split(i,[(.57,'cu','桃子','我就知道：被抛弃的恐惧近景','诺一看桃子',-25),(.20,'cu','严诺一','诺一听出误解，真实困惑反应','桃子看诺一',25),(.23,'ecu','桃子','不想扯上关系：失控大特写','桃子内在感受',-10)])
 elif i==25:
  split(i,[(.70,'cu','严诺一','认真看我：重新寻找眼神连接','桃子看诺一',25),(.30,'ecu','桃子','她没有听见解释，仍拒绝对视','诺一看桃子',-15)])
 elif i==35:
  split(i,[(.70,'ecu','桃子','我不听：痛苦防御的大特写','诺一看桃子',-18),(.30,'cu','严诺一','诺一受拒绝却仍不放弃','桃子看诺一',28)])
 elif i==41:
  split(i,[(.42,'cu','严诺一','别胡思乱想：受伤后的焦急劝说','桃子看诺一',30),(.23,'ecu','桃子','她把关心听成累赘，情绪越陷越深','诺一看桃子',-20),(.35,'ecu','严诺一','从没觉得拖累：真诚解释的大特写','桃子看诺一',20)])
 elif i==43:
  split(i,[(.68,'ecu','严诺一','从来不是负担：诺一眼神坚持','桃子看诺一',20),(.32,'ecu','桃子','语言仍无法抵达她：反应大特写','诺一看桃子',-20)])
 elif i==44: add(i,r['start'],r['end'],'ecu','桃子','后悔认识我：泪眼与崩溃','诺一看桃子',-12)
 elif i==45:
  split(i,[(.18,'ecu','严诺一','诺一的目光突然停住：察觉异常','诺一发现',12),(.62,'eyes','桃子','诺一主观：桃子眼里极细黑雾','严诺一的主观视线',-5),(.20,'ecu','严诺一','认出黑雾：担心转为寻找办法','诺一反应',12)])
 elif i==54:
  add(i,r['start'],R[56]['end'],'orbit','桃子','接触后360度环绕：僵住到信赖和温暖','桃子与诺一的关系翻转',0)
 elif i==57:add(i,r['start'],r['end'],'eyes','桃子','温暖落进眼里，黑雾随泪离开','桃子内在感受',55)
 elif i==61:add(i,r['start'],r['end'],'cu','桃子','重新埋肩：脸部贴近而非远处旁观','诺一肩上的桃子',58)
 elif i==65:
  split(i,[(.40,'keep',None,'托脸接触建立，双人对视关系','两人',0),(.60,'cu','严诺一','你只要记住一件事：近景真诚托付','桃子看诺一',58)])
 elif i==67:
  split(i,[(.48,'cu','严诺一','解释黑灵力，语气安稳下来','桃子听诺一',58),(.21,'eyes','桃子','桃子清澈的眼睛听进去，恢复信任','诺一看桃子',55),(.31,'cu','严诺一','真心共鸣：温柔确认她已经没事','桃子看诺一',58)])
 elif i in portraits:
  n=portraits[i];kind='ecu' if i in [21,26,42,48,59,62,64,68,69,71] else 'cu'
  add(i,r['start'],r['end'],kind,n,r['title']+'，贴近角色脸部',r['view'],58 if 59<=i<=69 else (25 if n!='桃子' else -25))
 else:add(i,r['start'],r['end'])
for j,r in enumerate(rows,1):r['id']=j
assert rows[0]['start']==1 and rows[-1]['end']==N
assert all(a['end']+1==b['start'] for a,b in zip(rows,rows[1:]))

camcol=bpy.data.collections.new('27_情感重拍摄影机');s.collection.children.link(camcol)
def ignore(o):return '护花铜铃' in o.name or '瞳孔黑雾' in o.name
def hit_target(p,target,n):
 deps=bpy.context.evaluated_depsgraph_get();d=target-p;v=d.normalized();origin=p.copy();remain=d.length+.035
 for z in range(12):
  hit,loc,norm,idx,ob,ma=s.ray_cast(deps,origin,v,distance=remain)
  if not hit:return False,None
  if ignore(ob):
   step=(loc-origin).length+.002;origin=loc+v*.002;remain-=step
   if remain<=0:return False,ob.name
   continue
  return ob.name.startswith(n+'_头') or ob.name.startswith(n+'_脸向') or ob.name.startswith(n+'_目光') or (n=='严诺一' and '脸部轻微伤痕' in ob.name),ob.name
 return False,'skip_limit'
def pose(r,f,angle=None):
 k=r['kind'];n=r['subject'];u=(f-r['start'])/max(1,r['end']-r['start'])
 if k=='keep':
  c=sourcecams[r['origin']];return c.matrix_world.translation.copy(),c.rotation_euler.copy(),c.data.lens,c.data.dof.aperture_fstop,c.data.dof.focus_object.matrix_world.translation.copy()
 if k=='reaction_ab':
  t=(H('男生A')+H('男生B'))*.5;p=t+Vector((-.95,-1.50,.15));lens=65;ap=5.6
 elif k=='orbit':
  t=(H('桃子')+H('严诺一'))*.5-Vector((0,0,.08));a=math.radians(45)+2*math.pi*ease(u);radius=1.12
  p=t+Vector((radius*math.cos(a),radius*math.sin(a),.16+.07*math.sin(math.pi*u)));lens=38;ap=5.6
 else:
  fw=F(n);ri=side(fw);a=math.radians(angle if angle is not None else r['preferred_angle']);v=(fw*math.cos(a)+ri*math.sin(a)).normalized()
  t=H(n)
  if k=='eyes':
   t=heads[n].matrix_world@Vector((0,.135,.020));dist=1.12;lens=200;ap=5.6
  elif k=='ecu':dist=1.22-.06*ease(u);lens=75;ap=4.0;t+=Vector((0,0,.010))
  else:dist=1.40-.08*ease(u);lens=65;ap=4.5;t+=Vector((0,0,-.028))
  p=t+v*dist+Vector((0,0,.015 if k!='eyes' else .005))
 rot=(t-p).to_track_quat('-Z','Y').to_euler()
 if r.get('subjective') and k!='orbit':rot.rotate_axis('Z',math.radians(-1.5))
 return p,rot,lens,ap,t

choice=[]
for r in rows:
 if r['kind'] not in ['cu','ecu','eyes']:continue
 pref=r['preferred_angle'];candidates=[pref]+[pref+d for d in [12,-12,25,-25,40,-40,55,-55]]
 best=None;bestscore=-1
 fs=sorted(set([r['start'],r['end'],(r['start']+r['end'])//2, r['start']+(r['end']-r['start'])//4, r['start']+3*(r['end']-r['start'])//4]))
 for a in candidates:
  if abs(a)>78:continue
  score=0
  for f in fs:
   s.frame_set(f);bpy.context.view_layer.update();p,rot,le,ap,t=pose(r,f,a)
   for local in [(-.034,.142,.02),(.034,.142,.02),(0,.146,-.015)]:
    ok,ob=hit_target(p,heads[r['subject']].matrix_world@Vector(local),r['subject']);score+=int(ok)
  if score>bestscore:bestscore=score;best=a
  if score==len(fs)*3:break
 r['angle']=best;choice.append(dict(shot=r['id'],title=r['title'],subject=r['subject'],kind=r['kind'],angle=best,visible=bestscore,total=len(fs)*3))
for m in list(s.timeline_markers):
 if m.camera:s.timeline_markers.remove(m)
for r in rows:
 data=bpy.data.cameras.new('情感镜头_%02d'%r['id']);cam=bpy.data.objects.new('CAM_%02d_%s'%(r['id'],r['title']),data);camcol.objects.link(cam)
 fo=bpy.data.objects.new('焦点_%02d'%r['id'],None);camcol.objects.link(fo);data.dof.use_dof=True;data.dof.focus_object=fo;data.clip_start=.025;data.clip_end=100;data.lens_unit='MILLIMETERS';data.sensor_width=36;data.passepartout_alpha=1
 previous=None
 for f in range(r['start'],r['end']+1):
  s.frame_set(f);bpy.context.view_layer.update();p,rot,le,ap,t=pose(r,f,r.get('angle'))
  if previous:rot.make_compatible(previous)
  previous=rot.copy();cam.location=p;cam.rotation_euler=rot;fo.location=t;data.lens=le;data.dof.aperture_fstop=ap
  key(cam,f);key(fo,f,('location',));data.keyframe_insert(data_path='lens',frame=f)
 lin(cam);lin(fo);r['camera']=cam.name;r['lens']=le;r['fstop']=ap
 cam['视角']=r['view'];cam['情绪意图']=r['title'];cam['景别']=r['kind'];m=s.timeline_markers.new('%02d_%s'%(r['id'],r['title']),frame=r['start']);m.camera=cam
for c in sourcecams.values():bpy.data.objects.remove(c,do_unlink=True)
s.frame_set(1);s.camera=bpy.data.objects[rows[0]['camera']];s.render.engine='BLENDER_EEVEE';s.eevee.taa_render_samples=24;s.render.resolution_x=1280;s.render.resolution_y=720;s.render.resolution_percentage=100;s.render.use_sequencer=False
s['制作状态']='3-3情感摄影重拍v01，逐机位截图复查中';s['本次范围']='重打摄影/反应覆盖/主观眼部特写/拥抱360；原对白时序不变；仅环绕时双精灵短暂退让机位'
bpy.ops.wm.save_as_mainfile(filepath=str(P/'第03集_3-3_情感摄影重拍_v01.blend'),relative_remap=False)
(P/'镜头表.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8');(P/'近景遮挡候选选择.json').write_text(json.dumps(choice,ensure_ascii=False,indent=2),encoding='utf-8')
print('CAMERAS_SAVED',len(rows),flush=True)
# All shots: actual Eevee screenshots at opening/middle/end; fast action gets its old action timing.
dst=P/'逐机位截图_v01';dst.mkdir(exist_ok=True);s.render.resolution_percentage=40;s.eevee.taa_render_samples=12;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=94
for r in rows:
 fs=sorted(set([r['start'],(r['start']+r['end'])//2,r['end']]))
 if r['kind']=='orbit':fs=sorted(set(fs+[r['start']+round((r['end']-r['start'])*k/12) for k in range(13)]))
 for f in fs:
  s.frame_set(f);s.render.filepath=str(dst/('%02d_%04d.jpg'%(r['id'],f)));bpy.ops.render.render(write_still=True)
 print('SHOT_RENDERED',r['id'],flush=True)
print('ALL_SHOTS_READY',flush=True)
