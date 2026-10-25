from pathlib import Path
import wave,json,subprocess,shutil
import numpy as np
R=Path(__file__).resolve().parents[1];D=R/'02_资产/声音/v012';lines=json.loads((D/'对白原文与合成清单.json').read_text(encoding='utf-8'));SR=48000
def read(p):
 with wave.open(str(p),'rb') as w:return np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(np.float64)/32768
def write(p,a):
 with wave.open(str(p),'wb') as w:w.setnchannels(1 if a.ndim==1 else a.shape[1]);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(a,-.99,.99)*32767).astype('<i2').tobytes())
for d in lines:
 a=read(d['raw']);idx=np.flatnonzero(np.abs(a)>.003)
 a=a[max(0,idx[0]-int(.035*SR)):min(len(a),idx[-1]+int(.12*SR))]
 a[:int(.008*SR)]*=np.linspace(0,1,int(.008*SR));a[-int(.025*SR):]*=np.linspace(1,0,int(.025*SR))
 active=a[np.abs(a)>.01];rms=np.sqrt(np.mean(active**2));a*=.115/max(.001,rms)
 if d['shot']=='02_20':a*=.58
 if d['role']=='苍冥夜':
  # Gentle parallel low octave layer, still intelligible temporary dialogue.
  delayed=np.pad(a,(int(.028*SR),0))[:len(a)];a=.9*a+.12*delayed
 write(d['output'],a)
 d['duration']=len(a)/SR;d['delay']=.55 if d['id']=='D21' else (.18 if d['id'] not in ['D05','D08','D11','D12','D13'] else .045)
 if d['id']=='D12':d['delay']+=.015
 if d['id']=='D13':d['delay']+=.03
 d['audio_start']=d['start']+d['delay'];d['audio_end']=d['audio_start']+d['duration'];d['overrun']=max(0,d['audio_end']-d['end'])
 print(d['id'],round(d['duration'],3),'window',round(d['window'],3),'overrun',round(d['overrun'],3))
(D/'对白时间表_v012.json').write_text(json.dumps(lines,ensure_ascii=False,indent=2),encoding='utf-8')
