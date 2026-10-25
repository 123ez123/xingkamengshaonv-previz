"""Load-driven revision: increased travel, elastic centering and continuous throttle."""
import physics_motion as base
import ast,math,json,os
OUT=os.path.dirname(os.path.abspath(__file__))
DURATION=29.5
SPRING=54000.; DAMP_LOADED=7200.; DAMP_EMPTY=80000.
LIMIT_DEG=26
old_paths=[[tuple(p) for p in keys] for keys in base.PATHS]
old_paths[0]=[(t,-8.85 if abs(t-21.95)<.001 or abs(t-22.3)<.001 else q) for t,q in old_paths[0]]
def story_time(t): return t/.88 if t<=13.2 else t+1.8
def output_time(t): return t*.88 if t<=15 else t-1.8
def window(t,start,end,ramp=.4):
    return min(1,max(0,(t-start)/ramp))*min(1,max(0,(end-t)/ramp))
def qvalue(i,t):
    st=story_time(t); q=base.curve(old_paths[i],st)
    if i==0:
        env=window(st,2.2,22.5)
        amp=.045 if st>21 else .10
        q+=env*amp*(math.sin(2*math.pi*.95*t)+.28*math.sin(2*math.pi*1.9*t))
    return q
def kin(i,t):
    h=.008; q=qvalue(i,t)
    return q,(qvalue(i,t+h)-qvalue(i,t-h))/(2*h),(qvalue(i,t+h)-2*q+qvalue(i,t-h))/(h*h)
base.kin=kin
base.LANES=[[(output_time(t),y) for t,y in keys] for keys in base.LANES]
base.LIMIT=math.radians(LIMIT_DEG)
base.SPRING=SPRING; base.DAMP_LOADED=DAMP_LOADED; base.DAMP_EMPTY=DAMP_EMPTY
# Reuse only the reviewed numerical integrator, replacing its force law and stop
# restitution. This never runs a scene builder or overwrites scene geometry.
source=open(base.__file__,encoding='utf-8').read()
tree=ast.parse(source); fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='solve')
code=ast.get_source_segment(source,fn)
code=code.replace('launch_q=8.82 if theta>math.radians(2) else 9.6',
                  'launch_q=5.0 if i==0 else (7.2 if i==2 and (theta>math.radians(2) or omega>.2) else (8.82 if theta>math.radians(2) else 9.6))')
code=code.replace('alpha=(gravity-coriolis-engine_reaction-DAMPING*omega)/inertia',
'''spring_torque=SPRING*theta
        soft=max(0,abs(theta)-math.radians(23))
        buffer_torque=math.copysign(1.8e7*soft**3,theta)
        damping=DAMP_LOADED if contacts else DAMP_EMPTY
        engine_pulse=650*math.sin(2*math.pi*1.5*t) if any(i==0 for i,_,_,_ in contacts) else 0
        alpha=(gravity-coriolis-engine_reaction-spring_torque-buffer_torque-damping*omega+engine_pulse)/inertia''')
code=code.replace('if omega<0: omega=0','if omega<0: omega=-.28*omega')
code=code.replace('if omega>0: omega=0','if omega>0: omega=-.28*omega')
code=code.replace('theta=0.; omega=0.; states=', 'theta=0.; omega=0.; states=')
code=code.replace("if step%SUB==0:","if not contacts and abs(theta)<math.radians(.04) and abs(omega)<.0015 and t>25:\n            theta=0.; omega=0.\n        if step%SUB==0:")
exec(compile(code,'<elastic-hinge-solver>','exec'),base.__dict__)
if __name__=='__main__':
    frames=base.solve(duration=DURATION)
    max_angle=max(abs(r['angle']) for r in frames)
    first=next(r['t'] for r in frames if 2 in r['contacts']); last=max(r['t'] for r in frames if 4 in r['contacts'])
    gaps=[r for r in frames if first<r['t']<last and not any(i in r['contacts'] for i in (2,3,4))]
    longest=0; run=0
    for a,b in zip(frames,frames[1:]):
        if b['contacts'] and abs(b['angle']-a['angle'])<.015: run+=1; longest=max(longest,run)
        else: run=0
    flight=[]
    for i in range(4):
        a=[r for r in frames if r['poses'][i]['mode']=='exit_flight']
        flight.append({'car':i+1,'start':a[0]['t'],'end':a[-1]['t'],'duration':a[-1]['t']-a[0]['t'],'max_base_z':max(r['poses'][i]['z'] for r in a)})
    report={'seconds':DURATION,'max_angle_degrees':max_angle,'final_angle':frames[-1]['angle'],'final_angular_speed':frames[-1]['omega'],'convoy_window':[first,last],'convoy_empty_frames':len(gaps),'longest_loaded_nearly_stationary_seconds':longest/24,'flights':flight}
    params={'board_mass_kg':base.MASS_BOARD,'bike_mass_kg':base.MASS_BIKE,'inertia_kg_m2':base.INERTIA_BOARD,'damping_loaded_Nms':DAMP_LOADED,'damping_empty_Nms':DAMP_EMPTY,'limit_degrees':LIMIT_DEG,'spring_Nm_per_rad':SPRING,'step_hz':576,'settling_static_friction_degrees':.04,'speed_mapping':'0—15s compress to 0—13.2s; later riding rhythm unchanged'}
    result={'parameters':params,'frames':frames,'report':report}
    json.dump(result,open(os.path.join(OUT,'动态惊险_求解结果.json'),'w',encoding='utf-8'),ensure_ascii=False)
    print(json.dumps(report))
