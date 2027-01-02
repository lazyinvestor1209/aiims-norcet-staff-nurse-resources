"""Source-independent camera grammar for original stories, not copied shots.

Choose anchors from your authored disposable scene. Fixed or slow, sampled camera
trajectory. No script, video, imagery/audio, or approved scene is imported.
"""
from __future__ import annotations
from dataclasses import dataclass
import math
import json
from cinematic_effects import validate, fingerprint, MARKER, Profile

@dataclass(frozen=True)
class Recipe:
    name: str
    purpose: str
    start_offset: tuple[float,float,float] # relative to anchor: right, forward, up (metres)
    end_offset: tuple[float,float,float]
    target_start: tuple[float,float,float] # offset from anchor, not camera
    target_end: tuple[float,float,float]
    lens_mm: float
    duration_s: float
    kind: str = "shot"

RECIPES = {
    "low_establish":Recipe("low_establish","Show depth/power through foreground at ground-level",(.6,-3.1,-.65),(.6,-2.92,-.62),(0,0,0),(0,0,.12),24,4),
    "topdown_depth":Recipe("topdown_depth","Reveal vertical spatial relationship; slight offset avoids gimbal singularity",(.36,.22,4.4),(.36,.22,4.25),(0,0,0),(0,0,0),25,4),
    "macro_insert":Recipe("macro_insert","A detail that matters: prop, hand, clue, or texture",(.25,-.90,.14),(.25,-.84,.14),(0,0,0),(0,0,0),75,3),
    "reverse_low":Recipe("reverse_low","Reverse view using independently chosen reverse anchor/heading",(-.65,-2.8,-.55),(-.63,-2.68,-.55),(0,0,0),(0,0,.07),27,4),
    "over_shoulder":Recipe("over_shoulder","Place approaching subject opposite a near foreground shape; verify blocking",(.67,-3.1,.24),(.65,-2.94,.24),(0,0,0),(0,0,0),36,4),
    "negative_space_pov":Recipe("negative_space_pov","Long held point-of-view glimpse with intentional dark/empty depth",(.28,-3.5,.12),(.28,-3.5,.12),(0,0,0),(0,0,.06),39,5),
    "slow_reveal":Recipe("slow_reveal","Measured short dolly from shadow toward an original reaction/clue",(.55,-2.2,.08),(.47,-1.94,.08),(0,0,0),(0,0,.03),50,4),
    "reaction_close":Recipe("reaction_close","Hold expression; eye-line and screen direction checked",(.18,-1.65,.06),(.18,-1.65,.06),(0,0,0),(0,0,0),62,3.5),
    "tilt_up":Recipe("tilt_up","Measured tilt from ground clue to raised subject; no sudden camera jump",(.35,-2.6,.06),(.35,-2.6,.06),(0,0,-.28),(0,0,.18),36,4),
    "rack_focus":Recipe("rack_focus","Slow focus transfer between explicitly supplied near/far focus distances",(.30,-2.1,.14),(.30,-2.1,.14),(0,0,0),(0,0,0),50,4,"focus"),
}

@dataclass(frozen=True)
class CameraSample:
    t: float
    pos: tuple[float,float,float]
    target: tuple[float,float,float]
    lens_mm: float
    focus_m: float

@dataclass(frozen=True)
class ValidatedShot:
    profile_sha256:str
    recipe:str
    anchor:tuple[float,float,float]
    heading_deg:float
    scale:float
    fps:int
    duration_s:float
    min_z:float
    obstacles:tuple
    focus_pair:tuple[float,float] | None
    samples:tuple[CameraSample,...]
    def __len__(self):return len(self.samples)
    def __getitem__(self,index):return self.samples[index]
    def __iter__(self):return iter(self.samples)

def _vec(v):
    if type(v) not in (list,tuple) or len(v)!=3 or any(type(x) not in (int,float) or not math.isfinite(x) or abs(x)>1000 for x in v):
        raise ValueError("explicit finite scene-space XYZ")
    return tuple(float(x) for x in v)

def _look(a,b):
    d=tuple(y-x for x,y in zip(a,b));n=math.hypot(*d)
    if n<.3:raise ValueError("camera target too close")
    u=tuple(x/n for x in d)
    if abs(u[2])>.99995:raise ValueError("vertical look axis singular")
    return u,n

def _camera_angle(a,b):
    u,_=_look(a.pos,a.target);v,_=_look(b.pos,b.target)
    return math.degrees(math.acos(max(-1.,min(1.,sum(x*y for x,y in zip(u,v))))))

def _bounds(box):
    if type(box) not in (list,tuple) or len(box)!=2:raise ValueError("explicit obstacle AABB")
    lo,hi=map(_vec,box)
    if any(b<=a for a,b in zip(lo,hi)):raise ValueError("invalid obstacle bounds")
    return lo,hi

