from pathlib import Path
import json,wave,math
import numpy as np
R=Path(__file__).resolve().parents[1];D=R/'02_资产/声音/v012';SR=48000;rng=np.random.default_rng(3012)
shots=json.loads((R/'00_项目交接/镜头清单_v011.json').read_text(encoding='utf-8'));by={s['镜号']:s for s in shots};lines=json.loads((D/'对白时间表_v012.json').read_text(encoding='utf-8'));maps=json.loads((R/'05_内部审核/v010_时间重排.json').read_text(encoding='utf-8'))['maps'];events=[]
def mapped(scene,t):
 x=t*24+1;k=maps[scene]
 for (a,b),(aa,bb) in zip(k,k[1:]):
  if x<=aa:return (b+(x-a)*(bb-b)/(aa-a)-1)/24
 return (k[-1][1]-1)/24
def write(p,a):
 with wave.open(str(p),'wb') as w:w.setnchannels(1 if a.ndim==1 else a.shape[1]);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(a,-.99,.99)*32767).astype('<i2').tobytes())
def read(p):
 with wave.open(str(p),'rb') as w:return np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(np.float32)/32768
def noise(sec):return rng.normal(0,1,round(sec*SR)).astype(np.float32)
def fx(kind,sec,pitch=1):
 t=np.arange(round(sec*SR),dtype=np.float32)/SR;n=noise(sec);env=(1-np.exp(-t*90))*np.exp(-t*(5 if kind=='swell' else 9)/max(sec,.1))
 if kind=='impact':a=(np.sin(2*np.pi*(75*t-18*t*t))*.65+n*.25)*np.exp(-t*8)+np.sin(2*np.pi*360*t)*np.exp(-t*22)*.15
 elif kind=='whoosh':a=np.convolve(n,np.ones(11)/11,'same')*np.sin(np.pi*np.minimum(t/sec,1))**1.5
 elif kind=='metal':a=sum(np.sin(2*np.pi*f*t)*np.exp(-t*d) for f,d in [(1120,13),(1724,15),(2586,19)])/3
 elif kind=='chirp':
  phase=2*np.pi*pitch*(850*t+420*np.sin(np.pi*t/sec)*t);a=(np.sin(phase)+.25*np.sin(2*phase))*np.sin(np.pi*t/sec)**2*.4
 elif kind=='chime':a=sum(np.sin(2*np.pi*f*pitch*t)*np.exp(-t*(1.8+i*.7)) for i,f in enumerate([523.25,659.25,783.99,1046.5]))/4
 elif kind=='foot':a=np.convolve(n,np.ones(31)/31,'same')*np.exp(-t*55)+.15*np.sin(2*np.pi*100*t)*np.exp(-t*65)
 else:a=np.convolve(n,np.ones(41)/41,'same')*np.sin(np.pi*t/sec)**2
 fade=min(int(.01*SR),len(a)//4);a[:fade]*=np.linspace(0,1,fade);a[-fade:]*=np.linspace(1,0,fade);return a.astype(np.float32)
mixes=[];info=[]
for scene,total in [('30-1_精灵世界',812),('30-2_操场夜',2854)]:
 n=total*2000;dur=total/24;speech=np.zeros((n,2),np.float32);sfx=np.zeros_like(speech);atmo=np.zeros_like(speech);music=np.zeros_like(speech);duck=np.ones(n,np.float32)
 def add(arr,a,start,gain=1,pan=0,label=None):
  j=round(start*SR);length=min(len(a),n-j)
  if j<0 or length<=0:return
  a=a[:length]*gain;arr[j:j+length,0]+=a*math.sqrt((1-pan)/2);arr[j:j+length,1]+=a*math.sqrt((1+pan)/2)
  if label:events.append({'scene':scene,'time':start,'frame':round(start*24)+1,'duration':length/SR,'cue':label,'kind':'自制临时音效/旋律'})
 for d in lines:
  if d['scene']!=scene:continue
  pan={'桃子':-.1,'欧阳雪':0,'严诺一':.1,'精灵A':-.15,'精灵B':.15}.get(d['role'],0)
  add(speech,read(d['output']),d['audio_start'],pan=pan)
  a=round(d['audio_start']*SR);b=min(n,round(d['audio_end']*SR));duck[a:b]=.4
 wind=np.convolve(noise(dur),np.ones(301)/301,'same')*.018
 add(atmo,wind,0,1)
 if scene.startswith('30-1'):
  for t in [1,6,12.7,19.8]:add(atmo,fx('chirp',.25,2.8),t,.018,(-1 if int(t)%2 else 1)*.5)
  # Original wordless melody used solely to mark the off-screen song position.
  notes=[(329.63,.8),(392,.8),(440,1.2),(392,.8),(349.23,.8),(329.63,1.2),(293.66,.8),(329.63,1.2)]
  cursor=1.35
  while cursor<24.5:
   for f,length in notes:
    if cursor>24.5:break
    t=np.arange(round(length*SR),dtype=np.float32)/SR;phase=2*np.pi*f*t+.02*np.sin(2*np.pi*5*t);v=sum(np.sin(h*phase)/h**1.8 for h in range(1,9));v*=np.sin(np.pi*t/length)**.6
    add(music,v,cursor,.025,-.15);cursor+=length
  for old in [32,34.5,38,40.2]:add(sfx,fx('chime',1.5),mapped(scene,old),.12,0,'祝福汇聚或绿光引导')
 else:
  t=np.arange(n,dtype=np.float32)/SR;crickets=(np.sin(2*np.pi*4200*t)+.35*np.sin(2*np.pi*5100*t))*(np.maximum(0,np.sin(2*np.pi*2.8*t))**10)*.0018;add(atmo,crickets,0)
  for old in [6.7,16.6,57.5]:add(sfx,fx('whoosh',.24),mapped(scene,old),.28,0,'黑雾冲撞释放')
  for old in [7.25,17.1,58]:add(sfx,fx('impact',.5),mapped(scene,old),.35,0,'黑雾撞盾/顶住')
  add(sfx,fx('whoosh',.45),mapped(scene,12),.13,.45,'散雾绕出侧翼')
  for side in [-1,1]:add(sfx,fx('whoosh',.48),mapped(scene,20.6)+side*.03,.13,side*.8,'双柱从左右绕入')
  for code in ['02_12','02_13','02_14']:add(sfx,fx('chime',1.3),(by[code]['起帧']-1)/24,.13,0,'天光、手链或祝福')
  for j,code in enumerate(['02_22','02_23','02_24','02_25','02_26']):
   a=(by[code]['起帧']-1)/24+.06;add(sfx,fx('metal' if code=='02_24' else 'chime',.4,1+j*.12),a,.16,(-.5+j*.25),'金光技能接力')
  release=next(d['audio_end'] for d in lines if d['id']=='D15');add(sfx,fx('whoosh',.5),release-.06,.25,0,'净化最后一句释放');add(sfx,fx('chime',1.25),release+.2,.15,0,'净化消散尾音')
  for t in np.arange((by['02_30']['起帧']-1)/24+.2,(by['02_30']['止帧'])/24-.35,.56):add(sfx,fx('foot',.16),float(t),.13,0,'桃子走近脚步')
  for t in np.arange((by['02_37']['起帧']-1)/24+.35,(by['02_37']['止帧'])/24-.2,.58):add(sfx,fx('foot',.16),float(t),.11,.2,'师父走向出口脚步')
  for t in [(by['02_30']['止帧']-10)/24,(by['02_32']['起帧']+10)/24]:add(sfx,fx('metal',.28),t,.055,0,'呈上手链轻响')
  petcue=(by['02_18']['起帧']-1)/24
  for j in range(3):
   add(sfx,fx('chirp',.22,.92+j*.16),petcue+.09+j*.18,.2,-.5+j*.5,'三宠祝福后回应')
   add(sfx,fx('whoosh',.2),mapped(scene,160.15)+j*.035,.055,-.5+j*.5,'各自扑向主人')
   add(sfx,fx('chirp',.35,.72+j*.12),mapped(scene,159.8)+j*.06,.11,-.5+j*.5,'三宠喜极而泣提示')
   add(sfx,fx('foot',.16),mapped(scene,160.7)+j*.02,.055,-.5+j*.5,'怀中接触轻响')
 # Dialogue stays in front of effects and motif, avoiding busy texture under speech.
 sfx*=duck[:,None]*.7+.3;music*=duck[:,None]
 fade=min(int(.1*SR),n//4)
 for arr in [atmo,music]:arr[:fade]*=np.linspace(0,1,fade)[:,None];arr[-fade:]*=np.linspace(1,0,fade)[:,None]
 stemfiles={}
 for label,arr in [('对白',speech),('动作音效',sfx),('环境',atmo),('无词旋律提示',music)]:
  if not np.any(arr):continue
  p=D/f'{scene}_{label}.wav';write(p,arr);stemfiles[label]=str(p)
 mix=speech+sfx+atmo+music;peak=float(np.max(np.abs(mix)));gain=min(1,.89/max(peak,.001));mix*=gain
 write(D/f'{scene}_临时混音.wav',mix);mixes.append(mix);info.append({'scene':scene,'duration':dur,'frames':total,'stems':stemfiles,'peak_dbfs':20*math.log10(max(float(np.max(np.abs(mix))),1e-9)),'master_gain':gain})
write(D/'E30_v012_全段临时混音.wav',np.concatenate(mixes));(D/'声音场景清单.json').write_text(json.dumps(info,ensure_ascii=False,indent=2),encoding='utf-8');(D/'动作声音事件表.json').write_text(json.dumps(events,ensure_ascii=False,indent=2),encoding='utf-8');print('MIXED',info)
