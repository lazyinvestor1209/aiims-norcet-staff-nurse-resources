"""Candidate reserve: seven morning lessons with existing canonical fact pairs,
and seven separate evening concept Reels. Original source-checked teaching
summaries, not official exam questions. NIH/NCI SEER references inspected
2026-12-28. Keep stable IDs, no network or publication in this module.
"""
SEER = "https://training.seer.cancer.gov/anatomy/"

def lesson(id,topic,subject,path,cards):
    return dict(id=id,topic=topic,subject=subject,source_name="NIH/NCI SEER",
                source=SEER+path,cards=cards)

MORNING_LESSONS = (
 lesson("concept-thyroid-calcium-v1","Thyroid and parathyroid","Endocrine System","endocrine/glands/thyroid.html",(
  ("Find the thyroid",("Neck","Thyroid"),"The thyroid has lobes beside the windpipe, connected by a narrow bridge called the isthmus.","Isthmus connects both lobes."),
  ("Iodine is a raw material",("Iodine","T3 and T4"),"Thyroid follicles need iodine to make their hormones T3 and T4.","Iodine supports thyroid hormone production."),
  ("Calcitonin",("Thyroid cells","Calcium falls"),"Parafollicular cells can release calcitonin, which helps lower blood calcium.","Calcitonin lowers blood calcium."),
  ("Parathyroid hormone",("Low calcium","PTH"),"Low blood calcium stimulates parathyroid hormone release. It helps bring calcium up.","PTH raises calcium."),
  ("Remember the contrast",("Calcitonin","PTH"),"Calcitonin helps reduce calcium; parathyroid hormone helps increase it. The two come from different cells.","Calcium regulation has opposing signals."))),
 lesson("concept-pancreatic-islets-v1","Pancreatic islet cells","Endocrine System","endocrine/glands/pancreas.html",(
  ("Locate the pancreas",("Stomach","Pancreas"),"The pancreas sits behind the stomach and extends toward the spleen.","Pancreas lies behind the stomach."),
  ("Two kinds of secretion",("Digestive enzymes","Hormones"),"One part delivers digestive enzymes through ducts. The islets release hormones.","Exocrine and endocrine roles differ."),
  ("Alpha cells",("Low blood glucose","Alpha cells"),"When glucose falls, alpha cells release glucagon.","Alpha cells make glucagon."),
  ("Beta cells",("High blood glucose","Beta cells"),"When glucose rises, beta cells release insulin.","Beta cells make insulin."),
  ("Learn the pairing",("Alpha and glucagon","Beta and insulin"),"The two islet cell groups release different hormones in response to blood glucose.","Alpha glucagon; beta insulin."))),
 lesson("concept-joint-mobility-v1","Joint mobility classification","Musculoskeletal System","skeletal/articulations.html",(
  ("What is a joint?",("Bone","Joint","Bone"),"A joint is a place where bones meet. Joint groups can be described by movement.","Classify by amount of movement."),
  ("Immovable joints",("Skull suture","Synarthrosis"),"A synarthrosis permits essentially no movement. Skull sutures are a common example.","Synarthrosis: immovable."),
  ("Slight movement",("Pubic symphysis","Amphiarthrosis"),"Amphiarthroses permit limited movement. The pubic symphysis is one example.","Amphiarthrosis: slightly movable."),
  ("Free movement",("Joint cavity","Diarthrosis"),"Diarthroses allow free movement and have a cavity separating bone ends.","Diarthrosis: freely movable."),
  ("Fluid reduces friction",("Synovial membrane","Synovial fluid"),"The lining of a synovial joint produces fluid for lubrication.","Synovial fluid supports smooth movement."))),
 lesson("concept-conducting-airway-v1","Conducting airway anatomy","Respiratory System","respiratory/review.html",(
  ("Air passes the throat",("Nose","Pharynx"),"The pharynx is a passage in the throat, behind the nasal and oral regions.","Pharynx is the throat passage."),
  ("The voice box",("Pharynx","Larynx"),"Air passes through the larynx on its way toward the windpipe.","Larynx is the voice box."),
  ("The windpipe",("Larynx","Trachea"),"The trachea forms the main passage carrying air toward the lungs.","Trachea is the windpipe."),
  ("Two major branches",("Trachea","Main bronchi"),"The windpipe divides into a major bronchus for each lung.","One main bronchus for each lung."),
  ("Remember the branching route",("Larynx","Trachea","Bronchi"),"The bronchi keep dividing into finer passages inside the lungs.","Conducting airways bring air inward."))),
 lesson("concept-lactation-hormones-v1","Hormones in lactation","Maternal Health","reproductive/female/glands.html",(
  ("Milk-making tissue",("Lobules","Glandular cells"),"Milk-producing structures are grouped within mammary lobules.","Milk is made in glandular tissue."),
  ("Preparation during pregnancy",("Estrogen","Progesterone"),"Hormonal changes support development of breast glands and ducts during pregnancy.","Pregnancy prepares milk production."),
  ("Prolactin makes milk",("Anterior pituitary","Prolactin"),"Prolactin promotes milk production within breast glandular tissue.","Prolactin: milk production."),
  ("Oxytocin releases milk",("Oxytocin","Milk ejection"),"Oxytocin stimulates the release of milk already made in the breast.","Oxytocin: milk ejection."),
  ("Milk travels to the nipple",("Gland","Milk duct","Nipple"),"Ducts carry milk from glandular lobules to the nipple.","Ducts carry milk outward."))),
 lesson("concept-bladder-voiding-v1","Bladder and urine control","Urinary System","urinary/review.html",(
  ("Storage before voiding",("Urinary bladder","Stored urine"),"The bladder holds urine temporarily until it is ready to leave the body.","Bladder stores urine."),
  ("Final passage",("Bladder","Urethra"),"Urine leaves the bladder through the urethra.","Urethra carries urine out."),
  ("Internal sphincter",("Internal sphincter","Involuntary"),"The internal urethral sphincter is not normally under conscious control.","Internal: involuntary."),
  ("External sphincter",("External sphincter","Voluntary"),"The external urethral sphincter is under voluntary control.","External: voluntary."),
  ("Remember the difference",("Internal","External"),"Both help control flow through the urethra, but conscious control applies to the external sphincter.","Two sphincters, different control."))),
 lesson("concept-pituitary-growth-water-v1","Pituitary: growth and water","Endocrine System","endocrine/glands/pituitary.html",(
  ("A gland with two regions",("Anterior lobe","Posterior lobe"),"The pituitary has front and back regions, with different types of hormonal control.","Anterior and posterior lobes differ."),
  ("Growth hormone",("Anterior lobe","Growth hormone"),"Growth hormone supports development of bones and other tissues, partly through protein formation.","Growth hormone supports tissue growth."),
  ("ADH is released posteriorly",("Posterior lobe","ADH"),"Antidiuretic hormone is released through the posterior pituitary.","Posterior release: ADH."),
  ("Water stays in the body",("ADH","Kidney tubules"),"ADH helps the kidneys return more water to the body rather than losing it in urine.","ADH reduces water loss."),
  ("When ADH is insufficient",("Too little ADH","More water lost"),"Without enough antidiuretic hormone, the kidneys can lose excessive water in urine.","ADH helps maintain water balance."))),
)
MORNING_PAIRS={
 "concept-thyroid-calcium-v1":("fact:endo-iodine","fact:endo-isthmus","fact:endo-calcitonin","fact:endo-pth"),
 "concept-pancreatic-islets-v1":("fact:endo-alpha","fact:endo-beta"),
 "concept-joint-mobility-v1":("fact:skeletal-synovial-lubrication","fact:skeletal-immovable","fact:skeletal-freely"),
 "concept-conducting-airway-v1":("fact:resp-larynx","fact:resp-trachea","fact:resp-bronchi"),
 "concept-lactation-hormones-v1":("fact:repro-prolactin","fact:repro-oxytocin"),
 "concept-bladder-voiding-v1":("fact:renal-bladder","fact:renal-urethra","fact:renal-sphincter"),
 "concept-pituitary-growth-water-v1":("fact:endo-gh","fact:endo-adh"),
}

