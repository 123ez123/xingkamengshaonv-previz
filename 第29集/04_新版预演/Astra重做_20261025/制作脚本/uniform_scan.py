from pathlib import Path
from PIL import Image
import numpy as np,json
R=Path(__file__).resolve().parents[1];rows=[]
for p in sorted((R/'审核/final').glob('*.jpg')):
 with Image.open(p) as im:im.draft('RGB',(80,45));im=im.resize((32,18));a=np.asarray(im,dtype=np.float32)
 std=float(a.reshape(-1,3).std(axis=0).max());f=int(p.stem)
 if std<5:rows.append({'frame':f,'seconds':(f-1)/24,'channel_std_max':round(std,3),'mean_rgb':a.mean(axis=(0,1)).tolist(),'expected_blackout':1993<=f<=2040})
(R/'审核/全帧整画面异常筛查.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf8');print('FLAGGED',len(rows),'UNEXPECTED',[x['frame'] for x in rows if not x['expected_blackout']])
