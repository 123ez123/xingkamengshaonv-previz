import bpy, json, math
from pathlib import Path
from mathutils import Vector

P = Path(__file__).resolve().parent
SOURCE = P.parent / '第03集_3-1_电影化关系运镜与对白_v13.blend'
bpy.ops.wm.open_mainfile(filepath=str(SOURCE))
scene = bpy.context.scene
scene.frame_set(1)
deps = bpy.context.evaluated_depsgraph_get()

def vec(v):
    return [round(float(x), 6) for x in v]

def members(obj):
    result = set(c.name for c in obj.original.users_collection)
    for collection in bpy.data.collections:
        if obj.original.name in collection.all_objects:
            result.add(collection.name)
    return sorted(result)

def bounds(obj, matrix):
    mesh = obj.to_mesh()
    try:
        verts = [matrix @ v.co for v in mesh.vertices]
        if not verts:
            return None
        return {
            'min': [round(min(v[k] for v in verts), 6) for k in range(3)],
            'max': [round(max(v[k] for v in verts), 6) for k in range(3)],
        }
    finally:
        obj.to_mesh_clear()

def union(items):
    return {'min': [min(i['min'][k] for i in items) for k in range(3)],
            'max': [max(i['max'][k] for i in items) for k in range(3)]}

rows = []
grouped = {}
for item in deps.object_instances:
    obj = item.object
    if obj.type != 'MESH':
        continue
    parent = item.parent.original if item.parent else None
    colls = sorted(set(members(obj) + (members(parent) if parent else [])))
    relevant = any(c.startswith(('01_ARCHITECTURE', '02_OPENINGS', '03_STUDENTS',
                                  '04_FRONT_WALL', '05_REAR_WALL', '06_CEILING')) for c in colls)
    if not relevant:
        continue
    box = bounds(obj, item.matrix_world)
    if not box:
        continue
    row = {'name': obj.original.name, 'instance_parent': parent.name if parent else None,
           'is_instance': item.is_instance, 'collections': colls,
           'bbox_world': box,
           'origin_world': vec(item.matrix_world.translation),
           'hidden_render': bool(obj.hide_render or (parent and parent.hide_render))}
    rows.append(row)
    if parent and item.is_instance:
        group = grouped.setdefault(parent.name, {'name': parent.name,
                                  'instance_collection': parent.instance_collection.name if parent.instance_collection else None,
                                  'origin_world': vec(parent.matrix_world.translation),
                                  'parts': []})
        group['parts'].append(row)

groups = []
for g in grouped.values():
    g['bbox_world'] = union([part['bbox_world'] for part in g['parts']])
    g['part_count'] = len(g['parts'])
    del g['parts']
    groups.append(g)

doors = [r for r in rows if any(t in r['name'].lower() for t in ('door', '门'))]
data = {'source': str(SOURCE), 'frame': 1, 'units': 'meters',
        'coordinates': 'X教学墙到后墙，Y窗侧到走廊，Z向上',
        'method': 'evaluated_depsgraph_get.object_instances展开集合实例；每个evaluated mesh顶点乘实例matrix_world后统计世界坐标AABB。未改场景、未恢复家具、未保存blend。',
        'instance_groups': sorted(groups, key=lambda x: x['name']),
        'door_objects': doors, 'geometry_parts': rows}
(P / '空间核查.json').write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
print('INSTANCE_GROUPS', json.dumps(data['instance_groups'], ensure_ascii=False))
print('DOORS', json.dumps(doors, ensure_ascii=False))
print('MESH_PARTS', len(rows))
