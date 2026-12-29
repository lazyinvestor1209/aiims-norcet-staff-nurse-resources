"""Reviewed concept carousel content and retained historical teaching formats.
Current 08/20 concept slots are unpaired; all previous review records remain.
Original schematics are teaching aids, not exam images.
"""
from pathlib import Path
from PIL import ImageDraw
import approved_template as theme
from concept_lessons import LESSONS, render_lesson, lesson_caption, _fitted
from question_bank import normalized_stem
from education_visual_reserve import VISUAL_ADDITIONS, draw_extra
from supplemental_lessons import MORNING_LESSONS

# Separate the evening revision reserve from the morning paired concept pool.
# Each example is an independent practical cue for its corresponding reviewed card.
REVISION_EXAMPLES = {
 "concept-patient-identity-two-checks-v1": (
 "Ask a responsive patient to state their identifiers, then compare with the approved record.",
 "Two patients may share a room or have similar names. The bed label alone does not establish identity.",
 "Check that the identified person is the person named in the order before giving care.",
 "If the wristband and record differ, pause and follow the local discrepancy resolution process.",
 "Confirm identity again at the next care point even if another staff member checked earlier."),
 "concept-medication-reconciliation-transitions-v1": (
 "Ask about prescribed medicines, supplements and other products, and record relevant details.",
 "Check the strength and frequency as well as the medicine name. Similar names may hide differences.",
 "If a previous medicine is unexpectedly absent from the new list, verify whether the omission is intentional.",
 "Make clear which medicines were continued, changed or stopped according to the authorized care plan.",
 "Review the agreed list with the patient and give instructions on whom to contact if uncertain."),
 "concept-fall-risk-tailored-plan-v1": (
 "Assess mobility, medicines, cognition and the environment according to the care setting.",
 "A patient who is unsteady after a medicine may need a revised plan, even if mobile before.",
 "Arrange the appropriate mobility aid and assistance instead of using the same plan for everyone.",
 "Place the call bell and needed items where the patient can reach them safely.",
 "When mobility changes, tell the care team and update the plan rather than relying on yesterday's assessment."),
 "concept-pulse-ox-reading-limitations-v1": (
 "A reading is an estimate, not a laboratory measurement of arterial blood gases.",
 "A pulse of 80 beats per minute does not mean the oxygen saturation is 80 percent.",
 "A weak reading should prompt checking the sensor and patient, not automatically accepting the displayed value.",
 "If breathing looks difficult despite a reassuring number, assess and escalate the concern.",
 "Document the reading and relevant clinical findings. Follow the local escalation pathway."),
 "concept-occupational-sharps-first-response-v1": (
 "Stop the exposure safely and act promptly. Do not put off first aid until a break.",
 "Use running water and soap on the puncture site; seek further advice through the exposure service.",
 "If blood enters an eye, rinse with clean water or saline and obtain assessment.",
 "Give the exposure service accurate details of when and how the incident happened.",
 "The assessment determines whether post-exposure prevention and tests are indicated."),
 "concept-pressure-injury-prevention-plan-v1": (
 "A patient unable to change position may require additional pressure-relieving support.",
 "Inspect pressure-prone areas in line with the patient's risk, and report concerning changes.",
 "Plan assistance with repositioning according to the patient's mobility, condition and agreed schedule.",
 "Use prescribed pressure-relieving equipment, including heel protection when appropriate.",
 "Follow the skin protection plan for moisture and avoid rubbing pressure-prone skin."),
 "concept-pvpi-suspected-adr-reporting-v1": (
 "A symptom after a medicine can be a suspected reaction, but timing alone does not prove the cause.",
 "If a patient develops concerning symptoms, attend to the clinical problem and escalate promptly.",
 "Safety reports can be useful even if the association with the medicine is not established.",
 "Record the suspected medicine, reaction, relevant dates and details requested by the official form.",
 "Report through the recognized pharmacovigilance process; do not substitute reporting for patient care."),
 "concept-oxygen-fire-safety-v1": (
 "Materials can ignite and burn more intensely in an oxygen-enriched environment.",
 "Keep smoking, candles and open flames away from oxygen equipment.",
 "Follow the supplier's instructions on safe placement, ventilation and storage.",
 "Check with the care team before using lotions or creams near oxygen equipment.",
 "Use oxygen according to the prescribed treatment and contact the care team about concerns."),
 "concept-urinary-catheter-cauti-prevention-v1": (
 "Review the clinical reason before inserting or continuing a catheter.",
 "Use trained staff and the indicated infection-prevention procedure for catheter insertion.",
 "Do not disconnect a closed drainage system without a valid indication and protocol.",
 "Check for kinks and keep the drainage bag below the bladder without placing it on the floor.",
 "Ask whether the catheter is still necessary at each review, and follow the removal protocol when no longer indicated."),
 "concept-insulin-pen-strength-safety-v1": (
 "Compare the prescribed insulin name and strength with the pen label before use.",
 "Pens may look similar, so verify the label rather than relying on the colour.",
 "For this Humalog U-200 pen, read the prescribed units from its dose display; do not calculate a strength conversion.",
 "Never transfer Humalog U-200 from its prefilled pen into a syringe.",
 "If the product or prescribed dose is unclear, stop and clarify with authorized clinical staff."),
}

