"""Optional physically motivated surface/light controls for disposable Blender 4.3.

Local, rights-verified sources only. No downloads, network, asset substitution,
automatic tone mapping, physics/medical claims, render, or publisher integration.
"""
from __future__ import annotations
from dataclasses import dataclass, replace
from pathlib import Path
import hashlib,json,math,re
from cinematic_effects import validate, MARKER, Profile

PBR_VERSION="cinematic-materials-v1"
AB_EFFECTS=("2k_textures","normal_maps","pbr_roughness","contact_shadows","sky_lighting",
            "soft_shadows","reflection","translucent_cloth","particles","volumetric_rays",
            "motion_blur","tone_mapping")
RIGHTS=("original-owned","cc0-verified")
ROLES=("neutral_prop","stone","wood","metal","water","cloth")

def _n(x,lo,hi):return type(x) in (int,float) and math.isfinite(x) and lo<=x<=hi
def _sha(x):return isinstance(x,str) and re.fullmatch(r"[a-f0-9]{64}",x) is not None

@dataclass(frozen=True)
class LocalImage:
    relative_path:str
    sha256:str
    rights:str
    provenance:str
    native_resolution_confirmed:bool
    # Tangent-space normal images must use Blender/OpenGL convention (+Y).
    convention:str=""

@dataclass(frozen=True)
class Surface:
    role:str
    roughness:float
    metallic:float
    ior:float=1.46
    transmission:float=0.
    translucency:float=0.
    normal_strength:float=.45

def validate_surface(profile,spec):
    p=validate(profile)
    if type(spec) is not Surface or spec.role not in ROLES or not _n(spec.roughness,.015,.95) or not _n(spec.metallic,0,1) or not _n(spec.ior,1.25,2.) or not _n(spec.transmission,0,1) or not _n(spec.translucency,0,.25) or not _n(spec.normal_strength,0,.75):
        raise ValueError("bounded cosmetic material values required")
    if spec.role=="metal":
        if spec.metallic<.8 or spec.transmission or spec.translucency:raise ValueError("metal PBR role")
    elif spec.metallic!=0:raise ValueError("dielectric non-metal role")
    if spec.role=="water":
        if not .015<=spec.roughness<=.18 or not 1.32<=spec.ior<=1.35 or spec.transmission!=1 or spec.translucency:
            raise ValueError("water surface requires reviewed dielectric transmission/reflection")
    elif spec.transmission:raise ValueError("transmission only reviewed water role")
    if spec.role!="cloth" and spec.translucency:raise ValueError("backlit translucency only cloth")
    if p.name=="clinical_exam" and (spec.role=="water" or spec.translucency or spec.transmission or spec.normal_strength>.25):
        raise ValueError("protect factual clinical visibility")
    return spec

def local_asset(root,asset,kind):
    if kind not in ("base_color","normal","hdri") or type(asset) is not LocalImage or not _sha(asset.sha256) or asset.rights not in RIGHTS or not isinstance(asset.provenance,str) or not 3<=len(asset.provenance)<=500 or asset.native_resolution_confirmed is not True:
        raise ValueError("native rights-cleared source and exact digest required")
    if kind=="normal" and asset.convention!="OpenGL-tangent-positive-Y":raise ValueError("normal convention/UV review required")
    if not isinstance(asset.relative_path,str) or not asset.relative_path or len(asset.relative_path)>500:raise ValueError("relative local source path")
    rel=Path(asset.relative_path)
    if rel.is_absolute() or ".." in rel.parts or any(":" in part for part in rel.parts):raise ValueError("only approved root-relative images")
    base=Path(root).resolve(strict=True)
    raw=base/rel
    if raw.is_symlink():raise ValueError("image symlink not allowed")
    path=raw.resolve(strict=True)
    if not path.is_relative_to(base) or not path.is_file():raise ValueError("image outside approved root")
    allowed=(".hdr",".exr") if kind=="hdri" else (".png",".tif",".tiff")
    if path.suffix.lower() not in allowed or not 1<=path.stat().st_size<=64*1024*1024:raise ValueError("bounded local native image only")
    digest=hashlib.sha256()
    with path.open("rb") as source:
        for block in iter(lambda:source.read(1024*1024),b""):digest.update(block)
    if digest.hexdigest()!=asset.sha256:raise ValueError("image source SHA mismatch")
    return path

