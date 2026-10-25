import bpy
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parents[1];s=bpy.data.scenes['30-2_操场夜'];bpy.context.window.scene=s
c=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('CAM_02_37_'))
p=Vector((9,-10,2));q=Vector((5,-13.5,1.5));c.location=p;c.rotation_euler=(q-p).to_track_quat('-Z','Y').to_euler();c.keyframe_insert(data_path='location',frame=round(149.95*24)+1);c.keyframe_insert(data_path='rotation_euler',frame=round(149.95*24)+1)
s.frame_set(1);bpy.data.texts['从这里开始_审核说明'].write('\n交付v008：02_37末端机位改在门柱内侧，避免门柱在切出前挡住师父。\n');bpy.ops.wm.save_as_mainfile(filepath=str(R/'04_新版预演/E30_30-1_30-2_v008.blend'))
