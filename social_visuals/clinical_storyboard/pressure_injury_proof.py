"""Original fictitious clinical-room character storyboard prototype.
Uses Blender + separately provided exact CC0 MPFB2 data and system assets.
No real patient, medical device readings, actual procedure, TTS or publication.
Run Blender in isolated config with MPFB2 v2.0.15 extension enabled.
"""
import bpy,math,os,sys,time,json
from pathlib import Path
from mathutils import Vector,Quaternion
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.targetservice import TargetService
ASSETS=Path(os.environ["CLINICAL_ASSETS"]).resolve()
OUT=Path(os.environ["CLINICAL_OUT"]).resolve();OUT.mkdir(exist_ok=True,parents=True)
WIDTH=int(os.environ.get("CLINICAL_WIDTH","720"));HEIGHT=WIDTH*16//9
def mat(name,c,rough=.5,metal=0,tex=False):
 m=bpy.data.materials.new(name);m.use_fake_user=True;m.use_nodes=True;m.diffuse_color=(*c,1)
 b=m.node_tree.nodes.get("Principled BSDF");b.inputs["Base Color"].default_value=(*c,1);b.inputs["Roughness"].default_value=rough;b.inputs["Metallic"].default_value=metal
 if tex:
  n=m.node_tree.nodes.new("ShaderNodeTexNoise");n.inputs["Scale"].default_value=95;n.inputs["Detail"].default_value=2
  bump=m.node_tree.nodes.new("ShaderNodeBump");bump.inputs["Strength"].default_value=.10;bump.inputs["Distance"].default_value=.018
  m.node_tree.links.new(n.outputs["Fac"],bump.inputs["Height"]);m.node_tree.links.new(bump.outputs["Normal"],b.inputs["Normal"])
 return m
def box(name,loc,size,m,bevel=.025,parent=None):
 bpy.ops.mesh.primitive_cube_add(size=2,location=loc);ob=bpy.context.object;ob.name=name;ob.scale=size
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);ob.data.materials.append(m)
 if bevel:
  r=ob.modifiers.new("Manufactured edge","BEVEL");r.width=bevel;r.segments=3
  ob.modifiers.new("Weighted normals","WEIGHTED_NORMAL")
 if parent:ob.parent=parent
 return ob
def ell(name,loc,size,m):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=16,location=loc);ob=bpy.context.object;ob.name=name;ob.scale=size;ob.data.materials.append(m)
 for p in ob.data.polygons:p.use_smooth=True
 return ob
def cyl(name,loc,r,depth,m):
 bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=r,depth=depth,location=loc);ob=bpy.context.object;ob.name=name;ob.data.materials.append(m)
 mod=ob.modifiers.new("Rounded edge","BEVEL");mod.width=min(.02,r*.2);mod.segments=3
 for p in ob.data.polygons:p.use_smooth=True
 return ob
def curve(name,pts,r,m):
 d=bpy.data.curves.new(name,"CURVE");d.dimensions="3D";d.resolution_u=12;d.bevel_depth=r;d.bevel_resolution=3
 s=d.splines.new("BEZIER");s.bezier_points.add(len(pts)-1)
 for b,p in zip(s.bezier_points,pts):b.co=p;b.handle_left_type="AUTO";b.handle_right_type="AUTO"
 o=bpy.data.objects.new(name,d);bpy.context.collection.objects.link(o);d.materials.append(m);return o
def text3d(name,body,loc,size,m,rot):
 bpy.ops.object.text_add(location=loc,rotation=rot);o=bpy.context.object;o.name=name;o.data.body=body;o.data.size=size;o.data.align_x="CENTER";o.data.align_y="CENTER";o.data.materials.append(m)
 return o
def add_light(name,pos,power,size,color,target=(0,0,1)):
 l=bpy.data.lights.new(name,"AREA");l.energy=power;l.shape="DISK";l.size=size;l.color=color
 ob=bpy.data.objects.new(name,l);bpy.context.collection.objects.link(ob);ob.location=pos;ob.rotation_euler=(Vector(target)-ob.location).to_track_quat("-Z","Y").to_euler()
