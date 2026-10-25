from pathlib import Path
import json
from urllib.parse import unquote
R=Path(__file__).resolve().parents[1];A=R/'审核';rows=[];bad=[]
for i,line in enumerate((A/'浏览器连续回放证据.jsonl').read_text(encoding='utf8').splitlines(),1):
 try:rows.append(json.loads(line))
 except json.JSONDecodeError:bad.append({'line':i,'raw':line})
groups={}
for r in rows:
 if r.get('duration')==308 and '完整审核_带声' in unquote(r.get('source','')):groups.setdefault(r['run'],[]).append(r)
valid=[]
for run,data in groups.items():
 ends=[r for r in data if r['type']=='ended' and r['time']>=307.95];samples=[r for r in data if r['type']=='sample'];starts=[r for r in data if r['type']=='play' and r['time']<.5]
 if ends and starts and samples and min(r['time'] for r in samples)<1:valid.append((run,data,starts[0],ends[-1],samples))
assert valid,'No completed 0—308 second actual playback run'
run,data,start,end,samples=valid[-1]
assert all(r['rate']==1 for r in data)
report={'completed':True,'run':run,'source':end['source'],'fps':24,'source_resolution':[1280,720],'display':'浏览器自适应约444像素宽；原生1280×720文件','range_seconds':[0,308],'rate':1,'wall_elapsed_seconds':(end['wall']-start['wall'])/1000,'total_frames':end['total']-start['total'],'dropped_frames':end['dropped']-start['dropped'],'raw_end_counter':end['total'],'sample_count':len(samples),'observed_screenshots':[p.name for p in sorted(A.glob('全片回放_*.png'))],'events':[r for r in data if r['type']!='sample'],'method':'模型周期查看实时主画面和约0.7秒间隔缓冲画面条，另查密集相邻帧；非人工逐帧和耳听验收','audio':'文件含原速临时合成对白和节拍；音轨文本/时长/混音数据核验，无正式歌曲或声音演技验收'}
(A/'连续回放记录.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8');print(json.dumps({k:report[k] for k in ['completed','range_seconds','wall_elapsed_seconds','total_frames','dropped_frames','sample_count']},ensure_ascii=False))
report['playback_counter_delta']=report['total_frames'];report['total_frames']=end['total'];report['preloaded_frames']=start['total'];report['ignored_malformed_early_log_lines']=bad
(A/'连续回放记录.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
