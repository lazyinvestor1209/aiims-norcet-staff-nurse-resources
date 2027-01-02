"""Held source-independent cinematic effects profile for disposable Blender previews.

No publisher integration; no asset imports, remote models, music, or external
requests. Never run against an approved source scene. Source-aware educational
geometry/labels are outside this adapter's authority; only tagged surfaces may
receive cosmetic geometry, texture, or light changes.
"""
from __future__ import annotations
from dataclasses import asdict, dataclass, replace
from hashlib import sha256
import json
import math
import random

VERSION = "cinematic-effects-v1"
MARKER = "justmockai_effects_disposable_preview"
APPLIED = "justmockai_effects_applied"
EFFECTS = ("detailed_geometry", "textures", "shadows", "glow", "fog", "particles",
           "camera_effects", "colour_grading", "motion_blur")

@dataclass(frozen=True)
class Profile:
    name: str
    bevel_width_m: float
    bevel_segments: int
    subdivision_levels: int
    bump_strength: float
    bump_distance_m: float
    noise_scale: float
    cycles_samples: int
    denoise: bool
    light_radius_m: float
    glow_mix: float
    glow_threshold: float
    fog_density_m: float
    particle_count: int
    particle_radius_m: float
    depth_of_field: bool
    fstop: float
    camera_max_m_s: float
    camera_max_deg_s: float
    min_shot_seconds: float
    view_transform: str
    exposure: float
    shutter_fraction: float
    overlay_after_effects: bool = True

VILLAGE = Profile("village_horror", .012, 3, 1, .18, .008, 34., 48, False, .65,
                  .16, 1.35, .018, 48, .012, True, 7., .55, 14., 1.25,
                  "AgX", .1, .22)
CLINICAL = Profile("clinical_exam", .004, 2, 0, .05, .002, 55., 32, False, .45,
                   0., 1.5, 0., 0, .008, False, 11., .40, 10., 1.5,
                   "Standard", 0., 0.)
PRESETS = {p.name:p for p in (VILLAGE,CLINICAL)}

def _number(v,low,high):
    return type(v) in (int,float) and math.isfinite(v) and low<=v<=high

def _integer(v,low,high):
    return type(v) is int and low<=v<=high

def validate(p):
    if type(p) is not Profile or p.name not in PRESETS:raise ValueError("unknown profile")
    limits=((p.bevel_width_m,0,.035),(p.bump_strength,0,.35),(p.bump_distance_m,0,.02),
            (p.noise_scale,5,220),(p.light_radius_m,.02,2),(p.glow_mix,0,.28),
            (p.glow_threshold,1,5),(p.fog_density_m,0,.035),(p.particle_radius_m,.002,.035),
            (p.fstop,5.6,22),(p.camera_max_m_s,.05,.8),(p.camera_max_deg_s,1,22),
            (p.min_shot_seconds,1,8),(p.exposure,-.5,.5),(p.shutter_fraction,0,.25))
    if any(not _number(*x) for x in limits):raise ValueError("visual quality/range guard")
    if not all(_integer(*x) for x in ((p.bevel_segments,1,4),(p.subdivision_levels,0,1),
                                   (p.cycles_samples,8,96),(p.particle_count,0,128))):
        raise ValueError("bounded resource guard")
    if type(p.denoise) is not bool or type(p.depth_of_field) is not bool or p.overlay_after_effects is not True:
        raise ValueError("safety/overlay guard")
    if p.view_transform not in ("AgX","Standard"):raise ValueError("neutral approved transforms only")
    if p.name=="clinical_exam" and (p.fog_density_m or p.particle_count or p.shutter_fraction or
            p.glow_mix or p.depth_of_field or p.view_transform!="Standard" or abs(p.exposure)>.1 or
            p.bump_strength>.08 or p.subdivision_levels!=0):
        raise ValueError("readable factual/clinical view must not be obscured or recoloured")
    return p

def configurable(name, overrides=None):
    if name not in PRESETS:raise ValueError("unknown profile")
    changes=dict(overrides or {})
    if "name" in changes or not set(changes)<=set(asdict(PRESETS[name])):raise ValueError("unknown/immutable profile option")
    return validate(replace(PRESETS[name],**changes))

def fingerprint(p):
    return sha256(json.dumps(asdict(validate(p)),sort_keys=True,separators=(",",":")).encode()).hexdigest()