def validate_size(kind,width,height):
    if kind not in ("base_color","normal","hdri"):raise ValueError("unknown image kind")
    if type(width) is not int or type(height) is not int or not 2048<=width<=4096:raise ValueError("actual native 2K–4K image width required")
    if kind in ("base_color","normal") and not 2048<=height<=4096:raise ValueError("actual native 2K–4K texture (no upscale)")
    if kind=="hdri" and (height*2!=width or height<1024):raise ValueError("native equirectangular HDRI")
    return True

def _bpy(scene,profile,explicit,module):
    validate(profile)
    if explicit is not True or scene.get(MARKER) is not True:raise ValueError("explicit fresh disposable preview required")
    if module is None:import bpy as module
    if tuple(module.app.version[:2])!=(4,3):raise ValueError("Blender 4.3 adapter only")
    return module

def _image(bpy,asset_root,asset,kind):
    path=local_asset(asset_root,asset,kind);im=bpy.data.images.load(str(path),check_existing=False)
    try:
        validate_size(kind,int(im.size[0]),int(im.size[1]))
        if kind=="normal":im.colorspace_settings.name="Non-Color"
        elif kind=="base_color":im.colorspace_settings.name="sRGB"
    except BaseException:
        bpy.data.images.remove(im);raise
    return im

def apply_surface(scene,p,obj,slot_index,spec,*,disposable_preview=False,asset_root=None,
                  base_color=None,normal_map=None,uv_reviewed=False,closed_water_reviewed=False,
                  bpy_module=None):
    """Copy only an explicitly tagged cosmetic material. Never edit shared/factual assets.
    Caller verifies actual UVs and material-side reference. No automatic normal/displacement replacement.
    """
    validate_surface(p,spec);bpy=_bpy(scene,p,disposable_preview,bpy_module)
    if (obj.name not in scene.objects or obj.type!="MESH" or obj.get("cinematic_pbr") is not True
        or obj.get("educational_critical") or obj.get("cinematic_material_role")!=spec.role
        or type(slot_index) is not int or not 0<=slot_index<len(obj.material_slots)):
        raise ValueError("tagged cosmetic surface in preview scene only")
    marker=f"justmockai_pbr_slot_{slot_index}"
    if obj.get(marker):raise ValueError("new material copy required")
    if spec.role=="water":
        if closed_water_reviewed is not True:raise ValueError("closed water geometry/scene bounds reviewed by caller required")
        edge_use={}
        for face in obj.data.polygons:
            for edge in face.edge_keys:
                key=tuple(sorted(edge));edge_use[key]=edge_use.get(key,0)+1
        if not edge_use or any(n!=2 for n in edge_use.values()):raise ValueError("water surface must be closed manifold mesh")
    slot=obj.material_slots[slot_index];mat=slot.material
    if mat is None or not mat.use_nodes:raise ValueError("existing authored PBR material required")
    nt=mat.node_tree;principled=[n for n in nt.nodes if n.type=="BSDF_PRINCIPLED"]
    outputs=[n for n in nt.nodes if n.type=="OUTPUT_MATERIAL" and n.is_active_output]
    if len(principled)!=1 or len(outputs)!=1:raise ValueError("simple authored material required")
    b=principled[0];out=outputs[0]
    if any(b.inputs[k].is_linked for k in ("Roughness","Metallic","IOR","Transmission Weight")):
        raise ValueError("preserve authored material maps")
    if base_color is not None and b.inputs["Base Color"].is_linked:raise ValueError("preserve authored base colour")
    if normal_map is not None and b.inputs["Normal"].is_linked:raise ValueError("preserve authored normal/bump chain")
    uv=obj.data.uv_layers.active
    if (base_color is not None or normal_map is not None) and (uv_reviewed is not True or uv is None or asset_root is None):
        raise ValueError("actual authored UV review required")
    if spec.translucency and (not out.inputs["Surface"].is_linked or out.inputs["Surface"].links[0].from_node!=b or b.inputs["Base Color"].is_linked or base_color is not None):
        raise ValueError("simple opaque-colour fabric for reviewed translucency")
    imgs={}
    try:
        for kind,asset in (("base_color",base_color),("normal",normal_map)):
            if asset is not None:imgs[kind]=_image(bpy,asset_root,asset,kind)
    except BaseException:
        for im in imgs.values():bpy.data.images.remove(im)
        raise
    obj[marker]="started"
    own=mat.copy();slot.link="OBJECT";slot.material=own;nt=own.node_tree
    b=next(n for n in nt.nodes if n.type=="BSDF_PRINCIPLED");out=next(n for n in nt.nodes if n.type=="OUTPUT_MATERIAL" and n.is_active_output)
    for k,value in (("Roughness",spec.roughness),("Metallic",spec.metallic),("IOR",spec.ior),("Transmission Weight",spec.transmission)):
        b.inputs[k].default_value=value
    for kind,im in imgs.items():
        coords=nt.nodes.new("ShaderNodeUVMap");coords.uv_map=uv.name
        tex=nt.nodes.new("ShaderNodeTexImage");tex.image=im;nt.links.new(coords.outputs["UV"],tex.inputs["Vector"])
        if kind=="base_color":nt.links.new(tex.outputs["Color"],b.inputs["Base Color"])
        else:
            nm=nt.nodes.new("ShaderNodeNormalMap");nm.space="TANGENT";nm.uv_map=uv.name;nm.inputs["Strength"].default_value=spec.normal_strength
            nt.links.new(tex.outputs["Color"],nm.inputs["Color"]);nt.links.new(nm.outputs["Normal"],b.inputs["Normal"])
    if spec.translucency:
        translucent=nt.nodes.new("ShaderNodeBsdfTranslucent");translucent.inputs["Color"].default_value=b.inputs["Base Color"].default_value
        mix=nt.nodes.new("ShaderNodeMixShader");mix.inputs[0].default_value=spec.translucency
        nt.links.new(b.outputs["BSDF"],mix.inputs[1]);nt.links.new(translucent.outputs["BSDF"],mix.inputs[2]);nt.links.new(mix.outputs["Shader"],out.inputs["Surface"])
    obj[marker]=PBR_VERSION
    return {"role":spec.role,"material":own.name,"roughness":spec.roughness,"metallic":spec.metallic,
            "maps":{k:{"native_size":[int(im.size[0]),int(im.size[1])],"colour_space":im.colorspace_settings.name} for k,im in imgs.items()},
            "water_reflection_method":"Cycles path-traced dielectric interface, not planar or hydrological simulation" if spec.role=="water" else None,
            "cloth_diffuse_translucency":spec.translucency,"shared_source_untouched":True}

