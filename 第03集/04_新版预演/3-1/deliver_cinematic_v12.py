import bpy,json,hashlib,csv,math
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent;OUT=P/'第03集_3-1_电影化关系运镜与对白_v12.blend'
if OUT.exists():raise RuntimeError('Preserve existing version')
bpy.ops.wm.open_mainfile(filepath=str(P/'第03集_3-1_电影化关系运镜与对白_v11.blend'))
s=bpy.context.scene;rows=json.loads((P/'电影化_v11_镜头清单.json').read_text(encoding='utf-8'))
def curves(o):
    if not o.animation_data or not o.animation_data.action:return
    for layer in o.animation_data.action.layers:
        for strip in layer.strips:
            bag=strip.channelbag(o.animation_data.action_slot)
            if bag:
                for fc in bag.fcurves:yield fc
def snap():
    return {o.name:[(fc.data_path,fc.array_index,[(tuple(k.co),k.interpolation) for k in fc.keyframe_points]) for fc in curves(o)] for o in bpy.data.objects if o.animation_data and o.animation_data.action and not o.name.startswith(('球茎_02','球茎_04'))}
before=snap()
for num,endpoint in [(2,(7.85,6.98,1.8)),(4,(7.1,4.7,.78))]:
    o=bpy.data.objects['球茎_%02d_高速路径占位'%num];end=944+(num-1)*7
    for fc in curves(o):
        if fc.data_path=='location':
            for k in fc.keyframe_points:
                if round(k.co.x)>=end:k.co.y=endpoint[fc.array_index]
            fc.update()
assert before==snap(),'Unrelated actor or camera animation changed'
performances=[
'桃子眼神挣扎、右手持麦克风颤抖；身后水仙担忧。完整人体按正式资产生成，不照搬分块代理。',
'三人害怕退缩，A稍后仰，B缩在同伴旁，C侧身准备躲；避免排队站直。',
'粉桃嘤叫并扯衣阻止。桃子注意它、低头、短暂恢复、压低麦克风。没有劝说人类台词，保持原嘤叫。',
'黑雾重新涌起，桃子由挣扎转为报复，麦克风再抬起；风铃草看见变化而担忧。',
'男生看到变化，希望再次破灭，身体退缩，眼神从桃子转向彼此。',
'粉桃看桃子确认无效，再看出口，决定求援，快速飞出前门，脸朝飞行方向。',
'桃子深吸气冷冽下令；水仙迟疑拒绝；桃子厉声强令；水仙痛苦低声服从并转向男生。按原四句对白和焦点变化演，不能变成四个分离画面。',
'男生看到即将发射的球茎，身体绷紧，缩退；威胁方向与精灵位置明确。',
'球茎快速爆发，从男生旁边擦过，落向周围墙壁，避免新增男生直接受击剧情。',
'C侧闪，A后仰并退开，B压低身体闪避。球茎擦过并击打周围墙桌椅，三人惊叫；按倾身代理的方向和时机补自然人体与真实重心，不能照搬雪人形状与悬空分块。',
'A害怕地发问，B在后景缩着观察。对白前有喘息和判断，不站得笔直。',
'桃子立即厉声回答“我不是东西！”，仍在失控，短推强调反应。',
'B怯懦扯A袖子并低语原笑点，A仍害怕；C看向后门，决定逃跑并喊“快跑”。扯袖与自然手臂由生成完成。',
'C急奔后门，抓门把两次拉门失败，门始终关闭。身体用力前倾后回缩，喘息后回头；随视线看到桃子仍在中央。手部生成，不继承无臂占位；不提前生成铜铃。']
for r,perf in zip(rows,performances):
    r['performance']=perf;bpy.data.objects[r['camera']]['生成表演']=perf
