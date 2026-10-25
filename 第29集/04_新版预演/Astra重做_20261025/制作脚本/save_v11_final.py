import bpy,json,hashlib,shutil
from pathlib import Path
R=Path(__file__).resolve().parents[1];A=R/'审核';p=R/'第29集_最终白模镜头预演.blend'
old=json.loads((A/'最终重开核验.json').read_text(encoding='utf8'))
assert hashlib.sha256(p.read_bytes()).hexdigest()==old['sha256'],'Final changed since verification; preserve user edits'
assert len(bpy.data.scenes)==2 and len(bpy.data.images)==28 and len(bpy.data.sounds)==29
shutil.copy2(A/'最终重开核验.json',A/'最终重开核验_v10.json')
s=bpy.data.scenes['第29集_Astra_连续场面']
if bpy.context.window:bpy.context.window.scene=s
s.frame_set(1);s.render.use_sequencer=False
s['最终版本']='v11：完整v10回放后修正068镜前景遮挡，48帧补渲；保留全部既有审核VSE与打包资源'
bpy.ops.file.make_paths_relative();bpy.ops.wm.save_as_mainfile(filepath=str(p))
print('FINAL_V11_SAVED',flush=True)