def apply_sky(scene,p,*,disposable_preview=False,mode="procedural_low_sun",strength=.15,sun_elevation_deg=8.,
              azimuth_deg=0.,asset_root=None,hdri=None,bpy_module=None):
    """Original procedural low sun or rights-pinned native local HDRI; no downloaded environment."""
    bpy=_bpy(scene,p,disposable_preview,bpy_module)
    if p.name=="clinical_exam":raise ValueError("preserve approved clinical illumination")
    if scene.get("justmockai_sky_applied") or not _n(strength,.01,.5) or mode not in ("procedural_low_sun","local_hdri"):
        raise ValueError("fresh bounded sky")
    if mode=="procedural_low_sun" and (not _n(sun_elevation_deg,.1,15) or not _n(azimuth_deg,-360,360)):raise ValueError("reviewed low-sun parameters")
    if mode=="local_hdri":
        if hdri is None or asset_root is None:raise ValueError("authorized local HDRI source needed")
        im=_image(bpy,asset_root,hdri,"hdri")
    elif hdri is not None:raise ValueError("procedural sky doesn't use an image")
    else:im=None
    scene["justmockai_sky_applied"]="started"
    world=bpy.data.worlds.new("FX independent reviewed environment");world.use_nodes=True;nt=world.node_tree;nt.nodes.clear()
    bg=nt.nodes.new("ShaderNodeBackground");bg.inputs["Strength"].default_value=strength;out=nt.nodes.new("ShaderNodeOutputWorld")
    if im is None:
        tex=nt.nodes.new("ShaderNodeTexSky");tex.sky_type="NISHITA";tex.sun_elevation=math.radians(sun_elevation_deg);tex.sun_rotation=math.radians(azimuth_deg)
    else:tex=nt.nodes.new("ShaderNodeTexEnvironment");tex.image=im;tex.projection="EQUIRECTANGULAR"
    nt.links.new(tex.outputs["Color"],bg.inputs["Color"]);nt.links.new(bg.outputs["Background"],out.inputs["Surface"]);scene.world=world
    scene["justmockai_sky_applied"]=PBR_VERSION
    return {"mode":mode,"strength":strength,"native_hdri_size":[int(im.size[0]),int(im.size[1])] if im is not None else None,"claim":"procedural sky" if im is None else "local rights-verified HDRI"}

