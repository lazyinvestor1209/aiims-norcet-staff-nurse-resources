import bpy,sys,json
from dataclasses import replace
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cinematic_effects import VILLAGE
from cinematic_shots import plan_shot, create_blender_camera, RECIPES
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s["justmockai_effects_disposable_preview"]=True
for name in RECIPES:
 kw={"focus_pair":(.6,3.8)} if name=="rack_focus" else {}
 keys=plan_shot(VILLAGE,name,(0,0,1.4),**kw)
 before=len(s.objects)
 try:
  create_blender_camera(s,VILLAGE,keys.samples,name="Rejected raw path",disposable_preview=True,bpy_module=bpy);raise AssertionError("raw path bypass")
 except ValueError:assert len(s.objects)==before
 forged=replace(keys,min_z=99.)
 try:
  create_blender_camera(s,VILLAGE,forged,name="Rejected forged path",disposable_preview=True,bpy_module=bpy);raise AssertionError("forged floor bypass")
 except ValueError:assert len(s.objects)==before
 c=create_blender_camera(s,VILLAGE,keys,name="Original FX "+name,disposable_preview=True,bpy_module=bpy)
 assert len(c.animation_data.action.fcurves)>0
 assert all(k.interpolation=="LINEAR" for fc in c.animation_data.action.fcurves for k in fc.keyframe_points)
 assert s.camera is None
 print("SHOT_PASS",name,len(keys),keys[-1].t,flush=True)
print("All 10 original camera paths materialized; no render or source changes.",flush=True)
