"""Reviewed original concept lessons; no exam-question claim, no copied artwork.

Five teaching cards are drawn with original simple flow diagrams using the
approved brand primitives. Each lesson has a stable ID and an authoritative
source. The final generic promotion is appended by the caller.
"""
import approved_template as theme
import nursing_brand as nursing
from PIL import ImageDraw

# Each tuple contains title, two or three linked visual nodes, explanation,
# and a short recall takeaway. Node labels are deliberately concise.
LESSONS = (
 {"id":"concept-heart-flow-v1","topic":"Blood flow through the heart","subject":"Cardiovascular system","source_name":"NIH NHLBI","source":"https://www.nhlbi.nih.gov/health/heart/blood-flow",
 "cards":(
 ("The heart is two pumps",("Body","Right heart","Lungs"),"The right side sends blood that is low in oxygen to the lungs. The left side sends oxygen-rich blood to the body.","Right to lungs; left to body."),
 ("The right atrium receives blood",("Venae cavae","Right atrium","Right ventricle"),"Blood returns from the body through the large veins. The right atrium receives it, then blood moves through the tricuspid valve.","Atria receive; ventricles pump."),
 ("Oxygen is picked up",("Right ventricle","Pulmonary artery","Lungs"),"The right ventricle pumps oxygen-poor blood through the pulmonary artery to the lungs for gas exchange.","Pulmonary artery goes away from the heart."),
 ("Oxygen-rich blood returns",("Lungs","Pulmonary veins","Left atrium"),"Pulmonary veins bring oxygen-rich blood back to the left atrium. It then passes through the mitral valve into the left ventricle.","Pulmonary veins return to the heart."),
 ("Blood travels to the body",("Left ventricle","Aorta","Body"),"The left ventricle generates pressure to send blood through the aorta and into the body's arteries. Valves maintain forward flow.","Left ventricle supplies the body."))},
 {"id":"concept-gas-exchange-v1","topic":"Gas exchange in the lungs","subject":"Respiratory system","source_name":"NIH NHLBI","source":"https://www.nhlbi.nih.gov/health/lungs/breathing-benefits",
 "cards":(
 ("Air reaches tiny air sacs",("Airways","Small airways","Alveoli"),"Inhaled air travels through the branching airways to tiny sacs called alveoli.","Alveoli are the gas-exchange surface."),
 ("Oxygen enters the blood",("Alveolar air","Capillary blood"),"Oxygen moves from the air in the alveoli into the nearby blood. Red blood cells carry it onward.","Oxygen moves from air to blood."),
 ("Carbon dioxide leaves the blood",("Capillary blood","Alveolar air"),"Carbon dioxide is a waste gas made by cells. It moves from blood into the alveoli and leaves the body when breathing out.","Carbon dioxide moves from blood to air."),
 ("Blood returns to the heart",("Lungs","Pulmonary veins","Left heart"),"Blood that has picked up oxygen returns through the pulmonary veins to the left side of the heart.","Lung blood returns to the left heart."),
 ("Ventilation and exchange",("Air in","Gas exchange","Air out"),"Ventilation is moving air in and out. Gas exchange is the movement of gases between alveoli and blood.","Breathing and exchange work together."))},
 {"id":"concept-nephron-v1","topic":"How the nephron works","subject":"Renal system","source_name":"NIH NIDDK","source":"https://www.niddk.nih.gov/health-information/kidney-disease/kidneys-how-they-work",
 "cards":(
 ("The nephron is the working unit",("Blood in","Nephron","Urine out"),"Each kidney contains many tiny filtering units called nephrons. They help balance water and dissolved substances in blood.","Nephrons filter and adjust fluid."),
 ("Filtration starts in the glomerulus",("Blood","Glomerulus","Tubule"),"A cluster of small blood vessels filters fluid and small substances into the tubule. Blood cells and large proteins usually stay in the blood.","Glomerulus produces filtrate."),
 ("The tubule returns useful substances",("Tubule fluid","Useful substances","Blood"),"The tubule returns needed water and substances to the bloodstream. This is called reabsorption.","Reabsorption means return to blood."),
 ("Additional waste enters the tubule",("Blood","Tubule fluid","Urine"),"The tubule also moves additional waste out of the blood. The remaining fluid carries waste and extra water.","Secretion helps remove waste."),
 ("Urine leaves the kidney",("Kidney","Ureter","Bladder"),"Urine drains from each kidney along its ureter to the bladder for storage.","Ureter carries urine to the bladder."))},
 {"id":"concept-digestion-v1","topic":"Journey of food through the gut","subject":"Digestive system","source_name":"NIH NIDDK","source":"https://www.niddk.nih.gov/health-information/digestive-diseases/digestive-system-how-it-works",
 "cards":(
 ("Digestion begins in the mouth",("Food","Chewing","Saliva"),"Chewing breaks food into smaller pieces. Saliva moistens food and begins breaking down starch.","Mouth starts digestion."),
 ("Food moves down the esophagus",("Mouth","Esophagus","Stomach"),"Coordinated muscle contractions move the swallowed food through the esophagus to the stomach.","Peristalsis moves food."),
 ("The stomach mixes food",("Food","Acid and enzymes","Chyme"),"Stomach muscles mix food with digestive juices. Acid and enzymes help break down proteins, producing a semi-liquid mixture.","Chyme is the stomach mixture."),
 ("Most nutrients are absorbed",("Small intestine","Nutrients","Blood and lymph"),"The small intestine continues digestion using digestive juices. Its lining absorbs most useful nutrients.","Small intestine is the main site of absorption."),
 ("Water is reclaimed",("Large intestine","Water absorbed","Stool"),"The large intestine absorbs water from waste and helps form stool. The rectum stores stool until elimination.","Large intestine helps form stool."))},
 {"id":"concept-teachback-v1","topic":"Teach-back in nursing","subject":"Patient education","source_name":"AHRQ","source":"https://www.ahrq.gov/health-literacy/improve/precautions/tool5.html",
 "cards":(
 ("Check your explanation",("Nurse teaches","Patient explains","Nurse checks"),"Teach-back checks whether health information was explained clearly. It is not a test of the patient.","Check understanding, not memory."),
 ("Use clear everyday words",("One key point","Plain words","Pause"),"Explain a small amount of information at a time. Avoid jargon and give the patient a chance to respond.","Teach small chunks."),
 ("Invite the patient to explain",("Patient","Own words","Understanding"),"Ask the patient to describe the important instructions in their own words. A simple yes or no does not show understanding.","Own words reveal understanding."),
 ("Show and practise",("Demonstrate","Patient shows","Check technique"),"When learning a practical skill, invite the patient to demonstrate it. Use approved educational materials when needed.","Show-me checks a practical skill."),
 ("Adjust your explanation",("Notice gap","Explain differently","Check again"),"If the response reveals confusion, explain in a different way and check again. Keep the tone supportive.","Re-teach rather than blame."))},
 {"id":"concept-safe-injections-v1","topic":"Safe injection principles","subject":"Infection control","source_name":"CDC","source":"https://www.cdc.gov/injection-safety/hcp/clinical-guidance/",
 "cards":(
 ("Use sterile single-use equipment",("New needle","New syringe","One patient"),"Use sterile single-use needles and syringes for one patient. Follow aseptic preparation and administration.","One patient, new equipment."),
 ("Changing a needle is not enough",("Used syringe","Contamination","No reuse"),"Never use the same syringe for multiple patients, even after changing the needle.","A used syringe is contaminated."),
 ("Single-dose vials stay separate",("Single-dose vial","One patient","Discard remainder"),"Do not share a single-dose vial or combine its leftovers for later use.","Single-dose means no sharing."),
 ("Access multi-dose vials safely",("Sterile equipment","Multi-dose vial","Clean preparation"),"If a multi-dose vial must be accessed, use a sterile needle and syringe each time. Follow facility policy for safe handling.","New sterile equipment for every access."),
 ("Keep infusion sets patient-specific",("IV bag and tubing","One patient","Proper disposal"),"Infusion bags, tubing and connectors are used for one patient only and disposed of appropriately.","Do not share infusion sets."))},
 {"id":"concept-standard-precautions-v1","topic":"Standard precautions","subject":"Infection control","source_name":"CDC","source":"https://www.cdc.gov/infection-control/hcp/basics/standard-precautions.html",
 "cards":(
 ("Precautions apply to every patient",("All patients","Standard precautions","Safer care"),"Standard precautions help prevent infections spreading during care, regardless of whether an infection is known.","Apply to all patient care."),
 ("Assess exposure risk",("Care task","Risk assessment","Suitable PPE"),"Choose protective equipment according to the expected exposure during the task and facility guidance.","Match protection to risk."),
 ("Clean hands at key times",("Care contact","Hand hygiene","Reduced spread"),"Cleaning hands at recommended times helps avoid transferring germs between patients, staff and equipment.","Hand hygiene breaks transmission."),
 ("Cover respiratory secretions",("Cough or sneeze","Respiratory hygiene","Reduced spread"),"Follow respiratory hygiene and cough etiquette. Facilities provide ways to help contain respiratory secretions.","Contain respiratory secretions."),
 ("Handle equipment safely",("Used equipment","Appropriate cleaning","Ready for care"),"Clean and disinfect reusable patient-care equipment according to the manufacturer's instructions and facility policy.","Reprocess equipment between patients."))},
 {"id":"concept-glove-safety-v1","topic":"Gloves and cross-contamination","subject":"Infection control","source_name":"CDC","source":"https://www.cdc.gov/infection-control/hcp/isolation-precautions/prevention.html",
 "cards":(
 ("Gloves are a barrier",("Expected exposure","Gloves","Protected hands"),"Use gloves when indicated by the task and likely contact with infectious material. Gloves do not replace hand hygiene.","Barrier protection is task-based."),
 ("Keep clean tasks separate",("Clean area","Care activity","Dirty area"),"Limit contact with unnecessary surfaces. Moving from a contaminated task to a clean task may require changing gloves.","Work from clean toward dirty."),
 ("Change between patients",("Patient A","Discard gloves","Patient B"),"Discard gloves between patients. Do not transfer used gloves to the next patient.","Never reuse patient-care gloves."),
 ("Remove without contaminating skin",("Used gloves","Safe removal","Waste container"),"Remove gloves carefully according to facility guidance and dispose of them appropriately.","Avoid touching contaminated surfaces."),
 ("Clean hands after removal",("Remove gloves","Hand hygiene","Next care task"),"Hand hygiene protects against contamination that may occur through small tears or during glove removal.","Gloves off, hands clean."))},
 {"id":"concept-hand-hygiene-v1","topic":"Five moments of hand hygiene","subject":"Infection control","source_name":"WHO","source":"https://cdn.who.int/media/docs/default-source/integrated-health-services-%28ihs%29/hand-hygiene/d_allmoments_a2_en.pdf",
 "cards":(
 ("Before touching a patient",("Approach patient","Clean hands","Touch patient"),"Clean hands before patient contact to reduce the risk of transferring germs to the patient.","Moment 1 protects the patient."),
 ("Before a clean procedure",("Prepare for task","Clean hands","Aseptic task"),"Hand hygiene before a clean or aseptic procedure helps prevent introducing germs into vulnerable sites.","Moment 2 protects the procedure."),
 ("After body fluid exposure risk",("Exposure risk","Clean hands","Safer next task"),"Clean hands after a body fluid exposure risk, including after removing gloves when used.","Moment 3 protects everyone."),
 ("After touching a patient",("Patient contact","Clean hands","Next activity"),"Clean hands after patient contact to help prevent carrying germs away to other people or surfaces.","Moment 4 follows patient contact."),
 ("After touching patient surroundings",("Bed area","Clean hands","Leave area"),"Surfaces near the patient can carry germs. Clean hands after touching the patient surroundings.","Moment 5 follows surroundings contact."))},
 {"id":"concept-checkback-v1","topic":"Closed-loop communication","subject":"Nursing communication","source_name":"AHRQ TeamSTEPPS","source":"https://www.ahrq.gov/teamstepps-program/curriculum/communication/tools/checkback.html",
 "cards":(
 ("Send a clear message",("Sender","Clear message","Receiver"),"The sender states the important information clearly. The receiver should be able to identify what is required.","Clear messages begin the loop."),
 ("Repeat the key information",("Receiver","Repeat-back","Sender"),"The receiver repeats the important message to help confirm it was heard accurately.","Repeat the important details."),
 ("Confirm or correct",("Sender listens","Confirm or correct","Receiver"),"The sender checks the response. If something is wrong or incomplete, clarify it before action.","The sender closes the loop."),
 ("Reduce miscommunication",("Message sent","Message checked","Shared meaning"),"A check-back helps teams detect misunderstandings early, especially when information must be acted on.","Verification supports safer teamwork."),
 ("Use the communication tool",("Send","Check back","Confirm"),"Keep messages concise and use the check-back process according to facility protocols and the urgency of care.","Send, repeat, confirm."))},
 {"id":"concept-patient-identity-two-checks-v1","topic":"Patient identification","subject":"Nursing Foundations","source_name":"WHO","source":"https://cdn.who.int/media/docs/default-source/integrated-health-services-%28ihs%29/csy/hospitals/hosp-management-patientsafety-manual.pdf#page=40",
 "cards":(
 ("Use two identifiers",("Name","Date of birth"),"Confirm two approved identifiers before care. Follow the facility's identification policy.","Use two approved identifiers."),
 ("A bed is not an identity",("Room number","Not an ID"),"People and beds can move. A room or bed number is never enough to identify a patient.","Never use a bed number as an ID."),
 ("Match the intended care",("Wristband","Record","Order"),"Match both patient identifiers to the correct record and intended care.","Match the person and the order."),
 ("Resolve a mismatch",("Mismatch","Stop","Clarify"),"If identifiers do not match, stop and clarify the discrepancy before the intervention.","Never guess a patient's identity."),
 ("Repeat at care points",("Medication","Procedure","Transfer"),"Repeat identity checks at each relevant care point according to local policy.","Identify before care."))},
 {"id":"concept-medication-reconciliation-transitions-v1","topic":"Medication reconciliation","subject":"Pharmacology","source_name":"WHO","source":"https://www.who.int/docs/default-source/patient-safety/9789241511599-eng.pdf#page=11",
 "cards":(
 ("Know the current medicines",("Home medicines","Current list"),"Record the medicines a person actually takes, including nonprescription products.","Ask what the patient takes."),
 ("Compare the orders",("Current list","New orders"),"Compare medicine names, strengths and schedules during care transitions.","Check each medicine and dose."),
 ("Clarify differences",("Difference","Clarify"),"Contact the appropriate prescriber or pharmacist about unexplained changes.","Clarify before acting."),
 ("Communicate the updated list",("Updated list","Care team"),"Record intentional changes and communicate the updated list during a transfer.","A shared accurate list supports safety."),
 ("Explain at discharge",("Discharge list","Patient"),"Explain what has changed so the person understands which medicines to take.","Help the patient understand changes."))},
 {"id":"concept-fall-risk-tailored-plan-v1","topic":"Preventing patient falls","subject":"Nursing Foundations","source_name":"AHRQ","source":"https://www.ahrq.gov/sites/default/files/publications2/files/fallpxtoolkit-update.pdf#page=47",
 "cards":(
 ("Assess individual risk",("Assessment","Risk factors"),"Check each person's fall risk, rather than judging risk by age alone.","Individual risks need individual care."),
 ("Recognize common risks",("Mobility","Medicines","Environment"),"Weakness, sedating medicines and unfamiliar surroundings may increase fall risk.","Look beyond mobility alone."),
 ("Make a personal plan",("Risk factors","Personal plan"),"Select prevention measures that match the patient's actual risks.","Match the plan to the risks."),
 ("Make help accessible",("Call bell","Assistance"),"Keep help accessible and follow the person's care plan for mobility support.","Help should be within reach."),
 ("Reassess and communicate",("Plan","Reassessment"),"Review the plan when condition or medicines change, and communicate with the patient and team.","Recheck when risks change."))},
 {"id":"concept-pulse-ox-reading-limitations-v1","topic":"Pulse oximeter limitations","subject":"Respiratory system","source_name":"US FDA","source":"https://www.fda.gov/consumers/consumer-updates/pulse-oximeter-basics",
 "cards":(
 ("What the sensor measures",("Light sensor","SpO2"),"A pulse oximeter estimates blood oxygen saturation without drawing blood.","SpO2 is an estimate."),
 ("Two different numbers",("SpO2","Pulse rate"),"Oxygen saturation and pulse rate describe different measurements.","Check which number you are reading."),
 ("A weak signal matters",("Cold hands","Poor circulation"),"Cold hands or poor circulation can weaken the signal and affect accuracy.","Poor circulation can affect readings."),
 ("Know device limitations",("Skin pigmentation","Accuracy limits"),"Device accuracy can vary with skin pigmentation. A normal reading alone does not exclude breathing trouble.","Treat the patient, not just the number."),
 ("Look at the whole picture",("Reading trend","Assessment"),"Consider symptoms and assessment along with readings. Escalate concerns using local procedures.","Symptoms and trends matter."))},
 {"id":"concept-occupational-sharps-first-response-v1","topic":"Sharps exposure response","subject":"Infection Control","source_name":"CDC NIOSH","source":"https://www.cdc.gov/niosh/healthcare/risk-factors/bloodborne-infectious-diseases.html",
 "cards":(
 ("Act immediately",("Exposure","Immediate action"),"Do not wait until the end of a shift after a needlestick or blood exposure.","Prompt action matters."),
 ("Wash cuts and punctures",("Puncture","Soap and water"),"Wash needlestick punctures and cuts promptly with soap and water.","Wash the affected area."),
 ("Flush splashes",("Splash","Rinse"),"Flush exposed mucous membranes with water. For eyes, use clean water or saline.","Rinse exposed membranes promptly."),
 ("Report the incident",("Incident","Report"),"Notify the supervisor or occupational exposure service promptly.","Report, do not hide the incident."),
 ("Seek risk assessment",("Assessment","Follow-up"),"Seek immediate professional assessment for possible post-exposure prevention and follow-up.","Professional assessment is urgent."))},
 {"id":"concept-pressure-injury-prevention-plan-v1","topic":"Pressure injury prevention","subject":"Nursing Foundations","source_name":"NICE","source":"https://www.nice.org.uk/guidance/cg179/chapter/Recommendations",
 "cards":(
 ("Pressure can damage tissue",("Pressure","Skin injury"),"Prolonged pressure can damage skin and tissue beneath it.","Reduce prolonged pressure."),
 ("Assess risk and skin",("Risk assessment","Skin check"),"Inspect vulnerable areas according to assessed risk, including changes in colour and comfort.","Inspect vulnerable sites."),
 ("Plan repositioning",("Care plan","Reposition"),"Help the patient change position at planned intervals suited to individual needs.","Follow the individual repositioning plan."),
 ("Use appropriate supports",("Support surface","Heel offload"),"Choose appropriate supports and heel pressure relief with the care team.","Reduce pressure on vulnerable areas."),
 ("Protect the skin",("Moisture","Skin protection"),"Follow the skin-care plan and reassess risk. Do not rub or massage at-risk skin.","Protect, do not rub, vulnerable skin."))},
 {"id":"concept-pvpi-suspected-adr-reporting-v1","topic":"Reporting suspected medicine reactions","subject":"Pharmacology","source_name":"Indian Pharmacopoeia Commission","source":"https://ipc.gov.in/PvPI/faq.html",
 "cards":(
 ("Recognize a possible reaction",("Medicine","Reaction"),"An unexpected reaction after a medicine may need safety reporting.","Notice suspected reactions."),
 ("Prioritize patient safety",("Assess","Escalate"),"Attend to the patient's immediate safety and escalate concerns before reporting.","Care comes before paperwork."),
 ("Proof is not required",("Suspicion","Report"),"You do not need proof to report a suspected adverse drug reaction.","Report reasonable suspicions."),
 ("Document accurately",("Reaction","Medicine","Timing"),"Include relevant accurate details using the official form and protect confidentiality.","Record what happened and when."),
 ("Report through PvPI",("Report","Safety monitoring"),"Nurses and patients can report suspected reactions through recognized monitoring centres. This does not replace clinical care.","Reporting supports medicine safety."))},
 {"id":"concept-oxygen-fire-safety-v1","topic":"Oxygen and fire safety","subject":"Respiratory system","source_name":"NHS","source":"https://www.nhs.uk/tests-and-treatments/home-oxygen-treatment/",
 "cards":(
 ("Oxygen supports combustion",("Oxygen","Faster fire"),"Oxygen helps materials burn faster. It is not a fuel itself.","Oxygen increases fire risk."),
 ("Avoid ignition sources",("No smoking","No flames"),"Keep flames, smoking and other ignition sources away from oxygen equipment.","No smoking near oxygen."),
 ("Store equipment safely",("Ventilation","Safe placement"),"Use and store oxygen equipment as trained, away from heat.","Follow equipment safety instructions."),
 ("Check skin products",("Oil products","Fire risk"),"Only use products approved by the oxygen care team; oil-based products may increase fire risk.","Ask before using skin products."),
 ("Follow the prescription",("Prescription","Care team"),"Use prescribed oxygen as directed and follow safety instructions from the care team and supplier.","Do not change oxygen on your own."))},
 {"id":"concept-urinary-catheter-cauti-prevention-v1","topic":"Preventing catheter-associated infection","subject":"Renal system","source_name":"CDC","source":"https://www.cdc.gov/infection-control/hcp/cauti/summary-of-recommendations.html",
 "cards":(
 ("Confirm the indication",("Need","Indication"),"Use an indwelling catheter only when there is an appropriate clinical indication.","Avoid unnecessary catheters."),
 ("Use safe insertion technique",("Insertion","Trained staff"),"Acute-care insertion uses aseptic technique and sterile equipment.","Use appropriate sterile technique."),
 ("Keep drainage closed",("Drainage","Closed system"),"Keep drainage connections secure and the drainage system closed.","Preserve the closed system."),
 ("Allow unobstructed drainage",("Tubing","Bag below bladder"),"Avoid obstructing urine drainage. Keep the bag below the bladder and off the floor.","Drainage bag stays below bladder."),
 ("Review continued need",("Daily review","Remove when able"),"Review the need for the catheter and remove it promptly when no longer needed, according to protocol.","Remove unnecessary catheters."))},
 {"id":"concept-insulin-pen-strength-safety-v1","topic":"Insulin pen strength safety","subject":"Pharmacology","source_name":"US FDA Humalog label","source":"https://www.accessdata.fda.gov/drugsatfda_docs/label/2025/020563s214%2C205747s038lbl.pdf#page=16",
 "cards":(
 ("Check product and strength",("Insulin name","Concentration"),"Check the insulin name and concentration against the prescribed product.","Check name and strength."),
 ("Read the label",("Look-alike pens","Read label"),"Do not identify insulin by pen colour alone.","Read the label each time."),
 ("Read the units",("Concentration","Units"),"For Humalog U-200, the pen shows the prescribed unit dose without a concentration conversion.","Use the pen's unit display as directed."),
 ("Never withdraw with a syringe",("Prefilled pen","No syringe"),"Do not draw insulin from this pen using a syringe. It can cause a serious overdose.","Never transfer insulin from this pen."),
 ("Clarify mismatches first",("Unclear order","Verify first"),"Clarify any mismatch with the authorized prescriber or pharmacist before administration.","Verify before administering."))},
)

