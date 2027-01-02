"""Disposable no-assets Blender 4.3 effect smoke test; two raw stills, no video or audio."""
import bpy,sys,json,os,time
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cinematic_effects import configurable,apply_blender,update_particles,validate_camera_shot
profile=os.environ["FX_PROFILE"];out=Path(os.environ["FX_OUTPUT"])
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene;scene["justmockai_effects_disposable_preview"]=True
def mat(name,col,rough=.5):
 m=bpy.data.materials.new(name);m.use_nodes=True
 n=m.node_tree.nodes.get("Principled BSDF");n.inputs["Base Color"].default_value=(*col,1);n.inputs["Roughness"].default_value=rough
 return m
wood=mat("Unbranded preview material",(.33,.14,.045),.65)
floor=mat("Preview ground",(.26,.32,.38),.8)
bpy.ops.mesh.primitive_cube_add(size=1.9,location=(0,0,.95));cube=bpy.context.object
cube.data.materials.append(wood);cube["cinematic_geometry"]=True;cube["cinematic_texture"]=True
cube.rotation_euler.z=.21
bpy.ops.mesh.primitive_plane_add(size=20,location=(0,0,-.02));bpy.context.object.data.materials.append(floor)
bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,radius=.24,location=(.94,-.55,1.95));globe=bpy.context.object
m=mat("Preview lantern",(.8,.42,.1),.45);n=m.node_tree.nodes.get("Principled BSDF")
n.inputs["Emission Color"].default_value=(1,.37,.05,1);n.inputs["Emission Strength"].default_value=3.5;globe.data.materials.append(m)
def light(name,loc,energy,col,size):
 l=bpy.data.lights.new(name,"AREA");l.energy=energy;l.color=col;l.size=size
 ob=bpy.data.objects.new(name,l);scene.collection.objects.link(ob);ob.location=loc
 ob.rotation_euler=(Vector((0,0,.6))-ob.location).to_track_quat('-Z','Y').to_euler();ob["cinematic_light"]=True
 return ob
light("Key",(-3,-4,5),650,(1,.85,.7),3)
light("Fill",(2,2,4),460,(.48,.66,1),2)
critical=light("Critical original reference light",(0,3,4),0,(1,1,1),2.75);critical["educational_critical"]=True;critical_data=critical.data;critical_size=critical_data.size
world=bpy.data.worlds.new("Preview sky");world.use_nodes=True;world.node_tree.nodes["Background"].inputs[0].default_value=(.18,.2,.26,1);world.node_tree.nodes["Background"].inputs[1].default_value=.28;scene.world=world
c=bpy.data.cameras.new("Camera");cam=bpy.data.objects.new("Camera",c);scene.collection.objects.link(cam);cam.location=(4,-7,3.4);cam.rotation_euler=(Vector((0,0,.8))-cam.location).to_track_quat('-Z','Y').to_euler();c.lens=42;scene.camera=cam
scene.render.resolution_x=640;scene.render.resolution_y=360;scene.render.resolution_percentage=100;scene.render.image_settings.file_format="PNG";scene.render.filepath=str(out)
scene.render.threads_mode="FIXED";scene.render.threads=3
p=configurable(profile,{"cycles_samples":8});bounds=((-3,-3,-.1),(3,3,3.4))
validate_camera_shot(p,[(0,tuple(cam.location),(0,0,0)),(2,tuple(cam.location),(0,0,0))])
t=time.monotonic();effects,particles=apply_blender(scene,p,disposable_preview=True,fog_bounds=bounds,particle_bounds=bounds,focus_distance_m=(cam.location-Vector((0,0,.8))).length,bpy_module=bpy)
if particles:
 original=[tuple(v.co) for v in particles.data.vertices]
 update_particles(particles,p,bounds,2027,1/24);assert original!=[tuple(v.co) for v in particles.data.vertices]
assert effects["detailed_geometry"] and effects["textures"] and effects["shadows"]
assert effects["camera_effects"] and effects["colour_grading"]
assert critical.data==critical_data and critical.data.size==critical_size, "critical light was modified"
if profile=="village_horror":assert all(effects[k] for k in ("glow","fog","particles","motion_blur"))
else:assert not any(effects[k] for k in ("glow","fog","particles","motion_blur"))
# Motion blur is a true renderer setting; render a static still, not blur validation.
scene.cycles.device="CPU"
if os.environ.get("FX_SETUP_ONLY")!="1":bpy.ops.render.render(write_still=True)
print("FX_SMOKE_RESULT",json.dumps({"blender":bpy.app.version_string,"profile":profile,"profile_sha256":effects["profile_sha256"],"effects":effects,"seconds":round(time.monotonic()-t,3),"resolution":[640,360],"critical_light_unchanged":True,"render_kind":"setup-only fixture" if os.environ.get("FX_SETUP_ONLY")=="1" else "one static still; blur setting verified, not motion blur perception proof"}),flush=True)