def _bounds(bounds):
    if type(bounds) not in (list,tuple) or len(bounds)!=2 or any(type(v) not in (list,tuple) or len(v)!=3 for v in bounds):
        raise ValueError("explicit bounds required")
    lo,hi=bounds
    if any(not _number(v,-200,200) for v in (*lo,*hi)) or any(not .02<=b-a<=50 for a,b in zip(lo,hi)):
        raise ValueError("invalid effect bounds")
    return tuple(lo),tuple(hi)

def particle_positions(p,bounds,seed,t):
    validate(p)
    if not _integer(seed,0,2**31-1) or not _number(t,0,600):raise ValueError("invalid deterministic particle time/seed")
    lo,hi=_bounds(bounds)
    rng=random.Random(seed);results=[]
    for _ in range(p.particle_count):
        phase=rng.uniform(0,2*math.pi);speed=rng.uniform(.05,.15)
        # Bounded continuous drift (no random per-frame flicker or hard wrap).
        base=[rng.uniform(.12,.88) for _ in range(3)]
        pos=tuple(a+(b-a)*(base[i]+.035*math.sin(phase+i*1.57+speed*t)) for i,(a,b) in enumerate(zip(lo,hi)))
        results.append(pos)
    return tuple(results)

def validate_camera_shot(p,keys):
    """Each call is one continuous shot, never validate motion across hard cuts.
    Keys are tuples (seconds, position_xyz_m, euler_xyz_deg); interpolation must be linear or bounded.
    """
    validate(p)
    if not isinstance(keys,(tuple,list)) or len(keys)<2 or len(keys)>120:raise ValueError("shot key count")
    prior=None
    for key in keys:
        if not isinstance(key,(tuple,list)) or len(key)!=3:raise ValueError("camera key shape")
        t,pos,rot=key
        if not _number(t,0,600) or any(not isinstance(v,(tuple,list)) or len(v)!=3 for v in (pos,rot)):
            raise ValueError("camera key time/vector")
        if any(not _number(v,-1000,1000) for v in (*pos,*rot)):raise ValueError("camera finite bounds")
        if prior:
            dt=t-prior[0]
            if dt<=0 or math.dist(prior[1],pos)/dt>p.camera_max_m_s+1e-8:raise ValueError("camera moved too quickly")
            angular=math.sqrt(sum((((b-a+180)%360)-180)**2 for a,b in zip(prior[2],rot)))
            if angular/dt>p.camera_max_deg_s+1e-8:raise ValueError("camera rotation too fast")
        prior=key
    if keys[-1][0]-keys[0][0]<p.min_shot_seconds:raise ValueError("shot too brief")
    return True

def verify_native_receipt(p,receipt,*,expected_frames,expected_size):
    """Export admission proof, not a substitute for visual/source review."""
    validate(p)
    if (type(expected_frames) is not int or expected_frames<1 or
        type(expected_size) not in (tuple,list) or len(expected_size)!=2 or
        any(type(v) is not int or v<2 for v in expected_size)):
        raise ValueError("exact native target required")
    req={"native_frames":expected_frames,"decoded_frames":expected_frames,
         "native_size":list(expected_size),"decoded_size":list(expected_size),
         "frame_interpolation":False,"upscaled":False,"overlay_after_effects":True,
         "full_decode_pass":True,"no_black_segments":True}
    if any(receipt.get(k)!=v or type(receipt.get(k)) is not type(v) for k,v in req.items()):
        raise ValueError("native frame/readability/decoder proof incomplete")
    return True

def _mesh(bpy,scene,name,verts,faces,mat=None):
    mesh=bpy.data.meshes.new(name+" mesh");mesh.from_pydata(verts,[],faces);mesh.update()
    obj=bpy.data.objects.new(name,mesh);scene.collection.objects.link(obj)
    if mat is not None:mesh.materials.append(mat)
    return obj

def _box(bpy,scene,bounds,density):
    lo,hi=_bounds(bounds)
    verts=[(x,y,z) for z in (lo[2],hi[2]) for y in (lo[1],hi[1]) for x in (lo[0],hi[0])]
    faces=[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)]
    mat=bpy.data.materials.new("FX original bounded atmosphere");mat.use_nodes=True
    nt=mat.node_tree;nt.nodes.clear();volume=nt.nodes.new("ShaderNodeVolumeScatter");output=nt.nodes.new("ShaderNodeOutputMaterial")
    volume.inputs["Density"].default_value=density;volume.inputs["Anisotropy"].default_value=.12
    volume.inputs["Color"].default_value=(.68,.76,.88,1)
    nt.links.new(volume.outputs["Volume"],output.inputs["Volume"])
    fog=_mesh(bpy,scene,"FX atmosphere volume",verts,faces,mat);fog["justmockai_atmosphere"]=VERSION
    return fog