def human(role,gender,age,skin,clothes,hair,clothmat):
 d=TargetService.get_default_macro_info_dict();d.update(gender=gender,age=age,weight=.45,muscle=.32,height=.53);d["race"]={"asian":.65,"caucasian":.15,"african":.20}
 body=HumanService.create_human(macro_detail_dict=d);body.name=role+" body"
 HumanService.set_character_skin(str(ASSETS/"skins"/skin/(skin+".mhmat")),body,skin_type="GAMEENGINE")
 # Stylized warm skin undertones over exact licensed skin texture. No real identity.
 for material in body.data.materials:
  if material and material.use_nodes:
   nodes=material.node_tree.nodes;links=material.node_tree.links
   for shader in [n for n in nodes if n.type=="BSDF_PRINCIPLED"]:
    bc=shader.inputs["Base Color"]
    if bc.is_linked:
     old=bc.links[0].from_socket;mix=nodes.new("ShaderNodeMixRGB");mix.blend_type="MULTIPLY";mix.inputs[0].default_value=.52;mix.inputs[2].default_value=(.78,.57,.43,1);links.new(old,mix.inputs[1]);links.new(mix.outputs[0],bc)
 for p in body.data.polygons:p.use_smooth=True
 rig=HumanService.add_builtin_rig(body,"game_engine");rig.name=role+" rig"
 children=[]
 for folder,name,kind in [("eyes","high-poly","Eyes"),("eyebrows","eyebrow001","Eyebrows"),("eyelashes","eyelashes01","Eyelashes"),("hair",hair,"Hair"),("clothes",clothes,"Clothes")]+([("clothes","shoes04","Clothes")] if role=="Nurse" else []):
  path=ASSETS/folder/name/(name+".mhclo")
  o=HumanService.add_mhclo_asset(str(path),body,asset_type=kind,subdiv_levels=0,material_type="GAMEENGINE")
  if name==clothes:
   # A logo-free original simple scrub-inspired uniform tint over CC0 garment geometry.
   o.data.materials.clear();o.data.materials.append(clothmat)
   # Preserve original garment seam/fold normal details, not graphic texture/logos.
   normal_path=ASSETS/"clothes"/name/(name+"_normal.png")
   if normal_path.is_file():
    nodes=clothmat.node_tree.nodes; links=clothmat.node_tree.links
    image=nodes.new("ShaderNodeTexImage"); image.image=bpy.data.images.load(str(normal_path),check_existing=True); image.image.colorspace_settings.name="Non-Color"
    normal=nodes.new("ShaderNodeNormalMap");normal.inputs["Strength"].default_value=.60;links.new(image.outputs["Color"],normal.inputs["Color"]);links.new(normal.outputs["Normal"],nodes.get("Principled BSDF").inputs["Normal"])
  elif name=="shoes04":
   o.data.materials.clear();o.data.materials.append(shoe_mat)
  children.append(o)
 # Add smooth subdivision after skinning; clean body regions masked by clothes.
 sub=body.modifiers.new("Smooth clinical mannequin","SUBSURF");sub.levels=1;sub.render_levels=1
 return body,rig,children
def aim(rig,name,direction):
 b=rig.pose.bones[name];b.rotation_mode="QUATERNION";b.rotation_quaternion=Quaternion((1,0,0,0));bpy.context.view_layer.update()
 q=b.matrix.to_quaternion();vec=q@Vector((0,1,0))
 target=Vector(direction).normalized();dq=vec.rotation_difference(target)
 b.rotation_quaternion=q.inverted()@dq@q;bpy.context.view_layer.update()
def reset(rig):
 for b in rig.pose.bones:
  b.rotation_mode="QUATERNION";b.rotation_quaternion=Quaternion((1,0,0,0));b.location=(0,0,0);b.scale=(1,1,1)
 bpy.context.view_layer.update()
