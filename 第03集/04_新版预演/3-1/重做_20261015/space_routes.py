import json, math
from pathlib import Path

P = Path(__file__).resolve().parent
p = P / '空间核查.json'
d = json.loads(p.read_text(encoding='utf-8'))
f = [g for g in d['instance_groups'] if g['name'].startswith(('Desk_', 'Chair_'))]
starts = {'男生A': [6.25, 6.20, 0], '男生B': [6.85, 6.55, 0], '男生C': [7.48, 6.00, 0]}
paths = {
    '男生A_侧撤至过道': [[6.25,6.20,0],[6.25,5.40,0],[5.95,4.95,0]],
    '男生B_压低斜躲': [[6.85,6.55,0],[6.90,6.10,0],[7.10,5.45,0]],
    '男生C_贴后墙侧闪': [[7.48,6.00,0],[7.62,5.75,0],[7.60,5.85,0]],
    '男生B_对白后靠近A': [[7.10,5.45,0],[6.40,5.45,0]],
    '男生C_冲后门': [[7.60,5.85,0],[7.55,6.25,0],[7.13,6.62,0]],
}

def samples(path):
    for a,b in zip(path,path[1:]):
        n=max(2,math.ceil(math.dist(a,b)/.005))
        for j in range(n+1):
            yield [a[k]+(b[k]-a[k])*j/n for k in range(3)]

def pointdist(pt, box, axes):
    return math.sqrt(sum(max(box['min'][k]-pt[k],0,pt[k]-box['max'][k])**2 for k in axes))

checks = {}
for name,path in paths.items():
    nearest=min((pointdist(pt,g['bbox_world'],[0,1])-.28,g['name'],pt) for pt in samples(path) for g in f)
    checks[name]={'points':path,'length_m':round(sum(math.dist(a,b) for a,b in zip(path,path[1:])),3),
                  'body_radius_m':.28,'minimum_furniture_clearance_m':round(nearest[0],3),
                  'nearest_furniture':nearest[1],'nearest_path_point':nearest[2]}
fox=[[4.26,3.66,1.35],[3.90,4.12,1.40],[2.55,5.40,1.45],[1.42,6.65,1.45],[1.42,7.15,1.45],[1.42,8.30,1.45]]
closest=min((pointdist([pt[0],pt[1],pt[2]+.10],g['bbox_world'],[0,1,2])-.13,g['name'],pt) for pt in samples(fox) for g in f)
d['furniture_summary']={'desk_instances':sum(g['name'].startswith('Desk_') for g in f),
                        'chair_instances':sum(g['name'].startswith('Chair_') for g in f),'preserved_layout':True}
d['proposal']={
    'status':'空间可行建议，未修改blend；节拍帧数由主制作统一',
    'boy_initial_positions':starts,'boy_paths':checks,
    'boy_geometry_note':'以半径0.28m的水平圆为保守演员占位检测桌椅AABB；所有段每0.005m取样。不是精细人体碰撞测试。躯干俯仰要另检头部和后墙。',
    'rear_cabinet_exclusion':{'bbox_world':{'min':[7.6445,1.97,0.0],'max':[8.18,5.21,.91]},
                              'rule':'C若x>7.36，根位置y不要低于5.49；建议侧闪停在y5.75以上，避免后柜及把手。'},
    'fox_exit':{'points':fox,'conservative_sphere_center_offset':[0,0,.10],'conservative_sphere_radius_m':.13,
                'minimum_furniture_clearance_m':round(closest[0],3),'nearest_furniture':closest[1],
                'note':'狐在家具上方通过，根高度1.40–1.45m，轨迹不是穿桌/椅；先从桃子左侧让开人与精灵，再走向前门右半开口x1.42。门叶外开占x0.753–1.134，不能沿x1.0向外飞。末段沿x1.42穿过门洞，水平避开门叶与门框。前门上框z2.0275，狐顶约1.68，净空约0.35m。'},
}
p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
print('written', p)
print('desks', d['furniture_summary']['desk_instances'], 'chairs', d['furniture_summary']['chair_instances'])
print('path_clearances', {name: info['minimum_furniture_clearance_m'] for name, info in checks.items()})
