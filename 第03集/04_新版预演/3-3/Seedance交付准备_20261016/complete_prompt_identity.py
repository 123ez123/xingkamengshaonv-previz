from pathlib import Path
import json
P=Path(__file__).resolve().parent
mapping='''
## 代理身份对应

粉红人形→@桃子（变身）；绿色带翅人形→@水仙花精灵；紫色带翅人形→@风铃草精灵。蓝色/黄色/青色男生→@男生A/@男生B/@男生C。深靛蓝校服人形→@严诺一校服；短闪后深紫带亮紫识别条→@严诺一变身，仍是同一人，不能混成紫色风铃草。浅冰蓝校服人形→@欧阳雪校服。橙色小代理→粉色外观的@粉桃，浅紫小代理→@紫珞，雪蓝小代理→@冰果；不要与同色成人混淆。

桃子、诺一、欧阳雪约1.60m，男生约1.70m，两精灵身高1.55m且脚离地约0.25m轻微上下悬浮，三萌宠约0.21m。正式人体/五官/服饰比例以相应原图为准，不能照搬白模的圆头、圆点眼和无关节外形。原图和平台标签映射以本目录《素材绑定表.csv》为准；以下标签未在平台实际点选前只是本地易读名称。
'''
for f in P.glob('P??_提示词草稿.md'):
 t=f.read_text(encoding='utf-8')
 if '## 代理身份对应' not in t:t=t.replace('## 本地镜头与情绪时机',mapping+'\n## 本地镜头与情绪时机')
 if f.name.startswith('P01'):t=t.replace('C焦急求救','C眩晕将吐')
 if f.name.startswith('P02'):t=t.replace('先由桃子的羞辱与委屈进入失控。','先看C拍罩求救，再由桃子的羞辱与委屈进入失控。')
 if f.name.startswith('P05'):t=t.replace('**素材待实际绑定：** S02背景、','**素材待实际绑定：** 男生A、男生B、男生C（360环绕后景可见）、S02背景、')
 f.write_text(t,encoding='utf-8')
s=json.loads((P/'分段与本地对白.json').read_text(encoding='utf-8'))
for n in ['男生A','男生B','男生C']:
 if n not in s[4]['assets_to_check']:s[4]['assets_to_check'].append(n)
(P/'分段与本地对白.json').write_text(json.dumps(s,ensure_ascii=False,indent=2),encoding='utf-8')
print('IDENTITY_MAPS_READY')
