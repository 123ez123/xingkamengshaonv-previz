import bpy,math,json,os
from mathutils import Vector
s=bpy.context.scene;out=os.path.dirname(bpy.data.filepath);frame=s.frame_current
name='10_预演透视辅助格线'
assert bpy.data.collections.get(name) is None,'Inspect existing grid before applying'
col=bpy.data.collections.new(name);s.collection.children.link(col)
def material(name,color):
    m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
    node=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED');node.inputs['Base Color'].default_value=(*color,1);node.inputs['Roughness'].default_value=.9
    return m
light=material('预演棋盘格_浅灰',(.50,.53,.56));dark=material('预演棋盘格_深灰',(.40,.43,.46))
line=material('预演板面_横向分段线',(.38,.42,.46));edge=material('预演板面_浅灰边线',(.80,.82,.84))
def mesh_object(name,verts,faces,mats,indices,parent):
    mesh=bpy.data.meshes.new(name+'_网格');mesh.from_pydata(verts,[],faces);mesh.update()
    obj=bpy.data.objects.new(name,mesh);col.objects.link(obj);obj.parent=parent
    for m in mats:mesh.materials.append(m)
    for poly,idx in zip(mesh.polygons,indices):poly.material_index=idx
    obj['用途']='预演透视/速度定位辅助；正式AI画面材质应替换';return obj
report=[]
for name in ['入口路基','出口路基']:
    road=bpy.data.objects[name];pts=[road.matrix_world@Vector(v) for v in road.bound_box]
    xmin=min(p.x for p in pts);xmax=max(p.x for p in pts);ymin=min(p.y for p in pts);ymax=max(p.y for p in pts);z=max(p.z for p in pts)+.006
    xs=[xmin]+[x for x in range(math.floor(xmin/2)*2+2,math.ceil(xmax/2)*2,2) if xmin<x<xmax]+[xmax]
    ys=[ymin]+[y for y in range(math.floor(ymin/2)*2+2,math.ceil(ymax/2)*2,2) if ymin<y<ymax]+[ymax]
    verts=[];faces=[];indices=[];inv=road.matrix_world.inverted()
    for xa,xb in zip(xs,xs[1:]):
        for ya,yb in zip(ys,ys[1:]):
            n=len(verts);verts.extend([inv@Vector((x,y,z)) for x,y in [(xa,ya),(xb,ya),(xb,yb),(xa,yb)]])
            faces.append((n,n+1,n+2,n+3));indices.append((math.floor((xa+xb)/4)+math.floor((ya+yb)/4))%2)
    obj=mesh_object(name+'_2米低对比棋盘格',verts,faces,[light,dark],indices,road);obj['标准格尺寸_米']=2
    report.append({'object':obj.name,'cells':len(faces),'bounds':[xmin,xmax,ymin,ymax],'top_z':z})
verts=[];faces=[];indices=[]
def quad(xa,xb,ya,yb,idx):
    n=len(verts);verts.extend([(xa,ya,.079),(xb,ya,.079),(xb,yb,.079),(xa,yb,.079)]);faces.append((n,n+1,n+2,n+3));indices.append(idx)
for x in range(-8,9,2):quad(x-.02,x+.02,-.93,.93,0)
for y in [-.96,.96]:quad(-9.98,9.98,y-.018,y+.018,1)
rig=bpy.data.objects['CTRL_跷跷板中央支点_调整倾角'];obj=mesh_object('板面_2米横向分段与两侧边线',verts,faces,[line,edge],indices,rig)
obj['横向分段间距_米']=2;obj['横线宽度_米']=.04;obj['边线宽度_米']=.036
col['辅助说明']='两岸2米低对比格；板面2米分段线与边线。仅透视定位辅助，不改变剧情/相机/动画/板端净空。'
doc={'ground_grids':report,'board_line_count':len(faces),'board_parent':rig.name,'timeline_unchanged':s.frame_end,'ai_reference_note':'棋盘格和板面标线仅为预演定位辅助，正式材质按最终资产替换。'}
text=json.dumps(doc,ensure_ascii=False,indent=2);open(os.path.join(out,'透视辅助格线说明.json'),'w',encoding='utf-8').write(text)
t=bpy.data.texts.new('透视辅助格线说明.json');t.write(text)
s.frame_set(54);bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print(text)