def pose_standing(r,scene,t):
 reset(r);u=t*t*(3-2*t)
 if scene==2:
  # Both hands in front of torso near a hand-hygiene dispenser, no exact technique claim.
  a=(.20,-.45,-.40);b=(-.20,-.45,-.40);fa=(-.28,-.6,.15);fb=(.28,-.6,.15)
 elif scene==0:
  a=(.18,-.25,-.83);b=(-.25,-.25-.28*u,-.68+.38*u);fa=(.05,-.32,-.82);fb=(.10,-.68,-.30+.65*u)
 elif scene==1:
  a=(.20,-.28,-.79);b=(-.35,-.5,-.32);fa=(.02,-.25,-.75);fb=(.08,-.86,-.22)
 elif scene==3:
  a=(.25,-.31,-.75);b=(-.26,-.42,-.52);fa=(.05,-.45,-.55);fb=(.12,-.81,-.16+.08*u)
 else:
  a=(.26,-.15,-.8);b=(-.25,-.3,-.6);fa=(-.09,-.45,-.62);fb=(.19,-.76,.02)
 for n,d in [("upperarm_l",a),("lowerarm_l",fa),("upperarm_r",b),("lowerarm_r",fb)]:aim(r,n,d)
 # Deliberate gaze/head tilt, not lip-sync.
 r.pose.bones["head"].rotation_quaternion=Quaternion(Vector((0,0,1)),.055*math.sin(t*math.pi))
 bpy.context.view_layer.update()
def pose_patient(r):
 reset(r)
 # Supported seated patient on bed, legs resting along mattress, no procedure.
 for n,d in [("thigh_l",(.03,-.98,-.12)),("calf_l",(-.02,-1,-.03)),("thigh_r",(-.03,-.98,-.12)),("calf_r",(.02,-1,-.03)),
             ("upperarm_l",(.23,-.15,-.93)),("lowerarm_l",(-.08,-.90,-.20)),("upperarm_r",(-.23,-.15,-.93)),("lowerarm_r",(.08,-.90,-.20))]:aim(r,n,d)
def glove_faces(body):
 # Original material styling placed only on hand/finger weighted polygons.
 # This is illustrative glove coloring, not a physically accurate glove fit/technique.
 names={g.index for g in body.vertex_groups if any(g.name.startswith(q) for q in ("hand_","index_","middle_","ring_","pinky_","thumb_"))}
 selected=[]
 for p in body.data.polygons:
  if sum(sum(g.weight for g in body.data.vertices[v].groups if g.group in names)>.65 for v in p.vertices)>=len(p.vertices)-1:selected.append(p.index)
 return selected
def apply_gloves(gloved):
 for j in glove_indices:nurse_body.data.polygons[j].material_index=glove_index if gloved else 0
def cam_view(pos,target,lens):
 cam.location=pos;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat("-Z","Y").to_euler();cam.data.lens=lens
def soften_hand(r,side,amount,curl):
 # Work in rig-controlled world directions; preserve natural thumb separation.
 hb=r.pose.bones["hand_"+side];hand=(hb.tail-hb.head).normalized()
 for digit in ("index","middle","ring","pinky"):
  b=r.pose.bones[f"{digit}_01_{side}"];current=(b.tail-b.head).normalized()
  aim(r,b.name,(current*(1-amount)+hand*amount))
  for joint in ("02","03"):
   b=r.pose.bones.get(f"{digit}_{joint}_{side}")
   if b:
    b.rotation_mode="QUATERNION"
    # Small local flex only, never full fist or clinical contact.
    b.rotation_quaternion=Quaternion((1,0,0),curl*(1.0 if side=="l" else -1.0))
 bpy.context.view_layer.update()
def pose_reclining(r,u):
 reset(r)
 # Limbs beside torso, fully clothed fictional patient; not a repositioning demonstration.
 for n,d in [("thigh_l",(.04,.055,-1)),("calf_l",(.015,.075,-1)),("thigh_r",(-.04,.055,-1)),("calf_r",(-.015,.075,-1)),("upperarm_l",(.15,.025,-.98)),("lowerarm_l",(-.025,.01,-.99)),("upperarm_r",(-.15,.025,-.98)),("lowerarm_r",(.025,.01,-.99))]:aim(r,n,d)
 for side in ("l","r"):soften_hand(r,side,.22,.11)
 # Tiny head response to the nurse; no unsupported facial or lip-sync claim.
 r.pose.bones["head"].rotation_quaternion=Quaternion((0,0,1),.035+.025*u)
 bpy.context.view_layer.update()
