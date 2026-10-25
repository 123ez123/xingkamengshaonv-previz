import bpy,math,json,os
from mathutils import Vector
out=os.path.dirname(bpy.data.filepath);s=bpy.context.scene
def curves(action):return [fc for layer in action.layers for strip in layer.strips for bag in strip.channelbags for fc in bag.fcurves]
cams=sorted([o for o in s.objects if o.type=='CAMERA'],key=lambda o:o.name)
god=cams[0];downreaction=cams[11];lava=cams[12];returnreaction=cams[13]
shots=[]
for i,c in enumerate(cams):
    start,end=map(int,c['帧段'].split('—'))
    shots.append(dict(shot=i+1,camera=c.name,start=start,end=end,time_start=(start-1)/24,time_end=end/24,lens=c.data.lens,viewpoint=c.get('视角','1号'),content=c['内容']))
mapping=[(4.5,0),(5.7,1.2),(7.7,3.2),(9.1,4.6),(11.8,7.3),(14.3,9.8),(15.6,10.8),(17.8,12),(20,13.2),(21.1,14.3),(21.6,14.8),(23.6,15.2),(24.1,15.7),(25.95,17.55),(28.45,19.45),(30.15,20.5),(31.3,21.65),(32.11,22.46),(32.8166666667,23.1666666667),(35.6,25.3),(40.8,29.5)]
count=0
source=open(os.path.join(out,'expand_pacing_orbit_live.py'),encoding='utf-8').read()
exec(source[source.index('floor=bpy.data.objects'):])