s['当前交付']='v12电影化关系运镜与对白；14镜/62秒，关系拉焦、贴衣劝阻、错位侧闪与连续发现信息'
bpy.data.texts['v08_电影化修改说明'].write('\nv12：修正2、4号代表球茎与新增倾身姿态的接近路径，保持从男生旁边擦过、不新增直接受击；全部相机、倾身、对白不变。各相机补全生成表演说明。\n')
s.frame_set(1);s.camera=bpy.data.objects[rows[0]['camera']]
bpy.ops.wm.save_as_mainfile(filepath=str(OUT))
(P/'电影化_v12_镜头清单.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
with (P/'电影化_v12_分镜.csv').open('w',encoding='utf-8-sig',newline='') as f:
    fields=['number','start','end','seconds','title','view','lens','fstop','motive','performance','camera'];w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
md=['# 3-1电影化关系与运镜分镜','当前工程：电影化关系运镜与对白v12。14镜、62秒，原8句对白及时间保留，补粉桃临时嘤叫。','| 镜号 | 帧段 | 时长 | 视角 | 焦段 | 运镜与焦点动机 | 生成表演 |','|---|---|---|---|---|---|---|']
for r in rows:md.append('| %02d | %d—%d | %.2f秒 | %s | %dmm | %s | %s |'%(r['number'],r['start'],r['end'],r['seconds'],r['view'],r['lens'],r['motive'],r['performance']))
(P/'电影化_v12_分镜与表演意图.md').write_text('\n\n'.join(md[:2])+'\n\n'+'\n'.join(md[2:]),encoding='utf-8')
bpy.ops.wm.open_mainfile(filepath=str(OUT));s=bpy.context.scene
contacts=[]
for f in range(937,1000):
    s.frame_set(f)
    for b in [o for o in bpy.data.objects if o.name.startswith('球茎_') and o.type=='MESH']:
        if max(b.scale)<.01:continue
        rad=max(b.scale);center=b.matrix_world.translation
        for n in ['男生A','男生B','男生C']:
            for part in ['_头','_身体','_整体下部']:
                o=bpy.data.objects[n+part];v=o.matrix_world.inverted()@center;sc=o.matrix_world.to_scale()
                q=sum((v[i]/(1+rad/max(abs(sc[i]),.001)))**2 for i in range(3))
                if q<1:contacts.append({'frame':f,'ball':b.name,'actor_part':o.name,'metric':q})
sounds=[{'name':st.name,'frame':st.frame_start,'end':st.frame_final_end,'packed':bool(st.sound.packed_file),'mute':st.mute,'sha256':hashlib.sha256(st.sound.packed_file.data).hexdigest() if st.sound.packed_file else None} for st in s.sequence_editor.strips if st.type=='SOUND']
old=[x for x in sounds if x['name'].startswith('临时对白_')]
original=json.loads((P/'新版摄影机_v01_对白对齐.json').read_text(encoding='utf-8'))
assert [int(x['frame']) for x in old]==[x['frame'] for x in original]
assert all(x['packed'] and not x['mute'] for x in sounds)
assert not contacts,'Projectile contact still needs correction'
report={'reopened':True,'engine':s.render.engine,'shot_count':14,'seconds':62,'same_non_projectile_animation_as_v11':True,'original_dialogue_starts_unchanged':True,'projectile_actor_contacts':contacts,'projectile_frames_checked':63,'audio':sounds,'linked_libraries':len(bpy.data.libraries),'audit_chain':['电影化_v10_审核.json','电影化_v11_复查.json'],'reference_frames':['电影化审核_v09','电影化审核_v10','电影化审核_v11','电影化起中末_v10']}
(P/'电影化_v12_最终核验.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
folder=P/'电影化审核_v12';folder.mkdir(exist_ok=True)
for f in [950,965]:
    r=next(x for x in rows if x['start']<=f<=x['end']);s.frame_set(f);s.camera=bpy.data.objects[r['camera']]
    s.render.resolution_x=960;s.render.resolution_y=540;s.render.filepath=str(folder/('%02d_%d.png'%(r['number'],f)));bpy.ops.render.render(write_still=True)
print('CINEMATIC_V12_FINAL_VERIFIED',len(sounds),'packed sounds')