def _basis(heading_deg):
    if type(heading_deg) not in (int,float) or not math.isfinite(heading_deg):raise ValueError("finite horizontal heading required")
    a=math.radians(heading_deg)
    return (math.cos(a),-math.sin(a),0),(math.sin(a),math.cos(a),0)

def _offset(anchor,offset,right,forward,scale):
    x,y,z=offset
    return tuple(a+scale*(x*r+y*f+z*u) for a,r,f,u in zip(anchor,right,forward,(0,0,1)))

def _ease(t):return t*t*(3-2*t)
def _lerp(a,b,t):return tuple(x+(y-x)*t for x,y in zip(a,b))

def plan_shot(profile:Profile,name,anchor,*,heading_deg=0.,scale=1.,fps=24,
              duration_s=None,min_z=.05,obstacles=(),focus_pair=None):
    """Anchor is original scene's subject/prop center; heading from continuity map.
    Explicit obstacles are authored world-space AABBs. Path clearance is conservative
    camera-center only; caller must also inspect near clipping, sight-lines and actor blocking.
    """
    p=validate(profile)
    if name not in RECIPES:raise ValueError("unknown camera recipe")
    r=RECIPES[name];anchor=_vec(anchor);right,fwd=_basis(heading_deg)
    if type(fps) is not int or fps not in (24,25,30):raise ValueError("native FPS only")
    if type(scale) not in (int,float) or not math.isfinite(scale) or not .25<=scale<=2.:raise ValueError("scene scale outside reviewed range")
    if type(min_z) not in (int,float) or not math.isfinite(min_z):raise ValueError("explicit safe floor")
    dur=r.duration_s if duration_s is None else duration_s
    if type(dur) not in (int,float) or not math.isfinite(dur) or not p.min_shot_seconds<=dur<=12:raise ValueError("controlled shot hold")
    if r.kind=="focus":
        if not p.depth_of_field:raise ValueError("rack focus unavailable on sharp clinical profile")
        if not isinstance(focus_pair,(tuple,list)) or len(focus_pair)!=2 or any(type(x) not in (int,float) or not math.isfinite(x) or not .3<=x<=100 for x in focus_pair):raise ValueError("explicit reviewed near/far focus distances required")
    elif focus_pair is not None:raise ValueError("focus pair only for rack-focus recipe")
    if not isinstance(obstacles,(tuple,list)) or len(obstacles)>100:raise ValueError("bounded reviewed obstacle list")
    boxes=[_bounds(v) for v in obstacles]
    count=round(dur*fps);dur=count/fps
    a=_offset(anchor,r.start_offset,right,fwd,scale);b=_offset(anchor,r.end_offset,right,fwd,scale)
    u=_offset(anchor,r.target_start,right,fwd,scale);v=_offset(anchor,r.target_end,right,fwd,scale)
    keys=[]
    for i in range(count+1):
        t=i/fps;k=_ease(i/count);pos=_lerp(a,b,k);target=_lerp(u,v,k);_,distance=_look(pos,target)
        if pos[2]<min_z:raise ValueError("camera crossed safe floor")
        if any(all(l-.12<=x<=h+.12 for x,l,h in zip(pos,lo,hi)) for lo,hi in boxes):raise ValueError("camera clearance intersects scene")
        focus=distance if focus_pair is None else focus_pair[0]+(focus_pair[1]-focus_pair[0])*k
        s=CameraSample(t,pos,target,r.lens_mm,focus)
        if keys:
            prev=keys[-1];dt=t-prev.t
            if math.dist(s.pos,prev.pos)/dt>p.camera_max_m_s+1e-7 or _camera_angle(prev,s)/dt>p.camera_max_deg_s+1e-5:
                raise ValueError("camera motion exceeds slow profile; extend hold or reduce scene scale")
        keys.append(s)
    return ValidatedShot(fingerprint(p),name,anchor,float(heading_deg),float(scale),fps,dur,float(min_z),tuple(boxes),tuple(map(float,focus_pair)) if focus_pair is not None else None,tuple(keys))

