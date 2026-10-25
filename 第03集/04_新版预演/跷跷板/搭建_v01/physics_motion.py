"""Offline load-driven hinge solver. No Blender dependency; outputs baked contact/flight poses."""
import math, json, os, ast
HERE=os.path.dirname(os.path.abspath(__file__))
tree=ast.parse(open(os.path.join(HERE,'animate_story_revision.py'),encoding='utf-8').read())
exec(compile(ast.Module(body=[next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='curve')],type_ignores=[]),'<pchip>','exec'))
G=9.81; MASS_BOARD=900.; MASS_BIKE=250.; H=.625
INERTIA_BOARD=MASS_BOARD*(20**2+.15**2)/12
DAMPING=4200.; LIMIT=math.radians(12); FPS=24; SUB=24; DT=1/(FPS*SUB)
DURATION=31
PATHS=[
 [(0,-14),(1,-11.7),(1.8,-8.8),(2.6,-5.6),(3.2,-4.6),(3.5,-4.6),(4.4,-7.2),(5,-7.4),(14,-7.4),(14.7,-7.05),(15.4,-7.05),(15.8,-7.1),(16.5,-8.2),(16.8,-8.2),(18.1,-4.7),(18.35,-4.7),(19.35,-7.9),(20.75,-5.8),(21,-5.8),(21.95,-8.45),(22.3,-8.45),(22.9,-6.6),(23.45,-2),(24.05,3.4),(24.8,9.6),(25.6,14),(27.1,16),(31,16)],
 [(0,-17.2),(3.8,-17.2),(4.6,-14),(5.3,-10.7),(6,-7.4),(7,-2.5),(8,3.0),(9,8.1),(9.4,8.6),(9.8,8.6),(10.2,10.7),(12,20),(13,25),(31,25)],
 [(0,-20.4),(4.45,-20.4),(5.25,-17.2),(5.95,-13.9),(6.65,-10.6),(7.3,-7.3),(8.3,-2.4),(9.3,3.1),(9.8,5.6),(10.1,5.6),(10.7,8.5),(10.9,8.5),(11.35,10.8),(13.4,18.3),(14,22),(31,22)],
 [(0,-23.6),(5.1,-23.6),(5.9,-20.4),(6.6,-17.1),(7.3,-13.8),(7.95,-10.5),(8.6,-7.2),(9.6,-2.3),(10.6,3.2),(11.15,5.4),(11.45,5.4),(12.3,6.2),(15,6.2),(15.4,7.8),(15.9,10.9),(17.2,17.2),(18.2,19),(31,19)]
]
LANES=[[(0,0),(1.8,0),(3,-.48),(22.3,-.48),(23.8,0),(31,0)],
 [(0,0),(4,0),(5.5,.48),(10,.48),(12,2.8),(31,2.8)],
 [(0,0),(5,0),(6.8,.48),(11.6,.48),(13.6,1.7),(31,1.7)],
 [(0,0),(6,0),(8,.48),(16.2,.48),(18.2,.8),(31,.8)]]
def kin(i,t):
    q=curve(PATHS[i],t); h=.01
    v=(curve(PATHS[i],t+h)-curve(PATHS[i],t-h))/(2*h)
    acc=(curve(PATHS[i],t+h)-2*q+curve(PATHS[i],t-h))/(h*h)
    return q,v,acc
