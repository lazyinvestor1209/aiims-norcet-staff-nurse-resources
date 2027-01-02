"""Turn an admitted recurring catalog manifest into a director plan receipt.

The four fixed native renderers understand their own pinned section order only.
The additional director shots are planning guidance; never sent as model code
or silently substituted for reviewed scene geometry. No network or effects.
"""
from __future__ import annotations
import hashlib
import json
from social_pipeline.scene_director import make_plan, canonical, PlanError
from social_pipeline.stage_machine import digest

# Module, exact source ID, expected intent and reviewed beat/fact attribution.
# Dict IDs refer to original fact keys; list IDs refer to zero-based item indices.
ROUTES = {
    "social_previews.nursing_glove_hygiene_evergreen.candidate": (
        "nursing", "clinical", "Hand hygiene and medical gloves",
        "nursing.gloves.hand-hygiene.moment2.v1",
        (("gloves",), ("moment2","gloves"), ("gloves","transition"), ("transition",), ("before_after","visible_soiling"))),
    "social_previews.nursing_crpf_20270102.candidate": (
        "nursing", "recruitment", "CRPF SI Staff Nurse recruitment",
        "crpf.paramedical.si-staff-nurse.20270101.application-open.v1",
        (("application_opens","total_paramedical_vacancies","si_staff_nurse_vacancies"),
         ("pay_level","pay_scale_inr","qualification"), ("age","selection"),
         ("selection","application_closes"), ("privacy_disclosure",))),
    "social_previews.exams_ibps_20270102.candidate": (
        "exams", "recruitment", "IBPS Office Assistant reserve list",
        "exams.ibps.rrbs-xiv.office-assistants.reserve-list.20261231.v1",
        (("f0","f1"),("f2","f4"),("f0","f3"),("f3",),("f2","f4"))),
    "social_previews.exams_rain_shadow_20270102.candidate": (
        "exams", "map", "Western Ghats rain-shadow cross-section",
        "exams.geo.western-ghats-rain-shadow.ncert.v1",
        (("f0","f2"),("f0",),("f0","f1"),("f0","f1","f2"))),
}

class SceneAdmissionError(ValueError): pass

def need(ok, label):
    if not ok: raise SceneAdmissionError(label)

def fact_rows(module, manifest):
    facts=manifest["facts"]
    rows=[]
    if isinstance(facts,dict):
        for k,v in sorted(facts.items()):
            url=manifest["official_url"]
            if module=="social_previews.nursing_crpf_20270102.candidate":
                if k=="privacy_disclosure":url=manifest["amendment_url"]
                elif k not in ("application_opens","application_closes"):url=manifest["original_advertisement_url"]
            rows.append({"id":k,"text":v if isinstance(v,str) else k+": "+json.dumps(v,ensure_ascii=False,sort_keys=True),"url":url})
    elif isinstance(facts,list):
        for i,v in enumerate(facts):
            url=manifest["official_url"]
            if module=="social_previews.exams_rain_shadow_20270102.candidate" and i==1:
                url="https://mausamjournal.imd.gov.in/Vol13spl.pdf#page=73"
            rows.append({"id":f"f{i}","text":v,"url":url})
    else:raise SceneAdmissionError("CATALOG_DIRECTOR_FACT_FORMAT")
    return rows

def sha(v):
    return hashlib.sha256(canonical(v).encode()).hexdigest()

def build_catalog_direction(module, manifest, source_receipt):
    need(module in ROUTES,"CATALOG_DIRECTOR_UNSUPPORTED")
    account,intent,topic,source_id,refs=ROUTES[module]
    sections=manifest["sections"]
    need(manifest.get("account")==source_receipt.get("account")==account
         and manifest.get("source_id")==source_receipt.get("source_id")==source_id
         and source_receipt.get("catalog")==module and manifest.get("source_reviewed") is True
         and source_receipt.get("official_facts_verified") is True and source_receipt.get("rights_verified") is True
         and manifest.get("identity")==source_receipt.get("source_identity")
         and manifest.get("normalized_content_sha256")==source_receipt.get("normalized_content_sha256")==digest(manifest["facts"])
         and manifest.get("scene_plan_sha256")==digest(sections)
         and manifest.get("transcript_sha256")==source_receipt.get("transcript_sha256")==hashlib.sha256(manifest["transcript"].encode()).hexdigest()
         and " ".join(s["script"] for s in sections)==manifest["transcript"]
         and len(sections)==len(refs),"CATALOG_DIRECTOR_INPUT_DRIFT")
    brief={"channel":account,"topic":topic,"intent":intent,"source_id":source_id,
           "duration_seconds":55,"approved_transcript_sha256":manifest["transcript_sha256"],
           "facts":fact_rows(module,manifest),
           "beats":[{"text":s["script"],"fact_ids":list(f)} for s,f in zip(sections,refs)]}
    try: plan=make_plan(brief)
    except PlanError as exc: raise SceneAdmissionError("CATALOG_DIRECTOR_INPUT_INVALID") from exc
    need(plan["adapter"]["status"]=="source_specific_candidate"
         and plan["adapter"]["candidate_module"]+".candidate"==module,"CATALOG_DIRECTOR_ADAPTER_DRIFT")
    native=[{"section_index":i,"beat_id":shot["id"],"visual":s["visual"],"section_sha256":digest(s)}
            for i,(s,shot) in enumerate(zip(sections,plan["shots"]))]
    receipt={"schema":"catalog-director/v1","candidate_module":module,"source_id":source_id,
             "transcript_sha256":manifest["transcript_sha256"],
             "normalized_content_sha256":manifest["normalized_content_sha256"],
             "native_scene_plan_sha256":manifest["scene_plan_sha256"],
             "native_scenes":native,"director":plan,
             "render_contract":"exact-reviewed-native-sections-only",
             "dynamic_scene_rendered":False,"publication_authorized":False}
    receipt["receipt_sha256"]=sha(receipt)
    return receipt

