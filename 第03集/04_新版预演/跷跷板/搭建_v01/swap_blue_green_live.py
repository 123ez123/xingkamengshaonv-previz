import bpy,json,os
a=bpy.data.materials['摩托02_识别色'];b=bpy.data.materials['摩托04_识别色']
ca=tuple(a.diffuse_color);cb=tuple(b.diffuse_color)
a.diffuse_color=cb;b.diffuse_color=ca
for mat in [a,b]:
    if mat.node_tree:
        for node in mat.node_tree.nodes:
            if node.type=='BSDF_PRINCIPLED':node.inputs['Base Color'].default_value=mat.diffuse_color
binding={'1号':'红色','2号':'绿色（原蓝色）','3号':'黄色','4号':'蓝色（原绿色）','说明':'仅交换颜色，角色编号、动画、出场顺序和镜头保持。车身与头盔使用对应识别材质。'}
t=bpy.data.texts.get('当前角色颜色绑定.json') or bpy.data.texts.new('当前角色颜色绑定.json');t.clear();t.write(json.dumps(binding,ensure_ascii=False,indent=2))
for i,mat in [(2,a),(4,b)]:
    for name in [f'摩托{i:02d}_长方体_车头朝+X',f'驾驶员{i:02d}_头盔球']:
        assert bpy.data.objects[name].active_material==mat
bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print(json.dumps({'2号颜色':list(a.diffuse_color),'4号颜色':list(b.diffuse_color),'已保存':bpy.data.filepath,'帧':bpy.context.scene.frame_current},ensure_ascii=False))
