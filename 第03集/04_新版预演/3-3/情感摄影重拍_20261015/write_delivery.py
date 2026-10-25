import json,hashlib
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parent;rows=json.loads((P/'镜头表.json').read_text(encoding='utf-8'));audio=json.loads((P/'对白时间表.json').read_text(encoding='utf-8'))
def tc(f):
 q=f-1;return '%02d:%02d:%02d'%(q//1440,(q//24)%60,q%24)
lines=['# 3-3 情感摄影重拍镜表','', '工程：第03集_3-3_情感摄影重拍_v06.blend。91镜、4326帧、24fps、180.25秒。时间码为分:秒:帧，终点为下一镜边界。','', '|镜|时间码|视角/情绪意图|覆盖|焦段|光圈|','|---|---|---|---|---|---|']
for r in rows:lines.append('|%02d|%s—%s|%s；%s|%s|%.1fmm|f/%.1f|'%(r['id'],tc(r['start']),tc(r['end']+1),r['view'],r['title'],r['kind'],r['lens'],r['fstop']))
lines+=['','实际眼位镜头：14、15、16、30、33、51、52、59。镜头59为诺一眼位沿视线的桃子双眼大特写。69镜2735—2866帧（01:53:22—01:59:10），接触后完整环绕360度，时长5.5秒。','', '## 原对白时序','', '|编号|起点|角色|台词|','|---|---|---|---|']
for c in audio:lines.append('|%02d|%s|%s|%s|'%(c['id'],tc(c['start_frame']),c['speaker'],c['text']))
(P/'最终分镜与对白.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
lines=['# 逐机位截图索引','', '每镜实际Eevee起/中/末截图；对话近景检查主脸及视线，高速动作允许有意身体局部插入。完整环绕见[13个代表时刻](逐机位审核板_最终/完整360环绕.jpg)。','', '|镜|内容|起|中|末|','|---|---|---|---|---|']
for r in rows:
 a,b,c=r['start'],(r['start']+r['end'])//2,r['end'];fn=lambda f:'逐机位截图_最终/%02d_%04d.jpg'%(r['id'],f)
 lines.append('|%02d|%s|[f%d](%s)|[f%d](%s)|[f%d](%s)|'%(r['id'],r['title'],a,fn(a),b,fn(b),c,fn(c)))
lines+=['','## 六机位一页的检查板','']
for f in sorted((P/'逐机位审核板_最终').glob('机位*.jpg')):lines.append('- [%s](逐机位审核板_最终/%s)'%(f.stem,f.name))
(P/'逐机位截图索引.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
src=P/'逐机位截图_最终';font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',23);board=Image.new('RGB',(1280,780),(22,22,22));dr=ImageDraw.Draw(board)
for k,(shot,frame,label) in enumerate([(16,763,'男C眼位：桃子的控诉大特写'),(59,2516,'诺一主观：发现桃子眼中黑雾'),(76,3187,'拥抱后：诺一接住桃子的恐惧'),(80,3487,'真心承诺：诺一大特写')]):
 x=k%2*640;y=k//2*390;im=Image.open(src/('%02d_%04d.jpg'%(shot,frame)));im=im.resize((640,360));board.paste(im,(x,y+30));dr.text((x+8,y+2),label,font=font,fill=(245,215,130))
board.save(P/'重点情绪镜头预览.jpg',quality=95)
text=(P/'Seedance_生成表演约束.md').read_text(encoding='utf-8')
extra='''
## 本轮情感摄影重拍补充

使用情感摄影重拍v06的91镜时序，旧75镜不再作为本轮摄影依据。保持男C仰看桃子、桃子俯看男生及桃子/诺一真实眼位的反打关系；大特写中的自然微表情、呼吸、眼泪和颤抖由正式人物表演补全，不继承代理圆点眼睛与无嘴面片。

镜头59是诺一主观中桃子的瞳孔黑雾，微细灰色曲线只标位置，生成极细微、活的黑雾，不生成纹身、眉毛、睫毛饰物或实体卷线。镜头70/82眼睛已经逐渐清澈，变化需被看见。

镜头69接触后5.5秒完整360度环绕，随后回到脸部与泪水近景。双精灵在中部退让出通道，粉桃短暂上浮让开桃子脸，之后回位；不能让萌宠遮住情绪主脸。普通对话遵循眼神与反打轴线，360经过背面是连续过渡，不拆成无缘由的跳轴。

诺一靠肩时侧脸轻转，让观众读到信赖；自然头颈和身体比例以正式资产为准。最后C威胁时，诺一和桃子及萌宠都循声音/手机转向C，不能继续朝原对话方向僵站。镜头91是两人对手机威胁的关系近景。
'''
if '## 本轮情感摄影重拍补充' not in text:text+=extra
(P/'Seedance_生成表演约束.md').write_text(text,encoding='utf-8')
print('DELIVERY_DOCS_READY',len(rows),len(list(src.glob('*.jpg'))))