def _used_concepts(ledger):
    return {v.get("concept_id") for v in ledger.get("slots",{}).values()} | {
        v.get("revision_id") for v in ledger.get("slots",{}).values()} | {
        v.get("image_concept_id") for v in ledger.get("slots",{}).values()}

def _reserve_low(label,n):
    if n<3: print(f"{label}_RESERVE_LOW: {n} unused reviewed lessons after selection.",flush=True)

def _revision(lesson):
    slides=[]
    examples=REVISION_EXAMPLES[lesson["id"]]
    if len(examples)!=5 or len(lesson["cards"])!=5: raise ValueError("Revision requires five cards.")
    for page,((title,nodes,explain,tip),example) in enumerate(zip(lesson["cards"],examples),1):
        im=theme.bg(); d=ImageDraw.Draw(im); theme.header(im,d,lesson["subject"])
        theme.exam_label(d,"DETAILED REVISION")
        theme.tx(d,(1016,207),f"KEY POINT {page:02}",22,theme.MUTED,True,'rt')
        _fitted(d,64,274,title,(53,49,45,41),952,142,theme.INK,True)
        theme.rr(d,(64,432,1016,690),26,theme.WHITE,theme.BORDER,2)
        theme.tx(d,(91,458),"THE CONCEPT",24,theme.BRAND,True)
        _fitted(d,91,506,explain,(38,35,32,29),896,155,theme.INK)
        theme.rr(d,(64,714,1016,951),26,theme.WHITE,theme.BORDER,2)
        theme.tx(d,(91,740),"NURSING APPLICATION",24,theme.BRAND,True)
        _fitted(d,91,786,example,(37,34,31,28),896,145,theme.INK)
        theme.rr(d,(64,977,1016,1169),25,theme.DEEP)
        theme.tx(d,(91,1001),"REMEMBER THIS",26,theme.AQUA,True)
        _fitted(d,91,1045,tip,(39,34,31,28),896,108,theme.WHITE,True)
        theme.footer(d,page); slides.append(im)
    return slides

def _revision_caption(lesson):
    return (f"🩺 Evening nursing revision | {lesson['topic']}\n\n"
            "Five key concepts with practical nursing examples and short memory cues. "
            "Save the full lesson and use it to revise before your next practice test.\n\n"
            f"Educational source: {lesson['source_name']}\n{lesson['source']}\n\n"
            "Free nursing practice: https://sarkaripe.pages.dev/ (link in bio)\n"
            "Telegram: https://t.me/sarkaripenursing\n"
            "#NORCET #StaffNurse #NursingRevision #SarkariPeNursing")

