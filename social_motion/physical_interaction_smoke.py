"""No-network reproducible geometry probe; numeric output, not a rendered shot."""
from physical_interaction import *
import json,hashlib,time
from dataclasses import asdict
def digest(obj):return hashlib.sha256(json.dumps(obj,separators=(",",":"),sort_keys=True).encode()).hexdigest()
g=Scope("fictional_village","decorative_snow",True,True)
spec=Surface(points=81,seed=34,roughness_m=.008)
start=time.perf_counter(); base=surface_height(g,spec); base_s=time.perf_counter()-start
variant_spec=Surface(points=81,seed=34,roughness_m=.008,traces=(Trace(-.2,0,15),Trace(.15,.1,-20)))
start=time.perf_counter(); variant=surface_height(g,variant_spec); variant_s=time.perf_counter()-start
changed=sum(a!=b for x,y in zip(base,variant) for a,b in zip(x,y))
assert 0<changed<len(base)**2 and digest(variant)==digest(surface_height(g,variant_spec))
p=Scope("fictional_horror","lantern",True,True)
start=time.perf_counter(); keys=swing_keys(p,Swing(14,.6,.7,.5)); swing_s=time.perf_counter()-start
points=[asdict(x) for x in keys]
assert digest(points)==digest([asdict(x) for x in swing_keys(p,Swing(14,.6,.7,.5))])
print(json.dumps({"geometry_only":True,"actual_render_review":False,"grid_side":len(base),"changed_contact_samples":changed,
 "unchanged_samples":len(base)**2-changed,"baseline_sha256":digest(base),"variant_sha256":digest(variant),
 "keyframes":len(keys),"keyframe_sha256":digest(points),"baseline_elapsed_seconds":base_s,
 "variant_elapsed_seconds":variant_s,"swing_elapsed_seconds":swing_s,"publish_authorized":False},sort_keys=True))
