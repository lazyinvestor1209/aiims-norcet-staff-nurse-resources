import bpy, math, random, os, time
from mathutils import Vector
from math import sin,cos,pi
random.seed(27)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
for m in bpy.data.materials: bpy.data.materials.remove(m)
scene=bpy.context.scene
D=os.path.dirname(__file__)
def mat(name,col,rough=.8,metal=0,noise=False,scale=12,emit=0):
 m=bpy.data.materials.new(name);m.diffuse_color=(*col,1);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*col,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
 if emit: p.inputs['Emission Color'].default_value=(*col,1);p.inputs['Emission Strength'].default_value=emit
 if noise:
  n=m.node_tree.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=3
  r=m.node_tree.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.15;r.color_ramp.elements[0].color=tuple(v*.48 for v in col)+(1,);r.color_ramp.elements[1].position=.85;r.color_ramp.elements[1].color=tuple(min(1,v*1.45) for v in col)+(1,)
  b=m.node_tree.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=.36;b.inputs['Distance'].default_value=.055
  m.node_tree.links.new(n.outputs['Fac'],r.inputs[0]);m.node_tree.links.new(r.outputs[0],p.inputs['Base Color']);m.node_tree.links.new(n.outputs['Fac'],b.inputs['Height']);m.node_tree.links.new(b.outputs[0],p.inputs['Normal'])
 return m
mud=mat('Wet earth',(.21,.12,.085),.88,noise=True,scale=20);walkmat=mat('Moonlit dirt road',(.32,.225,.15),.8,noise=True,scale=30)
plaster=mat('Weathered mustard plaster',(.47,.29,.16),.95,noise=True,scale=9);plaster2=mat('Lime plaster',(.40,.42,.41),.95,noise=True,scale=10)
bricks=mat('Weathered terracotta',(.31,.12,.07),.87,noise=True)
roof=mat('Slate terracotta roof',(.22,.09,.055),.87,noise=True)
wood=mat('Dark teak',(.14,.072,.039),.86,noise=True,scale=25)
metal=mat('Old iron',(.12,.13,.13),.39,.65,True,30)
brass=mat('Aged brass',(.56,.32,.08),.27,.75,True,20)
leaf=mat('Tree canopy',(.065,.13,.082),.85,noise=True)
leaf2=mat('Tree canopy muted',(.09,.16,.10),.80)
bark=mat('Rough bark',(.17,.11,.065),1,noise=True,scale=15)
skin=mat('Warm brown skin',(.51,.25,.12),.58);hair=mat('Dark hair',(.032,.023,.017),.9);shirt=mat('Cotton kurta',(.54,.46,.27),.86,noise=True,scale=100);cloth=mat('Deep teal trousers',(.055,.15,.16),.87);scarf=mat('Rust cotton scarf',(.45,.07,.06),.85)
sole=mat('Leather sandals',(.10,.058,.035),.79);white=mat('Eye whites',(.78,.73,.62),.35);iris=mat('Brown eyes',(.043,.02,.013),.29);mouth=mat('Mouth',(.19,.075,.049),.59)
glow=mat('Lantern amber',(.95,.54,.11),.19,emit=5);windowglow=mat('Warm indoor light',(.76,.44,.15),.32,emit=.8)
water=mat('Rain puddle',(.09,.16,.19),.16,.35)
dark=mat('Wet footprint',(.095,.058,.045),.65)
def bind(o,m,p=None):
 if m:o.data.materials.append(m)
 if p:o.parent=p
 return o
def cube(n,loc,scale,m,bev=0,p=None,rot=None):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=n;o.dimensions=scale;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 if rot:o.rotation_euler=rot
 if bev:mod=o.modifiers.new('Rounded edges','BEVEL');mod.width=bev;mod.segments=2;mod=o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
 return bind(o,m,p)
def sph(n,loc,scale,m,p=None,segments=16,rings=10):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=segments,ring_count=rings,location=loc);o=bpy.context.object;o.name=n;o.scale=scale
 for f in o.data.polygons:f.use_smooth=True
 return bind(o,m,p)