# The visual concepts are separate original lessons, not recycled questions.
VISUAL_LESSONS=(
 {"id":"visual-skin-layers-v1","topic":"Layers of the skin","subject":"Anatomy and Physiology",
  "source_name":"NIH NCI SEER","source":"https://training.seer.cancer.gov/melanoma/anatomy/layers.html","diagram":"skin",
  "cards":(
  ("See the three layers","all","The epidermis lies above the dermis. The fatty subcutaneous tissue lies beneath them.","Surface, dermis, then fat."),
  ("Epidermis: protective surface","epidermis","The outer layer provides a protective barrier. Cells renew the surface as old cells are shed.","Epidermis is the outer layer."),
  ("Dermis: support and sensation","dermis","The dermis contains connective tissue, blood vessels, nerves and structures such as hair follicles.","Dermis contains blood vessels and nerves."),
  ("Subcutis: fat beneath skin","subcutis","The fatty layer beneath the skin helps insulate the body and cushion deeper tissues.","Subcutis helps cushion and insulate."),
  ("Recognize each layer","all","Identify the surface, supporting dermis and fatty layer by their relative positions. Thickness varies by body site.","Compare position, not fixed thickness."))},
 {"id":"visual-blood-components-v1","topic":"Four components of blood","subject":"Hematology",
  "source_name":"NIH NHLBI","source":"https://www.nhlbi.nih.gov/sites/default/files/publications/nhlbi-ospeec-your-guide-to-anemia-booklet-release-508.pdf#page=7","diagram":"blood",
  "cards":(
  ("Meet the blood components","all","Blood contains red cells, white cells and platelets suspended in liquid plasma.","Cells and fragments travel in plasma."),
  ("Red cells carry oxygen","rbc","Red blood cells contain hemoglobin, a protein that carries oxygen from the lungs to tissues.","Hemoglobin carries oxygen."),
  ("White cells defend the body","wbc","White blood cells are part of the immune system and help defend against infection.","White cells support immunity."),
  ("Platelets help stop bleeding","platelets","Platelets are small cell fragments that help form a plug. Clotting proteins work with them to stabilize a clot.","Platelets and clotting help control bleeding."),
  ("Plasma is the liquid part","plasma","Plasma carries cells, nutrients, proteins and waste products through the circulation.","Plasma is the liquid transport medium."))},
 {"id":"visual-bone-tissue-v1","topic":"Compact and spongy bone","subject":"Musculoskeletal System",
  "source_name":"NIH NCI SEER","source":"https://training.seer.cancer.gov/anatomy/skeletal/tissue.html","diagram":"bone",
  "cards":(
  ("Bone has two tissue patterns","all","Compact tissue is dense; spongy tissue is arranged as a network with spaces. Both are bone tissue.","Dense versus network pattern."),
  ("Compact bone: dense structure","compact","Compact bone is arranged in tightly packed structural units called osteons.","Osteons organize compact bone."),
  ("Spongy bone: internal network","spongy","Spongy bone contains thin plates and bars called trabeculae, with spaces between them.","Trabeculae form the network."),
  ("Marrow occupies spaces","marrow","Spaces within spongy bone can contain red bone marrow. They are not empty holes in living bone.","Marrow occupies internal spaces."),
  ("Compare tissue patterns","all","Compact and spongy bone differ in how closely their structures are packed. The network helps support loads while reducing weight.","Recognize structure, not colour."))},
)

VISUAL_LESSONS += VISUAL_ADDITIONS