def sequence_continuity(p,shots):
    """Check editorial continuity labels before rendering independent shot files.
    Entry: {"recipe":..., "screen_side":-1|0|1, "action_id":str,
    "motivated_cut":bool, "warm_key_cool_fill":bool, "foreground_middle_background":bool}.
    Axis reversal requires an intentional neutral bridge or new scene/action.
    Caller labels side from authored actor line, not the recipe name.
    """
    validate(p)
    if not isinstance(shots,(tuple,list)) or not 1<=len(shots)<=240:raise ValueError("bounded sequence")
    prior=None
    expect={"recipe","screen_side","action_id","motivated_cut","warm_key_cool_fill","foreground_middle_background"}
    for row in shots:
        if type(row) is not dict or set(row)!=expect or row["recipe"] not in RECIPES or type(row["screen_side"]) is not int or row["screen_side"] not in (-1,0,1):
            raise ValueError("shot continuity metadata")
        if not isinstance(row["action_id"],str) or not 1<=len(row["action_id"])<=80 or any(type(row[k]) is not bool for k in expect-{"recipe","screen_side","action_id"}):
            raise ValueError("shot continuity values")
        if prior and not row["motivated_cut"]:raise ValueError("each cut needs narrative motivation")
        if p.name=="clinical_exam" and row["warm_key_cool_fill"]:raise ValueError("preserve factual clinical colour")
        if p.name=="village_horror" and row["recipe"] in ("low_establish","topdown_depth","over_shoulder","negative_space_pov","slow_reveal") and not row["foreground_middle_background"]:
            raise ValueError("layered horror staging needs foreground/middle/background review")
        if prior and row["action_id"]==prior["action_id"] and row["screen_side"]*prior["screen_side"]==-1:
            raise ValueError("crossed action axis without neutral bridge")
        prior=row
    return True

def create_blender_camera(scene,p,keys,*,name="FX shot camera",fps=24,disposable_preview=False,bpy_module=None):
    """Fresh separate camera; sampled linear keyframes cannot overshoot camera plan.
    Each shot independently rendered, then cut without blending; do not overwrite source camera.
    """
    p=validate(p)
    if disposable_preview is not True or scene.get(MARKER) is not True:raise ValueError("explicit disposable camera scene required")
    if type(keys) is not ValidatedShot or keys.profile_sha256!=fingerprint(p) or type(keys.samples) is not tuple or len(keys)<2 or len(keys)>361 or any(type(k) is not CameraSample for k in keys):raise ValueError("validated shot plan, exact profile and reviewed bounds required; raw samples rejected")
    if keys.fps!=fps:raise ValueError("validated shot FPS changed")
    check=plan_shot(p,keys.recipe,keys.anchor,heading_deg=keys.heading_deg,scale=keys.scale,fps=keys.fps,duration_s=keys.duration_s,min_z=keys.min_z,obstacles=keys.obstacles,focus_pair=keys.focus_pair)
    if check!=keys:raise ValueError("camera samples/bounds differ from independently recomputed validated path")
    if type(fps) is not int or fps not in (24,25,30) or scene.render.fps!=fps or scene.render.fps_base!=1:raise ValueError("native camera/scene FPS must match")
    if any(not math.isclose(k.t,i/fps,abs_tol=1e-8) or not 18<=k.lens_mm<=90 or not .3<=k.focus_m<=100 for i,k in enumerate(keys)):raise ValueError("invalid sampled keys")
    if keys[-1].t<p.min_shot_seconds:raise ValueError("shot hold")
    for a,b in zip(keys,keys[1:]):
        if math.dist(a.pos,b.pos)*fps>p.camera_max_m_s+1e-7 or _camera_angle(a,b)*fps>p.camera_max_deg_s+1e-5:raise ValueError("unsafe camera samples")
    if bpy_module is None:import bpy as bpy_module
    bpy=bpy_module
    if tuple(bpy.app.version[:2])!=(4,3):raise ValueError("camera adapter requires tested Blender 4.3")
    from mathutils import Vector
    data=bpy.data.cameras.new(name);cam=bpy.data.objects.new(name,data);scene.collection.objects.link(cam)
    cam.rotation_mode="QUATERNION";data.dof.use_dof=p.depth_of_field;data.dof.aperture_fstop=p.fstop
    prior_q=None
    for i,k in enumerate(keys):
        f=i+1;cam.location=k.pos;q=(Vector(k.target)-Vector(k.pos)).to_track_quat("-Z","Y")
        if prior_q is not None and q.dot(prior_q)<0:q.negate()
        cam.rotation_quaternion=q;prior_q=q.copy()
        data.lens=k.lens_mm;data.dof.focus_distance=k.focus_m
        cam.keyframe_insert(data_path="location",frame=f);cam.keyframe_insert(data_path="rotation_quaternion",frame=f)
        data.keyframe_insert(data_path="lens",frame=f);data.keyframe_insert(data_path="dof.focus_distance",frame=f)
    for idblock in (cam,data):
        action=idblock.animation_data.action
        for fc in action.fcurves:
            for point in fc.keyframe_points:point.interpolation="LINEAR"
    # Render caller explicitly chooses this new camera. Existing camera/scene frame range unchanged.
    return cam

if __name__=="__main__":
    from cinematic_effects import VILLAGE
    keys=plan_shot(VILLAGE,"slow_reveal",(0,0,1.4))
    print(json.dumps({"recipe":"slow_reveal","native_fps":24,"samples":len(keys),"duration":keys[-1].t,
                      "first":keys[0].__dict__,"last":keys[-1].__dict__},indent=2))