def cyl(n,loc,r,depth,m,p=None,vertices=16,r2=None):
 if r2 is None:bpy.ops.mesh.primitive_cylinder_add(vertices=vertices,radius=r,depth=depth,location=loc)
 else:bpy.ops.mesh.primitive_cone_add(vertices=vertices,radius1=r,radius2=r2,depth=depth,location=loc)
 o=bpy.context.object;o.name=n
 for f in o.data.polygons:f.use_smooth=True
 return bind(o,m,p)
def tube(n,a,b,r,m,p=None,r2=None,vertices=12):
 a,b=Vector(a),Vector(b);o=cyl(n,(a+b)/2,r,(b-a).length,m,p,vertices,r2);o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();return o
def empty(n,loc,p=None):
 o=bpy.data.objects.new(n,None);bpy.context.collection.objects.link(o);o.parent=p;o.location=loc;return o
def mesh(n,verts,faces,m,p=None):
 d=bpy.data.meshes.new(n);d.from_pydata(verts,[],faces);d.update();o=bpy.data.objects.new(n,d);bpy.context.collection.objects.link(o);return bind(o,m,p)
def light(n,loc,color,energy,radius,kind='POINT',p=None):
 d=bpy.data.lights.new(n,kind);d.color=color;d.energy=energy
 if kind=='POINT':d.shadow_soft_size=radius
 if kind=='AREA':d.shape='DISK';d.size=radius
 o=bpy.data.objects.new(n,d);bpy.context.collection.objects.link(o);o.parent=p;o.location=loc;return o
def look(o,pt):o.rotation_euler=(Vector(pt)-o.location).to_track_quat('-Z','Y').to_euler()
def key(o,f,attr): o.keyframe_insert(data_path=attr,frame=f)
# Earth roadway
cube('Earth', (0,7,-.15),(33,32,.3),mud)
cube('Road',(0,4,.013),(4.5,23,.03),walkmat,.02)
for i in range(35):
 x=random.choice([-1,1])*random.uniform(2.25,4.1);y=random.uniform(-4,15)
 sph('Gravel',(x,y,.02),(random.uniform(.04,.16),random.uniform(.04,.13),random.uniform(.02,.055)),bricks,segments=8,rings=5)
for x,y,s in [(-1.22,.6,.7),(.9,3.2,.6),(-.8,5.5,.5),(1.1,6.8,.4)]:
 sph('Shallow puddle',(x,y,.042),(s,s*.45,.008),water,segments=24,rings=8)
# houses
def house(cx,cy,wall,side):
 # front wall at x toward road
 width,depth,z=3.8,3.7,2.5
 cube('Earthen house',(cx,cy,z/2),(width,depth,z),wall,.05)
 # roof ridge along Y
 vs=[(cx-width*.55,cy-depth*.55,z),(cx+width*.55,cy-depth*.55,z),(cx,cy-depth*.55,z+1.1),(cx-width*.55,cy+depth*.55,z),(cx+width*.55,cy+depth*.55,z),(cx,cy+depth*.55,z+1.1)]
 mesh('Triangular gables',vs,[(0,1,2),(3,5,4),(0,3,5,2),(1,2,5,4)],roof)
 for sign in [-1,1]:
  for i in range(12):
   yy=cy-depth*.53+i*(depth*1.06/11)
   tube('Roof tile ridges',(cx,yy,z+1.13),(cx+sign*width*.56,yy,z+.025),.055,bricks,vertices=8)
 # door on visible side, relative road
 x=cx+side*(width/2+.035)
 cube('Carved door frame',(x,cy-.65,.96),(.13,.91,1.92),wood,.04)
 cube('Door board',(x+side*.071,cy-.65,.98),(.07,.73,1.77),wood,.01)
 for dy in [-.24,0,.24]:cube('Door slats',(x+side*.119,cy-.65+dy,.98),(.02,.025,1.7),bricks)
 # window
 cube('Window recess',(x,cy+.65,1.40),(.14,.86,.75),wood,.02)
 cube('Window light',(x+side*.075,cy+.65,1.4),(.025,.71,.6),windowglow)
 for dy in [-.22,.0,.22]:cube('Window timber bars',(x+side*.105,cy+.65+dy,1.4),(.04,.045,.65),wood)
 cube('Window upper frame',(x+side*.11,cy+.65,1.4),(.055,.82,.05),wood)
 cube('Stone front step',(x+side*.2,cy-.65,.075),(.72,1.28,.15),bricks,.025)
 light('House glow',(x+side*.30,cy+.65,1.4),(1,.62,.23),24,.42)
 # base line exposed bricks
 for j in range(5):
  cube('Plinth stone',(x+side*.027,cy-depth*.45+j*depth*.21,.16),(.14,.63,.25),bricks,.025)