def configure_volumetric_beam(scene,p,light,*,disposable_preview=False,cone_deg=28.,blend=.45,bpy_module=None):
    """Shape one tagged light; existing bounded fog and original occluding objects provide scattering.
    Does not assert visibly correct rays without a separate render review.
    """
    _bpy(scene,p,disposable_preview,bpy_module)
    if not p.fog_density_m or p.name=="clinical_exam" or not _n(cone_deg,15,55) or not _n(blend,.2,.8):
        raise ValueError("only reviewed bounded atmospheric beam")
    if light.name not in scene.objects or light.type!="LIGHT" or light.data.type!="SPOT" or light.get("cinematic_beam") is not True or light.get("educational_critical") or light.get("justmockai_beam_applied"):
        raise ValueError("tagged original preview spotlight required")
    if not any(o.get("justmockai_atmosphere")=="cinematic-effects-v1" and o.type=="MESH" and any(slot.material and slot.material.use_nodes and any(n.type=="VOLUME_SCATTER" for n in slot.material.node_tree.nodes) for slot in o.material_slots) for o in scene.objects):raise ValueError("bounded original fog volume must actually exist")
    light.data=light.data.copy();light.data.spot_size=math.radians(cone_deg);light.data.spot_blend=blend;light["justmockai_beam_applied"]=PBR_VERSION
    return {"cone_deg":cone_deg,"blend":blend,"visible_ray_review_required":True}

def validate_ab_pair(effect,base,variant):
    """A/B review manifest: change just one claimed effect while source/camera/pose stays fixed.
    Example settings map enumerates all 12 labels, with renderer-specific method names.
    """
    if effect not in AB_EFFECTS:raise ValueError("unknown reviewed visual technique")
    for row in (base,variant):
        if type(row) is not dict or set(row)!={"source_sha256","camera_sha256","frame","native_size","seed","settings"}:
            raise ValueError("exact A/B plan schema")
        if not _sha(row["source_sha256"]) or not _sha(row["camera_sha256"]) or type(row["frame"]) is not int or row["frame"]<0 or type(row["seed"]) is not int or row["seed"]<0:
            raise ValueError("exact immutable A/B inputs")
        size=row["native_size"]
        if type(size) is not list or len(size)!=2 or any(type(v) is not int or not 1<=v<=4096 for v in size):raise ValueError("bounded native size")
        if type(row["settings"]) is not dict or set(row["settings"])!=set(AB_EFFECTS):raise ValueError("all visual effect settings recorded")
        json.dumps(row,allow_nan=False)
        grade=row["settings"]["tone_mapping"]
        if grade not in ("AgX","Standard"):raise ValueError("AgX is not ACES; separate validated OCIO adapter required")
    if any(base[k]!=variant[k] for k in base if k!="settings"):raise ValueError("fixed source/camera/pose/frame size/seed changed")
    if [k for k in AB_EFFECTS if json.dumps(base["settings"][k],sort_keys=True,allow_nan=False)!=json.dumps(variant["settings"][k],sort_keys=True,allow_nan=False)]!=[effect]:raise ValueError("vary exactly one effect")
    return True

def validate_ab_review(effect,base,variant,review):
    validate_ab_pair(effect,base,variant)
    if type(review) is not dict or review.get("effect")!=effect:
        raise ValueError("exact reviewed effect required")
    for key in ("same_native_size","same_pose_and_source","visual_reviewed","factual_geometry_unchanged","labels_clear","no_new_artifacts","original_or_licensed_assets"):
        if review.get(key) is not True:raise ValueError("visual/source review not passed")
    for key in ("baseline_seconds","variant_seconds"):
        if not _n(review.get(key),.001,3600):raise ValueError("actual render timings required")
    for key in ("baseline_frame_sha256","variant_frame_sha256"):
        if not _sha(review.get(key)):raise ValueError("actual rendered frame hashes")
    if review["baseline_frame_sha256"]==review["variant_frame_sha256"]:raise ValueError("no demonstrated visual change")
    return True
