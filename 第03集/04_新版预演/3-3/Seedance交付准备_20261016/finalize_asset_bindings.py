from pathlib import Path
import json,csv,shutil,hashlib
P=Path(__file__).resolve().parent;EP=P.parents[2];ROOT=EP.parent;A=EP/'02_资产';manifest=EP/'00_项目交接/资产清单.csv';copied=json.loads((P/'本场角色与道具补齐核验.json').read_text(encoding='utf-8'))
resolved={'桃子':'桃子_变身','水仙花精灵':'水仙花精灵','风铃草精灵':'风铃草精灵','粉桃':'粉桃','男生A':'男生A','男生B':'男生B','男生C':'男生C','答案之书':'答案之书_粉色','魔法麦克风':'桃子持物_待核对是否麦克风','护花铜铃':'护花铜铃_召唤'}
with manifest.open(encoding='utf-8-sig',newline='') as f:reader=csv.DictReader(f);fields=reader.fieldnames;records=list(reader)
for r in records:
 if r['资产'] in resolved:
  c=next(x for x in copied if x['tag']==resolved[r['资产']]);r['状态']='已复制并校验（2026-10-16补齐）';r['新项目相对位置']=Path(c['target']).relative_to(ROOT).as_posix();r['原始来源']=c['source'];r['说明']='已目视核对本场指定角色/道具原图并校验SHA256；不外链V盘'
  if r['资产']=='魔法麦克风':r['说明']+='；原文件名星卡棒，画面为粉色话筒形态，本场按用户定义作为魔法麦克风'
  if r['资产']=='护花铜铃':r['说明']+='；罩体用虚拟召唤图，三视图的手持枝条铃不直接替代困人罩'
with manifest.open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(records)
entries=[
('S02背景',A/'场景参考/S02_打斗后参考.png','空间与门状态以本地母版/预演为准'),
('桃子',A/'角色/桃子/桃子变身装.png','本场始终变身；不使用校服替代'),
('水仙花精灵',A/'角色/水仙花精灵/水仙花模卡.png','绿色代理替换此角色'),
('风铃草精灵',A/'角色/风铃草精灵/风铃草精灵.png','紫色代理替换此角色，不能混成严诺一'),
('男生A',A/'角色/男生A/同学A.jpg','蓝色代理，后门AB同罩'),('男生B',A/'角色/男生B/同学B.png','黄色代理，后门AB同罩'),('男生C',A/'角色/男生C/同学C.png','青色代理，后门单罩及举手机'),
('严诺一校服',A/'角色/严诺一/严诺一模卡.png','短闪前，校服形态'),('严诺一变身',A/'角色/严诺一/严诺一变身装.png','短闪后同一人物；不自动带入动作图中的书/棒'),('欧阳雪校服',A/'角色/欧阳雪/欧阳雪模卡.png','3-3只用校服；变身图留档不绑定本场'),
('粉桃',A/'角色/粉桃/吉卜星愿狐粉桃整合图.png','橙色代理替换为粉色萌宠，不复制代理橙色'),('紫珞',A/'角色/紫珞/吉卜星愿狐紫珞_发光.png','浅紫萌宠，诺一对应'),('冰果',A/'角色/冰果/吉卜星愿狐冰果_发光.png','雪蓝萌宠，跟欧阳雪离开'),
('答案之书',A/'道具/答案之书粉色.png','桃子左手持'),('魔法麦克风',A/'道具/桃子的星卡棒.jpg','桃子右手持；原文件名保留，视觉是话筒形态'),('护花铜铃罩',A/'道具/03-虚拟形态铜铃（攻击召唤）.png','钟形透明困人罩，不用手持枝条铃替代')]
bindings=[]
for i,(tag,f,note) in enumerate(entries,1):assert f.is_file();bindings.append(dict(标签='@'+tag,本地文件=f.relative_to(ROOT).as_posix(),提供状态='本地原图已核对',实际平台标签='待平台点选',使用注意=note))
with (P/'素材绑定表.csv').open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=list(bindings[0]));w.writeheader();w.writerows(bindings)
with (P/'素材待绑定清单.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['项目','当前状态','处理']);w.writerow(['上述16项原图','已本地补齐/可读','仍须在实际平台点选素材标签，不将文字标签冒充已上传']);w.writerow(['球茎攻击','无独立指定鳞茎正式图','按剧本为白色水仙鳞茎型特效；不拿未核对的花苞图顶替']);w.writerow(['男C手机','无独立指定手机正式图','按剧本普通深色手机，保持参考位置和自然持握']);w.writerow(['平台限制','当前入口未指定/未核对','30秒仅本次规划假设，素材数量/视频时长按实际入口复核'])
status=(P/'分段方案与状态.md').read_text(encoding='utf-8');status=status.replace('正式角色与道具图尚未齐备，提示词是待绑定草稿','本场主要角色、书、话筒与铃罩的16项原图/背景已核对可读；提示词是待平台点选绑定草稿');status=status.replace('补齐实际出镜的独立正式图，再把草稿中的角色名替换成平台实际点选的图片/视频标签','按《素材绑定表.csv》把草稿中的角色名替换成平台实际点选的图片/视频标签');status+='\n2026-10-16补充：原先V盘缺图已重新核对，19份指定角色/道具图复制本地且哈希一致，核心16项提供绑定表。欧阳雪变身图仅留档，3-3使用校服；诺一变身衣装与动作参考分开，不能自动增加图中的手持道具。球茎和普通手机仍无独立指定图，明确列作按剧本生成内容。正式平台输入数量上限尚未核对，多人段不能仅据此表宣称能一次上传全部素材。\n';(P/'分段方案与状态.md').write_text(status,encoding='utf-8')
for f in P.glob('P??_提示词草稿.md'):
 t=f.read_text(encoding='utf-8');t=t.replace('角色需求为初步核对，正式导出后按可见出场再删去未出现素材。','独立原图见《素材绑定表.csv》，正式导出后按实际可见出场删去不出镜素材，实际平台标签和数量上限仍待核对。');t+='\n本地身份图已核对：粉桃参考是粉色萌宠，不能继承橙色代理；桃子全场用变身图，欧阳雪只用校服。诺一短闪前后分别绑定校服/变身衣装，仍是同一人物，不把动作图中所持书/棒添加进本场。\n';f.write_text(t,encoding='utf-8')
q=json.loads((P/'准备核验.json').read_text(encoding='utf-8'));q['core_asset_files_locally_available']=16;q['new_copied_verified_files']=19;q['formal_asset_bindings_complete']=False;q['binding_status']='本地文件映射已建，未平台上传/点选';(P/'准备核验.json').write_text(json.dumps(q,ensure_ascii=False,indent=2),encoding='utf-8');print('LOCAL_BINDINGS_READY',len(bindings))
