"""Original local 2K solid test textures + real Blender 4.3 material setup only.
No external assets, media rendering, or provider requests."""
import bpy,sys,json,os,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cinematic_effects import VILLAGE,CLINICAL,apply_blender
from cinematic_materials import LocalImage,Surface,apply_surface,apply_sky,configure_volumetric_beam
bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene["justmockai_effects_disposable_preview"]=True
root=Path(os.environ["PBR_SMOKE_OUTPUT"]);root.mkdir(exist_ok=False)
def own(name,col):
 im=bpy.data.images.new(name,width=2048,height=2048,alpha=False);im.generated_color=col;im.filepath_raw=str(root/(name+".png"));im.file_format="PNG";im.save()
 path=root/(name+".png");bpy.data.images.remove(im);return path
# Synthetic own source at true 2048²; illustrative input only, not a detailed texture asset.
base=own("original-base",(.43,.20,.08,1))
normal=own("original-normal",(.5,.5,1,1))
def asset(path,conv=""):return LocalImage(path.name,hashlib.sha256(path.read_bytes()).hexdigest(),"original-owned","Blender generated proof image",True,conv)
def obj(role,z):
 bpy.ops.mesh.primitive_cube_add(size=1,location=(0,0,z));o=bpy.context.object
 m=bpy.data.materials.new("Source "+role);m.use_nodes=True;o.data.materials.append(m)
 o["cinematic_pbr"]=True;o["cinematic_material_role"]=role
 return o,m
prop,orig=obj("wood",1)
r=apply_surface(scene,VILLAGE,prop,0,Surface("wood",.62,0),disposable_preview=True,
    asset_root=root,base_color=asset(base),normal_map=asset(normal,"OpenGL-tangent-positive-Y"),uv_reviewed=True,bpy_module=bpy)
assert r["maps"]["normal"]["native_size"]==[2048,2048] and r["maps"]["normal"]["colour_space"]=="Non-Color" and prop.material_slots[0].material!=orig
assert not any(n.type=="NORMAL_MAP" for n in orig.node_tree.nodes)
water,_=obj("water",0);wr=apply_surface(scene,VILLAGE,water,0,Surface("water",.06,0,1.333,1),closed_water_reviewed=True,disposable_preview=True,bpy_module=bpy)
cloth,_=obj("cloth",3);cr=apply_surface(scene,VILLAGE,cloth,0,Surface("cloth",.78,0,translucency=.12),disposable_preview=True,bpy_module=bpy)
critical,old=obj("neutral_prop",5);critical["educational_critical"]=True
try:apply_surface(scene,CLINICAL,critical,0,Surface("neutral_prop",.6,0,normal_strength=.15),disposable_preview=True,bpy_module=bpy);raise AssertionError("critical changed")
except ValueError:assert critical.material_slots[0].material==old
sr=apply_sky(scene,VILLAGE,disposable_preview=True,bpy_module=bpy)
cam_data=bpy.data.cameras.new("Test camera");cam=bpy.data.objects.new("Test camera",cam_data);scene.collection.objects.link(cam);scene.camera=cam
bounds=((-2,-2,-.1),(2,2,2.4));fx,pts=apply_blender(scene,VILLAGE,disposable_preview=True,fog_bounds=bounds,particle_bounds=bounds,focus_distance_m=3.,bpy_module=bpy)
l=bpy.data.lights.new("Original beam","SPOT");light=bpy.data.objects.new("Original beam",l);scene.collection.objects.link(light);light["cinematic_beam"]=True
br=configure_volumetric_beam(scene,VILLAGE,light,disposable_preview=True,bpy_module=bpy)
print("PBR_SMOKE_RESULT",json.dumps({"normal_color":r,"water":wr,"cloth":cr,"procedural_sky":sr,"beam":br,"critical_protection":True,"limitations":"native 2K original solid test images; shader/scene path creation only, no reflection/beam/cloth/per-pixel perceptual render proof or HDRI actual-load claim"}),flush=True)
