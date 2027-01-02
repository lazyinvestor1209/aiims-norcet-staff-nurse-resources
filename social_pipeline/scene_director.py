"""Offline scene director: reviewed upstream guidance -> bounded shot plan.

No provider, asset fetch, execution of generated instructions, rendering or
publication. Existing source/script admission remains authoritative.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import re
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
# Git blob pins of exact installed MIT text, not executable remote instructions.
SKILLS = {
    ".agents/skills/3d-art-director/SKILL.md": "31bc7847cd4424e937eec4ab3348b1895a5f430c",
    ".agents/skills/3d-materials/SKILL.md": "37426eb5ab8e879adf9fb2930be97c7d465d1bf6",
    ".agents/skills/3d-lighting/SKILL.md": "40811dc7e72669a5ff0215362f19cca8e97e8e77",
    ".agents/skills/3d-composition/SKILL.md": "d682aa09cdd7c770ad68eb3e41a58f617110af4a",
    ".agents/skills/animation-principles/SKILL.md": "7234e0e4f64d4fbfb67eb56626b379c3a2eb584f",
    ".agents/skills/motion-art-direction/SKILL.md": "70c5f92e106c0a2180f958488a4de245005f1f7e",
    ".agents/skills/shot-composition/SKILL.md": "90723872d1284c0da7d7d3fa5e675104d79788b5",
    ".agents/skills/beat-sync-editing/SKILL.md": "8aff45b32cf7a9e614ec096ef219b5f88b6c4492",
    "social_motion/vendor_skills/batch2/iart-map-animation/SKILL.md": "e9d23902bd12257986ba18bb25eada97a5186071",
    "social_motion/vendor_skills/batch2/manim/SKILL.md": "e6477de463d8961b4ed5a4a610d2720c5d40c53e"
}
BASE_SKILLS = tuple(SKILLS)[:8]
MAP_SKILL, MATH_SKILL = tuple(SKILLS)[8:]
CHANNELS = {
    "nursing": {"clinical", "anatomy", "recruitment", "quiz"},
    "exams": {"map", "history", "recruitment", "quant", "science", "quiz"},
    "space": {"space", "science"},
    "software": {"software", "quant", "science"},
    "story": {"story"},
}
# A fixed visual grammar, not copied prompts or external assets.
# (setting, three/four-stage visual narrative, material, lighting, effect vocabulary)
STYLE = {
 "clinical": ("clinical room with nurse, patient and relevant equipment",
             ("establish nurse and patient", "demonstrate the relevant action",
              "show relevant close-up and reaction", "return to nurse-patient context"),
             "matte fabric, plausible skin and clean equipment", "soft neutral clinical key",
             ("PBR materials", "subtle contact shadows")),
 "anatomy": ("anatomical cutaway in an uncluttered clinical visualization",
             ("establish organ within body", "isolate the relevant anatomical landmark",
              "trace source-reviewed process with directional and textual cues", "return to whole organ and distinguish states"),
             "restrained tissue surface detail, clear schematic if appropriate", "soft dominant key, readable sectional surfaces",
             ("PBR materials", "restrained particle simulation")),
 "map": ("source-aligned geographic map, region context before local detail",
         ("establish wider region", "zoom toward relevant source-verified feature",
          "trace the verified route or terrain relationship", "return to contextual map with a concise label"),
         "shaded relief and legible vector labels", "neutral terrain shading",
         ("shaded relief", "restrained terrain displacement")),
 "history": ("evidence-based period reconstruction with clear reconstruction label",
             ("establish place and era", "isolate a source-supported event or object",
              "show chronology or contrast without inventing dialogue", "resolve with verified date or consequence"),
             "era-appropriate wood, stone, cloth and metal only when supported", "motivated natural light",
             ("PBR materials", "restrained atmosphere")),
 "recruitment": ("neutral original workplace/notice context, no fake official screenshot",
                 ("establish who the verified update concerns", "reveal source-bound notice detail",
                  "highlight verified dates or steps", "show official source and actionable next step"),
                 "neutral readable document and relevant props", "clean soft light",
                 ("minimal surface detail", "clean type")),
 "quant": ("clean original geometric visualization",
           ("show problem and quantities", "isolate relationship",
            "demonstrate transformation with stable identities", "reveal result and check"),
           "matte high-contrast solids", "even diagram lighting",
           ("precise geometry", "minimal labels")),
 "science": ("original mechanism visualization",
             ("macro view of visible mechanism", "demonstrate the failure or contrast if fact-supported",
              "reveal the hidden mechanism or causal relationship", "show the resulting action"),
             "physically plausible surfaces", "single key reveals shape",
             ("PBR materials", "sectional cutaway")),
 "space": ("original planetary or stellar visualization, illustrative scale when not actual",
           ("establish spatial context", "isolate object and lighting direction",
            "demonstrate source-verified relative motion or mechanism", "return to wide context and payoff"),
           "plausible procedural planetary surface", "source-correct illumination",
           ("PBR materials", "restrained HDR bloom")),
 "software": ("original architecture/data-flow illustration",
              ("show input and system context", "isolate failing or relevant component",
               "reveal the source-verified state transition", "show resulting output"),
              "matte diagram surfaces; readable code only if reviewed", "even display lighting",
              ("clean geometry", "data-flow trace")),
 "story": ("original fictional environment defined by script, consistent character identity",
           ("establish character, place and mood", "follow the described action",
            "reveal script-supported detail without invented events", "hold the scripted resolution"),
           "contextual material response and restrained atmospheric detail", "motivated practical or natural light",
           ("PBR materials", "subtle volumetric fog")),
 "quiz": ("original topic-relevant illustration, clear question and answer area",
          ("establish the question", "hold for thinking", "reveal source-reviewed answer",
           "show concise explanation"), "clean contrast", "even readable lighting",
          ("minimal labels", "subtle depth")),
}
# Source-specific existing candidate modules, exact reviewed transcript pins.
# These are not general render adapters, nor grants to call or publish.
CANDIDATES = {
 ("nursing", "clinical", "nursing.gloves.hand-hygiene.moment2.v1"):
     ("social_previews.nursing_glove_hygiene_evergreen", "4e869fdb3838c37ed918b27dec5cb766def46db3fae3f1340cec7171fc0683d2"),
 ("nursing", "recruitment", "crpf.paramedical.si-staff-nurse.20270101.application-open.v1"):
     ("social_previews.nursing_crpf_20270102", "bfdd1e87399d50c473f075ee66cf79f5026ee83085f69413410624aab0941203"),
 ("exams", "recruitment", "exams.ibps.rrbs-xiv.office-assistants.reserve-list.20261231.v1"):
     ("social_previews.exams_ibps_20270102", "e422d5e1930f2519ad626be9f61c34965420588e5a7646f842d758ef02a54561"),
 ("exams", "map", "exams.geo.western-ghats-rain-shadow.ncert.v1"):
     ("social_previews.exams_rain_shadow_20270102", "36f360624ef2d8718fb58895e2da39203ab381a1f101d1ec9d64acc0ee65ffde"),
}

class PlanError(ValueError):
    pass

def require(ok, reason):
    if not ok:
        raise PlanError(reason)

def text(v, maximum):
    require(isinstance(v,str) and 0 < len(v) <= maximum and v.strip()
            and not any(ord(c)<32 and c not in "\n\t" for c in v), "invalid text")
    return v

def canonical(v):
    return json.dumps(v, ensure_ascii=False, sort_keys=True, separators=(",", ":"))

def verify_skills(paths, root=ROOT):
    """Read pinned local documents; changed/missing guidance is a warning,
    not an aesthetic gate. Never execute their contents."""
    results = []
    for path in paths:
        try:
            data = (root / path).read_bytes()
            observed = hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
        except OSError:
            observed = None
        results.append({"path":path, "blob":SKILLS[path], "verified":observed == SKILLS[path],
                        "usage":"planning-reference-only" if path in (MAP_SKILL,MATH_SKILL) else "adapted-design-rule"})
    return results

def choose_intent(channel, topic, requested=None):
    if requested is not None:
        require(isinstance(requested,str) and requested in CHANNELS[channel], "intent outside channel scope")
        return requested
    s = topic.casefold()
    def contains(pattern):
        return bool(re.search(pattern, s))
    if channel == "story": return "story"
    if contains(r"vacanc|recruit|admit card|answer key|result|notification|भर्ती|परीक्षा परिणाम") and "recruitment" in CHANNELS[channel]:
        return "recruitment"
    quiz = contains(r"\b(?:mcq|mcqs|quiz|question|questions|guess|identify|identification)\b|एमसीक्यू|क्विज|प्रश्न|सवाल|पहचान")
    quant = contains(r"\b(?:quant|quantitative|math|maths|mathematics|profit|loss|percentage|average|ratio|probability|algebra|arithmetic)\b|गणित|प्रतिशत|औसत|अनुपात|प्रायिकता")
    general_science = contains(r"\b(?:everyday science|general science|mechanism|magnetism|friction|evaporation|boiling|refraction|capillary action|zipper)\b|दैनिक विज्ञान|सामान्य विज्ञान|घर्षण|वाष्पीकरण|अपवर्तन|चुंबक")
    celestial = contains(r"\b(?:space|astronomy|cosmos|moon|planet|planets|star|stars|solar|sun|orbit|orbital|galaxy|black hole|satellite|rocket)\b|अंतरिक्ष|चंद्रमा|चाँद|ग्रह|तारा|सूर्य|कक्षा|उपग्रह")
    if channel == "nursing":
        if quiz: return "quiz"
        return "anatomy" if contains(r"heart|anatom|ventric|nephron|kidney|circulation|lung|organ|हृदय|गुर्द|रक्त संचार") else "clinical"
    if channel == "space": return "science" if general_science and not celestial else "space"
    if channel == "software":
        if quant: return "quant"
        if general_science and not contains(r"\b(?:software|code|coding|programming|api|algorithm|database|network|computer)\b|सॉफ्टवेयर|कोड"): return "science"
        return "software"
    if contains(r"river|map|geograph|ghats|plateau|terrain|narmada|नर्मदा|भूगोल"): return "map"
    if contains(r"history|empire|dynasty|histor|इतिहास|मुगल"): return "history"
    if quant: return "quant"
    if quiz: return "quiz"
    return "science"

def make_plan(brief, *, root=ROOT):
    """Input: independently admitted transcript, exact facts and spoken beats.
    Supplied evidence is carried forward, never treated as verified by this module."""
    require(type(brief) is dict, "brief must be object")
    channel=brief.get("channel")
    require(isinstance(channel,str) and channel in CHANNELS, "unknown channel")
    topic=text(brief.get("topic"), 180)
    intent=choose_intent(channel, topic, brief.get("intent"))
    duration=brief.get("duration_seconds")
    require(type(duration) is int and 8 <= duration <= 60, "short-form duration 8–60 seconds")
    beats=brief.get("beats")
    require(type(beats) is list and 2 <= len(beats) <= min(10,duration//2), "2–10 spoken beats")
    source_id=text(brief.get("source_id"),180)
    facts=brief.get("facts")
    require(type(facts) is list and len(facts) <= 30 and (facts or intent=="story"),"source facts required for nonfiction")
    fact_map={}
    for fact in facts:
        require(type(fact) is dict,"invalid fact")
        fid=text(fact.get("id"),60)
        require(re.fullmatch(r"[A-Za-z0-9_-]+",fid) and fid not in fact_map,"duplicate/invalid fact ID")
        statement=text(fact.get("text"),500)
        url=text(fact.get("url"),1000)
        try:
            parsed=urlsplit(url)
        except ValueError as exc:
            raise PlanError("invalid source URL") from exc
        require(parsed.scheme=="https" and parsed.hostname and not parsed.username and not parsed.password,"source URL needed")
        fact_map[fid]={"id":fid,"text":statement,"url":url}
    spoken=[]; used=set()
    for beat in beats:
        require(type(beat) is dict,"invalid beat")
        narration=text(beat.get("text"),600)
        refs=beat.get("fact_ids")
        require(type(refs) is list and all(isinstance(i,str) and i in fact_map for i in refs)
                and len(refs)==len(set(refs)), "unknown or repeated fact reference")
        # Fiction or a hook/CTA may introduce no fact. Upstream admission still checks actual statements.
        spoken.append((narration,refs))
        used.update(refs)
    require(intent=="story" or bool(used),"no fact linked to speech")
    transcript=" ".join(x[0] for x in spoken)
    transcript_sha=hashlib.sha256(transcript.encode()).hexdigest()
    require(transcript_sha==brief.get("approved_transcript_sha256"),"transcript pin mismatch")
    setting,actions,materials,light,keywords=STYLE[intent]
    if channel=="nursing" and intent=="quiz":
        setting="source-aligned clinical or anatomical illustration; nurse/patient context when relevant; uncluttered identification view"
        actions=("establish the clinical question or identification image", "hold the visible clue for thinking",
                 "reveal the reviewed answer at the referenced landmark", "show the concise source-reviewed exam explanation")
    # Estimate only. Final cuts and cues must be aligned to measured speech.
    frames=duration*30
    weights=[max(1,len(x[0].split())) for x in spoken]
    boundaries=[0]
    remaining=frames-60*len(beats)
    total=sum(weights)
    for i in range(len(beats)):
        boundaries.append(60*(i+1)+round(remaining*sum(weights[:i+1])/total))
    profile="premium" if intent in {"anatomy","space","story","map","history","science"} else "corporate"
    shots=[]
    for i,(narration,refs) in enumerate(spoken):
        stage=0 if i==0 else 3 if i==len(spoken)-1 else (2 if len(spoken)==3 else min(2,1+(2*(i-1)//max(1,len(spoken)-2))))
        role=("establish","develop","reveal","resolve")[stage]
        action=actions[stage]
        # If contrast/failure is not supported by facts, it is not invented by this planner.
        camera=("wide establish","medium follow","close feature","wide resolve")[stage]
        if intent in {"map","quant","software"}:
            camera=("wide orthographic context","slow pan","detail zoom","wide orthographic context")[stage]
        cue,purpose=(("pop","hook"),("swish","scene_transition"),("clap","key_point"),("reveal_chime","key_point"))[stage]
        if intent=="story":
            cue,purpose=(("pop","hook"),("tap","object_interaction"),("swish","scene_transition"),("pop","key_point"))[stage]
        if intent=="quiz" and stage==1: cue,purpose="tick","timer_start"
        if intent=="quiz" and stage>=2: cue,purpose="clap","answer_reveal"
        if intent=="recruitment" and stage==1: cue,purpose="tap","document_reveal"
        shots.append({"id":f"b{i+1:02d}","role":role,"narration":narration,"fact_ids":refs,
                      "action":action,"subject":topic,"visual_evidence":[fact_map[k]["text"] for k in refs],"camera":{"framing":camera,"move":"one deliberate movement then hold",
                      "duration_hint_ms":1200,"ease":[0.65,0,0.35,1],"keep_feature_sharp":True},
                      "estimated_frame_start":boundaries[i],"estimated_frame_end":boundaries[i+1],
                      "motion":{"hero":action,"support":"one reaction, label or directional indicator if necessary",
                                "texture":"subtle background depth or static context"},
                      "cue":{"kind":cue,"purpose":purpose,"anchor":{"beat_id":f"b{i+1:02d}","when":"spoken-action-start"},
                             "mix":"existing original scene cues; keep speech intelligible"},
                      "caption":"spoken words only, short color emphasis; no metadata/debug"})
    candidate=CANDIDATES.get((channel,intent,source_id))
    adapter={"status":"planning_only","candidate_module":None,
             "reason":"No general renderer admitted; plan is not an executable scene."}
    if candidate and transcript_sha==candidate[1]:
        adapter={"status":"source_specific_candidate","candidate_module":candidate[0],
                 "reason":"Exact existing transcript candidate. Must use its pinned scene/manifest and existing admission, not reinterpret these shots."}
    paths=BASE_SKILLS + ((MAP_SKILL,) if intent=="map" else (MATH_SKILL,) if intent in {"quant","software"} else ())
    evidence=verify_skills(paths,root)
    plan={"schema":"scene-director/v1","channel":channel,"intent":intent,"topic":topic,
          "source_id":source_id,"approved_transcript_sha256":transcript_sha,"facts":[fact_map[k] for k in sorted(used)],
          "duration_hint_seconds":duration,"fps":30,"aspect":"9:16","output_target":[1080,1920],
          "timing":"estimated; replace with measured narration alignment before render",
          "voice":"existing Kore voice; conversational Hindi explanation, English stems/terms as supplied",
          "composition":{"focal":"one hero per beat; support only as needed","safe_area":"reserve margins for platform UI; no fixed title/footer panels",
                         "setting":setting,"materials":materials,"lighting":light,"keywords":list(keywords),
                         "motion_personality":profile,"transition":"clean motivated cuts; no fast camera spin"},
          "shots":shots,"adapter":adapter,"skill_evidence":evidence,
          "constraints":["Do not add unsupported facts or reconstruct unverified geography/history/anatomy.",
                         "Use rights-cleared original/local geometry only; no fetched media or provider execution.",
                         "Check blockout silhouette, camera crop and feature visibility; use targeted revisions, not aesthetic publish gates.",
                         "Use original non-musical scene cues, align to measured speech; never copy creator audio.",
                         "A plan is not rendering, source authentication or publication approval."],
          "warnings":[f"Guidance not verified: {x['path']}" for x in evidence if not x["verified"]]}
    # Structured rendering brief, not arbitrary model script. Content remains data.
    plan["render_brief"]={"subject":topic,"setting":setting,"look":materials+"; "+light,
                          "camera":"slow purposeful wide-to-feature progression; no unnecessary overlays",
                          "motion":"one visual action per spoken beat", "facts_only":[fact_map[k]["text"] for k in sorted(used)],
                          "avoid":["invented events","unlicensed assets","decorative effects obscuring the lesson","unverified labels"]}
    plan["plan_sha256"]=hashlib.sha256(canonical(plan).encode()).hexdigest()
    return plan

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("brief",type=Path)
    args=parser.parse_args()
    print(json.dumps(make_plan(json.loads(args.brief.read_text(encoding="utf-8"))),ensure_ascii=False,indent=2))

if __name__=="__main__":
    main()
