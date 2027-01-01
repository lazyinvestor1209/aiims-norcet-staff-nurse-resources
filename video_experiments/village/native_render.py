import bpy,time,os,math
from mathutils import Vector
s=bpy.context.scene;c=s.camera
out=os.environ['FRAME_DIR'];os.makedirs(out,exist_ok=True)
first=int(os.environ['FIRST_FRAME']);last=int(os.environ['LAST_FRAME']);assert 0<=first<=last<120
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=24;s.cycles.use_adaptive_sampling=False;s.cycles.use_denoising=(os.environ['RENDER_BACKEND']=='official-oidn')
if s.cycles.use_denoising:
 s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.denoising_input_passes='RGB_ALBEDO_NORMAL'
s.cycles.max_bounces=3;s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=2
s.cycles.use_animated_seed=False
s.render.use_persistent_data=True;s.render.threads_mode='FIXED';s.render.threads=min(4,os.cpu_count() or 1);s.render.resolution_x=1280;s.render.resolution_y=720;s.render.resolution_percentage=100
s.render.image_settings.color_mode='RGB';s.render.image_settings.file_format='PNG';s.render.image_settings.compression=12
s.view_settings.exposure=.40
# 5 second edit from genuine animation poses. 24 real render frames/second. No optical flow/frame duplication.
times=[1.5+k/24 for k in range(42)]+[4.125+k/24 for k in range(42)]+[7.25+k/24 for k in range(36)]
start=time.monotonic()
for k in range(first,last+1):
 t=times[k]
 p=os.path.join(out,f'sharp_{k:03d}.png')
 assert not os.path.exists(p), 'fresh render required'
 f=1+t*12; s.frame_set(int(f),subframe=f-int(f))
 if 3.6<=t<7.2:
  dt=t-3.6;c.location=(2.0,3.85+dt*.41,1.85);target=(0,1.9+min(dt,1.2)*.85,1.13)
  c.rotation_euler=(Vector(target)-c.location).to_track_quat('-Z','Y').to_euler();c.data.lens=26
 elif t>=7.2:
  q=max(0,min(1,(t-7.95)/.80));q=q*q*(3-2*q)
  c.location=(.82-.17*q,4.0+1.08*q,2.30-.55*q);target=Vector((0,5.43+1.06*q,2.40-2.35*q))
  c.rotation_euler=(target-c.location).to_track_quat('-Z','Y').to_euler();c.data.lens=41-9*q
 s.render.filepath=p;bpy.ops.render.render(write_still=True)
 print(f'NATIVE FRAME {k+1}/120 elapsed={time.monotonic()-start:.2f}',flush=True)
print('RENDER_COMPLETE',time.monotonic()-start,flush=True)
