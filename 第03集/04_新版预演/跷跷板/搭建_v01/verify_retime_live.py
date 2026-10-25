import bpy,os,json
s=bpy.context.scene;out=os.path.dirname(bpy.data.filepath)
mapping=json.load(open(os.path.join(out,'舒展节奏_修改记录.json'),encoding='utf-8'))['mapping_new_old']
def nt(t):
    if t<=0:return 4.5+t
    for (na,oa),(nb,ob) in zip(mapping,mapping[1:]):
        if t<=ob:return na+(t-oa)*(nb-na)/(ob-oa)
    return 40.8+t-29.5
def curves(a):return {(f.data_path,f.array_index):f for l in a.layers for st in l.strips for bag in st.channelbags for f in bag.fcurves}
objs=[bpy.data.objects['CTRL_跷跷板中央支点_调整倾角']]+[bpy.data.objects[f'CTRL_摩托{i:02d}_整体移动'] for i in range(1,5)]+[bpy.data.objects['摩托01_长方体_车头朝+X']]
maxerror=0;total=0
for o in objs:
    action=o.animation_data.action;old=bpy.data.actions[action.name.removesuffix('_舒展节奏')];a=curves(action);b=curves(old)
    for f in range(1,710):
        newf=nt((f-1)/24)*24+1
        for key,fc in b.items():maxerror=max(maxerror,abs(fc.evaluate(f)-a[key].evaluate(newf)));total+=1
assert maxerror<.001,maxerror
report={'sampled_motion_channels':total,'max_value_difference':maxerror,'trajectory_preserved_at_retimed_original_frames':True,'final_burst_time_slope':1,'end_frame':s.frame_end}
json.dump(report,open(os.path.join(out,'摄影审核','舒展节奏','动作重定时核验.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=2)
p=os.path.join(out,'舒展节奏_修改记录.json');r=json.load(open(p,encoding='utf-8'));r['retimed_objects']=sum(bool(o.animation_data and o.animation_data.action and o.animation_data.action.name.endswith('_舒展节奏')) for o in s.objects);json.dump(r,open(p,'w',encoding='utf-8'),ensure_ascii=False,indent=2)
print(json.dumps(report))
