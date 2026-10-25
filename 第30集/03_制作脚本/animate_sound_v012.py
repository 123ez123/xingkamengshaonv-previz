import bpy,json,math
from pathlib import Path
from mathutils import Vector,Matrix
R=Path(__file__).resolve().parents[1]
maps=json.loads((R/'05_内部审核/v010_时间重排.json').read_text(encoding='utf-8'))['maps'];shots=json.loads((R/'00_项目交接/镜头清单_v011.json').read_text(encoding='utf-8'));by={s['镜号']:s for s in shots}
voices=json.loads((R/'02_资产/声音/v012/对白时间表_v012.json').read_text(encoding='utf-8'));soundscenes=json.loads((R/'02_资产/声音/v012/声音场景清单.json').read_text(encoding='utf-8'))
def curves(o):
 if not o.animation_data or not o.animation_data.action:return []
 return [f for l in o.animation_data.action.layers for st in l.strips for bag in st.channelbags for f in bag.fcurves]
def cache(o,attr,end):
 fs={f.array_index:f for f in curves(o) if f.data_path==attr};v=list(getattr(o,attr))
 return [tuple(fs[i].evaluate(frame) if i in fs else v[i] for i in range(3)) for frame in range(1,end+1)]
def replace(o,attr,vals):
 # Existing channels are evaluated first, then replaced on this version only.
 for f in curves(o):
  if f.data_path==attr:f.keyframe_points.clear()
 for i,v in enumerate(vals,1):setattr(o,attr,v);o.keyframe_insert(data_path=attr,frame=i)
 for f in curves(o):
  if f.data_path==attr:
   for k in f.keyframe_points:k.interpolation='LINEAR'
def root(s,n):return next(o for o in s.objects if o.name.split('.')[0]==n+'_ROOT')
def mapped(s,t):
 x=t*24+1;k=maps[s.name]
 for (a,b),(aa,bb) in zip(k,k[1:]):
  if x<=aa:return (b+(x-a)*(bb-b)/(aa-a)-1)/24
 return (k[-1][1]-1)/24
def smooth(a,b,t):
 x=max(0,min(1,(t-a)/(b-a)));return x*x*(3-2*x)
def interp(keys,t):
 if t<=keys[0][0]:return keys[0][1]
 for (a,p),(b,q) in zip(keys,keys[1:]):
  if t<=b:
   f=smooth(a,b,t);return tuple(p[i]*(1-f)+q[i]*f for i in range(len(p)))
 return keys[-1][1]
def layer(s,o,name):
 col=bpy.data.collections.get(s.name+'_05_悬浮与萌宠表演')
 if not col:col=bpy.data.collections.new(s.name+'_05_悬浮与萌宠表演');s.collection.children.link(col)
 c=bpy.data.objects.new(name,None);col.objects.link(c);c.empty_display_size=.12;o.parent=c;o.matrix_parent_inverse=Matrix.Identity(4);return c
