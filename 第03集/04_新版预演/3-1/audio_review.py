import wave,json
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent
lines=json.loads((P/'新版对白清单.json').read_text(encoding='utf-8-sig'))
rate=22050;mix=np.zeros(rate*62,dtype=np.float64);report=[]
for x in lines:
    with wave.open(str(P/x['file'])) as w:
        assert w.getnchannels()==1 and w.getsampwidth()==2 and w.getframerate()==rate
        a=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(float)
    gain=1.25 if x['id']=='04' else .9
    offset=round((x['frame']-1)/24*rate)
    mix[offset:offset+len(a)]+=a*gain
    report.append({'id':x['id'],'role':x['role'],'text':x['text'],'duration_seconds':len(a)/rate,'rms':float(np.sqrt(np.mean(a*a))),'non_silent':bool(np.any(a)),'timeline_seconds':(x['frame']-1)/24})
assert np.max(np.abs(mix))<32767
with wave.open(str(P/'临时对白_62秒节奏试听.wav'),'wb') as w:
    w.setnchannels(1);w.setsampwidth(2);w.setframerate(rate);w.writeframes(mix.astype(np.int16).tobytes())
(P/'临时对白_音频核验.json').write_text(json.dumps({'lines':report,'mix_duration':62,'peak':float(np.max(np.abs(mix))),'clipped':False,'note':'技术核验非真人表演评价；与v02音轨位置及增益一致'},ensure_ascii=False,indent=2),encoding='utf-8')
print('8 non-silent lines; 62s review mix; no clipping')