def board_z(x,theta): return 2+.075/math.cos(theta)-x*math.tan(theta)
def board_top(q,theta): return q*math.cos(theta)+.075*math.sin(theta),2-q*math.sin(theta)+.075*math.cos(theta)
def solve(paths=None, duration=DURATION):
    theta=0.; omega=0.; states=[{'mode':'bank','z':2.075,'vz':0.,'flight':None,'offset':0.} for _ in range(4)]
    frames=[]; diagnostics=[]
    n=round(duration/DT)
    for step in range(n+1):
        t=step*DT; contacts=[]; poses=[]
        for i,state in enumerate(states):
            q,v,acc=kin(i,t); y=curve(LANES[i],t)
            if state['mode']=='board': q+=state['offset']
            if state['mode']=='bank' and q>-10.2:
                state['mode']='entry_flight'; state['z']=2.075; state['vz']=0
            if state['mode']=='entry_flight':
                if step:
                    state['vz']-=G*DT; state['z']+=state['vz']*DT
                x=q
                if -10<q<9.6 and state['z']<=board_z(x,theta)+.01:
                    # Preserve the world-space landing point, then conserve angular
                    # momentum about the hinge at this inelastic landing.
                    state['offset']=(x-.075*math.sin(theta))/math.cos(theta)-q
                    q+=state['offset']
                    other_I=INERTIA_BOARD+sum(MASS_BIKE*((kin(j,t)[0]+st['offset'])**2+H*H) for j,st in enumerate(states) if j!=i and st['mode']=='board')
                    incoming_L=MASS_BIKE*((state['z']+.55-2)*v-x*state['vz'])
                    omega=(other_I*omega+incoming_L-MASS_BIKE*H*v)/(other_I+MASS_BIKE*(q*q+H*H))
                    state['mode']='board'
            launch_q=8.82 if theta>math.radians(2) else 9.6
            if state['mode']=='board' and q>=launch_q and v>.25:
                state['mode']='exit_flight'
                x,z=board_top(q,theta)
                # Powered takeoff to clear the cliff: arc is ballistic after launch.
                # Increase vertical impulse only if the far deck is above the departing tip.
                clearance=max(0,2.075-z)
                board_vz=-v*math.sin(theta)+(-q*math.cos(theta)-H*math.sin(theta))*omega
                vx=max(1.5,v*math.cos(theta))
                edge_time=max(.08,(10.2-x-1.05)/vx)
                cliff_vz=(2.075+.4-z+.5*G*edge_time**2)/edge_time if z<2.475 else 0
                vz=max(board_vz,math.sqrt(2*G*(clearance+.20)),cliff_vz)
                remaining_I=INERTIA_BOARD+sum(MASS_BIKE*((kin(j,t)[0]+st['offset'])**2+H*H) for j,st in enumerate(states) if j!=i and st['mode']=='board')
                omega+=MASS_BIKE*x*(vz-board_vz)/remaining_I
                state['flight']={'t':t,'x':x,'z':z,'vx':vx,'vz':vz}
            mode=state['mode']
            if mode=='bank': x=q; z=2.075; pitch=0
            elif mode=='entry_flight':
                x=q; z=state['z']; pitch=-math.atan2(state['vz'],max(1,v))*.55
            elif mode=='board':
                x,z=board_top(q,theta); pitch=theta
                # Base of block lies on the board, using local longitudinal coordinate q.
                contacts.append((i,q,v,acc))
            elif mode=='exit_flight':
                flight=state['flight']; dt=t-flight['t']; x=flight['x']+flight['vx']*dt
                z=flight['z']+flight['vz']*dt-.5*G*dt*dt
                dz=flight['vz']-G*dt; pitch=-math.atan2(dz,flight['vx'])*.45
                road_contact=min((z-math.sin(pitch)*u for u in (-1.05,1.05) if x+math.cos(pitch)*u>=10.2),default=100)
                if x>=10.2 and road_contact<=2.075 and dz<0:
                    state['mode']='exit_bank'; state['land']={'t':t,'x':x,'q':q}
                    z=2.075; pitch=0
            else:
                landing=state['land']; x=landing['x']+q-landing['q']; z=2.075; pitch=0
            poses.append({'x':x,'y':y,'z':z+.008,'pitch':pitch,'mode':state['mode'],'q':q})
        inertia=INERTIA_BOARD+sum(MASS_BIKE*(q*q+H*H) for _,q,_,_ in contacts)
        gravity=sum(MASS_BIKE*G*(q*math.cos(theta)+H*math.sin(theta)) for _,q,_,_ in contacts)
        coriolis=2*sum(MASS_BIKE*q*v for _,q,v,_ in contacts)*omega
        engine_reaction=sum(MASS_BIKE*H*acc for _,q,_,acc in contacts)
        alpha=(gravity-coriolis-engine_reaction-DAMPING*omega)/inertia
        if step%SUB==0:
            frames.append({'t':t,'angle':math.degrees(theta),'omega':omega,'alpha':alpha,'gravity_torque':gravity,'contacts':[i+1 for i,_,_,_ in contacts],'poses':poses})
        # Semi-implicit Euler, 576 Hz. Mechanical stops absorb angular velocity,
        # without applying any spring toward level.
        omega+=alpha*DT; theta+=omega*DT
        if theta < -LIMIT:
            theta=-LIMIT
            if omega<0: omega=0
        if theta > LIMIT:
            theta=LIMIT
            if omega>0: omega=0
    return frames
def red_reproduction():
    old=json.load(open(os.path.join(HERE,'物理修订_当前计划.json'),encoding='utf-8'))
    bad=[]
    for f in range(1,round(old['duration']*24)+1):
        t=(f-1)/24; q=[curve(k,t) for k in old['paths']]
        on=[i for i,x in enumerate(q) if abs(x)<9.5]
        if on==[0] and q[0]<-2 and abs(curve(old['angles'],t))<.5:
            bad.append({'time':round(t,3),'car1_x':round(q[0],3),'angle':round(curve(old['angles'],t),3),'unopposed_torque_Nm':round(MASS_BIKE*G*q[0])})
    return {'baseline_bad_frames':len(bad),'example':bad[0] if bad else None}
def report(frames):
    alone=[f for f in frames if f['contacts']==[1] and f['poses'][0]['q']<0]
    # No sustained horizontal hold under unopposed load. A transient crossing of
    # horizontal remains possible due to inertia, and is not a violation.
    false_level=[f for f in alone if abs(f['angle'])<.5 and abs(f['omega'])<.01 and f['t']>2]
    gaps=[f for f in frames if 7.5<f['t']<14 and not any(i in f['contacts'] for i in (2,3,4))]
    return {'old_regression':red_reproduction(),'new_false_level_frames':len(false_level),'convoy_contact_gaps':len(gaps),'angle_range':[min(f['angle'] for f in frames),max(f['angle'] for f in frames)],'seconds':frames[-1]['t'],'samples':[{k:f[k] for k in ('t','angle','gravity_torque','contacts')} for f in frames[::24]]}
if __name__=='__main__':
    result=solve(); r=report(result)
    json.dump({'parameters':{'board_mass_kg':MASS_BOARD,'bike_mass_kg':MASS_BIKE,'inertia_kg_m2':INERTIA_BOARD,'damping_Nms':DAMPING,'limit_degrees':12,'step_hz':576,'restoring_spring':0},'frames':result,'paths':PATHS,'lanes':LANES,'report':r},open(os.path.join(HERE,'物理求解结果.json'),'w',encoding='utf-8'),ensure_ascii=False)
    print(json.dumps(r,ensure_ascii=True))
