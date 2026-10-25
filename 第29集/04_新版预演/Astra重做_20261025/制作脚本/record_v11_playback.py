from pathlib import Path
from urllib.parse import unquote
import json,hashlib
R=Path(__file__).resolve().parents[1];A=R/'审核';O=R.parents[1]/'06_输出/Astra重做_20261025';groups={}
for line in (A/'浏览器连续回放证据.jsonl').read_text(encoding='utf8').splitlines():
 try:r=json.loads(line)
 except json.JSONDecodeError:continue
 if 'attack30_v11.mp4' in unquote(r.get('source','')):groups.setdefault(r['run'],[]).append(r)
valid=[]
for run,rows in groups.items():
 starts=[r for r in rows if r['type']=='play' and r['time']<.5];ends=[r for r in rows if r['type']=='ended' and r['time']>=29.99]
 if starts and ends:valid.append((run,rows,starts[0],ends[-1]))
assert valid
run,rows,start,end=valid[-1]
assert all(r['rate']==1 for r in rows) and end['total']==720 and end['dropped']==0
rec={'completed':True,'version':'v11','run':run,'global_range_seconds':[247,277],'clip_seconds':[0,30],'rate':1,'total_frames':end['total'],'dropped_frames':end['dropped'],'wall_elapsed_seconds':(end['wall']-start['wall'])/1000,'clip_sha256':hashlib.sha256((A/'attack30_v11.mp4').read_bytes()).hexdigest(),'full_movie_sha256':hashlib.sha256((O/'完整审核_临时对白.mp4').read_bytes()).hexdigest(),'observed_screenshots':[p.name for p in sorted(A.glob('v11_反扑复查_*.png'))],'events':[r for r in rows if r['type']!='sample'],'observations':'正面演唱—回头—防线受击连贯，未再见整画面遮挡。玄舞补位、炮仗花靠近支援可读。模型周期查看实时画面与最近缓冲帧，非人工逐帧或听辨验收。'}
(A/'v11_反扑补看记录.json').write_text(json.dumps(rec,ensure_ascii=False,indent=2),encoding='utf8');print('V11_PLAYBACK_PASSED',rec['wall_elapsed_seconds'])
