import bpy, math
from mathutils import Vector
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
def mat(name,c,r=.35,metal=0,em=0):
 m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=metal
 if em:b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=em
 return m
skin=mat('Fingertip',(.39,.20,.13),.47); nail=mat('Natural nail',(.54,.30,.25),.3); shell=mat('Generic medical-grade case',(.07,.11,.17),.26); blue=mat('Case collar',(.05,.21,.29),.26); black=mat('Black display glass',(.008,.024,.035),.18); green=mat('Display cyan',(.05,.9,.73),.32,em=.7); red=mat('Red emitter',(.95,.02,.03),.3,em=2); grey=mat('Detector',(.14,.3,.32),.26)
def box(n,loc,scale,m,bevel=.12):
 bpy.ops.mesh.primitive_cube_add(size=2,location=loc);o=bpy.context.object;o.name=n;o.scale=scale;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
 mod=o.modifiers.new('Smooth casing','BEVEL');mod.width=bevel;mod.segments=4;o.modifiers.new('Normals','WEIGHTED_NORMAL');return o
def ell(n,loc,scale,m):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=32,location=loc);o=bpy.context.object;o.name=n;o.scale=scale;o.data.materials.append(m)
 for p in o.data.polygons:p.use_smooth=True
 return o
# Finger approximated as a smooth, rounded training prop, no medical anatomical claim.
finger=ell('Finger',(-.52,0,-.05),(2.45,.43,.37),skin)
ell('Natural nail',(.94,0,.24),(.65,.38,.13),nail)
# Device is a U-shaped generic transmission sensor: actual top/bottom optical surfaces.
top=box('Upper clip',(1.1,0,.75),(1.25,.71,.25),shell,.19)
bottom=box('Lower clip',(1.1,0,-.67),(1.25,.71,.24),shell,.19)
hinge=box('Rear hinge',(2.22,0,.04),(.23,.71,.65),blue,.18)
box('Display face',(1.04,0,1.012),(.87,.49,.035),black,.06)
box('Emitter',(0.55,0,.465),(.15,.18,.055),red,.045)
box('Opposite detector',(0.55,0,-.405),(.16,.19,.048),grey,.045)
def txt(s,loc,size,m):
 bpy.ops.object.text_add(location=loc);o=bpy.context.object;o.data.body=s;o.data.align_x='CENTER';o.data.align_y='CENTER';o.data.size=size;o.data.extrude=.001;o.data.materials.append(m)
txt('SpO2',(.65,.21,1.055),.18,green);txt('98',(.65,-.12,1.055),.45,green);txt('PR', (1.53,.22,1.055),.17,green);txt('76',(1.53,-.12,1.055),.31,green)
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=24;scene.cycles.use_denoising=False;scene.render.threads_mode='FIXED';scene.render.threads=8;scene.render.resolution_x=1120;scene.render.resolution_y=680;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG';scene.render.film_transparent=True;scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.12,.15,.22,1);scene.world.node_tree.nodes['Background'].inputs[1].default_value=.65
def light(loc,pow,size,c):
 bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.data.energy=pow;o.data.shape='DISK';o.data.size=size;o.data.color=c;o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler()
light((-3,-4,5),650,5,(1,.85,.72));light((3,4,5),525,4,(.5,.75,1));light((-1,1,-3),280,3,(.4,.8,1))
bpy.ops.object.camera_add();camera=bpy.context.object;scene.camera=camera;camera.data.type='ORTHO';camera.data.ortho_scale=6.4
for k,loc in enumerate([(-.3,-5.8,5.9),(.25,-6.1,3.7),(-.15,-6.1,1.0)]):
 target=Vector((.05,0,.0));camera.location=Vector(loc);camera.rotation_euler=(target-camera.location).to_track_quat('-Z','Y').to_euler();scene.render.filepath=f'probe-{k}.png';bpy.ops.render.render(write_still=True)