def scene_pose(i,t):
 u=t*t*(3-2*t)
 # An establishing conversational gesture, heel observation, quiet cutaway, mobility-risk overview, chart review.
 poses=[
  ((-.47,.43,0),.35,(.22,-.18,-.84),(-.23,-.44,-.60+.12*u),(.025,-.38,-.65),(.05,-.73,.07+.11*u)),
  ((-.55,.10,0),.28,(.17,-.15,-.91),(-.25,-.28,-.75),(.035,-.30,-.88),(.02,-.50,-.47+.08*u)),
  ((-.47,.43,0),.35,(.16,-.13,-.94),(-.16,-.13,-.94),(.01,-.10,-.96),(.01,-.10,-.96)),
  ((-.51,.43,0),.35,(.22,-.18,-.84),(-.24,-.34,-.72),(.025,-.38,-.65),(.035,-.58,-.25+.09*u)),
  ((-.65,.35,0),.25,(.22,-.18,-.84),(-.24,-.40,-.55),(.05,-.38,-.72),(.10,-.65,-.37+.08*u))]
 loc,yaw,da,db,fa,fb=poses[i]
 nurse_rig.location=loc;nurse_rig.rotation_euler=(0,0,math.pi*yaw)
 reset(nurse_rig)
 for n,d in [("upperarm_l",da),("lowerarm_l",fa),("upperarm_r",db),("lowerarm_r",fb)]:aim(nurse_rig,n,d)
 for side in ("l","r"):soften_hand(nurse_rig,side,.30,.16)
 # Attention shifts gently toward the patient or the chart, no eye animation unsupported by this rig.
 nurse_rig.pose.bones["head"].rotation_quaternion=Quaternion((1,0,0),(.25 if i in (1,4) else .10)+.04*u)@Quaternion((0,0,1),-.025*u)
 apply_gloves(False)
 patient_rig.rotation_euler=(0,0,0);pose_reclining(patient_rig,u)
 patient_rig.rotation_euler=(-math.pi/2,0,0);patient_rig.location=(.40,-.83,.96)
 bpy.context.view_layer.update()
 # Camera choices are role-specific: establish -> heel contact -> isolated mechanism -> whole patient -> care-plan payoff.
 cameras=[
 ((1.68,-1.49,2.24),(-.05,.43,1.10),40),
 ((1.36,-1.24,1.67),(.38,-.66,.89),48),
 ((5.75,-3.5,2.25),(5.2,0,1.05),45),
 ((1.62,-1.66,3.14),(.40,-.05,.94),36),
 ((-.98,-1.60,1.78),(-.37,.30,1.12),40)]
 pos,target,lens=cameras[i]
 # One eased, deliberately small movement per beat. Isolated cutaway pushes forward instead of orbiting.
 if i==2:pos=(pos[0],pos[1]+.13*u,pos[2])
 else:pos=(pos[0]-.09*u,pos[1]+.075*u,pos[2]+.012*u)
 cam_view(pos,target,lens)
 bpy.context.view_layer.update()
