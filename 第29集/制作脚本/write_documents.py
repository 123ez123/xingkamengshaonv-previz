import json,csv,hashlib
from pathlib import Path
EP=Path(__file__).resolve().parents[1];OUT=EP/'04_新版预演'
rows=json.loads((OUT/'镜头表.json').read_text(encoding='utf-8'))
def timecode(f):
    n=f-1;return '%02d:%02d:%02d'%(n//1440,n//24%60,n%24)
fields=['id','scene','start','end','seconds','view','lens','camera','title','motive','speaker','text']
with (OUT/'分镜与对白总表.csv').open('w',encoding='utf-8-sig',newline='') as w:
    writer=csv.DictWriter(w,fieldnames=fields,extrasaction='ignore');writer.writeheader();writer.writerows(rows)
lines=['# 第29集分镜与对白','', '版本：摄影/调度源v06；84镜，7599帧，24fps，316.625秒（5分16秒15帧）。时间码从00:00:00起，帧号从1起。',
       '', '所有歌舞段为队形/拍点/重心预演，无正式歌曲与精细舞蹈；对白是原文临时合成声线。', '',
       '|镜|场次|时间码起|帧|秒|角色视角|焦段|内容及动机|','|---|---|---|---|---|---|---|---|']
for r in rows:lines.append('|%02d|%s|%s|%d—%d|%.3f|%s|%dmm|%s|'%(r['id'],r['scene'],timecode(r['start']),r['start'],r['end'],r['seconds'],r['view'],r['lens'],r['title']))
lines+=['','## 对白时间','', '|镜|发声起点|身份|原文|','|---|---|---|---|']
for r in rows:
    if r['text']:lines.append('|%02d|%s|%s|%s|'%(r['id'],timecode(r['start']+7),r['speaker'],r['text']))
(OUT/'分镜与对白总表.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
params=json.loads((EP/'02_资产/角色参数.json').read_text(encoding='utf-8'))
with (EP/'02_资产/角色与比例.csv').open('w',encoding='utf-8-sig',newline='') as w:
    wr=csv.writer(w);wr.writerow(['身份','类别','身高米','脚底离地或肩部基准米','代理色RGB','说明'])
    for name,d in params.items():wr.writerow([name,d['kind'],d['h'],d['float'],d['color'],'人形精灵含冰麒麟；宠物按20cm；颜色仅身份标签'])
missing=['炮仗花精灵','君子兰精灵','冰箭精灵','冰麒麟（用户确认人形1.55米）','幽冥精灵','玄舞精灵','AI精灵','热搜精灵','信号精灵','苍冥夜云团与竖瞳正式视觉','操场夜景与天台实景参考','步行街/超市/天桥/城市参考','君子兰剑/冰箭弓/幽冥中式黑缨枪正式图','正式歌曲、歌词、歌舞表演设计','正式角色配音及最终声音']
lines=['# 第29集正式资产状态','', '## 本地已提供的同剧正式图','', '已从本项目第三集本地资料复制三主角变身图及三萌宠图，共6份。仅复用身份/造型参考，不复用第三集场景或镜头。',
       '欧阳雪使用原文件“欧阳雪动作.png”，已目视确认是变身装；图中手持书/棒不自动成为本集新道具。', '',
       '复制后的路径和SHA-256见“正式素材迁移记录.json”；工程内6张图均打包，不运行依赖第三集目录。', '', '## 本次未核实到指定正式素材的项目','']
lines+=['- '+x+'。' for x in missing]
lines+=['','以上使用明确身份的白模或节拍占位，不以其他角色代替；未声称全部正式资产齐备。普通手机、录音机、路人、垃圾桶和单车使用基础白模。',
        '未指定本集生成平台与输入上限，本次不制作已绑定平台提示词、不上传、不调用付费生成。']
(EP/'02_资产/正式资产与缺失清单.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
print('DOCUMENTS_WRITTEN',len(rows),sum(bool(r['text']) for r in rows))
