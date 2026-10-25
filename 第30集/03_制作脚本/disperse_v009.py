import bpy,shutil,json
from pathlib import Path
R=Path(__file__).resolve().parents[1];s=bpy.data.scenes['30-2_操场夜'];bpy.context.window.scene=s;o=s.objects['苍冥夜_ROOT']
for t,a in [(12,1),(12.12,.00001),(15.25,.00001),(15.5,1),(20.4,1),(20.52,.00001),(26.6,.00001),(27,1)]:o.scale=(a,)*3;o.keyframe_insert(data_path='scale',frame=round(t*24)+1)
s.frame_set(1);bpy.data.texts['从这里开始_审核说明'].write('\n最终交付v009：两次散雾期间隐藏人形本体，以绕行雾团/双柱承载同一身份；祝福反弹后重新聚形，避免本体与雾团同时成为两个敌人。\n');bpy.ops.wm.save_as_mainfile(filepath=str(R/'04_新版预演/E30_30-1_30-2_v009.blend'))
out=R/'05_内部审核/v009_连续帧';shutil.copytree(R/'05_内部审核/v008_连续帧',out,dirs_exist_ok=True);s.render.resolution_percentage=40
for f in range(12*24+1,28*24+1,2):
 s.frame_set(f);s.render.filepath=str(out/s.name/f'{f:05d}.png');bpy.ops.render.render(write_still=True)
d=R/'05_内部审核/v009_代表帧';shutil.copytree(R/'05_内部审核/v008_代表帧',d,dirs_exist_ok=True)
for sh in json.loads((R/'00_项目交接/镜头清单.json').read_text(encoding='utf-8')):
 if sh['镜号'] not in ['02_06','02_07','02_08','02_09','02_10','02_11','02_12','02_13']:continue
 s.render.resolution_percentage=67
 for lab,f in [('a',sh['起帧']+1),('m',(sh['起帧']+sh['止帧'])//2),('z',sh['止帧']-1)]:
  s.frame_set(f);s.render.filepath=str(d/(sh['镜号']+'_'+lab+'.png'));bpy.ops.render.render(write_still=True)
print('DISPERSE_REVIEW_RENDERED')