def build_room():
 # A fictitious private room, sterile technique not demonstrated; screen is blank.
 box("Warm vinyl floor",(0,0,-.08),(3.0,3.0,.08),floor,0)
 box("Back wall",(0,2.45,1.55),(3.0,.10,1.6),wall,0)
 box("Side wall",(-2.85,.0,1.55),(.1,2.5,1.6),wall,0)
 # Open-top miniature stage removes accidental ceiling obstruction in overhead shot.
 box("Wall rail",(0,2.30,1.05),(2.8,.035,.055),teal)
 box("Wall equipment panel",(-.55,2.29,1.55),(.46,.035,.095),white)
 for j in range(3):box("Unmarked service socket",(-.83+.26*j,2.25,1.55),(.065,.008,.042),neutral,.008)
 # tall diffuse window+frosted frosted panes
 box("Window light panel",(1.25,2.30,2.0),(.80,.03,.79),window,.015)
 for x in (.45,1.25,2.05):box("Window mullion",(x,2.25,2),(.02,.025,.80),white)
 box("Window sill",(1.25,2.22,1.18),(.86,.12,.025),white)
 # Bed and mattress with softly rounded rail and castors.
 X=.40;Y=.00
 box("Bed base",(X,Y,.48),(.49,.94,.055),neutral,.055)
 box("Mattress",(X,Y,.77),(.51,.98,.105),white,.075)
 box("Headboard",(X,1.03,.90),(.53,.055,.37),teal,.055)
 box("Footboard",(X,-1.03,.68),(.52,.055,.24),teal,.04)
 for x in (X-.38,X+.38):
  for y in (-.76,.76):
   cyl("Bed leg",(x,y,.25),.055,.38,steel);ell("Castor",(x,y,.095),(.075,.075,.075),dark)
 for y in (-.65,.16,.73):cyl("Far rail post",(X+.49,y,.95),.025,.31,steel)
 curve("Far rail",[(X+.49,-.75,1.05),(X+.49,-.28,1.09),(X+.49,.18,1.08),(X+.49,.73,1.04)],.025,steel)
 pillow=box("Horizontal patient pillow",(X,.78,.92),(.35,.22,.075),linen,.065)
 # Covered patient below shoulders; no wound exposed.
 # Clothed reclining adult remains uncovered in the illustration; no floating blanket.
 # No exposed wounds or clinical handling.
 # Assessment trolley only, context-specific. No old dressing or glove props.
 box("Trolley base",(-.52,-.65,.86),(.30,.28,.025),steel,.04)
 for x in (-.75,-.29):
  for y in (-.88,-.42):cyl("Trolley leg",(x,y,.43),.025,.80,steel)
 # Original clipboard with a generic heading and empty rule lines; no private data.
 board=box("Risk assessment clipboard",(-.52,-.62,.922),(.185,.225,.018),teal,.015)
 box("Blank assessment sheet",(-.52,-.62,.945),(.164,.202,.008),linen,.006)
 box("Clipboard clip",(-.52,-.435,.962),(.072,.025,.012),steel,.010)
 text3d("Generic assessment label","RISK ASSESSMENT",(-.52,-.504,.955),.027,dark,(0,0,0))
 for j in range(4):box("Empty chart rule",(-.52,-.56-.058*j,.956),(.124,.002,.001),neutral,.001)
 # Sink against left wall, dispenser near basin. No fake clinical instructions.
 box("Sink cabinet",(-2.05,.95,.43),(.36,.45,.43),teal,.045)
 box("Sink top",(-2.05,.95,.89),(.40,.50,.055),white,.045)
 box("Sink basin",(-2.05,.95,.951),(.24,.31,.008),steel,.03)
 curve("Faucet",[(-2.28,.95,.97),(-2.28,.95,1.20),(-2.18,.95,1.24),(-2.08,.95,1.15)],.027,steel)
 box("Dispenser",(-2.03,1.35,1.10),(.08,.08,.15),white,.025)
 cyl("Pump stem",(-2.03,1.35,1.27),.025,.07,teal)
 box("Pump nozzle",(-2.03,1.30,1.31),(.055,.08,.02),teal,.01)
 # Other ward props, blank monitor, curtain folds, small cabinet.
 box("Wall framed calm print",(-1.55,2.23,2.13),(.27,.025,.34),teal,.025)
 box("Wall framed abstract leaf",(-1.55,2.196,2.13),(.239,.004,.309),linen,.013)
 for j in range(3):ell("Abstract botanical wall detail",(-1.58+.055*j,2.188,2.01+.10*j),(.045,.006,.095),curtain)
 box("Bed side drawer handle",(1.08,.58,.63),(.10,.025,.014),steel,.012)
 box("Bed side lower drawer handle",(1.08,.58,.34),(.10,.025,.014),steel,.012)
 box("Bedside cabinet",(1.08,.93,.44),(.27,.34,.44),white,.045)
 box("Blank monitor",(1.19,.96,1.24),(.20,.07,.16),dark,.025);box("Monitor screen",(1.19,.883,1.24),(.17,.005,.13),screen,.012)
 box("Monitor stand",(1.19,.96,.99),(.045,.045,.12),steel)
 box("Privacy rail",(2.24,1.3,2.55),(.035,1.09,.035),steel)
 for j in range(15):
  y=.25+j*.139;box("Curtain fold",(2.26+.025*math.sin(j*math.pi/2),y,1.62),(.058,.083,.89),curtain,.055)
 # Original qualitative non-gory cutaway: pressure may reduce local vessel caliber, not quantified flow.
 modelmat=mat("Tissue warm cross section",(.76,.43,.35),.68);upper=mat("Skin warm cut surface",(.81,.58,.48),.58);vessel=mat("Blood vessel stylized",(.56,.09,.13),.47)
 box("Tissue study platform",(5.2,0,.62),(.85,.57,.085),teal,.04)
 box("Qualitative soft tissue",(5.2,0,.95),(.70,.43,.24),modelmat,.07)
 box("Skin surface left",(4.85,0,1.22),(.29,.43,.055),upper,.05)
 box("Skin surface compressed",(5.48,0,1.14),(.34,.43,.04),upper,.045)
 cap=curve("Qualitative continuous vessel",[(4.60,-.446,.98),(4.86,-.446,.98),(5.08,-.446,.95),(5.22,-.446,.91),(5.42,-.446,.91),(5.64,-.446,.95),(5.80,-.446,.98)],.038,vessel)
 for point, radius in zip(cap.data.splines[0].bezier_points, (1,1,.77,.43,.43,.77,1)):point.radius=radius
 box("Qualitative pressure load", (5.48,0,1.32),(.35,.32,.13),neutral,.04)
 box("Model backdrop",(5.2,1.4,1.45),(1.65,.10,1.45),wall,0)
 text3d("Pressure load label","PRESSURE",(5.48,-.329,1.32),.047,dark,(math.pi/2,0,0))
 text3d("Qualitative diagram label","BLOOD VESSEL",(5.2,-.58,.66),.050,white,(math.pi/2,0,0))
 add_light("Model key",(5,-2,3.1),340,2.2,(1,.88,.78),(5.2,0,1.05));add_light("Model fill",(7.2,0,2.6),130,1.8,(.82,.93,1),(5.2,0,1.05))
 # Scene light balanced, no exaggerated vignette.
 # Upstream 3d-lighting: dominant warm directional key, restrained cool window and low fill; receiving planes checked in actual render.
 add_light("Large soft window",(1.55,1.70,2.60),235,1.65,(.77,.90,1),(.0,.35,1.05))
 add_light("Warm clinical key",(-1.85,-1.25,2.75),345,1.80,(1,.88,.72),(.0,.30,1.05))
 add_light("Restrained fill",(.35,-2.50,2.20),82,2.4,(.94,.96,1),(.0,.25,1.05))