def _particle_geometry(positions,r):
    verts=[];faces=[]
    triangles=((0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5))
    for x,y,z in positions:
        i=len(verts)
        verts.extend(((x+r,y,z),(x-r,y,z),(x,y+r,z),(x,y-r,z),(x,y,z+r),(x,y,z-r)))
        faces.extend(tuple(i+j for j in f) for f in triangles)
    return verts,faces

def update_particles(obj,p,bounds,seed,t):
    """Caller invokes for each actual frame; no duplicated/optically warped frames."""
    validate(p)
    if obj.get("justmockai_particle_mesh")!=VERSION:raise ValueError("not an original FX particle object")
    verts,_=_particle_geometry(particle_positions(p,bounds,seed,t),p.particle_radius_m)
    if len(verts)!=len(obj.data.vertices):raise ValueError("particle topology changed")
    for v,new in zip(obj.data.vertices,verts):v.co=new
    obj.data.update()

def apply_blender(scene,p,*,disposable_preview=False,fog_bounds=None,particle_bounds=None,
                  seed=2027,focus_distance_m=None,bpy_module=None):
    """Apply only on an explicitly disposable, never-before-applied scene.
    Readability overlays MUST be composited afterward (not in rendered 3D scene).
    Caller supplies scene-space bounds and reviewable camera focus; no save/render.
    """
    validate(p)
    if disposable_preview is not True or scene.get(MARKER) is not True or scene.get(APPLIED):
        raise ValueError("explicit new disposable preview scene required")
    if not _integer(seed,0,2**31-1):raise ValueError("particle seed")
    if p.fog_density_m:
        lo,hi=_bounds(fog_bounds)
        if math.dist(lo,hi)*p.fog_density_m>.38:raise ValueError("fog could obscure scene")
    if p.particle_count:_bounds(particle_bounds)
    if p.depth_of_field and (scene.camera is None or not _number(focus_distance_m,.3,100)):
        raise ValueError("reviewed focus distance and camera required")
    if len(scene.objects)>4000 or sum(ob.type=="MESH" and (ob.get("cinematic_geometry") is True or ob.get("cinematic_texture") is True) for ob in scene.objects)>100:
        raise ValueError("tagged preview resource budget exceeded")
    if any(ob.type=="FONT" and ob.get("educational_overlay") for ob in scene.objects):
        raise ValueError("compose educational overlays after effects")
    if p.glow_mix and scene.use_nodes:
        # Don't overwrite a hand-built compositor even on a preview copy.
        if any(n.bl_idname not in ("CompositorNodeRLayers","CompositorNodeComposite") for n in scene.node_tree.nodes):
            raise ValueError("custom compositor not owned by effects adapter")
    if bpy_module is None:
        import bpy as bpy_module
    bpy=bpy_module
    if tuple(bpy.app.version[:2])!=(4,3):raise ValueError("Blender 4.3 adapter; reverify other versions")
    scene[APPLIED]="started:"+fingerprint(p) # any partial failure requires a fresh copy, never reapply
    result={k:False for k in EFFECTS};result["profile_sha256"]=fingerprint(p)
    result["overlay_after_effects"]=True;result["physics_or_anatomy_claim"]=False
    eligible_materials={}
    for ob in list(scene.objects):
        if ob.type=="MESH" and ob.get("cinematic_geometry") is True and not ob.get("educational_critical"):
            if len(ob.data.polygons)>20000:raise ValueError("cosmetic geometry budget exceeded")
            if p.bevel_width_m:
                mod=ob.modifiers.new("FX restrained bevel","BEVEL");mod.width=p.bevel_width_m
                mod.segments=p.bevel_segments;mod.limit_method="ANGLE";result["detailed_geometry"]=True
            if p.subdivision_levels and ob.get("cinematic_subdivision") is True:
                mod=ob.modifiers.new("FX cosmetic subdivision","SUBSURF");mod.levels=p.subdivision_levels
                mod.render_levels=p.subdivision_levels;result["detailed_geometry"]=True
        if ob.type=="MESH" and ob.get("cinematic_texture") is True and not ob.get("educational_critical"):
            # Copy material per eligible object, preserve factual/shares elsewhere.
            for index,slot in enumerate(ob.material_slots):
                mat=slot.material
                if mat and mat.use_nodes:
                    nt=mat.node_tree;bsdf=next((n for n in nt.nodes if n.type=="BSDF_PRINCIPLED"),None)
                    if bsdf and not bsdf.inputs["Normal"].is_linked:
                        own=mat.copy();slot.link="OBJECT";slot.material=own;eligible_materials[own.name]=own
    for mat in eligible_materials.values():
        nt=mat.node_tree;bsdf=next(n for n in nt.nodes if n.type=="BSDF_PRINCIPLED")
        n=nt.nodes.new("ShaderNodeTexNoise");n.inputs["Scale"].default_value=p.noise_scale
        n.inputs["Detail"].default_value=2.0
        b=nt.nodes.new("ShaderNodeBump");b.inputs["Strength"].default_value=p.bump_strength;b.inputs["Distance"].default_value=p.bump_distance_m
        nt.links.new(n.outputs["Fac"],b.inputs["Height"]);nt.links.new(b.outputs["Normal"],bsdf.inputs["Normal"])
        result["textures"]=True
    # Denoise defaults off: some packaged CPU builds lack OpenImageDenoise.
    # Explicit denoise=true is only for separately smoke-tested builds.
    scene.render.engine="CYCLES";scene.cycles.samples=p.cycles_samples;scene.cycles.use_denoising=p.denoise
    scene.cycles.use_adaptive_sampling=True;scene.cycles.max_bounces=6;scene.cycles.seed=seed
    for ob in scene.objects:
        if ob.type=="LIGHT" and ob.get("cinematic_light") is True and not ob.get("educational_critical"):
            # Make a private copy so other scenes sharing light data aren't altered.
            ob.data=ob.data.copy()
            if ob.data.type=="AREA":ob.data.size=p.light_radius_m
            elif ob.data.type in ("POINT","SPOT"):ob.data.shadow_soft_size=p.light_radius_m
    result["shadows"]=True
    if p.glow_mix:
        scene.use_nodes=True;nt=scene.node_tree;nt.nodes.clear()
        src=nt.nodes.new("CompositorNodeRLayers");glow=nt.nodes.new("CompositorNodeGlare");mix=nt.nodes.new("CompositorNodeMixRGB");out=nt.nodes.new("CompositorNodeComposite")
        glow.glare_type="FOG_GLOW";glow.threshold=p.glow_threshold;glow.size=6;glow.quality="MEDIUM";glow.mix=0
        mix.blend_type="MIX";mix.inputs[0].default_value=p.glow_mix
        nt.links.new(src.outputs["Image"],glow.inputs["Image"])
        nt.links.new(src.outputs["Image"],mix.inputs[1]);nt.links.new(glow.outputs["Image"],mix.inputs[2]);nt.links.new(mix.outputs["Image"],out.inputs["Image"])
        result["glow"]=True
    if p.fog_density_m:
        _box(bpy,scene,fog_bounds,p.fog_density_m);result["fog"]=True
    particles=None
    if p.particle_count:
        mat=bpy.data.materials.new("FX original subtle motes");mat.use_nodes=True;nt=mat.node_tree;nt.nodes.clear()
        e=nt.nodes.new("ShaderNodeEmission");e.inputs["Color"].default_value=(.9,.78,.55,1);e.inputs["Strength"].default_value=.12
        out=nt.nodes.new("ShaderNodeOutputMaterial");nt.links.new(e.outputs[0],out.inputs["Surface"])
        verts,faces=_particle_geometry(particle_positions(p,particle_bounds,seed,0),p.particle_radius_m)
        particles=_mesh(bpy,scene,"FX deterministic dust motes",verts,faces,mat);particles["justmockai_particle_mesh"]=VERSION
        result["particles"]=True
    if scene.camera is not None:
        scene.camera.data=scene.camera.data.copy();scene.camera.data.dof.use_dof=p.depth_of_field
        if p.depth_of_field:
            scene.camera.data.dof.focus_object=None;scene.camera.data.dof.focus_distance=focus_distance_m
            scene.camera.data.dof.aperture_fstop=p.fstop
        result["camera_effects"]=True
    scene.view_settings.view_transform=p.view_transform;scene.view_settings.look="None"
    scene.view_settings.exposure=p.exposure;scene.view_settings.gamma=1
    result["colour_grading"]=True
    scene.render.use_motion_blur=p.shutter_fraction>0
    scene.render.motion_blur_shutter=p.shutter_fraction
    result["motion_blur"]=scene.render.use_motion_blur
    scene[APPLIED]="complete:"+fingerprint(p)
    return result,particles

if __name__=="__main__":
    import argparse
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("profile",choices=sorted(PRESETS));args=ap.parse_args()
    p=configurable(args.profile);print(json.dumps({"profile":asdict(p),"profile_sha256":fingerprint(p),"effects":EFFECTS},indent=2))