for x,y,m in [(-4.30,1.35,plaster),(4.5,3.1,plaster2),(-4.5,7.0,plaster2),(4.60,9,plaster)]:
 house(x,y,m,1 if x<0 else -1)
# pots, low fencing, hay bundle
for x,y in [(-2.15,-.25),(-2.36,.52),(2.5,2.4),(2.7,4.8),(-2.45,6.5)]:
 s=random.uniform(.20,.31)
 sph('Earthen pot body',(x,y,s*.72),(s,s,s*.79),bricks,segments=20,rings=12)
 cyl('Earthen pot lip',(x,y,s*1.50),s*.60,s*.2,bricks,vertices=20)
 cyl('Dark pot opening',(x,y,s*1.62),s*.48,.015,wood,vertices=20)
for i in range(8):
 y=7.8+i*.62;cube('Bamboo fence post',(-2.11,y,.48),(.09,.09,.96),wood,.012)
for z in [.3,.67]:tube('Fence slat',(-2.11,7.7,z),(-2.11,12.5,z),.036,wood)
# vegetation trees
def tree(x,y,r=.40,h=4.8):
 tube('Tree trunk',(x,y,0),(x+.15,y+.03,h*.70),r,bark,r2=r*.55,vertices=12)
 for j in range(8):
  a=2*pi*j/8; reach=random.uniform(1,2);start=(x+.08,y,h*.42+random.uniform(-.3,.3));end=(x+cos(a)*reach,y+sin(a)*reach,h*.77+random.uniform(-.5,.5))
  tube('Branch',start,end,r*.43,bark,r2=.075)
  for k in range(2):
   v=(end[0]+random.uniform(-.45,.45),end[1]+random.uniform(-.5,.5),end[2]+random.uniform(.1,.6))
   sph('Foliage',v,(.95,1.04,.71),random.choice([leaf,leaf2]),segments=14,rings=8)
tree(3.3,6.0,.43,5.3);tree(-4.3,-2.4,.35,4.4);tree(-3.4,13,.45,5.4)
# grass clumps along road, triangular polygon batches
verts=[];faces=[]
for i in range(320):
 x=random.choice([-1,1])*random.uniform(2.3,3.8);y=random.uniform(-4,15)
 for k in range(4):
  j=len(verts);r=random.uniform(.03,.09);dx=random.uniform(-.13,.13);dy=random.uniform(-.13,.13);h=random.uniform(.1,.32)
  verts += [(x+dx-r,y+dy,.01),(x+dx+r,y+dy,.01),(x+dx+random.uniform(-.08,.08),y+dy+.04,h)]
  faces.append((j,j+1,j+2))
mesh('Grass clumps',verts,faces,leaf)
# gate at Y=5.4
for x in [-1.62,1.62]:
 cube('Weathered gate pillar',(x,5.5,1.35),(.40,.43,2.7),plaster2,.045)
 cube('Gate capital',(x,5.5,2.78),(.57,.56,.14),plaster2,.03)
 for z in [.2,.35,2.52]:cube('Gate masonry band',(x,5.5,z),(.43,.45,.08),bricks,.015)