def run():
 global floor,wall,teal,window,white,neutral,linen,blanket,blanket2,steel,dark,amber,screen,curtain,shoe_mat,nurse_body,nurse_rig,patient_rig,glove_indices,glove_index,cam
 # Do not reset factory settings after extension initialization.
 bpy.ops.object.select_all(action="SELECT");bpy.ops.object.delete(use_global=False)
 floor=mat("Warm non-slip vinyl",(.34,.32,.28),.76,tex=True);wall=mat("Quiet ivory",(.83,.79,.70),.88,tex=True)
 teal=mat("Clinical teal",(.09,.31,.34),.44);window=mat("Frosted pane",(.57,.76,.83),.18);white=mat("Medical polymer",(.81,.87,.85),.38)
 neutral=mat("Bed structure",(.42,.49,.49),.45);linen=mat("Pillow fabric",(.78,.84,.83),.85,tex=True)
 blanket=mat("Muted blue blanket",(.28,.45,.54),.82,tex=True);blanket2=mat("Folded blanket",(.33,.51,.60),.82,tex=True)
 steel=mat("Brushed metal",(.50,.60,.63),.32,.6);dark=mat("Charcoal",(.055,.075,.08),.5);amber=mat("Separated used tray",(.64,.32,.11),.5)
 screen=mat("Monitor standby",(.045,.08,.09),.24);curtain=mat("Woven privacy curtain",(.46,.64,.61),.9,tex=True)
 shoe_mat=mat("Clean dark shoes",(.08,.12,.14),.62)
 scrub=mat("Nurse plain teal scrubs",(.018,.21,.24),.78,tex=True);gown=mat("Patient neutral gown-style clothing",(.43,.59,.66),.73,tex=True)
 glove=mat("Illustrative blue gloves",(.035,.28,.57),.35)
 nurse_body,nurse_rig,nurse_children=human("Nurse",0,.45,"young_asian_female","female_casualsuit01","ponytail01",scrub)
 patient_body,patient_rig,patient_children=human("Patient",1,.64,"middleage_asian_male","male_casualsuit04","short04",gown)
 # No floating role badge: teal scrubs and bedside context identify the nurse.
 nurse_body.data.materials.append(glove);glove_index=len(nurse_body.data.materials)-1;glove_indices=glove_faces(nurse_body)
 if not glove_indices:raise RuntimeError("glove hand material selection failed")
 build_room()
 sc=bpy.context.scene;cd=bpy.data.cameras.new("Portrait clinical camera");cam=bpy.data.objects.new("Portrait clinical camera",cd);sc.collection.objects.link(cam);sc.camera=cam
 # Prefer actual EEVEE. CPU Cycles fallback is explicit, not carried into live publisher.
 sc.render.engine=os.environ.get("CLINICAL_ENGINE","CYCLES")
 if sc.render.engine=="CYCLES":
  sc.cycles.device="CPU";sc.cycles.samples=int(os.environ.get("CLINICAL_SAMPLES","12"));sc.cycles.use_denoising=False;sc.cycles.max_bounces=4
 else:
  if hasattr(sc.eevee,"taa_render_samples"):sc.eevee.taa_render_samples=int(os.environ.get("CLINICAL_SAMPLES","16"))
 sc.render.resolution_x=WIDTH;sc.render.resolution_y=HEIGHT;sc.render.resolution_percentage=100;sc.render.image_settings.file_format="PNG"
 sc.world.color=(.07,.08,.09);sc.view_settings.view_transform="AgX";sc.view_settings.exposure=-.48;sc.render.threads_mode="FIXED";sc.render.threads=6
 mode=os.environ.get("CLINICAL_MODE","sheet");start=time.monotonic();frames=[]
 if mode=="gltf-bench":
  # Actual continuous bone-pose and camera keyframes, baked by the Blender glTF
  # exporter (not frame-panning or image interpolation). One original shot.
  sc.render.fps=24;sc.frame_start=1;sc.frame_end=360
  chosen=tuple(int(x) for x in os.environ["CLINICAL_SHOTS"].split(",")) if "CLINICAL_SHOTS" in os.environ else tuple(range(5))
  span=48 if "CLINICAL_SHOTS" in os.environ else 72
  sc.frame_end=span*len(chosen)
  for index,shot in enumerate(chosen):
   for offset in (0,span//3-1,2*span//3-1,span-1):
    f=1+index*span+offset;sc.frame_set(f);scene_pose(shot,offset/(span-1));cam.data.lens=40
    for rig in (nurse_rig,patient_rig):
     rig.keyframe_insert(data_path="location",frame=f);rig.keyframe_insert(data_path="rotation_euler",frame=f)
     for b in rig.pose.bones:b.keyframe_insert(data_path="rotation_quaternion",frame=f)
    cam.keyframe_insert(data_path="location",frame=f);cam.keyframe_insert(data_path="rotation_euler",frame=f)
  sc.frame_set(1)
  bpy.ops.export_scene.gltf(filepath=str(OUT/"clinical-shot.glb"),export_format="GLB",export_cameras=True,export_lights=False,export_animations=True,export_animation_mode="SCENE",export_force_sampling=True,export_apply=True)
  receipt={"schema":1,"mode":"rigged_gltf_benchmark","seconds":time.monotonic()-start,"duration_frames":sc.frame_end,"fps":24,"nurse_rig_bones":len(nurse_rig.pose.bones),"patient_rig_bones":len(patient_rig.pose.bones),"actual_tts":False,"publication_allowed":False,"preview_only":True}
  (OUT/"render-receipt.json").write_text(json.dumps(receipt,indent=2)+"\n")
  print("CLINICAL_GLTF_PROOF",json.dumps(receipt),flush=True);return
 for i in (tuple(int(x) for x in os.environ["CLINICAL_SHOTS"].split(",")) if "CLINICAL_SHOTS" in os.environ else range(5)):
  for j,t in enumerate((.2,.8) if mode=="motion-sheet" else (.65,)):
   scene_pose(i,t);sc.render.filepath=str(OUT/f"shot-{i+1}-{j+1}.png")
   bpy.ops.render.render(write_still=True);frames.append(sc.render.filepath)
   print("CLINICAL_FRAME",i,j,time.monotonic()-start,flush=True)
 receipt={"schema":1,"native":[WIDTH,HEIGHT],"renderer":sc.render.engine,"frames":len(frames),"seconds":time.monotonic()-start,"nurse_rig_bones":len(nurse_rig.pose.bones),"patient_rig_bones":len(patient_rig.pose.bones),"glove_material_faces":len(glove_indices),"actual_tts":False,"publication_allowed":False,"preview_only":True}
 (OUT/"render-receipt.json").write_text(json.dumps(receipt,indent=2)+"\n")
 print("CLINICAL_RENDER_PROOF",json.dumps(receipt),flush=True)
if __name__=="__main__":run()