EVENING_LESSONS=(
 lesson("reel-concept-brain-regions-v1","Major regions of the brain","Nervous System","nervous/organization/cns.html",(
  ("The largest brain region",("Brain","Cerebrum"),"The cerebrum forms the largest portion and is divided into two hemispheres.","Cerebrum is the large upper region."),
  ("Connect the two halves",("Left hemisphere","Corpus callosum","Right hemisphere"),"A large fibre bundle called the corpus callosum connects the cerebral hemispheres.","Corpus callosum links hemispheres."),
  ("Relay sensory information",("Thalamus","Cerebral cortex"),"Most sensory messages pass through the thalamus before the cortex; smell is an exception.","Thalamus relays most senses."),
  ("Regulate internal balance",("Hypothalamus","Internal balance"),"The hypothalamus helps regulate internal conditions and automatic body activities.","Hypothalamus supports homeostasis."),
  ("Three brainstem regions",("Midbrain","Pons","Medulla"),"These brainstem areas connect higher brain regions with the spinal cord.","Remember midbrain, pons, medulla."))),
 lesson("reel-concept-peripheral-nerves-v1","Peripheral nerve organisation","Nervous System","nervous/organization/pns.html",(
  ("Outside the central system",("Brain and cord","Peripheral nerves"),"Peripheral nerves connect the central nervous system to the body.","PNS links the brain and cord to tissues."),
  ("Somatic pathways",("Somatic nerves","Skin and muscles"),"Somatic pathways are involved in conscious activities and connect with skin and muscles.","Somatic supports conscious activity."),
  ("Automatic pathways",("Autonomic nerves","Internal organs"),"Autonomic pathways help control organs without conscious effort.","Autonomic supports automatic activity."),
  ("Cranial nerve pairs",("Brain","12 pairs"),"Twelve pairs of cranial nerves emerge from the brain.","12 cranial nerve pairs."),
  ("Spinal nerve pairs",("Spinal cord","31 pairs"),"Thirty-one spinal nerve pairs contain both sensory and motor components.","31 spinal nerve pairs."))),
 lesson("reel-concept-gut-wall-v1","Layers of the gut wall","Digestive System","digestive/structure.html",(
  ("Inner lining",("Lumen","Mucosa"),"The mucosa touches the contents inside the gut and has specialised lining cells.","Mucosa is innermost."),
  ("Support layer",("Mucosa","Submucosa"),"Blood vessels, lymph vessels and nerves can be found in the supporting submucosa.","Submucosa lies beneath mucosa."),
  ("Two muscle directions",("Circular","Longitudinal"),"Circular and longitudinal smooth muscle layers help move contents through much of the gut.","Muscle layers drive gut movement."),
  ("Nerves between muscles",("Circular muscle","Nerve plexus","Longitudinal muscle"),"The myenteric plexus is a nerve network between the main muscle layers.","Myenteric plexus supports movement."),
  ("Outer layer",("Muscular wall","Outer covering"),"The outermost layer may be a serosa or an adventitia, depending on the region.","Outer coverings differ by location."))),
 lesson("reel-concept-vessel-walls-v1","Blood vessel wall structure","Cardiovascular System","cardiovascular/blood/classification.html",(
  ("Inner layer",("Lumen","Tunica intima"),"The inner vessel layer contains a thin lining called endothelium.","Intima is the inner coat."),
  ("Middle layer",("Intima","Tunica media"),"Smooth muscle in the middle layer can alter the diameter of arteries.","Media helps regulate diameter."),
  ("Outer layer",("Media","Tunica externa"),"Connective tissue in the outer layer attaches the vessel to nearby tissue.","Externa is the outer coat."),
  ("Exchange at capillaries",("Blood","Capillary","Tissue"),"Tiny capillaries allow substances to move between blood and body cells.","Capillaries support exchange."),
  ("Venous return",("Vein valve","Forward flow"),"Veins have thinner walls than arteries; valves in many veins help stop backflow.","Vein valves support return flow."))),
 lesson("reel-concept-spirometry-basics-v1","Spirometry and lung volumes","Respiratory System","respiratory/capacity.html",(
  ("One complete breath",("Inspiration","Expiration"),"A respiratory cycle includes air moving in and then out.","One breath includes both phases."),
  ("The instrument",("Breathing","Spirometer"),"A spirometer measures the amount of air that moves into and out of the lungs.","Spirometer measures moving air."),
  ("The test name",("Measurement","Spirometry"),"Spirometry is the process of measuring airflow and air volumes with the instrument.","Spirometry names the test."),
  ("Volume and capacity",("Volume","Volume","Capacity"),"A lung capacity combines two or more lung volumes.","Capacity is a sum of volumes."),
  ("Results vary between people",("Age","Body build","Fitness"),"Age, sex, build and physical conditioning can influence lung measurements.","Interpret measurements in context."))),
 lesson("reel-concept-male-ducts-v1","Male reproductive duct pathway","Reproductive System","reproductive/male/duct.html",(
  ("Where sperm leave the testes",("Testis","Epididymis"),"Small ducts carry immature sperm from the testis to the epididymis.","Epididymis receives sperm."),
  ("Maturation and storage",("Epididymis","Mature sperm"),"Sperm mature as they travel through the epididymis and are stored toward its lower end.","Maturation occurs in the epididymis."),
  ("Next duct",("Epididymis","Vas deferens"),"The vas deferens continues from the epididymis and carries sperm onward.","Vas deferens carries sperm onward."),
  ("Join gland secretions",("Vas deferens","Ejaculatory duct"),"A duct from the seminal vesicle joins the vas deferens to form an ejaculatory duct.","Ejaculatory duct forms at the junction."),
  ("Final pathway",("Ejaculatory duct","Urethra"),"The ejaculatory duct enters the urethra, which provides an outlet for reproductive fluid.","Urethra is the final duct."))),
 lesson("reel-concept-heart-conduction-v1","Electrical pathway of the heart","Cardiovascular System","cardiovascular/heart/physiology.html",(
  ("The natural pacemaker",("SA node","Electrical impulse"),"The sinoatrial node starts electrical impulses that set the basic heartbeat rhythm.","SA node is the natural pacemaker."),
  ("Pass toward the AV node",("SA node","AV node"),"The atrioventricular node is another part of the electrical pathway coordinating the chambers.","AV node links the pathway."),
  ("Signals reach the ventricles",("AV bundle","Bundle branches","Conduction fibres"),"The bundle and its branches carry signals into ventricular conduction fibres.","Conduction fibres coordinate ventricles."),
  ("Contraction",("Electrical signal","Systole"),"Systole is the phase when heart muscle contracts.","Systole means contraction."),
  ("Relaxation",("Diastole","Relaxation"),"Diastole is the relaxation phase during the heartbeat cycle.","Diastole means relaxation."))),
)