motion=[]
for s in bpy.data.scenes:
 bpy.context.window.scene=s;N=s.frame_end
 # Human-shaped spirits have different buoyancy phases. Ground support wins during combat.
 spiritnames=['精灵A','精灵B','精灵C'] if s.name.startswith('30-1') else ['苍冥夜','炮仗花精灵','君子兰精灵','冰箭精灵','冰麒麟','幽冥精灵','玄舞精灵']
 for j,n in enumerate(spiritnames):
  r=root(s,n);c=layer(s,r,n+'_悬浮层');values=[]
  for frame in range(1,N+1):
   t=(frame-1)/24;phase=j*1.27
   if s.name.startswith('30-1'):
    env=1;base=0;amp=.032;period=2.8+j*.26
   elif n=='苍冥夜':
    env=1;base=0;amp=.065;period=2.25
    for a,b in [(6.5,8.7),(16.4,19),(57.2,59.5)]:
     aa,bb=mapped(s,a),mapped(s,b);inside=smooth(aa-.1,aa,t)*(1-smooth(bb,bb+.2,t));env*=1-.9*inside
   else:
    env=smooth(mapped(s,79)+j*.05,mapped(s,80.5)+j*.05,t);base=.30*env;amp=.025;period=2.8+j*.21
   dz=base+env*amp*(math.sin(math.tau*t/period+phase)+.18*math.sin(math.tau*t/(period*.61)+phase*.7))
   values.append((env*.012*math.sin(math.tau*t/4.3+phase),env*.01*math.cos(math.tau*t/4.8+phase),dz))
  replace(c,'location',values)
  body=next(o for o in s.objects if o.parent==r and '_重心' in o.name);basevals=cache(body,'rotation_euler',N);out=[]
  for f,v in enumerate(basevals):
   t=f/24;env=1 if s.name.startswith('30-1') or n=='苍冥夜' else smooth(mapped(s,79),mapped(s,80.5),t)
   out.append((v[0]+env*.009*math.sin(t*2.0+j),v[1]+env*.012*math.sin(t*1.8+j*1.2),v[2]))
  replace(body,'rotation_euler',out);c['说明']='保留原调度，悬空时整身起伏；30-2顶盾阶段落地支撑';motion.append({'scene':s.name,'actor':n,'layer':c.name,'amplitude_m':amp,'grounded_during_combat':n not in ['苍冥夜','精灵A','精灵B','精灵C']})
 if s.name.startswith('30-2'):
  owners=['桃子','欧阳雪','严诺一'];pets=['粉桃','冰果','紫珞'];cue=(by['02_18']['起帧']-1)/24
  for j,(n,owner) in enumerate(zip(pets,owners)):
   r=root(s,n);g=root(s,owner);c=layer(s,r,n+'_位移表演层');grot=cache(g,'rotation_euler',N);gpos=cache(g,'location',N);pbase=cache(r,'location',N);rbase=cache(r,'rotation_euler',N);vals=[];rots=[]
   # offsets = outward from own shoulder, forward, vertical; never cross another owner's face.
   k=[(0,(.035,0,.025)),(2.7,(.05,.04,.06)),(3.35,(.10,.10,.11)),(3.65,(.14,-.10,.07)),(4.35,(.055,-.02,.03)),(6,(.075,.08,.06)),(7,(.06,0,.03)),(8.15,(.08,.08,.10)),(8.45,(.15,-.10,.06)),(9.3,(.05,0,.04)),(10.7,(.14,-.08,.12)),(11.7,(.12,-.1,.09)),(12.6,(.08,.02,.13)),(14.4,(.23,.08,.17)),(15.2,(.20,-.04,.10)),(16.65,(.04,0,.02)),(cue-.02,(.035,0,.025)),(cue+.18+j*.04,(.12,.06,.13)),(cue+.38+j*.04,(.27,.015,.17 if j!=1 else .21)),(cue+.62+j*.025,(.16,-.055,.06)),(cue+.91,(.04,0,.025)),(29.9,(.035,0,.025)),(31.7,(.065,.035,.05)),(33,(.085,-.03,.07)),(36,(.07,0,.035)),(40,(.04,0,.02)),(48,(.055,-.025,.04)),(50,(.025,0,.025)),(53.4,(.005,-.015,-.015)),(89.2,(.005,-.015,-.015)),(92.3,(.055,.03,.05)),(94.5,(.025,0,.02)),(111.5,(.035,0,.025)),(113.8,(.07,.03,.055)),(115.0,(.095,-.02,.02)),(mapped(s,160.25),(.055,.04,.07)),(mapped(s,160.7),(0,0,0)),(118.92,(0,0,0))]
   k=sorted(k)
   for i in range(N):
    t=i/24;aa=grot[i][2];right=Vector((math.cos(aa),math.sin(aa),0));forward=Vector((math.sin(aa),-math.cos(aa),0));out,front,z=interp(k,t)
    calm=(53.4<t<89.2);landed=t>mapped(s,160.7);flutter=.005 if landed or calm else .012
    z+=flutter*math.sin(t*(4.1+j*.45)+j*1.7)
    v=right*out+forward*front+Vector((0,0,z));vals.append(tuple(v));rb=rbase[i];yaw=.09*math.sin(t*2+j)
    if 53.4<t<89.2:yaw*=.35
    if cue<t<cue+1:yaw+=(.28 if j%2 else -.28)*math.sin(math.pi*(t-cue))
    # Look to actual mentor while his explanation and recognition focus attention.
    if 24.7<t<31.7:
     dx=7-gpos[i][0];dy=-8-gpos[i][1];target=math.atan2(dx,-dy);delta=(target-rb[2]+math.pi)%math.tau-math.pi;yaw+=delta*smooth(24.7,25.1,t)*(1-smooth(31.3,31.7,t))
    rots.append((rb[0]+(.02 if calm else .085)*math.sin(t*3.1+j),rb[1]+.045*math.sin(t*3.7+j),rb[2]+yaw))
   replace(c,'location',vals);replace(r,'rotation_euler',rots)
   tails=[o for o in s.objects if o.parent==r and '_尾' in o.name]
   for o in tails:
    base=cache(o,'rotation_euler',N);replace(o,'rotation_euler',[(v[0],v[1]+(.08 if 53.4<i/24<89.2 else .32)*math.sin(i/24*(7+j)+j),v[2]) for i,v in enumerate(base)])
   for o in [o for o in s.objects if o.parent==r and '_耳' in o.name]:
    base=cache(o,'rotation_euler',N);replace(o,'rotation_euler',[(v[0]+.08*math.sin(i/24*5+j),v[1],v[2]) for i,v in enumerate(base)])
   motion.append({'scene':s.name,'actor':n,'owner':owner,'layer':c.name,'beats':'警戒、撞盾缩退、祝福外侧弧跳、嘤鸣回应、认错安静、释然、各归主人怀中','avoid_face':'全程先向自己肩外侧位移，落怀后不再绕飞'})
 # Add individually inspectable dialogue strips and separate ambience/FX stems.
 ed=s.sequence_editor_create()
 for d in voices:
  if d['scene']!=s.name:continue
  channel=1+(['桃子','欧阳雪','严诺一'].index(d['role']) if d['shot']=='02_20' else 0)
  st=ed.strips.new_sound(d['id']+'_'+d['role']+'_临时对白',d['output'],channel=channel,frame_start=round(d['audio_start']*24)+1);st.volume=1;st.sound.pack();st.sound.filepath='//../'+Path(d['output']).relative_to(R).as_posix()
 for rec in soundscenes:
  if rec['scene']!=s.name:continue
  for channel,(label,path) in enumerate(rec['stems'].items(),6):
   if label=='对白':continue
   st=ed.strips.new_sound('临时_'+label,path,channel=channel,frame_start=1);st.volume=1;st.sound.pack();st.sound.filepath='//../'+Path(path).relative_to(R).as_posix()
 s.render.use_sequencer=False;s.sync_mode='AUDIO_SYNC';s.audio_volume=1;s['声音状态']='已加入本地中文临时合成对白、动作音效、环境及经授权无词旋律提示；非正式配音/原歌';s['版本']='v012 悬浮、萌宠位移表演与带声预演';s.frame_set(1)
bpy.context.window.scene=bpy.data.scenes['30-2_操场夜'];bpy.data.texts.new('v012_悬浮萌宠与声音').write('当前交付v012。\n空中精灵增加不同相位的整身起伏，战斗站稳顶盾者不漂脚；胜利后恢复约30cm悬浮。萌宠按警戒/退让/祝福/认错/扑怀分别位移。\nVSE按对白条目加入临时男女中文声，声音均打包。无词旋律只标记歌声位置，不是正式歌曲。\n保留v011节奏与相机切镜，意见用普通【修改】标记。\n')
bpy.ops.wm.save_as_mainfile(filepath=str(R/'04_新版预演/E30_30-1_30-2_v012.blend'))
(R/'05_内部审核/v012_动作分层清单.json').write_text(json.dumps(motion,ensure_ascii=False,indent=2),encoding='utf-8')
(R/'00_项目交接/镜头清单_v012.json').write_text((R/'00_项目交接/镜头清单_v011.json').read_text(encoding='utf-8'),encoding='utf-8');print('SAVED_FLOAT_PETS_SOUND',len(motion),'layers',len(bpy.data.sounds),'packed sounds')
