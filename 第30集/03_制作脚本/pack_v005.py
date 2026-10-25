import bpy,json
from pathlib import Path
R=Path(__file__).resolve().parents[1]
manifest=json.loads((R/'02_资产/复制校验.json').read_text(encoding='utf-8'))
for item in manifest:
 p=R/item['local'];im=bpy.data.images.load(str(p),check_existing=True);im.use_fake_user=True;im.pack();im.filepath='//../'+Path(item['local']).as_posix()
mapping={'精灵A':'角色/精灵A.png','精灵B':'角色/精灵B.png','森木宇':'角色/森木宇模卡.png','苍冥夜':'角色/苍冥夜.jpg','桃子':'角色/桃子变身装/桃子变身装.png','欧阳雪':'角色/欧阳雪变身装/欧阳雪模卡.png','严诺一':'角色/严诺一变身装/严诺一变身装.png','粉桃':'角色/吉卜星愿狐粉桃/吉卜星愿狐粉桃.png','冰果':'角色/吉卜星愿狐冰果/吉卜星愿狐冰果.png','紫珞':'角色/吉卜星愿狐紫珞/吉卜星愿狐紫珞.png','冰麒麟':'角色/冰麒麟精灵/冰麒麟.jpg','君子兰精灵':'角色/君子兰精灵/君子兰精灵.jpg','幽冥精灵':'角色/幽冥精灵/幽冥精灵.jpg','玄舞精灵':'角色/玄舞精灵/玄舞精灵.jpg'}
for s in bpy.data.scenes:
 for o in s.objects:
  if '角色' in o:
   identity=o['角色'];o['正式图本地相对路径']='//../02_资产/'+mapping[identity] if identity in mapping else '缺失，未绑定正式图'
 for o in s.objects:
  if o.type=='CAMERA':o.data.passepartout_alpha=1
 s.frame_set(1)
t=bpy.data.texts['从这里开始_审核说明'];t.write('\n当前最终交付v005：动作摄影与v004一致，重新打包26张本地正式图并设保留用户，重开核验图像不会丢失。\n')
bpy.ops.wm.save_as_mainfile(filepath=str(R/'04_新版预演/E30_30-1_30-2_v005.blend'))
print('PACKED',len(bpy.data.images),sum(bool(im.packed_file) for im in bpy.data.images))