cube('Gate lintel',(0,5.5,2.82),(3.6,.29,.24),wood,.035)
# actual bell suspended from pivot
bellpivot=empty('Bell pivot',(0,5.43,2.67))
tube('Suspension cord',(0,0,.0),(0,0,-.12),.018,metal,bellpivot)
cyl('Bell shell',(0,0,-.25),.16,.27,brass,bellpivot,r2=.088,vertices=32)
cyl('Bell flared rim',(0,0,-.385),.19,.065,brass,bellpivot,r2=.15,vertices=32)
sph('Clapper',(0,0,-.42),(.046,.046,.05),metal,bellpivot)
light('Gate cold light',(0,5.7,3.0),(.21,.40,.78),18,.36)
# footprints appearing behind gate; two bent ovals + toes, damp shine
prints=[]
for i in range(4):
 x=(-.22 if i%2==0 else .20)+.15;y=5.88+i*.46
 o=sph('Wet footprint heel',(x,y,.042),(.105,.155,.006),dark,segments=16,rings=6);prints.append(o)
 o=sph('Wet footprint fore',(x,y+.17,.043),(.135,.16,.006),dark,segments=16,rings=6);prints.append(o)
 for j in range(4):
  o=sph('Wet footprint toe',(x-.075+j*.048,y+.32-j*.012,.044),(.029,.049,.004),dark,segments=10,rings=5);prints.append(o)
# character proportions 1.80m, original stylized adult
char=empty('Traveler root',(0,-1.20,0))
torso=empty('Torso', (0,0,1.06),char)
# body: smooth tapered kurta mesh, rings
ringzs=[(-.13,.21,.13),(.00,.235,.145),(.25,.255,.145),(.39,.24,.13),(.46,.16,.115)]
vs=[];fs=[];N=20
for z,rx,ry in ringzs:
 for j in range(N): a=2*pi*j/N;vs.append((rx*cos(a),ry*sin(a),z))
for i in range(len(ringzs)-1):
 for j in range(N):fs.append((i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j))
fs += [tuple(range(N-1,-1,-1)),tuple((len(ringzs)-1)*N+j for j in range(N))]
o=mesh('Kurta torso',vs,fs,shirt,torso)
for f in o.data.polygons:f.use_smooth=True
# neck/head, facing +Y
cyl('Neck',(0,0,.51),.073,.15,skin,torso)
head=empty('Head', (0,0,.69),torso)
sph('Head sculpt',(0,0,0),(.142,.118,.177),skin,head,segments=32,rings=20)
sph('Jaw',(0,.03,-.085),(.108,.095,.09),skin,head,segments=24,rings=16)
# hair cap and swept sides
sph('Hair crown',(0,-.022,.100),(.148,.122,.091),hair,head,segments=24,rings=16)
sph('Hair rear',(0,-.075,.02),(.143,.075,.14),hair,head,segments=20,rings=12)
for k in range(4):
 x=-.087+k*.052
 ob=sph('Swept hair lock',(x,.022,.15),(.053,.115,.046),hair,head,segments=16,rings=10);ob.rotation_euler[1]=-.20
for sign in [-1,1]:
 sph('Ear',(sign*.139,0,-.018),(.035,.039,.065),skin,head)
 sph('Eye white',(sign*.055,.105,.012),(.030,.014,.017),white,head)
 sph('Eye pupil',(sign*.053,.118,.013),(.013,.006,.012),iris,head)
 o=sph('Eyebrow',(sign*.055,.105,.046),(.038,.013,.009),hair,head);o.rotation_euler[1]=-sign*.12
sph('Nose bridge',(0,.112,-.006),(.025,.024,.039),skin,head)
sph('Nose tip',(0,.135,-.021),(.029,.029,.019),skin,head)
for sign in [-1,1]:sph('Nostril',(sign*.016,.142,-.032),(.007,.006,.006),mouth,head)
sph('Lower lip',(0,.106,-.077),(.040,.010,.012),mouth,head)
# moustache & facial shadow
for sign in [-1,1]:
 o=sph('Moustache',(sign*.023,.116,-.054),(.032,.011,.012),hair,head);o.rotation_euler[1]=sign*.16
