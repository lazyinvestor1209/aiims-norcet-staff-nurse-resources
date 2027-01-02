"""One-effect original roughness A/B visual proof, same geometry/pose/lighting/seed."""
import bpy,sys,os,time,json,hashlib,math
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cinematic_effects import VILLAGE
from cinematic_materials import AB_EFFECTS,Surface,apply_surface,validate_ab_pair
out=Path(os.environ["PBR_AB_OUT"]);out.mkdir(exist_ok=False)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
native=[480,270];pose={"location":[3.4,-5.5,2.5],"target":[0,0,1],"lens":44}
camera_sha=hashlib.sha256(json.dumps(pose,sort_keys=True).encode()).hexdigest()
def built(name,rough):
 bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc["justmockai_effects_disposable_preview"]=True
 bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=32,radius=1,location=(0,0,1));ob=bpy.context.object
 for f in ob.data.polygons:f.use_smooth=True
 mat=bpy.data.materials.new("Original brass-like prop");mat.use_nodes=True
 mat.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value=(.64,.33,.12,1)
 ob.data.materials.append(mat);ob["cinematic_pbr"]=True;ob["cinematic_material_role"]="metal"
 apply_surface(sc,VILLAGE,ob,0,Surface("metal",rough,1,normal_strength=.3),disposable_preview=True,bpy_module=bpy)
 bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.02));floor=bpy.context.object
 fm=bpy.data.materials.new("Neutral floor");fm.use_nodes=True;fm.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value=(.15,.16,.18,1);floor.data.materials.append(fm)
 world=bpy.data.worlds.new("Original soft background");world.use_nodes=True;world.node_tree.nodes["Background"].inputs[0].default_value=(.18,.2,.25,1);world.node_tree.nodes["Background"].inputs[1].default_value=.35;sc.world=world
 for nm,loc,power,col,size in (("Soft key",(-3,-4,5),900,(1,.85,.65),3),("Blue edge",(4,1,3.2),650,(.65,.8,1),2)):
  ld=bpy.data.lights.new(nm,"AREA");ld.energy=power;ld.color=col;ld.size=size;l=bpy.data.objects.new(nm,ld);sc.collection.objects.link(l);l.location=loc;l.rotation_euler=(Vector((0,0,1))-l.location).to_track_quat("-Z","Y").to_euler()
 cd=bpy.data.cameras.new("Original fixed camera");c=bpy.data.objects.new("Original fixed camera",cd);sc.collection.objects.link(c);c.location=pose["location"];c.rotation_euler=(Vector(pose["target"])-c.location).to_track_quat("-Z","Y").to_euler();cd.lens=pose["lens"];sc.camera=c
 sc.render.engine="CYCLES";sc.cycles.device="CPU";sc.cycles.samples=24;sc.cycles.seed=2027;sc.cycles.use_denoising=False;sc.cycles.max_bounces=4
 sc.render.threads_mode="FIXED";sc.render.threads=3;sc.render.resolution_x=native[0];sc.render.resolution_y=native[1];sc.render.resolution_percentage=100;sc.render.image_settings.file_format="PNG";sc.view_settings.view_transform="AgX";sc.view_settings.look="None";sc.view_settings.exposure=0;sc.render.filepath=str(out/(name+".png"))
 t=time.monotonic();bpy.ops.render.render(write_still=True);seconds=time.monotonic()-t
 settings={k:"disabled" for k in AB_EFFECTS};settings["pbr_roughness"]=rough;settings["contact_shadows"]="cycles-path-traced";settings["soft_shadows"]="fixed-area-light";settings["reflection"]="cycles-metal-bsdf";settings["tone_mapping"]="AgX"
 return {"plan":{"source_sha256":sha(__file__),"camera_sha256":camera_sha,"frame":1,"native_size":native,"seed":2027,"settings":settings},"render_seconds":seconds,"frame_sha256":sha(out/(name+".png"))}
a=built("baseline",.62);b=built("variant",.16)
validate_ab_pair("pbr_roughness",a["plan"],b["plan"])
(out/"ab-technical-receipt.json").write_text(json.dumps({"effect":"pbr_roughness","baseline":a,"variant":b,"status":"rendered, independent visual comparison pending"},indent=2)+"\n")
print("AB_RESULT",json.dumps({"baseline":a["render_seconds"],"variant":b["render_seconds"],"fixed_camera":camera_sha,"hash_A":a["frame_sha256"],"hash_B":b["frame_sha256"]}),flush=True)