def _visual_diagram(d,kind,focus):
    """Original geometric schematic at a consistent scale. Colours are explanatory, not diagnostic."""
    theme.rr(d,(64,450,1016,775),24,theme.WHITE,theme.BORDER,2)
    if kind=="skin":
        layers=(("epidermis",486,535,"#F3AD96","Epidermis"),("dermis",535,625,"#E99072","Dermis"),("subcutis",625,725,"#F8D87E","Subcutis"))
        for name,y1,y2,color,label in layers:
            d.rectangle((130,y1,590,y2),fill=color,outline=theme.NAVY,width=4 if focus==name else 1)
            d.line((590,(y1+y2)//2,645,(y1+y2)//2),fill=theme.BRAND,width=3)
            theme.tx(d,(672,(y1+y2)//2),label,30,theme.NAVY,focus in (name,"all"),"lm")
        # Fat lobules intentionally schematic; not a histology image.
        for x in range(150,580,65):
            d.ellipse((x,646,x+46,703),fill="#FCE9A9",outline="#B98B39",width=2)
        d.line((171,578,290,578,325,597,427,597,520,567),fill="#C74B4D",width=9)
    elif kind=="blood":
        # Concept illustration, not a microscopic field or representation of proportions.
        d.rounded_rectangle((130,486,596,728),radius=24,fill="#FBE8A6",outline=theme.BRAND,width=5 if focus=="plasma" else 2)
        for x,y in ((205,540),(306,574),(478,537),(385,678),(210,670)):
            d.ellipse((x-37,y-25,x+37,y+25),fill="#D54A57",outline="#8E233B",width=5 if focus=="rbc" else 2)
            d.ellipse((x-16,y-8,x+16,y+8),fill="#F39A9D")
        d.ellipse((414,574,500,660),fill="#E4E2F6",outline="#795C9B",width=5 if focus=="wbc" else 2)
        for x,y in ((443,600),(469,622),(440,635)):
            d.ellipse((x-15,y-15,x+15,y+15),fill="#795C9B")
        for x,y in ((353,515),(543,594),(289,697),(565,682)):
            d.polygon([(x,y-9),(x+12,y),(x+4,y+13),(x-10,y+6)],fill="#9A6752",outline=theme.NAVY,width=3 if focus=="platelets" else 1)
        for i,(name,label,col) in enumerate((("rbc","Red cells","#D54A57"),("wbc","White cells","#795C9B"),("platelets","Platelets","#9A6752"),("plasma","Plasma","#FBE8A6"))):
            y=508+i*61
            d.rounded_rectangle((647,y,697,y+38),radius=8,fill=col,outline=theme.BRAND,width=4 if focus==name else 1)
            theme.tx(d,(721,y+19),label,29,theme.NAVY,focus in (name,"all"),"lm")
    elif kind=="bone":
        d.rounded_rectangle((130,486,346,728),radius=20,fill="#F5D6BD",outline=theme.NAVY,width=5 if focus=="compact" else 2)
        for x,y in ((185,545),(285,545),(185,653),(285,653)):
            for r in (43,31,18): d.ellipse((x-r,y-r,x+r,y+r),outline="#AA724A",width=3)
            d.ellipse((x-6,y-6,x+6,y+6),fill="#BB4748")
        d.rounded_rectangle((380,486,596,728),radius=20,fill="#F8CFCC",outline=theme.NAVY,width=5 if focus in ("spongy","marrow") else 2)
        for a,b,c,e in ((395,518,570,690),(395,696,578,511),(400,602,578,590),(435,501,440,710),(530,503,520,710)):
            d.line((a,b,c,e),fill="#B78356",width=18 if focus=="spongy" else 12)
        for i,(name,label,col) in enumerate((("compact","Compact bone","#F5D6BD"),("spongy","Trabeculae","#B78356"),("marrow","Marrow spaces","#F8CFCC"))):
            y=513+i*80
            d.rounded_rectangle((646,y,696,y+42),radius=7,fill=col,outline=theme.BRAND,width=4 if focus==name else 1)
            theme.tx(d,(719,y+21),label,29,theme.NAVY,focus in (name,"all"),"lm")
    else: draw_extra(d,kind,focus)
    theme.tx(d,(540,748),"Original schematic • not to scale",20,theme.MUTED,False,"mm")

def _visual(lesson):
    slides=[]
    if len(lesson["cards"])!=5: raise ValueError("Visual lesson requires five cards.")
    for page,(title,focus,explain,tip) in enumerate(lesson["cards"],1):
        im=theme.bg();d=ImageDraw.Draw(im);theme.header(im,d,lesson["subject"])
        theme.exam_label(d,"VISUAL CONCEPT")
        theme.tx(d,(1016,207),f"LOOK {page:02}",22,theme.MUTED,True,'rt')
        _fitted(d,64,274,title,(53,49,45,41),952,142,theme.INK,True)
        _visual_diagram(d,lesson["diagram"],focus)
        _fitted(d,64,808,explain,(37,34,31,28),952,145,theme.INK)
        theme.rr(d,(64,977,1016,1169),25,theme.DEEP)
        theme.tx(d,(91,1001),"REMEMBER THIS",26,theme.AQUA,True)
        _fitted(d,91,1045,tip,(39,34,31,28),896,108,theme.WHITE,True)
        theme.footer(d,page);slides.append(im)
    return slides

def _visual_caption(lesson):
    links="\n".join([lesson["source"]]+([lesson["extra_source"]] if lesson.get("extra_source") else []))
    return (f"🩺 Nursing visual concept | {lesson['topic']}\n\n"
            "Five illustrated teaching cards with simple labels and memory cues. "
            "Original educational schematics, not exam images or diagnostic illustrations.\n\n"
            f"Educational source: {lesson['source_name']}\n{links}\n\n"
            "Free nursing practice: https://sarkaripe.pages.dev/ (link in bio)\n"
            "Telegram: https://t.me/sarkaripenursing\n"
            "#NORCET #StaffNurse #NursingConcepts #SarkariPeNursing")

def _eligible_pair(q,ledger,bank,near_duplicate,historical_stems,allow_slot=None):
    from verified_pyq import ROWS
    if q.difficulty!="Easy" or q.id in ledger.get("used_ids",()) or q.stem_hash in ledger.get("used_stems",()):
        return False
    history=set(historical_stems(ledger,list(bank)+[q]))
    history.update(normalized_stem(row["stem"]) for row in ROWS)
    stem=normalized_stem(q.stem)
    for slot,entry in ledger.get("slots",{}).items():
        if slot==allow_slot: continue
        if q.id==entry.get("paired_question_id") or q.stem_hash==entry.get("paired_stem_hash"):
            return False
        if entry.get("paired_stem_text"): history.add(entry["paired_stem_text"])
    return not any(near_duplicate(stem,old) for old in history)

def _pair_facts(root):
    from fact_bank import compile_facts, REL
    from paired_topics import PAIRS
    facts={q.id:q for q in compile_facts(Path(root)/REL)}
    if not all(qid in facts for ids in PAIRS.values() for qid in ids):
        raise RuntimeError("Reviewed paired topic fact missing from canonical source.")
    return PAIRS,facts

def paired_question_for_day(bank,ledger,day,near_duplicate,historical_stems,root):
    """Return exactly the question reserved by today's successful 06 lesson.
    Never substitute a question if the verified parent is missing or changed.
    """
    slot=day.isoformat()+"-06"
    entry=ledger.get("slots",{}).get(slot,{})
    if (entry.get("status")!="published" or not entry.get("permalink")
            or entry.get("content_mode")!="concept"):
        raise RuntimeError("No verified same-day morning paired lesson; no Reel.")
    pairs,facts=_pair_facts(root)
    qid=entry.get("paired_question_id")
    if qid not in pairs.get(entry.get("concept_id"),()) or qid not in facts:
        raise RuntimeError("Morning paired question identity is no longer approved.")
    q=facts[qid]
    if (q.stem_hash!=entry.get("paired_stem_hash")
            or normalized_stem(q.stem)!=entry.get("paired_stem_text")
            or not _eligible_pair(q,ledger,bank,near_duplicate,historical_stems,allow_slot=slot)):
        raise RuntimeError("Morning paired fact changed or consumed; no Reel.")
    return q

def prepare_education(bank,ledger,h,day,promo,near_duplicate,historical_stems,root,*,gemini=False,require_gemini=False):
    """Same five-value return contract as publisher.prepare_slot."""
    from gemini_concept import render_or_fallback
    used=_used_concepts(ledger)
    if h==6:
        pairs,facts=_pair_facts(root)
        eligible=[(lesson,facts[qid]) for lesson in (*LESSONS,*MORNING_LESSONS) if lesson["id"] not in used
                  and lesson["id"] not in REVISION_EXAMPLES
                  for qid in pairs.get(lesson["id"],())
                  if _eligible_pair(facts[qid],ledger,bank,near_duplicate,historical_stems)]
        if not eligible:
            _reserve_low("PAIRED_CONCEPT",0)
            raise RuntimeError("No unused verified morning concept and Easy paired question.")
        lesson,q=eligible[0]
        _reserve_low("PAIRED_CONCEPT",len({l["id"] for l,_ in eligible})-1)
        lesson,slides,origin=render_or_fallback(lesson,"concept",render_lesson,gemini=gemini,required=require_gemini)
        cap=lesson_caption(lesson).replace(
            "No quiz today in this lesson.", "Study the concept now, then try the related morning practice Reel.",1)
        metadata={"content_mode":"concept","concept_id":lesson["id"],"paired_question_id":q.id,
                  "paired_stem_hash":q.stem_hash,"paired_stem_text":normalized_stem(q.stem),
                  "paired_fact_evidence":{"path":q.path,"links":list(q.evidence)}}
    elif h==13:
        remaining=[l for l in VISUAL_LESSONS if l["id"] not in used]
        if not remaining: raise RuntimeError("No unused reviewed visual concept.")
        lesson=remaining[0]; _reserve_low("VISUAL_CONCEPT",len(remaining)-1)
        lesson,slides,origin=render_or_fallback(lesson,"image_concept",_visual,gemini=gemini,required=require_gemini)
        cap=_visual_caption(lesson)
        metadata={"content_mode":"image_concept","concept_id":lesson["id"],
                  "image_concept_id":lesson["id"],"diagram":lesson["diagram"]}
    elif h==18:
        remaining=[l for l in LESSONS if l["id"] in REVISION_EXAMPLES and l["id"] not in used]
        if not remaining: raise RuntimeError("No unused reviewed evening revision lesson.")
        lesson=remaining[0]; _reserve_low("REVISION",len(remaining)-1)
        lesson,slides,origin=render_or_fallback(lesson,"revision",_revision,gemini=gemini,required=require_gemini,examples=REVISION_EXAMPLES[lesson["id"]])
        cap=_revision_caption(lesson)
        metadata={"content_mode":"revision","concept_id":lesson["id"],"revision_id":lesson["id"]}
    else:
        raise ValueError("Unknown education carousel hour.")
    metadata.update({"topic":lesson["topic"],"questions":[],"stems":[],"content_generation":origin,
                     "evidence":[{"source":lesson["source_name"],"links":[lesson["source"]]+([lesson["extra_source"]] if lesson.get("extra_source") else [])}]})
    if len(slides)!=5 or promo.size!=(1080,1350): raise RuntimeError("Invalid six-slide education carousel.")
    slides.append(promo)
    return [],slides,cap,metadata,lesson


def prepare_unpaired_concept(ledger,promo,*,gemini=False,require_gemini=False):
    """Current 08/20 concept format, with no question or pair reservation."""
    from gemini_concept import render_or_fallback
    used=_used_concepts(ledger)|{v.get("concept_reel_id") for v in ledger.get("slots",{}).values()}
    regular=[l for l in (*LESSONS,*MORNING_LESSONS) if l["id"] not in used]
    visual=[l for l in VISUAL_LESSONS if l["id"] not in used]
    count=len({l["id"] for l in (*regular,*visual)})
    if not count:
        _reserve_low("CONCEPT",0)
        raise RuntimeError("No unused reviewed concept lesson. No publication.")
    if count-1<20: print(f"CONCEPT_RESERVE_LOW: {count-1} unused reviewed lessons after selection; replenish before exhaustion.",flush=True)
    if regular:
        anchor=regular[0]
        lesson,slides,origin=render_or_fallback(anchor,"concept",render_lesson,gemini=gemini,required=require_gemini)
        cap=lesson_caption(lesson)
        concept_format="five_teaching_cards"
    else:
        anchor=visual[0]
        lesson,slides,origin=render_or_fallback(anchor,"image_concept",_visual,gemini=gemini,required=require_gemini)
        cap=_visual_caption(lesson)
        concept_format="five_illustrated_teaching_cards"
    metadata={"content_mode":"concept","concept_id":lesson["id"],"concept_format":concept_format,
              "topic":lesson["topic"],"questions":[],"stems":[],"content_generation":origin,
              "evidence":[{"source":lesson["source_name"],"links":[lesson["source"]]+([lesson["extra_source"]] if lesson.get("extra_source") else [])}]}
    if len(slides)!=5 or promo.size!=(1080,1350):
        raise RuntimeError("Invalid six-slide concept carousel.")
    slides.append(promo)
    return [],slides,cap,metadata,lesson