# body garment seams and button at front
cube('Kurta placket',(0,.147,.25),(.022,.011,.29),shirt,.006,torso)
for z in [.17,.26,.35]:sph('Wood buttons',(0,.158,z),(.009,.007,.009),brass,torso,segments=10,rings=6)
# scarf on left shoulder
sph('Scarf shoulder',(-.16,.006,.39),(.115,.15,.045),scarf,torso)
tail=cube('Hanging scarf',(-.17,-.14,.19),(.15,.035,.40),scarf,.015,torso,rot=(.08,0,-.12))
# arms shoulder negative z
arms=[]
for sign in [-1,1]:
 shoulder=empty('Arm shoulder',(sign*.237,.0,.355),torso)
 tube('Cotton sleeve',(0,0,0),(sign*.015,0,-.25),.078,shirt,shoulder,r2=.066)
 elbow=empty('Arm elbow',(sign*.015,0,-.25),shoulder)
 tube('Forearm',(0,0,0),(0,0,-.19),.050,skin,elbow,r2=.043)
 sph('Hand',(0,0,-.22),(.047,.039,.067),skin,elbow)
 arms.append((shoulder,elbow))
# lantern on right hand relative to elbow
lantern=empty('Lantern', (0,0,-.31),arms[1][1])
# handle / cage
tube('Lantern handle',(0,-.055,.085),(0,-.055,.005),.015,brass,lantern)
tube('Lantern handle',(0,.055,.085),(0,.055,.005),.015,brass,lantern)
tube('Lantern top handle',(0,-.055,.085),(0,.055,.085),.015,brass,lantern)
cyl('Lantern cap',(0,0,-.02),.095,.032,metal,lantern)
cyl('Lantern bottom',(0,0,-.22),.090,.035,metal,lantern)
cyl('Lantern illuminated core',(0,0,-.12),.069,.18,glow,lantern,vertices=20)
for j in range(6):
 a=2*pi*j/6;x=.087*cos(a);y=.087*sin(a);tube('Lantern cage',(x,y,-.025),(x,y,-.22),.009,metal,lantern)
lp=light('Traveler lantern',(0,0,-.12),(1,.53,.15),62,.23,p=lantern)
# legs and sandals, original stable gait
legs=[]
for sign in [-1,1]:
 hip=empty('Leg hip',(sign*.12,0,.91),char)
 tube('Trousers thigh',(0,0,0),(0,0,-.40),.098,cloth,hip,r2=.075)
 knee=empty('Knee',(0,0,-.40),hip)
 tube('Trousers calf',(0,0,0),(0,0,-.395),.075,cloth,knee,r2=.046)
 sph('Ankle',(0,0,-.405),(.047,.047,.05),skin,knee)
 foot=empty('Foot',(0,0,-.42),knee)
 sph('Foot',(0,.062,-.01),(.070,.132,.038),skin,foot)
 cube('Leather sole',(0,.059,-.046),(.143,.255,.035),sole,.016,foot)
 cube('Leather strap',(0,.045,.015),(.136,.042,.021),sole,.006,foot)
 legs.append((hip,knee,foot))