def remaining_lessons(ledger):
    seen={entry.get("concept_id") for entry in ledger.get("slots",{}).values()}
    return [lesson for lesson in LESSONS if lesson["id"] not in seen]

def choose_lesson(ledger):
    remaining=remaining_lessons(ledger)
    if not remaining:
        raise RuntimeError("No unused reviewed concept lesson. No publication.")
    if len(remaining)-1<3:
        print(f"CONCEPT_RESERVE_LOW: {len(remaining)-1} unused lessons after this selection. Replenish reviewed concepts before next slots.",flush=True)
    return remaining[0]

def _fitted(d,x,y,text,sizes,width,height,fill,bold=False,lh=1.23):
    for size in sizes:
        lines=theme.wrap(d,text,size,width,bold)
        if len(lines)*size*lh<=height and all(theme.tw(d,line,size,bold)<=width for line in lines):
            return theme.para(d,x,y,text,size,width,fill,bold,lh)
    raise ValueError("Concept text exceeds approved template: "+text)

def render_lesson(lesson):
    slides=[]
    for page,(title,nodes,explain,tip) in enumerate(lesson["cards"],1):
        im=theme.bg(); d=ImageDraw.Draw(im); theme.header(im,d,lesson["subject"])
        theme.exam_label(d,"CONCEPT LESSON")
        theme.tx(d,(1016,207),f"STEP {page:02}",22,theme.MUTED,True,'rt')
        _fitted(d,64,274,title,(53,49,45,41),952,142,theme.INK,True)
        # Original flow graphic: fixed nodes with arrow connectors. No copied images.
        theme.rr(d,(64,450,1016,711),28,theme.WHITE,theme.BORDER,2)
        n=len(nodes); step=280 if n==3 else 375
        bw=236 if n==3 else 300
        x0=(1080-(step*(n-1)+bw))//2
        for i,node in enumerate(nodes):
            x=x0+i*step
            color=theme.DEEP if i==0 else theme.SKY2
            ink=theme.WHITE if i==0 else theme.INK
            theme.rr(d,(x,513,x+bw,653),20,color)
            for size in (32,29,26,24):
                lines=theme.wrap(d,node,size,bw-20,True)
                if len(lines)*size*1.17<=118 and all(theme.tw(d,line,size,True)<=bw-20 for line in lines): break
            else: raise ValueError("Diagram label too long: "+node)
            y=583-round(len(lines)*size*1.17/2)+round(size/2)
            for line in lines:
                theme.tx(d,(x+bw//2,y),line,size,ink,True,'mm'); y+=round(size*1.17)
            if i<n-1:
                theme.icon(d,x+bw+7,566,'arrow',min(32,step-bw-13),theme.BRAND,3)
        _fitted(d,64,757,explain,(39,36,33,30),952,198,theme.INK)
        theme.rr(d,(64,977,1016,1169),25,theme.DEEP)
        theme.tx(d,(91,1001),"REMEMBER THIS",26,theme.AQUA,True)
        _fitted(d,91,1045,tip,(39,34,31,28),896,108,theme.WHITE,True)
        theme.footer(d,page)
        slides.append(im)
    if len(slides)!=5: raise ValueError("Concept requires five teaching cards.")
    return slides

def lesson_caption(lesson):
    from nursing_copy import with_teaching_points
    lead=(f"🩺 Nursing concept revision | {lesson['topic']}\n\n"
          "Five simple visual steps to understand this topic. No quiz today in this lesson. "
          f"Comment one key point about {lesson['topic']} you learned.")
    tail=(f"Educational source: {lesson['source_name']}\n{lesson['source']}\n\n"
          f"Save this for your next revision; follow {nursing.handle()} for free daily nursing practice.\n"
          f"Free practice and mock tests: {nursing.URL} (link in bio).\n"
          "Telegram: https://t.me/sarkaripenursing\n\n"
          "#NORCET #StaffNurse #NursingConcepts " + nursing.HASHTAG)
    return with_teaching_points(lead,lesson,tail)