def verify_catalog_direction(manifest, source_receipt):
    """Validate persisted mapping without regenerating a different plan on resume."""
    module=source_receipt.get("catalog")
    need(module is None or isinstance(module,str),"CATALOG_DIRECTOR_MODULE_SCOPE")
    needs_director=module in ROUTES
    if not needs_director:
        # Existing explicit synthetic fixture callers do not stand for real catalog candidates.
        need(not module,"CATALOG_DIRECTOR_UNSUPPORTED")
        need("scene_director" not in source_receipt,"CATALOG_DIRECTOR_UNBOUND")
        return list(range(len(manifest["sections"])))
    r=source_receipt.get("scene_director")
    need(type(r) is dict and r.get("receipt_sha256")==sha({k:v for k,v in r.items() if k!="receipt_sha256"}),"CATALOG_DIRECTOR_RECEIPT_DRIFT")
    plan=r.get("director")
    need(type(plan) is dict and plan.get("plan_sha256")==sha({k:v for k,v in plan.items() if k!="plan_sha256"})
      and plan.get("adapter",{}).get("status")=="source_specific_candidate"
      and plan["adapter"].get("candidate_module")==module.removesuffix(".candidate")
      and plan.get("source_id")==r.get("source_id")==manifest.get("source_id")==source_receipt.get("source_id")
      and plan.get("channel")==manifest.get("account")==source_receipt.get("account")
      and plan.get("approved_transcript_sha256")==r.get("transcript_sha256")==manifest.get("transcript_sha256")==source_receipt.get("transcript_sha256")
      and r.get("normalized_content_sha256")==manifest.get("normalized_content_sha256")==source_receipt.get("normalized_content_sha256")
      and r.get("native_scene_plan_sha256")==manifest.get("scene_plan_sha256")==digest(manifest["sections"])
      and r.get("candidate_module")==module and r.get("render_contract")=="exact-reviewed-native-sections-only"
      and r.get("dynamic_scene_rendered") is False and r.get("publication_authorized") is False,"CATALOG_DIRECTOR_SCOPE_DRIFT")
    need(manifest.get("normalized_content_sha256")==digest(manifest["facts"])
         and manifest.get("transcript_sha256")==hashlib.sha256(manifest["transcript"].encode()).hexdigest()
         and manifest.get("transcript")==" ".join(s["script"] for s in manifest["sections"]), "CATALOG_DIRECTOR_MANIFEST_DRIFT")
    account,intent,topic,source_id,refs=ROUTES[module]
    need(plan.get("intent")==intent and plan.get("topic")==topic and plan.get("source_id")==source_id,
         "CATALOG_DIRECTOR_INTENT_DRIFT")
    scenes=r.get("native_scenes")
    shots=plan.get("shots")
    need(type(scenes) is list and type(shots) is list and len(scenes)==len(shots)==len(manifest["sections"]),"CATALOG_DIRECTOR_SECTION_COUNT")
    need(len(refs)==len(scenes),"CATALOG_DIRECTOR_ATTRIBUTION_COUNT")
    rows={f["id"]:f for f in fact_rows(module,manifest)}
    used={k for ref in refs for k in ref}
    need(plan.get("facts")==[rows[k] for k in sorted(used)],"CATALOG_DIRECTOR_FACT_DRIFT")
    for i,(native,shot,section) in enumerate(zip(scenes,shots,manifest["sections"])):
        need(native=={"section_index":i,"beat_id":shot["id"],"visual":section["visual"],"section_sha256":digest(section)}
             and shot["narration"]==section["script"] and shot["fact_ids"]==list(refs[i]),"CATALOG_DIRECTOR_SECTION_DRIFT")
    # Forward only known section indices. No generated strings reach a renderer.
    return [x["section_index"] for x in scenes]
