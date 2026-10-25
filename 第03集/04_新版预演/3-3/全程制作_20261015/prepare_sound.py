from pathlib import Path
import json,wave,math,numpy as np
P=Path(__file__).resolve().parent;rate=22050
rows=json.loads((P/'对白时间表.json').read_text(encoding='utf-8'));shots=json.loads((P/'镜头表.json').read_text(encoding='utf-8'));R={r['id']:r for r in shots};N=shots[-1]['end']
def load(p):
    with wave.open(str(p)) as w:
        assert w.getframerate()==rate and w.getnchannels()==1 and w.getsampwidth()==2
        return np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').astype(float)/32768
def save(name,a):
    with wave.open(str(P/'声音'/name),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(rate);w.writeframes((np.clip(a,-1,1)*32767).astype('<i2').tobytes())
for c in rows:
    if c['subjective']:
        a=load(P/'声音'/c['file']);a=np.convolve(a,np.ones(3)/3,mode='same');delay=int(.16*rate);out=np.zeros(len(a)+delay);out[:len(a)]+=a*.9;out[delay:]+=a*.16
        c['original_file']=c['file'];c['file']='H%03d_主观误听.wav'%c['id'];save(c['file'],out)
    c['type']='主观误听' if c['subjective'] else '心声' if c['internal'] else '临时对白'
fx=[];rng=np.random.default_rng(33)
def effect(name,duration,kind):
    t=np.arange(round(rate*duration))/rate;noise=rng.normal(0,1,len(t));env=np.sin(np.pi*np.minimum(1,t/duration))**2
    if kind=='whoosh':a=np.convolve(noise,np.ones(7)/7,mode='same')*env*.23
    elif kind=='bell':a=(np.sin(2*np.pi*610*t)*.3+np.sin(2*np.pi*911*t)*.13+np.sin(2*np.pi*1413*t)*.05)*np.exp(-t*15)
    elif kind=='step':a=(noise*.1+np.sin(2*np.pi*95*t)*.25)*np.exp(-t*45)
    elif kind=='impact':a=(noise*.13+np.sin(2*np.pi*120*t)*.28)*np.exp(-t*25)
    elif kind=='pet':a=np.sin(2*np.pi*(650*t+100*t*t))*env*.15
    else:a=np.sin(2*np.pi*260*t)*env*.15
    file='FX_'+name+'.wav';save(file,a);return file
files={k:effect(k,d,k) for k,d in [('whoosh',.21),('bell',.38),('step',.15),('impact',.22),('pet',.40),('soft',.32)]}
def put(name,frame,kind,volume):fx.append(dict(id='FX%02d'%len(fx),speaker=name,text='',file=files[kind],start_frame=frame,volume=volume,type='临时效果'))
for i in [5,6]:put('铃罩落地',R[i]['end']-2,'bell',.30)
for i in [9,15]:
    for f in range(R[i]['start'],R[i]['end'],5):put('铜铃碰撞音波',f,'bell',.18)
for i in [16,23,49]:
    for f in range(R[i]['start']+4,R[i]['end'],7):put('急促脚步',f,'step',.27)
for i in [30,31,32,33,36,37,38,40,46,47,50,51]:put('球茎掠过',R[i]['start'],'whoosh',.35)
for i in [36,37,38]:put('身体命中节奏',R[i]['start']+5,'impact',.36)
for i in [33,47]:put('紫珞焦急拟声占位',R[i]['start']+2,'pet',.30)
put('短闪变身',R[39]['end']-8,'soft',.30);put('拥抱接触',R[53]['start']+4,'soft',.12)
allrows=rows+fx;mix=np.zeros(round(N/24*rate))
for r in allrows:
    a=load(P/'声音'/r['file']);r['duration_seconds']=len(a)/rate;start=round((r['start_frame']-1)/24*rate);end=min(len(mix),start+len(a));mix[start:end]+=a[:end-start]*r['volume']
peak=float(np.max(np.abs(mix)));scale=min(1,.94/max(peak,1e-6));mix*=scale
save('3-3_内部带声混音.wav',mix)
(P/'声音总表.json').write_text(json.dumps(allrows,ensure_ascii=False,indent=2),encoding='utf-8')
(P/'音频核验.json').write_text(json.dumps(dict(rate=rate,frames=N,seconds=N/24,tracks=len(allrows),dialogue=47,effects=len(fx),peak_before=peak,mix_gain=scale,peak_after=float(np.max(np.abs(mix))),temporary=True),ensure_ascii=False,indent=2),encoding='utf-8')
print('Prepared',len(allrows),'tracks; peak',float(np.max(np.abs(mix))))
