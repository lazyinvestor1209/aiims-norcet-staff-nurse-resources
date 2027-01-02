"""Opt-in deterministic decorative interaction plan for original disposable scenes.

No Blender import, external assets, renderer mutation, clinical/map changes,
provider, publisher or physically validated simulation claims. Values are local
metres, degrees, seconds. Caller may apply to separately tagged preview props.
"""
from dataclasses import dataclass
import math
import random

VERSION = "cosmetic-physical-v1"
ALLOWED_SCENES = ("fictional_horror", "fictional_village", "original_neutral_prop")
PROTECTED_ROLES = ("clinical", "official_map", "geographic_dem", "educational_overlay")
ALLOWED_TARGETS = ("decorative_snow", "decorative_dirt", "lantern", "door", "cloth", "decorative_hanger")

def _num(x, lo, hi):
    return type(x) in (float,int) and math.isfinite(x) and lo <= x <= hi

def _require(ok, why):
    if not ok: raise ValueError(why)

@dataclass(frozen=True)
class Scope:
    scene: str
    target: str
    disposable_preview: bool
    original_noncritical: bool
    factual_geometry: bool = False
    protected_overlay: bool = False

def check_scope(s, targets):
    _require(type(s) is Scope and s.scene in ALLOWED_SCENES and s.target in targets
             and s.target in ALLOWED_TARGETS and s.disposable_preview is True
             and s.original_noncritical is True and s.factual_geometry is False
             and s.protected_overlay is False, "explicit original noncritical preview only")
    return s

@dataclass(frozen=True)
class Budget:
    fps: int = 30
    seconds: float = 5
    sample_limit: int = 241
    trace_limit: int = 12
    surface_grid_max: int = 81

def _budget(b):
    _require(type(b) is Budget and type(b.fps) is int and 24 <= b.fps <= 30
             and _num(b.seconds, .5, 8) and type(b.sample_limit) is int and 13 <= b.sample_limit <= 241
             and round(b.fps*b.seconds)+1 <= b.sample_limit
             and type(b.trace_limit) is int and 0 <= b.trace_limit <= 12
             and type(b.surface_grid_max) is int and 9 <= b.surface_grid_max <= 81,
             "bounded native preview budget")
    return b

@dataclass(frozen=True)
class Swing:
    # Dampened rotational secondary motion, not a rigid-body collision simulation.
    angle_deg: float
    frequency_hz: float
    damping_per_sec: float
    start_s: float = 0
    phase_rad: float = math.pi/2

@dataclass(frozen=True)
class Key:
    frame: int
    seconds: float
    angle_deg: float

def swing_keys(scope, swing, budget=Budget()):
    check_scope(scope, ("lantern","door","cloth","decorative_hanger")); b=_budget(budget)
    _require(type(swing) is Swing and _num(swing.angle_deg, 0, 18)
             and _num(swing.frequency_hz,.2,2.0) and _num(swing.damping_per_sec,.25,4)
             and _num(swing.start_s,0,b.seconds) and _num(swing.phase_rad,0,2*math.pi),
             "bounded decorative swing")
    # Zero before impact onset; ramp smoothly over <=1/4 cycle, then damp.
    # Angle relative to authored parent pivot, never changes mesh/coordinates.
    ramp=min(.20,.25/swing.frequency_hz)
    rows=[]
    for frame in range(round(b.fps*b.seconds)+1):
        t=frame/b.fps; dt=t-swing.start_s
        if dt <= 0: value=0.0
        else:
            u=min(1.,dt/ramp)
            value=swing.angle_deg*u*u*(3-2*u)*math.exp(-swing.damping_per_sec*dt)*math.sin(2*math.pi*swing.frequency_hz*dt+swing.phase_rad)
        rows.append(Key(frame,t,value))
    return tuple(rows)

@dataclass(frozen=True)
class Trace:
    x: float
    y: float
    yaw_deg: float
    length_m: float = .24
    width_m: float = .10
    depth_m: float = .016

@dataclass(frozen=True)
class Surface:
    extent_m: float = 2.0
    points: int = 41
    seed: int = 23
    roughness_m: float = .005
    traces: tuple = ()

def surface_height(scope,surface,budget=Budget()):
    """Sample a small original plane only. Return immutable rows for mesh preview.

    Cosmetic height field, not terrain erosion nor real footprints/forensics.
    Footprints are shallow oval contact traces (no replicated shoe tread).
    """
    check_scope(scope,("decorative_snow","decorative_dirt")); b=_budget(budget)
    _require(type(surface) is Surface and _num(surface.extent_m, .5, 4)
             and type(surface.points) is int and 9 <= surface.points <= b.surface_grid_max
             and type(surface.seed) is int and 0 <= surface.seed <= 2**32-1
             and _num(surface.roughness_m,0,.02) and type(surface.traces) is tuple
             and len(surface.traces)<=b.trace_limit,"bounded local decorative ground")
    half=surface.extent_m/2
    for t in surface.traces:
        _require(type(t) is Trace and _num(t.x,-half,half) and _num(t.y,-half,half)
                 and _num(t.yaw_deg,-180,180) and _num(t.length_m,.12,.35)
                 and _num(t.width_m,.06,.18) and _num(t.depth_m,0,.03)
                 and max(abs(t.x),abs(t.y))+max(t.length_m,t.width_m)/2<=half,
                 "bounded trace within original plane")
    rng=random.Random(surface.seed); phases=[rng.uniform(0,2*math.pi) for _ in range(3)]
    result=[]
    for j in range(surface.points):
        y=-half+2*half*j/(surface.points-1)
        row=[]
        for i in range(surface.points):
            x=-half+2*half*i/(surface.points-1)
            z=surface.roughness_m*(math.sin(5*x+phases[0])+math.cos(7*y+phases[1])+math.sin(11*x+9*y+phases[2]))/3
            # Use deepest contact, not additive overlap; limited local distortion.
            contact=0.
            for t in surface.traces:
                a=math.radians(t.yaw_deg);dx=x-t.x;dy=y-t.y
                u=(dx*math.cos(a)+dy*math.sin(a))/(t.length_m/2)
                v=(-dx*math.sin(a)+dy*math.cos(a))/(t.width_m/2)
                r=u*u+v*v
                contact=max(contact,t.depth_m*max(0,1-r)**2)
            row.append(round(z-contact,8))
        result.append(tuple(row))
    return tuple(result)

def profile_receipt(*,baseline_seconds,variant_seconds,native_frames,changed_effects,
                    verified_same_source,overlays_readable,actual_frame_reviewed):
    """Manual QA receipt; timing delta alone never establishes visual merit."""
    _require(_num(baseline_seconds,.001,120) and _num(variant_seconds,.001,120)
             and type(native_frames) is int and 3<=native_frames<=241
             and type(changed_effects) is tuple and len(changed_effects)==1
             and changed_effects[0] in ("surface_detail","contact_traces","secondary_motion")
             and verified_same_source is True and overlays_readable is True
             and actual_frame_reviewed is True,"single-effect verified native A/B required")
    return {"version":VERSION,"effect":changed_effects[0],"seconds":variant_seconds,
            "wall_ratio":variant_seconds/baseline_seconds,
            "within_1_5x_preview_budget":variant_seconds<=1.5*baseline_seconds,
            "publish_authorized":False}