# moon, light atmosphere
moon=light('Cool moonlight',(-6,-2,9),(.35,.55,1.0),1500,7,'AREA');look(moon,(0,3,0))
fill=light('Sky fill',(5,4,6),(.34,.46,.73),420,7,'AREA');look(fill,(0,1,1.1))
back=light('Warm distant home', (1.5,8.7,2.6),(1,.57,.24),100,2,'AREA');look(back,(0,5.5,1.5))
world=bpy.data.worlds.new('Night blue');scene.world=world;world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.045,.070,.15,1);world.node_tree.nodes['Background'].inputs[1].default_value=.28
# camera animation and cut shots
camdata=bpy.data.cameras.new('Cinema camera');cam=bpy.data.objects.new('Cinema camera',camdata);bpy.context.collection.objects.link(cam);scene.camera=cam;camdata.lens=38
# Render at 12fps distinct poses, 10 sec
fps=12;last=120
for f in range(1,last+1):
 t=(f-1)/fps
 # walking until 4.9 then pause and react
 walk=min(t,4.8)
 char.location=(.06*sin(walk*2.5),-1.15+walk*.85,0)
 speedfade=max(0,min(1,(5.0-t)/.5))
 phase=walk*2*pi*1.05
 torso.location.z=1.06+.025*cos(phase*2)*speedfade
 torso.rotation_euler[1]=.025*sin(phase)*speedfade
 for i,(hip,knee,foot) in enumerate(legs):
  ang=phase+(i*pi);hip.rotation_euler[0]=.34*sin(ang)*speedfade
  knee.rotation_euler[0]=-.39*max(0,cos(ang))*speedfade
  foot.rotation_euler[0]=-.15*sin(ang)*speedfade
  for o in (hip,knee,foot):key(o,f,'rotation_euler')
 for i,(should,elbow) in enumerate(arms):
  if i==1:
   should.rotation_euler=(.31+.49*max(0,min(1,(t-4.9)/.9)),0,-.10)
   elbow.rotation_euler=(.55+.08*sin(phase)*speedfade,0,0)
  else:
   should.rotation_euler=(-.19*sin(phase)*speedfade,0,.1)
   elbow.rotation_euler=(.06,0,0)
  key(should,f,'rotation_euler');key(elbow,f,'rotation_euler')
 head.rotation_euler=(.01*sin(phase)*speedfade,0,-.41*max(0,min(1,(t-4.8)/.9)))
 tail.rotation_euler=(.09*sin(t*3),0,-.10+.07*sin(phase)*speedfade)
 bellpivot.rotation_euler[0]=0 if t<4.4 else .47*sin((t-4.4)*6.4)*math.exp(-(t-4.4)*.15)
 key(bellpivot,f,'rotation_euler')
 for o in [char,torso]:key(o,f,'location')
 for o in [head,torso,tail]:key(o,f,'rotation_euler')
 # camera wide village tracking, medium side reaction, suspense rack from gate to footprints
 if t<3.6:
  cam.location=(3.1,-5.7+t*.85,2.5);target=(0,-.5+t*.85,1.1)
  camdata.lens=33
 elif t<7.2:
  dt=t-3.6;cam.location=(-2.0,2.90+dt*.37,1.64+.06*dt);target=(.0,1.9+dt*.39,1.22)
  camdata.lens=40
 else:
  dt=t-7.2;cam.location=(1.05,4.0+dt*.26,1.88-dt*.32);target=(0,5.52+dt*.39,2.33-dt*.51)
  camdata.lens=36
 look(cam,target);key(cam,f,'location');key(cam,f,'rotation_euler');camdata.keyframe_insert(data_path='lens',frame=f)
# fixed exact frame renders
scene.frame_start=1;scene.frame_end=last;scene.render.fps=fps
scene.render.resolution_x=int(os.getenv('WIDTH','960'));scene.render.resolution_y=round(scene.render.resolution_x*9/16);scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB'
engine=os.getenv('ENGINE','BLENDER_EEVEE_NEXT');scene.render.engine=engine;scene.render.threads_mode='FIXED';scene.render.threads=3
if engine=='CYCLES':
 scene.cycles.samples=int(os.getenv('SAMPLES','12'));scene.cycles.use_denoising=False;scene.cycles.device='CPU';scene.cycles.max_bounces=3
if engine=='BLENDER_EEVEE_NEXT':
 scene.eevee.taa_render_samples=4
if engine=='BLENDER_WORKBENCH':
 s=scene.display.shading;s.light='STUDIO';s.studiolight_rotate_z=.5;s.color_type='MATERIAL';s.show_shadows=True;s.show_cavity=True;s.cavity_type='BOTH';s.show_specular_highlight=True;s.background_type='WORLD'
scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast';scene.view_settings.exposure=.35
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(D,'village.blend'))
if os.getenv('BUILD_ONLY'):raise SystemExit(0)
preview=os.getenv('PREVIEW')
if preview:
 f=int(preview);scene.frame_set(f);scene.render.filepath=os.path.join(D,'preview-'+str(f)+'-'+engine+'.png');bpy.ops.render.render(write_still=True)
else:
 scene.render.filepath=os.path.join(D,'frames','frame_');start=time.time();bpy.ops.render.render(animation=True);print('TOTAL_RENDER_SECONDS',time.time()-start,flush=True)
